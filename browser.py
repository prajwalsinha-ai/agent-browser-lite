"""A lightweight browser layer for AI agents, on Playwright Chromium.

Agents do not need a new browser engine. They need pages as clean text,
controls addressed by the label a human sees, screenshots when text is
not enough, and a session that stays logged in as the user. That is
what this provides. No stealth, no fingerprint spoofing, no evading
site blocks: it browses as you, at human pace, on sites you may use.
"""

import argparse
import json
import os
import sys

from extract import extract

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None


class AgentBrowser:
    """One headless Chromium, driven the way an agent thinks.

    profile_dir keeps cookies and storage between runs, so a login you
    do once yourself stays logged in. Leave it None for a clean,
    throwaway session.
    """

    def __init__(self, profile_dir=None, headless=True):
        if sync_playwright is None:
            raise RuntimeError(
                "Playwright is not installed. Run: pip install playwright "
                "&& playwright install chromium")
        self.profile_dir = profile_dir
        self.headless = headless
        self._pw = None
        self._context = None
        self.page = None

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *exc):
        self.close()

    def start(self):
        self._pw = sync_playwright().start()
        if self.profile_dir:
            os.makedirs(self.profile_dir, exist_ok=True)
            self._context = self._pw.chromium.launch_persistent_context(
                self.profile_dir, headless=self.headless)
        else:
            browser = self._pw.chromium.launch(headless=self.headless)
            self._context = browser.new_context()
        self.page = self._context.pages[0] if self._context.pages \
            else self._context.new_page()
        return self

    def close(self):
        if self._context:
            self._context.close()
        if self._pw:
            self._pw.stop()
        self._context = self._pw = self.page = None

    # --- reading -------------------------------------------------------

    def open(self, url):
        """Go to a page. Returns {url, title, text, links, tokens}."""
        self.page.goto(url, wait_until="domcontentloaded")
        return self.read()

    def read(self):
        """Clean text of the current page, with its token cost."""
        result = extract(self.page.content())
        result["url"] = self.page.url
        return result

    def elements(self):
        """Interactive elements an agent can act on, by visible label."""
        return self.page.evaluate("""() => {
          const out = [];
          const seen = new Set();
          const label = el => (el.innerText || el.value ||
            el.getAttribute('aria-label') || el.placeholder || '')
            .trim().replace(/\\s+/g, ' ').slice(0, 80);
          document.querySelectorAll(
            'a[href], button, input, select, textarea, [role=button]'
          ).forEach(el => {
            const r = el.getBoundingClientRect();
            if (r.width === 0 || r.height === 0) return;
            const text = label(el);
            const kind = el.tagName.toLowerCase() === 'a' ? 'link'
              : el.tagName.toLowerCase();
            const key = kind + ':' + text;
            if (text && !seen.has(key)) {
              seen.add(key);
              out.push({kind, label: text,
                        href: el.href || undefined,
                        type: el.type || undefined});
            }
          });
          return out;
        }""")

    def screenshot(self, path):
        self.page.screenshot(path=path, full_page=True)
        return path

    # --- acting --------------------------------------------------------

    def click(self, label):
        """Click the first link or button whose visible text matches."""
        locator = self.page.get_by_role("link", name=label, exact=False)
        if locator.count() == 0:
            locator = self.page.get_by_role("button", name=label,
                                            exact=False)
        if locator.count() == 0:
            locator = self.page.get_by_text(label, exact=False)
        if locator.count() == 0:
            raise LookupError("no clickable element labelled %r" % label)
        locator.first.click()
        self.page.wait_for_load_state("domcontentloaded")
        return self.read()

    def fill(self, label, value):
        """Fill the input identified by its label or placeholder."""
        locator = self.page.get_by_label(label, exact=False)
        if locator.count() == 0:
            locator = self.page.get_by_placeholder(label, exact=False)
        if locator.count() == 0:
            raise LookupError("no input labelled %r" % label)
        locator.first.fill(value)
        return True

    def scroll(self, pixels=800):
        self.page.mouse.wheel(0, pixels)
        return self.read()

    def wait_for_text(self, text, timeout_ms=10000):
        self.page.get_by_text(text, exact=False).first.wait_for(
            timeout=timeout_ms)
        return True


def _print_page(result, elements=None):
    print("# %s\n%s\n" % (result["title"], result["url"]))
    print(result["text"])
    print("\n--- %d links, about %d tokens of context"
          % (len(result["links"]), result["tokens"]))
    if elements:
        print("--- actionable elements:")
        for el in elements:
            print("  [%s] %s" % (el["kind"], el["label"]))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="agent-browser-lite: browse the web as an agent")
    parser.add_argument("--profile", help="profile dir to stay logged in")
    sub = parser.add_subparsers(dest="command", required=True)

    open_cmd = sub.add_parser("open")
    open_cmd.add_argument("url")
    open_cmd.add_argument("--elements", action="store_true")
    open_cmd.add_argument("--json", action="store_true")

    shot = sub.add_parser("screenshot")
    shot.add_argument("url")
    shot.add_argument("path")

    run = sub.add_parser("run", help="run a script with `browser` ready")
    run.add_argument("script")

    args = parser.parse_args(argv)
    try:
        with AgentBrowser(profile_dir=args.profile) as browser:
            if args.command == "open":
                result = browser.open(args.url)
                if args.json:
                    print(json.dumps(result, indent=2))
                else:
                    _print_page(result,
                                browser.elements() if args.elements
                                else None)
            elif args.command == "screenshot":
                browser.open(args.url)
                print(browser.screenshot(args.path))
            elif args.command == "run":
                with open(args.script, encoding="utf-8") as f:
                    code = f.read()
                exec(compile(code, args.script, "exec"),
                     {"browser": browser, "__name__": "__main__"})
    except (LookupError, RuntimeError, OSError) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
