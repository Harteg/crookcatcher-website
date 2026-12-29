# CrookCatcher website (crookcatcher.app)

This repo is the marketing site for CrookCatcher. What the app is, the growth plan and how to read the data (Analytics, Search Console, RevenueCat) are shared with the app repo and imported here. Only its "Shared" section applies to this repo:

@../crookcatcher-android/CLAUDE.md

For removed features like power-menu blocking, point readers to the `block-power-menu` guide.

## Current goal

Grow app installs through SEO: publish genuinely useful guides on the blog that answer what Android users search for, then point them to CrookCatcher. The full topic list and priorities live in `docs/guide-plan.md`. Update the Status column there when a guide is published.

## Audience

- Android users worldwide. Revenue is spread across many countries (RevenueCat, Jul–Oct 2026): the US is the largest single country at about 16%, with Kenya (~14%), Indonesia (~10%, in bursts), India (~7%), then Brazil, South Africa and Nigeria (3–4% each). Most buyers are in lower-price markets, often on budget phones and slow mobile data, so keep pages light.
- The US is the most valuable market per install (roughly €10 per transaction vs. €1–2.50 in Kenya, India or Nigeria), so search targeting leans US. Keep copy global: say "the police", not "911".
- Best-converting searches are pre-theft or curiosity searches ("who tried to unlock my phone"), not "my phone is already stolen" (they can no longer install the app on that phone).
- Every guide targets Android, Samsung, Pixel or Xiaomi explicitly. Never target iPhone; the app is Android only.

## Guide template (follow for every new guide)

1. Title includes the device and, where it fits, the year: "How to See Who Tried to Unlock Your Samsung Phone (2026)".
2. Opening paragraph fully answers the question on its own (this is what search snippets and AI overviews quote).
3. Honest section on Android's / Samsung's built-in options, with real steps.
4. The gap: what built-in options can't do (typically no photo of the person, no email alert).
5. How CrookCatcher fills the gap: short, with the real email alert screenshot (`/images/hero-alert-800.webp` with its srcset in English, `/images/blog/email-alert-pt.webp` / `email-alert-fr.webp` / `email-alert-es.webp` in translations; copy the `<figure>` from an existing guide). End this section with `<AppCta position="guide_mid" />`, the download card, where the reader has just understood the gap.
6. FAQ with 4 to 6 real search questions, written as visible `### Q:` / `A:` markdown like the existing guides. Don't add FAQPage schema: since 2023 Google only shows FAQ rich results for government and health sites, so it gains nothing here. The visible Q&A is what helps (long-tail searches, AI overviews).
7. Sources: links to the official Google / Samsung support pages used.
8. Related guides: 2 to 3 internal links.
9. `<AppCta position="guide_end" />` as the last element. Together with the mid card and the always-visible header button, that's the guide's calls to action; don't add more. Don't use a bare `<PlayStoreButton />` in guides.

Write every settings path in backticks with ` > ` between steps (`←` in Arabic): `` `Settings > Apps > CrookCatcher` ``. The build turns it into the styled path (`rehypeSettingsPath` in `svelte.config.js`). A path on its own line directly under a bold label (`**Go to:**`) becomes a card.

Look at the existing guides (for example `src/blog/posts/see-who-tried-to-unlock-your-phone.svx`) and match their layout, components and front matter. A guide goes live when its front matter has `published: true`; the blog index, homepage "Recent posts" and `sitemap.xml` pick it up automatically.

## Tracking

Every Play Store link in a guide uses:
`?id=com.harteg.crookcatcher&referrer=utm_source%3Dwebsite%26utm_medium%3Dguide%26utm_campaign%3D<guide-slug>`
so Play Console shows installs per guide. The referrer value must stay URL-encoded; an unencoded `&` cuts it short.

- `<AppCta />`, `<PlayStoreButton />` and the header button build this automatically from the page (`src/lib/play-store.ts`). Don't pass tracking props in guides beyond `AppCta`'s `position`.
- Click tracking (Google Analytics event `play_store_button_click`, with `button_position` and the campaign as `event_label`) records which link was clicked: `header`, `guide_mid`, `guide_end`, or `guide_text` for Play links written in the guide's text. The website's Analytics property is `364646021` (measurement ID `G-JH65GSTF8W`), read with the same service account as the app's. Clicks were not recorded before Nov 14, 2026.
- The homepage demo (`src/lib/components/lockdemo/`) logs the event `lock_demo` with `event_label` `fake_home` or `message` when a visitor switches that feature on. Before the demo went live, 33% of homepage visitors clicked through to Google Play (Dec 1–28, 2026).
- Hand-written links in a guide's text use the format above. Translated guides use the slug plus the language: `<slug>-pt`, `<slug>-fr`, `<slug>-es`.
- Play links on translated pages also carry `&hl=<code>` (right after the `id`) so Play opens in the page's language: `pt_BR`, `fr`, `es_419`, `de`, `ar`, `id`, `it`, `ja` (`PLAY_HL` in `src/lib/play-store.ts`). Components add it automatically; hand-written links in translated guides need it written out, e.g. `?id=com.harteg.crookcatcher&hl=de&referrer=...`. English links have no `hl`, so Play uses the visitor's own language.
- Outside guides, buttons use `utm_medium=button` and their position as the campaign (`hero`, `header`, `pro`, `footer`, `blog_index`). The homepage QR codes for desktop visitors use `hero_qr` and `footer_qr`.

## Homepage demo

The hero plays what the app does (wrong PIN, photo, email). The phone is only an animation that loops, with a progress bar and a pause button; the switches for fake home screen and message restart it with that feature included. No sound: an alarm on the website annoys people. The other Pro features are a short list under the switches. Its texts are in `hero.demo` in `content/home.*.json`; feature names and messages match the app's own translations. Its look follows the Play Store screenshots (`cc-screenshots` in crookcatcher-tools: colors, badges, cards, card texts), and what a switch does shows right after the wrong PIN. It must stay light (two small photos, no video or 3D library), never ask for the visitor's camera, and keep the Play button above it on phones, because nearly all clicks come from the first screen.

## Pro prices

The homepage shows Pro prices for the visitor's country: `/api/price` reads Cloudflare's country header and looks it up in `src/lib/server/play-prices.json`. After every price change (once `prices.json` is re-fetched in `crookcatcher-tools/cc-play-prices`), run `npm run update-prices` and commit the result. Countries without a price get a "price depends on your country" line instead. In dev, add `?country=KE` to the homepage URL to preview a country.

## Keep-running help page

`/help/keep-running` shows the per-brand steps that stop phones from closing CrookCatcher in the background. The steps and their translations come from the app (`keeprunning/BrandGuides.kt` and the `keep_running_*` strings in crookcatcher-android): `npm run update-keep-running` regenerates `content/keep-running-steps.json`. Run it whenever the app's steps change (after the quarterly `bin/check-dontkillmyapp`) and commit the result. The page's own text is in `content/keep-running.<lang>.json`. Help answers and review replies link here instead of dontkillmyapp.com.

## Languages

The site is in English (root URLs), Brazilian Portuguese (`/pt`), French (`/fr`), Spanish (`/es`), German (`/de`), Arabic (`/ar`, right to left), Indonesian (`/id`), Italian (`/it`) and Japanese (`/ja`). Settings live in `src/lib/i18n.ts`. A language's blog index (`/<lang>/blog`) is `noindex` and left out of the sitemap until it has a published guide.

- Page text lives in `content/*.{en,pt,fr}.json`; interface text in `content/ui.*.json`. Keep the JSON structure identical across languages.
- Guides: English in `src/blog/posts/<slug>.svx`; translations in `src/blog/posts/pt/<slug>.svx`, `src/blog/posts/fr/<slug>.svx`, `src/blog/posts/es/<slug>.svx`, `src/blog/posts/de/<slug>.svx`, `src/blog/posts/ar/<slug>.svx`, `src/blog/posts/id/<slug>.svx`, `src/blog/posts/it/<slug>.svx` and `src/blog/posts/ja/<slug>.svx` with the **same filename**. That shared slug is what links the versions (hreflang, sitemap, language picker).
- A guide without a translation simply exists in English only. Never show English text under a `/pt`, `/fr` or `/es` URL.
- Write new guides in English first. Translate only when asked. Inside translations, link to the translated versions of other pages (`/pt/help`, `/fr/blog/...`) when they exist.
- Arabic is right to left: `LOCALE_META` has a `dir` per language, set on `<html>` by `hooks.server.ts` and `+layout.svelte`. Write new CSS with logical properties (`margin-inline-start`, `text-align: start`, `inset-inline-end`), never `left`/`right`.
- French uses non-breaking spaces before `? ! : ;` and inside « ».
- Japanese uses polite です・ます style and system Japanese fonts (`html:lang(ja)` in `app.css`); Google keeps "Find Hub" in Latin script in Japanese.
- Spanish is neutral (Latin America and Spain alike), with *tú*. Android menu names follow Google's Latin American Spanish (`Configuración`); add Spain's name in parentheses where it differs (`Ajustes`, `Protección antirrobo`). Samsung calls its settings app `Ajustes` everywhere.

## Images

- Follow `docs/guide-images.md`. Graphics with text or info (headline headers, checklists, alert mockups) are built by Claude Code as HTML and rendered to PNG with headless Chrome. Images without any text come from ChatGPT using the prompt in that doc.
- Headers are 1600×840 (`static/images/blog/<slug>-header.png`), drawn by `scripts/guide-headers` in one shared style (see "Guide headers" in the doc); in-article checklists 1080×1350.
- When the guide is published, run `npm run optimize-images` (needs `cwebp`, installed with `brew install webp`). It only processes published guides. It creates the WebP versions the site serves and updates `src/lib/responsive-images.json`; without it the image still works, but loads slower.
- No real intruder faces in images; use the owner's own photo or pixelate/blur faces.
- Google Play badges: `static/images/play_badges/<lang>_badge_web_generic.png`, one per language (the official badge from `https://play.google.com/intl/en_us/badges/static/images/badges/<code>_badge_web_generic.png`, e.g. `es-419`, `pt-br`). Trim the padding and resize to 565 px wide, reduce to a small PNG8 (`magick in.png -trim +repage -resize 565x -colors 48 -dither None -strip PNG8:out.png`), and add the language to `BADGES` in `PlayStoreButton.svelte`. Languages without a badge fall back to English.

## Workflow

- Draft guides in batches; the owner (Jakob) reviews every guide before it is published. Never publish unreviewed.
- Drafts have `published: false`. They're left out of the build, index and sitemap, but open at their URL in `npm run dev` (e.g. `http://localhost:5173/blog/<slug>`) for review.
- Publish about one guide per day, never a large batch at once.
- `docs/publish-queue.md` lists the drafts in publishing order. Jakob approves a guide by setting its Approved cell to `yes`. A scheduled task ("Publish next approved guide", daily at 9:00 in the Claude desktop app) publishes the first approved row and pushes it. It publishes the English guide together with every draft translation of it, so one approval covers all languages. Add every new draft as a row there; drafts not listed are never published.
- After adding a guide:
  - add internal links to it from 1 to 3 related existing guides;
  - make sure it appears in the sitemap and the blog index;
  - add its header image, and run `npm run optimize-images` once it's published;
  - run `npm run build` and `npm run check`.
- Verify every Android/Samsung/Google feature name and step against official support pages at the time of writing (names change, e.g. Find My Device is now Find Hub). Never invent steps.

## Writing style

- Plain, specific, calm. Short sentences. No hype, no filler intros ("In today's digital world...").
- Honest about free built-in alternatives; the app is presented as filling a real gap, not as the only option.
- Use CrookCatcher's real data where it helps (12M downloads, 1.2M intruder photos a day, since 2014).
- No filler or slogan lines ("Five minutes now saves a lot later", "the second door"). Test: would the line survive in a Google help page?

## Guide quality

These are CrookCatcher's own guides, not a neutral review site. Check every draft against this list before it goes in the publish queue.

- **No hedged cells or claims.** Never write "Not mentioned" or "Not labeled" in a comparison. State what is known; for anything unknown, ask Jakob (he can test competitor apps himself) or leave the row out.
- **Don't recommend competitors.** Mention them briefly and fairly when the topic needs it (people search for them). The recommendation is CrookCatcher, or Android's free built-in options where those really solve the problem.
- **Don't lead with CrookCatcher's weaknesses**, and no disclaimers like "We make CrookCatcher, so read this with that in mind". State limits calmly, as what the reader can do ("change your PIN, so anyone who tries the old one is photographed").
- **No "someone at home", "someone close to you" or "snooping" framing**, and no praise for features that log another person's activity. The app protects your own phone (Play stalkerware risk; see `docs/play-policy-log.md` in crookcatcher-android).
- **No unsourced statistics or claims about how people behave** ("almost everyone tries a few PINs"). Use CrookCatcher's real numbers instead.
- **Describe CrookCatcher's features exactly as the app does them.** Check the app's strings, not marketing copy. For example: App lock is a pattern lock on CrookCatcher itself, not on other apps; the alert email is sent when the phone is online, or as soon as it reconnects.

## Rules

- No mass-produced pages; quality over volume.
- No topics that drift away from "someone has my phone or tried to get into it".
- Never frame the app as a way to monitor or spy on another person's phone (Play policy risk). Always "protect your own phone".
- No real intruder faces in images; use the owner's own photo or blur faces.
- No user reviews or stories without the person's permission.
- No iPhone-targeted content.
