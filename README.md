# agent-browser-lite

A lightweight browser layer for AI agents. Open pages as clean text, click and fill forms by the label a human sees, take screenshots, stay logged in as yourself, and know the token cost before a page hits your context window.

Agents do not need a new browser engine. They need the web in a shape they can read and act on. This is that layer, on Playwright Chromium. No stealth, no fingerprint spoofing, no evading site blocks: it browses as you, at human pace, on sites you are allowed to use.

## What it can do

- **Read any page as clean text**: scripts, nav, footers and banner noise stripped, headings and links kept, with a token estimate so the agent knows the context cost first.
- **List actionable elements**: every link, button and input on the page with its visible label.
- **Click by label**: `browser.click("Subscribe")`, no CSS selectors to guess or break.
- **Fill forms by label**: `browser.fill("Email address", value)`.
- **Screenshot** the full page when text is not enough.
- **Scroll and wait** for content that loads late.
- **Stay logged in**: a persistent profile directory keeps your own session between runs. You log in yourself once; the agent never sees a password.
- **Script mode**: run a Python task with `browser` ready, for multi-step flows.
- **Agent skill included**: `SKILL.md` teaches an agent the read-first, confirm-before-submit rules.

## Usage

```bash
pip install playwright && playwright install chromium

python browser.py open https://example.com --elements
python browser.py open https://example.com --json
python browser.py screenshot https://example.com shot.png
python browser.py --profile ~/.agent-profile open https://example.com
```

```python
from browser import AgentBrowser

with AgentBrowser(profile_dir="~/.agent-profile") as browser:
    page = browser.open("https://example.com/pricing")
    print(page["text"], page["tokens"], "tokens")
    browser.fill("Email address", "me@example.com")
    browser.click("Subscribe")
    print(browser.read()["text"])
```

## Honest limits

- This is a layer on Chromium, not a browser engine. It uses more memory than a native Rust engine built for scraping at scale.
- No anti-detection. Sites that block automation will block this, and the skill says stop, not evade.
- One page at a time, human pace. Built for an agent helping one user, not for scraping thousands of pages.

## Tests

```bash
python -m pytest test_browser.py -v
```

Tests run against a local demo page, no network needed.
