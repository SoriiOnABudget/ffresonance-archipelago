"""Round 138: each shop slot sells a stand-in consumable at the slot's own price
(FFRArchipelago/Scripts/shops.lua, from tools/gen_apworld_data.py). Within a shop the stand-ins
differ and are none of the shop's own items, and the game's price (buy price times the ratio,
whole gil) is the slot's own."""
import collections
import csv
import math
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import paths  # noqa: E402

SHOPS_LUA = paths.REPO / "FFRArchipelago" / "Scripts" / "shops.lua"
LINE = re.compile(r'shop = (\d+), item = (\d+), max = (-?\d+), ratio = ([\d.]+), .*standin = (\d+), '
                  r'standinRatio = ([\d.e-]+),')


def table(name: str) -> list[dict]:
    with open(paths.REPO / "data" / "game" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))


buy = {int(r["id"]): int(r["buy"] or 0) for r in table("items.tsv")}
consumables = {int(r["id"]) for r in table("items.tsv") if r["table"] == "consumable"}
sold = collections.defaultdict(set)
for r in table("shops.tsv"):
    sold[int(r["shop"])].add(int(r["item"]))

slots = [LINE.search(l) for l in SHOPS_LUA.read_text(encoding="utf-8").splitlines() if "standin =" in l]
assert slots and all(slots), "every slot line has its stand-in"
standins = collections.defaultdict(list)
for m in slots:
    shop, item, ratio, standin, standin_ratio = int(m[1]), int(m[2]), float(m[4]), int(m[5]), float(m[6])
    standins[shop].append(standin)
    assert standin in consumables and standin not in sold[shop], (shop, item, standin)
    price = buy[item] * ratio
    # A float32 ratio, as the game holds it, floored or rounded: either way the slot's own price
    f32 = struct.unpack("f", struct.pack("f", standin_ratio))[0]
    charged = buy[standin] * f32
    assert math.floor(charged) == price and round(charged) == price, (shop, item, charged, price)
for shop, ids in standins.items():
    assert len(ids) == len(set(ids)), f"shop {shop} repeats a stand-in"
print(f"shop stand-ins: {len(slots)} slots in {len(standins)} shops ok")
# Round 141 (a tester): a slot's shop is one an NPC opens at the open start. Olderion's 8003 list
# opens from no NPC (its counter opens 4018 and 6011), and the Slums' shops go when Zoldaad is freed.
OLDERION_UNUSED, SLUMS_ITEMS, SLUMS_WEAPONS, OLDERION_ARMOR = 8003, 14, 2020, 4018
assert not {OLDERION_UNUSED, SLUMS_ITEMS, SLUMS_WEAPONS} & set(standins), sorted(standins)
assert OLDERION_ARMOR in standins
print("shop slots only in open shops: ok")
