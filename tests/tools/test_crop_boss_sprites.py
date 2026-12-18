"""Tests for tools/crop_boss_sprites.py and the boss sprite pick in gen_poptracker.py (2026-12-18)."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

sys.path.insert(0, str(paths.REPO / "tools"))
import crop_boss_sprites  # noqa: E402
import gen_poptracker  # noqa: E402
from place_poptracker_pins import png_read, png_write  # noqa: E402


class TestCropBossSprites(unittest.TestCase):
    def setUp(self) -> None:
        self.work = Path(tempfile.mkdtemp(prefix="ffrap_bs_"))

    def tearDown(self) -> None:
        shutil.rmtree(self.work, ignore_errors=True)

    def test_crop_trims_and_squares_the_frame(self) -> None:
        # A 16x8 sheet, two frames of 8x8; the first frame has a 2x4 figure at (3, 2).
        w, h = 16, 8
        px = bytearray(w * h * 4)
        for y in range(2, 6):
            for x in range(3, 5):
                px[(y * w + x) * 4:(y * w + x) * 4 + 4] = b"\x10\x20\x30\xff"
        px[(0 * w + 12) * 4 + 3] = 255  # a pixel in the second frame, outside the box
        sheet = self.work / "tex" / "FFRS" / "Content" / "Chara" / "monster" / "monster001" / "monster001_tex.png"
        png_write(sheet, w, h, 4, px)
        listing = self.work / "list.json"
        listing.write_text(json.dumps({
            "Earth Shrine: Belmodar": {"sheet": "monster001/monster001_tex.png", "box": [0, 0, 8, 8]},
            "Rukh Cave": {"sheet": "monster999/monster999_tex.png", "box": [0, 0, 8, 8]},
        }), encoding="utf-8")
        out = self.work / "pack"
        crop_boss_sprites.main(["--textures", str(self.work / "tex"), "--out", str(out), "--list", str(listing)])
        made = out / "images" / "icons" / "bosses" / "earth_shrine_belmodar.png"
        self.assertTrue(made.is_file())
        self.assertFalse((out / "images" / "icons" / "bosses" / "rukh_cave.png").exists())
        sw, sh, bpp, spx = png_read(made)
        self.assertEqual((sw, sh, bpp), (4, 4, 4))  # 2x4 figure on a 4x4 square
        self.assertEqual(spx[3], 0)  # left of the figure is see-through
        self.assertEqual(spx[(0 * 4 + 1) * 4 + 3], 255)  # the figure, centred
        self.assertEqual(gen_poptracker._slug("Earth Shrine: Belmodar"), "earth_shrine_belmodar")

    def test_generator_prefers_the_sprite(self) -> None:
        out = self.work / "pack"
        sprite = out / "images" / "icons" / "bosses" / "earth_shrine_belmodar.png"
        png_write(sprite, 1, 1, 4, bytearray(4))
        gen_poptracker.generate_pack(out_dir=out, textures_dir=None, coords_path=None, copy_textures=False)
        items = json.loads((out / "items" / "items.json").read_text(encoding="utf-8"))
        by_name = {i["name"]: i for i in items}
        self.assertEqual(by_name["Earth Shrine: Belmodar"]["img"], "images/icons/bosses/earth_shrine_belmodar.png")
        self.assertIn("ICON_UnitFace_mons", by_name["Rukh Cave"]["img"])


    def test_chocobo_is_tinted_yellow(self) -> None:
        """The user (2026-12-18): the chocobo in chocobo yellow, from the game's grey map icon."""
        out = self.work / "pack"
        src_rel, dest_rel, _ = gen_poptracker.TINTED_ICONS["chocobo"]
        png_write(out / src_rel, 2, 1, 4, bytearray(b"\xc8\xc8\xc8\xff\x00\x00\x00\x00"))
        self.assertEqual(gen_poptracker.tint_icons(out), 1)
        w, h, bpp, px = png_read(out / dest_rel)
        r, g, b, a = px[0:4]
        self.assertEqual(a, 255)
        self.assertGreater(r, 150)
        self.assertGreater(g, 120)
        self.assertLess(b, 60)
        self.assertEqual(px[7], 0)  # see-through stays see-through


if __name__ == "__main__":
    unittest.main()
