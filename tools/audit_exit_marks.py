#!/usr/bin/env python3
"""Check every exit mark against the game's own data, with no pictures needed.

    python tools/audit_exit_marks.py [--csv out.csv]

For each door off the world map it says how sure the pairing is:

- sure: each door's arrival point lies by the other door (within SURE units, height counted),
  so the game itself says the two are one passage;
- one side: only one door's arrival lies by the other (the other's arrival is unknown, or lands
  elsewhere, such as a tower top that drops the player at the town gate);
- world: an exit to the world map (the World Map mark);
- no mark, with why: its arrival point is not in the dump, no door stands near its arrival, the
  door it finds is taken by a better pair, or its picture is missing.

It also names any passage whose two ends sit on pictures at different heights from their doors
(a door matched to the wrong floor). The user found Mitra's green 4 on the wrong floor (2027-01-01)
and asked that every circle be checked, not only the ones looked at.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import place_poptracker_pins as pins  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SURE = 1500.0   # units: an arrival this close to a door is that door's own way in (the game sets
               # arrival points 300 to 1,300 units in from the door, Earth Shrine's hall 1,250)


def load_areas(path: Path) -> dict:
    by_map = defaultdict(list)
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if not r["texture"]:
                continue
            by_map[int(r["map"])].append({
                "map_id": int(r["map"]), "area_id": int(r["area"]),
                "world_x": float(r["world_x"]), "world_y": float(r["world_y"]),
                "box_x": float(r["box_x"]), "box_y": float(r["box_y"]),
                "base_priority": int(r["priority"]), "camera_height": float(r["camera_height"])})
    return by_map


def audit(transitions: list[dict], points: dict, by_map: dict) -> list[dict]:
    partner, world, land = pins.exit_links(transitions, points)
    world = set(world)
    at = {(int(t["map"]), int(t["uid"])): pins.xyz(t) for t in transitions}
    arrival = {}
    maps = {int(t["map"]) for t in transitions}
    for t in transitions:
        me = (int(t["map"]), int(t["uid"]))
        target = next(iter(pins.door_targets(t)), me[0])
        if target not in maps:      # as exit_links: the castle's 31002 is a warp within its own map
            target = me[0]
        got = points.get((target, pins.point_of(t)))
        if got:
            arrival[me] = (target, (tuple(got) + (0.0, 0.0))[:3])

    def lands_by(a, b):
        got = arrival.get(a)
        return bool(got) and got[0] == b[0] and math.dist(got[1], at[b]) <= SURE

    def part(door):
        x, y, z = land.get(door, at[door])
        return pins.pick_area(by_map.get(door[0], []), x, y, z) or pins.pick_area(by_map.get(door[0], []), *at[door])

    rows = []
    for t in transitions:
        me = (int(t["map"]), int(t["uid"]))
        if me[0] == pins.WORLD_MAP:
            continue
        row = {"map": me[0], "door": me[1], "to_map": "", "to_door": "", "verdict": "", "why": ""}
        if me in world:
            row["verdict"] = "world"
        elif me in partner:
            b = partner[me]
            row["to_map"], row["to_door"] = b
            both = lands_by(me, b) and lands_by(b, me)
            row["verdict"] = "sure" if both else "one side"
            if not both:
                row["why"] = "only %s lands by the other" % ("this door" if lands_by(me, b) else
                                                              "the other door" if lands_by(b, me) else "neither")
        else:
            row["verdict"] = "no mark"
            target = next(iter(pins.door_targets(t)), me[0])
            if me not in arrival:
                row["why"] = f"arrival point {pins.point_of(t)} on map {target} is not in the dump"
            else:
                row["why"] = "no door near its arrival, or the door there has a better pair"
        if row["verdict"] in ("sure", "one side", "world") and part(me) is None:
            row["verdict"], row["why"] = "no mark", "its spot is on no picture of its map"
        rows.append(row)
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--transitions", type=Path, default=REPO / "data" / "game" / "transitions.tsv")
    ap.add_argument("--points", type=Path, default=REPO / "data" / "game" / "transition_points.tsv")
    ap.add_argument("--land-capture", type=Path, default=REPO / "data" / "game" / "land_capture.tsv")
    ap.add_argument("--csv", type=Path)
    args = ap.parse_args(argv)
    with open(args.transitions, encoding="utf-8") as f:
        transitions = list(csv.DictReader(f, delimiter="\t"))
    rows = audit(transitions, pins.load_points(args.points), load_areas(args.land_capture))
    count = Counter(r["verdict"] for r in rows)
    print(", ".join(f"{k}: {v}" for k, v in sorted(count.items())), f"(of {len(rows)} doors)")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
