"""Tests for tools/build_explorer.py and the generated docs/explorer.html."""
from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

sys.path.insert(0, str(paths.REPO / "tools"))
import build_explorer  # noqa: E402


def _load_ap_data():
    spec = importlib.util.spec_from_file_location("ap_data_check", paths.REPO / "apworld" / "ff_resonance" / "data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _curve_ratio(scaling: dict, stat: str, from_lv: int, to_lv: int, curves: dict | None = None) -> float:
    own = curves.get(stat) if curves else None
    k = own or scaling["enemy_curve"].get(stat)
    if not k:
        return 1.0
    top = curves["top"] if (own and "top" in curves) else scaling["curve_top"]
    f = max(1, min(from_lv, top))
    t = max(1, min(to_lv, top))
    ratio = (t / f) ** k[0] * math.exp(k[1] * (t - f))
    if stat == "Defence" and ratio > 1:
        ratio = ratio ** scaling["defence_growth"]
    return ratio


class TestBuildExplorer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = build_explorer.collect_explorer_data(paths.REPO)
        cls.ap_data = _load_ap_data()

    def test_live_counts_match_data_py(self) -> None:
        counts = self.data["ap"]["counts"]
        self.assertEqual(counts["chests"], len(self.ap_data.CHESTS))
        self.assertEqual(counts["bosses"], len(self.ap_data.BOSSES))
        self.assertEqual(counts["items_total"], len(self.ap_data.ITEMS))
        self.assertEqual(counts["shops"], len(self.ap_data.SHOPS))
        self.assertEqual(counts["side_quests"], len(self.ap_data.SIDE_QUESTS))
        self.assertEqual(len(self.data["ap"]["continent_unlocks"]), len(self.ap_data.CONTINENT_UNLOCKS))
        self.assertEqual(len(self.data["ap"]["capabilities"]), len(self.ap_data.CAPABILITIES))

    def test_versions_and_tables_extracted(self) -> None:
        ap_meta = json.loads((paths.REPO / "apworld" / "ff_resonance" / "archipelago.json").read_text(encoding="utf-8"))
        self.assertEqual(self.data["meta"]["world_version"], ap_meta["world_version"])
        self.assertIn("0", self.data["scaling"]["seed_scales"])
        self.assertIn("1", self.data["scaling"]["seed_scales"])
        self.assertIn("2", self.data["scaling"]["seed_scales"])
        self.assertEqual(len(self.data["scaling"]["enemy_curve"]), 10)
        self.assertGreaterEqual(len(self.data["continents"]), 24)
        self.assertEqual(set(self.data["boss_logic"]["tier_needs"].keys()), {"A", "B", "C", "D"})
        self.assertIn("9138", self.data["boss_logic"]["boss_needs"])
        self.assertGreater(len(self.data["options"]["options"]), 20)

    def test_html_build_self_contained_and_valid_json(self) -> None:
        html = build_explorer.build_html(self.data)
        self.assertNotIn("__EXPLORER_DATA__", html)
        self.assertNotRegex(html, r'<script[^>]+src=["\']https?://')
        self.assertNotRegex(html, r'<link[^>]+href=["\']https?://')

        m = re.search(r'<script id="explorer-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(m)
        embedded = json.loads(m.group(1).replace("<\\/", "</"))
        self.assertEqual(embedded["meta"]["world_version"], self.data["meta"]["world_version"])

        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "explorer.html"
            self.assertEqual(build_explorer.main(["--out", str(out_path)]), 0)
            self.assertEqual(out_path.read_text(encoding="utf-8"), html)
            self.assertEqual(build_explorer.main(["--out", str(out_path), "--check"]), 0)
            out_path.write_text("stale", encoding="utf-8")
            self.assertEqual(build_explorer.main(["--out", str(out_path), "--check"]), 1)

    def test_docs_explorer_up_to_date(self) -> None:
        self.assertEqual(build_explorer.main(["--check"]), 0)

    def test_scaling_math_reference_cases(self) -> None:
        sc = self.data["scaling"]
        ramp = sc["seed_ramp"]
        # Late-game slowdown and HP taper at party level 50.
        lv = 50
        counted = min(lv, ramp["slowFrom"] + (lv - ramp["slowFrom"]) * ramp["slowRate"])
        self.assertEqual(counted, 45.0)
        over = max(0.0, counted - ramp["taperFrom"])
        self.assertGreater(math.exp(-ramp["hpTaper"] * over), ramp["hpFloor"])

        # Boss curve HP scaling for Siren (11 -> 50) must be far below steep enemy curve.
        siren = next(u for u in self.data["sample_units"] if u["id"] == 451)
        boss_hp = math.floor(siren["MaxHitPoint"] * _curve_ratio(sc, "MaxHitPoint", 11, 50, sc["boss_curve"]) + 0.5)
        enemy_hp = math.floor(siren["MaxHitPoint"] * _curve_ratio(sc, "MaxHitPoint", 11, 50, None) + 0.5)
        self.assertLess(boss_hp, enemy_hp / 3)

        # Arena curve caps Omega (Lv 99 -> 45) below the clamped-at-70 boss curve.
        omega = next(u for u in self.data["sample_units"] if u["id"] == 4023)
        boss_omega = math.floor(omega["MaxHitPoint"] * _curve_ratio(sc, "MaxHitPoint", 99, 45, sc["boss_curve"]) + 0.5)
        arena_omega = math.floor(omega["MaxHitPoint"] * _curve_ratio(sc, "MaxHitPoint", 99, 45, sc["arena_curve"]) + 0.5)
        self.assertLess(arena_omega, boss_omega)


if __name__ == "__main__":
    unittest.main()
