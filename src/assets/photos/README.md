# Photography

Stock placeholders, held here until the commissioned photography lands.

These are **imported**, not linked. Anything under `src/assets/` goes through
Astro's build pipeline: each `<Image>` call resizes the source to the widths
that layout actually renders, converts to WebP and writes a content-hashed
filename into `/_astro/`, which `public/_headers` caches for a year as
immutable. Files under `public/` are copied out verbatim and get none of that,
so photography does not belong there.

The sources were previously hotlinked from `images.unsplash.com`, which cost a
third-party DNS lookup and TLS handshake before the largest image on the page
could even begin downloading, and shipped full-size JPEGs to phones. The home
page now loads 72 KB of photography on a small screen instead of roughly 500 KB.

## Adding or replacing a photo

1. Put the source in this folder, 1600px on the long edge, JPEG.
2. Import it in the page and render it with `<Image>`, not `<img>`.
3. Set `widths` to the rendered width of the slot and its 2x, and `sizes` to
   the CSS width at each breakpoint. Getting `sizes` wrong is silent: the
   layout still looks right, the browser just downloads the wrong file.

## Sources

Every file is from Unsplash, under the
[Unsplash License](https://unsplash.com/license): free for commercial use, no
attribution required, and self-hosting a copy is permitted. The IDs are kept
so each file can be traced back to its original.

| File                      | Unsplash ID                       |
| ------------------------- | --------------------------------- |
| `office-interior.jpg`     | `photo-1497366754035-f200968a6e72` |
| `reporting-dashboard.jpg` | `photo-1460925895917-afdab827c52f` |
| `reviewing-records.jpg`   | `photo-1454165804606-c3d57bc86b40` |
| `working-meeting.jpg`     | `photo-1517048676732-d65bc937f952` |
| `tax-preparation.jpg`     | `photo-1450101499163-c8848c66ca85` |
| `admin-workspace.jpg`     | `photo-1507003211169-0a1dd7228f2d` |
| `boardroom-table.jpg`     | `photo-1560472354-b33ff0c44a43`    |
| `phone-and-laptop.jpg`    | `photo-1611224923853-80b023f02d71` |
| `mobile-finances.jpg`     | `photo-1563986768609-322da13575f3` |
| `digital-workspace.jpg`   | `photo-1551288049-bebda4e38f71`    |
| `window-workspace.jpg`    | `photo-1497215728101-856f4ea42174` |

Retrieved at `?auto=format&fit=crop&w=1600&q=82`.
