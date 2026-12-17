# Yiming Zheng — Personal Homepage

Source for [amant666551.github.io](https://amant666551.github.io/), a single-page academic homepage in the "Card deck" style.

## Structure

```
index.html               page markup and all content
assets/css/style.css     design tokens, dark mode, responsive rules
assets/js/main.js        theme toggle, scroll-spy, footer year (progressive enhancement)
assets/img/favicon.svg   monogram favicon
assets/img/portrait.jpg  optional — add your photo here (see below)
tests/verify_site.py     static checks (content, links, meta, CSS/JS invariants)
docs/                    design notes and implementation plan
```

## Editing content

All text lives in `index.html`:

- **Research Interests** — section `#research` (paragraph plus the `.tags` list).
- **Beyond Academics** — section `#beyond`.
- **News** — section `#news`; add a new `<li>` inside `.news-list` (newest first). Use a new `.news-year` block for a new year.
- **Internships & Education** — section `#experience`; add `<li class="timeline__item">` entries inside the matching `.timeline` (under the `Internships` or `Education` subhead).

## Adding a publication

When you have a paper, add a section right after `#news` (the HTML comment in `index.html` marks the spot). It reuses the card pattern so it matches the rest of the page:

```html
<section class="card" id="publications" aria-labelledby="publications-title">
  <header class="card__head">
    <svg class="card__icon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4"/></svg>
    <h2 id="publications-title">Publications</h2>
  </header>
  <div class="card__body">
    <ul class="news-list">
      <li>
        <p><strong>Paper title</strong> · Yiming Zheng, Coauthor. <em>Venue 2026.</em> <a href="https://example.com/paper" target="_blank" rel="noopener">[Paper]</a></p>
        <span class="news-list__month">2026</span>
      </li>
    </ul>
  </div>
</section>
```

Then add `<a href="#publications">Publications</a>` to the top navigation.

## Replacing the monogram with a photo

1. Put your photo at `assets/img/portrait.jpg` (a square crop works best, at least 256 × 256 px).
2. In `index.html`, replace the monogram div:

```html
<div class="profile__avatar" role="img" aria-label="Monogram YZ">YZ</div>
```

with:

```html
<img class="profile__avatar" src="assets/img/portrait.jpg" alt="Yiming Zheng" width="128" height="128">
```

## Local preview

```bash
python -m http.server 8000
# open http://localhost:8000/
```

## Verification

```bash
python tests/verify_site.py
```

## Deployment

GitHub Pages serves the `main` branch root of `Amant666551/Amant666551.github.io` (`.nojekyll` disables Jekyll processing). Pushing to `main` publishes automatically. To use a custom domain, add a `CNAME` file and configure it in the repository settings.
