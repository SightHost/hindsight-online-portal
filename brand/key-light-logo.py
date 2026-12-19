"""Drop the light navbar logo's white ground to transparency, in place.

    python brand/key-light-logo.py

public/images/logo-online-dark.png was already keyed when it was derived;
logo-online.png was not, so the light navbar and footer showed the mark
inside a white rectangle against the warm off-white page (--bg #f7f7f4).

The existing file is keyed rather than re-derived from the master on purpose:
the two variants must stay pixel-aligned inside the same 260x240 box, or the
mark jumps sideways when the theme toggle swaps one for the other.
"""

from PIL import Image, ImageChops

SRC = "public/images/logo-online.png"

# Fully transparent at or above CLEAR, fully opaque at or below SOLID, ramped
# between the two so the anti-aliased edges of the wordmark stay smooth.
CLEAR, SOLID = 248, 236


def main():
    logo = Image.open(SRC).convert("RGB")

    # The darkest channel follows the ink and both greens and ignores the
    # ground, which is a warm off-white rather than pure #fff.
    floor = logo.split()[0]
    for channel in logo.split()[1:]:
        floor = ImageChops.darker(floor, channel)

    alpha = floor.point(
        lambda v: 0
        if v >= CLEAR
        else 255
        if v <= SOLID
        else round(255 * (CLEAR - v) / (CLEAR - SOLID))
    )

    logo.putalpha(alpha)
    logo.save(SRC, "PNG", optimize=True)

    import os

    print(f"{SRC}  {logo.size[0]}x{logo.size[1]}  {os.path.getsize(SRC) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
