"""tools/crashstack.py: a player's minidump, read without the game, and the PDB chosen for it.

    python tests/tools/test_crashstack.py
"""

from pathlib import Path
import struct
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

sys.path.insert(0, str(paths.TOOLS))
import crashstack  # noqa: E402

# UE4SS.dll's link timestamp and image size: v3.0.1 Beta d4aebbf0 (what we test with) and v4.0.0
# (a player's crash on 2026-12-05).
V3_STAMP, V4_STAMP = (0x6AEC78E7, 0x13D3000), (0x6AF51ACF, 0x13D4000)
V4_CRASH_XML = """<?xml version="1.0" encoding="UTF-8"?>
<FGenericCrashContext><RuntimeProperties>
<ErrorMessage>Unhandled Exception: EXCEPTION_ACCESS_VIOLATION reading address 0x0000000000000010</ErrorMessage>
<PCallStack>

UE4SS                0x00007ffbae1f0000 + 2be647
UE4SS                0x00007ffbae1f0000 + ba0a44
FFRS-Win64-Shipping  0x0000000140000000 + 176f8e5
</PCallStack>
</RuntimeProperties></FGenericCrashContext>"""


def minidump(modules: dict[str, tuple[int, int]], xml: str) -> bytes:
    """A minidump with a module list and Unreal's crash report stream, laid out as Windows writes them."""
    header_size, dir_size = 32, 12 * 2
    names_at = header_size + dir_size + 4 + 108 * len(modules)
    module_list, names = struct.pack("<I", len(modules)), b""
    for i, (name, (stamp, size)) in enumerate(modules.items()):
        path = ("C:\\Game\\" + name).encode("utf-16-le")
        module_list += struct.pack("<QIIII", 0x140000000 + i * 0x10000000, size, 0, stamp, names_at + len(names))
        module_list += bytes(108 - 24)
        names += struct.pack("<I", len(path)) + path
    report = xml.encode("utf-16-le")
    report_at = names_at + len(names)
    directory = struct.pack("<III", crashstack.MODULE_LIST, len(module_list), header_size + dir_size)
    directory += struct.pack("<III", crashstack.UE_CRASH_CONTEXT, len(report), report_at)
    header = b"MDMP" + struct.pack("<III", 0xA793, 2, header_size) + bytes(16)
    return header + directory + module_list + names + report


def fake_dll(folder: Path, stamp: tuple[int, int], pdb: bool = True) -> Path:
    head = bytearray(4096)
    head[0:2] = b"MZ"
    struct.pack_into("<I", head, 0x3C, 0x80)
    head[0x80:0x84] = b"PE\0\0"
    struct.pack_into("<I", head, 0x80 + 8, stamp[0])
    struct.pack_into("<I", head, 0x80 + 24 + 56, stamp[1])
    folder.mkdir(parents=True)
    (folder / "UE4SS.dll").write_bytes(bytes(head))
    if pdb:
        (folder / "UE4SS.pdb").write_bytes(b"pdb")
    return folder


tmp = Path(tempfile.mkdtemp(prefix="ffrap_crash_"))
dmp = tmp / "UEMinidump.dmp"
dmp.write_bytes(minidump({"FFRS-Win64-Shipping.exe": (0x6A586B2F, 0x1DFB6000), "UE4SS.dll": V4_STAMP}, V4_CRASH_XML))

dump = crashstack.read_minidump(dmp)
assert dump["modules"]["UE4SS.dll"] == V4_STAMP, dump["modules"]
assert "reading address 0x0000000000000010" in dump["xml"]
assert crashstack.call_stack(dump["xml"]) == [("UE4SS", 0x2BE647), ("UE4SS", 0xBA0A44), ("FFRS-Win64-Shipping", 0x176F8E5)]
print("minidump: ok")

# The game's live UE4SS is v3, and v4 is stored by tools/ue4ss_switch.py: the v4 crash takes v4's PDB.
win64 = tmp / "Win64"
fake_dll(win64 / "ue4ss", V3_STAMP)
fake_dll(win64 / "ue4ss_versions" / "v4" / "files" / "ue4ss", V4_STAMP)
folders = crashstack.ue4ss_folders(win64)
assert crashstack.pe_stamp(win64 / "ue4ss" / "UE4SS.dll") == V3_STAMP
assert crashstack.pick_ue4ss(V4_STAMP, folders) == win64 / "ue4ss_versions" / "v4" / "files" / "ue4ss"
assert crashstack.pick_ue4ss(V3_STAMP, folders) == win64 / "ue4ss"
assert crashstack.pick_ue4ss((0x6B000000, 0x13D5000), folders) is None, "no wrong PDB for an unknown version"
print("PDB choice: ok")

# A crash with no matching UE4SS prints the offsets and never loads a PDB.
crashstack.symbol_namer = lambda folder: (_ for _ in ()).throw(AssertionError(f"loaded {folder}"))
crashstack.report(str(dmp), [win64 / "ue4ss"])
print("unmatched crash: ok")
