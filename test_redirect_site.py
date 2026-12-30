import tempfile
import unittest
import json
from pathlib import Path
from redirect_site import build, redirect_page, safe_path, HERE, TARGET

class RedirectTests(unittest.TestCase):
    def test_routes(self):
        routes = json.loads((HERE / "redirect_routes.json").read_text(encoding="utf-8"))
        self.assertEqual(len(routes), 998)
        self.assertEqual(routes["index.html"], "index.html")
        self.assertEqual(routes["test.html"], "index.html")
        self.assertEqual(sum(a != b for a, b in routes.items()), 1)
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "site"
            build(out)
            self.assertEqual(len(list(out.rglob("*.html"))), 999)
            self.assertEqual(len(list(out.rglob("*.json"))), 0)
            for source, target in routes.items():
                content = out.joinpath(*safe_path(source).parts).read_text(encoding="utf-8")
                self.assertEqual(content, redirect_page(target))
                self.assertIn("location.search + location.hash", content)
            self.assertIn(TARGET, (out/"404.html").read_text(encoding="utf-8"))
            with self.assertRaises(FileExistsError): build(out)

    def test_paths(self):
        for path in ("../index.html", "/index.html", "x/../index.html", "x\\index.html", "C:/index.html", "https://example.org/a.html", "x.json"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                safe_path(path)
        self.assertNotIn("example.org", redirect_page("index.html"))

if __name__ == "__main__":
    unittest.main()

