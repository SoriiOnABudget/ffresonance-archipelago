"""The music shuffle (rounds 189 and 190, IDEAS.md idea 9): music.lua against fake data tables.

The fakes follow round 189's log: a map row keeps its music in `bgmList`, an array of
_MAP_BGM_DATA, and a battle group in `bgmCueName`. The row struct a table hands back has no fields
(as on UE4SS v4, where round 189 found nothing); the struct of the same name in /Script/mucha has
them.

The seed gives the same remap on every run; each pool is a permutation of its own tracks (map music
among map music, battle music among battle music); rows with no music, flags and conditions are left
alone; the shuffle is written only with the seed's save, written again after the game reloads a
table, and put back for any other save. The probe runs once per game start, and what the game plays
is logged when it changes."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")

FAKES = r"""
local function Named(name) return { ToString = function() return name end } end
local function Prop(name, kind, struct, inner)
    local p = {}
    function p:GetFName() return Named(name) end
    function p:GetClass() return { GetFName = function() return Named(kind) end } end
    function p:GetStruct() return struct end
    function p:GetInner() return inner end
    return p
end
local function Struct(name, props)
    local s = {}
    function s:GetFName() return Named(name) end
    function s:IsValid() return true end
    function s:ForEachProperty(fn) for _, p in ipairs(props) do fn(p) end end
    return s
end
-- A UE4SS TArray: 1-based, with GetArrayNum.
function Array(items)
    local a = {}
    for i, v in ipairs(items) do a[i] = v end
    return setmetatable(a, { __index = { GetArrayNum = function(self) return #self end } })
end
local function Table(full, structName, rows)
    tableCount = (tableCount or 0) + 1
    local dt = { rows = rows, addr = tableCount }
    function dt:GetAddress() return self.addr end
    function dt:GetFullName() return "DataTable " .. full end
    -- Round 189: the struct the table hands back reads as having no fields.
    function dt:GetRowStruct() return Struct(structName, {}) end
    function dt:IsValid() return true end
    function dt:ForEachRow(fn) for _, r in ipairs(self.rows) do fn(r.name, r.row) end end
    return dt
end

BGM_DATA = Struct("_MAP_BGM_DATA", { Prop("cueName", "NameProperty"), Prop("conditionFlagId", "IntProperty"),
                                    Prop("fadeTime", "FloatProperty") })
STRUCTS = {
    MAP_DATA = Struct("MAP_DATA", { Prop("ID", "IntProperty"), Prop("sameMapId", "IntProperty"),
        Prop("bgmList", "ArrayProperty", nil, Prop("bgmList", "StructProperty", BGM_DATA)),
        Prop("ambientSound", "SoftObjectProperty") }),
    BATTLE_GROUP_DATA = Struct("BATTLE_GROUP_DATA", { Prop("ID", "IntProperty"), Prop("bgmCueName", "NameProperty"),
        Prop("isForceContinueBGM", "BoolProperty") }),
    _MAP_BGM_DATA = BGM_DATA,
}

function makeTables()
    local mapRows = {}
    local cues = { { "Town_A" }, { "Field_B", "Field_C" }, { "Dng_D" }, { "Town_A" }, {}, { "None" }, { "Dng_E" } }
    for i, list in ipairs(cues) do
        local items = {}
        for k, c in ipairs(list) do items[k] = { cueName = c, conditionFlagId = 100 + k, fadeTime = 1.5 } end
        mapRows[#mapRows + 1] = { name = "Map" .. i, row = { ID = 2000 + i, sameMapId = -1, bgmList = Array(items) } }
    end
    MAPS = { Table("/Game/Datatable/Map/MapData/DT_MapData_01Gra.DT_MapData_01Gra", "MAP_DATA", mapRows) }
    local groupRows = {}
    for i = 1, 12 do
        groupRows[#groupRows + 1] = { name = "G" .. i, row = { ID = 9000 + i,
            bgmCueName = (i == 12) and "None" or ("Btl_" .. (i % 4)), isForceContinueBGM = false } }
    end
    GROUPS = Table("/Game/Datatable/Encount/DT_BattleGroup.DT_BattleGroup", "BATTLE_GROUP_DATA", groupRows)
end
makeTables()

playing = 7
SOUND = { GetFullName = function() return "CPP_SoundManager /Engine/Transient.SoundManager_0" end,
          GetCurrentPlayBGMId = function() return playing end }
DEFAULT_SOUND = { GetFullName = function() return "CPP_SoundManager /Script/mucha.Default__CPP_SoundManager" end,
                  GetCurrentPlayBGMId = function() return -99 end }
CLASSES = { CPP_SoundManager = { name = "CPP_SoundManager" } }

function FName(text) return text end
function StaticFindObject(path)
    if GROUPS and path:find("DT_BattleGroup", 1, true) then return GROUPS end
    local short = path:match("^/Script/mucha%.(.+)$")
    if short and STRUCTS[short] then return STRUCTS[short] end
    if short and CLASSES[short] then
        local c = CLASSES[short]
        return { IsValid = function() return true end, name = c.name }
    end
    return nil
end
function FindAllOf(cls)
    if cls == "CPP_SoundManager" then return { DEFAULT_SOUND, SOUND } end
    return nil
end

current = 2003
functionLines = 0
G = {
    BATTLE_GROUP_TABLE = "/Game/Datatable/Encount/DT_BattleGroup.DT_BattleGroup",
    MapDataTables = function() return MAPS end,
    TableFamily = function(root) return { root } end,
    Int = function(v) if type(v) == "number" then return v end return nil end,
    ObjText = function(v) return tostring(v) end,
    Alive = function(o) return o ~= nil end,
    FunctionLines = function(cls, label, out)
        functionLines = functionLines + 1
        out(label .. ".PlayBGM(cueName: NameProperty)")
        out(label .. ".Tick()")
    end,
    CurrentMap = function() return current end,
}
logged = {}
M = require("music")
M.PLAYING_TICKS = 1   -- look at the tables and what plays on every call
M.setup({ G = G, log = function(t) logged[#logged + 1] = t end })

function cuesOf(t)
    local out = {}
    for _, r in ipairs(t.rows) do
        local list = {}
        for _, e in ipairs(r.row.bgmList) do list[#list + 1] = e.cueName end
        out[#out + 1] = table.concat(list, "+")
    end
    return out
end
function flagsOf(t)
    local out = {}
    for _, r in ipairs(t.rows) do for _, e in ipairs(r.row.bgmList) do out[#out + 1] = e.conditionFlagId end end
    return out
end
function groupCues()
    local out = {}
    for _, r in ipairs(GROUPS.rows) do out[#out + 1] = r.row.bgmCueName end
    return out
end
"""


def runtime():
    L = lua54.LuaRuntime(unpack_returned_tuples=True)
    L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
    L.execute(FAKES)
    return L


def cues(L):
    return list(L.eval("cuesOf(MAPS[1])").values())


def group_cues(L):
    return list(L.eval("groupCues()").values())


def has(L, text):
    return any(text in x for x in L.eval("logged").values())


# ---- the random order: same seed, same order; a pool is a permutation of its own values
L = runtime()
r1 = dict(L.eval('M.Remap(12345, "map.bgmList[].cueName", {"a", "b", "c", "d", "e"})').items())
r2 = dict(L.eval('M.Remap(12345, "map.bgmList[].cueName", {"e", "d", "c", "b", "a"})').items())
assert r1 == r2, "the same seed and tracks give the same remap, in any order"
assert sorted(r1.values()) == sorted(r1.keys()), "a remap is a permutation of its own tracks"
r3 = dict(L.eval('M.Remap(999, "map.bgmList[].cueName", {"a", "b", "c", "d", "e"})').items())
assert r1 != r3, "another seed gives another remap"
a, b = L.eval("M.Rng(7)"), L.eval("M.Rng(7)")
assert [a(10) for _ in range(5)] == [b(10) for _ in range(5)], "the generator is the same on every run"
print("remap ok")

# ---- which fields are music
assert L.eval('M.IsMusic("bgmCueName", "NameProperty", false)') is True
assert L.eval('M.IsMusic("cueName", "NameProperty", true)') is True
assert L.eval('M.IsMusic("conditionFlagId", "IntProperty", true)') is False, "a flag inside a music list is not music"
assert L.eval('M.IsMusic("bgmNo", "IntProperty", true)') is True
assert L.eval('M.IsMusic("fadeTime", "FloatProperty", true)') is False
assert L.eval('M.IsMusic("ID", "IntProperty", false)') is False
print("fields ok")

# ---- off: nothing is touched, no probe
before = cues(L)
before_groups = group_cues(L)
assert L.eval("M.Tick(true)") == 0
assert cues(L) == before and L.eval("functionLines") == 0, "off: tables and probe left alone"

# ---- cfg music <seed> turns it on; the seed's save gets the shuffle
assert L.eval('M.config("music", "12345")') is True and L.eval('M.config("deathlink", "1")') is False
n = L.eval("M.Tick(true)")
assert n > 0, "written"
assert has(L, "map: 1 tables, row struct MAP_DATA, music fields: bgmList[].cueName (name)"), \
    "round 190: the fields are found through the struct of the same name, and arrays of structs are walked"
assert has(L, "battle: 1 tables, row struct BATTLE_GROUP_DATA, music fields: bgmCueName (name)")
assert not has(L, "isForceContinueBGM"), "a switch named for music is not logged as unwritable"
after = cues(L)
assert after != before, "the shuffle changed something"
remap = dict(L.eval('M.Remap(12345, "map.bgmList[].cueName", {"Dng_D", "Dng_E", "Field_B", "Field_C", "Town_A"})').items())
want = ["+".join(remap[c] if c != "None" else c for c in row.split("+")) if row else row for row in before]
assert after == want, (after, want)
assert after[0] == after[3], "one track gets the same new track wherever it plays"
assert after[4] == "" and after[5] == "None", "rows with no music are left alone"
assert list(L.eval("flagsOf(MAPS[1])").values()) == [101, 101, 102, 101, 101, 101, 101], "the conditions stay"
groups = group_cues(L)
assert groups[11] == "None" and set(groups[:11]) <= {"Btl_0", "Btl_1", "Btl_2", "Btl_3"}, \
    "battle music stays among battle music"
assert L.eval("functionLines") == 1 and has(L, "probe: class CPP_BFL_Sound not found"), "the probe ran once"
assert has(L, "probe: struct _MAP_BGM_DATA: NameProperty cueName, IntProperty conditionFlagId, FloatProperty fadeTime")
assert has(L, "probe: function CPP_SoundManager.PlayBGM(cueName: NameProperty)")
assert not has(L, "CPP_SoundManager.Tick"), "only the sound manager's BGM functions"
assert has(L, "probe: map row Map1 (id 2001): bgmList[1].cueName=Town_A"), "the first rows' music, as shipped"
assert has(L, "map 2003: bgmList[1].cueName Dng_D -> "), "the current map's music is logged"
assert has(L, "playing 7 (map 2003)"), "what the game plays, not the default object's"
assert L.eval("M.Tick(true)") == 0, "nothing to write a second time"
L.execute("playing = 8 M.Tick(true)")
assert has(L, "playing 8 (map 2003)"), "a change of music is logged"
assert L.eval("functionLines") == 1, "the probe runs once per game start"

# ---- the game loads a table again: shipped values come back, and the shuffle is written again
shuffled = cues(L)
L.execute("makeTables()")
assert cues(L) == before
assert L.eval("M.Tick(true)") > 0
assert cues(L) == shuffled, "the same shuffle after a reload"
assert L.eval("M.Tick(true)") > 0, "the battle groups, on the next call"
assert L.eval("M.Tick(true)") == 0

# ---- per_track: entering another area keeps the same music
L.execute("current = 2004 M.Tick(true)")
assert cues(L) == shuffled and not has(L, "new roll"), "per_track: one remap for the whole game"
assert has(L, "map 2004: bgmList[1].cueName Town_A -> "), "an area entered logs its music"

# ---- another save: the shipped values come back, one group a call; the seed's save again: shuffled
assert L.eval("M.Tick(false)") > 0
assert L.eval("M.Tick(false)") > 0
assert cues(L) == before and group_cues(L) == before_groups
assert has(L, "put back")
assert L.eval("M.Tick(false)") == 0, "nothing more to put back"
L.execute("M.Tick(true) M.Tick(true)")
assert cues(L) == shuffled

# ---- a new session without a music line: off, and put back
L.execute("M.reset()")
assert L.eval("M.seed") == 0
L.execute("M.Tick(true)")
assert cues(L) == before, "a new seed without the option gets the game's music"
print("music ok")

# ---- the battle groups not loaded yet: looked for each pass, logged once, shuffled once loaded
L = runtime()
L.execute('saved = GROUPS GROUPS = nil M.config("music", "777") M.Tick(true) M.Tick(true)')
assert sum("battle: 0 tables" in x for x in L.eval("logged").values()) == 1, "a missing table is logged once"
L.execute("GROUPS = saved M.Tick(true)")
assert has(L, "battle: 1 tables, row struct BATTLE_GROUP_DATA, music fields: bgmCueName (name)"), "found once loaded"
print("late table ok")

# ---- every_area (round 191): each area entered rolls again; the same seed rolls the same way
L = runtime()
L.execute('M.config("music_mode", "area") M.config("music", "4242") M.Tick(true) M.Tick(true)')
assert has(L, "mode every_area")
first = cues(L)
rolls = [first]
for n, area in enumerate([2004, 2003, 2004, 2003, 2004], start=1):
    L.execute(f"current = {area} M.Tick(true) M.Tick(true)")
    assert has(L, f"area {area} entered: new roll {n}")
    rolls.append(cues(L))
assert len({tuple(r) for r in rolls}) > 3, "going back and forth plays new music: " + str(rolls)
for r in rolls:
    assert r[4] == "" and r[5] == "None", "rows with no music stay silent"
L2 = runtime()
L2.execute('M.config("music_mode", "area") M.config("music", "4242") M.Tick(true) M.Tick(true)')
L2.execute("current = 2004 M.Tick(true) M.Tick(true)")
assert cues(L2) == rolls[1], "the same seed and area count give the same roll"
L.execute('M.Tick(true)')
assert L.eval("M.Tick(true)") == 0, "no pass while nothing changed"
L.execute('M.reset()')
assert L.eval("M.mode") == "track" and L.eval("M.visits") == 0, "a new session starts per_track, at roll 0"
print("every_area ok")
