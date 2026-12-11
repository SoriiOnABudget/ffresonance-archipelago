"""DeathLink (round 180, IDEAS.md idea 41): deathlink.lua against fake battle hooks, and game.lua's
battle side against fake battle units, AIs and a fake command handler.

deathlink.lua: a wipe in a battle sends one death line (none for one member down, none from a battle
a received DeathLink lost; a Retry is a new battle). A DeathLink received in a battle has an enemy
cast Execution, then Defend is decided once the party has been down a moment; one received off a
battle waits for the next one. One from another seed, an old one from before loading, and one
received while DeathLink is off are not applied.

game.lua: the party is the units whose AI is CPP_BtlUnitAIFriendlies, and the first living enemy
casts Execution on all of them. Defend is written into the handler's own value one field at a time
(a whole array write crashed UE4SS, round 178), and only into a value of Defend's shape."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths  # noqa: E402

import tempfile  # noqa: E402
import time  # noqa: E402

from lupa import lua54  # noqa: E402

SCRIPTS = str(paths.SCRIPTS).replace("\\", "/")
EXECUTION, DEFEND, ESCAPE = 503140, 400010, 400020
SKILL_CATEGORY, ITEM_CATEGORY, ITEM_CMD, POTION = 1, 2, 7, 1
JAKE_UID, RAIN_UID, GOBLIN_UID = 0, 1, 2
START, SETTLE = 4, 3     # deathlink.lua's START_TICKS and SETTLE_TICKS


# ---------------------------------------------------------------------------------- deathlink.lua

def fresh():
    folder = tempfile.mkdtemp(prefix="ffrap_dl_") + "/"
    L = lua54.LuaRuntime(unpack_returned_tuples=True)
    L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
    D = L.eval('(require("deathlink"))')
    w = {"battle": False, "party": [[100, 200], [80, 300], [60, 150]], "out": [], "msgs": [], "folder": folder,
         "seq": 0, "session": "S:0:1", "kills": 0, "kill": (True, "Goblin"), "defends": 0, "defend": []}

    def party():
        if not w["battle"]:
            return None
        return L.table_from([L.table_from({"name": f"M{i + 1}", "hp": hp, "max": mx, "dead": hp <= 0})
                             for i, (hp, mx) in enumerate(w["party"])])

    def kill():
        w["kills"] += 1
        ok, why = w["kill"]
        if ok:
            for m in w["party"]:
                m[0] = 0
        return ok, why

    def defend():
        w["defends"] += 1
        return w["defend"].pop(0) if w["defend"] else "decided"

    D.setup(L.table_from({"folder": folder, "session": lambda: w["session"],
                          "write_out": lambda *f: w["out"].append(list(f)), "message": lambda t: w["msgs"].append(t),
                          "log": lambda t: None, "party": party, "kill": kill, "defend": defend}))
    D.config("deathlink", "1")
    return D, w


def received(w, session="S:0:1", age=0):
    w["seq"] += 1
    with open(w["folder"] + "ap_death_in.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{session}\t{int(time.time() * 1000) + w['seq']}\t{int(time.time()) - age}\tFriend\tFriend fell\n")


def ticks(D, n=1):
    for _ in range(n):
        D.tick()


def hps(w):
    return [hp for hp, _ in w["party"]]


def in_battle(D, w, n=START):
    w["battle"] = True
    ticks(D, n)


# received in a battle: Execution at once, Defend once the party has been down a moment, nothing sent
D, w = fresh()
in_battle(D, w)
received(w)
ticks(D)
assert w["kills"] == 1 and hps(w) == [0, 0, 0], (w["kills"], hps(w))
assert any(m == "DeathLink from Friend" for m in w["msgs"]), w["msgs"]
ticks(D, SETTLE - 1)
assert w["defends"] == 0, "the dead member's menu needs a moment"
ticks(D, 2)
assert w["defends"] == 1, w["defends"]
ticks(D, 20)
assert w["defends"] == 1 and w["kills"] == 1 and w["out"] == [], (w["defends"], w["kills"], w["out"])
print("ok  in a battle: Execution, then one Defend, and the loss is not sent back")

# received off a battle: held, then applied a few ticks into the next battle
D, w = fresh()
received(w)
ticks(D, 3)
assert w["kills"] == 0 and any("falls in the next battle" in m for m in w["msgs"]), w["msgs"]
assert "waits for the next battle" in D.status(), D.status()
w["battle"] = True
ticks(D, START - 1)
assert w["kills"] == 0, "the battle's opening first"
ticks(D)
assert w["kills"] == 1 and hps(w) == [0, 0, 0], (w["kills"], hps(w))
ticks(D, SETTLE + 1)
assert w["defends"] == 1 and w["out"] == [], (w["defends"], w["out"])
print("ok  off a battle: held, then applied in the next battle")

# Defend waits for the menu, and stops at the first answer that is not a wait
D, w = fresh()
in_battle(D, w)
w["defend"] = ["wait: no command menu", "wait: the menu's member (uid 1) is alive", "decided"]
received(w)
ticks(D, SETTLE + 12)
assert w["defends"] == 3, w["defends"]
D, w = fresh()
in_battle(D, w)
w["defend"] = ["no: no command decided in this game yet"]
received(w)
ticks(D, SETTLE + 12)
assert w["defends"] == 1 and any("pick any command" in m for m in w["msgs"]), (w["defends"], w["msgs"])
print("ok  Defend: waits for the menu; when it cannot be sent, the player is told to pick a command")

# no living enemy: the DeathLink stays held for the next battle
D, w = fresh()
w["kill"] = (False, "no living enemy")
in_battle(D, w)
received(w)
ticks(D, 3)
assert w["kills"] >= 1 and hps(w) == [100, 80, 60], (w["kills"], hps(w))
w["battle"] = False
ticks(D)
w["kill"] = (True, "Goblin")
in_battle(D, w, START + 1)
assert hps(w) == [0, 0, 0], hps(w)
print("ok  no living enemy: held for the next battle")

# a second DeathLink in a battle already lost is not held for the next one
D, w = fresh()
in_battle(D, w)
received(w)
ticks(D, SETTLE + 2)
received(w)
ticks(D)
w["battle"] = False
ticks(D)
w["party"] = [[10, 10], [10, 10]]
in_battle(D, w, START + 2)
assert w["kills"] == 1 and hps(w) == [10, 10], (w["kills"], hps(w))
print("ok  a second DeathLink in a lost battle is dropped")

# a wipe sends once; one member down sends nothing
D, w = fresh()
in_battle(D, w, 1)
w["party"][0][0] = 0
ticks(D)
assert w["out"] == [], w["out"]
for m in w["party"]:
    m[0] = 0
ticks(D, 4)
assert len(w["out"]) == 1 and w["out"][0][0] == "death" and w["out"][0][3] == "The party was wiped out", w["out"]

# the next battle sends again, with the next sequence number
w["battle"] = False
ticks(D)
w["party"] = [[10, 10], [10, 10]]
in_battle(D, w, 1)
for m in w["party"]:
    m[0] = 0
ticks(D)
assert len(w["out"]) == 2 and w["out"][1][1] == 2, w["out"]
print("ok  a wipe sends one death line per battle")

# a Retry (the party up again after a wipe) is a new battle: a DeathLink loss there, then a wipe of
# the player's own after the Retry, sends
D, w = fresh()
in_battle(D, w)
received(w)
ticks(D, SETTLE + 2)
w["party"] = [[50, 50], [40, 40]]
ticks(D, 2)
for m in w["party"]:
    m[0] = 0
ticks(D)
assert len(w["out"]) == 1 and w["kills"] == 1, (w["out"], w["kills"])
print("ok  a Retry is a new battle")

# a party already down when the battle is first seen is not a new wipe
D, w = fresh()
w["party"] = [[0, 10], [0, 10]]
in_battle(D, w, 3)
assert w["out"] == [], w["out"]

# another seed's DeathLink, and an old one from before loading, are not applied
D, w = fresh()
in_battle(D, w)
received(w, session="OTHER:0:1")
ticks(D, 2)
assert w["kills"] == 0, w["kills"]
D, w = fresh()
in_battle(D, w)
received(w, age=600)
ticks(D, 2)
assert w["kills"] == 0, w["kills"]

# off: nothing sent, and a DeathLink received meanwhile is not applied once it is on again
D, w = fresh()
D.config("deathlink", "0")
in_battle(D, w, 1)
received(w)
ticks(D)
for m in w["party"]:
    m[0] = 0
ticks(D)
D.config("deathlink", "1")
w["party"] = [[100, 200]]
ticks(D, START + 2)
assert w["out"] == [] and w["kills"] == 0, (w["out"], w["kills"])
print("ok  not applied: another seed's, an old one, and one received while off")

# the console test: in a battle it loses it, off a battle it waits; unknown cfg keys are not DeathLink's
D, w = fresh()
in_battle(D, w)
D.receive("a test")
ticks(D)
assert w["kills"] == 1, w["kills"]
D, w = fresh()
D.receive("a test")
assert "waits for the next battle" in D.status(), D.status()
assert not D.config("dleffect", "x")
assert "DeathLink on" in D.status()
print("deathlink.lua: ok")


# ---------------------------------------------------------------------------------- game.lua

L = lua54.LuaRuntime(unpack_returned_tuples=True)
L.execute(f'package.path = "{SCRIPTS}/?.lua;" .. package.path')
L.execute(f'''
function fname(s) return {{ ToString = function() return s end }} end
function FName(s) return fname(s) end
function live(o, path)
  function o:IsValid() return true end
  function o:HasAnyInternalFlags() return false end
  function o:HasAnyFlags() return false end
  function o:GetFName() return fname(path) end
  function o:GetFullName() return "Object " .. path end
  return o
end
casts = {{}}
local function unit(name, aiClass, hp, max)
  local p = live({{ UnitName = fname(name) }}, "/Battle/Param_" .. name)
  function p:GetHitPoint() return hp end
  function p:GetMaxHitPoint() return max end
  function p:IsDead() return hp <= 0 end
  local ai = live({{}}, "/Battle/AI_" .. name)
  function ai:GetClass() return {{ GetFName = function() return fname(aiClass) end }} end
  function ai:ActivateSkill(id, targets, calcOrder, addHead)
    local names = {{}}
    for i, t in ipairs(targets) do names[i] = t.m_pUnitParameter.UnitName:ToString() end
    casts[#casts + 1] = name .. " " .. id .. " " .. table.concat(names, "+") .. " " .. tostring(calcOrder) .. " " .. tostring(addHead)
  end
  return live({{ m_pAI = ai, m_pUnitParameter = p }}, "/Battle/Unit_" .. name)
end
units = {{ unit("Rain", "CPP_BtlUnitAIFriendlies", 300, 300), unit("DeadGoblin", "BP_BtlUnitAI_005Goblin_C", 0, 90),
          unit("Jake", "CPP_BtlUnitAIFriendlies", 200, 250), unit("Goblin", "BP_BtlUnitAI_005Goblin_C", 90, 90) }}

-- A TArray: ForEach, and index reads and writes of the elements already there.
function tarray(list)
  return setmetatable({{ ForEach = function(self, f)
    for i, e in ipairs(list) do f(i, {{ get = function() return e end }}) end end }}, {{
    __index = function(_, i) return list[i] end,
    __newindex = function(_, i, x) assert(list[i] ~= nil, "index out of range"); list[i] = x end }})
end
-- A decided command; writing a whole array field raises, as a stand-in for the round 178 crash.
function decideValue(cmd, action, actor, targets, keys, parent)
  local data = {{ actionId = action, actionUnitUniqueId = actor, targetUnitUniqueIdList = tarray(targets),
    ParameterList = tarray({{}}), isUseItem = cmd == {ITEM_CMD}, IsAll = false,
    ParentActionKey = {{ Category = parent[1], ID = parent[2] }} }}
  local keyList = {{}}
  for i, k in ipairs(keys) do keyList[i] = {{ Category = k[1], ID = k[2] }} end
  local raw = {{ CmdType = 0, isNotConsume = false, doCalcOrder = true, CommandId = cmd,
    m_Tag = {{ TagName = fname("Delegate.Battle.Cmd.Decide") }}, cmdDecideDataList = tarray({{ data }}),
    actionKeys = tarray(keyList) }}
  return live(setmetatable({{ raw = raw, data = data, keys = keyList }}, {{ __index = raw,
    __newindex = function(_, k, x)
      if k == "cmdDecideDataList" or k == "actionKeys" then error("whole array write") end
      raw[k] = x
    end }}), "/Engine/Transient.CPP_BtlCmdDecideDelegateVal_1")
end
decided = {{}}
handler = live({{}}, "/Battle/CPP_BtlDelEventCmd_1")
function handler:OnExecuteDecideCommand(v) decided[#decided + 1] = v end
menuUid, dead = {RAIN_UID}, {{ [{JAKE_UID}] = true, [{RAIN_UID}] = true }}
local battleLib = live({{}}, "/Script/mucha.Default__CPP_BFL_Battle")
function battleLib:GetUnitUniqueIdInCommandSselect() return menuUid end
function battleLib:IsUnitDead(uid) return dead[uid] == true end
function StaticFindObject(p) if p == "/Script/mucha.Default__CPP_BFL_Battle" then return battleLib end end
function FindAllOf(c)
  if c == "CPP_BtlUnit" then return units end
  if c == "CPP_BtlDelEventCmd" then return {{ handler }} end
  return {{}}
end
G = require("game")
onField = false
G.OnField = function() return onField end
steps = {{}}
function say(s) steps[#steps + 1] = s end
''')
G = L.globals().G


def defend_value(cmd, action, actor, targets, keys, parent=(0, -1)):
    keys_lua = ", ".join(f"{{ {c}, {i} }}" for c, i in keys)
    L.execute(f"handler.m_pCmdValue = decideValue({cmd}, {action}, {actor}, {{ {', '.join(map(str, targets))} }}, "
              f"{{ {keys_lua} }}, {{ {parent[0]}, {parent[1]} }}); decided = {{}}; steps = {{}}")


def value():
    v = L.eval("handler.m_pCmdValue")
    d = L.eval("handler.m_pCmdValue.data")
    return (v.raw.CmdType, v.raw.CommandId, d.actionId, d.actionUnitUniqueId,
            L.eval("handler.m_pCmdValue.data.targetUnitUniqueIdList[1]"),
            L.eval("handler.m_pCmdValue.keys[1].Category"), L.eval("handler.m_pCmdValue.keys[1].ID"))


party = G.BattleParty()
names = [party[i].name for i in range(1, len(party) + 1)]
assert names == ["Jake", "Rain"], "only the party, in path order: " + str(names)
assert L.eval("G.DeathLinkKill()") == (True, "Goblin")
assert list(L.eval("casts").values()) == [f"Goblin {EXECUTION} Jake+Rain true true"], list(L.eval("casts").values())
print("ok  the party is the friendly AIs' units, and the first living enemy casts Execution on all of them")

# Jake's Attack on the Goblin becomes Rain's Defend, field by field, and is sent
defend_value(-1, 406010, JAKE_UID, [GOBLIN_UID], [(SKILL_CATEGORY, 406010)])
assert L.eval("G.DeathLinkDefend(say)") == "decided", list(L.eval("steps").values())
assert value() == (0, -1, DEFEND, RAIN_UID, RAIN_UID, SKILL_CATEGORY, DEFEND), value()
assert L.eval("decided[1] == handler.m_pCmdValue")
writes = [s for s in L.eval("steps").values() if s.startswith("write")]
assert writes == ["write actionId 406010 -> 400010", "write actor 0 -> 1", "write target 1 2 -> 1",
                  "write key 1 id 406010 -> 400010"], writes
print("ok  Defend: another member's Attack rewritten in place for the menu's member, and sent")

# Escape and a Defend already right need little or nothing written
defend_value(-1, ESCAPE, RAIN_UID, [RAIN_UID], [(SKILL_CATEGORY, ESCAPE)])
assert L.eval("G.DeathLinkDefend(say)") == "decided"
assert value()[2] == DEFEND and value()[6] == DEFEND, value()
defend_value(-1, DEFEND, RAIN_UID, [RAIN_UID], [(SKILL_CATEGORY, DEFEND)])
assert L.eval("G.DeathLinkDefend(say)") == "decided"
assert not any(s.startswith("write") for s in L.eval("steps").values())

# a Potion (two action keys) cannot become a Defend: nothing written or sent
defend_value(ITEM_CMD, POTION, RAIN_UID, [RAIN_UID], [(SKILL_CATEGORY, ITEM_CMD), (ITEM_CATEGORY, POTION)],
             parent=(SKILL_CATEGORY, ITEM_CMD))
r = L.eval("G.DeathLinkDefend(say)")
assert r.startswith("no: the last command cannot become a Defend"), r
assert len(L.eval("decided")) == 0 and L.eval("handler.m_pCmdValue.data.actionId") == POTION
print("ok  Defend: Escape and Defend take it, an Item command is left alone")

# the probe's two-key modes (round 180): `keep` writes the decide data only; `skill` makes it a
# Defend under the Skills command. A multi-target Fira on all enemies gets every target written.
FIRA = 102030
defend_value(ITEM_CMD, POTION, RAIN_UID, [RAIN_UID], [(SKILL_CATEGORY, ITEM_CMD), (ITEM_CATEGORY, POTION)],
             parent=(SKILL_CATEGORY, ITEM_CMD))
assert L.eval('G.DeathLinkDefend(say, "keep")') == "decided"
assert L.eval("handler.m_pCmdValue.data.isUseItem") is False and value()[2] == DEFEND, value()
assert value()[1] == ITEM_CMD and value()[5:] == (SKILL_CATEGORY, ITEM_CMD), "keep: command and keys stay"
defend_value(1, FIRA, JAKE_UID, [GOBLIN_UID, 3, 4], [(SKILL_CATEGORY, 1), (SKILL_CATEGORY, FIRA)],
             parent=(SKILL_CATEGORY, 1))
L.execute("handler.m_pCmdValue.data.IsAll = true")
assert L.eval('G.DeathLinkDefend(say, "skill")') == "decided", list(L.eval("steps").values())
targets = [L.eval(f"handler.m_pCmdValue.data.targetUnitUniqueIdList[{j}]") for j in (1, 2, 3)]
assert targets == [RAIN_UID] * 3 and L.eval("handler.m_pCmdValue.data.IsAll") is False, targets
assert L.eval("handler.m_pCmdValue.keys[2].ID") == DEFEND and value()[1] == 1, value()
defend_value(ITEM_CMD, POTION, RAIN_UID, [RAIN_UID], [(SKILL_CATEGORY, ITEM_CMD), (ITEM_CATEGORY, POTION)],
             parent=(SKILL_CATEGORY, ITEM_CMD))
assert L.eval('G.DeathLinkDefend(say, "skill")') == "decided"
assert (value()[1], L.eval("handler.m_pCmdValue.keys[1].ID"), L.eval("handler.m_pCmdValue.keys[2].Category"),
        L.eval("handler.m_pCmdValue.data.ParentActionKey.ID")) == (1, 1, SKILL_CATEGORY, 1), value()
print("ok  Defend, probe modes: a Potion and a Fira on all become Defend, keeping or replacing the keys")

# not there yet: no menu, or the menu's member alive; and no command decided yet
L.execute("menuUid = -1")
assert L.eval("G.DeathLinkDefend(say)") == "wait: no command menu"
L.execute(f"menuUid = {RAIN_UID}; dead[{RAIN_UID}] = false")
assert L.eval("G.DeathLinkDefend(say)").startswith("wait: the menu's member")
L.execute(f"dead[{RAIN_UID}] = true; handler.m_pCmdValue = nil")
assert L.eval("G.DeathLinkDefend(say)") == "no: no command decided in this game yet"

# on the field there is no battle, and no Execution
L.execute("onField = true; casts = {}")
assert G.BattleParty() is None
assert L.eval("G.DeathLinkKill()") == (False, "not in a battle") and len(L.eval("casts")) == 0
print("game.lua battle side: ok")
