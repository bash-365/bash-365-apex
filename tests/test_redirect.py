"""Both pages send a visitor to www.bash-365.com, with and without JavaScript."""

import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = "https://www.bash-365.com"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags, self.script, self._in_script = [], "", False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self._in_script = tag == "script"

    def handle_endtag(self, tag):
        self._in_script = False

    def handle_data(self, data):
        if self._in_script:
            self.script += data


class Redirect(unittest.TestCase):
    def test_every_page_redirects(self):
        for name in ("index.html", "404.html"):
            with self.subTest(page=name):
                page = Page(ROOT / name)
                self.assertIn(("link", {"rel": "canonical", "href": TARGET + "/"}), page.tags)
                self.assertIn(("meta", {"http-equiv": "refresh", "content": f"0; url={TARGET}/"}), page.tags)
                self.assertIn(("a", {"href": TARGET + "/"}), page.tags)
                self.assertIn(
                    f"location.replace('{TARGET}' + location.pathname + location.search + location.hash)", page.script
                )

    def test_the_apex_domain_is_the_one_served(self):
        self.assertEqual((ROOT / "CNAME").read_text(encoding="utf-8").strip(), "bash-365.com")


if __name__ == "__main__":
    unittest.main()
