"""Fast offline checks for site navigation, teaching links and XML sitemap."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote, urljoin, quote
from xml.etree import ElementTree as ET
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE_PATH = "/Taha-Android-V2/"
SITE_ORIGIN = "https://taha20054ta10-prog.github.io"
ISSUES = []

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attrs_found = []
        self.robots = ""
        self.canonical = ""
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("name", "").lower() == "robots":
            self.robots = attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href", "")
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.attrs_found.append((tag, attr, attrs[attr]))

def local_target(value, page):
    value = value.strip()
    if not value or value.startswith('#'):
        return None
    parsed = urlsplit(value)
    if not parsed.path:
        return None
    source_url = SITE_ORIGIN + SITE_PATH + quote(page.relative_to(ROOT).as_posix())
    resolved = urlsplit(urljoin(source_url, value))
    if resolved.scheme not in ('http', 'https') or resolved.netloc.lower() != urlsplit(SITE_ORIGIN).netloc:
        return None
    if not resolved.path.startswith(SITE_PATH):
        if parsed.scheme or parsed.netloc or parsed.path.startswith('/'):
            return None  # Same-host paths outside this project belong to other sites.
        return ROOT.parent / '__outside_project__'
    target = (ROOT / unquote(resolved.path[len(SITE_PATH):])).resolve()
    if target.is_dir():
        return target / 'index.html'
    return target

INDEXED = {}
PAGES = sorted(ROOT.rglob("*.html"))
for path in PAGES:
    # Only public site pages (not generated cache/third-party templates).
    if ".git" in path.parts:
        continue
    parser = PageParser()
    try:
        parser.feed(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        ISSUES.append(f"{path.relative_to(ROOT)}: invalid UTF-8")
        continue
    if "noindex" not in parser.robots.lower():
        INDEXED[path.relative_to(ROOT).as_posix()] = parser.canonical
    for tag, attr, value in parser.attrs_found:
        target = local_target(value, path)
        if target is not None and (not target.is_relative_to(ROOT) or not target.is_file()):
            ISSUES.append(f"{path.relative_to(ROOT)}: missing {attr}={value}")
namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
urls = []
map_pages = []
seen_maps = set()
for node in sitemap.findall(f"{namespace}sitemap/{namespace}loc"):
    map_url = node.text
    map_path = local_target(map_url, ROOT / "sitemap.xml")
    if not map_path or not map_path.is_file() or map_path.suffix != ".xml" or map_url in seen_maps:
        ISSUES.append(f"Invalid or repeated child sitemap: {map_url}")
        continue
    seen_maps.add(map_url)
    child = ET.parse(map_path).getroot()
    if child.tag != f"{namespace}urlset":
        ISSUES.append(f"Child sitemap must contain a urlset: {map_url}")
    map_pages.extend(child.findall(f"{namespace}url/{namespace}loc"))
for node in map_pages:
    link = (node.text or "").strip()
    parsed = urlsplit(link)
    if parsed.scheme != "https" or parsed.netloc != "taha20054ta10-prog.github.io" or not parsed.path.startswith(SITE_PATH):
        ISSUES.append(f"Invalid sitemap URL: {link}")
        continue
    name = unquote(parsed.path[len(SITE_PATH):]) or "index.html"
    urls.append(name)
    if not (ROOT / name).is_file():
        ISSUES.append(f"Sitemap points to absent file: {name}")
    if name.endswith(".html") and name not in INDEXED:
        ISSUES.append(f"Sitemap includes a noindex page: {name}")
    if INDEXED.get(name) and INDEXED[name] != link:
        ISSUES.append(f"Sitemap URL differs from canonical: {link}")
if len(urls) != len(set(urls)):
    ISSUES.append("Duplicate sitemap entries")
for required in ["ads.html", "library.html", "video-all-grades.html", "about.html", "contact.html", "privacy.html", "copyright.html", "study-practice.html"]:
    if required not in urls:
        ISSUES.append(f"Public page missing from sitemap: {required}")
if ISSUES:
    for problem in ISSUES[:100]:
        print(problem)
    print(f"FAIL: {len(ISSUES)} issue(s) across {len(PAGES)} HTML pages")
    sys.exit(1)
print(f"PASS: {len(PAGES)} HTML pages; {len(urls)} sitemap entries; local links and assets valid")
