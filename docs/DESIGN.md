# DESIGN.md — Genova

> **Superseded in parts — read this first (October 2026).** This file records the early
> low-fidelity direction. The built site follows the later signed-off material, which wins
> wherever the two disagree:
> 1. The signed-off page design PDFs (private, outside this repo) (layout, type sizes, colours used).
> 2. The colour-system and typography-system PDFs (September 2026, private) — the
>    five-colour palette and the type scale, including **WCAG AA for all text**.
> 3. `README.md` → *Design system rules* — spacing (8pt grid), radius (4 / 8 / 16 / pill),
>    control sizes. Enforced by `tools/ui_audit.py`.
>
> Out of date below: the 2px radius, IBM Plex Mono (the site uses Inter only), the colour
> names and hexes for Stone / Bark / Bone Deep / Moss `#3B4136` (the palette is Ink, Bone,
> Oxide `#8E382A`, Moss `#384136`, Brass), the moss footer, and the 1180px container.
> Still valid: the positioning, tone of voice, imagery rules and the Do's and Don'ts.

> The visual language for genova.com. Locked from the *Wireframing & Positioning* deck
> (25 pp., low-fidelity sign-off). Colour, type and imagery rules below are **not up for
> debate** — they were chosen to sit *outside* the corporate-green territory competitors
> occupy. Structural patterns are adapted from three reference systems the deck cites:
> **Everlane** (process as photographed evidence), **Aesop** (white space as the premium
> signal), **Interface / Tetra Pak** (a named, dated commitment beats an adjective).
>
> Cross-referenced against `awesome-design-md`: closest bundled canvas type is
> **warm editorial** (Notion / Mastercard / Starbucks); closest full system is **Claude**
> (warm canvas · serif display at weight 400 with negative tracking · one reserved accent ·
> cream-to-dark band rhythm · colour-block elevation, shadows rare). Discipline model —
> mono uppercase eyebrows, spec-line rigour, single accent for CTA — from **Sanity**.

---

## 1. Visual Theme & Atmosphere

Genova is a jute export house presented as an **editorial partner, not a supplier**. The
category default is a catalogue: eleven product tiles above the fold, a looping wall of
certification logos, stock product-on-white. Genova inverts that order — nothing is sold
until the page has established *who Genova is* and shown *the floor it is made on*.

The surface is a **warm bone canvas** (`#F5F2EA`) — a jute-sack tone, deliberately not the
cool grey-white of a template CMS and not the corporate green of Ecoline / Ambica. Display
type is a **transitional serif** (Playfair Display) at weight 400–500 with negative
tracking — a literary register, set against a humanist sans (Inter) for everything
functional. A **monospace** (IBM Plex Mono) carries every number, label and spec line, so
data always reads as measured fact rather than marketing.

Brand voltage is the **bone + oxide** pairing: oxide (`#8E3B2A`), a fired-earth red, is the
only warm accent and is reserved for the primary CTA and one or two structural moments per
page. Dark bands in **ink** (`#21241E`) and **moss** (`#3B4136`) carry the process
photography and the sustainability block — the bone-to-dark alternation is the page's
pacing. **Brass** (`#A98A4B`) appears only as a hairline or a single figure, never as a fill.

**Key characteristics**
- Bone canvas (`#F5F2EA`), warm dark ink text (`#21241E`) — the defining choice.
- Playfair Display serif headlines, weight 400–500, negative tracking. Never bold, never a sans.
- IBM Plex Mono for eyebrows, capability figures, certification marks, spec lines, form labels.
- Oxide CTA used scarcely; generous only on a full-bleed oxide callout.
- Alternating full-bleed bands: bone → bone → ink/moss dark → bone → oxide → moss footer.
- Elevation is colour-block first. Hairlines (`#E4DCC9`), not lines of ink. Drop shadows rare.
- **Macro-weave texture** (warp/weft crosshatch, ink-on-bone, ~6–9% opacity) as the hero
  ground and as section dividers — the material itself, not a decorative motif.
- No stock product-on-white. No leaf/globe icons. No corporate green. No logo marquees, no
  GIF icon rows, no decorative world maps without data.
- Numbered markers (`01 / 02 …`) only where the content is a true sequence — the four-step
  process, and the buyer-door index. Nowhere else.
- Single committed theme (warm editorial). No dark-mode inversion — the locked palette has
  no dark variant and inventing one goes off-brand. Every colour is painted explicitly so
  the page holds on any host background.

---

## 2. Colour Palette & Roles

### Brand
| Name | Hex | Role |
|---|---|---|
| **Oxide** | `#8E3B2A` | Primary accent — headlines' accent word, CTA background, capability figures, section rules. Reserved. |
| **Oxide Deep** | `#6F2C20` | CTA pressed / hover-darker; oxide-on-oxide borders. |
| **Brass** | `#A98A4B` | Metallic detail only — hairline on dark surfaces, one figure in the sustainability block, timeline ticks. Never a fill larger than a rule. |

### Surface
| Name | Hex | Role |
|---|---|---|
| **Bone** | `#F5F2EA` | Default page canvas. |
| **Bone Deep** | `#EDE6D6` | Alternate band, cards, input fields. One step down from canvas. |
| **Bone Edge** | `#E4DCC9` | Hairline / 1px border tone on bone. Reads as one elevation step, not an ink line. |
| **Ink** | `#21241E` | Darkest surface — process band, pre-footer, hero weave shadow. Also primary text. |
| **Moss** | `#3B4136` | Secondary dark surface — sustainability band, footer, quiet contrast blocks. |
| **Moss Soft** | `#4A5147` | Elevated block inside a moss/ink band; hairline on dark. |

### Text
| Name | Hex | Role |
|---|---|---|
| **Ink** | `#21241E` | Headlines, primary text on bone. |
| **Bark** | `#40403A` | Default running text on bone. |
| **Stone** | `#6E6A5E` | Sub-headings, captions, metadata, photo labels. |
| **Bone White** | `#F5F2EA` | Text on ink / moss / oxide surfaces (echoes the canvas tone — never pure white). |
| **Bone Dim** | `#A7A392` | Secondary text on dark surfaces, footer body. |

### Semantic (desaturated so they never compete with oxide)
| Name | Hex | Role |
|---|---|---|
| Success | `#5F7351` | Form success, "verified" ticks. |
| Error | `#A5482F` | Form validation (a browner red than oxide). |

---

## 3. Typography Rules

### Families (all Google Fonts)
- **Display / headline** — `"Playfair Display", "Iowan Old Style", Georgia, serif`.
  Weights 400 & 500 only. Used for h1–h3, pull quotes, the case-study quote. Never for UI.
- **Body / UI** — `"Inter", -apple-system, "Segoe UI", Roboto, sans-serif`. Weights 400, 500, 600.
- **Mono** — `"IBM Plex Mono", ui-monospace, "SF Mono", Menlo, monospace`. Weight 400 & 500.
  Eyebrows, capability figures, certification marks, spec lines, form labels, footer meta.

### Scale
| Role | Family | Size (desktop → mobile) | Weight | Line-height | Tracking |
|---|---|---|---|---|---|
| Display / Hero | Playfair | 68px → 40px | 400 | 1.06 | -0.02em |
| Section head | Playfair | 42px → 30px | 400 | 1.12 | -0.015em |
| Sub-head | Playfair | 27px → 23px | 400 | 1.2 | -0.01em |
| Lead paragraph | Inter | 20px → 18px | 400 | 1.55 | 0 |
| Body | Inter | 16.5px | 400 | 1.62 | 0 |
| Body small | Inter | 14px | 400 | 1.6 | 0 |
| UI label / button | Inter | 14px | 600 | 1 | 0.01em |
| Eyebrow (mono) | IBM Plex Mono | 12px | 500 | 1.4 | **0.18em**, uppercase |
| Capability figure | IBM Plex Mono | 46px → 34px | 400 | 1 | -0.01em |
| Spec line / meta (mono) | IBM Plex Mono | 12.5px | 400 | 1.5 | 0.02em |

### Principles
- Display is **weight 400**, never bold. Emphasis comes from size or from setting the
  accent word in oxide + italic, not from weight.
- Every headline gets `text-wrap: balance`. Running text caps at ~66 characters.
- Eyebrows are mono, uppercase, `0.18em` tracked, in stone (on bone) or brass (on dark).
- **No adjective without a number.** Any claim block carries a mono figure. If a statement
  has no figure, it does not get a block.
- Numerals use `font-variant-numeric: tabular-nums` wherever they align in columns.

---

## 4. Component Stylings

### Buttons
- **Primary CTA** — background Oxide `#8E3B2A`, text Bone White, 14px Inter 600, padding
  `15px 26px`, radius **2px** (near-square — precision, not friendliness), no shadow.
  Hover: background Oxide Deep `#6F2C20`. Focus: 2px oxide outline, 2px offset.
- **Secondary (stitched)** — transparent, text Ink, one 1.5px stitched Ink outline (10px
  stitches, 6px gaps, drawn with gradients because CSS `dashed` is too dotty), like the emblem's
  ring (`.btn--outline`, D-34). Hover: fills Ink; text and stitch turn Bone.
- **Stitch motif** — the same dashed line marks the brand label, the "at a glance" label, the
  production-line nodes and thread, the tailor's tape stitches and the spec sheet (D-35 to D-40).
- **On dark** — background Moss Soft `#4A5147`, text Bone White, 1px brass hairline.
- **Text link** — inline, Oxide, 1px underline at 2px offset; hover underline thickens.

### Cards / blocks
- **Buyer door** — Bone Deep surface, 1px Bone Edge, radius 2px, padding `28px`. Mono index
  `01–06` top-left in stone, door name in Sub-head serif, one line of body, a text-link.
  Hover: border Oxide, index turns Oxide, 1px lift (`0 1px 0 #E4DCC9`).
- **Certification row** — not a card. A full-width row, 1px Bone Edge top border, grid
  `[mark 84px] [what it audits] [what it means for your order]`. Mark is an outlined square
  in Bone Edge with the standard's short name in mono.
- **Process frame** — labelled photo placeholder: Bone Deep fill with the macro-weave
  texture at 12%, a mono caption strip along the bottom (`PHOTO — RAW FIBRE, MACRO`), a
  numbered serif title + one line below. 4-up on desktop, 2-up tablet, 1-up mobile.
- **Product flagship** — image placeholder (4:5) + serif name + mono spec line
  (`GSM · WEAVE · TREATMENT`). 3-up × 2 rows. No price, no "shop".
- **Case study** — moss band, one client named, a serif pull quote, three mono figures
  (`VOLUME · LEAD TIME · RESULT`). Attributed by role + country.

### Inputs
- Background Bone Deep, text Ink, 1px Bone Edge, radius 2px, padding `13px 15px`, 16px Inter.
- Label above in mono 12.5px uppercase stone. Focus: border Oxide + 3px oxide-at-14% ring.

### Navigation
- Bone, 68px, no border until scrolled — then 1px Bone Edge bottom + slight bone blur.
- Seal mark (28px) + "GENOVA" wordmark in mono 15px `0.22em` tracked. 4 links Inter 14px
  500 stone → ink on hover. Right: one Primary CTA ("Request a sample").

### Footer
- Moss `#3B4136`, Bone Dim text, brass hairlines. Four columns. Seal + wordmark top-left.
  Mono meta row: registered office, export-house status, © line. Never inverts.

---

## 5. Layout Principles

- **Base unit** 4px. Tokens: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 72 · 112.
- **Section rhythm** 112px desktop / 72px mobile between major bands. Card interiors 28–32px.
- **Container** max-width **1180px**, 24px gutters (16px mobile).
- **Grid** 12-column. Hero is an asymmetric 7/5 split (statement left, weave panel right) —
  never centred. Capability strip is 4 equal columns. Buyer doors 3×2. Certifications are
  full-width stacked rows. Process 4-up.
- **White space is the premium signal** — eight generous bands, not eighteen dense ones.
  Restraint is what separates Genova from the polished-catalogue quadrant.
- Wide content (the certification grid, any table) scrolls inside its own
  `overflow-x:auto` container; the page body never scrolls sideways.

---

## 6. Depth & Elevation

Colour-block first, shadows almost never.

| Level | Treatment | Use |
|---|---|---|
| Flat | none | Body sections, nav, hero |
| Hairline | 1px `#E4DCC9` (bone) / 1px `#4A5147` (dark) | Rows, inputs, card edges |
| Card | Bone Deep fill, no shadow | Buyer doors, process frames |
| Dark band | Ink / Moss fill, no shadow | Process, sustainability, case study, footer |
| Hover lift | `0 1px 0 #E4DCC9` or border-colour shift only | Buyer doors, product cards |
| Scrolled nav | `0 1px 0 #E4DCC9` + `backdrop-filter: blur(6px)` | Sticky header once past hero |

Radius scale is deliberately tight and near-square: **2px** for buttons, inputs, cards; **0px**
for full-bleed bands and the certification mark outlines; **50%** only for the seal. No
value between 2px and a circle.

---

## 7. Do's and Don'ts

### Do
- Open with the positioning statement in one sentence. Products come after proof.
- Give every certification a sentence — `mark · what it audits · what it means for your order`.
- Attach a mono figure to every claim. No figure, no block.
- Run the process on four real photographs of the mill, the material, the people, the port.
- Give importers, retail, fashion, gifting, wholesale and OEM each a **named door**.
- Keep to eight bands. Let the bone canvas breathe between them.
- Set the accent word of a headline in oxide italic; leave the rest ink.

### Don't
- No pure white or cool grey canvas. Bone is the brand.
- No bold serif. Playfair stays at 400–500.
- No oxide outside CTAs and one structural moment per band.
- No stock product-on-white, no leaf/globe icons, no corporate green.
- No looping certification logo wall, no client marquee, no decorative map without lane data.
- No numbered markers except the process and the buyer index.
- No rounded-lg cards with a coloured accent rail — that is the template look Genova is beating.

---

## 8. Responsive Behaviour

| Break | Width | Changes |
|---|---|---|
| Mobile | < 720px | Hamburger nav; hero 7/5 → stacked, weave panel becomes a full-bleed strip under the statement; capability 4→2; buyer doors 1-up; process 1-up; products 1-up; certification grid scrolls; footer 4→1 col; section rhythm 72px. |
| Tablet | 720–1040px | Nav horizontal, tightened; capability 4 (condensed); buyer doors 2-up; process 2-up; products 2-up. |
| Desktop | 1040–1240px | Full layout; container 1180px. |
| Wide | > 1240px | More outer breathing room; content still caps at 1180px. |

Touch targets ≥ 44px. Respect `prefers-reduced-motion` — the only motion is a 400ms
scroll-reveal fade/rise on band entry and hairline hover transitions; both are disabled.

---

## 9. Agent Prompt Guide

### Quick colour reference
```
Canvas:        #F5F2EA (bone)
Alt band/card: #EDE6D6 (bone deep)
Hairline:      #E4DCC9 (bone edge)
Dark band:     #21241E (ink) / #3B4136 (moss)
Text:          #21241E ink · #40403A bark · #6E6A5E stone
On dark:       #F5F2EA bone-white · #A7A392 bone-dim
Accent / CTA:  #8E3B2A oxide → #6F2C20 pressed
Metallic:      #A98A4B brass (hairline / one figure only)
```

### Type
```
Display: Playfair Display 400/500, negative tracking, headlines & quotes only
Body/UI: Inter 400/500/600
Mono:    IBM Plex Mono 400/500 — eyebrows (0.18em upper), figures, spec lines, labels
```

### Homepage block order (locked — Option A spine + Option B buyer doors)
```
01  Lean nav — wordmark · 4 links · "Request a sample"
02  Statement hero — positioning in one sentence, no product names · weave-texture ground
03  Capability strip — four hard numbers, mono, no adjectives
04  Six buyer doors — Importers · Retail chains · Fashion brands · Corporate gifting ·
                       Wholesalers · OEM / private label   (Option B's centrepiece)
05  Process — four real photographs: fibre → loom → QC → export loading
06  Certifications explained — one row each: mark · what it audits · what it means
07  Named sustainability programme — one name, one baseline year, three published measures
08  Product range — six flagships, not eleven
09  One named case study — client · volume · lead time · outcome, attributed
10  Global reach — real lanes and ports, listed (no decorative map)
11  Enquiry form on page
12  Footer — moss, brass hairlines, mono meta
```

### Placeholder policy
All figures, the client name, lane data and photography are **tasteful placeholders,
clearly marked** (`— placeholder`) pending verified data from Genova:
daily capacity · markets served · typical lead time · MOQ · one sustainability figure +
baseline year · one nameable client + outcome · four photo sets from the floor.
