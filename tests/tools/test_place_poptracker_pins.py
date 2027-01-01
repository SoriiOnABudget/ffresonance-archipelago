"""Tests for tools/place_poptracker_pins.py and the map following in gen_poptracker.py (idea 47):
a pin's pixel from a capture area, the world map tabs named by continent, each pinned check made
its own child location with its AP id pointing at it, and archipelago.lua opening the tab the
player stands on and lighting a beaten boss (via lupa).
"""
from __future__ import annotations

import csv
import json
import shutil
import struct
import sys
import tempfile
import math
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

sys.path.insert(0, str(paths.REPO / "tools"))
import gen_poptracker  # noqa: E402
import place_poptracker_pins as pins  # noqa: E402

try:
    from lupa import lua54
    HAS_LUPA = True
except ImportError:
    lua54 = None
    HAS_LUPA = False

MC = "FFRS/Content/UI/Textures/MapCapture/"
# Real rows of DA_MapLandCapture (2026-12-17): Mitra's town picture, one of its houses, and the
# world map's Grandshelt picture.
AREAS = [
    dict(map_id=2000, area_id=1, png=MC + "Town_01Gra_20/Town_01Gra_20_1.png", png_w=512, png_h=512,
         world_x=3800, world_y=-575, box_x=5600, box_y=6450, base_priority=0, camera_height=3225),
    dict(map_id=2000, area_id=10, png=MC + "Town_01Gra_20/Town_01Gra_20_10.png", png_w=512, png_h=512,
         world_x=2340, world_y=-1810, box_x=1400, box_y=1570, base_priority=5, camera_height=785),
    dict(map_id=2012, area_id=6, png=MC + "Town_01Gra_21/Town_01Gra_21_6.png", png_w=512, png_h=512,
         world_x=-8780, world_y=13450, box_x=2000, box_y=3000, base_priority=4, camera_height=1500),
    # A castle part with no check, beside area 6 (the throne room had no tab, the user, 2026-12-20).
    dict(map_id=2012, area_id=1, png=MC + "Town_01Gra_21/Town_01Gra_21_1.png", png_w=512, png_h=512,
         world_x=-8780, world_y=16450, box_x=3000, box_y=3000, base_priority=4, camera_height=1500),
    # A small room on another floor of Mitra, inside the town's box, with no check: it gets a tab
    # so the tracker can follow into it (Waterfall Way, the user, 2026-12-20).
    dict(map_id=2000, area_id=11, png=MC + "Town_01Gra_20/Town_01Gra_20_11.png", png_w=512, png_h=512,
         world_x=3000, world_y=0, box_x=300, box_y=300, base_priority=5, camera_height=150),
    # Humbaba Cave (a cave master's cave) and a world map picture around its door (made up).
    dict(map_id=10064, area_id=0, png=MC + "Dng_08Gro_46/Dng_08Gro_46_0.png", png_w=256, png_h=256,
         world_x=0, world_y=-3030, box_x=3000, box_y=8000, base_priority=0, camera_height=4000),
    dict(map_id=1000, area_id=7, png=MC + "Wld/Wld_7.png", png_w=256, png_h=256,
         world_x=-5700, world_y=-21232, box_x=2000, box_y=2000, base_priority=18, camera_height=1000),
    # Two of the Airship's ring pictures: the same box, drawn alike (the user, 2026-12-21).
    dict(map_id=3281, area_id=0, png=MC + "Dng_10Cry_41/Dng_10Cry_41_0.png", png_w=128, png_h=128,
         world_x=-38190, world_y=-320, box_x=4000, box_y=4200, base_priority=785, camera_height=2100),
    dict(map_id=3281, area_id=1, png=MC + "Dng_10Cry_41/Dng_10Cry_41_1.png", png_w=128, png_h=128,
         world_x=400, world_y=-14100, box_x=6000, box_y=6000, base_priority=22, camera_height=3000),
    dict(map_id=3281, area_id=2, png=MC + "Dng_10Cry_41/Dng_10Cry_41_2.png", png_w=128, png_h=128,
         world_x=400, world_y=-14100, box_x=6000, box_y=6000, base_priority=71, camera_height=3000),
    # A world map picture around Ifrit's mountain (made up for the test).
    dict(map_id=1000, area_id=6, png=MC + "Wld/Wld_6.png", png_w=256, png_h=256,
         world_x=15843, world_y=11624, box_x=2000, box_y=2000, base_priority=18, camera_height=1000),
    dict(map_id=1000, area_id=1, png=MC + "Wld/Wld_1.png", png_w=1024, png_h=1024,
         world_x=20200, world_y=-15100, box_x=7000, box_y=9000, base_priority=18, camera_height=4500),
]


def png_header(w: int, h: int) -> bytes:
    """A PNG's signature and header chunk: all place_poptracker_pins reads for a picture's size."""
    body = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(body)) + b"IHDR" + body
            + struct.pack(">I", zlib.crc32(b"IHDR" + body) & 0xffffffff))


def land_capture_tsv(path: Path) -> None:
    """AREAS as data/game/land_capture.tsv has them (tools/gen_from_dump.py, PR #3 review)."""
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["map", "area", "texture", "world_x", "world_y", "box_x", "box_y", "priority", "camera_height"])
        for a in AREAS:
            w.writerow([a["map_id"], a["area_id"], a["png"][len("FFRS/Content/"):-len(".png")], a["world_x"],
                        a["world_y"], a["box_x"], a["box_y"], a["base_priority"], a["camera_height"]])


class TestPlacePins(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.work = Path(tempfile.mkdtemp(prefix="ffrap_pins_"))
        cls.pack = cls.work / "pack"
        table = cls.work / "land_capture.tsv"
        textures = cls.work / "textures"
        land_capture_tsv(table)
        for a in AREAS:
            p = textures / a["png"]
            p.parent.mkdir(parents=True, exist_ok=True)
            # Solid pictures: Mitra's house lies on the town, so the two are not joined.
            pins.png_write(p, a["png_w"], a["png_h"], 4, bytearray(b"\x50\x60\x70\xff") * (a["png_w"] * a["png_h"]))
        gen_poptracker.generate_pack(out_dir=cls.pack, textures_dir=None, coords_path=None, copy_textures=False)
        pins.main(["--land-capture", str(table), "--pack", str(cls.pack), "--textures", str(textures)])
        cls.areas = pins.load_areas(table, textures)
        cls.stats = gen_poptracker.generate_pack(out_dir=cls.pack, textures_dir=None, coords_path=None,
                                                 copy_textures=False)
        cls.coords = json.loads((cls.pack / "map_coords.json").read_text(encoding="utf-8"))
        cls.maps = json.loads((cls.pack / "maps" / "maps.json").read_text(encoding="utf-8"))
        with open(cls.pack / "reference" / "locations.csv", encoding="utf-8") as f:
            cls.recs = list(csv.DictReader(f))

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.work, ignore_errors=True)

    def test_areas_from_the_table(self) -> None:
        """Each row's picture path and size come from the textures dump (PR #3 review)."""
        self.assertEqual(len(self.areas), len(AREAS))
        for got, want in zip(self.areas, AREAS):
            self.assertEqual({k: got[k] for k in want}, {k: type(got[k])(v) for k, v in want.items()})

    def test_pixel_from_capture(self) -> None:
        a = AREAS[0]
        # The centre of the box is the centre of the picture; the picture's side is the longer edge.
        self.assertEqual(pins.to_uv(a, -a["world_y"], a["world_x"]), (256.0, 256.0))
        u, v = pins.to_uv(a, -a["world_y"], a["world_x"] + 6450 / 2)
        self.assertEqual((u, v), (512.0, 256.0))

    def test_mitra_chest_pinned_on_its_picture(self) -> None:
        pinned = self.coords["Town of Mitra - NW Alley Chest"]
        # On its own picture's tab first, then on every tab whose whole picture shows that part.
        self.assertGreaterEqual(len(pinned), 1)
        self.assertTrue(all(p["map"].startswith("Town of Mitra ") for p in pinned))
        self.assertEqual(len({p["map"] for p in pinned}), len(pinned))

    def test_world_map_tab_named_by_continent(self) -> None:
        names = [m["name"] for m in self.maps]
        self.assertIn("World Map - Grandshelt", names)
        self.assertFalse(any(n.startswith("World Map 1") for n in names))

    def test_pinned_check_is_a_child_with_its_id(self) -> None:
        rec = next(r for r in self.recs if r["name"] == "Town of Mitra - NW Alley Chest")
        self.assertEqual(rec["poptracker_path"], "@Town of Mitra/NW Alley Chest/NW Alley Chest")
        mitra = json.loads((self.pack / "locations" / "continents" / "grandshelt.json").read_text(encoding="utf-8"))
        town = next(loc for loc in mitra if loc["name"] == "Town of Mitra")
        child = next(c for c in town["children"] if c["name"] == "NW Alley Chest")
        self.assertEqual(child["map_locations"], self.coords["Town of Mitra - NW Alley Chest"])
        # The town's world map pin refers to the child's section, so the pin is coloured by it
        # (Mt. Thunderclap's pins stayed grey with chests open, the user, 2026-12-20).
        self.assertIn({"name": "NW Alley Chest", "ref": "Town of Mitra/NW Alley Chest/NW Alley Chest"},
                      town["sections"])
        mapping = (self.pack / "scripts" / "autotracking" / "location_mapping.lua").read_text(encoding="utf-8")
        self.assertIn(f'[{rec["ap_id"]}] = {{ "@Town of Mitra/NW Alley Chest/NW Alley Chest" }}', mapping)

    def test_map_areas_written(self) -> None:
        text = (self.pack / "scripts" / "autotracking" / "map_areas.lua").read_text(encoding="utf-8")
        self.assertIn("[2000] = {", text)
        # The castle reports its sameMapId, 2002, which is not a map of its own (the user, 2026-12-20).
        self.assertIn("[2012] = {", text)
        self.assertIn("[2002] = {", text)
        # Every part of the castle's whole picture has a tab, so the part the player is in lights up.
        self.assertIn("grid = ", text, "the follow knows where each picture is drawn")
        mitra = text[text.index("[2000] = {"):]
        mitra = mitra[:mitra.index("\n  },")]
        self.assertIn("wx = 3000, wy = 0, bx = 300", mitra, "the small room has a tab")
        castle = text[text.index("[2012] = {"):]
        castle = castle[:castle.index("\n  },")]
        self.assertEqual(castle.count("wx = "), 2, castle)
        self.assertNotIn('tab = ""', castle)
        self.assertIn('group = "World Map"', text)
        arch = (self.pack / "scripts" / "autotracking" / "archipelago.lua").read_text(encoding="utf-8")
        self.assertIn('ScriptHost:LoadScript("scripts/autotracking/map_areas.lua")', arch)

    def test_whole_location_picture(self) -> None:
        """The user (2026-12-20): a tab showing one part of a place alone jumped "like a puzzle".
        Parts side by side are joined, the tab's own part bright; a floor on top is left out."""
        def part(aid, wx, wy, side, fill):
            return dict(map_id=3000, area_id=aid, png="", png_w=4, png_h=4, world_x=wx, world_y=wy,
                        box_x=side, box_y=side, base_priority=0, camera_height=side / 2, fill=fill)
        west, east, upstairs = part(1, 0, 0, 1000, 1), part(2, 1000, 0, 1000, 1), part(3, 0, 0, 1000, 1)
        pics = {id(a): (4, 4, 4, bytearray(bytes((200, 100, 50, 255)) * 16)) for a in (west, east, upstairs)}
        cache = lambda a: pics[id(a)]
        masks = {id(a): pins.area_mask(a, cache) for a in (west, east, upstairs)}
        members = pins.joined_members(west, [west, east, upstairs], masks)
        self.assertEqual([m["area_id"] for m in members], [1, 2], "the floor on top is left out")
        # A room far off in the level (a town's house) stays on its own tab.
        house = part(4, 30000, 0, 1000, 1)
        pics[id(house)] = pics[id(west)]
        masks[id(house)] = pins.area_mask(house, cache)
        self.assertEqual([m["area_id"] for m in pins.joined_members(west, [west, east, house], masks)], [1, 2])
        frame = pins.canvas_frame(members)
        x0, y0, k, cw, ch = frame
        self.assertEqual((cw, ch), (8, 4), "two pictures side by side")
        # A point in the east part lands in the right half.
        u, v = pins.frame_uv(frame, 0, 1000)
        self.assertEqual((u, v), (6.0, 2.0))
        w, h, out = pins.draw_joined(west, members, frame, cache)
        self.assertEqual(out[3], 255, "the tab's own part is bright")
        self.assertEqual(out[(0 * 8 + 7) * 4 + 3], int(255 * pins.DIM_ALPHA), "the other part is dimmed")

    def test_cave_master_keeps_its_world_pin(self) -> None:
        """A cave master's check is named like its cave, so its pin inside replaced the cave's
        world map pin (Humbaba Cave, the user, 2026-12-20). The cave has both now."""
        maps = [p["map"] for p in self.coords["Humbaba Cave"]]
        self.assertTrue(any(m.startswith("World Map") for m in maps), maps)
        self.assertIn("Humbaba Cave 0", maps)
        # Its Crystal Fragment shares the boss's pin (Pyroviper Cave, the user, 2026-12-21).
        self.assertEqual(self.coords["Humbaba Cave - Crystal Fragment"], [])
        cave = next(e for f in (self.pack / "locations").rglob("*.json")
                    for e in json.loads(f.read_text(encoding="utf-8")) if e["name"] == "Humbaba Cave")
        self.assertIn("Humbaba Cave - Crystal Fragment/Humbaba Cave - Crystal Fragment",
                      [s.get("ref") for s in cave["sections"]])

    def test_one_pin_per_door_and_side_quests_placed(self) -> None:
        """A town's shops share its door: one pin, the town's, lists their checks (2026-12-20)."""
        groups = self.coords["_door_groups"]
        self.assertIn("Town of Mitra Item Shop", groups["Town of Mitra"])
        self.assertNotIn("World Map - Grandshelt", [p["map"] for p in self.coords["Town of Mitra Item Shop"]])
        mitra = json.loads((self.pack / "locations" / "continents" / "grandshelt.json").read_text(encoding="utf-8"))
        town = next(loc for loc in mitra if loc["name"] == "Town of Mitra")
        self.assertIn({"name": "Potion", "ref": "Town of Mitra Item Shop/Potion"}, town["sections"])
        # Side quests are pinned at the person who hands out the reward, with no door pin.
        quest = next(r for r in self.recs if r["name"] == "Quest: Secrets Unearthed")
        self.assertEqual((quest["map_id"], quest["x"], quest["y"]), ("2040", "-1073", "3763"))
        self.assertEqual(self.coords.get("Side Quests"), [])

    def test_places_have_their_own_tab_row(self) -> None:
        """A continent's tabs hold a tab per place; a place with several pictures holds those."""
        layout = json.loads((self.pack / "layouts" / "tracker.json").read_text(encoding="utf-8"))
        tabs = layout["tracker_default"]["content"][1]["tabs"]
        gra = next(t for t in tabs if t["title"] == "Grandshelt")["content"]["tabs"]
        mitra = next(t for t in gra if t["title"] == "Town of Mitra")
        self.assertEqual([t["title"] for t in mitra["content"]["tabs"]],
                         ["Town of Mitra 1", "Town of Mitra 10", "Town of Mitra 11"])

    def test_world_map_boss_pinned_at_its_trigger(self) -> None:
        """Ifrit is fought on the world map, at a trigger on the mountain; he had no pin (the user,
        2026-12-20). His Crystal Fragment shares his pin: side by side they read as clutter
        (Pyroviper Cave, the user, 2026-12-21)."""
        # A dungeon boss is placed at the trigger in his dungeon too, for its map tab.
        belmodar = next(r for r in self.recs if r["name"] == "Earth Shrine: Belmodar")
        self.assertEqual(belmodar["map_id"], "3000")
        self.assertNotEqual(belmodar["x"], "")
        rec = next(r for r in self.recs if r["name"] == "World Map: Ifrit")
        self.assertEqual((rec["x"], rec["y"]), ("-11624", "15843"))
        boss = self.coords["World Map: Ifrit"]
        self.assertTrue(boss)
        self.assertEqual(self.coords["World Map: Ifrit - Crystal Fragment"], [])
        self.assertIn("World Map: Ifrit - Crystal Fragment", self.coords["_stacks"]["World Map: Ifrit"])
        # The pack's Ifrit pin holds both checks.
        found = []
        for f in (self.pack / "locations").glob("*.json"):
            for entry in json.loads(f.read_text(encoding="utf-8")):
                for child in entry.get("children", []):
                    if len(child["sections"]) > 1 and child.get("map_locations") == boss:
                        found.append([s["name"] for s in child["sections"]])
        self.assertTrue(found, "no pin holding Ifrit and his fragment")
        self.assertEqual(len(found[0]), 2)

    def test_map_audit_runs(self) -> None:
        """tools/audit_poptracker_maps.py lists each map's whole pictures (the user, 2026-12-20)."""
        import audit_poptracker_maps
        lines = audit_poptracker_maps.audit(self.areas, self.work / "textures")
        self.assertTrue(lines[0].startswith("| map |"))
        self.assertTrue(any(line.startswith("| 2000 |") for line in lines), lines)

    def test_no_pin_on_an_empty_part(self) -> None:
        """tools/check_poptracker_pins.py finds pins on empty parts of their picture (the Cave of
        Waters, the user, 2026-12-20); in the test pack every pin sits on a drawn part."""
        import check_poptracker_pins
        self.assertEqual(check_poptracker_pins.off_picture(self.pack), [])

    def test_check_goes_on_the_picture_with_land(self) -> None:
        """A Gronoa shiny sat in the black sea of Dirnado's picture, whose box held it too
        (the user, 2026-12-20). The picture that shows land at the point wins."""
        def area(aid, cam):
            return dict(map_id=1000, area_id=aid, png=f"test_land_{aid}.png", world_x=0, world_y=0,
                        box_x=100, box_y=100, camera_height=cam, base_priority=0)
        sea, land = area(4, 50), area(8, 90)
        pics = {4: (2, 2, 4, bytearray(b"\0\0\0\xff") * 4), 8: (2, 2, 4, bytearray(b"\x60\x80\x40\xff") * 4)}
        cache = lambda a: pics[a["area_id"]]
        self.assertIs(pins.pick_area([sea, land], 0, 0, 0), sea, "the lower camera without the test")
        got = pins.pick_area([sea, land], 0, 0, 0, land=lambda a, x, y: pins.shows_land(a, x, y, cache))
        self.assertIs(got, land)
        pics[8] = pics[4]
        pins._inside_cache.clear()
        got = pins.pick_area([sea, land], 0, 0, 0, land=lambda a, x, y: pins.shows_land(a, x, y, cache))
        self.assertIs(got, sea, "with no land anywhere, the old rule")

    def test_every_world_door_pinned(self) -> None:
        """Mt. Thunderclap (3050) has five doors on the world map; each gets a pin (the user,
        2026-12-20: the doors had no or grey pins)."""
        doors = pins.world_doors(pins.REPO / "data/game/transitions.tsv")
        self.assertEqual(len(doors[3050]), 5)

    def test_inside_an_outline_is_on_the_map(self) -> None:
        """Town interiors are wall outlines with a clear floor: a shopkeeper in a room is on the
        map, the empty space outside the walls is not (34 shops lost their pin, 2026-12-20)."""
        w = h = 128
        px = bytearray(w * h * 4)
        for y in range(32, 96):
            for x in range(32, 96):
                if y in (32, 95) or x in (32, 95):  # a square wall
                    px[(y * w + x) * 4:(y * w + x) * 4 + 4] = b"\x80\x80\x80\xff"
        room = dict(png="test_room.png", world_x=0.0, world_y=0.0, box_x=128.0, box_y=128.0)
        cache = lambda a: (w, h, 4, px)
        pins._inside_cache.pop("test_room.png", None)
        self.assertTrue(pins.on_map(room, 0.0, 0.0, cache), "the middle of the room")
        self.assertFalse(pins.on_map(room, -60.0, -60.0, cache), "outside the walls")

    def test_drawn_grid(self) -> None:
        """The follow skips a picture with nothing drawn under the player (Felicitas, 2026-12-20)."""
        w = h = 64
        px = bytearray(w * h * 4)
        for y in range(h):
            for x in range(w // 2):  # the left half is drawn
                px[(y * w + x) * 4:(y * w + x) * 4 + 4] = b"\x80\x80\x80\xff"
        pins._inside_cache.pop("test_half.png", None)
        grid = pins.drawn_grid({"png": "test_half.png"}, lambda a: (w, h, 4, px), n=8)
        bits = [(int(grid[i // 4], 16) >> (i % 4)) & 1 for i in range(64)]
        self.assertEqual(bits[0:8], [1, 1, 1, 1, 1, 0, 0, 0], "the left half and one cell more")

    def test_dungeon_rooms_moved_together(self) -> None:
        """The Water Shrine's rooms lie far apart in its level; its picture showed one room alone
        (the user, 2026-12-20). A dungeon joins them all and closes the space between them."""
        def room(aid, wx):
            return dict(map_id=3110, area_id=aid, world_x=wx, world_y=0.0, box_x=1000.0, box_y=1000.0)
        a, b = room(1, 0.0), room(2, 20000.0)
        masks = {id(a): {(0, 0)}, id(b): {(200, 0)}}
        self.assertEqual(len(pins.joined_members(a, [a, b], masks)), 1, "a town keeps only what touches")
        members = pins.joined_members(a, [a, b], masks, near_only=False)
        self.assertEqual(len(members), 2)
        plan = pins.compact(members)
        b2 = pins.moved(members, plan)[1]
        self.assertEqual(b2["world_x"], 1000.0 + pins.COMPACT_GAP)
        # A point in the far room moves with it (capture X is world y).
        self.assertEqual(pins.moved_xy(plan, 0.0, 20100.0), (0.0, 1100.0 + pins.COMPACT_GAP))

    def test_small_strip_on_a_path_joins_it(self) -> None:
        """Rugged Mountain Path's part 3 (82 cells) shares 10 cells (12%) with part 0 under it: it
        joins, so the tab is not cut in pieces (the user, 2026-12-20). A part sharing over 25%
        is another floor."""
        p0 = dict(map_id=3230, area_id=0, world_x=0000.0, world_y=0.0, box_x=900.0, box_y=900.0)
        p3 = dict(map_id=3230, area_id=3, world_x=3000.0, world_y=0.0, box_x=900.0, box_y=900.0)
        p4 = dict(map_id=3230, area_id=4, world_x=4000.0, world_y=0.0, box_x=900.0, box_y=900.0)
        path = {(i, 0) for i in range(1822)}
        strip = {(i, 0) for i in range(10)} | {(i, 1) for i in range(72)}
        floor = {(i, 0) for i in range(30)} | {(i, 2) for i in range(52)}
        masks = {id(p0): path, id(p3): strip, id(p4): floor}
        got = [x["area_id"] for x in pins.joined_members(p3, [p0, p3, p4], masks, near_only=False)]
        self.assertEqual(sorted(got), [0, 3])

    def test_town_holds_a_small_lit_part(self) -> None:
        """Felicitas's room 1 (127 cells) lies inside the town's box and 69% on the town's cells:
        its tab showed the room alone, the town left out (map check, 2026-12-20). The town holds
        it now. Two parts of a size that overlap stay apart (another floor)."""
        town = dict(map_id=2040, area_id=0, world_x=0.0, world_y=0.0, box_x=6000.0, box_y=6000.0)
        room = dict(map_id=2040, area_id=1, world_x=500.0, world_y=500.0, box_x=1200.0, box_y=1200.0)
        floor = dict(map_id=2040, area_id=2, world_x=0.0, world_y=0.0, box_x=6000.0, box_y=6000.0)
        town_m = {(i, j) for i in range(-25, 25) for j in range(-25, 25) if (i + j) % 2 == 0}
        room_m = {(i, j) for i in range(0, 11) for j in range(0, 11)}
        floor_m = set(list(town_m)[:900])
        masks = {id(town): town_m, id(room): room_m, id(floor): floor_m}
        got = [x["area_id"] for x in pins.joined_members(room, [town, room], masks, near_only=False)]
        self.assertEqual(sorted(got), [0, 1])
        got = [x["area_id"] for x in pins.joined_members(floor, [town, floor], masks, near_only=False)]
        self.assertEqual(got, [2], "a floor of a size with the town stays apart")

    def test_stacked_floors_stay_apart(self) -> None:
        """The Dwarven Forge's parts 1 and 2 share one box and 6.5% of their drawing: stacked
        floors, each on its own picture (map check, 2026-12-20). A small ledge in the same box
        still joins (Mt. Thunderclap)."""
        def part(aid):
            return dict(map_id=2050, area_id=aid, world_x=0.0, world_y=0.0, box_x=10000.0, box_y=10000.0)
        f1, f2, ledge = part(1), part(2), part(4)
        m1 = {(i, j) for i in range(-40, 0) for j in range(-40, 2)}
        m2 = {(i, j) for i in range(0, 40) for j in range(-12, 0)} | {(-1, 0)}
        m4 = {(i, 30) for i in range(20)}
        masks = {id(f1): m1, id(f2): m2, id(ledge): m4}
        got = [x["area_id"] for x in pins.joined_members(f2, [f1, f2, ledge], masks, near_only=False)]
        self.assertEqual(sorted(got), [2, 4])

    def test_pair_rules(self) -> None:
        """Pairs judged by eye: Mysidia's arch joins the lower town; the Weapons Factory's part 1
        stays off part 4 (map check, 2026-12-20)."""
        def part(mid, aid):
            return dict(map_id=mid, area_id=aid, world_x=0.0, world_y=0.0, box_x=9000.0, box_y=9000.0)
        town, arch = part(2130, 0), part(2130, 2)
        m_town = {(i, j) for i in range(60) for j in range(50)}
        m_arch = {(i, j) for i in range(0, 25) for j in range(0, 18)}
        self.assertTrue(pins.apart_ok(town, m_town, arch, m_arch, arch, 0.25))
        wf1, wf4 = part(3130, 1), part(3130, 4)
        self.assertFalse(pins.apart_ok(wf1, m_town, wf4, m_arch, wf4, 0.25))

    def test_shopkeeper_snaps_to_the_floor(self) -> None:
        """A shopkeeper behind the counter stood on the empty part of the room's picture, and the
        shop lost its pin (Duggle, the user, 2026-12-20). It moves to the nearest floor within
        SNAP_CELLS; farther off it stays off."""
        w = h = 128
        px = bytearray(w * h * 4)
        for yy in range(20, 61):
            for xx in range(20, 61):
                px[(yy * w + xx) * 4:(yy * w + xx) * 4 + 4] = b"\xff\xff\xff\xff"
        room = dict(map_id=2160, area_id=2, png="test_snap_room.png", world_x=0.0, world_y=0.0,
                    box_x=12800.0, box_y=12800.0)
        cache = lambda a: (w, h, 4, px)  # noqa: E731
        # Pixel (column 70, row 40): world y = (70 - 64) * 100, world x = -(40 - 64) * 100.
        x, y = 2400.0, 600.0
        self.assertFalse(pins.land_near(room, x, y, cache))
        sx, sy = pins.snap_to_map(room, x, y, cache, pins.SNAP_CELLS)
        self.assertTrue(pins.land_near(room, sx, sy, cache))
        self.assertLess(abs(sy - y), 1500)
        # It lands a cell inside the floor, not on its edge.
        col = round((0.5 + sy / 12800) * 128 - 0.5)
        self.assertLessEqual(col, 59)
        self.assertIsNone(pins.snap_to_map(room, 2400.0, 5000.0, cache, pins.SNAP_CELLS))

    def test_zoom_on_a_small_lit_part(self) -> None:
        """Waterfall Way's tall basin made the other parts specks (the user, 2026-12-20): a small
        lit part gets a window round it, and pins move with the crop."""
        cw = ch = 400
        out = bytearray(cw * ch * 4)
        for y in range(ch):
            for x in range(cw):
                out[(y * cw + x) * 4 + 3] = 100            # the dimmed parts
        for y in range(300, 320):
            for x in range(350, 370):
                out[(y * cw + x) * 4 + 3] = 255            # the lit part
        box = pins.zoom_crop(cw, ch, out)
        self.assertIsNotNone(box)
        x, y, w, h = box
        self.assertEqual((w, h), (pins.ZOOM_MIN_PX, pins.ZOOM_MIN_PX))
        self.assertTrue(x <= 350 and x + w >= 370 and y <= 300 and y + h >= 320)
        self.assertEqual(len(pins.crop(cw, out, box)), w * h * 4)
        frame = (0.0, 0.0, 1.0, cw, ch, list(range(cw)), list(range(ch)), box)
        self.assertEqual(pins.frame_uv(frame, -310, 360), (360 - x, 310 - y))
        self.assertFalse(pins.in_frame(frame, *pins.frame_uv(frame, -10, 10)))
        # A big lit part keeps the whole picture.
        for y in range(0, 200):
            for x in range(0, 200):
                out[(y * cw + x) * 4 + 3] = 255
        self.assertIsNone(pins.zoom_crop(cw, ch, out))

    def test_sea_treasure_on_nearest_picture_edge(self) -> None:
        """A radar treasure out at sea, off every world picture, goes on the edge of the nearest
        picture, on its side (three of them had no pin, 2026-12-21)."""
        world = [a for a in AREAS if a["map_id"] == 1000]
        wld6 = next(a for a in world if a["area_id"] == 6)
        # Far east of Wld_6 (capture X = world y grows east).
        a, x, y = pins.edge_of_nearest(world, -wld6["world_y"], wld6["world_x"] + 5000)
        self.assertIs(a, wld6)
        u, v = pins.to_uv(a, x, y)
        self.assertGreater(u, 0.9 * a["png_w"])
        self.assertLess(u, a["png_w"])
        self.assertAlmostEqual(v, a["png_h"] / 2)
        self.assertEqual(pins.edge_of_nearest([], 0, 0), (None, 0, 0))

    def test_door_moves_to_its_own_continent(self) -> None:
        """Humbaba Cave's door (21232, -5700) lies in Dirnado's and Gronoa's pictures; it was pinned
        on Dirnado's (the user, 2026-12-21). It moves to Gronoa's, which shows land there."""
        from collections import defaultdict

        def world(aid, wx, wy, side):
            return dict(map_id=1000, area_id=aid, world_x=wx, world_y=wy, box_x=side, box_y=side,
                        png_w=512, png_h=512)
        area_of = {(1000, 6): world(6, -760, -17500, 16500), (1000, 8): world(8, -13200, -15800, 21000)}
        names = {(1000, 6): "Dirnado", (1000, 8): "Gronoa"}
        door = (21232.0, -5700.0, 1535.0)
        placed = defaultdict(list)
        placed[("Humbaba Cave", (1000, 6))].append(pins.to_uv(area_of[(1000, 6)], door[0], door[1]))
        door_at = {("Humbaba Cave", (1000, 6)): [door]}
        n = pins.move_to_own_continent(placed, door_at, area_of, names.get, {"Humbaba Cave": "Gronoa"},
                                       lambda a, x, y: True)
        self.assertEqual(n, 1)
        self.assertNotIn(("Humbaba Cave", (1000, 6)), placed)
        self.assertEqual(len(placed[("Humbaba Cave", (1000, 8))]), 1)
        # Not where Gronoa's picture is empty.
        placed2 = defaultdict(list)
        placed2[("Humbaba Cave", (1000, 6))].append((1, 1))
        self.assertEqual(pins.move_to_own_continent(placed2, door_at, area_of, names.get,
                                                    {"Humbaba Cave": "Gronoa"}, lambda a, x, y: False), 0)

    def test_shops_side_by_side_are_one_pin(self) -> None:
        """The Airship's three shops stood as three squares in a row (the user, 2026-12-21)."""
        from collections import defaultdict
        new = {"Airship Armor Shop": [{"map": "Airship 0", "x": 100, "y": 50}],
               "Airship Item Shop": [{"map": "Airship 0", "x": 114, "y": 50}],
               "Airship Weapon Shop": [{"map": "Airship 0", "x": 128, "y": 50},
                                       {"map": "World Map - Pharm", "x": 5, "y": 5}],
               "Far Shop": [{"map": "Airship 0", "x": 400, "y": 50}]}
        groups = defaultdict(set)
        pins.join_shop_pins(new, set(new), groups)
        self.assertEqual(groups["Airship Armor Shop"], {"Airship Item Shop", "Airship Weapon Shop"})
        self.assertEqual(new["Airship Item Shop"], [])
        self.assertEqual(new["Airship Weapon Shop"], [{"map": "World Map - Pharm", "x": 5, "y": 5}])
        self.assertEqual(len(new["Far Shop"]), 1)

    def test_shops_join_on_every_tab(self) -> None:
        """Shops joined on their first tab stayed apart on the others (the final pass, 2026-12-22)."""
        from collections import defaultdict
        new = {"Mitra Armor Shop": [{"map": "Mitra 0", "x": 10, "y": 10}, {"map": "Mitra 3", "x": 200, "y": 90}],
               "Mitra Item Shop": [{"map": "Mitra 0", "x": 20, "y": 10}, {"map": "Mitra 3", "x": 205, "y": 95}]}
        groups = defaultdict(set)
        pins.join_shop_pins(new, set(new), groups)
        self.assertEqual(groups["Mitra Armor Shop"], {"Mitra Item Shop"})
        self.assertEqual(new["Mitra Item Shop"], [])
        self.assertEqual(len(new["Mitra Armor Shop"]), 2)

    def test_town_zooms_only_on_a_speck(self) -> None:
        """A town's lit part zooms only under a tenth of the picture (the final pass, 2026-12-22)."""
        def picture(lit):
            out = bytearray(1000 * 1000 * 4)
            for y in range(lit):
                for x in range(lit):
                    out[(y * 1000 + x) * 4 + 3] = 255
            return out
        self.assertIsNone(pins.zoom_crop(1000, 1000, picture(150), pins.ZOOM_TOWN_BELOW))
        self.assertIsNotNone(pins.zoom_crop(1000, 1000, picture(150)))
        self.assertIsNotNone(pins.zoom_crop(1000, 1000, picture(50), pins.ZOOM_TOWN_BELOW))

    def test_exit_circles_pair_the_two_ends(self) -> None:
        """Earth Shrine's warp (the user, 2027-01-01): door 1 at the corridor top lands at point 1 in
        the three-chest room, beside door 2, which lands back at point 2; the two share a number.
        The Entrance Hall's way out is a World Map label."""
        doors = [dict(map="3000", uid="0", toMap="3001", toPoint="1", destinations="", x="-1000", y="0"),
                 dict(map="3000", uid="1", toMap="", toPoint="1", destinations="", x="13350", y="2600"),
                 dict(map="3000", uid="2", toMap="", toPoint="2", destinations="", x="8430", y="7400"),
                 # As in the dump: no toPoint (point 0 left out), the target only in destinations.
                 dict(map="3001", uid="0", toMap="", toPoint="", x="200", y="0",
                      destinations="3000[!{flag:1170}]; 3000[{flag:1170}]"),
                 dict(map="3001", uid="1", toMap="1000", toPoint="3000", destinations="", x="-900", y="0")]
        points = {(3000, 0): (690, 30), (3000, 1): (9130, 7400), (3000, 2): (12500, 2600), (3001, 1): (300, 0)}
        partner, world, land = pins.exit_links(doors, points)
        self.assertEqual(partner[(3000, 1)], (3000, 2))
        self.assertEqual(partner[(3000, 2)], (3000, 1))
        self.assertEqual(partner[(3000, 0)], (3001, 0))
        self.assertEqual(world, [(3001, 1)])
        nums = pins.number_exits(partner, lambda m: "Earth Shrine")
        self.assertEqual(nums[(3000, 0)][0], nums[(3001, 0)][0])
        self.assertEqual(nums[(3000, 1)], nums[(3000, 2)])
        self.assertNotEqual(nums[(3000, 0)][0], nums[(3000, 1)][0])
        # Door 1's circle is drawn where door 2 lands, inside the room, not at the trigger.
        self.assertEqual(land[(3000, 1)][:2], (12500, 2600))
        # A passage with one end on no tab gets no number (a lone circle says nothing).
        shown = {(3000, 1), (3000, 2), (3000, 0)}
        nums = pins.number_exits(partner, lambda m: "Earth Shrine", shown)
        self.assertNotIn((3000, 0), nums)
        self.assertEqual(nums[(3000, 1)][0], 1)

    def test_exit_pair_with_one_way_back(self) -> None:
        """Two doors pair when one finds the other and that one finds no door (its arrival point
        is not in the dump), but not when it finds a third door."""
        doors = [dict(map="10", uid="0", toMap="11", toPoint="0", destinations="", x="0", y="0"),
                 dict(map="11", uid="0", toMap="10", toPoint="5", destinations="", x="100", y="0"),
                 dict(map="11", uid="1", toMap="10", toPoint="7", destinations="", x="300", y="0")]
        partner, _, _ = pins.exit_links(doors, {(11, 0): (120, 0), (10, 0): (50, 0), (10, 7): (9000, 0)})
        self.assertEqual(partner.get((10, 0)), (11, 0))
        self.assertEqual(partner.get((11, 0)), (10, 0))
        self.assertNotIn((11, 1), partner)

    def test_exit_pairs_by_floor_and_leftover(self) -> None:
        """A Mitra house has a door on each floor at one (x, y): the height tells them apart. A door
        whose way back found another door still pairs when both are left over (the tower top)."""
        doors = [dict(map="30", uid="0", toPoint="1", x="0", y="0", z="0", toMap="", destinations=""),
                 dict(map="30", uid="1", toPoint="2", x="0", y="9000", z="0", toMap="", destinations=""),
                 dict(map="30", uid="2", toPoint="3", x="0", y="9000", z="4000", toMap="", destinations=""),
                 dict(map="30", uid="3", toPoint="4", x="20000", y="0", z="0", toMap="", destinations=""),
                 dict(map="30", uid="4", toPoint="5", x="0", y="30000", z="0", toMap="", destinations="")]
        points = {(30, 1): (0, 9100, 4000), (30, 2): (50, 0, 0), (30, 3): (20100, 0, 0),
                  (30, 4): (0, 30100, 0), (30, 5): (0, 100, 0)}
        partner, _, _ = pins.exit_links(doors, points)
        self.assertEqual(partner.get((30, 0)), (30, 2))   # the upper floor, by height
        self.assertEqual(partner.get((30, 3)), (30, 4))   # 4 lands by door 0, taken already

    def test_exit_way_back_wins_over_nearer_door(self) -> None:
        """Mitra's houses land on one spot: the door that leads back wins over a nearer one, and
        a world exit is never a way back (Mitra's tower top found the town gate, 2027-01-01)."""
        doors = [dict(map="20", uid="0", toMap="", toPoint="1", destinations="", x="0", y="0"),
                 dict(map="20", uid="1", toMap="", toPoint="2", destinations="", x="5010", y="0"),
                 dict(map="20", uid="2", toMap="", toPoint="3", destinations="", x="5000", y="0"),
                 dict(map="20", uid="3", toMap="1000", toPoint="1", destinations="", x="9000", y="0"),
                 dict(map="20", uid="4", toMap="", toPoint="4", destinations="", x="20000", y="0")]
        points = {(20, 1): (5000, 0), (20, 2): (40, 0), (20, 3): (9100, 0), (20, 4): (9050, 0)}
        partner, world, _ = pins.exit_links(doors, points)
        self.assertEqual(partner.get((20, 0)), (20, 1))
        self.assertEqual(partner.get((20, 1)), (20, 0))
        self.assertNotIn((20, 4), partner)
        self.assertEqual(world, [(20, 3)])

    def test_marks_show_alike_on_screen(self) -> None:
        """PopTracker fits each picture to its panel, so one mark size showed 15 px on the Earth
        Shrine and 19 px in the capital (the user, 2027-01-01). A picture twice as big gets marks
        about twice as big, and each size is drawn."""
        small, base, big = pins.mark_radius(600, 500), pins.mark_radius(1900, 1200), pins.mark_radius(1000, 2400)
        self.assertLess(small, base)
        self.assertEqual(base, pins.EXIT_RADIUS)
        self.assertGreaterEqual(big / base, 1.6)
        for r in pins.MARK_RADII:
            for name in ("mark_1.png", "mark_40.png", "lift_crystal_Z.png", "world_map_badge.png"):
                w, h, _, _ = pins.sprite(name, r)
                self.assertGreaterEqual(w, 2 * r + 2, (r, name))
        # Drawn at the tab's size: a big tab's circle is bigger.
        for size, r in ((400, None), (2400, None)):
            out = bytearray(size * size * 4)
            used = pins.draw_exit_marks(size, size, out, [(size / 2, size / 2, "pair", 1, None)])
            ink = sum(1 for i in range(size * size) if out[i * 4 + 3] > 200)
            self.assertAlmostEqual(ink ** 0.5, 1.8 * used, delta=used)

    def test_exit_marks_drawn(self) -> None:
        """A circle in its colour with a gold rim, and the world exit's mark."""
        w = h = 80
        out = bytearray(w * h * 4)
        pins.draw_exit_marks(w, h, out, [(20, 20, "pair", 2, (226, 168, 36)), (50, 60, "world", 0, None),
                                         (21, 21, "pair", 3, (60, 150, 230))], r=pins.EXIT_RADIUS)
        # Two circles on one spot are moved apart: the second one's colour stands off the first.
        blue = [(i % w, i // w) for i in range(w * h) if out[i * 4 + 2] > out[i * 4] + 90 and out[i * 4 + 3] == 255]
        self.assertTrue(blue)
        cx, cy = sum(x for x, _ in blue) / len(blue), sum(y for _, y in blue) / len(blue)
        self.assertGreater(math.hypot(cx - 20, cy - 20), pins.EXIT_APART - 3)

        rim = out[(20 * w + 31) * 4:(20 * w + 31) * 4 + 4]
        self.assertTrue(rim[0] > 150 and rim[1] > 100 and rim[2] < rim[0], "the gold rim")
        inside = out[(20 * w + 12) * 4:(20 * w + 12) * 4 + 4]
        ratios = [g / w for g, w in zip(inside[:3], (226, 168, 36))]
        self.assertLess(max(ratios) - min(ratios), 0.12, tuple(inside))
        label = out[(60 * w + 50) * 4:(60 * w + 50) * 4 + 4]
        self.assertGreater(label[3], 0)

    def test_world_badge_on_the_stripes(self) -> None:
        """The badge goes on the middle of the striped exit the picture shows, not on the trigger
        box's centre beside it (the user, 2027-01-01). A floor's soft edge is no stripe."""
        w = h = 120
        out = bytearray(w * h * 4)
        for y in range(20, 100):                 # a lit floor with a soft one-pixel edge
            for x in range(20, 60):
                out[(y * w + x) * 4:(y * w + x) * 4 + 4] = bytes((240, 240, 240, 255))
            out[(y * w + 60) * 4 + 3] = 160
        for y in range(50, 70):                  # stripes past the floor's right side
            for x in range(61, 69):
                out[(y * w + x) * 4:(y * w + x) * 4 + 4] = bytes((230, 230, 230, 170))
        u, v = pins.stripe_centre(w, h, out, 75, 48)
        self.assertAlmostEqual(u, 65, delta=1)
        self.assertAlmostEqual(v, 60, delta=1)
        self.assertIsNone(pins.stripe_centre(w, h, out, 40, 10, reach=8))
        # A band longer than the reach is followed to its ends (the Entrance Hall, v36).
        u, v = pins.stripe_centre(w, h, out, 75, 48, reach=14)
        self.assertAlmostEqual(v, 60, delta=1)
        # A number's spot is where the player comes back in, just inside the room: it moves onto
        # the stripes too (numbers sat at their stripes' inner edge or past it, the user, 2027-01-01).
        u, v = pins.stripe_centre(w, h, out, 50, 62)
        self.assertAlmostEqual(u, 65, delta=1)
        self.assertAlmostEqual(v, 60, delta=1)
        src = Path(pins.__file__).read_text(encoding="utf-8")
        self.assertIn('"pair" + how', src)

    def test_v41_check_fixes(self) -> None:
        """The v41 check over every tab (2027-01-01): two numbers on one striped band, a number
        over a globe, two 1s on the Dungeon's tab, and a number touching a pin's corner."""
        # Two numbers that find one band keep their own spots; two globes may share one.
        got = pins.on_own_stripes([((1, 0), 10, 10, (20, 20)), ((1, 1), 30, 10, (20, 20)),
                                   ((1, 2), 50, 50, (60, 60))], world_exits=set())
        self.assertEqual([g[3] for g in got], [None, None, (60, 60)])
        got = pins.on_own_stripes([((2, 0), 10, 10, (20, 20)), ((2, 1), 30, 10, (20, 20))],
                                  world_exits={(2, 0), (2, 1)})
        self.assertEqual([g[3] for g in got], [(20, 20), (20, 20)])
        # One globe and a number on one band: the globe keeps it (Oblivion Palace, v42 check).
        got = pins.on_own_stripes([((4, 0), 10, 10, (20, 20)), ((4, 1), 30, 10, (20, 20))],
                                  world_exits={(4, 0)})
        self.assertEqual([g[3] for g in got], [(20, 20), None])
        # A number never goes over a globe: the globe stays, the number moves off it.
        w = h = 120
        out = bytearray(w * h * 4)
        pins.draw_exit_marks(w, h, out, [(60, 60, "pair", 1, None), (60, 60, "world", 0, None)],
                             r=pins.EXIT_RADIUS)
        globe = [i for i in range(w * h) if out[i * 4 + 2] > out[i * 4] + 60 and out[i * 4 + 3] == 255]
        cx = sum(i % w for i in globe) / len(globe)
        cy = sum(i // w for i in globe) / len(globe)
        self.assertLess(math.hypot(cx - 60, cy - 60), 3)
        # Numbers are unique across both ends' places: the Dungeon shows the Tunnel's doors too.
        partner = {(3150, 11): (3160, 2), (3160, 2): (3150, 11), (3140, 1): (3150, 0), (3150, 0): (3140, 1)}
        nums = pins.number_exits(partner, str)
        self.assertNotEqual(nums[(3150, 11)][0], nums[(3150, 0)][0])
        # A mark keeps clear of a pin's corner, not only its sides.
        u, v = pins.clear_spot(100, 100, [], [(100 - 14, 100 - 14)], (200, 200))
        self.assertGreater(math.hypot(u - 86, v - 86),
                           pins.EXIT_RADIUS + 8 * 2 ** 0.5)

    def test_floor_picked_by_nav_band(self) -> None:
        """The Arcane Library's ten floors share one capture box; each lift stop shows its own floor."""
        bands = pins.load_bands(paths.REPO / "data" / "game" / "nav_bands.tsv")
        cands = [dict(map_id=3190, area_id=i, world_x=46700.0, world_y=-29500.0, box_x=6000.0, box_y=6000.0,
                      base_priority=p, camera_height=3000.0, bands=bands[(3190, i)])
                 for i, p in enumerate((5, 22, 47, 59, 77, 114, 125, 68, 14, 31))]
        for z, area in ((2252, 1), (4056, 2), (5853, 3), (7750, 4)):
            self.assertEqual(pins.pick_area(cands, 29095, 45410, z)["area_id"], area, z)

    def test_lift_letters(self) -> None:
        """A lift's stops get one letter, counted in each place; a lift with one stop gets none."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lifts.tsv"
            path.write_text("map\tlevel\tuid\tclass\tsaved\tinit\tstops\trules\tspots\n"
                            "3190\tL\t3\tE\ttrue\t0\t4056,5851\t\t31057:46536:4056;31057:46536:5851\n"
                            "3190\tL\t1\tE\ttrue\t0\t5853,2252\t\t29095:45410:5853;29095:45410:2252\n"
                            "3190\tL\t9\tE\ttrue\t0\t100\t\t1:1:100\n", encoding="utf-8")
            lifts = pins.load_lifts(path)
        self.assertEqual([(m, u) for m, u, _ in lifts], [(3190, 3), (3190, 1)])
        self.assertEqual(lifts[1][2][1], (29095.0, 45410.0, 2252.0))
        self.assertEqual(pins.letter_lifts(lifts, lambda m: "Library"), {(3190, 1): "A", (3190, 3): "B"})

    def test_marks_centred_and_coloured(self) -> None:
        """Every finished circle's text is centred on its middle pixel (the box of its ink, within
        half a pixel), and its colour is the one the pins script gives its number (2027-01-01)."""
        import ast
        src = (paths.REPO / "tools" / "render_exit_assets.py").read_text(encoding="utf-8")
        consts = {t.targets[0].id: ast.literal_eval(t.value) for t in ast.parse(src).body
                  if isinstance(t, ast.Assign) and isinstance(t.targets[0], ast.Name)
                  and t.targets[0].id in ("EXIT_COLOURS", "LIFT_COLOUR")}
        self.assertEqual([tuple(c) for c in consts["EXIT_COLOURS"]], [tuple(c) for c in pins.EXIT_COLOURS])
        self.assertEqual(tuple(consts["LIFT_COLOUR"]), tuple(pins.LIFT_COLOUR))
        for text in [str(n) for n in range(1, 41)] + list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
            w, h, bpp, px = pins.sprite(f"mark_{text}.png")
            self.assertEqual((w % 2, h % 2), (1, 1), text)
            cols, rows = [0.0] * w, [0.0] * h
            for y in range(h):
                for x in range(w):
                    if math.hypot(x + 0.5 - w / 2, y + 0.5 - h / 2) < 9.2:
                        i = (y * w + x) * bpp
                        v = max(0, min(px[i], px[i + 1], px[i + 2]) - 150) / 105
                        cols[x] += v
                        rows[y] += v
            for line, n in ((cols, w), (rows, h)):
                on = [i for i, v in enumerate(line) if v > 0.15 * max(line)]
                self.assertLessEqual(abs((on[0] + on[-1] + 1) / 2 - n / 2), 0.5, text)
        for style in ("crystal",):       # the lift mark the user chose (2027-01-01)
            for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
                w, h, _, _ = pins.sprite(f"lift_{style}_{ch}.png")
                self.assertEqual((w, h), pins.sprite("mark_A.png")[:2], (style, ch))
        n = 2
        w, h, bpp, px = pins.sprite("mark_2.png")
        i = ((h // 2) * w + 5) * bpp
        # A shade of the number's colour (the fill is lit at the top): the same hue, darker or lighter.
        got, want = px[i:i + 3], pins.EXIT_COLOURS[(n - 1) % len(pins.EXIT_COLOURS)]
        ratios = [g / w for g, w in zip(got, want)]
        self.assertLess(max(ratios) - min(ratios), 0.12, (tuple(got), want))

    def test_library_floors_side_by_side(self) -> None:
        """The library's stacked floors go into a grid, lowest at the bottom left (the user,
        2027-01-01), and a point moves with its floor."""
        bands = pins.load_bands(paths.REPO / "data" / "game" / "nav_bands.tsv")
        floors = [dict(map_id=3190, area_id=i, world_x=46700.0, world_y=-29500.0, box_x=6000.0, box_y=6000.0,
                       base_priority=0, camera_height=3000.0, png_w=512, png_h=512, bands=bands[(3190, i)])
                  for i in range(10)]
        plan = pins.side_by_side(floors, 4)
        spots = {a["area_id"]: (a["world_x"], a["world_y"]) for a in pins.moved(floors, plan)}
        self.assertEqual(len(set(spots.values())), 10)                  # no two on one spot
        # Area 0 (lowest) bottom left, area 8 next to it; the top floors (5, 6) a row above.
        self.assertEqual(spots[0][1], spots[8][1])
        self.assertLess(spots[0][0], spots[8][0])
        self.assertLess(spots[5][1], spots[0][1])                        # capture Y up = higher row
        for n in range(1, 11):                                          # its floor numbers
            self.assertLess(pins.sprite(f"floor_{n}.png")[0], pins.EXIT_RADIUS * 2)
        x, y = pins.moved_xy(plan, 29095, 45410, 3)
        self.assertNotEqual((x, y), pins.moved_xy(plan, 29095, 45410, 1))

    def test_exit_circle_clears_check_pins(self) -> None:
        """A circle moves off a check pin PopTracker draws on top (Mitra 1's orange 6, 2027-01-01)."""
        u, v = pins.clear_spot(50, 50, [], [(52, 50)])
        self.assertGreaterEqual(math.hypot(u - 52, v - 50), pins.PIN_CLEAR - 0.01)
        self.assertLess(u, 52)                  # straight away from the pin
        self.assertEqual(pins.clear_spot(10, 10, [], [(80, 80)]), (10, 10))
        # At the picture's left edge it goes round the pin, not off the picture (Mitra 3, v35).
        u, v = pins.clear_spot(12, 50, [], [(14, 50)], (100, 100))
        self.assertGreaterEqual(u, pins.EXIT_RADIUS + 1)
        self.assertGreaterEqual(math.hypot(u - 14, v - 50), pins.PIN_CLEAR - 0.01)
        # Left of the edge and clear of the pin there, but not once on the picture (Mitra 3, v36).
        u, v = pins.clear_spot(4.8, 113.5, [], [(29.3, 107.9)], (200, 200))
        self.assertGreaterEqual(u, pins.EXIT_RADIUS + 1)
        self.assertGreaterEqual(math.hypot(u - 29.3, v - 107.9), pins.PIN_CLEAR - 0.01)

    def test_crystal_tower_invisible_path_pinned(self) -> None:
        """The invisible path's chests lie in no capture box and had no pin (the user, 2026-12-21):
        a panel picture over the path gives them one."""
        for name in ("Crystal Tower - Middle Reach - Invisible Path East Branch Chest",
                     "Crystal Tower - Middle Reach - Invisible Path South Ledge Chest",
                     "Crystal Tower - Middle Reach - Invisible Path West Fork Tablet Shard"):
            got = self.coords.get(name) or []
            self.assertTrue(got, name)
            self.assertTrue(all(p["map"].startswith("Crystal Tower") for p in got), got)

    def test_pictures_drawn_alike_share_a_tab(self) -> None:
        """Four Airship tabs showed one picture (the user, 2026-12-21): alike pictures are one tab,
        and the tracker follows into it from either part."""
        names = [m["name"] for m in self.maps if "(3281)" in m["name"] or m["name"].startswith("Crystal Tower")]
        ring = [n for n in names if n.endswith(" 1") or n.endswith(" 2")]
        self.assertEqual(len(ring), 1, names)
        lua = (self.pack / "scripts/autotracking/map_areas.lua").read_text(encoding="utf-8")
        self.assertEqual(lua.count(f'tab = "{ring[0]}"'), 2, "both parts follow to the one tab")

    def test_long_strip_wrapped_into_rows(self) -> None:
        """Eight rooms in a row came out as a thin strip (Cave of Waters, map audit 2026-12-20):
        they are wrapped into rows, and a point moves with its room."""
        rooms = [dict(map_id=3080, area_id=i, world_x=i * 5000.0, world_y=0.0, box_x=1000.0, box_y=1000.0,
                      png_w=64, png_h=64) for i in range(8)]
        plan = pins.compact(rooms)
        moved = pins.moved(rooms, plan)
        x0, y0, k, cw, ch = pins.canvas_frame(moved)
        self.assertLessEqual(max(cw, ch), pins.WRAP_ASPECT * min(cw, ch))
        last = moved[-1]
        self.assertGreater(last["world_y"], 0.0, "the last room moved to a lower row")
        x, y = pins.moved_xy(plan, 0.0, 35000.0, 7)
        self.assertEqual((-x, y), (last["world_y"], last["world_x"]))

    def test_castle_pinned_at_the_capital_door(self) -> None:
        """The user (2026-12-20): Grandshelt Castle (2012) had no pin; it is reached through the
        capital, so it takes the capital's world map door."""
        path = pins.REPO / "data/game/transitions.tsv"
        ent = pins.world_entrances(path)
        self.assertNotIn(2012, ent)
        hit = pins.nearest_entrance(2012, pins.map_links(path), ent)
        self.assertIsNotNone(hit)
        self.assertIn(hit, [ent[m] for m in (2010, 2011, 2013, 2014, 2017) if m in ent])

    def test_castle_followed_early_in_the_story(self) -> None:
        """Grandshelt Castle is map 2014 early on and 2012 later; the checks are on 2012."""
        def a(m, wx):
            return dict(map_id=m, area_id=1, world_x=wx, world_y=0.0, box_x=10.0, box_y=10.0)
        by_map = {2012: [a(2012, 0.0)], 2014: [a(2014, 0.0)], 2000: [a(2000, 5.0)]}
        names = {2012: "Grandshelt Castle", 2014: "Grandshelt Castle", 2000: "Town of Mitra"}
        self.assertEqual(pins.map_aliases(by_map, names, {2012}), {2014: 2012})
        by_map[2014] = [a(2014, 99.0)]
        self.assertEqual(pins.map_aliases(by_map, names, {2012}), {}, "different pictures")

    def test_squeeze_takes_out_empty_space(self) -> None:
        """The user (2026-12-20): the castle's floors sat far apart in a mostly black picture."""
        cw, ch = 100, 10
        out = bytearray(cw * ch * 4)
        for x in (0, 1, 98, 99):  # two parts at the far ends of a wide picture
            for y in range(ch):
                out[(y * cw + x) * 4:(y * cw + x) * 4 + 4] = b"\xff\xff\xff\xff"
        nw, nh, new, cols, rows = pins.squeeze(cw, ch, out, gap=4)
        self.assertEqual((nw, nh), (2 + 4 + 2, 10))
        self.assertEqual(cols[98], 6)
        self.assertEqual(new[(0 * nw + 6) * 4 + 3], 255)
        frame = (0.0, 0.0, 1.0, cw, ch, cols, rows)
        self.assertEqual(pins.frame_uv(frame, -5, 98.5), (6.5, 5.0))

    def test_shared_names_have_no_map_ids(self) -> None:
        """Maps that share a name get words, not the map id: "Earth Shrine (3000)" puzzled the
        user (2027-01-01)."""
        parts = {3000: 5, 3001: 1}
        self.assertEqual(pins.shared_name("Earth Shrine", 3000, [3000, 3001], parts), "Earth Shrine")
        self.assertEqual(pins.shared_name("Earth Shrine", 3001, [3000, 3001], parts),
                         "Earth Shrine Entrance")
        self.assertEqual(pins.shared_name("Sanctum of Light", 10201, [10020, 10201], {}),
                         "Sanctum of Light (Terra)")
        mids, parts = [5010, 10040, 10042], {10042: 4, 10040: 1, 5010: 1}
        got = [pins.shared_name("Battlefield", m, mids, parts, {5010}) for m in mids]
        self.assertEqual(got, ["Battlefield Story Scene", "Battlefield, part 2", "Battlefield"])
        self.assertTrue(all("(" not in n for n in got))

    def test_capital_doors_pair_and_show(self) -> None:
        """The capital's tab showed the gold 2 and blue 3 with no partner, and its south gate and
        castle gate had no mark (the user, 2027-01-01)."""
        gate = {"destinations": "5200[{progress:0}==1120]; 1000", "toMap": "1000"}
        self.assertEqual(pins.main_target(gate), 1000)
        self.assertEqual(pins.main_target({"destinations": "2011[a]; 2017[b]", "toMap": "2011"}), 2011)
        self.assertEqual(pins.main_target({"destinations": "", "toMap": "3020"}), 3020)
        # Two copies of the capital find the castle gate, which finds no door: the first keeps it.
        doors = [{"map": m, "uid": u, "toMap": tm, "toPoint": tp, "destinations": "",
                  "x": x, "y": "0", "z": "0"} for m, u, tm, tp, x in
                 (("2011", "14", "2012", "0", "12450"), ("2013", "14", "2012", "0", "12450"),
                  ("2012", "8", "2017", "10", "-15800"), ("2017", "1", "1000", "0", "0"))]
        partner, _, _ = pins.exit_links(doors, {(2012, 0): (-15700, 0, 0)})
        self.assertEqual(partner[(2012, 8)], (2011, 14))
        self.assertEqual(partner[(2011, 14)], (2012, 8))
        self.assertNotIn((2013, 14), partner)
        # The capital's picture 3 is the Commercial District's own: its doors are drawn there too.
        box = {"world_x": 7550.0, "world_y": -26350.0, "box_x": 9700.0, "box_y": 6000.0}
        rows = [dict(box, map_id=2011, area_id=3), dict(box, map_id=2015, area_id=3),
                dict(box, map_id=10051, area_id=3)]
        links = [{"map": "2011", "destinations": "", "toMap": "2015"}]
        twins = pins.twin_parts(rows, links)
        self.assertEqual(twins[(2011, 3)], [(2015, 3)])
        self.assertNotIn((10051, 3), twins)

    def test_sanctum_doors_by_destination(self) -> None:
        """The user (2026-12-20): the Warrior of Light's Crystal was pinned on Kolobos's sanctum
        door, red while they stood in it. A door's toMap can be a leftover; its destinations hold."""
        ent = pins.world_entrances(pins.REPO / "data/game/transitions.tsv")
        self.assertEqual(ent[10203][:2], (13650.0, 14398.0))  # Warrior of Light: Lanzelt's door
        self.assertEqual(ent[10201][:2], (2279.0, 10291.0))   # Terra: Kolobos's door
        self.assertEqual(ent[10208][:2], (13585.0, 10300.0))  # Cloud: had no pin before
        self.assertEqual(ent[10210][:2], (-3230.0, 16310.0))  # Shantotto: its door has no toMap
        self.assertEqual(pins.door_targets({"toMap": "10200", "destinations": "10220[{flag:1000}]; 10200[!{flag:1000}]; 10220"}),
                         [10220, 10200])
        self.assertEqual(pins.door_targets({"toMap": "2180", "destinations": ""}), [2180])
        self.assertEqual(pins.door_targets({"toMap": "10218", "destinations": "10218[x]; -1[y]"}), [10218])

    @unittest.skipUnless(HAS_LUPA, "lupa not installed")
    def test_lua_follows_player_and_lights_bosses(self) -> None:
        lua = lua54.LuaRuntime(unpack_returned_tuples=True)
        lua.execute("""
            HINTS, HANDLERS, OBJ = {}, {}, {}
            Tracker = {
              FindObjectForCode = function(self, code)
                OBJ[code] = OBJ[code] or { Active = false, AcquiredCount = 0, ChestCount = 1, AvailableChestCount = 1,
                                           SetOverlay = function(self, text) self.overlay = text end,
                                           SetOverlayColor = function(self, c) self.overlay_color = c end,
                                           SetOverlayAlign = function(self, a) self.overlay_align = a end }
                return OBJ[code]
              end,
              UiHint = function(self, name, value) HINTS[#HINTS + 1] = name .. ":" .. value end,
            }
            Archipelago = { PlayerNumber = 2, TeamNumber = 0, WATCHED = nil }
            function Archipelago:AddClearHandler(n, f) HANDLERS.clear = f end
            function Archipelago:AddItemHandler(n, f) end
            function Archipelago:AddLocationHandler(n, f) HANDLERS.location = f end
            function Archipelago:AddSetReplyHandler(n, f) HANDLERS.set = f end
            function Archipelago:AddRetrievedHandler(n, f) HANDLERS.get = f end
            function Archipelago:SetNotify(keys) self.WATCHED = keys[1] end
            function Archipelago:Get(keys) end
        """)
        root = str(self.pack).replace("\\", "/")
        lua.execute(f"""
            ScriptHost = {{ LoadScript = function(self, rel) dofile("{root}/" .. rel) end }}
            dofile("{root}/scripts/logic/logic_data.lua")
            dofile("{root}/scripts/logic/logic.lua")
            dofile("{root}/scripts/autotracking/archipelago.lua")
        """)
        lua.execute("HANDLERS.clear({})")
        self.assertEqual(lua.eval("Archipelago.WATCHED"), "ffr_where_0_2")
        # Standing in the middle of Mitra's town picture opens its tab, under its continent's group.
        lua.execute("HANDLERS.set('ffr_where_0_2', { map = 2000, x = 575, y = 3800, z = 100 }, nil)")
        self.assertEqual(lua.eval("HINTS[#HINTS]"), "ActivateTab:Town of Mitra 1")
        # Mitra has more than one picture, so its own row of tabs sits between (1080p, 2026-12-20).
        self.assertEqual(lua.eval("HINTS[#HINTS - 1]"), "ActivateTab:Town of Mitra")
        self.assertEqual(lua.eval("HINTS[#HINTS - 2]"), "ActivateTab:Grandshelt")
        n = lua.eval("#HINTS")
        lua.execute("HANDLERS.set('ffr_where_0_2', { map = 2000, x = 600, y = 3810, z = 100 }, nil)")
        self.assertEqual(lua.eval("#HINTS"), n, "the same picture is not opened again")
        lua.execute("HANDLERS.set('ffr_where_9_9', { map = 1000, x = 15100, y = 20200, z = 0 }, nil)")
        self.assertEqual(lua.eval("#HINTS"), n, "another slot's key is ignored")
        lua.execute("HANDLERS.set('ffr_where_0_2', { map = 1000, x = 15100, y = 20200, z = 0 }, nil)")
        self.assertEqual(lua.eval("HINTS[#HINTS]"), "ActivateTab:World Map - Grandshelt")
        # Stacked floors share one box and camera: the nav volume holding the player's height
        # picks the floor (the Arcane Library, 2027-01-01), the priority only when none holds it.
        lua.execute("""
            SAVED_AREAS = MAP_AREAS
            MAP_AREAS = { [9] = {
              { wx = 0, wy = 0, bx = 6000, by = 6000, cam = 3000, prio = 50, tab = "top",
                bands = { { -3000, 3000, -3000, 3000, 5000, 6000 } } },
              { wx = 0, wy = 0, bx = 6000, by = 6000, cam = 3000, prio = 5, tab = "ground",
                bands = { { -3000, 3000, -3000, 3000, 0, 2000 } } } } }
        """)
        self.assertEqual(lua.eval("FFR_PickArea(9, 0, 0, 500).tab"), "ground")
        self.assertEqual(lua.eval("FFR_PickArea(9, 0, 0, 5500).tab"), "top")
        self.assertEqual(lua.eval("FFR_PickArea(9, 0, 0, 2050).tab"), "ground")   # near the band
        self.assertEqual(lua.eval("FFR_PickArea(9, 0, 0, 3500).tab"), "top")      # none: priority
        lua.execute("MAP_AREAS = SAVED_AREAS")
        # A story boss lights up when its location is checked, and goes dark on a new connection.
        boss = next(b for b in gen_poptracker._load_module("d", gen_poptracker.APWORLD_DIR / "data.py").BOSSES
                    if b["kind"] == "story")
        code = lua.eval(f"BOSS_LOCATION_CODES[{boss['id']}]")
        self.assertTrue(code)
        lua.execute(f"HANDLERS.location({boss['id']}, 'x')")
        self.assertTrue(lua.eval(f"OBJ['{code}'].Active"))
        lua.execute("HANDLERS.clear({})")
        self.assertFalse(lua.eval(f"OBJ['{code}'].Active"))
        # A Vision's stars: the save's (the mod's `stars` line) or its awakening items, the more.
        self.assertEqual(lua.eval("OBJ['vision_amelia'].overlay"), "")
        lua.execute("HANDLERS.set('ffr_stars_0_2', { ['13017'] = 2 }, nil)")
        self.assertEqual(lua.eval("OBJ['vision_amelia'].overlay"), "\u2605\u2605")
        self.assertEqual(lua.eval("OBJ['vision_amelia'].overlay_color"), "#ffd700")  # gold, the user 2026-12-18
        self.assertEqual(lua.eval("OBJ['vision_amelia'].overlay_align"), "center")
        lua.execute("OBJ['prog_awaken_13017'].AcquiredCount = 3; FFR_DrawStars()")
        self.assertEqual(lua.eval("OBJ['vision_amelia'].overlay"), "\u2605" * 3)
        # A hinted check of this slot is marked Priority, and back to None once found (2026-12-20).
        rec = next(r for r in self.recs if r["name"] == "Town of Mitra - NW Alley Chest")
        lua.execute("Highlight = { None = 0, Priority = 3 }")
        lua.execute(f"HANDLERS.set('_read_hints_0_2', {{ {{ finding_player = 2, location = {rec['ap_id']}, found = false }} }}, nil)")
        self.assertEqual(lua.eval(f"OBJ['{rec['poptracker_path']}'].Highlight"), 3)
        lua.execute(f"HANDLERS.set('_read_hints_0_2', {{ {{ finding_player = 2, location = {rec['ap_id']}, found = true }} }}, nil)")
        self.assertEqual(lua.eval(f"OBJ['{rec['poptracker_path']}'].Highlight"), 0)


if __name__ == "__main__":
    unittest.main()
