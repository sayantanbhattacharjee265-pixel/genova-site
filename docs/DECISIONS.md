# Decisions log

Choices made while restoring and hardening the site (October 2026). Anything that was a guess is marked **ASSUMPTION**; anything waiting for the owner is marked **OWNER**.

| # | Decision | Why |
|---|---|---|
| D-01 | `ORIGIN` in `build.py` is `https://www.genovaltd.com` (with `www`). | Owner's finalised domain. The `www` form was already used before. Netlify's primary domain, `deploy/apache.htaccess` and `deploy/nginx.conf.example` all redirect the bare domain to `www`. |
| D-02 | `<main>` gets `tabindex="-1"` (in `src/layout.html`) and `main:focus { outline: none; }` (in `base.css`). | Fix. The "Skip to content" link jumped the page but did not move keyboard focus, because `<main>` could not take focus. Nothing changes visually. |
| D-03 | Caching: HTML, sitemap and robots revalidate every time; CSS, JS and fonts cache for 1 year; images for 1 week. | CSS/JS URLs carry the `?v=` hash from `build.py`, so a year is safe. **ASSUMPTION:** images have no hash, so they get a week rather than a year; a replaced photo reaches everyone within a week. |
| D-04 | Security headers: `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: DENY`, `Permissions-Policy` turning off camera, microphone, location, payment, USB. | Safe for a static brochure site. **ASSUMPTION:** the site is never shown inside another site's frame. No Content-Security-Policy yet: easy to get wrong, and Netlify Forms and future analytics would need it tuned. |
| D-05 | HSTS and the HTTPS/www redirect are **commented out** in `deploy/apache.htaccess`. | Turning them on before the SSL certificate works would take the site offline. Netlify handles both on its own. The nginx example has them on because it already includes certificate paths. |
| D-06 | Netlify `no-cache` rules list each page by path, and `tests/test_structure.py` checks every page is covered. | Netlify applies every rule that matches a path, so a single catch-all `Cache-Control` rule could clash with the long asset cache. Listing pages avoids that. |
| D-07 | Colour contrast fixed to **WCAG AA** (brand rule 7). `--ink-60` 6% darker (`#6d6e68`); new `--gold-text` `#826a3a` for small brass text on light grounds; footer legal line and input placeholders use `--ink-60`; case-study eyebrow on clay uses Bone. Brass `#a98a4b` unchanged for hairlines, rules and text on Ink. | The colour handoff sheet requires AA for all text. Both new values are darker shades of existing palette colours, not new colours. See *Contrast* below. |
| D-08 | Behaviour tests run on desktop Chromium (1440px) and **mobile WebKit emulating an iPhone 13**. | Covers Chrome/Edge on desktop and Safari on iPhone, the two most likely buyer setups. |
| D-09 | Screenshots go to `docs/screenshots/` but are **not in git**, and come from Chromium only. | Each run makes about 20 images (19 MB) that change every time. Committing them would bloat the backup. **ASSUMPTION:** the owner only needs them locally to compare with `docs/designs/*.pdf`. |
| D-10 | Form tests never send anything: every POST is answered inside the browser with `page.route()`, and `config.js` is replaced with a test endpoint and `desk@example.test`. | No fake leads, even when testing the live site. Both modes are tested: Netlify (empty `formEndpoint`) and a custom endpoint. |
| D-11 | `#enquire` links (Products page format cards) have no matching `id`. | Intended: `main.js` opens the pop-up for `#enquire`. `tests/test_links.py` allows that one hash. |
| D-12 | `contactEmail` in `config.js` left empty. | **OWNER:** needs the address. Until it is set, a failed submission says "Please try again shortly." with no email. |
| D-13 | A local `.venv/` holds the test tools (not in git). `requirements-dev.txt` pins their versions. | The site itself still needs nothing installed. |

## UI check and fix (D-14 to D-17)

| # | Decision | Why |
|---|---|---|
| D-14 | Source of truth, in order: page designs (private PDFs), then the September 2026 handoff sheets, then README rules. `DESIGN.md` is the early direction and is marked as superseded in parts. | `DESIGN.md` (2px radius, mono font, moss footer) contradicts what was signed off and built. |
| D-15 | Font sizes snapped to the design scale 64 / 48 / 36 / 28 / 24 / 18 / 16 / 14 / 12, measured from the design PDFs. | The built CSS had drifted (51, 32, 30, 26, 20, 15, 13, 11px). |
| D-16 | Every colour lives in `tokens.css`; text on dark bands is Bone. A test enforces it. | Colour sheet rules 1, 4 and 6. |
| D-17 | **OWNER — handoff sheet vs page designs.** Still following the page designs: headlines are Ink (sheet: Oxide on light); stat figures are Playfair (sheet: Inter Bold); inactive nav links 12px (sheet: 14px). Eyebrows now follow the sheet (see D-18). | Changing these would visibly redesign signed-off pages. Owner to confirm which source wins. |
| D-18 | One style per role on every page (owner request, 8 Oct 2026). Hero H1: 48/56 Bold, top-aligned, after a 32px tag slot, on all pages (was 48 on Home, 64 elsewhere, vertically centred on About and Cow Dung). Section H2: 36/44 Medium (was 28 on Home, 48 elsewhere). Eyebrows: SemiBold uppercase 2px tracking, sheet rule 3 (Home's grey pills became eyebrows). Section intros 16/24 (were 12, 14 or 16). Card titles 400, as in the design (product cards were accidentally bold). All buttons SemiBold. Cow Dung breadcrumb in the tag slot, with its category folded in. `tests/test_consistency.py` enforces it. | The page designs differ from each other for the same role; the type sheet decides. **ASSUMPTION:** 48px (sheet "Display/H1", Home design) over 64px, because Home's long headline would run to about 7 lines at 64px. |
| D-19 | **OWNER:** the Home hero label "Jute export house · Kolkata & Hamburg" wraps to two lines on small phones (now that it is uppercase), so the Home H1 sits 8px lower there. | Copy is the owner's; a shorter label (e.g. "Jute export house") would fix it. |
| D-20 | Final visual pass (8 Oct 2026): About hero tag line anchored to the photo's bottom edge (no empty column tail); Products hero title uses the full column (2 lines, not 3) and its tag line uses the label style; case-study facts labelled *Partner firm* / *Quantifiable result* as in the design; one label style on both forms; pop-up columns top-aligned; CTA bands follow tag → 16 → title → 16 → text; hero buttons full-width on phones on every page; Cow Dung figures top-aligned and no orphaned unit. | Visual review of every page at 1440 and 390px. |
| D-21 | **OWNER — content to fix (not code):** (1) the Home map image has errors baked into the picture: the label reads "ROTTTEDR", Rotterdam is drawn in North America and the Kolkata port in East Asia; it needs a corrected image. (2) ~~About used the same cutting photo twice~~ — resolved by D-22. (3) `products/harvest-sack.jpg` is not used anywhere. (4) The Cow Dung breadcrumb, like the Home hero label (D-19), wraps on small phones. | These are image and copy decisions, not layout. |
| D-22 | About hero rebuilt as a single-photo hero, built exactly like the Products hero (owner request, 8 Oct 2026): copy left, one 480px photo right (mill floor), closing tag line with a brass rule on the photo's bottom edge. The second (cutting) photo is removed from the hero, so it now appears once, in "The people in the process". The brass-rule tag line is a shared component (`.hero-head__tags`). | The stacked two-photo hero was ~650px tall and broke the hero rhythm of the other pages. |
| D-23 | Cow Dung photo: the owner's `Cow dung.png` converted to `products/cow-dung.jpg` and used on the Products card and the Cow Dung hero, replacing both placeholders. **OWNER:** the file is only 288 × 204px; it looks soft in the 728 × 480 hero, especially on retina screens. A ~1600px version of the same picture should replace it. | Owner request. |
| D-24 | Owner answers, 8 Oct 2026. **(A)** Hero H1 48px everywhere. **(B)** Best practice decides between type sheet and page designs: headlines stay Ink (14:1 contrast; Oxide stays reserved for accents and CTAs, so it keeps its pull); data figures stay Playfair (the signed-off look) but use lining numerals so figures sit level and read as data; nav links 12 → 14px (sheet UI/Nav Link; 12px is below a comfortable reading size). **(C)** Hero labels must fit one line on a phone: Home label shortened to "Jute export · Kolkata & Hamburg"; on phones the breadcrumb shows only "Our products / Cow Dung" (the unlinked category is hidden). Test now requires one-line labels at every width. **(D)** `harvest-sack.jpg` used on the Cow Dung page, in the specification's left column, with the caption "Packed in Genova jute sacks and shipped from Kolkata". **(E)** Cow Dung figures confirmed; spec intro now says "confirmed against our lab certificates". **(F)** Full-resolution Cow Dung photo (2752 × 1536 original) cropped to the 3:2 hero frame at 1600px. | Owner decisions; resolves D-17, D-19, D-21 (3, 4) and D-23. |
| D-25 | Future content changes made safe: `docs/CONTENT-GUIDE.md` (text, photos, new products, SEO); `tools/prepare_image.py` crops any photo to a site frame; tests fail on photos over 400 KB or 2000px, or a page's width/height not matching the photo's shape; the Products count updates itself; the Cow Dung product data includes its image. | Owner expects content, photo, product and SEO changes after launch. |
| D-26 | Product page template fixed (owner review, 9 Oct 2026): hero copy fills the photo height with an "order at a glance" block (minimum order, lead time, shipped from, sample) on the photo's bottom edge; form cards keep one-line specs and footers on the bottom edge; sticky spec column holds only the head and the menu (photo moved into Packaging & logistics) and is sticky only on screens at least 640px tall; spec menu marks the section being read. Site-wide: two sections in a row on the same background share one `--section-y` gap instead of two. | Dead space in the hero, ~190px doubled gaps, sticky column cut off on laptops. |

## Content refresh, November 2026 (D-27 to D-33)

| # | Decision | Why |
|---|---|---|
| D-27 | Site rewritten around Genova's real business: jute, cotton and canvas bags for B2B and B2C (owner notes + photos in `../site-updates/`). Every unconfirmed claim from the original design (certificates, case study, Hamburg desk, capacity/carbon figures, export map) removed. Design system unchanged. | The old copy described an industrial packaging exporter. |
| D-28 | Catalogue of 86 bags (129 photos, duplicates removed) in 7 categories, held in `src/data/products.json` and rendered by `build.py`. Codes `GN-<category>-<nn>`. | One source for the grid, counts and Home figures; codes let buyers name a bag. |
| D-29 | Products page shows 12 bags at a time, with category filters, "Show more" and "View all". Without JavaScript every bag is listed. `products.html#c-<category>` opens a category. | Owner asked not to list everything at once. Standard catalogue pattern; fast on phones. |
| D-30 | **No single-product pages** (owner decision). Cow Dung page removed; its photo and summary live in a section of the Products page. Old URL redirects there (301) on Netlify, Apache and nginx. | Owner request. |
| D-31 | Catalogue photos 640 × 800 (4:5), padded with their own white background rather than cropped. Sizes printed on 5 photos were painted out and kept as data. | No bag is cut off; grid lines up; about 57 KB a photo. |
| D-32 | About: "From fabric roll to finished bag", one step per folder the owner supplied (cutting, stitching, checking, storage), each with a main photo and two smaller ones. Sides alternate on desktop. | Owner request; shows the real factory. Photos are WhatsApp quality (1280px), so none is used full-width. |
| D-33 | **Future (not built):** on each product, a larger photo view and "I want this" / enquiry button for B2C buyers. Contact details and form-to-email wait for the move to genovaltd.com. | Owner request, deferred. |

## Design pass, November 2026 (D-34 to D-40)

Owner review: sections looked like generic templates. Each section below is now designed around what it has to say. One motif ties them together: the **running stitch** of the emblem's dashed ring.

| # | Decision | Why |
|---|---|---|
| D-34 | **Secondary button is stitched** (`.btn--outline`): one 1.5px stitched Ink outline, no solid line (owner: one outline only). Stitches 10px with 6px gaps (owner: dashes, not dots), drawn with gradients since a CSS `dashed` border cannot set dash length; tune with `--stitch` / `--stitch-gap`. Hover fills Ink. Used site-wide, no markup change. | Owner request: echo the dashed ring of the logo. |
| D-35 | **Name visible on landing.** Header shows the wordmark "GENOVA / PVT. LTD." beside the emblem on every page. The Home hero carries a sewn-on brand label (`.sewn-label`) on the bag collage. | Owner could not see the name on the Home page. |
| D-36 | **Home "at a glance" is a woven label** (`.glance`): one Moss card, stitched edge, four cells split by stitched seams; fabric swatches for Materials, a catalogue link under Designs, Order size "1–10,000+" (the range of the quote form), Branding "Your logo". Category count comes from `products.json` (`{{catalog_categories}}`). | Four loose figures read as filler; the label makes them one object and separates the hero from the range. |
| D-37 | **Production line on Home** (`.pipeline`): four numbered stitched nodes on a dashed thread ending in an arrow; each station card opens its step on About. Vertical below 960px. The shared node is `.node` in `components.css`. | Owner asked for a roadmap / pipeline that shows the process, not four photos. |
| D-38 | **Production line on About**: a sticky station bar (Cutting · Stitching · Checking · Storage) marks the step being read (`aria-current="step"`, `main.js`); a stitched thread runs down the left through a node per step and ends in a done node with "Start an enquiry". Steps no longer alternate sides, so the eye follows one line. Step anchors: `#step-cutting` etc. | Clear progress, jump navigation and a next action at the end of the line. |
| D-39 | **"One bag or ten thousand" is a tailor's tape** (`.tape`, `.buyers`): brass tape marked 1 → 10,000+, six buyer types hung from it on stitches, smallest order first. Vertical tape on phones. | The section's message is order size; the tape shows it instead of listing six words. |
| D-40 | **"Make it yours" is a spec sheet** (`.techpack`): the client-printed bag as a tech-pack drawing with numbered pins (print, handles, fabric, details) matching numbered spec rows and their options; primary + stitched secondary action. On a white band, between two cream sections. | Replaces the generic dark split; buyers see exactly what they can change. |

## Launch hardening, November 2026 (D-41)

| # | Decision | Why |
|---|---|---|
| D-41 | **Strict Content-Security-Policy** (`'self'` only, `data:` images for two CSS icons, no `'unsafe-*'`) plus `Cross-Origin-Opener-Policy`, set identically in `netlify.toml` and `deploy/`. `tools/serve.py` sends the same headers, so every browser test runs under the CSP. On Netlify only, script and style also allow `'unsafe-inline'`: the free plan injects a badge as an inline srcdoc iframe; the strict policy hid it but left an invisible box over the bottom-right corner. No `upgrade-insecure-requests`: HSTS already forces HTTPS, and Safari applies it to `http://localhost`. | Nothing third-party loads, so injected scripts cannot run. `test_csp_is_strict_and_same_on_every_host` keeps the three hosts in step. |

## Contrast

**AA (required): passes** on every page and the open pop-up, enforced by `tests/test_a11y.py`.

**AAA (7:1, reported only):** 402 text elements pass, 150 do not. All body text (Ink, `--ink-80`) passes AAA. Below 7:1:

| Text | Ratio | Where |
|---|---|---|
| `--ink-60` grey on cream / white | 4.6 / 5.1 | section sub-ledes, card text, footer about, table labels |
| `--gold-text` brass on cream / white | 4.6 / 5.2 | footer headings, card kickers, form labels |
| Oxide on Bone, and Bone on Oxide | 6.8 | eyebrows, case-study band |
| `--ink-80` on chip | 6.9 | hero pill |
| Brass on Ink | 4.8 | two eyebrows on dark bands |
| `--on-dark-dim` on Moss | 6.9 | dark buyer card |

Full AAA would need the core Oxide/Bone pairing changed, so AA is the target. **ASSUMPTION:** AA is enough (it is the brand rule and the usual legal standard).
