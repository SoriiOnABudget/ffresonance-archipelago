"""tools/package_release.py: the release's three files, and the builds they carry.

    python tests/tools/test_package_release.py
"""

import json
from pathlib import Path
import sys
import tempfile
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

sys.path.insert(0, str(paths.REPO / "tools"))
import package_release  # noqa: E402

SHIPPED_MOD_FILES = {"FFRArchipelago/enabled.txt", "FFRArchipelago/Assets/archipelago_logo.png", "FFRArchipelago/Assets/star_received.png",
                     *(f"FFRArchipelago/Scripts/{name}" for name in package_release.MOD_SCRIPTS)}

out = Path(tempfile.mkdtemp(prefix="ffrap_release_"))
release = package_release.package(out)
assert {p.name for p in out.iterdir()} == {"FFRArchipelago.zip", "ff_resonance.apworld", "Final Fantasy Resonance.yaml"}

with zipfile.ZipFile(out / "FFRArchipelago.zip") as z:
    names = set(z.namelist())
    assert names == SHIPPED_MOD_FILES, names ^ SHIPPED_MOD_FILES
    unpacked = Path(tempfile.mkdtemp(prefix="ffrap_unpacked_"))
    z.extractall(unpacked)
assert package_release.mod_build(unpacked / "FFRArchipelago") == release["mod_build"], "the zip carries the build named"

with zipfile.ZipFile(out / "ff_resonance.apworld") as z:
    manifest = json.loads(z.read("ff_resonance/archipelago.json"))
assert manifest["build"] == release["world_build"] and manifest["world_version"] == release["world"]
assert release["mod"] == package_release.mod_version()
print("package release:", release, "ok")

# Packaging again keeps the release notes written beside the files (decided 2026-12-14: the notes
# moved out of docs/releases into the release folder).
NOTES_TEXT = "## GitHub Release Notes\n"
dist, real_dist, real_uncommitted = Path(tempfile.mkdtemp(prefix="ffrap_dist_")), package_release.build_apworld.DIST, package_release.uncommitted
package_release.build_apworld.DIST, package_release.uncommitted = dist, lambda: []
try:
    folder = dist / "release" / f"v{package_release.world_version()}"
    folder.mkdir(parents=True)
    (folder / package_release.NOTES_NAME).write_text(NOTES_TEXT, encoding="utf-8")
    assert package_release.main() == 0
    assert (folder / package_release.NOTES_NAME).read_text(encoding="utf-8") == NOTES_TEXT, "the notes are kept"
    assert (folder / "FFRArchipelago.zip").exists()
finally:
    package_release.build_apworld.DIST, package_release.uncommitted = real_dist, real_uncommitted
print("notes kept on packaging again: ok")

# --check compares a tag's files with the checkout's. v0.32.0 was packaged from c9588fc, but its tag
# landed on ed5c027, three commits earlier with other mod files. aa3e24c changed only docs.
V0320_PACKAGED, V0320_TAGGED, ROUND_123_FIX, ROUND_123_DOCS = "c9588fc", "ed5c027", "8e57375", "aa3e24c"
assert not package_release.ships_same(V0320_TAGGED, V0320_PACKAGED)
assert package_release.ships_same(ROUND_123_FIX, ROUND_123_DOCS)
print("tag check: ok")
