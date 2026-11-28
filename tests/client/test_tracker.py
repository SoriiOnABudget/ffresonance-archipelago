"""Idea 58 (round 122): with Universal Tracker installed, the client is its context too, so its
Tracker tab is in the client's window. Without it, the client is a plain CommonContext."""

import asyncio
import importlib
import os
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

AP = str(paths.APTEST)
paths.install_world()
sys.path.insert(0, AP)
os.chdir(AP)

from CommonClient import ClientCommandProcessor, CommonContext  # noqa: E402
import worlds.ff_resonance.client as client  # noqa: E402

failures = 0


def check(name, cond, detail=""):
    global failures
    print(("ok  " if cond else "FAIL") + " " + name + ("" if cond else f": {detail}"))
    failures += 0 if cond else 1


check("without the tracker: a CommonContext", client.TRACKER is False and client.BaseContext is CommonContext)


class FakeTrackerContext(CommonContext):
    """Stands in for Universal Tracker's TrackerGameContext: it adds the Tracker tag and builds its
    view in on_package, without calling CommonContext's."""
    tags = CommonContext.tags | {"Tracker"}

    def __init__(self, server_address, password, no_connection=False, print_list=False, print_count=False):
        super().__init__(server_address, password)
        self.tracker_packages = []
        self.generator_ran = False

    def run_generator(self):
        self.generator_ran = True

    def on_package(self, cmd, args):
        self.tracker_packages.append(cmd)


tracker = types.ModuleType("worlds.tracker")
tracker_client = types.ModuleType("worlds.tracker.TrackerClient")
tracker_client.TrackerGameContext = FakeTrackerContext
tracker_client.TrackerCommandProcessor = type("FakeTrackerCommands", (ClientCommandProcessor,), {"_cmd_inventory": lambda self: True})
sys.modules["worlds.tracker"], sys.modules["worlds.tracker.TrackerClient"] = tracker, tracker_client
client = importlib.reload(client)
check("with the tracker: its context", client.TRACKER is True and issubclass(client.FFResonanceContext, FakeTrackerContext))
check("and its commands next to ours", hasattr(client.FFResonanceCommandProcessor, "_cmd_inventory")
      and hasattr(client.FFResonanceCommandProcessor, "_cmd_modfolder"))


async def main():
    ctx = client.FFResonanceContext(None, None, tempfile.mkdtemp())
    check("the client plays the slot: no Tracker tag", "Tracker" not in ctx.tags, ctx.tags)
    ctx.slot, ctx.team = 1, 0
    ctx.on_package("RoomInfo", {"seed_name": "S82"})
    ctx.on_package("Connected", {"slot_data": {"goal": "final_boss"}})
    check("the client still takes the packet", ctx.session_key == "S82:0:1" and ctx.goal_kind == "final_boss", ctx.session_key)
    check("and the tracker sees each one", ctx.tracker_packages == ["RoomInfo", "Connected"], ctx.tracker_packages)
    if ctx.keep_alive_task:
        ctx.keep_alive_task.cancel()


asyncio.run(main())
print("failures:", failures)
sys.exit(1 if failures else 0)
