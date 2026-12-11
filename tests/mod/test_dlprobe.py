"""Rounds 172 to 179 (IDEAS.md idea 41): the DeathLink probe in game.lua against fake game classes.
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
function live(o, path)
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
battleLib = live({{ GetBattleState = function() return 7 end }})
objects = {{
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

# Round 177: the battle's unique ids, the dead state updates, and sending one.
JAKE_UID, RAIN_UID, GOBLIN_UID = 0, 1, 2
L.execute(f'''
uidUnits = {{ [{JAKE_UID}] = 1007, [{RAIN_UID}] = 1001, [{GOBLIN_UID}] = 5001 }}
uidDead = {{ [{RAIN_UID}] = true }}
function battleLib:GetUnitIdByUniqueId(uid) return uidUnits[uid] or 0 end
function battleLib:IsUnitDead(uid) return uidDead[uid] == true end
function battleLib:GetUnitUniqueIdInCommandSselect() return {RAIN_UID} end
local function wrap(v) return {{ get = function() return v end }} end
deadList = {{ {{ {JAKE_UID}, false }}, {{ {RAIN_UID}, false }}, {{ {GOBLIN_UID}, false }} }}
local task = live({{ m_pActionUnit = battleUnits[2],
  m_UnitDeadStateList = {{ ForEach = function(self, f) for _, e in ipairs(deadList) do f(wrap(e[1]), wrap(e[2])) end end }} }},
  "/Engine/Transient.CPP_BtlTaskCommand_1")
sent = {{}}
local delEvent = live({{}}, "/Battle/CPP_BtlDelEventUnit_1")
function delEvent:OnExecuteUpdateDeadState(v)
  sent[#sent + 1] = v.UniqueID .. " " .. tostring(v.m_Tag.TagName)
  for _, e in ipairs(deadList) do if e[1] == v.UniqueID and uidDead[e[1]] then e[2] = true end end
end
local oldFindAll = FindAllOf
function FindAllOf(name)
  if name == "CPP_BtlTaskCommand" then return {{ task }} end
  if name == "CPP_BtlDelEventUnit" then return {{ delEvent }} end
  return oldFindAll(name)
end
objects["/Script/mucha.CPP_BtlUnitStateUpdateDeadDelVal"] = live({{}})
made = 0
function StaticConstructObject(cls, outer, name)
  made = made + 1
  return live({{ UniqueID = 0, m_Tag = {{ TagName = "None" }} }}, "/Battle/" .. name)
end
hooks = {{}}
function RegisterHook(path, f) hooks[path] = f end
''')
uids = lines("collect(G.DLProbeUids)")
assert uids[:3] == [f"uid {JAKE_UID}: unit 1007, dead false", f"uid {RAIN_UID}: unit 1001, dead true",
                    f"uid {GOBLIN_UID}: unit 5001, dead false"], uids
assert uids[3] == f"command select uid {RAIN_UID}", uids
assert uids[4] == "command task actor /Battle/Unit_Fina, dead list 0=false 1=false 2=false", uids
print("ok  uids: each unique id's unit and death, the command select uid, the command task's actor and dead list")

DEAD_TAG = "Battle.Unit.UpdateDead"
assert L.eval("G.DLProbeWatchDead(true, say)") == "dead watch on"
hook = "/Script/mucha.CPP_BtlDelEventUnit:OnExecuteUpdateDeadState"
L.execute(f'hooks["{hook}"](nil, {{ get = function() return {{ UniqueID = {RAIN_UID}, m_Tag = {{ TagName = fname("{DEAD_TAG}") }} }} end }})')
assert lines("steps")[-1] == f"dead update uid {RAIN_UID}, tag {DEAD_TAG}", lines("steps")
assert L.eval("G.DLProbeWatchDead(false, say)") == "dead watch off"
L.execute(f'hooks["{hook}"](nil, {{ get = function() return {{ UniqueID = {JAKE_UID} }} end }})')
assert lines("steps")[-1] == f"dead update uid {RAIN_UID}, tag {DEAD_TAG}", "off: no more lines"
print("ok  deadwatch: each update's uid and tag, until turned off")

result = lines(f"G.DLProbeSendDead({{ {JAKE_UID}, {RAIN_UID} }}, say)")
assert result == [f"uid {JAKE_UID}: sent", f"uid {RAIN_UID}: sent"], result
assert lines("sent") == [f"{JAKE_UID} FName:{DEAD_TAG}", f"{RAIN_UID} FName:{DEAD_TAG}"], lines("sent")
assert L.eval("made") == 2 and lines("steps")[-1] == f"OnExecuteUpdateDeadState uid {RAIN_UID}, tag {DEAD_TAG}"
assert "dead list 0=false 1=true 2=false" in lines("collect(G.DLProbeUids)")[4], "the dead member is now on the list"
print("ok  dead: a new update value per uid, with the watched tag, sent to the live handler")

# Round 178: watch each decided command, and send the last one again for the dead member.
# Round 179: write single fields in place; writing a Lua table over the array crashed UE4SS (round 178).
DEFEND, DEFEND_CMD, SKILL_CATEGORY = 400010, -1, 1   # Defend as round 178 logged it: self target
ITEM_CMD, POTION = 7, 1
DECIDE_TAG = "Delegate.Battle.Cmd.Decide"
L.execute(f"""
-- A TArray: ForEach, and index reads and writes of the elements already there.
function tarray(list)
  return setmetatable({{ items = list, ForEach = function(self, f)
    for i, e in ipairs(list) do f(i, {{ get = function() return e end }}) end end }}, {{
    __index = function(_, i) return list[i] end,
    __newindex = function(_, i, x) assert(list[i] ~= nil, "index out of range"); list[i] = x end }})
end
-- A decided command; writing a whole array field raises, as a stand-in for the round 178 crash.
function decideValue(path, cmd, action, actor, targets, keys)
  local data = {{ actionId = action, actionUnitUniqueId = actor, targetUnitUniqueIdList = tarray(targets),
    ParameterList = tarray({{}}), isUseItem = cmd == {ITEM_CMD}, IsAll = false,
    ParentActionKey = {{ Category = cmd == -1 and 0 or 1, ID = cmd }} }}
  local keyList = {{}}
  for i, k in ipairs(keys) do keyList[i] = {{ Category = k[1], ID = k[2] }} end
  local raw = {{ CmdType = 0, isNotConsume = false, doCalcOrder = true, CommandId = cmd,
    m_Tag = {{ TagName = fname("{DECIDE_TAG}") }}, cmdDecideDataList = tarray({{ data }}), actionKeys = tarray(keyList) }}
  return live(setmetatable({{}}, {{ __index = raw,
    __newindex = function(_, k, x)
      if k == "cmdDecideDataList" or k == "actionKeys" then error("whole array write") end
      raw[k] = x
    end }}), path)
end
rainDefend = decideValue("/Engine/Transient.CPP_BtlCmdDecideDelegateVal_1", {DEFEND_CMD}, {DEFEND}, {RAIN_UID},
  {{ {RAIN_UID} }}, {{ {{ {SKILL_CATEGORY}, {DEFEND} }} }})
decided = {{}}
cmdEvent = live({{ m_pCmdValue = rainDefend }}, "/Battle/CPP_BtlDelEventCmd_1")
function cmdEvent:OnExecuteDecideCommand(v)
  decided[#decided + 1] = v
  hooks["/Script/mucha.CPP_BtlDelEventCmd:OnExecuteDecideCommand"](self, {{ get = function() return v end }})
end
local findAll178 = FindAllOf
function FindAllOf(name)
  if name == "CPP_BtlDelEventCmd" then return {{ cmdEvent }} end
  return findAll178(name)
end
function FName(s) return fname(s) end
uidDead[3] = true
""")
assert L.eval("G.DLProbeDecide(nil, say)")[1] == "no decided command seen yet: turn decidewatch on and pick a command"
assert L.eval("G.DLProbeWatchDecide(true, say)") == "decide watch on"
L.execute('hooks["/Script/mucha.CPP_BtlDelEventCmd:OnExecuteDecideCommand"](nil, { get = function() return rainDefend end })')
def defend_text(uid):
    return (f"type 0, command {DEFEND_CMD}, notConsume false, calcOrder true, tag {DECIDE_TAG}; "
            f"data: action {DEFEND} by {uid} on [{uid}] params [] item false all false parent 0:{DEFEND_CMD}; "
            f"keys [{SKILL_CATEGORY}:{DEFEND}]")
assert lines("steps")[-1] == "decide " + defend_text(RAIN_UID), lines("steps")[-1]
print("ok  decidewatch: each decided command's fields, data and keys")

L.execute("steps = {}")
result = lines("G.DLProbeDecide(nil, say)")
assert result == [f"uid {RAIN_UID}: decided"], result
steps = lines("steps")
assert "no field to write" in steps and not any(x.startswith("write") for x in steps), steps
assert L.eval("decided[1] == rainDefend") and steps[-1] == "decide (ours) " + defend_text(RAIN_UID), steps
print("ok  decide: the handler's value sent untouched when it already is the command for the menu's member")

L.execute("steps = {}")
result = lines(f"G.DLProbeDecide({JAKE_UID}, say)")
assert result == [f"uid {JAKE_UID}: decided"], result
steps = lines("steps")
assert [x for x in steps if x.startswith("write")] == ["write data 1 actionUnitUniqueId", "write data 1 target 1"], steps
assert f"now {defend_text(JAKE_UID)}" in steps, steps
assert L.eval("G.DL_PROBE.decideWatch.last.data[1].actor") == RAIN_UID, "our own decide is not kept as the player's"
print("ok  decide: another member's Defend by writing the actor and the self target in place")

L.execute(f"""cmdEvent.m_pCmdValue = decideValue("/Engine/Transient.CPP_BtlCmdDecideDelegateVal_2", {ITEM_CMD}, {POTION},
  {RAIN_UID}, {{ {RAIN_UID} }}, {{ {{ 1, {ITEM_CMD} }}, {{ 2, {POTION} }} }}); decided = {{}}""")
result = lines(f"G.DLProbeDecide({JAKE_UID}, say)")
assert result == ["m_pCmdValue has 1 data and 2 keys, the copy 1 and 1: not written"], result
assert len(L.eval("decided")) == 0, "a value of another shape is not sent"
L.execute("cmdEvent.m_pCmdValue = nil")
assert lines("G.DLProbeDecide(nil, say)") == ["the handler holds no m_pCmdValue"]
assert "uid 3: unit 0, dead true" in lines("collect(G.DLProbeUids)"), "a dead unit with no unit id still shows"
print("ok  decide: nothing sent for a value of another shape or no value; uids shows dead units with no unit id")

# Round 180: values lists the handler's values and every live one; arrays tries growing and emptying
# a new value's arrays, step by step, and never sends it.
L.execute(f"""
cmdEvent.m_pCmdValue = rainDefend
cmdEvent.m_pMimicCommand = nil
cmdEvent.m_MimicRepeatCmds = tarray({{ rainDefend }})
function rainDefend:GetClass() return {{ GetFName = function() return fname("CPP_BtlCmdDecideDelegateVal") end }} end
local findAll180 = FindAllOf
function FindAllOf(name)
  if name == "CPP_BtlCmdDecideDelegateVal" then return {{ rainDefend }} end
  return findAll180(name)
end
-- A TArray that grows by one past its end and empties, as the probe hopes UE4SS's does.
function growable()
  local list = {{}}
  return setmetatable({{ ForEach = function(self, f)
      for i, e in ipairs(list) do f(i, {{ get = function() return e end }}) end end,
    Empty = function() for i = #list, 1, -1 do list[i] = nil end end }}, {{
    __index = function(_, i) return list[i] end,
    __newindex = function(_, i, x)
      assert(i <= #list + 1, "index out of range")
      if type(x) == "table" and x.targetUnitUniqueIdList == nil and x.actionId then x.targetUnitUniqueIdList = growable() end
      list[i] = x
    end }})
end
objects["/Script/mucha.CPP_BtlCmdDecideDelegateVal"] = live({{}})
function StaticConstructObject(cls, outer, name)
  made = made + 1
  return live({{ CmdType = 0, isNotConsume = false, doCalcOrder = false, CommandId = 0,
    m_Tag = {{ TagName = fname("None") }}, cmdDecideDataList = growable(), actionKeys = growable() }}, "/Battle/" .. name:ToString())
end
decided = {{}}
""")
found = lines("collect(G.DLProbeValues)")
assert found[0].startswith("m_pCmdValue: CPP_BtlCmdDecideDelegateVal /Engine/Transient.CPP_BtlCmdDecideDelegateVal_1: "), found
assert "m_pMimicCommand: none" in found and "m_MimicRepeatCmds: 1" in found, found
assert found[-1] == "live CPP_BtlCmdDecideDelegateVal objects: 1", found
print("ok  values: the handler's command values and every live one")

result = lines("G.DLProbeArrays(say)")
assert result[0].startswith("new value: ") and result[0].endswith("data: none; keys []"), result[0]
assert result[1:3] == ["append key 1 from a Lua table: ok", "  now type 0, command 0, notConsume false, calcOrder false, "
                       "tag None; data: none; keys [1:400010]"], result[1:3]
assert result[5] == "actionKeys:Empty(): ok" and result[6].endswith("keys []"), result[5:7]
assert result[-1].endswith(f"data: action {DEFEND} by 1 on [1] params [] item false all false parent nil; keys [1:400010]"), result[-1]
assert len(L.eval("decided")) == 0, "the test value is never sent"
print("ok  arrays: each step logged with what the value holds after it, and the value never sent")
