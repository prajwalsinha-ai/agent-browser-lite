---
name: agent-browser-lite
description: Browse the web for the user with a real headless Chromium. Open pages as clean text, click and fill forms by visible label, take screenshots. Use when a task needs live web content or web actions, not for scraping sites that block automation.
---

# Agent browser

You drive a real browser through `browser.py`. Read first, act second.

## Commands

```bash
python browser.py open https://example.com --elements   # clean text + controls
python browser.py open https://example.com --json       # structured output
python browser.py screenshot https://example.com shot.png
python browser.py --profile ~/.agent-profile run task.py  # stay logged in
```

In a `run` script, `browser` is ready: `browser.open(url)`,
`browser.read()`, `browser.elements()`, `browser.click("Label")`,
`browser.fill("Email", value)`, `browser.scroll()`,
`browser.wait_for_text("Done")`, `browser.screenshot(path)`.

## Rules

- Read the page and its elements before clicking anything.
- Address controls by the label a human sees, never by guessed selectors.
- Stop and ask the user before submitting, paying, sending, deleting, or
  anything irreversible. Filling a form is not permission to submit it.
- Logins are the user's own, done by the user in the profile session.
  Never ask for or type a password.
- No stealth, no fingerprint spoofing, no evading blocks or captchas.
  If a site blocks automation, stop and tell the user.
- Respect rate limits and robots rules. Human pace, one page at a time.
- Check the token estimate in the output before feeding a page to a
  model; summarise long pages instead of dumping them.
