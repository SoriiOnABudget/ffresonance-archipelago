"""Renders the PopTracker exit marks' pictures into tools/poptracker_assets/ (2027-01-01, idea 47).

    python tools/render_exit_assets.py --font <Cinzel-Bold.ttf> --digit-font <Inter-ExtraBold.ttf>

The map tabs mark each exit (place_poptracker_pins.py): two ends of one passage share a numbered
circle, and an exit to the world map has a "World Map" label in a blue menu window (the user
picked this look, 2027-01-01). The pins script has no font renderer, so the digits and the label
are drawn once here, with Pillow: the label in Cinzel, the numbers in Inter, as Cinzel's "1" read
as an "I" in a small circle (both SIL Open Font License 1.1, licences in tools/poptracker_assets/OFL-*.txt), and the pictures are kept in the repository. Run this again
only to change their look.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent / "poptracker_assets"
BADGE_RADIUS = 11    # pixels, as EXIT_RADIUS in the pins script
DIGIT_SIZE = 14      # pixels: the circles' numbers
LABEL_SIZE = 12      # pixels: the "World Map" lettering
LABEL_TEXT = "World Map"


def shadowed(draw_text, size, offset=(1, 1)) -> Image.Image:
    """White text with a soft dark drop shadow, on a transparent picture of `size`."""
    shadow = Image.new("L", size, 0)
    draw_text(ImageDraw.Draw(shadow), offset, 255)
    shadow = shadow.filter(ImageFilter.GaussianBlur(0.8))
    pic = Image.new("RGBA", size, (0, 0, 0, 0))
    pic.paste(Image.new("RGBA", size, (0, 0, 20, 230)), (0, 0), shadow)
    text = Image.new("L", size, 0)
    draw_text(ImageDraw.Draw(text), (0, 0), 255)
    pic.paste(Image.new("RGBA", size, (255, 255, 255, 255)), (0, 0), text)
    return pic


def label(font_path: Path) -> None:
    """A blue menu window: a dark-to-mid blue gradient, a thin silver rounded border, white serif
    capitals with a shadow."""
    font = ImageFont.truetype(str(font_path), LABEL_SIZE)
    box = font.getbbox(LABEL_TEXT)
    tw, th = box[2] - box[0], box[3] - box[1]
    pad_x, pad_y = 6, 4
    w, h = tw + 2 * pad_x + 2, th + 2 * pad_y + 2
    grad = Image.new("RGBA", (w, h))
    for y in range(h):
        t = y / max(1, h - 1)
        top, bottom = (36, 62, 170), (10, 18, 72)
        grad.paste(tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (240,), (0, y, w, y + 1))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=4, fill=255)
    pic = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pic.paste(grad, (0, 0), mask)
    ImageDraw.Draw(pic).rounded_rectangle((0, 0, w - 1, h - 1), radius=4, outline=(225, 230, 245, 255), width=1)
    text = shadowed(lambda dr, o, fill: dr.text((o[0] - box[0], o[1] - box[1]), LABEL_TEXT, font=font, fill=fill),
                    (tw + 2, th + 2))
    pic.alpha_composite(text, (pad_x, pad_y))
    pic.save(OUT / "world_map_label.png")


# The circles' colours, one per number (number n takes (n - 1) % 12), and the lifts' dark slate.
# place_poptracker_pins.py has the same lists (tests/tools/test_render_exit_assets.py compares them).
EXIT_COLOURS = [(214, 64, 64), (226, 168, 36), (60, 150, 230), (70, 180, 90), (170, 90, 210),
                (230, 110, 30), (40, 180, 180), (220, 80, 160), (140, 100, 60), (120, 130, 150),
                (160, 200, 60), (90, 90, 220)]
LIFT_COLOUR = (52, 60, 78)
MARK_NUMBERS = 40     # numbered circles drawn; a place has at most 11 passages (2027-01-01)


def mark(font_path: Path) -> None:
    """Each finished circle, its number or lift letter in it, as one picture: drawn four times over,
    the text's visible ink centred on the circle's centre, then scaled down. The circle's centre is
    the middle of the picture's middle pixel, so it lands the same wherever it is pasted: the text
    was drawn apart and rounded to whole pixels, and sat up to a pixel off, differently in two
    circles of one number (the user, 2027-01-01). The text has an even dark halo all round, not a
    drop shadow to the lower right, which made it look further off."""
    k, r = 4, BADGE_RADIUS
    size = 2 * r + 3                      # odd: one middle pixel
    big = size * k
    c = big / 2
    font = ImageFont.truetype(str(font_path), DIGIT_SIZE * k)
    texts = [(str(n), EXIT_COLOURS[(n - 1) % len(EXIT_COLOURS)]) for n in range(1, MARK_NUMBERS + 1)]
    texts += [(ch, LIFT_COLOUR) for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    for text, colour in texts:
        pic = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        # A gold rim and a shaded fill, light at the top (the user chose this look from the lift
        # drafts for the numbers too, 2027-01-01). A thin dark line parts the rim from a yellow
        # or orange fill.
        rim_out, line_r, fill_r = (r + 0.5) * k, (r - 1.2) * k, (r - 1.6) * k
        shape, line, inner = (Image.new("L", (big, big), 0) for _ in range(3))
        for m, rad in ((shape, rim_out), (line, line_r), (inner, fill_r)):
            ImageDraw.Draw(m).ellipse((c - rad, c - rad, c + rad, c + rad), fill=255)
        rim, fill = Image.new("RGBA", (big, big)), Image.new("RGBA", (big, big))
        light = tuple(min(255, round(v * 1.25)) for v in colour)
        dark = tuple(round(v * 0.6) for v in colour)
        for y in range(big):
            t = y / (big - 1)
            rim.paste(tuple(round(a + (b - a) * t) for a, b in zip((255, 226, 140), (176, 120, 30))) + (255,),
                      (0, y, big, y + 1))
            fill.paste(tuple(round(a + (b - a) * t) for a, b in zip(light, dark)) + (255,), (0, y, big, y + 1))
        pic.paste(rim, (0, 0), shape)
        pic.paste(Image.new("RGBA", (big, big), (40, 24, 6, 255)), (0, 0), line)
        pic.paste(fill, (0, 0), inner)
        ink = Image.new("L", (big, big), 0)
        ImageDraw.Draw(ink).text((0, 0), text, font=font, fill=255)
        box = ink.getbbox()
        ink = ink.crop(box)
        left = round(c - (box[2] - box[0]) / 2)
        top = round(c - (box[3] - box[1]) / 2)
        mask = Image.new("L", (big, big), 0)
        mask.paste(ink, (left, top))
        halo = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2 * k))
        pic.paste(Image.new("RGBA", (big, big), (0, 0, 20, 255)), (0, 0), halo.point(lambda a: a * 0.55))
        pic.paste(Image.new("RGBA", (big, big), (255, 255, 255, 255)), (0, 0), mask)
        name = f"mark_{text}.png"
        pic.resize((size, size), Image.BOX).save(OUT / name)      # an even average, no ringing


LIFT_STYLES = ("crystal",)   # the user chose the crystal from three drafts (2027-01-01: the grey "boring and
# uninspired"); gold jewel and a colour per lift were the others. The slate circle stays mark_<letter>.png
LIFT_HUES = [(200, 60, 80), (40, 140, 200), (60, 160, 90), (200, 120, 40), (140, 80, 190), (30, 160, 160)]


def lift_marks(font_path: Path) -> None:
    """Three looks for the lift marks, drawn the way mark() draws the circles (four times over, the
    letter's ink centred, scaled down by area average):
    - gold: a deep blue-violet jewel with a gold rim, like a menu cursor gem;
    - crystal: a pale blue crystal diamond with a lit facet, the series' crystal;
    - colours: each lift its own colour, with a gold rim."""
    k, r = 4, BADGE_RADIUS
    size = 2 * r + 3
    big = size * k
    c = big / 2
    font = ImageFont.truetype(str(font_path), DIGIT_SIZE * k)
    gold_hi, gold_lo = (255, 226, 140), (176, 120, 30)
    for style in LIFT_STYLES:
        for n, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
            pic = Image.new("RGBA", (big, big), (0, 0, 0, 0))
            shape = Image.new("L", (big, big), 0)
            inner = Image.new("L", (big, big), 0)
            ro, ri = (r + 0.5) * k, (r - 1.5) * k
            if style == "crystal":
                ro, ri = ro * 1.12, ri * 1.12
                ImageDraw.Draw(shape).polygon([(c, c - ro), (c + ro, c), (c, c + ro), (c - ro, c)], fill=255)
                ImageDraw.Draw(inner).polygon([(c, c - ri), (c + ri, c), (c, c + ri), (c - ri, c)], fill=255)
            else:
                ImageDraw.Draw(shape).ellipse((c - ro, c - ro, c + ro, c + ro), fill=255)
                ImageDraw.Draw(inner).ellipse((c - ri, c - ri, c + ri, c + ri), fill=255)
            rim = Image.new("RGBA", (big, big))
            fill = Image.new("RGBA", (big, big))
            for y in range(big):
                t = y / (big - 1)
                if style == "crystal":
                    rim_c = (235, 245, 255)
                    top, bottom = (150, 210, 250), (40, 90, 190)
                else:
                    rim_c = tuple(round(a + (b - a) * t) for a, b in zip(gold_hi, gold_lo))
                    if style == "gold":
                        top, bottom = (70, 70, 190), (20, 16, 80)
                    else:
                        hue = LIFT_HUES[n % len(LIFT_HUES)]
                        top = tuple(min(255, round(v * 1.25)) for v in hue)
                        bottom = tuple(round(v * 0.6) for v in hue)
                rim.paste(rim_c + (255,), (0, y, big, y + 1))
                fill.paste(tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,), (0, y, big, y + 1))
            pic.paste(rim, (0, 0), shape)
            pic.paste(fill, (0, 0), inner)
            if style == "crystal":      # a lit upper-left facet
                facet = Image.new("L", (big, big), 0)
                ImageDraw.Draw(facet).polygon([(c, c - ri), (c - ri, c), (c, c)], fill=70)
                pic.paste(Image.new("RGBA", (big, big), (255, 255, 255, 255)), (0, 0), facet)
            ink = Image.new("L", (big, big), 0)
            ImageDraw.Draw(ink).text((0, 0), ch, font=font, fill=255)
            box = ink.getbbox()
            ink = ink.crop(box)
            mask = Image.new("L", (big, big), 0)
            mask.paste(ink, (round(c - (box[2] - box[0]) / 2), round(c - (box[3] - box[1]) / 2)))
            halo = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2 * k))
            pic.paste(Image.new("RGBA", (big, big), (0, 0, 20, 255)), (0, 0), halo.point(lambda a: a * 0.6))
            pic.paste(Image.new("RGBA", (big, big), (255, 255, 255, 255)), (0, 0), mask)
            pic.resize((size, size), Image.BOX).save(OUT / f"lift_{style}_{ch}.png")


def number_crystals(font_path: Path) -> None:
    """A draft for the user ("Maybe crystals as well but with colours?", 2027-01-01): each number
    as a crystal in its colour, drawn like the lift crystal (num_crystal_<n>.png)."""
    k, r = 4, BADGE_RADIUS
    size = 2 * r + 3
    big = size * k
    c = big / 2
    font = ImageFont.truetype(str(font_path), DIGIT_SIZE * k)
    narrow = ImageFont.truetype(str(font_path), round(DIGIT_SIZE * k * 0.8))   # two digits
    for n in range(1, MARK_NUMBERS + 1):
        colour = EXIT_COLOURS[(n - 1) % len(EXIT_COLOURS)]
        text = str(n)
        ro, ri = (r + 0.5) * k * 1.12, (r - 1.5) * k * 1.12
        pic = Image.new("RGBA", (big, big), (0, 0, 0, 0))
        shape, inner = Image.new("L", (big, big), 0), Image.new("L", (big, big), 0)
        ImageDraw.Draw(shape).polygon([(c, c - ro), (c + ro, c), (c, c + ro), (c - ro, c)], fill=255)
        ImageDraw.Draw(inner).polygon([(c, c - ri), (c + ri, c), (c, c + ri), (c - ri, c)], fill=255)
        fill = Image.new("RGBA", (big, big))
        light = tuple(min(255, round(v * 1.3)) for v in colour)
        dark = tuple(round(v * 0.55) for v in colour)
        for y in range(big):
            t = y / (big - 1)
            fill.paste(tuple(round(a + (b - a) * t) for a, b in zip(light, dark)) + (255,), (0, y, big, y + 1))
        pic.paste(Image.new("RGBA", (big, big), (235, 245, 255, 255)), (0, 0), shape)
        pic.paste(fill, (0, 0), inner)
        facet = Image.new("L", (big, big), 0)
        ImageDraw.Draw(facet).polygon([(c, c - ri), (c - ri, c), (c, c)], fill=70)
        pic.paste(Image.new("RGBA", (big, big), (255, 255, 255, 255)), (0, 0), facet)
        ink = Image.new("L", (big, big), 0)
        ImageDraw.Draw(ink).text((0, 0), text, font=narrow if len(text) > 1 else font, fill=255)
        box = ink.getbbox()
        ink = ink.crop(box)
        mask = Image.new("L", (big, big), 0)
        mask.paste(ink, (round(c - (box[2] - box[0]) / 2), round(c - (box[3] - box[1]) / 2)))
        halo = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2 * k))
        pic.paste(Image.new("RGBA", (big, big), (0, 0, 20, 255)), (0, 0), halo.point(lambda a: a * 0.6))
        pic.paste(Image.new("RGBA", (big, big), (255, 255, 255, 255)), (0, 0), mask)
        pic.resize((size, size), Image.BOX).save(OUT / f"num_crystal_{n}.png")


def badge() -> None:
    """The world exit as a badge the size of a number circle: the label's blue, its silver rim and a
    small white globe, no text (the user found the label too big and noisy, 2027-01-01). Drawn
    four times over and scaled down, so the edges are smooth."""
    k, r = 4, BADGE_RADIUS
    size = (2 * r + 2) * k
    pic = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    grad = Image.new("RGBA", (size, size))
    for y in range(size):
        t = y / (size - 1)
        top, bottom = (36, 62, 170), (10, 18, 72)
        grad.paste(tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,), (0, y, size, y + 1))
    mask = Image.new("L", (size, size), 0)
    c = size / 2
    ImageDraw.Draw(mask).ellipse((c - r * k, c - r * k, c + r * k, c + r * k), fill=255)
    pic.paste(grad, (0, 0), mask)
    dr = ImageDraw.Draw(pic)
    dr.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), outline=(245, 245, 250, 255), width=int(1.5 * k))
    g, line = 6.2 * k, max(1, int(1.1 * k))          # the globe's radius and its lines
    white = (255, 255, 255, 255)
    dr.ellipse((c - g, c - g, c + g, c + g), outline=white, width=line)
    dr.ellipse((c - g * 0.45, c - g, c + g * 0.45, c + g), outline=white, width=line)
    dr.line((c - g, c, c + g, c), fill=white, width=line)
    for f in (-0.55, 0.55):
        half = g * (1 - f * f) ** 0.5
        dr.line((c - half, c + f * g, c + half, c + f * g), fill=white, width=line)
    pic.resize((size // k, size // k), Image.LANCZOS).save(OUT / "world_map_badge.png")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--font", type=Path, required=True, help="Cinzel-Bold.ttf (Google Fonts, OFL)")
    ap.add_argument("--digit-font", type=Path, required=True, help="Inter-ExtraBold.ttf (Google Fonts, OFL)")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    label(args.font)
    badge()
    mark(args.digit_font)
    lift_marks(args.digit_font)
    number_crystals(args.digit_font)
    print(f"wrote the digits and the label to {OUT}")


if __name__ == "__main__":
    main()
