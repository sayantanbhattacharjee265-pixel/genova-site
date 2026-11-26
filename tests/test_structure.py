"""The deploy folder stays clean, and public/*.html is never out of date with src/."""
import filecmp
import re
import shutil
import subprocess
import sys

from helpers import PROJECT, PUBLIC

ALLOWED = re.compile(r"^(?:[a-z0-9-]+/)*[a-z0-9-]+\.html$|^robots\.txt$|^sitemap\.xml$"
                     r"|^assets/(?:css|js|fonts|images)/(?:[a-z0-9-]+/)*[a-z0-9.-]+$")
SAFE_NAME = re.compile(r"^[a-z0-9][a-z0-9.-]*$")


def public_files():
    return sorted(p.relative_to(PUBLIC).as_posix() for p in PUBLIC.rglob("*")
                  if p.is_file() and p.name != ".DS_Store")


def test_public_only_holds_site_files():
    bad = [f for f in public_files() if not ALLOWED.match(f)]
    assert bad == [], "unexpected files in public/"


def test_no_spaces_or_capitals_in_names():
    bad = [p.relative_to(PUBLIC).as_posix() for p in PUBLIC.rglob("*")
           if p.name != ".DS_Store" and not SAFE_NAME.match(p.name)]
    assert bad == []


def test_public_is_up_to_date_with_build(tmp_path):
    """Build into a temp copy and compare. Fails if src/ or CSS/JS changed without `python3 build.py`."""
    shutil.copy(PROJECT / "build.py", tmp_path)
    shutil.copytree(PROJECT / "src", tmp_path / "src")
    shutil.copytree(PUBLIC / "assets", tmp_path / "public" / "assets")
    subprocess.run([sys.executable, str(tmp_path / "build.py")], check=True, capture_output=True)
    built = sorted(p.relative_to(tmp_path / "public").as_posix()
                   for p in (tmp_path / "public").rglob("*")
                   if p.is_file() and not p.relative_to(tmp_path / "public").as_posix().startswith("assets/"))
    stale = [f for f in built if not (PUBLIC / f).exists()
             or not filecmp.cmp(tmp_path / "public" / f, PUBLIC / f, shallow=False)]
    assert stale == [], "public/ is out of date: run python3 build.py"
    extra = [f for f in public_files() if not f.startswith("assets/") and f not in built]
    assert extra == [], "pages in public/ with no source in src/pages/"


def test_netlify_no_cache_covers_every_page():
    """Every HTML page must be revalidated (see netlify.toml), or updates reach visitors late."""
    toml = (PROJECT / "netlify.toml").read_text()
    patterns = re.findall(r'for = "([^"]+)"\s*\n\s*\[headers\.values\]\s*\n\s*Cache-Control = "no-cache"', toml)
    def covered(path):
        return any(p == "/" + path or (p.endswith("/*") and ("/" + path).startswith(p[:-1])) for p in patterns)
    missing = [f for f in public_files() if f.endswith(".html") and not covered(f)]
    assert missing == []


def test_public_urls_are_clean_www_urls():
    """Sitemap, canonical and og:url use the URLs the host serves: www, no .html (Netlify serves /about)."""
    found = re.findall(r"<loc>([^<]+)</loc>", (PUBLIC / "sitemap.xml").read_text())
    for page in PUBLIC.glob("*.html"):
        found += re.findall(r'(?:rel="canonical" href|property="og:url" content)="([^"]+)"', page.read_text())
    assert found
    bad = [u for u in found if not u.startswith("https://www.genovaltd.com/") or u.endswith(".html")]
    assert bad == []


def test_csp_is_strict_and_same_on_every_host():
    """Both deploy/ configs send one strict Content-Security-Policy with no 'unsafe-' escape hatches.
    netlify.toml sends the same policy, plus 'unsafe-inline' for the free-plan Netlify badge only."""
    def csps(name):
        return set(re.findall(r'Content-Security-Policy"? =? ?"([^"]+)"', (PROJECT / name).read_text()))
    strict = csps("deploy/apache.htaccess")
    assert len(strict) == 1 and "unsafe-" not in next(iter(strict))
    assert csps("deploy/nginx.conf.example") == strict
    netlify = {c.replace(" 'unsafe-inline'", "") for c in csps("netlify.toml")}
    assert netlify == strict


def test_colours_only_come_from_tokens():
    """Brand rule: no colour outside the palette. Every hex colour lives in tokens.css;
    other stylesheets use var(--…) (rgba() shadows and focus rings of palette colours are fine)."""
    bad = []
    for css in sorted((PUBLIC / "assets" / "css").rglob("*.css")):
        if css.name == "tokens.css":
            continue
        text = re.sub(r"url\(\"data:[^\"]*\"\)", "", css.read_text())  # inline SVG textures
        bad += [f"{css.name}: {m}" for m in re.findall(r"#[0-9a-fA-F]{3,8}\b", text)]
    assert bad == []


def test_images_are_web_ready():
    """Uploads stay fast: at most 400 KB and 2000px wide (tools/prepare_image.py makes this easy)."""
    from PIL import Image
    bad = []
    for img in sorted((PUBLIC / "assets" / "images").rglob("*")):
        if img.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        kb, width = img.stat().st_size // 1024, Image.open(img).width
        if kb > 400 or width > 2000:
            bad.append(f"{img.relative_to(PUBLIC)}: {width}px, {kb} KB")
    assert bad == []


def test_img_sizes_match_the_files():
    """width/height in the HTML must have the file's shape, or the page jumps while loading.
    (A logo may be stored larger than it is shown, so the shape is compared, not the pixels.)"""
    from PIL import Image
    bad = []
    for page in sorted((PROJECT / "src").rglob("*.html")):
        for tag in re.findall(r"<img\b[^>]*>", page.read_text()):
            src = re.search(r'src="(?:\{\{root\}\})?([^"]+)"', tag).group(1)
            w, h = re.search(r'width="(\d+)"', tag), re.search(r'height="(\d+)"', tag)
            if not (w and h):
                bad.append(f"{page.name}: {src} has no width/height")
                continue
            real = Image.open(PUBLIC / src).size
            if abs(int(w.group(1)) / int(h.group(1)) - real[0] / real[1]) > 0.01:
                bad.append(f"{page.name}: {src} says {w.group(1)}×{h.group(1)}, file is {real[0]}×{real[1]}")
    assert bad == []
