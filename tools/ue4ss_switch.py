"""Keeps more than one UE4SS version beside the game and switches between them.

    python tools/ue4ss_switch.py status
    python tools/ue4ss_switch.py add <name> <release zip>
    python tools/ue4ss_switch.py add-live <name>
    python tools/ue4ss_switch.py use <name>

`add` unpacks a UE4SS release zip (take the zDEV- one: it has UE4SS.pdb, which
tools/crashstack.py needs) into `Win64/ue4ss_versions/<name>`. `use` moves the live version's own
files (the files its zip holds) into its store, and the other version's files out of its store.
Everything else stays where it is: our mod and other mods, `Mods/mods.txt`, `Mods/mods.json`,
logs and dumps. A version's files keep your edits, such as UE4SS-settings.ini, while it is
stored. The live version is the stored one whose UE4SS.dll matches the live UE4SS.dll.

`add-live` stores a copy of the live UE4SS, for a build with no release zip to hand (the desktop's
v3, Git SHA 1ceefac8, is in no archive zip). Its files are dwmapi.dll and everything in ue4ss/,
less the mod lists, logs and dumps, and the Mods folders that are not UE4SS's own. UE4SS's own
mods are the ones a stored release zip has, so add a zip first.

`--game <Win64 folder>` names another install. The game must be closed.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import zipfile

DEFAULT_WIN64 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\FINAL FANTASY RESONANCE\FFRS\Binaries\Win64")
GAME_EXE = "FFRS-Win64-Shipping.exe"
LIVE_DLL = "ue4ss/UE4SS.dll"
STORE = "ue4ss_versions"
# The mod lists name the player's own mods too (FFRSLib, ModSettings), so they stay with the game.
SHARED = {"ue4ss/Mods/mods.txt", "ue4ss/Mods/mods.json"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def game_running() -> bool:
    tasks = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {GAME_EXE}", "/NH"], capture_output=True, text=True)
    return GAME_EXE.lower() in tasks.stdout.lower()


def versions(win64: Path) -> dict[str, dict]:
    found = {}
    for meta in sorted((win64 / STORE).glob("*/version.json")):
        found[meta.parent.name] = json.loads(meta.read_text(encoding="utf-8"))
    return found


def live_version(win64: Path) -> str | None:
    dll = win64 / LIVE_DLL
    if not dll.exists():
        return None
    live = sha256(dll)
    return next((name for name, v in versions(win64).items() if v["dll_sha256"] == live), None)


def add(win64: Path, name: str, zip_path: Path) -> list[str]:
    """Unpacks a release zip into the store and returns the files it holds, relative to Win64."""
    dest = win64 / STORE / name
    if dest.exists():
        raise SystemExit(f"{name} is already stored in {dest}")
    with zipfile.ZipFile(zip_path) as z:
        members = [m for m in z.infolist() if not m.is_dir()]
        roots = [PurePosixPath(m.filename).parent for m in members if PurePosixPath(m.filename).name == "dwmapi.dll"]
        if len(roots) != 1:
            raise SystemExit(f"{zip_path} is not a UE4SS release: it should hold one dwmapi.dll")
        root = roots[0]
        files = []
        for m in members:
            rel = PurePosixPath(m.filename)
            if ".." in rel.parts or rel.is_absolute():
                raise SystemExit(f"{zip_path} has an unsafe path: {m.filename}")
            if root.parts and rel.parts[:len(root.parts)] != root.parts:
                continue
            rel = PurePosixPath(*rel.parts[len(root.parts):])
            if str(rel) in SHARED:
                continue
            target = dest / "files" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            with z.open(m) as src, open(target, "wb") as out:
                shutil.copyfileobj(src, out)
            files.append(str(rel))
    if LIVE_DLL not in files:
        shutil.rmtree(dest)
        raise SystemExit(f"{zip_path} has no {LIVE_DLL}")
    meta = {"zip": zip_path.name, "dll_sha256": sha256(dest / "files" / LIVE_DLL), "files": sorted(files)}
    (dest / "version.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return meta["files"]


def add_live(win64: Path, name: str) -> list[str]:
    """Copies the live UE4SS's own files into the store and returns them, relative to Win64."""
    dest = win64 / STORE / name
    if dest.exists():
        raise SystemExit(f"{name} is already stored in {dest}")
    if not (win64 / LIVE_DLL).exists():
        raise SystemExit("no UE4SS installed")
    if live_version(win64) is not None:
        raise SystemExit(f"the live UE4SS is already stored as {live_version(win64)}")
    own_mods = {f.split("/")[2] for v in versions(win64).values() for f in v["files"] if f.startswith("ue4ss/Mods/")}
    if not own_mods:
        raise SystemExit("add a release zip first: its Mods folder says which mods are UE4SS's own")
    files = ["dwmapi.dll"] if (win64 / "dwmapi.dll").exists() else []
    for path in sorted((win64 / "ue4ss").rglob("*")):
        rel = path.relative_to(win64).as_posix()
        parts = rel.split("/")
        if not path.is_file() or rel in SHARED or path.suffix.lower() in (".log", ".dmp"):
            continue
        if parts[1] == "Mods" and (len(parts) < 4 or parts[2] not in own_mods):
            continue
        files.append(rel)
    for rel in files:
        (dest / "files" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(win64 / rel, dest / "files" / rel)
    meta = {"zip": "the live install", "dll_sha256": sha256(win64 / LIVE_DLL), "files": files}
    (dest / "version.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    return files


def move(src: Path, dst: Path, stop: Path):
    """Moves a file, then removes the folders it leaves empty, up to `stop`. UE4SS would take an
    empty folder in Mods for a broken mod."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    os.replace(src, dst)
    folder = src.parent
    while folder != stop and not any(folder.iterdir()):
        folder.rmdir()
        folder = folder.parent


def use(win64: Path, name: str) -> str:
    """Makes stored version `name` the live one. Returns the version it replaced."""
    stored = versions(win64)
    if name not in stored:
        raise SystemExit(f"no stored version {name}; stored: {', '.join(stored) or 'none'}")
    current = live_version(win64)
    if current is None:
        raise SystemExit(f"the live {LIVE_DLL} matches no stored version: add its release zip first")
    if current == name:
        return current
    if game_running():
        raise SystemExit(f"{GAME_EXE} is running: close the game first")
    out_dir, in_dir = win64 / STORE / current / "files", win64 / STORE / name / "files"
    outgoing = set(stored[current]["files"])
    for rel in sorted(outgoing):
        if (win64 / rel).exists():
            move(win64 / rel, out_dir / rel, win64)
    # A live file the incoming version would overwrite goes with the outgoing version, so switching
    # back brings it back.
    for rel in stored[name]["files"]:
        if rel not in outgoing and (win64 / rel).exists():
            move(win64 / rel, out_dir / rel, win64)
            outgoing.add(rel)
    if outgoing != set(stored[current]["files"]):
        stored[current]["files"] = sorted(outgoing)
        (win64 / STORE / current / "version.json").write_text(json.dumps(stored[current], indent=1), encoding="utf-8")
    for rel in stored[name]["files"]:
        if (in_dir / rel).exists():
            move(in_dir / rel, win64 / rel, in_dir)
    return current


def status(win64: Path) -> str:
    stored = versions(win64)
    live = live_version(win64)
    lines = [f"game: {win64}"]
    if not (win64 / LIVE_DLL).exists():
        lines.append("no UE4SS installed")
    elif live is None:
        lines.append("live: a UE4SS that matches no stored version")
    for name, v in stored.items():
        pdb = any(f.endswith("UE4SS.pdb") for f in v["files"])
        lines.append(f"{'live' if name == live else 'stored'}: {name} ({v['zip']}{', with UE4SS.pdb' if pdb else ''})")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--game", type=Path, default=DEFAULT_WIN64, help="the game's Binaries/Win64 folder")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    add_cmd = sub.add_parser("add")
    add_cmd.add_argument("name")
    add_cmd.add_argument("zip", type=Path)
    sub.add_parser("add-live").add_argument("name")
    use_cmd = sub.add_parser("use")
    use_cmd.add_argument("name")
    args = parser.parse_args(argv)
    if not (args.game / GAME_EXE).exists():
        raise SystemExit(f"no {GAME_EXE} in {args.game}")
    if args.command == "add":
        files = add(args.game, args.name, args.zip)
        print(f"stored {args.name}: {len(files)} files")
    elif args.command == "add-live":
        files = add_live(args.game, args.name)
        print(f"stored the live UE4SS as {args.name}: {len(files)} files")
    elif args.command == "use":
        was = use(args.game, args.name)
        print(f"{args.name} is live" + (f" (was {was})" if was != args.name else " already"))
    print(status(args.game))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
