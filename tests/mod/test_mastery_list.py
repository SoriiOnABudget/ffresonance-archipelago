"""The Mastery Bonuses list (round 207, IDEAS.md idea 28): mastery_list.lua against fake widgets.

The fakes follow the dump. WBP_VisionSynchroMasteryList gives its rows by GetChildAt, the Master Skill
first and then by rank; a row has MasteryLevel, its slot in "Mastery Detail Data", and its name in
WBP_MasteryEntryBase's ContentSlot. SetSynchroLevel lights the rows (SetIsMasteried) by rank.

The rows here are what awakening.GateRanks makes with a cutoff of 5: rank 0 has a line per shuffled rank,
the skill or a +0 stat, and ranks 1, 3 and 5 have a +0 stat for the check. The hook must write the scouts
over the checks' lines and the skills' names over the missing ones, lit by what is reached and received."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")
CAMILLE, RAIN, LID = 13033, 1001, 1004
CHAKRA, BLADE_DANCE, EN_GARDE = 400010, 400350, 1334
CUTOFF, REACHED_RANK = 5, 3
COLLAPSED, HIDDEN, SHOWN = 1, 2, 4

FAKES = r"""
function Text(s) return { ToString = function() return s end } end
FText = Text
function Widget(name, t)
    t = t or {}
    t.name, t.visibility = name, SHOWN
    function t:GetFName() return Text(self.name) end
    function t:IsValid() return true end
    function t:SetVisibility(v) self.visibility = v end
    return t
end
function Panel(name)
    local p = Widget(name, { children = {} })
    function p:GetChildrenCount() return #self.children end
    function p:GetChildAt(i) return self.children[i + 1] end
    function p:AddChildToOverlay(w)
        table.insert(self.children, w)
        function w.RemoveFromParent(gone)
            for i, c in ipairs(self.children) do if c == gone then table.remove(self.children, i) return end end
        end
        return Widget("slot", { SetHorizontalAlignment = function() end, SetVerticalAlignment = function() end })
    end
    return p
end
function Row(rank, kind, value, amount)
    local content = Panel("ContentSlot")
    content.children[1] = Widget("GameName")
    local label = Widget("Text_MasteryLevel", { text = "MR " .. rank, Font = { Size = 24 } })
    function label:GetText() return Text(self.text) end
    function label:SetText(t) self.text = t:ToString() end
    local row = Widget("Row", { MasteryLevel = rank, Text_MasteryLevel = label, WBP_SkillEquipCost = Widget("Cost"),
        WBP_MasteryEntryBase = Widget("Base", { ContentSlot = content, WidgetTree = {} }),
        ["Mastery Detail Data"] = { parameterType = kind, params = { value, amount } } })
    function row:SetIsMasteried(lit)
        self.lit = lit
        self.WBP_SkillEquipCost:SetVisibility(SHOWN)
    end
    return row
end
function List(unit, rows)
    local list = Panel("List")
    list.children = rows
    list.CPP_VM_Vision = { VisionId = CAMILLE, RankProgression = { UnitId = unit } }
    list.m_ResultVisionData = { UnitId = -1 }
    list.m_Level = REACHED_RANK
    list.menu = { SetRenderTransformPivot = function() end, SetRenderScale = function(self, s) self.scale = s.X end }
    function list:GetPathMenu() return self.menu end
    return list
end
-- The Master Skill, Rain's rank 3 skill in rank 0 with ranks 1 and 5 missing, the checks, a stat, rank 9
function Rows()
    return { Row(9, 4, 1303300, -1), Row(0, 5, 11, 0), Row(0, 1, BLADE_DANCE, -1), Row(0, 5, 11, 0),
        Row(1, 5, 11, 0), Row(2, 5, 9, 5), Row(3, 5, 11, 0), Row(5, 5, 11, 0), Row(9, 2, 1340, -1) }
end
inMemory = {}
results = 0
made, loads, logged, marks, registered = 0, {}, {}, {}, {}
G = {
    Alive = function(o) return o ~= nil end,
    Int = function(v) if type(v) == "number" then return v end return nil end,
    PathOf = function(o) return o.path end,
    LoadTexture = function(path) loads[#loads + 1] = path return { path = path } end,
    -- As in the game: a load from a hook hangs it (round 207), and a string table can need one.
    LoadObject = function(path)
        assert(not G.inScriptHook, "loaded " .. path .. " in a hook")
        inMemory[path] = { path = path }
        return inMemory[path]
    end,
    LoadedObject = function(path) return inMemory[path] end,
    SkillName = function(id, passive)
        assert(not G.inScriptHook, "read a name in a hook")
        return names[id] and names[id] .. (passive and " (passive)" or "")
    end,
    IconLine = function(tree, prefix, tex, size, text, span, look)
        made = made + 1
        return Widget(prefix .. "_" .. made, { path = "line" .. made, icon = tex and tex.path or "none", zoom = look.iconZoom, text = text, flags = span and span.flags,
                                               size = look.size })
    end,
}
names = { [CHAKRA] = "Chakra", [BLADE_DANCE] = "Blade Dance", [EN_GARDE] = "En Garde" }
A = {
    KIND_OF = { active = 1, passive = 2, master = 4, stat = 5 },
    ranks = { [CAMILLE] = { [1] = { kind = 1, skill = CHAKRA }, [3] = { kind = 1, skill = BLADE_DANCE },
                            [5] = { kind = 2, skill = EN_GARDE }, [7] = { kind = 2, skill = 1 }, [9] = { kind = 2, skill = 1340 } } },
    RanksReached = function(cutoff, each, only)
        assert(cutoff == CUTOFF and only == CAMILLE)
        return reachedKeys
    end,
    RankUsers = function() return { [CAMILLE] = RAIN } end,
    RankSkill = function(deal, vision, rank) return deal and deal[vision][rank] or A.ranks[vision][rank] end,
}
reachedKeys = {}
scouts = {}
info = { cutoff = CUTOFF, each = true, held = { [RAIN] = { [CAMILLE] = { [3] = true } } }, scout = function(key) return scouts[key] end }
function RegisterHook(path, fn) registered[path:match(":(.+)$")] = fn end
M = require("mastery_list")
M.setup({ G = G, awakening = A, log = function(t) logged[#logged + 1] = t end, mark = function(s) marks[#marks + 1] = s end, info = function() return info end,
          result = function() results = results + 1 end, logo = "logo", star = "star" })
M.Prepare()
function Draw(list) registered.SetSynchroLevel({ get = function() return list end }) end
-- A row as "icon text" for our line or "game" for the game's name, then its rank label, lit or dim.
function Look(list)
    local out = {}
    for _, row in ipairs(list.children) do
        local content, shown = row.WBP_MasteryEntryBase.ContentSlot, {}
        for _, w in ipairs(content.children) do
            if w.visibility ~= COLLAPSED then shown[#shown + 1] = w.text and w.icon:match("[^/]-$"):gsub("%..*", "") .. " " .. w.text or "game" end
        end
        out[#out + 1] = table.concat(shown, "+") .. " | " .. row.Text_MasteryLevel.text .. " | "
            .. (row.lit == nil and "-" or row.lit and "lit" or "dim") .. (row.WBP_SkillEquipCost.visibility == HIDDEN and "" or " | cost")
    end
    return out
end
"""


def runtime():
    L = lua54.LuaRuntime(unpack_returned_tuples=True)
    L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
    for name in ("CAMILLE", "RAIN", "LID", "CHAKRA", "BLADE_DANCE", "EN_GARDE", "CUTOFF", "REACHED_RANK",
                 "COLLAPSED", "HIDDEN", "SHOWN"):
        L.globals()[name] = globals()[name]
    L.execute(FAKES)
    return L


def look(L):
    return list(L.eval("Look(list)").values())


LOCK = "ICON_MenuIcon_Lock_ability"
PROGRESSION = 1

# ---- the hooks: both, once, and nothing to register again
L = runtime()
assert list(L.eval("M.Register()").values()) == ["SetSynchroLevel", "ExecuteUbergraph_WBP_VisionSynchroMasteryList"]
assert len(L.eval("M.Register()")) == 0
print("hooks ok")

# ---- each member's own: Rain's list, with rank 3 reached and rank 3's skill received
L.execute(f"""
scouts["rank:{CAMILLE}:1:{RAIN}"] = {{ show = "Alice's Hookshot", text = "Hookshot", flags = {PROGRESSION} }}
scouts["rank:{CAMILLE}:3:{RAIN}"] = {{ show = "Tent", text = "Tent", flags = 0 }}
reachedKeys = {{ "rank:{CAMILLE}:1:{RAIN}", "rank:{CAMILLE}:3:{RAIN}", "rank:{CAMILLE}:5:{LID}" }}
list = List(RAIN, Rows())
Draw(list)""")
RAINS = [
    "game | MR 9 | - | cost",                          # the Master Skill is the game's
    f"{LOCK} Chakra | MR 1 | dim",                     # not received: its name, and its item's rank
    "game | MR 3 | lit | cost",                        # received: the game's own row
    f"{LOCK} En Garde (passive) | MR 5 | dim",
    "logo Alice's Hookshot | MR 1 | lit",
    "game | MR 2 | - | cost",                          # a stat of the game's
    "logo Tent | MR 3 | lit",
    "logo Archipelago check | MR 5 | dim",             # Lid reached it, Rain did not; no scout yet
    "game | MR 9 | - | cost",                          # past the cutoff
]
assert look(L) == RAINS, look(L)
assert L.eval("list.children[5].WBP_MasteryEntryBase.ContentSlot.children[2].flags") == PROGRESSION, "the item's color"
assert L.eval("list.menu.scale") == 1
line = "list.children[%d].WBP_MasteryEntryBase.ContentSlot.children[2].zoom"
assert L.eval(line % 2) == L.eval("M.LOCK_ZOOM") > 1 and L.eval(line % 5) is None, "only the lock is enlarged"
assert L.eval("results") == 0, "a menu's list reaches nothing new"
assert L.eval("#logged") == 1 and "1 of 3 skills received, 2 of 3 checks reached" in L.eval("logged[1]")
print("each member ok")

# ---- drawn again as the list is shown: the same lines, made once, and one log line
made = L.eval("made")
L.execute("registered.ExecuteUbergraph_WBP_VisionSynchroMasteryList({ get = function() return list end })")
assert look(L) == RAINS and L.eval("made") == made and L.eval("#logged") == 1
print("again ok")

# ---- the same rows for another member: Lid has rank 1's skill, and Rain's row for rank 3 is not Lid's
L.execute(f"""
info.held[LID] = {{ [CAMILLE] = {{ [1] = true }} }}
list.CPP_VM_Vision.RankProgression.UnitId = LID
list.m_Level = 0
Draw(list)""")
lids = look(L)
assert lids[1:4] == ["star Chakra | MR 1 | lit", f"{LOCK} Blade Dance | MR 3 | dim", f"{LOCK} En Garde (passive) | MR 5 | dim"]
assert lids[4] == "logo Archipelago check | MR 1 | dim" and lids[7] == "logo Archipelago check | MR 5 | lit"
print("another member ok")

# ---- a row the game uses again for a skill or a stat of its own gets its name back
L.execute("""
list.children[5]["Mastery Detail Data"] = { parameterType = 5, params = { 9, 5 } }
Draw(list)""")
assert look(L)[4].startswith("game | ") and L.eval("#list.children[5].WBP_MasteryEntryBase.ContentSlot.children") == 1
print("reused row ok")

# ---- everyone's items, on a list with no member (the moogle's): the Vision's one set of checks
L = runtime()
L.execute(f"""
M.Register()
info.each, info.held = false, {{ [0] = {{ [CAMILLE] = {{ [3] = true }} }} }}
reachedKeys = {{ "rank:{CAMILLE}:5" }}
list = List(-1, Rows())
list.m_Level = 0
Draw(list)""")
assert [x.split(" | ")[2] for x in look(L)[1:5] + look(L)[6:8]] == ["dim", "lit", "dim", "dim", "dim", "lit"]
print("any member ok")

# ---- chaos (round 211): a missing skill's line names the skill dealt to its rank
L.execute("""
info.deal = { [CAMILLE] = { [1] = { kind = 2, skill = EN_GARDE }, [5] = { kind = 1, skill = CHAKRA } } }
Draw(list)""")
assert [x.split(" | ")[0] for x in look(L)[1:4:2]] == [f"{LOCK} En Garde (passive)", f"{LOCK} Chakra"]
# Round 212 (mixed chaos): no Vision has Cure at any rank, so its name is read from the deal
L.execute("""
names[210010] = "Cure"
info.deal[CAMILLE][5] = { kind = 1, skill = 210010 }
M.Prepare()
Draw(list)""")
assert look(L)[3].split(" | ")[0] == f"{LOCK} Cure"
print("chaos ok")

# ---- a battle result's list names its member in the result's data
L = runtime()
L.execute("""
M.Register()
A.RankUsers = function() return {} end
list = List(-1, Rows())
list.m_ResultVisionData.UnitId = RAIN
Draw(list)""")
assert look(L)[2] == "game | MR 3 | lit | cost"
assert L.eval("results") == 1, "main.lua looks for the checks now"
print("battle result ok")

# ---- the lock icon freed by the game: the line is drawn without it, and the next tick loads it again
L = runtime()
L.execute("M.Register() inMemory = {} list = List(RAIN, Rows()) Draw(list)")
assert look(L)[1] == "none Chakra | MR 1 | dim" and "not drawn" not in L.eval("logged[1]")
L.execute("M.Prepare() list = List(RAIN, Rows()) Draw(list)")
assert look(L)[1] == f"{LOCK} Chakra | MR 1 | dim" and L.eval("G.inScriptHook") is False
print("no load in a hook ok")

# ---- a long list is drawn smaller, as it does not scroll, and a long name too
L = runtime()
LONG_NAME = "A" * 88
L.execute(f"""
M.Register()
scouts["rank:{CAMILLE}:1:{RAIN}"] = {{ show = "{LONG_NAME}", text = "{LONG_NAME}", flags = 0 }}
local rows = Rows()
for rank = 10, 16 do rows[#rows + 1] = Row(rank, 5, 9, 5) end
list = List(RAIN, rows)
Draw(list)""")
assert L.eval("list.menu.scale") == L.eval("M.FITS") / 16
assert L.eval("list.children[5].WBP_MasteryEntryBase.ContentSlot.children[2].size") == 12
print("long ok")

# ---- another save, or a seed with the ranks not shuffled: the game's list
L = runtime()
L.execute("M.Register() info = nil list = List(RAIN, Rows()) Draw(list)")
assert all(x.startswith("game | ") for x in look(L)) and L.eval("#logged") == 0
# ---- a failure is logged, and does not reach the game
L.execute("info = {} Draw(list)")
assert "mastery list: not drawn" in L.eval("logged[1]")
assert list(L.eval("marks").values())[-2:] == ["mastery list", "mastery list done"], "for ap_trace.txt"
print("other saves ok")
