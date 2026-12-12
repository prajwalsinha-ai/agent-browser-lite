"""Turn raw HTML into clean text an agent can actually read.

Standard library only. Strips scripts, styles, nav, footers and other
chrome, keeps headings, paragraphs, list items and links, and estimates
the token cost so an agent knows what feeding this page to a model
would burn before it does it.
"""

import re
from html.parser import HTMLParser

_SKIP = {"script", "style", "noscript", "svg", "nav", "footer",
         "header", "aside", "form", "button", "select", "textarea"}
_BLOCK = {"p", "div", "section", "article", "main", "li", "tr",
          "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre"}


class _Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ""
        self._in_title = False
        self._skip_depth = 0
        self._link = None
        self.parts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag in _SKIP:
            self._skip_depth += 1
        if tag == "a" and attrs.get("href"):
            self._link = [attrs["href"], ""]
        if tag in ("h1", "h2", "h3"):
            self.parts.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in _BLOCK:
            self.parts.append("\n")
        elif tag == "br":
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in _SKIP and self._skip_depth:
            self._skip_depth -= 1
        if tag == "a" and self._link:
            href, text = self._link
            text = text.strip()
            if text:
                self.links.append({"text": text, "href": href})
            self._link = None

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self._skip_depth:
            return
        text = re.sub(r"\s+", " ", data)
        if text.strip():
            self.parts.append(text)
        if self._link is not None:
            self._link[1] += data


def estimate_tokens(text):
    """Rough context cost: about 4 characters per token for English."""
    return max(1, len(text) // 4)


def extract(html):
    """Return {title, text, links, tokens} from raw HTML."""
    parser = _Extractor()
    parser.feed(html)
    text = "".join(parser.parts)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = "\n".join(line.strip() for line in text.splitlines())
    text = text.strip()
    return {
        "title": parser.title.strip(),
        "text": text,
        "links": parser.links,
        "tokens": estimate_tokens(text),
    }
