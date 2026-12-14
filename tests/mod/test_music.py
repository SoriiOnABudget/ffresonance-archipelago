"""The music shuffle (round 189, IDEAS.md idea 9): music.lua against fake data tables.

The seed gives the same remap on every run; each pool is a permutation of its own tracks (map music
among map music, battle music among battle music); rows with no music are left alone; the shuffle is
written only with the seed's save, written again after the game reloads a table, and put back for
any other save. The probe runs once per game start and logs the tables' music fields."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")

FAKES = r"""
-- A property of a row struct.
local function Prop(name, kind, struct)
    local p = {}
    function p:GetFName() return { ToString = function() return name end } end
    function p:GetClass() return { GetFName = function() return { ToString = function() return kind end } end } end
    function p:GetStruct() return struct end
    return p
end
local function Struct(name, props)
    local s = {}
    function s:GetFName() return { ToString = function() return name end } end
    function s:ForEachProperty(fn) for _, p in ipairs(props) do fn(p) end end
    return s
end
local function Table(full, struct, rows)
    local dt = { rows = rows }
    function dt:GetFullName() return "DataTable " .. full end
    function dt:GetRowStruct() return struct end
    function dt:IsValid() return true end
    function dt:ForEachRow(fn) for _, r in ipairs(self.rows) do fn(r.name, r.row) end end
    return dt
end

MAP_STRUCT = Struct("MAP_DATA", { Prop("ID", "IntProperty"), Prop("bgmId", "IntProperty"),
                                  Prop("Sound", "StructProperty", Struct("SoundSet", { Prop("BattleBgm", "NameProperty") })),
                                  Prop("ambientSound", "SoftObjectProperty") })
GROUP_STRUCT = Struct("BATTLE_GROUP", { Prop("ID", "IntProperty"), Prop("BgmId", "IntProperty") })

function makeTables()
    local mapRows = {}
    local bgms = { 10, 11, 12, 13, 10, 0, -1, 14 }
    for i, b in ipairs(bgms) do
        mapRows[#mapRows + 1] = { name = "Map" .. i, row = { ID = 2000 + i, bgmId = b,
            Sound = { BattleBgm = (i % 3 == 0) and "None" or ("Btl_" .. (i % 4)) } } }
    end
    MAPS = { Table("/Game/Datatable/Map/MapData/DT_MapData_01Gra.DT_MapData_01Gra", MAP_STRUCT, mapRows) }
    local groupRows = {}
    for i = 1, 12 do groupRows[#groupRows + 1] = { name = "G" .. i, row = { ID = 9000 + i, BgmId = 100 + (i % 5) } } end
    GROUPS = Table("/Game/Datatable/Encount/DT_BattleGroup.DT_BattleGroup", GROUP_STRUCT, groupRows)
end
makeTables()

function FName(text) return text end
function StaticFindObject(path) if GROUPS and path:find("DT_BattleGroup", 1, true) then return GROUPS end return nil end
function FindAllOf(cls) local out = {} for _, t in ipairs(MAPS) do out[#out + 1] = t end out[#out + 1] = GROUPS return out end

current = 2003
findNames = 0
G = {
    BATTLE_GROUP_TABLE = "/Game/Datatable/Encount/DT_BattleGroup.DT_BattleGroup",
    MapDataTables = function() return MAPS end,
    TableFamily = function(root) return { root } end,
    Int = function(v) if type(v) == "number" then return v end return nil end,
    ObjText = function(v) return tostring(v) end,
    Show = function(v) return tostring(v) end,
    DumpStruct = function(struct, value, indent, depth, out) out(indent .. "row") end,
    Alive = function(o) return o ~= nil end,
    FindNames = function(text, out) findNames = findNames + 1 out("function\tCPP_SoundManager.PlayBGM") return 1 end,
    CurrentMap = function() return current end,
}
logged = {}
M = require("music")
M.setup({ G = G, log = function(t) logged[#logged + 1] = t end })

function column(t, field)
    local out = {}
    for i, r in ipairs(t.rows) do
        local v = r.row
        for part in field:gmatch("[^.]+") do v = v[part] end
        out[i] = v
    end
    return out
end
"""


def runtime():
    L = lua54.LuaRuntime(unpack_returned_tuples=True)
    L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
    L.execute(FAKES)
    return L


def col(L, table, field):
    return list(L.eval(f'column({table}, "{field}")').values())


def has(L, text):
    return any(text in x for x in L.eval("logged").values())


# ---- the random order: same seed, same order; a pool is a permutation of its own values
L = runtime()
r1 = dict(L.eval('M.Remap(12345, "map.bgmId", {"10", "11", "12", "13", "14"})').items())
r2 = dict(L.eval('M.Remap(12345, "map.bgmId", {"14", "13", "12", "11", "10"})').items())
assert r1 == r2, "the same seed and tracks give the same remap, in any order"
assert sorted(r1.values()) == sorted(r1.keys()), "a remap is a permutation of its own tracks"
r3 = dict(L.eval('M.Remap(999, "map.bgmId", {"10", "11", "12", "13", "14"})').items())
assert r1 != r3, "another seed gives another remap"
a, b = L.eval("M.Rng(7)"), L.eval("M.Rng(7)")
assert [a(10) for _ in range(5)] == [b(10) for _ in range(5)], "the generator is the same on every run"
print("remap ok")

# ---- off: nothing is touched, no probe
before_map = col(L, "MAPS[1]", "bgmId")
assert L.eval("M.Tick(true)") == 0
assert col(L, "MAPS[1]", "bgmId") == before_map and L.eval("findNames") == 0, "off: tables and probe left alone"

# ---- cfg music <seed> turns it on; the seed's save gets the shuffle
assert L.eval('M.config("music", "12345")') is True and L.eval('M.config("deathlink", "1")') is False
n = L.eval("M.Tick(true)")
assert n > 0, "written"
after_map = col(L, "MAPS[1]", "bgmId")
assert after_map[5] == 0 and after_map[6] == -1, "rows with no music are left alone"
music = [b for b in before_map if b > 0]
assert set(b for b in after_map if b > 0) <= set(music), "map music stays among map music"
remap = dict(L.eval('M.Remap(12345, "map.bgmId", {"10", "11", "12", "13", "14"})').items())
assert after_map == [int(remap[str(b)]) if b > 0 else b for b in before_map], "the same remap for every row"
assert after_map != before_map, "the shuffle changed something"
assert after_map[0] == after_map[4], "one track gets the same new track wherever it plays"
nested = col(L, "MAPS[1]", "Sound.BattleBgm")
assert "None" in nested and all(x == "None" or x.startswith("Btl_") for x in nested), "a nested name field, None left alone"
groups = col(L, "GROUPS", "BgmId")
assert set(groups) <= {100, 101, 102, 103, 104}, "battle music stays among battle music"
assert L.eval("findNames") == 2, "the probe ran once, for bgm and music"
assert has(L, "map: 1 tables, music fields: bgmId (int), Sound.BattleBgm (name)"), "the fields found are logged"
assert has(L, "ambientSound is a SoftObjectProperty, which the shuffle cannot write"), "an unwritable field is logged"
assert has(L, "map 2003: "), "the current map's music is logged"
assert has(L, "probe: names bgm: function\tCPP_SoundManager.PlayBGM"), "the name search is logged"
assert L.eval("M.Tick(true)") == 0, "nothing to write a second time"
L.execute("M.Tick(true)")
assert L.eval("findNames") == 2, "the probe runs once per game start"

# ---- the game loads a table again: shipped values come back, and the shuffle is written again
shuffled_map = col(L, "MAPS[1]", "bgmId")
L.execute("makeTables()")
assert col(L, "MAPS[1]", "bgmId") == before_map
assert L.eval("M.Tick(true)") > 0
assert col(L, "MAPS[1]", "bgmId") == shuffled_map, "the same shuffle after a reload"

# ---- another save: the shipped values come back; the seed's save again: shuffled again
assert L.eval("M.Tick(false)") > 0
assert col(L, "MAPS[1]", "bgmId") == before_map and set(col(L, "GROUPS", "BgmId")) == {100, 101, 102, 103, 104}
assert has(L, "put back")
assert L.eval("M.Tick(false)") == 0, "nothing more to put back"
L.execute("M.Tick(true)")
assert col(L, "MAPS[1]", "bgmId") == shuffled_map

# ---- a new session without a music line: off, and put back
L.execute("M.reset()")
assert L.eval("M.seed") == 0
L.execute("M.Tick(true)")
assert col(L, "MAPS[1]", "bgmId") == before_map, "a new seed without the option gets the game's music"
print("music ok")

# ---- the battle groups not loaded yet: looked for each pass, logged once, shuffled once loaded
L = runtime()
L.execute('saved = GROUPS GROUPS = nil M.config("music", "777") M.Tick(true) M.Tick(true)')
assert sum("battle: 0 tables" in x for x in L.eval("logged").values()) == 1, "a missing table is logged once"
L.execute("GROUPS = saved M.Tick(true)")
assert has(L, "battle: 1 tables, music fields: BgmId (int)"), "found once loaded"
print("late table ok")
