"""The client's `where` handling (idea 47): the mod's map and position line goes into data storage
under ffr_where_<team>_<slot>, once per change, so the PopTracker pack can open the player's map."""

import asyncio
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

AP = str(paths.APTEST)
paths.install_world()
sys.path.insert(0, AP)
os.chdir(AP)

from worlds.ff_resonance.client import FFResonanceContext  # noqa: E402

SESSION = "W:0:3"
failures = 0


def check(name, cond, detail=""):
    global failures
    print(("ok  " if cond else "FAIL") + " " + name + ("" if cond else f": {detail}"))
    failures += 0 if cond else 1


async def main():
    folder = tempfile.mkdtemp()
    os.makedirs(os.path.join(folder, "Scripts"))
    open(os.path.join(folder, "Scripts", "main.lua"), "w").close()
    ctx = FFResonanceContext(None, None, folder)
    ctx.slot, ctx.team = 3, 0
    ctx.session_key = SESSION
    ctx.start_session()
    sent = []

    async def fake_send(msgs):
        sent.extend(msgs)

    ctx.send_msgs = fake_send

    def write_out(*lines):
        with open(ctx.out_path, "a", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")

    write_out("hello\t1.1.3\t3", f"seed\t{SESSION}", "where\t2000\t575\t3800\t100")
    ctx.read_new_output()
    check("not sent before asked", sent == [])
    check("sent once", await ctx.send_where() and len(sent) == 1, sent)
    msg = sent[0]
    check("a Set on the slot's key", msg["cmd"] == "Set" and msg["key"] == "ffr_where_0_3", msg)
    check("the map and position", msg["operations"] == [{"operation": "replace",
                                                         "value": {"map": 2000, "x": 575, "y": 3800, "z": 100}}], msg)
    check("not sent again unchanged", not await ctx.send_where() and len(sent) == 1)

    write_out("where\t1000\t-15100.4\t20200\t7", "where\tbad\t1\t2\t3")
    ctx.read_new_output()
    await ctx.send_where()
    check("the last good line wins", sent[-1]["operations"][0]["value"] == {"map": 1000, "x": -15100, "y": 20200, "z": 7},
          sent[-1])

    write_out("seed\tOTHER:0:1", "where\t3000\t1\t2\t3")
    ctx.read_new_output()
    check("another seed's line is ignored", not await ctx.send_where())

    # Idea 47: the Visions' stars go to their own key, once per change
    write_out(f"seed\t{SESSION}", "stars\t13017=2,13110=0,bad=x,13024=7")
    ctx.read_new_output()
    check("stars sent", await ctx.send_stars(), sent[-1])
    check("stars on the slot's key", sent[-1]["key"] == "ffr_stars_0_3", sent[-1])
    check("stars capped at 3", sent[-1]["operations"][0]["value"] == {"13017": 2, "13110": 0, "13024": 3},
          sent[-1])
    check("stars not sent again unchanged", not await ctx.send_stars())
    write_out("stars\t-")
    ctx.read_new_output()
    check("no Visions owned", await ctx.send_stars() and sent[-1]["operations"][0]["value"] == {}, sent[-1])

    if ctx.keep_alive_task:
        ctx.keep_alive_task.cancel()


asyncio.run(main())
print(f"failures: {failures}")
sys.exit(1 if failures else 0)
