"""Rounds 172 to 174 (IDEAS.md idea 41): the DeathLink probe in game.lua against fake game classes.
It finds which classes hold the HP calls and the battle calls, reads the party's HP from the save and
the battle, sets field HP by the game's setter or the save row, and calls a function on a battle
unit, its AI or a live object with words turned into values, lists among them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")
RAIN, FINA, SAKURA = 1001, 1002, 1005
RAIN_HP, FINA_HP, SAKURA_HP = 812, 640, 977
DOOM_EFFECT = 1071
VANISH = 501090   # kills its own user, ignoring resistance (effect 1357)
BATTLE_MANAGER = "/Game/Battle/BP_BattleManager.Default__BP_BattleManager_C:Live"

L = lua54.LuaRuntime(unpack_returned_tuples=True)
L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
L.execute(f'''
G = require("game")
function fname(s) return {{ ToString = function() return s end }} end
local function live(o, path)
  function o:IsValid() return true end
  function o:HasAnyInternalFlags() return false end
  function o:HasAnyFlags() return false end
  if path then function o:GetFullName() return "Object " .. path end end
  return o
end
function FName(s) return "FName:" .. s end

-- The save: party Rain and Fina, Sakura in reserve.
units = {{ {{ UnitId = {RAIN}, HitPoint = {RAIN_HP} }}, {{ UnitId = {FINA}, HitPoint = {FINA_HP} }},
          {{ UnitId = {SAKURA}, HitPoint = {SAKURA_HP} }} }}
save = live({{ Party = {{ partyList = {{ {RAIN}, {FINA} }} }}, unitParameterList = units }})
local manager = live({{ m_pGameSaveData = save }})
local function unit(id) for _, u in ipairs(units) do if u.UnitId == id then return u end end end

-- The game's classes: CPP_BFL_Unit has the HP setter and getter, CPP_BtlUnit and a Blueprint battle
-- manager the battle calls (DealDamage on both).
calls = {{}}
local function param(name, kind, inner)
  local p = {{ GetFName = function() return fname(name) end,
              GetClass = function() return {{ GetFName = function() return fname(kind) end }} end }}
  if kind == "ObjectProperty" then function p:GetPropertyClass() return {{ GetFName = function() return fname(inner) end }} end end
  if kind == "ArrayProperty" then function p:GetInner() return inner end end
  return p
end
local function fn(name, params)
  return {{ GetFName = function() return fname(name) end,
           ForEachProperty = function(self, f) for _, p in ipairs(params) do f(p) end end }}
end
local function class(kind, path, name, fns)
  return live({{ GetFName = function() return fname(name) end,
    GetClass = function() return {{ GetFName = function() return fname(kind) end }} end,
    GetFullName = function() return kind .. " " .. path end,
    ForEachFunction = function(self, f) for _, x in ipairs(fns) do f(x) end end }})
end
local unitClass = class("Class", "/Script/mucha.CPP_BFL_Unit", "CPP_BFL_Unit", {{
  fn("SetPlayableUnitHitPoint", {{ param("UnitId", "IntProperty"), param("hp", "IntProperty") }}),
  fn("GetSaveDataUnitHitPoint", {{ param("UnitId", "IntProperty"), param("ReturnValue", "IntProperty") }}),
}})
local btlClass = class("Class", "/Script/mucha.CPP_BtlUnit", "CPP_BtlUnit", {{
  fn("DealDamage", {{ param("Damage", "IntProperty") }}),
  fn("AddContEffect", {{ param("EffectId", "IntProperty"), param("Source", "ObjectProperty", "CPP_BtlUnit") }}),
}})
local aiClass = class("Class", "/Script/mucha.CPP_BtlUnitAI", "CPP_BtlUnitAI", {{
  fn("ActivateSkill", {{ param("SkillId", "IntProperty"),
    param("Targets", "ArrayProperty", param("Targets", "ObjectProperty", "CPP_BtlUnit")),
    param("doCalcOrder", "BoolProperty"), param("isAddHead", "BoolProperty") }}),
}})
local bpClass = class("BlueprintGeneratedClass", "/Game/Battle/BP_BattleManager.BP_BattleManager_C",
  "BP_BattleManager_C", {{ fn("DealDamage", {{}}), fn("HandleBeginGameOver", {{}}) }})
local engineClass = class("Class", "/Script/Engine.Actor", "Actor", {{ fn("DealDamage", {{}}) }})
local unitLib = live({{
  SetPlayableUnitHitPoint = function(self, id, hp)
    calls[#calls + 1] = "set " .. id .. " " .. hp
    unit(id).HitPoint = hp
  end,
  GetSaveDataUnitHitPoint = function(self, id) return unit(id).HitPoint end,
}})
local battleLib = live({{ GetBattleState = function() return 7 end }})
local objects = {{
  ["/Script/mucha.CPP_BFL_Unit"] = unitClass, ["/Script/mucha.CPP_BtlUnit"] = btlClass,
  ["/Game/Battle/BP_BattleManager.BP_BattleManager_C"] = bpClass, ["/Script/mucha.CPP_BtlUnitAI"] = aiClass,
  ["/Script/mucha.Default__CPP_BFL_Unit"] = unitLib, ["/Script/mucha.Default__CPP_BFL_Battle"] = battleLib,
}}
walks = 0
function ForEachUObject(f) walks = walks + 1 f(unitClass) f(btlClass) f(bpClass) f(aiClass) f(engineClass) end
function StaticFindObject(path) return objects[path] end

-- The battle: Rain at full HP, Fina down, and an enemy that must not be listed.
local function btlUnit(ai, name, hp, max, dead)
  local p = live({{ UnitName = fname(name) }}, "/Battle/Param_" .. name)
  function p:GetHitPoint() return hp end
  function p:GetMaxHitPoint() return max end
  function p:IsDead() return dead end
  local brain = live({{ GetClass = function() return {{ GetFName = function() return fname(ai) end }} end }}, "/Battle/AI_" .. name)
  function brain:ActivateSkill(id, targets, calcOrder, addHead)
    local names = {{}}
    for i, t in ipairs(targets) do names[i] = t:GetFullName():match("Unit_(%a+)") end
    calls[#calls + 1] = name .. " uses " .. id .. " on " .. table.concat(names, "+") .. " " .. tostring(calcOrder) .. " " .. tostring(addHead)
  end
  local u = live({{ m_pAI = brain, m_pUnitParameter = p }}, "/Battle/Unit_" .. name)
  function u:AddContEffect(id, source)
    calls[#calls + 1] = "effect " .. id .. " on " .. name .. " from " .. source:GetFullName()
    return p
  end
  function u:DealDamage(n) error("bad argument") end
  return u
end
battleUnits = {{ btlUnit("CPP_BtlUnitAIFriendlies", "Rain", {RAIN_HP}, {RAIN_HP}, false),
                btlUnit("CPP_BtlUnitAIFriendlies", "Fina", 0, {FINA_HP}, true),
                btlUnit("BP_BtlUnitAI_005Goblin_C", "Goblin", 90, 90, false) }}
local template = live({{}}, "{BATTLE_MANAGER}")
function template:HasAnyFlags() return true end
battleManager = live({{ HandleBeginGameOver = function(self) calls[#calls + 1] = "game over" return true end }},
  "{BATTLE_MANAGER}")
function FindFirstOf(name) if name == "CPP_MuchaSaveDataManager" then return manager end end
function FindAllOf(name)
  if name == "CPP_BtlUnit" then return battleUnits end
  if name == "BP_BattleManager_C" then return {{ template, battleManager }} end
end
onField = true
G.OnField = function() return onField end
function collect(f) local out = {{}} f(function(line) out[#out + 1] = line end) return out end
steps = {{}}
function say(step) steps[#steps + 1] = step end
''')
lines = lambda expr: list(L.eval(expr).values())

found = lines("collect(G.DLProbeFind)")
assert "CPP_BFL_Unit.SetPlayableUnitHitPoint(UnitId: IntProperty, hp: IntProperty)" in found, found
assert "AddPlayableUnitHitPoint: no class has it" in found, found
lines("collect(G.DLProbeFind)")
assert L.eval("walks") == 1, "the classes are walked once, then remembered"
print("ok  find: each HP call's class and signature, one walk")

found = lines("collect(G.DLProbeBattleFind)")
assert "CPP_BtlUnit.DealDamage(Damage: IntProperty)" in found and "BP_BattleManager_C.DealDamage()" in found, found
assert not any(line.startswith("Actor.") for line in found), "engine classes are left out"
assert "  BP_BattleManager_C now: " + BATTLE_MANAGER in found, "the live object, not the template"
assert "  CPP_BtlUnit now: /Battle/Unit_Rain" in found, found
assert "ForceEnd: no class has it" in found, found
assert ("CPP_BtlUnitAI.ActivateSkill(SkillId: IntProperty, Targets: ArrayProperty<ObjectProperty<CPP_BtlUnit>>, "
        "doCalcOrder: BoolProperty, isAddHead: BoolProperty)") in found, "arrays name their element, objects their class"
assert L.eval("walks") == 2, "the battle calls take one walk of their own"
print("ok  bfind: every class with a battle call, Blueprints too, and its live object")

party = lines("collect(G.DLProbeParty)")
assert party == [f"unit {RAIN}: save HitPoint {RAIN_HP}, GetSaveDataUnitHitPoint {RAIN_HP}",
                 f"unit {FINA}: save HitPoint {FINA_HP}, GetSaveDataUnitHitPoint {FINA_HP}",
                 "on the field: no battle units read"], party
L.execute("onField = false")
party = lines("collect(G.DLProbeParty)")
assert f"battle unit1 Rain: HP {RAIN_HP}/{RAIN_HP}, dead false" in party, party
assert f"battle unit2 Fina: HP 0/{FINA_HP}, dead true" in party, party
assert party[-1] == "battle enemy1 Goblin: HP 90/90, dead false", "enemies are numbered apart from the party"
print("ok  party: the save's HP, the getter's, and the battle's units, party and enemies numbered apart")

result = lines(f"G.DLProbeSetHp({{ {RAIN}, {FINA} }}, 0, 'setter', say)")
assert lines("calls") == [f"set {RAIN} 0", f"set {FINA} 0"], lines("calls")
assert result[0] == f"unit {RAIN}: SetPlayableUnitHitPoint ok, returned nil", result
assert lines("steps")[0] == f"call CPP_BFL_Unit:SetPlayableUnitHitPoint({RAIN}, 0)", "each call is logged before it runs"
assert L.eval("units[3].HitPoint") == SAKURA_HP, "the reserve member is untouched"
result = lines(f"G.DLProbeSetHp({{ {RAIN} }}, 1, 'save', say)")
assert result == [f"unit {RAIN}: save row written"] and L.eval("units[1].HitPoint") == 1, result
print("ok  hp: the game's setter for each unit, or the save row")

L.execute("calls = {}; steps = {}")
line = L.eval(f'G.DLProbeCall("unit2", "AddContEffect", {{ "{DOOM_EFFECT}", "unit1" }}, say)')
assert lines("calls") == [f"effect {DOOM_EFFECT} on Fina from Object /Battle/Unit_Rain"], lines("calls")
assert line == "AddContEffect returned /Battle/Param_Fina", line
assert lines("steps")[-1] == f"call /Battle/Unit_Fina:AddContEffect({DOOM_EFFECT}, unit1)", lines("steps")
assert L.eval('G.DLProbeCall("unit1", "DealDamage", { "999" }, say)').startswith("DealDamage raised: ")
assert L.eval('G.DLProbeCall("unit3", "DealDamage", {}, say)') == "no party battle unit 3"
assert L.eval('G.DLProbeCall("eai2", "ActivateSkill", {}, say)') == "no enemy battle unit 2"
assert L.eval('G.DLProbeCall("unit1", "AddContEffect", { "param9" }, say)') == "no party battle unit 9"
print("ok  call: on a party unit, with numbers and other units as arguments; errors are reported")

assert L.eval('G.DLProbeCall("BP_BattleManager_C", "HandleBeginGameOver", {}, say)') == "HandleBeginGameOver returned true"
assert lines("calls")[-1] == "game over" and lines("steps")[-1] == f"call {BATTLE_MANAGER}:HandleBeginGameOver()"
assert L.eval('G.DLProbeCall("CPP_BFL_Battle", "GetBattleState", {}, say)') == "GetBattleState returned 7"
assert lines("steps")[-2] == "CPP_BFL_Battle: no live object, using its default object", lines("steps")
assert L.eval('G.DLProbeCall("CPP_Nothing", "Foo", {}, say)') == "no live object or default object of CPP_Nothing"
print("ok  call: on a class's live object, else its default object")

L.execute("calls = {}")
line = L.eval(f'G.DLProbeCall("ai1", "ActivateSkill", {{ "{VANISH}", "unit1,", "true", "true" }}, say)')
assert line == "ActivateSkill returned nil" and lines("calls") == [f"Rain uses {VANISH} on Rain true true"], lines("calls")
L.eval('G.DLProbeCall("eai1", "ActivateSkill", { "501620", "unit1,unit2", "false", "true" }, say)')
assert lines("calls")[-1] == "Goblin uses 501620 on Rain+Fina false true", lines("calls")
assert L.eval('G.DLProbeCall("eai1", "ActivateSkill", { "1", "unit1,unit7" }, say)') == "no party battle unit 7"
print("ok  call: a unit's AI or an enemy's, with a list of targets")
