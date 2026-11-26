# Content guide: changing text, photos and products

For everyday updates after launch: new copy, new photos, new products, SEO changes.
Each task below is a short recipe. You never need to touch the design (CSS) for these.

---

## The routine for every change

1. Make the change in `src/` (text, products) or `public/assets/images/` (photos).
2. Run `python3 build.py`. This rebuilds every page.
3. Run `tools/check.sh`. It must end with **passed** and no **failed**.
4. In GitHub Desktop: write a short summary (e.g. *"New photo for Bottle Duo"*) → **Commit** → **Push**.
5. Netlify publishes the site by itself within a minute or two.

To preview before pushing: `python3 tools/serve.py`, then open http://localhost:8000.

**Never edit `public/*.html`.** Those files are generated, and step 2 overwrites them.

---

## 1. Change text

| What | File |
|---|---|
| Home, About, Products page text | `src/pages/index.html`, `about.html`, `products.html` |
| A product page | `src/pages/products/<product>.html` |
| Header menu | `src/partials/header.html` (once, every page updates) |
| Footer | `src/partials/footer.html` |
| Enquiry pop-up | `src/partials/enquiry.html` |
| Contact email shown when a form fails | `public/assets/js/config.js` → `contactEmail` |

Open the file, find the sentence, change the words between the tags, and save.
Keep the tags (`<p class="…">`, `</p>`) as they are.

**Keep labels short.** The small red labels above headings (eyebrows) must fit on one line on a phone:
about 30 characters at most. The tests check this.

**Special characters:** write `&amp;` for &, `&middot;` for ·, `&mdash;` for —.

---

## 2. Change a photo

**Easiest: replace a photo by keeping its file name.** Every page that uses it updates.

```
.venv/bin/python tools/prepare_image.py ~/Downloads/new-photo.png hero products/hero-bags.jpg --focus 0.55
```

- The second word is the **frame**: the shape that slot needs (table below).
- `--focus` says where the subject sits from left (0) to right (1), so the crop keeps it. It defaults to the centre.
- The tool crops, resizes and compresses the photo, and warns you if the original is too small.

| Frame | Size | Where it is used |
|---|---|---|
| `hero` | 1600 × 1067 | page heroes (About, Products, product pages), spec photo |
| `product` | 1152 × 896 | Products page format cards |
| `card` | 1344 × 768 | Home "Six Flagship Core Products" cards |
| `wide` | 1536 × 672 | wide About photos |
| `square` | 1024 × 1024 | Home hero |
| `catalog` | 640 × 800 | Products page catalogue (add `--pad` for studio shots on white) |
| `process` | 1200 × 900 | About: main photo of each process step |
| `thumb` | 640 × 640 | About: small photos beside each step |

**A new photo with a new name:** run the tool with the new name. Then, in the page, set
`src="assets/images/<folder>/<name>.jpg"` and the `width`/`height` the tool printed.

**Always update the `alt` text.** It describes the photo for blind visitors and for Google, e.g.
`alt="Jute sacks stacked high in a daylit export warehouse."` Describe what is in the picture; don't stuff it with keywords.

The tests fail if a photo is over 400 KB or 2000px wide, or if the size written in the page doesn't match the file.

---

## 3. Add, change or remove a product

Every bag in the catalogue is one entry in `src/data/products.json`. The Products page grid, the category
counts, the Home page figures ("86+ designs", "26 designs") and the footer all come from this file.

1. **Photo:** make the catalogue photo. `--pad` keeps the whole bag and fills the spare space with the photo's own
   white background:
   ```
   .venv/bin/python tools/prepare_image.py ~/Downloads/new-bag.jpg catalog --pad catalog/gn-js-27.jpg
   ```
   Use the next free code in that category: `GN-` + category letters + number (see the list below).
2. **Entry:** copy one entry in `products.json` and change it:
   ```
   {"code": "GN-JS-27", "name": "Red jute tote, rope handles", "category": "jute-shopping",
    "material": "Jute", "size": "H 35 · W 40 cm", "image": "catalog/gn-js-27.jpg", "featured": 0}
   ```
   - `category`: `jute-shopping` (JS), `beach-fashion` (BF), `cotton-canvas` (CC), `bottle-wine` (BW),
     `pouches-drawstring` (PD), `backpacks-travel` (BT), `custom-branded` (CB).
   - `size`: leave `""` if unknown.
   - `featured`: 1–12 puts the bag in the first screen of "All", in that order; 0 = listed with its category.
   - The `name` is also the photo's alt text, so describe the bag.
3. **Remove a product:** delete its entry (and its photo in `public/assets/images/catalog/`).
   Never reuse a code: buyers may have quoted it.
4. **A new category:** add it to `categories` in the same file. It gets a filter button automatically.
   To show it on the Home page too, copy one card in the "Our range" section of `src/pages/index.html`.
5. Run `python3 build.py`, then `tools/check.sh`.

There are no single-product pages (owner decision, Nov 2026). The old Cow Dung page now redirects to
the Cow Dung section of the Products page (`netlify.toml`, `deploy/`).

---

## 4. SEO checklist (for every page you add or change)

- **Title** 50–60 characters, unique, main term first: *"Jute Grain Sacks, 50 kg — Genova"*.
- **Description** 120–155 characters, unique, says what the buyer gets.
- **One H1** per page (the tests check this), saying the same thing as the title in plain words.
- **Headings in order:** H2 for sections, H3 inside them.
- **Alt text** on every photo.
- **Web addresses:** lowercase with hyphens, and never renamed after launch. If one must change, add a redirect in `netlify.toml`.
- Handled automatically: canonical link, social preview tags, sitemap, robots.txt.
- After the domain is live, add the site to **Google Search Console** and submit `https://www.genovaltd.com/sitemap.xml`.

---

## 5. If the checks fail

`tools/check.sh` names the problem and the page. Common ones:

| Message mentions | Meaning | Fix |
|---|---|---|
| `public/ is out of date` | You edited `src/` or CSS but didn't rebuild | `python3 build.py` |
| `images_are_web_ready` | A photo is too big | Run it through `tools/prepare_image.py` |
| `img_sizes_match` | `width`/`height` in the page doesn't match the photo | Copy the numbers the tool printed |
| `hero` and `oneLine` | A label above a heading is too long for a phone | Shorten it |
| `links` / `anchors` | A link points to a page or section that doesn't exist | Fix the address |
| `color-contrast` | Text colour too pale to read | Use a palette colour from `tokens.css` |
