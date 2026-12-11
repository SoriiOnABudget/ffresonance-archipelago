"""Round 172 (IDEAS.md idea 41): the DeathLink probe in game.lua against fake game classes. It finds
which class holds each HP and death call, reads the party's HP from the save and the battle, sets
field HP by the game's setter or the save row, runs the debug death call, and plays the game over
row."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")
RAIN, FINA, SAKURA = 1001, 1002, 1005
RAIN_HP, FINA_HP, SAKURA_HP = 812, 640, 977
GAME_OVER_ROW = "C02_CountDown_GameOver_02"

L = lua54.LuaRuntime(unpack_returned_tuples=True)
L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
L.execute(f'''
G = require("game")
function fname(s) return {{ ToString = function() return s end }} end
local function live(o)
  function o:IsValid() return true end
  function o:HasAnyInternalFlags() return false end
  function o:HasAnyFlags() return false end
  return o
end
function FName(s) return s end

-- The save: party Rain and Fina, Sakura in reserve.
units = {{ {{ UnitId = {RAIN}, HitPoint = {RAIN_HP} }}, {{ UnitId = {FINA}, HitPoint = {FINA_HP} }},
          {{ UnitId = {SAKURA}, HitPoint = {SAKURA_HP} }} }}
save = live({{ Party = {{ partyList = {{ {RAIN}, {FINA} }} }}, unitParameterList = units }})
local manager = live({{ m_pGameSaveData = save }})
local function unit(id) for _, u in ipairs(units) do if u.UnitId == id then return u end end end

-- The game's calls: CPP_BFL_Unit has the HP setter and getter, CPP_DBG_BFL_Battle the debug calls.
calls = {{}}
local function param(name, kind)
  return {{ GetFName = function() return fname(name) end,
           GetClass = function() return {{ GetFName = function() return fname(kind) end }} end }}
end
local function fn(name, params)
  return {{ GetFName = function() return fname(name) end,
           ForEachProperty = function(self, f) for _, p in ipairs(params) do f(p) end end }}
end
local function class(name, fns)
  return live({{ GetFName = function() return fname(name) end,
    GetClass = function() return {{ GetFName = function() return fname("Class") end }} end,
    GetFullName = function() return "Class /Script/mucha." .. name end,
    ForEachFunction = function(self, f) for _, x in ipairs(fns) do f(x) end end }})
end
local unitClass = class("CPP_BFL_Unit", {{
  fn("SetPlayableUnitHitPoint", {{ param("UnitId", "IntProperty"), param("HitPoint", "IntProperty") }}),
  fn("GetSaveDataUnitHitPoint", {{ param("UnitId", "IntProperty"), param("ReturnValue", "IntProperty") }}),
}})
local dbgClass = class("CPP_DBG_BFL_Battle", {{
  fn("DBG_SetUnitIdSelectedInUnitDM", {{ param("UnitId", "IntProperty") }}),
  fn("DBG_ForceDeathInUnitDM", {{}}),
}})
local selected = nil
local unitLib = live({{
  SetPlayableUnitHitPoint = function(self, id, hp)
    calls[#calls + 1] = "set " .. id .. " " .. hp
    unit(id).HitPoint = hp
  end,
  GetSaveDataUnitHitPoint = function(self, id) return unit(id).HitPoint end,
}})
local dbgLib = live({{
  DBG_SetUnitIdSelectedInUnitDM = function(self, id) selected = id end,
  DBG_ForceDeathInUnitDM = function(self) calls[#calls + 1] = "death " .. tostring(selected) end,
}})
playing, played = false, {{}}
local talkLib = live({{
  IsPlayingEvent = function() return playing end,
  PlayEvent = function(self, row, n) played[#played + 1] = row end,
}})
local objects = {{
  ["/Script/mucha.CPP_BFL_Unit"] = unitClass, ["/Script/mucha.CPP_DBG_BFL_Battle"] = dbgClass,
  ["/Script/mucha.Default__CPP_BFL_Unit"] = unitLib, ["/Script/mucha.Default__CPP_DBG_BFL_Battle"] = dbgLib,
  ["/Script/mucha.Default__CPP_BFL_TalkEvent"] = talkLib,
}}
walks = 0
function ForEachUObject(f) walks = walks + 1 f(unitClass) f(dbgClass) end
function StaticFindObject(path) return objects[path] end

-- The battle: Rain at full HP, Fina down, and an enemy that must not be listed.
local function btlUnit(ai, name, hp, max, dead)
  local p = live({{ UnitName = fname(name) }})
  function p:GetHitPoint() return hp end
  function p:GetMaxHitPoint() return max end
  function p:IsDead() return dead end
  return live({{ m_pAI = live({{ GetClass = function() return {{ GetFName = function() return fname(ai) end }} end }}),
                 m_pUnitParameter = p }})
end
battleUnits = {{ btlUnit("CPP_BtlUnitAIFriendlies", "Rain", {RAIN_HP}, {RAIN_HP}, false),
                btlUnit("CPP_BtlUnitAIFriendlies", "Fina", 0, {FINA_HP}, true),
                btlUnit("BP_BtlUnitAI_005Goblin_C", "Goblin", 90, 90, false) }}
function FindFirstOf(name) if name == "CPP_MuchaSaveDataManager" then return manager end end
function FindAllOf(name) if name == "CPP_BtlUnit" then return battleUnits end end
onField = true
G.OnField = function() return onField end
function collect(f) local out = {{}} f(function(line) out[#out + 1] = line end) return out end
steps = {{}}
function say(step) steps[#steps + 1] = step end
''')
lines = lambda expr: list(L.eval(expr).values())

found = lines("collect(G.DLProbeFind)")
assert "CPP_BFL_Unit.SetPlayableUnitHitPoint(UnitId: IntProperty, HitPoint: IntProperty)" in found, found
assert "CPP_DBG_BFL_Battle.DBG_ForceDeathInUnitDM()" in found, found
assert "AddPlayableUnitHitPoint: no class has it" in found, found
lines("collect(G.DLProbeFind)")
assert L.eval("walks") == 1, "the classes are walked once, then remembered"
print("ok  find: each call's class and signature, one walk")

party = lines("collect(G.DLProbeParty)")
assert party == [f"unit {RAIN}: save HitPoint {RAIN_HP}, GetSaveDataUnitHitPoint {RAIN_HP}",
                 f"unit {FINA}: save HitPoint {FINA_HP}, GetSaveDataUnitHitPoint {FINA_HP}",
                 "on the field: no battle units read"], party
L.execute("onField = false")
party = lines("collect(G.DLProbeParty)")
assert f"battle unit Rain: HP {RAIN_HP}/{RAIN_HP}, dead false" in party, party
assert f"battle unit Fina: HP 0/{FINA_HP}, dead true" in party, party
assert not any("Goblin" in line for line in party), "an enemy is not a party member"
L.execute("onField = true")
print("ok  party: the save's HP, the getter's, and the party's battle units only")

result = lines(f"G.DLProbeSetHp({{ {RAIN}, {FINA} }}, 0, 'setter', say)")
assert lines("calls") == [f"set {RAIN} 0", f"set {FINA} 0"], lines("calls")
assert result[0] == f"unit {RAIN}: SetPlayableUnitHitPoint ok, returned nil", result
assert lines("steps")[0] == f"call CPP_BFL_Unit:SetPlayableUnitHitPoint({RAIN}, 0)", "each call is logged before it runs"
assert L.eval(f"units[3].HitPoint") == SAKURA_HP, "the reserve member is untouched"
result = lines(f"G.DLProbeSetHp({{ {RAIN} }}, 1, 'save', say)")
assert result == [f"unit {RAIN}: save row written"] and L.eval("units[1].HitPoint") == 1, result
assert len(lines("calls")) == 2, "the save row way does not call the setter"
print("ok  hp: the game's setter for each unit, or the save row")

result = lines(f"G.DLProbeDebugDeath({FINA}, say)")
assert lines("calls")[-1] == f"death {FINA}", lines("calls")
assert result[1] == "force death: ok, returned nil", result
print("ok  debug: select the unit, then the debug menu's death call")

L.execute("playing = true")
assert "an event is playing" in L.eval("G.DLProbeGameOver(say)") and len(lines("played")) == 0
L.execute("playing = false")
assert L.eval("G.DLProbeGameOver(say)") == f"played {GAME_OVER_ROW}"
assert lines("played") == [GAME_OVER_ROW] and lines("steps")[-1] == f"PlayEvent {GAME_OVER_ROW}"
print("ok  gameover: the Mobliz countdown's game over row, never over another event")
