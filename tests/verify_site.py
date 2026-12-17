#!/usr/bin/env python3
"""Static checks for the personal homepage. Exit 0 only when every check passes."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
CSS = ROOT / "assets" / "css" / "style.css"
JS = ROOT / "assets" / "js" / "main.js"
FAVICON = ROOT / "assets" / "img" / "favicon.svg"
README = ROOT / "README.md"

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class SiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.elements: list[tuple[str, dict[str, str]]] = []
        self.ids: list[str] = []
        self.text: list[str] = []
        self.jsonld: list[str] = []
        self._script_type: str | None = None
        self._script_buf: list[str] = []
        self._in_title = False
        self.title = ""

    def handle_starttag(self, tag, attrs):
        d = {k: (v if v is not None else "") for k, v in attrs}
        self.elements.append((tag, d))
        if "id" in d:
            self.ids.append(d["id"])
        if tag == "title":
            self._in_title = True
        if tag == "script":
            self._script_type = d.get("type", "")
            self._script_buf = []
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        d = {k: (v if v is not None else "") for k, v in attrs}
        self.elements.append((tag, d))
        if "id" in d:
            self.ids.append(d["id"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script":
            if self._script_type == "application/ld+json":
                self.jsonld.append("".join(self._script_buf))
            self._script_type = None
        if tag in VOID:
            return
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        else:
            self.errors.append(f"unexpected </{tag}> (open: {self.stack[-3:]})")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._script_type is not None:
            self._script_buf.append(data)
            return
        if self.stack and self.stack[-1] != "style":
            self.text.append(data)


CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def raw_html() -> str:
    assert INDEX.is_file(), "index.html is missing"
    return read(INDEX)


def parsed() -> SiteParser:
    p = SiteParser()
    p.feed(raw_html())
    p.close()
    return p


@check
def files_exist():
    expected = (INDEX, CSS, JS, FAVICON, README, ROOT / ".nojekyll")
    missing = [str(p.relative_to(ROOT)) for p in expected if not p.is_file()]
    assert not missing, "missing files: " + ", ".join(missing)


@check
def html_well_formed():
    p = parsed()
    assert not p.errors, "; ".join(p.errors[:3])
    assert not p.stack, f"unclosed tags: {p.stack}"


@check
def required_content():
    raw = raw_html()
    text = re.sub(r"\s+", " ", "".join(parsed().text)).lower()
    needles = [
        "yiming zheng", "undergraduate student", "nanjing university",
        "kuang yaming honors school", "agent memory",
        "large language models", "national scholarship", "star group",
        "institute of computing technology", "research intern",
        "nov 2026 – present", "november 2026", "2024 – present",
        "research interests", "beyond academics", "internships & education",
        "shuttlecock", "national university student shuttlecock championship",
        "jiangsu provincial university student shuttlecock championship",
        "fei sun",
    ]
    missing = [n for n in needles if n not in text]
    assert not missing, f"missing text: {missing}"
    role = re.search(r'<p class="profile__role">(.*?)</p>', raw, re.S)
    assert role, "profile role block not found"
    role_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", role.group(1))).strip().lower()
    assert role_text == "undergraduate student nanjing university", f"sidebar role should be two lines only, got: {role_text!r}"
    assert "department" not in role_text, "sidebar must not list a department"
    edu = re.search(r"<h3 class=\"subhead\">Education</h3>\s*<ol class=\"timeline\">(.*?)</ol>", raw, re.S)
    assert edu, "education timeline not found"
    edu_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", edu.group(1))).strip().lower()
    assert "nanjing university" in edu_text, f"education entry missing university: {edu_text!r}"
    assert "kuang yaming honors school" in edu_text, f"education entry missing school: {edu_text!r}"
    assert "computer science and technology" in edu_text, f"education entry missing major: {edu_text!r}"
    assert "b.eng" not in edu_text, f"education entry should no longer use B.Eng. wording: {edu_text!r}"
    assert "department" not in edu_text, f"education entry must not list a department: {edu_text!r}"
    intern = re.search(
        r'<h4>Institute of Computing Technology, Chinese Academy of Sciences</h4>\s*'
        r'<span class="timeline__date">Nov 2026 – present</span>\s*</div>\s*'
        r'<p class="timeline__detail">Research Intern in STAR Group</p>',
        raw,
    )
    assert intern, "internship entry should read ICT CAS / Nov 2026 – present / Research Intern in STAR Group"
    for needle in ("mailto:yimingz866@gmail.com", "https://github.com/amant666551", "2026", "oct", "nov"):
        assert needle in raw.lower(), f"missing in raw html: {needle}"


@check
def email_reveal():
    p = parsed()
    buttons = [d for t, d in p.elements if t == "button" and d.get("id") == "email-toggle"]
    assert len(buttons) == 1, "email-toggle button missing"
    btn = buttons[0]
    assert btn.get("type") == "button", "email toggle must be type=button"
    assert btn.get("aria-expanded") == "false", "email toggle must start collapsed"
    assert btn.get("aria-controls") == "email-reveal", "email toggle must control #email-reveal"
    assert btn.get("data-user") == "yimingz866", f"data-user wrong: {btn.get('data-user')!r}"
    assert btn.get("data-domain") == "gmail.com", f"data-domain wrong: {btn.get('data-domain')!r}"
    panels = [d for t, d in p.elements if d.get("id") == "email-reveal"]
    assert len(panels) == 1, "email reveal panel missing"
    assert "hidden" in panels[0], "email panel must be hidden by default"
    assert "profile__email" in panels[0].get("class", "").split(), "email panel needs profile__email class"
    raw = raw_html()
    aside = re.search(r"<aside\b.*?</aside>", raw, re.S)
    assert aside, "profile aside missing"
    aside_html = aside.group(0).lower()
    assert "yimingz866@gmail.com" not in aside_html, "sidebar must not expose the email address in source"
    assert "mailto:" not in aside_html, "sidebar must not contain a static mailto link"
    visible = re.sub(r"\s+", " ", "".join(p.text)).lower()
    assert "yimingz866@gmail.com" not in visible, "email address must not be visible text before the button is clicked"
    css = read(CSS)
    assert re.search(r"\[hidden\]\s*\{[^}]*display:\s*none", css), "css must enforce [hidden] display none"
    assert ".btn-ghost[aria-expanded" not in css, "open state must not restyle the Email button"
    js = read(JS)
    for token in ("email-toggle", "email-reveal", "aria-expanded", "mailto:"):
        assert token in js, f"main.js missing {token}"


@check
def nav_anchors():
    p = parsed()
    dups = sorted({i for i in p.ids if p.ids.count(i) > 1})
    assert not dups, f"duplicate ids: {dups}"
    ids = set(p.ids)
    for needed in ("research", "beyond", "news", "experience", "main"):
        assert needed in ids, f"missing id #{needed}"
    anchors = [d.get("href", "") for t, d in p.elements if t == "a" and d.get("href", "").startswith("#")]
    broken = [h for h in anchors if h != "#" and h[1:] not in ids]
    assert not broken, f"broken anchors: {broken}"
    m = re.search(r"<nav\b.*?</nav>", raw_html(), re.S)
    nav_hrefs = set(re.findall(r'href="(#[^"]+)"', m.group(0))) if m else set()
    for needed in ("#research", "#news", "#experience", "#beyond"):
        assert needed in nav_hrefs, f"nav missing {needed}"
    nav_order = re.findall(r'href="(#[^"]+)"', m.group(0)) if m else []
    assert nav_order == ["#research", "#news", "#experience", "#beyond"], f"nav order wrong: {nav_order}"


@check
def links_safe():
    p = parsed()
    anchors = [d for t, d in p.elements if t == "a"]
    assert anchors, "no links found"
    for d in anchors:
        href = d.get("href", "")
        assert href, f"anchor without href: {d}"
        if href.startswith("http"):
            assert d.get("target") == "_blank", f"external link missing target=_blank: {href}"
            rel = d.get("rel", "").split()
            assert "noopener" in rel, f"external link missing rel=noopener: {href}"
    hrefs = {d.get("href", "") for d in anchors}
    assert "mailto:yimingz866@gmail.com" in hrefs, "missing mailto link"
    assert "https://github.com/Amant666551" in hrefs, "missing GitHub profile link"
    assert "https://ofey.me/" in hrefs, "missing Fei Sun homepage link"
    research = re.search(r'<section class="card" id="research".*?</section>', raw_html(), re.S)
    assert research and re.search(r'<a href="https://ofey\.me/"[^>]*>[^<]*Fei Sun</a>', research.group(0)), "Research Interests should link Fei Sun's name to https://ofey.me/"


@check
def local_assets_exist():
    p = parsed()
    refs: list[str] = []
    for t, d in p.elements:
        if t in ("a", "link"):
            refs.append(d.get("href", ""))
        elif t in ("script", "img", "source"):
            refs.append(d.get("src", ""))
    local = [r for r in refs if r and not r.startswith(("http://", "https://", "mailto:", "#"))]
    missing = []
    for r in local:
        path = (ROOT / r.split("#")[0].split("?")[0]).resolve()
        if not path.is_file():
            missing.append(r)
    assert not missing, f"missing local assets: {missing}"
    icons = [d for t, d in p.elements if t == "link" and "icon" in d.get("rel", "").split()]
    assert any(
        d.get("type") == "image/svg+xml" and d.get("href", "").split("?")[0] == "assets/img/favicon.svg" for d in icons
    ), "favicon link missing"


@check
def head_meta():
    p = parsed()
    html = [d for t, d in p.elements if t == "html"]
    assert html and html[0].get("lang") == "en", "html lang must be en"
    assert len([d for t, d in p.elements if t == "title"]) == 1, "expected exactly one <title>"
    assert "Yiming Zheng" in p.title, f"bad title: {p.title!r}"
    metas: dict[str, str] = {}
    for t, d in p.elements:
        if t == "meta":
            key = d.get("name") or d.get("property")
            if key:
                metas[key] = d.get("content", "")
    assert metas.get("description", "").strip(), "meta description empty"
    assert "width=device-width" in metas.get("viewport", ""), "viewport meta missing"
    for k in ("og:title", "og:description", "og:url", "og:type"):
        assert metas.get(k, "").strip(), f"missing meta {k}"
    assert metas.get("og:type") == "website", "og:type must be website"
    canon = [d.get("href") for t, d in p.elements if t == "link" and d.get("rel") == "canonical"]
    assert canon == ["https://amant666551.github.io/"], f"canonical wrong: {canon}"


@check
def jsonld_person():
    p = parsed()
    assert p.jsonld, "no JSON-LD block"
    for blob in p.jsonld:
        data = json.loads(blob)
        if isinstance(data, dict) and data.get("@type") == "Person" and data.get("name") == "Yiming Zheng":
            return
    raise AssertionError("JSON-LD Person for Yiming Zheng missing")


@check
def css_system():
    css = read(CSS)
    needles = [
        "prefers-color-scheme", "prefers-reduced-motion: reduce", "prefers-reduced-motion: no-preference",
        "--bg:", "--card:", "--text:", "--accent:",
        "max-width: 920px", "max-width: 480px", ":focus-visible", "scroll-margin-top",
        "overflow-wrap", "system-ui", "Georgia", "ui-monospace",
    ]
    missing = [n for n in needles if n not in css]
    assert not missing, f"css missing: {missing}"
    assert re.search(r"--bg:\s*#f4f6f8", css), "light --bg token mismatch"
    assert re.search(r"--bg:\s*#0e1319", css), "dark --bg token mismatch"
    assert "@keyframes" in css, "reveal animation missing"


@check
def heading_typography():
    css = read(CSS)

    def block(selector: str) -> str:
        m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", css)
        assert m, f"css rule not found: {selector}"
        return m.group(1)

    h2 = block(".card__head h2")
    assert "var(--font-serif)" in h2, "section titles should use the serif display font"
    size = re.search(r"font-size:\s*([\d.]+)rem", h2)
    assert size and float(size.group(1)) >= 1.25, f"section titles should be at least 1.25rem, got {size.group(1) if size else None}"
    h4 = block(".timeline__row h4")
    assert "var(--font-serif)" not in h4, "timeline entry titles should keep the sans font"
    assert re.search(r"font-size:\s*0\.98rem", h4), "timeline entry titles should keep their original size"
    row = block(".timeline__row")
    assert "grid-template-columns" in row, "timeline rows should keep the date aligned with the title's first line"
    raw = raw_html()
    assert "family=Newsreader" in raw, "Newsreader font link missing"
    assert "0,6..72,500" in raw, "Newsreader 500 weight missing from font link"


@check
def portrait_and_favicon():
    p = parsed()
    imgs = [d for t, d in p.elements if t == "img" and "profile__avatar" in d.get("class", "").split()]
    assert len(imgs) == 1, "profile avatar img missing"
    avatar = imgs[0]
    assert avatar.get("src") == "assets/img/portrait.jpg", f"avatar src wrong: {avatar.get('src')!r}"
    assert avatar.get("alt", "").strip(), "avatar img needs alt text"
    w_attr, h_attr = avatar.get("width", ""), avatar.get("height", "")
    assert w_attr.isdigit() and h_attr.isdigit() and int(w_attr) < int(h_attr), f"avatar should keep the rectangular portrait ratio, got {w_attr}x{h_attr}"
    css = read(CSS)
    avatar_blocks = re.findall(r"img\.profile__avatar\s*\{([^}]*)\}", css)
    assert len(avatar_blocks) >= 3, f"expected base and responsive avatar overrides, got {len(avatar_blocks)}"
    for blk in avatar_blocks:
        assert "height: auto" in blk, f"portrait avatar must keep auto height (rectangular), got: {blk.strip()}"
    assert "aspect-ratio" in avatar_blocks[0], "base avatar rule should pin the portrait aspect ratio"
    portrait = ROOT / "assets/img/portrait.jpg"
    assert portrait.is_file() and portrait.stat().st_size > 5000, "portrait.jpg missing or too small"
    raw = raw_html()
    assert 'aria-label="Monogram YZ"' not in raw, "monogram avatar should be replaced by the photo"
    assert 'href="assets/img/favicon.svg?v=2"' in raw, "favicon link should be cache-busted to v2"
    fav = read(FAVICON)
    assert ">YZ<" not in fav, "favicon should be the redesigned name mark, not the old plain YZ monogram"
    assert "italic" in fav and "Georgia" in fav and "<path" in fav, "favicon should be an italic serif mark with a flourish"
    assert "linearGradient" in fav, "favicon should use the gradient seal background"


@check
def beyond_gallery():
    raw = raw_html()
    order = [raw.find('id="research"'), raw.find('id="news"'), raw.find('id="experience"'), raw.find('id="beyond"')]
    assert all(i >= 0 for i in order), f"section ids missing: {order}"
    assert order == sorted(order), "Beyond Academics must be the last section"
    p = parsed()
    buttons = [d for t, d in p.elements if t == "button" and d.get("id") == "beyond-toggle"]
    assert len(buttons) == 1, "beyond-toggle button missing"
    btn = buttons[0]
    assert btn.get("type") == "button", "beyond toggle must be type=button"
    assert btn.get("aria-expanded") == "false", "Beyond section must start collapsed"
    assert btn.get("aria-controls") == "beyond-gallery-panel", "beyond toggle must control #beyond-gallery-panel"
    bodies = [d for t, d in p.elements if d.get("id") == "beyond-body"]
    assert len(bodies) == 1, "beyond-body missing"
    assert "hidden" not in bodies[0], "Beyond paragraph should be visible by default"
    panels = [d for t, d in p.elements if d.get("id") == "beyond-gallery-panel"]
    assert len(panels) == 1, "beyond-gallery-panel missing"
    assert "hidden" in panels[0], "gallery panel must be hidden by default"
    assert "gallery" in panels[0].get("class", "").split(), "gallery panel needs the gallery class"
    assert re.search(r'id="beyond-body">\s*<p>', raw), "Beyond paragraph must sit directly in the visible card body"
    beyond = re.search(r'<section\b[^>]*id="beyond".*?</section>', raw, re.S)
    assert beyond, "beyond section missing"
    tags = re.findall(r'<img\b[^>]*src="assets/img/beyond/[^"]+"[^>]*>', beyond.group(0))
    srcs = [re.search(r'src="([^"]+)"', t).group(1) for t in tags]
    assert srcs == [f"assets/img/beyond/0{i}.jpg" for i in (1, 2, 3, 4)], f"gallery images or order wrong: {srcs}"
    for tag in tags:
        assert re.search(r'alt="[^"]{10,}"', tag), f"gallery image needs descriptive alt: {tag[:70]}"
        assert 'loading="lazy"' in tag, f"gallery image should lazy-load: {tag[:70]}"
    for rel in srcs:
        path = ROOT / rel
        assert path.is_file() and path.stat().st_size > 5000, f"missing or tiny gallery image: {rel}"
    assert re.search(r'<ul class="gallery__track" id="beyond-gallery"[^>]*tabindex="0"', raw), "gallery track should be focusable"
    css = read(CSS)
    for token in ("scroll-snap-type", "overflow-x: auto", ".gallery__nav", ".gallery__item", ".card__toggle"):
        assert token in css, f"css missing {token}"
    js = read(JS)
    for token in ("beyond-toggle", "beyond-gallery-panel", "beyond-gallery", "scrollBy", "gallery__item"):
        assert token in js, f"main.js missing {token}"


@check
def colorful_tones():
    css = read(CSS)
    raw = raw_html()
    for tone in ("research", "news", "experience", "beyond"):
        fg = f"--tone-{tone}:"
        soft = f"--tone-{tone}-soft:"
        assert css.count(fg) >= 3, f"expected light and both dark definitions of {fg}, got {css.count(fg)}"
        assert css.count(soft) >= 3, f"expected light and both dark definitions of {soft}, got {css.count(soft)}"
        assert re.search(rf"#{tone} \{{\s*--tone: var\(--tone-{tone}\)", css), f"section #{tone} should map to its tone"
    icon = re.search(r"\.card__icon\s*\{([^}]*)\}", css)
    assert icon and "var(--tone" in icon.group(1) and "var(--tone-soft" in icon.group(1), ".card__icon should use the section tone"
    assert len(re.findall(r'<span class="card__icon" aria-hidden="true">', raw)) == 4, "each card head should wrap its icon in a tone tile"
    assert '<svg class="card__icon"' not in raw, "icons should sit inside span.card__icon tiles"
    research = re.search(r'<section class="card" id="research".*?</section>', raw, re.S).group(0)
    assert "honored" in research.lower() and "privilege" in research.lower(), "Research Interests should sound honored about the internship"
    beyond = re.search(r'<section\b[^>]*id="beyond".*?</section>', raw, re.S).group(0)
    for emoji in ("💪", "🥈", "🥇", "🎉", "✨"):
        assert emoji in beyond, f"Beyond Academics should include {emoji}"


@check
def js_behavior():
    if not JS.is_file():
        raise AssertionError("assets/js/main.js is missing")
    r = subprocess.run(["node", "--check", str(JS)], capture_output=True, text=True)
    assert r.returncode == 0, f"node --check failed: {r.stderr.strip()[:200]}"
    js = read(JS)
    for token in ("requestAnimationFrame", "addEventListener", "localStorage", "theme"):
        assert token in js, f"main.js missing {token}"
    p = parsed()
    scripts = [(d.get("src", ""), d) for t, d in p.elements if t == "script" and d.get("src")]
    assert len(scripts) == 1, f"expected one external script, got {[s for s, _ in scripts]}"
    assert scripts[0][0] == "assets/js/main.js", f"unexpected script src: {scripts[0][0]}"
    assert "defer" in scripts[0][1], "main.js must be deferred"
    external = [d for t, d in p.elements if t == "script" and d.get("src", "").startswith("http")]
    assert not external, "external script not allowed"


@check
def accessibility_basics():
    p = parsed()
    h1s = [d for t, d in p.elements if t == "h1"]
    assert len(h1s) == 1, f"expected exactly one h1, got {len(h1s)}"
    assert any(t == "a" and d.get("href") == "#main" for t, d in p.elements), "skip link missing"
    toggle = [d for t, d in p.elements if t == "button" and d.get("id") == "theme-toggle"]
    assert toggle and toggle[0].get("aria-label", "").strip(), "theme toggle missing aria-label"
    raw = raw_html()
    for m in re.finditer(r"<a\b([^>]*)>(.*?)</a>", raw, re.S):
        attrs, inner = m.group(1), m.group(2)
        if "<svg" in inner and not re.sub(r"<[^>]+>", "", inner).strip():
            assert 'aria-label="' in attrs, f"icon-only link missing aria-label: {attrs.strip()[:80]}"
    for m in re.finditer(r"<img\b([^>]*)>", raw):
        assert 'alt="' in m.group(1), "img missing alt"


@check
def no_placeholders():
    raw = raw_html().lower()
    for bad in ("todo", "fixme", "lorem ipsum"):
        assert bad not in raw, f"placeholder found: {bad}"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    passed = 0
    for fn in CHECKS:
        try:
            fn()
        except AssertionError as exc:
            print(f"FAIL {fn.__name__}: {exc}")
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL {fn.__name__}: {type(exc).__name__}: {exc}")
        else:
            passed += 1
            print(f"PASS {fn.__name__}")
    print(f"{passed}/{len(CHECKS)} checks passed")
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
