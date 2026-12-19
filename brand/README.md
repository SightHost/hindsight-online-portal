# Brand source assets

Master files. Nothing in this folder is served: it sits outside `public/`
so it never reaches the CDN. Export derived assets into `public/images/`.

## Hindsight_Online_Logo.png

The supplied logo master. Three assets are derived from it and committed
under `public/`:

- `images/logo-online.png` — trimmed and resized for the light navbar, with
  the white ground keyed out to alpha.
- `images/logo-online-dark.png` — same, but only unsaturated pixels are
  inverted, so the two greens stay pixel-identical across themes.
- `Favicon/android-icon-512x512.png` — the master resized. Chrome will not
  offer to install the site without a 512px icon in the manifest.

The two navbar variants must stay pixel-aligned inside the same 260x240 box
or the mark jumps sideways when the theme toggle swaps one for the other.

## Scripts

Run from the repo root; both need Pillow (`pip install pillow`).

- `make-og-image.py` — builds `public/images/og-hindsight-online.jpg`, the
  1200x630 card that WhatsApp, Facebook and LinkedIn show for a shared link.
  Re-run it whenever the headline or the logo changes.
- `key-light-logo.py` — drops the white ground of `logo-online.png` to
  transparency in place. Already applied; kept for the record and in case the
  file is ever re-exported from the master.

The palette in `src/styles/app.css` is sampled from this file. `--ink`
(`#13120e`) is the wordmark black; `--fill` (`#aac134`) and `--accent`
(`#446619`) are the logo greens, with the accent deepened to clear WCAG
AA as body text.
