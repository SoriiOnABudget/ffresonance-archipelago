"""Names the UE4SS frames of a crash's call stack with the UE4SS.pdb of the UE4SS that crashed.

    python tools/crashstack.py <crash> [<crash> ...] [--ue4ss <folder>]

A crash is a folder name in %LOCALAPPDATA%/FFRS/Saved/Crashes, a crash folder anywhere, or a
UEMinidump.dmp a player sent. The dump holds the game's crash report and the crashed UE4SS.dll's
timestamp and size. The PDB is taken from the first folder with a UE4SS.dll of that timestamp and
size: --ue4ss, the game's live ue4ss folder, then each version tools/ue4ss_switch.py stored. With
no match the frames stay as offsets: another version's PDB gives wrong names (a v4.0.0 dump read
with the v3.0.1 PDB, 2026-12-05). The game's own frames stay as offsets.
"""
import argparse
import ctypes
from ctypes import wintypes as W
import os
from pathlib import Path
import re
import struct
import sys

import ue4ss_switch

CRASHES = Path(os.path.expandvars(r"%LOCALAPPDATA%\FFRS\Saved\Crashes"))
MODULE_LIST, UE_CRASH_CONTEXT = 4, 0x10000


def read_minidump(path: Path) -> dict:
    """The crash report XML and each module's (timestamp, size) by file name."""
    b = path.read_bytes()
    if b[:4] != b"MDMP":
        raise SystemExit(f"{path} is not a minidump")
    count, rva = struct.unpack_from("<II", b, 8)
    streams = {}
    for i in range(count):
        kind, size, at = struct.unpack_from("<III", b, rva + 12 * i)
        streams[kind] = (size, at)
    dump = {"xml": None, "modules": {}}
    if MODULE_LIST in streams:
        at = streams[MODULE_LIST][1]
        for i in range(struct.unpack_from("<I", b, at)[0]):
            _, size, _, stamp, name_rva = struct.unpack_from("<QIIII", b, at + 4 + 108 * i)
            length = struct.unpack_from("<I", b, name_rva)[0]
            name = b[name_rva + 4:name_rva + 4 + length].decode("utf-16-le").split("\\")[-1]
            dump["modules"][name] = (stamp, size)
    if UE_CRASH_CONTEXT in streams:
        size, at = streams[UE_CRASH_CONTEXT]
        dump["xml"] = b[at:at + size].decode("utf-16-le", "replace").rstrip("\x00")
    return dump


def pe_stamp(dll: Path) -> tuple[int, int]:
    """A PE file's link timestamp and image size, which a minidump records for each module."""
    head = dll.open("rb").read(4096)
    pe = struct.unpack_from("<I", head, 0x3C)[0]
    return struct.unpack_from("<I", head, pe + 8)[0], struct.unpack_from("<I", head, pe + 24 + 56)[0]


def ue4ss_folders(win64: Path) -> list[Path]:
    folders = [win64 / "ue4ss"]
    folders += sorted(p.parent for p in (win64 / ue4ss_switch.STORE).glob("*/files/ue4ss/UE4SS.dll"))
    return folders


def pick_ue4ss(stamp: tuple[int, int], folders: list[Path]) -> Path | None:
    for folder in folders:
        if (folder / "UE4SS.dll").exists() and pe_stamp(folder / "UE4SS.dll") == stamp:
            return folder
    return None


def call_stack(xml: str) -> list[tuple[str, int]]:
    stack = re.search(r"<PCallStack>(.*?)</PCallStack>", xml, re.S).group(1)
    frames = []
    for line in stack.splitlines():
        m = re.match(r"\s*(\S+)\s+0x[0-9a-f]+ \+ ([0-9a-f]+)", line)
        if m:
            frames.append((m.group(1), int(m.group(2), 16)))
    return frames


class SYM(ctypes.Structure):
    _fields_ = [("SizeOfStruct", W.ULONG), ("TypeIndex", W.ULONG), ("Reserved", ctypes.c_uint64 * 2), ("Index", W.ULONG), ("Size", W.ULONG),
                ("ModBase", ctypes.c_uint64), ("Flags", W.ULONG), ("Value", ctypes.c_uint64), ("Address", ctypes.c_uint64), ("Register", W.ULONG),
                ("Scope", W.ULONG), ("Tag", W.ULONG), ("NameLen", W.ULONG), ("MaxNameLen", W.ULONG), ("Name", ctypes.c_char * 512)]


class LINE(ctypes.Structure):
    _fields_ = [("SizeOfStruct", W.DWORD), ("Key", ctypes.c_void_p), ("LineNumber", W.DWORD), ("FileName", ctypes.c_char_p), ("Address", ctypes.c_uint64)]


def symbol_namer(folder: Path):
    """Returns name(offset) for UE4SS.dll's offsets, from the UE4SS.pdb in `folder` (dbghelp)."""
    dbg = ctypes.WinDLL("dbghelp")
    kernel = ctypes.WinDLL("kernel32")
    kernel.GetCurrentProcess.restype = W.HANDLE
    proc = kernel.GetCurrentProcess()
    dbg.SymSetOptions(0x2 | 0x10 | 0x40)
    dbg.SymInitializeW.argtypes = [W.HANDLE, W.LPCWSTR, W.BOOL]
    dbg.SymCleanup.argtypes = [W.HANDLE]
    dbg.SymCleanup(proc)
    dbg.SymInitializeW(proc, str(folder), False)
    dbg.SymLoadModuleExW.restype = ctypes.c_uint64
    dbg.SymLoadModuleExW.argtypes = [W.HANDLE, W.HANDLE, W.LPCWSTR, W.LPCWSTR, ctypes.c_uint64, W.DWORD, ctypes.c_void_p, W.DWORD]
    dbg.SymFromAddr.argtypes = [W.HANDLE, ctypes.c_uint64, ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(SYM)]
    dbg.SymGetLineFromAddr64.argtypes = [W.HANDLE, ctypes.c_uint64, ctypes.POINTER(W.DWORD), ctypes.POINTER(LINE)]
    base = 0x180000000
    dbg.SymLoadModuleExW(proc, None, str(folder / "UE4SS.dll"), None, base, 0, None, 0)

    def name(off: int) -> str:
        s = SYM(); s.SizeOfStruct = 88; s.MaxNameLen = 500
        if not dbg.SymFromAddr(proc, base + off, ctypes.byref(ctypes.c_uint64()), ctypes.byref(s)):
            return "?"
        line = LINE(); line.SizeOfStruct = ctypes.sizeof(LINE)
        src = ""
        if dbg.SymGetLineFromAddr64(proc, base + off, ctypes.byref(W.DWORD()), ctypes.byref(line)):
            src = f"  [{line.FileName.decode().split(chr(92))[-1]}:{line.LineNumber}]"
        return s.Name.decode() + src
    return name


def load_crash(arg: str) -> tuple[str, dict | None]:
    """The crash report XML and, when there is a minidump, what it holds."""
    path = Path(arg)
    if not path.exists():
        path = CRASHES / arg
    if path.is_file():
        dump = read_minidump(path)
        if dump["xml"] is None:
            raise SystemExit(f"{path} holds no Unreal crash report")
        return dump["xml"], dump
    dmp = path / "UEMinidump.dmp"
    dump = read_minidump(dmp) if dmp.exists() else None
    raw = (path / "CrashContext.runtime-xml").read_bytes()
    xml = raw.decode("utf-16" if raw[:2] == b"\xff\xfe" else "utf8", "replace")
    return xml, dump


def report(arg: str, folders: list[Path]):
    xml, dump = load_crash(arg)
    message = re.search(r"<ErrorMessage>(.*?)<", xml)
    print("=====", arg, message.group(1) if message else "")
    name = None
    if dump is None:
        print(f"no minidump, so the PDB cannot be checked: using {folders[0]}")
        name = symbol_namer(folders[0])
    elif "UE4SS.dll" in dump["modules"]:
        stamp = dump["modules"]["UE4SS.dll"]
        folder = pick_ue4ss(stamp, folders)
        if folder is None:
            print(f"no UE4SS.dll with timestamp {stamp[0]:#x} and size {stamp[1]:#x} in {', '.join(map(str, folders))}:"
                  " frames left as offsets (store that version with tools/ue4ss_switch.py add)")
        elif not (folder / "UE4SS.pdb").exists():
            print(f"{folder} has the crashed UE4SS.dll but no UE4SS.pdb (use the zDEV- release zip): frames left as offsets")
        else:
            print("PDB:", folder / "UE4SS.pdb")
            name = symbol_namer(folder)
    last, n = None, 0
    for module, off in call_stack(xml):
        n += 1
        text = name(off) if name and module == "UE4SS" else ""
        if text.startswith(("luaV_", "luaD_", "luaH_")) and text == last:
            continue
        print(f"{n:3d} {module:22s} {off:9x}  {text}"[:170])
        last = text


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("crashes", nargs="+")
    parser.add_argument("--ue4ss", type=Path, help="a folder with the crashed version's UE4SS.dll and UE4SS.pdb")
    parser.add_argument("--game", type=Path, default=ue4ss_switch.DEFAULT_WIN64, help="the game's Binaries/Win64 folder")
    args = parser.parse_args(argv)
    folders = ([args.ue4ss] if args.ue4ss else []) + ue4ss_folders(args.game)
    for crash in args.crashes:
        report(crash, folders)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
