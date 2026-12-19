"""Build the social share card from the logo master.

    python brand/make-og-image.py

Writes public/images/og-hindsight-online.jpg at 1200x630, the size Facebook,
LinkedIn and WhatsApp all crop against. WhatsApp is the strictest consumer:
it wants a JPEG or PNG well under 300 KB, fetched in one hop with no
redirect, so the output is a quality-88 JPEG rather than a PNG.

Type is Segoe UI Semibold, not Geist. Geist ships from @fontsource-variable
as woff2 only and Pillow cannot read woff2. The card is a thumbnail rendered
at roughly 300 px wide in a chat bubble, where the two grotesques are not
tellable apart; the brand-critical typography is inside the logo itself.
"""

from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H = 1200, 630

# Sampled from the logo master's own ground, so the mark composites without a
# visible seam. See brand/README.md.
BG = (254, 254, 253)
INK = (19, 18, 14)  # --ink
INK_2 = (79, 83, 71)  # --ink-2
FILL = (170, 193, 52)  # --fill, the logo lime

FONT_SEMIBOLD = "C:/Windows/Fonts/seguisb.ttf"
FONT_REGULAR = "C:/Windows/Fonts/segoeui.ttf"

HEADLINE = ["Accounting, tax and", "compliance, handled."]
SUBLINE = "For South African SMEs \u00b7 Randburg, since 2017"
DOMAIN = "hindsightonline.co.za"


def trimmed_logo():
    """Crop the master to the mark and key its ground out to transparency.

    The supplied logo has an opaque, very slightly warm off-white ground that
    is not uniform. Pasting it flat onto the card leaves a visible rectangle,
    so the ground is turned into alpha instead: pixels at or above CLEAR are
    fully transparent, at or below SOLID fully opaque, and the band between
    the two ramps so anti-aliased edges stay smooth.
    """
    logo = Image.open("brand/Hindsight_Online_Logo.png").convert("RGB")

    CLEAR, SOLID = 248, 236
    # The darkest channel tracks ink and both greens while ignoring the ground.
    floor = logo.split()[0]
    for channel in logo.split()[1:]:
        floor = ImageChops.darker(floor, channel)

    alpha = floor.point(
        lambda v: 0 if v >= CLEAR else 255 if v <= SOLID else round(255 * (CLEAR - v) / (CLEAR - SOLID))
    )
    logo.putalpha(alpha)
    return logo.crop(alpha.getbbox())


def main():
    card = Image.new("RGB", (W, H), BG)

    logo = trimmed_logo()
    logo_h = 340
    logo_w = round(logo.width * logo_h / logo.height)
    logo = logo.resize((logo_w, logo_h), Image.LANCZOS)
    # +16 optically centres the pair: the foot rule and the mark's lower arc
    # both read as lighter than the solid disc above them.
    logo_x, logo_y = 92, (H - 10 - logo_h) // 2 + 16
    card.paste(logo, (logo_x, logo_y), logo)

    draw = ImageDraw.Draw(card)
    head_font = ImageFont.truetype(FONT_SEMIBOLD, 58)
    sub_font = ImageFont.truetype(FONT_REGULAR, 27)
    domain_font = ImageFont.truetype(FONT_SEMIBOLD, 27)

    x = logo_x + logo_w + 76
    line_h = 74
    # Headline lines, then the rule with its air, then the two footer lines.
    block_h = line_h * len(HEADLINE) + 24 + 6 + 40 + 42 + 34
    y = (H - 10 - block_h) // 2 + 16

    for line in HEADLINE:
        draw.text((x, y), line, font=head_font, fill=INK)
        y += line_h

    y += 24
    draw.rounded_rectangle([x, y, x + 72, y + 6], radius=3, fill=FILL)
    y += 40

    draw.text((x, y), SUBLINE, font=sub_font, fill=INK_2)
    y += 42
    draw.text((x, y), DOMAIN, font=domain_font, fill=INK)

    # Brand rule along the foot, the one piece of colour at thumbnail size.
    draw.rectangle([0, H - 10, W, H], fill=FILL)

    out = "public/images/og-hindsight-online.jpg"
    card.save(out, "JPEG", quality=88, optimize=True, progressive=False)

    import os

    print(f"{out}  {W}x{H}  {os.path.getsize(out) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
