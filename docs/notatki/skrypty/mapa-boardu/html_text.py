"""Strip HTML to text (stdlib only) and print lines matching a regex with context.
Usage: python3 -I html_text.py <file.html> <regex> [context_chars]
"""
import sys, re, html
from html.parser import HTMLParser

class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out = []
        self.skip = 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self.skip += 1
        if tag in ("p", "br", "li", "div", "h1", "h2", "h3", "h4", "tr", "td"):
            self.out.append("\n")
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self.skip:
            self.skip -= 1
    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)

path, rx = sys.argv[1], sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
p = P()
p.feed(open(path, encoding="utf-8", errors="replace").read())
text = "".join(p.out)
text = re.sub(r"[ \t\r\f\v]+", " ", text)
lines = [l.strip() for l in text.split("\n") if l.strip()]
seen = set()
for i, l in enumerate(lines):
    if re.search(rx, l, re.I):
        block = lines[max(0, i - ctx): i + ctx + 1]
        key = "\n".join(block)
        if key in seen:
            continue
        seen.add(key)
        print("---")
        print(key[:1500])
