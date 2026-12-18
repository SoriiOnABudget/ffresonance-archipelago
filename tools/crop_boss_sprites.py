"""Cut one whole-body frame of each boss out of its battle sprite sheet, for the PopTracker panel.

The bosses are 2D sprite sheets, not models (FFRS/Content/Chara/monster/monster<NNN>/monster<NNN>_tex).
Some sheets hold whole frames; others hold loose parts the battle puts together, and those keep
their face icon. Which sheet and which box to cut for each boss is in `tools/boss_sprites.json`,
chosen by eye (the user, 2026-12-18):

    { "<boss name>": {"sheet": "monster123/monster123_tex.png", "box": [x, y, w, h]}, ... }

The pictures are the game's art: they go into the local pack only, never into a shared one.

    python tools/crop_boss_sprites.py --textures dump/textures --out dist/poptracker
writes images/icons/bosses/<slug>.png; then run gen_poptracker.py --refresh-layouts, which takes
a boss's sprite over its face when the file is there.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_poptracker import _slug  # noqa: E402
from place_poptracker_pins import png_read, png_write  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[1]
MONSTER_DIR = ("FFRS", "Content", "Chara", "monster")
SPRITE_DIR = Path("images") / "icons" / "bosses"


def crop(w: int, h: int, bpp: int, px: bytearray, box: list[int]) -> tuple[int, int, bytearray]:
    """The box [x, y, w, h], clipped to the sheet, as RGBA."""
    x0, y0 = max(0, box[0]), max(0, box[1])
    x1, y1 = min(w, box[0] + box[2]), min(h, box[1] + box[3])
    if x1 <= x0 or y1 <= y0:
        raise ValueError(f"box {box} is outside the {w}x{h} sheet")
    out = bytearray()
    for y in range(y0, y1):
        row = px[(y * w + x0) * bpp:(y * w + x1) * bpp]
        if bpp == 4:
            out += row
        else:
            for i in range(0, len(row), 3):
                out += row[i:i + 3] + b"\xff"
    return x1 - x0, y1 - y0, out


def trim(w: int, h: int, px: bytearray) -> tuple[int, int, bytearray]:
    """Drop the see-through border around the figure."""
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if px[(y * w + x) * 4 + 3]:
                xs.append(x)
                ys.append(y)
    if not xs:
        return w, h, px
    x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
    out = bytearray()
    for y in range(y0, y1):
        out += px[(y * w + x0) * 4:(y * w + x1) * 4]
    return x1 - x0, y1 - y0, out


def square(w: int, h: int, px: bytearray) -> tuple[int, bytearray]:
    """Centre the figure on a see-through square, so PopTracker does not stretch it."""
    side = max(w, h)
    out = bytearray(side * side * 4)
    ox, oy = (side - w) // 2, side - h  # stand on the bottom edge
    for y in range(h):
        start = ((oy + y) * side + ox) * 4
        out[start:start + w * 4] = px[y * w * 4:(y + 1) * w * 4]
    return side, out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--textures", type=Path, default=REPO_ROOT / "dump" / "textures")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "dist" / "poptracker")
    ap.add_argument("--list", type=Path, default=REPO_ROOT / "tools" / "boss_sprites.json")
    args = ap.parse_args(argv)

    boxes = json.loads(args.list.read_text(encoding="utf-8"))
    root = args.textures.joinpath(*MONSTER_DIR)
    made, missing = 0, []
    for name, spec in boxes.items():
        sheet = root / spec["sheet"]
        if not sheet.is_file():
            missing.append(f"{name}: {spec['sheet']}")
            continue
        w, h, bpp, px = png_read(sheet)
        cw, ch, cpx = trim(*crop(w, h, bpp, px, spec["box"]))
        side, spx = square(cw, ch, cpx)
        png_write(args.out / SPRITE_DIR / f"{_slug(name)}.png", side, side, 4, spx)
        made += 1
    print(f"boss sprites: {made} written to {args.out / SPRITE_DIR}, {len(missing)} sheets missing")
    for line in missing:
        print("  missing", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
