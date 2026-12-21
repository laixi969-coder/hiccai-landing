# Build & Delivery Standards

For a local-only prototype, keep one HTML file and verify it offline. Use real copy, semantic markup and a local title and description. Skip public share files, crawler configuration, analytics integration and backend calls unless requested. The public-site guidance below applies when preparing those deliverables.

## Stack default

- Standalone page: **one self-contained HTML file** — inline CSS/JS, system font stack or self-hosted fonts, no CDN dependencies that break offline preview. Open-in-browser is the acceptance test.
- Inside an existing project, use its stack and local project instructions.
- No build step, no framework, unless the project already has one.

## Typography

Use [OJO 02–03](ojo-design.md) to test the longest locked copy and the narrowest container on both sides of a layout change. Measure after fonts load. Preserve price groups, product names and protected regions.

- Define desktop & mobile type scale, max line length (~65ch en / ~38em zh), weight hierarchy. Hierarchy comes from scale and weight, not colors.
- Headlines readable in one glance; rarely exceed 3 lines.
- **Chinese**: line-height 1.7–1.9 body (vs 1.5–1.6 en); letter-spacing 0.02–0.05em on headings; font stack e.g. `"PingFang SC", "Hiragino Sans GB", "Noto Sans SC", sans-serif`; serif option `"Noto Serif SC", "Songti SC", serif` for premium/editorial. Never fake-bold Chinese with text-shadow.
- Web fonts: subset or `font-display: swap`; Chinese full fonts are multi-MB — prefer system fonts or subsetted headings-only.

## Responsive

Mobile is a different reading sequence, not a compressed desktop page.

- Message and CTA before decorative visuals; primary CTA large and thumb-friendly (min 44px target).
- Hover-only information gets a tap equivalent.
- Crop/simplify complex product screenshots; collapse multi-column grids with intentional content order.
- Remove nonessential motion and large video on mobile.
- Sticky CTA / chat widget / cookie notice must never hide content.
- Test at 390px and 1440px minimum.

## Performance budget

- First screen usable < 2s on 4G; total page ≤ 2MB initial load.
- Images: WebP/AVIF, explicit width/height (no layout shift), `loading="lazy"` below the fold.
- Video: muted autoplay loop only when it is proof; `preload="metadata"`, poster image, never autoplay sound.
- No render-blocking third-party scripts in `<head>`.

## Generated imagery

For requested imagery, prefer supplied assets and use an available image tool when needed.

1. **Prompt authoring** — use the [project palette](ojo-design.md#palette) before any imagery. Specify background hue, lightness and light temperature separately from subject color. Keep props, text-safe space and device crops consistent with that decision. Optional guidance from `imagegen-frontend-web` can inform composition. Ignore presets that conflict with the chosen direction.
2. **Aspect ratios** — hero background 21:9 or 16:9; section side-image 4:3 or 3:4; evidence grid tiles 1:1; OG share card 1200×630 when preparing a public share.
3. **Post-process** — convert to WebP (quality ~80), fit the ≤2MB page budget; save beside the page in `assets/` (or embed as data URI only if the file must stay single); write meaningful alt text.
4. **Consistency check** — view all generated images together before embedding; if two images could belong to different websites, regenerate the outlier with the shared palette/mother-concept restated in the prompt.
5. **Integrity rule** — generated imagery is atmosphere, not evidence. Never generate fake customer photos, fake results, fake screenshots of the product, or fake real-world scenes presented as real (楼盘实景、客户案例). Proof sections use real assets or labeled placeholders.

When images are unavailable, use CSS/SVG composition or clearly marked placeholders.

## SEO & share

- `<title>` (≤ 60 chars, claim-led), `<meta name="description">` (the proposition, ≤ 155 chars).
- Open Graph + Twitter card: `og:title`, `og:description`, `og:image` (1200×630, the page must survive as a 微信/小红书/Slack share card). For public sharing, a screenshot of the hero at 1200×630 can serve as the card. Omit unknown public URLs in a local preview.
- One `<h1>` = the hero headline; semantic heading order (`h1→h2→h3`, real tags not styled divs); landmarks (`header/main/section/footer`); `lang` set correctly (`zh-CN` / `en`).
- Structured data (JSON-LD) matched to page type: Product, Event, Organization; FAQPage only for a visible FAQ with matching questions and answers.
- `<link rel="canonical">` when the deploy URL is known; for standalone-domain deploys also ship `robots.txt` + `sitemap.xml`.

## GEO — Generative Engine Optimization

Keep the content legible to readers and automated tools. These practices do not guarantee indexing or citation. Root files apply to a standalone public site, outside a single-file offline preview.

- **`/llms.txt`** — ship one at site root: plain-language summary of what the product is, who it's for, key verifiable facts, pricing, canonical links. Same facts as the page, zero marketing fluff.
- **Quotable proposition** — the one-sentence definition (`[Product] is the [category] for [audience]`) must exist as continuous visible HTML text near the top (h1 or first paragraph) — not baked into an image, not split across animated `<span>`s.
- **Answer-shaped FAQ** — write the objections section as real Q&A with self-contained 1–3 sentence answers, marked up with FAQPage JSON-LD. Use questions that actual visitors need answered.
- **Citable facts** — engines cite specifics ("9 editable frames from one story", "9 月 25 日起免费入场"), never superlatives. The no-fabrication integrity rule applies with full force here: an invented fact quoted by an AI engine is reputational damage at scale.
- **Entity consistency** — brand name + category appear together verbatim across `<title>`, h1, og tags, JSON-LD, and llms.txt, so engines learn the association ("Sogogo — AI 视频创作工作台").
- **Crawler access** — respect the existing robots.txt and indexing policy. Keep key claims in the initial HTML. Only change site-wide access rules when that is within scope.
- **Text over pixels** — any claim that matters exists as HTML text; text living only inside images doesn't exist for engines.

## Analytics & conversion events

For conversion measurement, select the events that exist on this page.

- `page_view`, `hero_cta_click`, `section_view` (per major section), `final_cta_click`, `form_submit`, `form_error`.
- Every CTA gets a distinct identifier so A/B copy tests are measurable later.
- **No tracking tool configured → instrument with `data-event="…"` attributes plus one clearly commented mount point. Never insert a placeholder or invented tracking ID (fake gtag/GA id) — it looks live but records nothing.** Wire a real tool only when the user supplies its ID.

## Forms

- Fewest fields that still qualify the lead; label every field; inline validation with friendly messages.
- Use [OJO 06](ojo-design.md) to cover pending, error, retry and focus. Confirm success only after acknowledgment. State follow-up timing only if supplied. Label simulated responses in a prototype.
- Validate on both client and server if a backend exists; never trust input.

## Accessibility minimum

- Contrast ≥ 4.5:1 body text; visible focus states; alt text on meaningful images; keyboard-reachable CTAs; `prefers-reduced-motion` respected.

## Verification before delivery (mandatory)

1. Open the built page (browser or /browse) at 1440px and 390px.
2. First-screen five questions answered; primary CTA above the fold on mobile.
3. Test links, CTAs and form paths. Mock external writes or use a sandbox. Check for dead ends, duplicate submissions and console errors.
4. Toggle reduced motion; confirm content readable without animation.
5. Check metadata appropriate to the delivery target. Review both screenshots for focus and obstruction with [OJO 01](ojo-design.md).
6. Compare large background areas in the rendered hero, mobile crop and form with the chosen palette. Inspect image pixels, overlays and fallback fills independently. Check text and button contrast with [OJO 05](ojo-design.md#palette).
Report results honestly; a page that was written but never opened is not delivered.
