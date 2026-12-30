
"""Build the last legacy Pages deployment: HTML redirects only, no venue data."""
import argparse
import html
import json
from pathlib import Path, PurePosixPath
from urllib.parse import quote

TARGET = "https://cisey.github.io/yemek/"
HERE = Path(__file__).resolve().parent

def safe_path(value):
    if not isinstance(value, str) or not value.endswith(".html"):
        raise ValueError("Expected HTML path")
    if "\\" in value or ":" in value or any(p in ("", ".", "..") for p in value.split("/")):
        raise ValueError("Unsafe path")
    return PurePosixPath(value)

def redirect_page(path):
    safe_path(path)
    target = TARGET if path == "index.html" else TARGET + quote(path, safe="/")
    escaped = html.escape(target, quote=True)
    # A constant verified target only. Preserve original query/fragment in JS.
    # No user-provided pathname is interpolated or used as a destination.
    return f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{escaped}">
<title>Yemek Atlası'na taşındı</title>
<script>location.replace({json.dumps(target)} + location.search + location.hash);</script>
<meta http-equiv="refresh" content="0;url={escaped}">
</head><body><main><h1>Yemek Atlası yeni adresinde</h1>
<p>Bu eski rehber artık güncellenmiyor.</p>
<p><a href="{escaped}">Güncel sayfayı aç</a></p></main></body></html>
"""

def build(destination):
    dest = Path(destination)
    if dest.exists():
        raise FileExistsError(f"Use an empty, new output folder: {dest}")
    routes = json.loads((HERE/"redirect_routes.json").read_text(encoding="utf-8"))
    if routes.get("index.html") != "index.html":
        raise ValueError("Missing home redirect")
    for source, target in routes.items():
        safe_path(source)
        safe_path(target)
    dest.mkdir(parents=True)
    for source, target in {**routes, "404.html": "index.html"}.items():
        file = dest.joinpath(*safe_path(source).parts)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(redirect_page(target), encoding="utf-8")
    (dest/"robots.txt").write_text(f"User-agent: *\nSitemap: {TARGET}sitemap.xml\n",encoding="utf-8")
    (dest/".nojekyll").touch()
    assert len(list(dest.rglob("*.html"))) == len(routes) + 1
    print(f"Redirects verified: {len(routes)} known HTML routes + 404 fallback; no venue data published.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cikti", required=True)
    build(parser.parse_args().cikti)

