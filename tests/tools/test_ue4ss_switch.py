"""tools/ue4ss_switch.py: two UE4SS versions beside a fake game, switched both ways.

    python tests/tools/test_ue4ss_switch.py
"""

from pathlib import Path
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

sys.path.insert(0, str(paths.TOOLS))
import ue4ss_switch  # noqa: E402

V3_DLL, V4_DLL = b"UE4SS v3.0.1 Beta d4aebbf0", b"UE4SS v4.0.0"
V3_FILES = {"dwmapi.dll": b"proxy v3", "ue4ss/UE4SS.dll": V3_DLL, "ue4ss/UE4SS.pdb": b"pdb v3",
            "ue4ss/UE4SS-settings.ini": b"GuiConsoleEnabled = 0", "ue4ss/Mods/mods.txt": b"Keybinds : 1",
            "ue4ss/Mods/BPModLoaderMod/Scripts/main.lua": b"v3 loader", "ue4ss/Mods/shared/UEHelpers/UEHelpers.lua": b"v3"}
V4_FILES = {"dwmapi.dll": b"proxy v4", "ue4ss/UE4SS.dll": V4_DLL, "ue4ss/UE4SS.pdb": b"pdb v4",
            "ue4ss/UE4SS-settings.ini": b"GuiConsoleEnabled = 0", "ue4ss/Mods/mods.txt": b"Keybinds : 1",
            "ue4ss/Mods/BPModLoaderMod/Scripts/main.lua": b"v4 loader", "ue4ss/Mods/shared/UEHelpers/UEHelpers.lua": b"v4",
            "ue4ss/Mods/v4only/Scripts/main.lua": b"v4 only", "ue4ss/UE4SS_Signatures/FName.lua": b"v4 signature"}
PLAYER_FILES = {"ue4ss/Mods/mods.txt": b"FFRSLib : 1\nKeybinds : 1", "ue4ss/Mods/FFRArchipelago/enabled.txt": b"",
                "ue4ss/Mods/FFRArchipelago/ap_in.txt": b"seed line", "ue4ss/UE4SS.log": b"log",
                "ue4ss/UE4SS-settings.ini": b"GuiConsoleEnabled = 1",
                "ue4ss/UE4SS_Signatures/FName.lua": b"the player's own signature"}

tmp = Path(tempfile.mkdtemp(prefix="ffrap_ue4ss_"))
win64 = tmp / "Win64"
win64.mkdir()
(win64 / ue4ss_switch.GAME_EXE).write_bytes(b"game")


def write_tree(root: Path, files: dict[str, bytes]):
    for rel, content in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(content)


def release_zip(name: str, files: dict[str, bytes], folder: str = "") -> Path:
    path = tmp / name
    with zipfile.ZipFile(path, "w") as z:
        for rel, content in files.items():
            z.writestr(folder + rel, content)
    return path


def live(rel: str) -> bytes | None:
    return (win64 / rel).read_bytes() if (win64 / rel).exists() else None


ue4ss_switch.game_running = lambda: False
write_tree(win64, V3_FILES)
write_tree(win64, PLAYER_FILES)

# The v3 zip is the live version; the v4 zip has a top folder, which some releases have.
ue4ss_switch.add(win64, "v3", release_zip("v3.zip", V3_FILES))
v4_files = ue4ss_switch.add(win64, "v4", release_zip("v4.zip", V4_FILES, "UE4SS_v4.0.0/"))
assert "ue4ss/Mods/mods.txt" not in v4_files, "the mod list stays with the game"
assert ue4ss_switch.live_version(win64) == "v3"

ue4ss_switch.use(win64, "v4")
assert ue4ss_switch.live_version(win64) == "v4"
assert live("dwmapi.dll") == b"proxy v4" and live("ue4ss/Mods/BPModLoaderMod/Scripts/main.lua") == b"v4 loader"
assert live("ue4ss/Mods/v4only/Scripts/main.lua") == b"v4 only"
assert live("ue4ss/Mods/FFRArchipelago/ap_in.txt") == b"seed line", "our mod is not moved"
assert live("ue4ss/Mods/mods.txt") == b"FFRSLib : 1\nKeybinds : 1", "the player's mod list stays"
assert live("ue4ss/UE4SS.log") == b"log"
assert live("ue4ss/UE4SS-settings.ini") == b"GuiConsoleEnabled = 0", "v4's own settings"

ue4ss_switch.use(win64, "v3")
assert ue4ss_switch.live_version(win64) == "v3"
assert live("ue4ss/UE4SS-settings.ini") == b"GuiConsoleEnabled = 1", "the edited v3 settings come back"
assert live("ue4ss/UE4SS_Signatures/FName.lua") == b"the player's own signature", "a file v4 replaced comes back"
assert live("ue4ss/Mods/v4only/Scripts/main.lua") is None
assert not (win64 / "ue4ss/Mods/v4only").exists(), "UE4SS would take an empty mod folder for a broken mod"
assert live("ue4ss/Mods/FFRArchipelago/ap_in.txt") == b"seed line"

ue4ss_switch.use(win64, "v4")
assert live("ue4ss/UE4SS_Signatures/FName.lua") == b"v4 signature"
ue4ss_switch.use(win64, "v3")
print("switch both ways: ok")


def refused(fn) -> str:
    try:
        fn()
    except SystemExit as stop:
        return str(stop)
    raise AssertionError("not refused")


ue4ss_switch.game_running = lambda: True
assert "close the game" in refused(lambda: ue4ss_switch.use(win64, "v4"))
assert ue4ss_switch.live_version(win64) == "v3", "nothing moved while the game runs"
ue4ss_switch.game_running = lambda: False
assert "no stored version" in refused(lambda: ue4ss_switch.use(win64, "v5"))
(win64 / "ue4ss/UE4SS.dll").write_bytes(b"UE4SS from somewhere else")
assert "matches no stored version" in refused(lambda: ue4ss_switch.use(win64, "v4"))
assert "already stored" in refused(lambda: ue4ss_switch.add(win64, "v4", tmp / "v4.zip"))
assert "one dwmapi.dll" in refused(lambda: ue4ss_switch.add(win64, "mod", release_zip("mod.zip", PLAYER_FILES)))
print("refusals: ok")

# The desktop's v3 (Git SHA 1ceefac8) is in no release zip: add-live stores a copy of the live one.
# Its own files are dwmapi.dll and ue4ss/, less the mod lists, logs, and the player's mods; a Mods
# folder is UE4SS's own when a stored zip has it.
DESKTOP_DLL = b"UE4SS v3.0.1 Beta 1ceefac8"
(win64 / "ue4ss/UE4SS.dll").write_bytes(DESKTOP_DLL)
write_tree(win64, {"ue4ss/Mods/FFRBestiary/Scripts/main.lua": b"player mod", "ue4ss/crash_1.dmp": b"dump"})
desktop_files = ue4ss_switch.add_live(win64, "desktop")
assert ue4ss_switch.live_version(win64) == "desktop"
assert "ue4ss/UE4SS.dll" in desktop_files and "dwmapi.dll" in desktop_files
assert "ue4ss/Mods/BPModLoaderMod/Scripts/main.lua" in desktop_files and "ue4ss/UE4SS-settings.ini" in desktop_files
assert not any(f.startswith(("ue4ss/Mods/FFRArchipelago", "ue4ss/Mods/FFRBestiary")) for f in desktop_files), desktop_files
assert not {"ue4ss/Mods/mods.txt", "ue4ss/UE4SS.log", "ue4ss/crash_1.dmp"} & set(desktop_files), desktop_files
assert live("ue4ss/UE4SS.dll") == DESKTOP_DLL, "a copy: the live files stay"
ue4ss_switch.use(win64, "v4")
assert live("ue4ss/UE4SS.dll") == V4_DLL and live("ue4ss/Mods/FFRBestiary/Scripts/main.lua") == b"player mod"
ue4ss_switch.use(win64, "desktop")
assert live("ue4ss/UE4SS.dll") == DESKTOP_DLL and live("ue4ss/UE4SS-settings.ini") == b"GuiConsoleEnabled = 1"
assert "already stored as desktop" in refused(lambda: ue4ss_switch.add_live(win64, "again"))
print("store the live install: ok")
