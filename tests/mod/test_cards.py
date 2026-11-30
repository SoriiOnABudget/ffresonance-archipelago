"""Round 128 (IDEAS.md idea 11): cards.lua keeps which Archipelago game each save slot holds."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")
SAVE_TICKS, LATER_TICKS, EARLIER_TICKS = "638990000000000000", "638990000123456789", "638980000000000000"
SESSION, OTHER_SESSION = "47231234567890:0:1", "51111111111111:0:2"
SERVER, PLAYER = "archipelago.gg:38281", "Jones"


def runtime():
    L = lua54.LuaRuntime(unpack_returned_tuples=True)
    L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
    L.execute("C = require('cards')")
    return L


folder = tempfile.mkdtemp()
path = os.path.join(folder, "ap_saves.txt").replace("\\", "/")
L = runtime()
L.execute(f'C.load("{path}")')
line = lambda ticks: L.eval(f'C.line("{ticks}")')

assert line(SAVE_TICKS) is None, "no records yet"
assert L.eval(f'C.set(2, "{SAVE_TICKS}", "{SESSION}", "{SERVER}", "{PLAYER}")') is True
assert line(SAVE_TICKS) == f"Archipelago: {PLAYER} on {SERVER}"
assert line(LATER_TICKS) is None, "a save with another timestamp (slot 2 saved over since, or another slot)"
assert L.eval(f'C.set(2, "{SAVE_TICKS}", "{SESSION}", "{SERVER}", "{PLAYER}")') is False, "nothing new"
print("ok  a record shows only on the save it was made for")

# Saved again by the same session with an older client: the server and player stay
assert L.eval(f'C.set(2, "{LATER_TICKS}", "{SESSION}", nil, nil)') is True
assert line(LATER_TICKS) == f"Archipelago: {PLAYER} on {SERVER}"
assert line(SAVE_TICKS) is None, "the old save's timestamp no longer shows a line"
# Another session's save, from a client that sent no names: the bare line
L.execute(f'C.set(0, "{SAVE_TICKS}", "{OTHER_SESSION}", nil, nil)')
assert line(SAVE_TICKS) == "Archipelago"
L.execute(f'C.set(4, "{EARLIER_TICKS}", "{OTHER_SESSION}", nil, "Rain")')
assert line(EARLIER_TICKS) == "Archipelago: Rain"
print("ok  older clients and other sessions")

# The file outlives the run, and a cleared slot is gone from it
assert L.eval("C.clear(4)") is True and L.eval("C.clear(4)") is False
L2 = runtime()
L2.execute(f'C.load("{path}")')
assert L2.eval(f'C.line("{LATER_TICKS}")') == f"Archipelago: {PLAYER} on {SERVER}"
assert L2.eval(f'C.line("{SAVE_TICKS}")') == "Archipelago" and L2.eval(f'C.line("{EARLIER_TICKS}")') is None
lines = open(path, encoding="utf-8").read().splitlines()
assert lines == [f"0\t{SAVE_TICKS}\t{OTHER_SESSION}\t\t", f"2\t{LATER_TICKS}\t{SESSION}\t{SERVER}\t{PLAYER}"], lines
print("ok  ap_saves.txt")
