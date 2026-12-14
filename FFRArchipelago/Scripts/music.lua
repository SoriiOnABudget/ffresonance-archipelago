-- music.lua: the music shuffle for FFRArchipelago (IDEAS.md idea 9).
--
-- Setting, from the seed through the client (ap_in.txt); the last line counts:
--   cfg music <seed>      0: off. Any other number turns the shuffle on and seeds it.
--
-- The scheme: a per-track remap. Every track a pool uses is given another track of the same pool,
-- the same one wherever it plays, picked by the seed. Two pools: the maps' music (DT_MapData's rows,
-- row struct MAP_DATA) and the battles' music (DT_BattleGroup, BATTLE_GROUP_DATA). A pool is one
-- field: a table with two music fields makes two pools. A track only ever moves within its pool,
-- so a town never gets a battle theme. Rows with no music (0, -1, None, empty) are left alone.
--
-- The game reads a map's row when the map loads, so a change shows from the next map on. The rows
-- are the game's tables, which the game can load again: the shuffle is checked again every few
-- seconds and written again where it is missing (CLAUDE.md, rows do not stay). With the seed's own
-- save only: any other save, or the title, gets the shipped values back.
--
-- Round 189's probe named the fields (the game's own names):
--   MAP_DATA.bgmList                 an array of _MAP_BGM_DATA (a map's music)
--   BATTLE_GROUP_DATA.bgmCueName     the battle's music, by cue name
--   CPP_SoundManager.PlayBGM, GetCurrentPlayBGMId, CPP_MapManager.m_BGMId
-- Round 189 asked the table for its row struct, and that struct's fields read as none on UE4SS v4:
-- nothing was found and the music stayed. Round 190 finds the struct by its name
-- (/Script/mucha.<name>, as game.lua finds the save structs) and walks arrays of structs too.
--
-- A field is shuffled when its name holds bgm, music, song, track or cue, or when it sits inside a
-- struct or array so named and is a name or text (a cue name), or a number whose name ends in id.
--
-- main.lua gives the module (setup):
--   G              game.lua's table: G.MapDataTables, G.TableFamily, G.BATTLE_GROUP_TABLE, G.Int,
--                  G.ObjText, G.Alive, G.FunctionLines, G.CurrentMap
--   log(text)

local M = {}

M.seed = 0
M.PROBE_ROWS = 3              -- rows of each table whose music is logged in full
M.MATCH = { "bgm", "music", "song", "track", "cue" }
M.KINDS = { IntProperty = "int", Int64Property = "int", UInt32Property = "int", ByteProperty = "int",
            EnumProperty = "int", NameProperty = "name", StrProperty = "text" }
-- Structs logged field by field in the probe, and classes whose BGM functions are logged.
M.PROBE_STRUCTS = { "_MAP_BGM_DATA", "MAP_BGM_CONTROLLE_DATA", "PLAY_BGM_PARAMETER", "SaveData_Sound_BGMData" }
M.PROBE_CLASSES = { "CPP_SoundManager", "CPP_BFL_Sound", "CPP_MapBgmControlle" }

local hooks = nil
local G = nil
local probed = false
local groups = nil            -- discovered: { { name = , fields = { { path = {segs}, kind = , label = } } } }
local orig, wrote = {}, {}    -- place key -> its shipped value, and the value last written
local remaps = {}             -- pool key -> { sig = , map = { [text] = text } }
local applied = false         -- the shuffle is in the tables (so going off must put them back)
local lastMap = nil
local lastDiscovery = nil     -- the last discovery's log lines
local lastPlaying = nil       -- the BGM the sound manager last said it plays

local function log(text)
    if hooks and hooks.log then pcall(hooks.log, "music: " .. text) end
end

function M.setup(h)
    hooks = h
    G = h and h.G
end

-- One `cfg` line. Returns true if the key was the music shuffle's.
function M.config(key, value)
    if key ~= "music" then return false end
    local seed = math.floor(tonumber(value) or 0)
    if seed ~= M.seed then log(seed ~= 0 and ("shuffle on, seed " .. seed) or "shuffle off") end
    M.seed = seed
    return true
end

-- A new session: its own cfg line follows, or the shuffle is off.
function M.reset()
    M.seed = 0
    remaps = {}
end

function M.status()
    if M.seed == 0 then return "Music shuffle off" end
    local n = 0
    for _, g in ipairs(groups or {}) do n = n + #g.fields end
    return string.format("Music shuffle on (seed %d), %d music fields found, %s", M.seed, n,
        applied and "in the tables" or "not written")
end

-- ------------------------------------------------------------------------------- the random order

-- Park-Miller, so a seed gives the same order on every machine (Lua's math.random does not).
function M.Rng(seed)
    local x = math.floor(seed) % 2147483647
    if x <= 0 then x = x + 2147483646 end
    return function(n)
        x = (x * 48271) % 2147483647
        return (x % n) + 1
    end
end

-- A pool's name as a number, so each pool shuffles in its own order.
function M.Hash(text)
    local h = 5381
    for i = 1, #text do h = (h * 33 + text:byte(i)) % 2147483647 end
    return h
end

-- The remap of one pool: each value to another value of the same set. `values` are texts.
function M.Remap(seed, pool, values)
    local sorted = {}
    for _, v in ipairs(values) do sorted[#sorted + 1] = v end
    table.sort(sorted, function(a, b)
        local na, nb = tonumber(a), tonumber(b)
        if na and nb then return na < nb end
        return a < b
    end)
    local shuffled = {}
    for i, v in ipairs(sorted) do shuffled[i] = v end
    local rnd = M.Rng((seed + M.Hash(pool)) % 2147483647)
    for i = #shuffled, 2, -1 do
        local j = rnd(i)
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    end
    local map = {}
    for i, v in ipairs(sorted) do map[v] = shuffled[i] end
    return map
end

-- -------------------------------------------------------------------------------- the tables

local function NameMatches(name)
    local low = name:lower()
    for _, w in ipairs(M.MATCH) do
        if low:find(w, 1, true) then return true end
    end
    return false
end

local function Find(path)
    local ok, o = pcall(StaticFindObject, path)
    if ok and o and o:IsValid() then return o end
    return nil
end

local function NameOf(obj)
    local name
    pcall(function() name = obj:GetFName():ToString() end)
    return name
end

-- A struct with its fields readable: the one of that name in /Script/mucha (round 190: the row
-- struct a table hands back read as having no fields on UE4SS v4).
function M.StructNamed(name)
    if not name then return nil end
    return Find("/Script/mucha." .. name)
end

function M.RowStruct(dt)
    local s, name
    pcall(function() s = dt.RowStruct end)
    name = s and NameOf(s)
    if not name then
        pcall(function() s = dt:GetRowStruct() end)
        name = s and NameOf(s)
    end
    return M.StructNamed(name) or s, name
end

local function Extend(path, seg)
    local out = {}
    for i, p in ipairs(path) do out[i] = p end
    out[#out + 1] = seg
    return out
end

local function Label(path)
    local parts = {}
    for _, seg in ipairs(path) do parts[#parts + 1] = seg.name .. (seg.array and "[]" or "") end
    return table.concat(parts, ".")
end

-- Whether a leaf field is music: by its own name, or a cue name or an id inside a music container.
function M.IsMusic(name, kind, inMusic)
    if not M.KINDS[kind] then return false end
    if NameMatches(name) then return true end
    if not inMusic then return false end
    local low = name:lower()
    if low:find("flag", 1, true) or low:find("cond", 1, true) then return false end
    return M.KINDS[kind] ~= "int" or low:sub(-2) == "id"
end

-- The music fields of a row struct: { path = { { name = , array = } ... }, kind = , label = },
-- two levels deep (structs and arrays of structs). Fields named for music that cannot be written
-- are logged.
function M.MusicFields(struct, say)
    local found = {}
    local function leaf(path, name, kind, inMusic)
        if M.IsMusic(name, kind, inMusic) then
            found[#found + 1] = { path = path, kind = M.KINDS[kind], label = Label(path) }
        elseif say and NameMatches(name) and kind ~= "BoolProperty" and kind ~= "FloatProperty" then
            say(string.format("field %s is a %s, which the shuffle cannot write", Label(path), kind))
        end
    end
    local function walk(s, prefix, depth, inMusic)
        pcall(function()
            s:ForEachProperty(function(prop)
                local name = NameOf(prop) or "?"
                local kind = "?"
                pcall(function() kind = prop:GetClass():GetFName():ToString() end)
                local music = inMusic or NameMatches(name)
                if kind == "StructProperty" then
                    local child
                    pcall(function() child = prop:GetStruct() end)
                    child = M.StructNamed(child and NameOf(child)) or child
                    if child and depth > 0 then walk(child, Extend(prefix, { name = name }), depth - 1, music) end
                elseif kind == "ArrayProperty" then
                    local inner, innerKind
                    pcall(function() inner = prop:GetInner() end)
                    pcall(function() innerKind = inner:GetClass():GetFName():ToString() end)
                    local path = Extend(prefix, { name = name, array = true })
                    if innerKind == "StructProperty" then
                        local child
                        pcall(function() child = inner:GetStruct() end)
                        child = M.StructNamed(child and NameOf(child)) or child
                        if child and depth > 0 then walk(child, path, depth - 1, music) end
                    elseif innerKind then
                        leaf(path, name, innerKind, inMusic)
                    end
                else
                    leaf(Extend(prefix, { name = name }), name, kind, inMusic)
                end
            end)
        end)
    end
    walk(struct, {}, 2, false)
    return found
end

-- Every place a field holds a value in one row: { key = "bgmList[1].cueName", parent = , index = }.
-- An array gives one place per element (1-based, as UE4SS's Lua counts).
function M.Slots(row, field)
    local out = {}
    local function walk(container, i, prefix)
        local seg = field.path[i]
        local ok, v = pcall(function() return container[seg.name] end)
        if not ok or v == nil then return end
        local last = i == #field.path
        if seg.array then
            local n = 0
            pcall(function() n = v:GetArrayNum() end)
            if n == 0 then pcall(function() n = #v end) end
            for j = 1, n do
                local key = prefix .. seg.name .. "[" .. j .. "]"
                if last then
                    out[#out + 1] = { key = key, parent = v, index = j }
                else
                    local okE, e = pcall(function() return v[j] end)
                    if okE and e ~= nil then walk(e, i + 1, key .. ".") end
                end
            end
        elseif last then
            out[#out + 1] = { key = prefix .. seg.name, parent = container, index = seg.name }
        else
            walk(v, i + 1, prefix .. seg.name .. ".")
        end
    end
    walk(row, 1, "")
    return out
end

-- The value of a place as text, or nil.
function M.Read(slot, field)
    local ok, v = pcall(function() return slot.parent[slot.index] end)
    if not ok or v == nil then return nil end
    if field.kind == "int" then
        local n = G.Int(v)
        if n == nil and type(v) == "number" then n = v end
        return n and tostring(math.floor(n)) or nil
    end
    return G.ObjText(v)
end

function M.Silent(field, text)
    if text == nil or text == "" then return true end
    if field.kind == "int" then return (tonumber(text) or 0) <= 0 end
    return text == "None"
end

function M.Write(slot, field, text)
    if field.kind == "int" then
        slot.parent[slot.index] = tonumber(text)
    elseif field.kind == "name" then
        slot.parent[slot.index] = FName(text)
    else
        slot.parent[slot.index] = text
    end
end

-- The tables of each pool group, as the game has them now.
function M.Tables(name)
    if name == "map" then return G.MapDataTables() end
    local root = Find(G.BATTLE_GROUP_TABLE)
    return root and G.TableFamily(root) or {}
end

local GROUP_NAMES = { "map", "battle" }

local function Discover(say)
    local out = {}
    for _, name in ipairs(GROUP_NAMES) do
        local tables = M.Tables(name)
        local fields, struct, sname = {}, nil, nil
        for _, dt in ipairs(tables) do
            struct, sname = M.RowStruct(dt)
            if struct then break end
        end
        if struct then fields = M.MusicFields(struct, say) end
        local labels = {}
        for _, f in ipairs(fields) do labels[#labels + 1] = f.label .. " (" .. f.kind .. ")" end
        say(string.format("%s: %d tables, row struct %s, music fields: %s", name, #tables, tostring(sname),
            #labels > 0 and table.concat(labels, ", ") or "none"))
        out[#out + 1] = { name = name, fields = fields, ready = #tables > 0 and #fields > 0 }
    end
    return out
end

-- ------------------------------------------------------------------------------- the probe

-- The music the sound manager says it plays now, as text, or nil.
function M.Playing()
    local ok, all = pcall(FindAllOf, "CPP_SoundManager")
    for _, sm in ipairs(ok and all or {}) do
        local full = ""
        pcall(function() full = sm:GetFullName() end)
        if G.Alive(sm) and not full:find("Default__", 1, true) then
            local okId, id = pcall(function() return sm:GetCurrentPlayBGMId() end)
            if okId and id ~= nil then
                local n = G.Int(id)
                return n and tostring(n) or G.ObjText(id)
            end
        end
    end
    return nil
end

-- Once per game start with the shuffle on: the music structs' fields and the sound classes' BGM
-- functions (for a hook on the play call, if the tables are not enough).
function M.Probe()
    local function say(text) log("probe: " .. text) end
    for _, name in ipairs(M.PROBE_STRUCTS) do
        local s = M.StructNamed(name)
        local fields = {}
        if s then
            pcall(function()
                s:ForEachProperty(function(p)
                    local kind = "?"
                    pcall(function() kind = p:GetClass():GetFName():ToString() end)
                    fields[#fields + 1] = kind .. " " .. (NameOf(p) or "?")
                end)
            end)
        end
        say(string.format("struct %s: %s", name, s and table.concat(fields, ", ") or "not found"))
    end
    for _, cname in ipairs(M.PROBE_CLASSES) do
        local cls = Find("/Script/mucha." .. cname)
        if cls then
            pcall(G.FunctionLines, cls, cname, function(line)
                if cname ~= "CPP_SoundManager" or line:lower():find("bgm", 1, true) then say("function " .. line) end
            end)
        else
            say("class " .. cname .. " not found")
        end
    end
    say("playing now: " .. tostring(M.Playing()))
end

-- The music of a few rows, for the log: every place of every field, with its value.
local function ShowRows(g, tables, say)
    local shown = 0
    for _, dt in ipairs(tables) do
        pcall(function()
            dt:ForEachRow(function(rowName, row)
                if shown >= M.PROBE_ROWS then return end
                local parts = {}
                for _, f in ipairs(g.fields) do
                    for _, slot in ipairs(M.Slots(row, f)) do
                        parts[#parts + 1] = slot.key .. "=" .. tostring(M.Read(slot, f))
                    end
                end
                if #parts > 0 then
                    shown = shown + 1
                    say(string.format("%s row %s (id %s): %s", g.name, G.ObjText(rowName), tostring(G.Int(row.ID)),
                        table.concat(parts, ", ")))
                end
            end)
        end)
        if shown >= M.PROBE_ROWS then break end
    end
end

-- -------------------------------------------------------------------------------- each tick

-- `on`: the seed's own save is loaded. Returns the places written this pass.
function M.Tick(on)
    if not G then return 0 end
    local shuffle = on and M.seed ~= 0
    if M.seed ~= 0 and not probed then
        probed = true
        local okProbe, err = pcall(M.Probe)
        if not okProbe then log("probe failed: " .. tostring(err)) end
    end
    if not shuffle and not applied then return 0 end
    local fresh = false
    if groups == nil or not groups.ready then
        -- A table not loaded yet (the battle groups before a battle) is looked for again next pass;
        -- the same finding is logged once.
        local lines = {}
        local found = Discover(function(text) lines[#lines + 1] = text end)
        local said = table.concat(lines, "\n")
        if said ~= lastDiscovery then
            lastDiscovery = said
            fresh = true
            for _, line in ipairs(lines) do log(line) end
        end
        local ready = true
        for _, g in ipairs(found) do ready = ready and g.ready end
        groups = found
        groups.ready = ready
    end
    local changed, tracks = 0, {}
    for _, g in ipairs(groups) do
        if #g.fields > 0 then
            local tables = M.Tables(g.name)
            if fresh and M.seed ~= 0 then ShowRows(g, tables, function(text) log("probe: " .. text) end) end
            -- Pass 1: the shipped value of every place (a value not ours is the game's).
            local values = {}
            for _, f in ipairs(g.fields) do values[f.label] = {} end
            for _, dt in ipairs(tables) do
                local path = "?"
                pcall(function() path = dt:GetFullName() end)
                pcall(function()
                    dt:ForEachRow(function(rowName, row)
                        local rkey = path .. "|" .. G.ObjText(rowName)
                        for _, f in ipairs(g.fields) do
                            for _, slot in ipairs(M.Slots(row, f)) do
                                local key = rkey .. "|" .. slot.key
                                local now = M.Read(slot, f)
                                if wrote[key] == nil or wrote[key] ~= now then orig[key] = now end
                                local o = orig[key]
                                if not M.Silent(f, o) then values[f.label][o] = true end
                            end
                        end
                    end)
                end)
            end
            -- The remap of each field's pool, kept while its set of tracks stays the same.
            local maps = {}
            for _, f in ipairs(g.fields) do
                local list = {}
                for v in pairs(values[f.label]) do list[#list + 1] = v end
                table.sort(list)
                local pool = g.name .. "." .. f.label
                local sig = M.seed .. ":" .. table.concat(list, ",")
                if not remaps[pool] or remaps[pool].sig ~= sig then
                    remaps[pool] = { sig = sig, map = M.Remap(M.seed, pool, list) }
                    if shuffle then log(string.format("%s: %d tracks shuffled", pool, #list)) end
                end
                maps[f.label] = remaps[pool].map
            end
            -- Pass 2: write the shuffle, or the shipped value back.
            for _, dt in ipairs(tables) do
                local path = "?"
                pcall(function() path = dt:GetFullName() end)
                pcall(function()
                    dt:ForEachRow(function(rowName, row)
                        local rkey = path .. "|" .. G.ObjText(rowName)
                        local id = g.name == "map" and G.Int(row.ID) or nil
                        for _, f in ipairs(g.fields) do
                            for _, slot in ipairs(M.Slots(row, f)) do
                                local key = rkey .. "|" .. slot.key
                                local o = orig[key]
                                if o ~= nil then
                                    local want = o
                                    if shuffle and not M.Silent(f, o) then want = maps[f.label][o] or o end
                                    local now = M.Read(slot, f)
                                    if now ~= want then
                                        local okW, err = pcall(M.Write, slot, f, want)
                                        if okW then
                                            changed = changed + 1
                                        elseif not wrote[key .. "!"] then
                                            wrote[key .. "!"] = true
                                            log("write failed, " .. key .. ": " .. tostring(err))
                                        end
                                    end
                                    wrote[key] = want
                                    if id then
                                        tracks[id] = tracks[id] or {}
                                        tracks[id][#tracks[id] + 1] = string.format("%s %s -> %s", slot.key,
                                            tostring(o), tostring(want))
                                    end
                                end
                            end
                        end
                    end)
                end)
            end
        end
    end
    applied = shuffle
    if changed > 0 then
        log(string.format("%s %d music values", shuffle and "shuffled" or "put back", changed))
    end
    -- Each map the player comes to: what its row says now, for the test log.
    local okMap, map = pcall(G.CurrentMap)
    if okMap and map and map ~= lastMap then
        lastMap = map
        if tracks[map] then log(string.format("map %s: %s", tostring(map), table.concat(tracks[map], ", "))) end
    end
    -- What the game plays, each time it changes: shows whether the shuffle reached the speakers.
    local okPlay, playing = pcall(M.Playing)
    if okPlay and playing ~= lastPlaying then
        lastPlaying = playing
        log(string.format("playing %s (map %s)", tostring(playing), tostring(okMap and map or "?")))
    end
    return changed
end

return M
