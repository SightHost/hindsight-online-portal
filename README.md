# Hindsight Online Portal

The marketing website for **Hindsight Online**, an accounting and business
administration firm in Sandton and part of the Hindsight Consulting group.
Built with [Astro](https://astro.build) and hosted on **Cloudflare Pages**.

## Stack

- **Astro 5** — static site generator, `output: 'static'`
- **Plain CSS** — one stylesheet, `src/styles/app.css`, holding the design
  tokens, the light and dark palettes and every component
- **astro-icon** with **Phosphor** (`@iconify-json/ph`) — the single icon family
- **@astrojs/sitemap** — writes `sitemap-index.xml` at build time
- **Geist** and **Geist Mono** via `@fontsource-variable`, self-hosted
- **Cloudflare Pages** — hosting and CDN
- **Cloudflare Pages Functions** — the contact form handler,
  `functions/api/contact.js`
- **Resend** — transactional email

## Local development

Requires Node.js 22 (see `.nvmrc`).

```sh
npm ci
npm run dev       # http://localhost:4321
npm run build     # output to ./dist
npm run preview   # serve the built site
```

**`npm run dev` does not run the contact form.** Pages Functions are a
Cloudflare runtime feature and `astro dev` knows nothing about them, so
`POST /api/contact` returns 404 and every submission lands in the form's error
branch. The client-side validation still works. To exercise the real thing:

```sh
npm run build
npx wrangler pages dev ./dist --compatibility-date=2024-11-01
```

Put local-only secrets in `.dev.vars` at the repo root (gitignored; copy
`.dev.vars.example`):

```
RESEND_API_KEY=re_xxx
CONTACT_TO_EMAIL=info@hindsightonline.co.za
CONTACT_FROM_EMAIL=noreply@hindsightonline.co.za
```

## Project structure

```
src/
  pages/          One .astro file per URL
  layouts/        BaseLayout.astro wraps every page
  components/     Navbar, Footer, StickyCTA
  data/           site.ts, the firm's own name, address and phone
  assets/photos/  Photography. Built and optimised, never served raw.
  styles/         app.css, the whole design system
public/           Served as-is at the site root
  Favicon/        Full icon set plus manifest.json
  images/         Logos, team photos and the social share card
  _headers        Cloudflare security and caching rules
  robots.txt      Crawler rules and the sitemap pointer
functions/api/    Cloudflare Pages Functions (POST /api/contact)
brand/            Logo masters and the scripts that derive assets from them.
                  Outside public/, so never served.
```

## Design system notes

`src/styles/app.css` is the single source of truth. Two things are easy to
break by accident:

- **Theming has three states.** Light lives on a bare `:root`, the system
  preference is handled by `@media (prefers-color-scheme: dark)` guarded with
  `:root:not([data-theme='light'])`, and the toggle sets
  `:root[data-theme='dark']`. A colour defined only inside a media query will
  break one of the three.
- **Lime `#aac134` is a fill, not a text colour.** It measures 2.01:1 on white
  and fails WCAG AA. Use it behind ink text (9.27:1). For coloured text use
  `--accent` (`#446619`, 6.19:1).

Reveal animations are gated behind a `.js` class so content stays visible
without JavaScript, and are driven by IntersectionObserver. Do not add scroll
listeners.

Lift and zoom effects live inside `@media (hover: hover)`. A tap latches
`:hover` on a touch screen, so an unguarded card stays raised and its photo
stays zoomed for the rest of the scroll.

## Images

There are two homes for an image, and the difference matters:

- **`src/assets/photos/`** — photography. Imported into a page and rendered
  with `<Image>` from `astro:assets`. The build resizes each one to the widths
  the layout actually uses, converts to WebP and writes a content-hashed name
  into `/_astro/`, which `_headers` caches for a year as immutable.
  See `src/assets/photos/README.md` before adding one: `widths` and `sizes`
  have to match the slot, and getting `sizes` wrong fails silently.
- **`public/images/`** — logos, team portraits and the share card. Copied out
  verbatim with no processing, because their URLs are referenced from outside
  the build (the manifest, the `og:image` tag, the structured data).

Nothing is hotlinked. The photography was previously pulled from
`images.unsplash.com`, which cost a third-party DNS lookup and TLS handshake
before the largest image on the page could start downloading. The home page
now loads about 72 KB of photography on a phone instead of roughly 500 KB.

## SEO and link previews

`src/data/site.ts` holds the firm's name, address, phone, hours and social
profiles. `BaseLayout.astro` reads it to emit the `og:*` block and a
JSON-LD `@graph` (`AccountingService` + `WebSite` + `WebPage`, plus a
`BreadcrumbList` on inner pages). The Contact page and Footer print the same
details, so **edit `site.ts` and the page together** or the structured data
will stop matching what a visitor reads, which is what breaks a Google
Business listing's link to its own site.

Pages can pass extra nodes into the graph with the `schema` prop. Pricing
uses it for `FAQPage` and `OfferCatalog`.

The share card is `public/images/og-hindsight-online.jpg`, 1200x630, built by
`brand/make-og-image.py`. WhatsApp is the fussiest consumer of it:

- The URL must be absolute and must not redirect.
- `og:image:width` and `og:image:height` must be present or the preview
  falls back to a small square thumbnail.
- The file must stay well under 300 KB. It is currently ~61 KB.
- **Previews are cached per URL for weeks.** After changing the card or the
  copy, re-scrape the URL at
  [developers.facebook.com/tools/debug](https://developers.facebook.com/tools/debug/);
  WhatsApp reads Facebook's cache. Sharing the link with a `?v=2` query is
  the quick way to see a change immediately.

## Deployment

**Cloudflare Pages is production.** It auto-deploys on push to `main`. The
connection is configured in the Cloudflare dashboard, not in this repo.

- Framework preset: **Astro**
- Build command: `npm run build`
- Build output directory: `dist`
- Node version: `22`

Required environment variables in the Pages project, without which the contact
form accepts submissions but sends nothing:

- `RESEND_API_KEY`
- `CONTACT_TO_EMAIL`
- `CONTACT_FROM_EMAIL`

`.github/workflows/deploy.yml` uploads `dist/` to a cPanel host over FTP. It is
a **manual fallback only** (`workflow_dispatch`) and is not equivalent to
Pages: Apache ignores `public/_headers`, and there is no runtime for
`functions/api/contact.js`, so the contact form cannot send from that host.
