"""Tests for agent-browser-lite. Browser tests use the local demo page."""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extract import estimate_tokens, extract

REPO = os.path.dirname(os.path.abspath(__file__))
DEMO = "file://" + os.path.join(REPO, "examples", "demo.html")
DEMO_HTML = open(os.path.join(REPO, "examples", "demo.html"),
                 encoding="utf-8").read()


def test_extract_keeps_content_drops_chrome():
    result = extract(DEMO_HTML)
    assert result["title"] == "Demo Store - Agent Browser Test"
    assert "Agent Widget costs 49 dollars" in result["text"]
    assert "# Demo Store" in result["text"]
    assert "tracker" not in result["text"]       # script stripped
    assert "Copyright noise" not in result["text"]  # footer stripped
    assert "Big sale banner" not in result["text"]  # header stripped
    assert result["tokens"] > 0


def test_extract_links():
    result = extract(DEMO_HTML)
    texts = [link["text"] for link in result["links"]]
    assert "View the Agent Widget" in texts
    assert "About us" in texts


def test_estimate_tokens():
    assert estimate_tokens("a" * 400) == 100
    assert estimate_tokens("") == 1


playwright = pytest.importorskip("playwright.sync_api")


@pytest.fixture(scope="module")
def browser():
    from browser import AgentBrowser
    with AgentBrowser() as b:
        yield b


def test_open_reads_clean_text(browser):
    result = browser.open(DEMO)
    assert result["title"].startswith("Demo Store")
    assert "ships worldwide" in result["text"]


def test_elements_lists_controls_by_label(browser):
    browser.open(DEMO)
    labels = {(e["kind"], e["label"]) for e in browser.elements()}
    assert ("button", "Subscribe") in labels
    assert ("link", "View the Agent Widget") in labels


def test_fill_and_click_by_label(browser):
    browser.open(DEMO)
    assert browser.fill("Email address", "agent@example.com")
    result = browser.click("Subscribe")
    assert "Subscribed!" in result["text"]


def test_click_missing_label_raises(browser):
    browser.open(DEMO)
    with pytest.raises(LookupError):
        browser.click("Nonexistent Button XYZ")


def test_screenshot(browser, tmp_path):
    browser.open(DEMO)
    path = str(tmp_path / "shot.png")
    browser.screenshot(path)
    assert os.path.getsize(path) > 0
