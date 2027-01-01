"""tools/audit_exit_marks.py: every door's pairing, said plainly."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import audit_exit_marks as audit  # noqa: E402


class TestAuditExitMarks(unittest.TestCase):
    def test_verdicts(self) -> None:
        doors = [dict(map="40", uid="0", toMap="41", toPoint="1", destinations="", x="0", y="0", z="0"),
                 dict(map="41", uid="0", toMap="40", toPoint="1", destinations="", x="0", y="0", z="0"),
                 dict(map="41", uid="1", toMap="1000", toPoint="3", destinations="", x="900", y="0", z="0"),
                 dict(map="41", uid="2", toMap="40", toPoint="9", destinations="", x="0", y="5000", z="0")]
        points = {(41, 1): (300, 0, 0), (40, 1): (300, 0, 0)}
        box = {"texture": "x", "world_x": 0.0, "world_y": 0.0, "box_x": 20000.0, "box_y": 20000.0,
               "base_priority": 0, "camera_height": 100.0}
        by_map = {m: [dict(box, map_id=m, area_id=1)] for m in (40, 41)}
        rows = {(r["map"], r["door"]): r for r in audit.audit(doors, points, by_map)}
        self.assertEqual(rows[(40, 0)]["verdict"], "sure")
        self.assertEqual(rows[(41, 1)]["verdict"], "world")
        self.assertEqual(rows[(41, 2)]["verdict"], "no mark")
        self.assertIn("not in the dump", rows[(41, 2)]["why"])


if __name__ == "__main__":
    unittest.main()
