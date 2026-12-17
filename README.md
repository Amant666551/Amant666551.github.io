# Yiming Zheng — Personal Homepage

Source for [amant666551.github.io](https://amant666551.github.io/), a single-page academic homepage in the "Card deck" style.

## Structure

```
index.html               page markup and all content
assets/css/style.css     design tokens, dark mode, responsive rules
assets/js/main.js        theme toggle, email reveal, Beyond gallery, scroll-spy, footer year
assets/img/favicon.svg   italic "Y" name mark (favicon)
assets/img/portrait.jpg  profile photo (500 × 700, shown uncropped)
assets/img/beyond/       Beyond Academics gallery photos (01.jpg – 04.jpg)
tests/verify_site.py     static checks (content, links, meta, CSS/JS invariants)
docs/                    design notes and implementation plan
```

## Editing content

All text lives in `index.html`:

- **Research Interests** — section `#research` (paragraph plus the `.tags` list).
- **Beyond Academics** — section `#beyond`, always the last card. The paragraph is always visible; only the horizontally scrolling photo strip (`#beyond-gallery-panel`, wrapping `#beyond-gallery` with snap scrolling and prev/next buttons) is collapsed by default behind the `Photos` button (`#beyond-toggle`, `aria-expanded`, `aria-controls="beyond-gallery-panel"`). Photos live in `assets/img/beyond/` and are listed in order as `<li class="gallery__item">` entries inside `#beyond-gallery`; when you add or remove a photo, update the number in `.card__toggle-count` and the `width`/`height` attributes to match the resized file.
- **News** — section `#news`; add a new `<li>` inside `.news-list` (newest first). Use a new `.news-year` block for a new year.
- **Internships & Education** — section `#experience`; add `<li class="timeline__item">` entries inside the matching `.timeline` (under the `Internships` or `Education` subhead).

## Adding a publication

When you have a paper, add a section right after `#news` (the HTML comment in `index.html` marks the spot). It reuses the card pattern so it matches the rest of the page:

```html
<section class="card" id="publications" aria-labelledby="publications-title">
  <header class="card__head">
    <span class="card__icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4"/></svg></span>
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

Each card's header icon sits in a tinted tile coloured by the card's `--tone` and `--tone-soft` tokens: the card ids `#research`, `#news`, `#experience` and `#beyond` each map to a `--tone-<name>` pair defined for light and dark mode in `assets/css/style.css`. For a new card, either reuse an existing pair or add a matching `#publications { --tone: …; --tone-soft: …; }` rule.

## Changing the photo and the favicon

The sidebar avatar (`<img class="profile__avatar" …>`) and the JSON-LD `image` both point at `assets/img/portrait.jpg`, currently a 500 × 700 portrait shown uncropped — the CSS keeps the 5:7 aspect ratio (`height: auto`), so do not square-crop it. To change it, overwrite that file with a portrait image of at least 300 × 420 px and update the `width`/`height` attributes on the `<img>`.

The favicon (`assets/img/favicon.svg`) is a separate name mark — an italic serif "Y" with a gold flourish on a navy seal — so it stays distinct from the photo. It is referenced as `assets/img/favicon.svg?v=2`; bump the `?v=` number after editing it so browsers drop the cached icon.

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
