-- mastery_list.lua: the Mastery Bonuses list with Mastery Ranks shuffled (IDEAS.md idea 28, round 207).
--
-- WBP_VisionSynchroMasteryList lists a Vision's Mastery Rank rows in the equipment menu, at the moogle
-- and in the battle result. The game builds it from DT_VisionSynchroMasteryData: the Master Skill
-- first, then every filled slot by rank. awakening.GateRanks gives it a line for each thing to show:
--   rank 0, one line per shuffled rank: the received skill, or a stat of +0 for one not received
--   each shuffled rank: a stat of +0 in place of the skill, for the check
-- This module writes over the +0 lines. A check's line has the Archipelago logo and what its location
-- holds, and is lit once the rank is reached. A skill's line has its name and its item's rank, and is
-- lit once the item has arrived.
--
-- The list fills its rows, then calls SetSynchroLevel, which lights each row by its rank. It stays
-- hidden for two more frames and is shown from its event graph. A hook on a Blueprint function runs
-- after the body, so a hook on each draws the rows before they are seen, and again if the game lights
-- them anew. Nothing is kept between draws but the text each line shows, by its path.
--
-- A draw must never load an asset. UE4SS holds its Lua lock while a hook on a Blueprint function
-- runs, and the loading thread takes the same lock for each object it makes: the first build loaded
-- the lock icon from the hook, and the game hung with no crash. Prepare loads what a draw needs, on
-- main.lua's tick.
--
-- main.lua gives the module (setup):
--   G          game.lua's table: G.Alive, G.Int, G.PathOf, G.IconLine, G.LoadTexture, G.LoadObject,
--              G.LoadedObject, G.SkillName, G.inScriptHook
--   awakening  awakening.lua's table: ranks, KIND_OF, RankSkill, RanksReached, RankUsers
--   log(text), mark(step)   the log, and ap_trace.txt, which says where a crash was
--   info()     nil unless the save is the seed's and its ranks are shuffled, else { cutoff =, each =,
--              held = (held[unit][vision][rank]), deal = (RankSkill's), scout = function(key) -> { show, text, flags } or nil }
--   result()   called when a battle result's list is drawn: a rank was just reached
--   logo, star the paths of the Archipelago logo's and the blue star's PNG

local L = {}

L.CLASS = "/Game/UI/Vision/Common/Mastery/Synchro/WBP_VisionSynchroMasteryList.WBP_VisionSynchroMasteryList_C"
L.FUNCTIONS = { "SetSynchroLevel", "ExecuteUbergraph_WBP_VisionSynchroMasteryList" }
L.LOCK = "/Game/UI/Textures/Icon/menu/ICON_MenuIcon_Lock_ability.ICON_MenuIcon_Lock_ability"
L.LINE = "FFRAP_Rank"
L.LOOK = { spacing = 4, shadow = 0.5, offset = { X = 2, Y = 1 }, justify = 0 }
L.ICON = 32
L.LOCK_ZOOM = 2            -- the lock fills about a third of its texture (round 208)
L.FONT = 24                -- when the game's own size does not read
L.LONG = 44                -- characters that fit a row at the game's size; a longer name is drawn smaller
L.FITS = 14                -- rows that fit the window, which does not scroll
L.COLLAPSED, L.HIDDEN, L.SHOWN = 1, 2, 4
L.hooked = {}
L.lines = {}               -- our line's path -> what it shows
L.names = {}               -- a skill's kind and id -> its name in the game's language

local G, hooks = nil, nil
local lastSummary = nil

function L.setup(h)
    hooks = h
    G = h.G
end

-- Our line in a row's content, and the game's own widget there.
local function Contents(content)
    local line, own
    for i = 0, content:GetChildrenCount() - 1 do
        local child = content:GetChildAt(i)
        if child:GetFName():ToString():find(L.LINE, 1, true) == 1 then line = child else own = child end
    end
    return line, own
end

-- Takes our line out of a row, which the game can use again for another one.
local function ClearLine(row)
    local line, own = Contents(row.WBP_MasteryEntryBase.ContentSlot)
    if not line then return end
    L.lines[G.PathOf(line)] = nil
    line:RemoveFromParent()
    if own then own:SetVisibility(L.SHOWN) end
end

local function WriteLine(row, texture, text, span)
    local base = row.WBP_MasteryEntryBase
    local line, own = Contents(base.ContentSlot)
    local shows = texture.name .. " " .. text
    if line and L.lines[G.PathOf(line)] ~= shows then
        ClearLine(row)
        line = nil
    end
    if not line then
        local look = { fontFrom = row.Text_MasteryLevel, size = G.Int(row.Text_MasteryLevel.Font.Size) or 0 }
        if look.size <= 0 then look.size = L.FONT end
        if #text > L.LONG then look.size = math.floor(look.size * L.LONG / #text) end
        for k, v in pairs(L.LOOK) do look[k] = v end
        look.iconZoom = texture.zoom
        line = G.IconLine(base.WidgetTree, L.LINE, texture.get(), L.ICON, text, span, look)
        local slot = line and base.ContentSlot:AddChildToOverlay(line)
        if not (slot and slot:IsValid()) then error("no line for " .. text) end
        slot:SetHorizontalAlignment(1)
        slot:SetVerticalAlignment(2)
        L.lines[G.PathOf(line)] = shows
    end
    if own then own:SetVisibility(L.COLLAPSED) end
end

-- The Vision and the member a list is for. A list with no member (the moogle's) is for the one who
-- uses the Vision, if any does.
local function ListFor(list)
    local vision, unit
    pcall(function() vision = G.Int(list.CPP_VM_Vision.VisionId) end)
    pcall(function() unit = G.Int(list.CPP_VM_Vision.RankProgression.UnitId) end)
    if not unit or unit <= 0 then
        pcall(function() unit = G.Int(list.m_ResultVisionData.UnitId) end)
    end
    if unit and unit <= 0 then unit = nil end
    return vision, unit or (hooks.awakening.RankUsers() or {})[vision]
end

-- Textures are loaded for a draw only when a line is made: nothing is kept between ticks.
local function Textures(list)
    local function Once(name, load, zoom)
        local texture
        return { name = name, zoom = zoom, get = function()
            texture = texture or load()
            return texture
        end }
    end
    return {
        check = Once("check", function() return (G.LoadTexture(hooks.logo, list)) end),
        received = Once("received", function() return (G.LoadTexture(hooks.star, list)) end),
        locked = Once("locked", function() return G.LoadedObject(L.LOCK) end, L.LOCK_ZOOM),
    }
end

local function NameKey(own)
    return own.kind .. ":" .. own.skill
end

-- Loads the lock icon, which the game can free again, and reads the skills' names. Run on a tick,
-- never from a hook.
function L.Prepare()
    local A = hooks.awakening
    G.LoadObject(L.LOCK)
    local info = hooks.info()
    for vision, ranks in pairs(A.ranks) do
        for rank in pairs(ranks) do
            local own = A.RankSkill(info and info.deal, vision, rank)
            local key = NameKey(own)
            L.names[key] = L.names[key] or G.SkillName(own.skill, own.kind == A.KIND_OF.passive)
        end
    end
end

-- Draws the list's rows. Returns a line for the log, or nil when there is nothing to draw.
function L.Draw(list)
    local info = hooks.info()
    if not info then return nil end
    local A, KIND = hooks.awakening, hooks.awakening.KIND_OF
    local vision, unit = ListFor(list)
    local known = A.ranks[vision]
    if not known then return nil end
    local order = {}
    for rank in pairs(known) do
        if rank <= info.cutoff then order[#order + 1] = rank end
    end
    table.sort(order)
    local held = ((info.held[info.each and unit or 0] or {})[vision]) or {}
    local reached = {}
    for _, key in ipairs(A.RanksReached(info.cutoff, info.each, vision)) do reached[key] = true end
    local level = unit and G.Int(list.m_Level) or 0
    local textures = Textures(list)
    local rows, skills, checks, received, done = 0, 0, 0, 0, 0
    for i = 0, list:GetChildrenCount() - 1 do
        local row = list:GetChildAt(i)
        if G.Alive(row) and G.Alive(row.WBP_MasteryEntryBase) then
            rows = rows + 1
            local rank, detail = G.Int(row.MasteryLevel), row["Mastery Detail Data"]
            local kind, amount = G.Int(detail.parameterType), G.Int(detail.params[2])
            if kind ~= KIND.master and rank == 0 and order[skills + 1] then
                hooks.mark("mastery list: skill line")
                skills = skills + 1
                rank = order[skills]
                local own, mine = A.RankSkill(info.deal, vision, rank), held[rank] == true
                received = received + (mine and 1 or 0)
                row:SetIsMasteried(mine)
                if mine and kind ~= KIND.stat then
                    ClearLine(row)
                else
                    WriteLine(row, mine and textures.received or textures.locked,
                        L.names[NameKey(own)] or ("Mastery Rank " .. rank))
                    row.WBP_SkillEquipCost:SetVisibility(L.HIDDEN)
                end
                -- "MR 0" in the game's language, with the rank of the skill's item.
                local shown = row.Text_MasteryLevel:GetText():ToString():gsub("%d+", tostring(rank))
                row.Text_MasteryLevel:SetText(FText(shown))
            elseif kind == KIND.stat and amount == 0 then
                hooks.mark("mastery list: check line")
                checks = checks + 1
                local key = "rank:" .. vision .. ":" .. rank .. (info.each and ":" .. tostring(unit) or "")
                local lit = reached[key] or rank <= level
                local span = info.scout(key)
                done = done + (lit and 1 or 0)
                row:SetIsMasteried(lit)
                WriteLine(row, textures.check, span and span.show or "Archipelago check", span)
                row.WBP_SkillEquipCost:SetVisibility(L.HIDDEN)
            else
                ClearLine(row)
            end
        end
    end
    hooks.mark("mastery list: size")
    local menu, scale = list:GetPathMenu(), math.min(1, L.FITS / math.max(rows, 1))
    menu:SetRenderTransformPivot({ X = 0.5, Y = 0 })
    menu:SetRenderScale({ X = scale, Y = scale })
    local result
    pcall(function() result = G.Int(list.m_ResultVisionData.UnitId) end)
    if result and result > 0 then hooks.result() end
    return string.format("%d for %s: %d rows, %d of %d skills received, %d of %d checks reached",
        vision, tostring(unit), rows, received, skills, done, checks)
end

local function Report(line, seconds)
    if not line or line == lastSummary then return end
    lastSummary = line
    hooks.log(string.format("mastery list: %s (%.0f ms)", line, seconds * 1000))
end

-- Registers the hooks once each, loading the list's class. Returns the names registered now.
function L.Register()
    local made = {}
    for _, name in ipairs(L.FUNCTIONS) do
        if not L.hooked[name] and G.LoadObject(L.CLASS) then
            L.hooked[name] = pcall(RegisterHook, L.CLASS .. ":" .. name, function(self)
                hooks.mark("mastery list")
                local t0 = os.clock()
                G.inScriptHook = true
                local ok, line = pcall(function() return L.Draw(self:get()) end)
                G.inScriptHook = false
                Report(ok and line or not ok and "not drawn: " .. tostring(line) or nil, os.clock() - t0)
                hooks.mark("mastery list done")
            end)
            if L.hooked[name] then made[#made + 1] = name end
        end
    end
    return made
end

return L
