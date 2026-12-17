# Personal Homepage (Card deck) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship a single-page, English, static academic homepage for Yiming Zheng at https://amant666551.github.io in the "Card deck" direction.

**Architecture:** Hand-written static site — one `index.html`, one stylesheet, one small progressive-enhancement script, one SVG favicon. No build step. A stdlib-only Python script (`tests/verify_site.py`) checks content, structure, links, meta and CSS/JS invariants.

**Tech Stack:** HTML5, CSS custom properties + grid/flex, vanilla JS, inline SVG icons, Google Fonts (Inter, Newsreader, JetBrains Mono) with system fallbacks, Python 3 stdlib for verification, git + GitHub Pages for hosting.

**Spec:** `docs/superpowers/specs/homepage-design.md`

## Global Constraints

- English site, `<html lang="en">`, plain academic tone; content facts verbatim from the spec, no embellishment.
- No frameworks, no build step, no external JS; only external requests are Google Fonts.
- All content present in raw HTML (must work with JS disabled).
- External links: `target="_blank" rel="noopener"`.
- Facts: Yiming Zheng · Undergraduate Student · Nanjing University · Department of Computer Science and Technology · class of 2024 · interests: agent memory, large language models · News (Oct 2026): National Scholarship; research intern, STAR Group, ICT, CAS · email `yimingz866@gmail.com` · GitHub `https://github.com/Amant666551` · monogram "YZ" placeholder · no publications yet.
- Colour tokens light / dark: bg `#f4f6f8` / `#0e1319`; card `#ffffff` / `#161d26`; text `#1b2430` / `#e6ebf1`; muted `#5c6b7a` / `#8d9aab`; line `#e3e8ee` / `#26303c`; accent `#1e4b7a` / `#8ab4e3`.
- Card radius 14px; max-width 1120px; columns 320px + 1fr, gap 24px; breakpoints 920px, 560px (topbar), 480px.
- Commit messages end with `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- Never commit `.ref/`, `.superpowers/`, `.claude/`.

## Review Focus

1. Theme: stored `light`/`dark` applied before first paint (inline head script); `auto` removes `data-theme` so `prefers-color-scheme` takes over; no flash.
2. Google Fonts unavailable: page stays readable via fallbacks `system-ui`, `Georgia`, `ui-monospace`.
3. 360–390px screens: `yimingz866@gmail.com` wraps and nothing scrolls horizontally.
4. Anchor nav `#about/#news/#experience` lands with headers clear of the sticky 60px topbar (`scroll-margin-top`).
5. JS disabled: all content visible (reveal animation is pure CSS inside `prefers-reduced-motion: no-preference`), footer `#year` has static fallback `2026`.

---

### Task 1: Scaffold + verification harness (red)

**Files:** Create `.gitignore`, `.nojekyll`, `tests/verify_site.py`

**Interfaces:** `python tests/verify_site.py` prints `PASS <name>` / `FAIL <name>: <reason>` per check, ends with `N/M checks passed`, exit 0 only if all pass. Check functions: `files_exist`, `html_well_formed`, `required_content`, `nav_anchors`, `links_safe`, `local_assets_exist`, `head_meta`, `jsonld_person`, `css_system`, `js_behavior`, `accessibility_basics`, `no_placeholders`.

- [ ] `git init -b main`; write `.gitignore` (`.ref/`, `.superpowers/`, `.claude/`, `__pycache__/`, `.DS_Store`, `Thumbs.db`) and empty `.nojekyll`.
- [ ] Write `tests/verify_site.py` (stdlib `html.parser`, `pathlib`, `subprocess`, `json`, `re`):
  - `files_exist`: index.html, assets/css/style.css, assets/js/main.js, assets/img/favicon.svg, README.md, .nojekyll.
  - `html_well_formed`: tag stack balanced, void tags ignored, no unexpected close tags.
  - `required_content`: visible text (case-insensitive) contains `yiming zheng`, `undergraduate student`, `nanjing university`, `department of computer science and technology`, `agent memory`, `large language models`, `national scholarship`, `star group`, `institute of computing technology`, `research intern`, `oct`, `2026`, `oct 2026 – present`, `2024 – present`; raw HTML contains `mailto:yimingz866@gmail.com` and `https://github.com/Amant666551`.
  - `nav_anchors`: ids unique; `about`, `news`, `experience`, `main` exist; every `a[href^="#"]` resolves; nav links to `#about`, `#news`, `#experience`.
  - `links_safe`: every `<a>` has href; http(s) links have `target="_blank"` and `noopener` in rel; GitHub profile URL exact.
  - `local_assets_exist`: every local `href`/`src` resolves to a file; favicon link `rel="icon" type="image/svg+xml"` present.
  - `head_meta`: `lang="en"`; one `<title>` containing `Yiming Zheng`; meta description non-empty; canonical `https://amant666551.github.io/`; og:title/description/type(`website`)/url; viewport contains `width=device-width`.
  - `jsonld_person`: an `application/ld+json` script parses to `@type == "Person"` and `name == "Yiming Zheng"`.
  - `css_system`: style.css contains `prefers-color-scheme`, `prefers-reduced-motion: reduce`, `prefers-reduced-motion: no-preference`, `--bg:`, `--card:`, `--text:`, `--accent:`, `max-width: 920px`, `max-width: 480px`, `:focus-visible`, `scroll-margin-top`, `overflow-wrap`, `system-ui`, `Georgia`, `ui-monospace`.
  - `js_behavior`: `node --check assets/js/main.js` exits 0; file mentions `IntersectionObserver`, `localStorage`, `theme`; index.html loads exactly one external script (`assets/js/main.js`, `defer`) and no `script[src^="http"]`.
  - `accessibility_basics`: exactly one `<h1>`; skip link `a[href="#main"]`; `#theme-toggle` has `aria-label`; every `<a>` with empty text has `aria-label`; every `<img>` has `alt`.
  - `no_placeholders`: raw index.html lacks `TODO`, `FIXME`, `lorem ipsum`.
- [ ] Run `python tests/verify_site.py` → expect FAIL (missing index.html), exit 1; commit.

### Task 2: `index.html` + `favicon.svg`

**Files:** Create `index.html`, `assets/img/favicon.svg`

**Interfaces:** DOM ids `top`, `main`, `about`, `news`, `experience`, `year`, `theme-toggle`; classes `skip-link`, `topbar`, `topbar__inner`, `topbar__brand`, `topbar__nav`, `topbar__actions`, `icon-btn`, `theme-toggle__label`, `layout`, `profile`, `profile__head`, `profile__avatar`, `profile__meta`, `profile__name`, `profile__role`, `profile__email`, `profile__links`, `btn-ghost`, `content`, `card`, `card__head`, `card__icon`, `card__body`, `tags`, `subhead`, `news-year`, `news-year__label`, `news-list`, `news-list__month`, `timeline`, `timeline__item`, `timeline__row`, `timeline__date`, `timeline__detail`, `footer`.

- [ ] Verify `curl -sI https://ict-star.github.io/` returns 200 before linking STAR Group; otherwise plain text.
- [ ] Write `index.html`: head order — charset, viewport, title `Yiming Zheng — Nanjing University`, description, canonical, og tags, 2× theme-color (light/dark), favicon, preconnect ×2, Google Fonts stylesheet (Inter 400/500/600, JetBrains Mono 400/500, Newsreader 400/500 + italic), `assets/css/style.css`, inline theme bootstrap (`try{localStorage.getItem('theme')…document.documentElement.dataset.theme}`), JSON-LD Person.
- [ ] Body: skip link → `header.topbar#top` (brand `Yiming Zheng` → `#top`; nav About/News/Experience; GitHub icon link; `#theme-toggle` button with contrast icon + `.theme-toggle__label` "Auto") → `main#main.layout` → `aside.profile.card` (monogram `YZ`, h1 name, role 3 lines, mailto email, 2 ghost links with inline SVG: Email, GitHub) + `div.content` with 3 `section.card` (`#about` body text + `.tags` 2 chips; `#news` body text + `.tags` 2 chips; `#news` `news-year 2026` with 2 `news-list` items month `Oct`; `#experience` two `subhead` groups Education / Internship with `timeline` lists) + HTML comment noting Publications intentionally omitted → `footer.footer` (© `<span id="year">2026</span>` Yiming Zheng; Email · GitHub · Source). All icons inline SVG 16–20px stroke, `aria-hidden="true"`.
- [ ] Write `assets/img/favicon.svg`: 64×64, `<rect rx="14" fill="#1b3a5c"/>`, serif `<text>` "YZ" `#eaf1f8`.
- [ ] Run verify → HTML checks pass; only asset-dependent checks fail; commit.

### Task 3: `assets/css/style.css`

**Files:** Create `assets/css/style.css`

**Interfaces:** Consumes Task 2 classes/ids; produces `:root` tokens, dark tokens via `:root[data-theme="dark"]` and `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { … } }`.

- [ ] Tokens per Global Constraints + `--font-sans/--font-serif/--font-mono`, `--radius: 14px`, `--topbar-h: 60px`, `--max-w: 1120px`, `--chip-bg`, `--accent-soft`, `--topbar-bg`, `--shadow`.
- [ ] Rules: reset; `html{scroll-behavior:smooth}`; `[id]{scroll-margin-top:calc(var(--topbar-h) + 20px)}`; `.topbar` sticky + blur; `.layout` grid 320px/1fr; `.profile` sticky at `calc(var(--topbar-h) + 24px)`; `.profile__avatar` 128px navy monogram; `.profile__email` mono + `overflow-wrap:anywhere`; `.btn-ghost` pills; `.card` white, 1px line, radius, soft shadow; `.card__head` icon + h2 with bottom hairline; `.tags` chips; `.news-year` 56px label column; `.timeline__item` dot + `::before`; `.subhead` small caps; footer; `.skip-link` visible on focus; `:focus-visible` ring; `::selection`.
- [ ] Reveal: `@media (prefers-reduced-motion: no-preference){ .profile,.card{animation:rise .5s cubic-bezier(.2,.7,.2,1) both} … nth-child delays 0/.04/.1/.16s }`; reduce block kills animation/transition and smooth scroll.
- [ ] Responsive: `@media (max-width: 920px)` single column + horizontal profile head; `@media (max-width: 560px)` hide topbar GitHub icon, tighten nav; `@media (max-width: 480px)` smaller paddings/type.
- [ ] Run verify → `css_system` passes; commit.

### Task 4: `assets/js/main.js`

**Files:** Create `assets/js/main.js`

**Interfaces:** `readMode()` → `'auto'|'light'|'dark'`; `applyMode(mode)` sets/removes `document.documentElement.dataset.theme` and persists; `updateToggle(mode)` sets `#theme-toggle` `data-mode`, `.theme-toggle__label` text `Auto|Light|Dark`, `aria-label`; `initTheme()` cycles `auto → light → dark → auto` on click; `initYear()` fills `#year`; `initScrollSpy()` uses `IntersectionObserver` (`rootMargin: '-40% 0px -55% 0px'`) toggling `.is-active` + `aria-current` on `.topbar__nav a`.

- [ ] Write `main.js` (IIFE, `'use strict'`, guarded `localStorage` in try/catch, skip scroll-spy if no IntersectionObserver).
- [ ] `node --check assets/js/main.js` → exit 0; run verify → all checks except README-related pass; commit.

### Task 5: `README.md`

**Files:** Create `README.md`

- [ ] Sections: About · Structure · Editing content (About, News, Education & Experience, research tags) · Adding a publication (HTML snippet, same card pattern) · Replacing the monogram with a photo (`<img class="profile__avatar" src="assets/img/portrait.jpg" alt="Yiming Zheng" width="128" height="128">`) · Local preview (`python -m http.server 8000`) · Verification (`python tests/verify_site.py`) · Deployment (repo `Amant666551/Amant666551.github.io`, `main` root, custom domain note).
- [ ] Run verify → all pass; commit.

### Task 6: Local preview and browser QA

**Files:** Create `.claude/launch.json` (gitignored; python -m http.server 8000, port 8000)

- [ ] Start via `mcp__Claude_Browser__preview_start` (fallback: background server + `preview_*` on URL); desktop screenshot; `preview_console_logs level=error` empty.
- [ ] `preview_resize` 390×844: `document.documentElement.scrollWidth <= innerWidth` true; profile stacks; screenshot. 768×1024 screenshot. Reset to desktop preset.
- [ ] Click `#theme-toggle` twice: `dataset.theme` becomes `light` then `dark`; label updates; reload keeps it; third click returns to auto (attribute removed).
- [ ] Click nav `#experience`: section top ≥ topbar height.
- [ ] Fix findings, re-run verify, commit.

### Task 7: Deploy to GitHub Pages

- [ ] Confirm `https://github.com/Amant666551/Amant666551.github.io` is 404 (repo not yet created).
- [ ] Install `gh` via `winget install --id GitHub.cli -e --accept-source-agreements --accept-package-agreements`; use `"/c/Program Files/GitHub CLI/gh.exe"` if PATH not refreshed.
- [ ] Authenticate: user completes `gh auth login` (interactive browser/device flow); confirm with `gh auth status`.
- [ ] `gh repo create Amant666551/Amant666551.github.io --public --source . --remote origin --push`; confirm Pages enabled (`gh api repos/Amant666551/Amant666551.github.io/pages`; enable with POST `source[branch]=main`, `source[path]=/` if missing).
- [ ] Poll `https://amant666551.github.io/` until HTTP 200 and body contains `Yiming Zheng`; report URL.
