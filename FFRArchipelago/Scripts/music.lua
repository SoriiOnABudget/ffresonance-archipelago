-- music.lua: the music shuffle for FFRArchipelago (IDEAS.md idea 9).
--
-- Setting, from the seed through the client (ap_in.txt); the last line counts:
--   cfg music <seed>      0: off. Any other number turns the shuffle on and seeds it.
--
-- The scheme: a per-track remap. Every track a pool uses is given another track of the same pool,
-- the same one wherever it plays, picked by the seed. Two pools: the maps' music (DT_MapData's rows,
-- row struct MAP_DATA) and the battles' music (DT_BattleGroup). A pool is one field: a map table
-- with two music fields (field and battle music, say) makes two pools. A track only ever moves
-- within its pool, so a town never gets a battle theme. Rows with no music (0, -1, None) are left
-- alone.
--
-- The game reads a map's row when the map loads, so a change shows from the next map on. The rows
-- are the game's tables, which the game can load again: the shuffle is checked again every few
-- seconds and written again where it is missing (CLAUDE.md, rows do not stay). With the seed's own
-- save only: any other save, or the title, gets the shipped values back.
--
-- Round 189 is the first: the field names are not known yet (no dump of the tables' music fields).
-- The mod finds them itself: any field of the row struct, one struct deep, whose name holds bgm,
-- music, sound, song, track or cue, and is a number, a name or a text. It logs what it finds once
-- per game start ("music probe:" lines), with the first rows of each table and the game's classes
-- and functions named for BGM, so one play-through's UE4SS.log says how the game picks its music.
--
-- main.lua gives the module (setup):
--   G              game.lua's table: G.MapDataTables, G.TableFamily, G.BATTLE_GROUP_TABLE, G.Int,
--                  G.ObjText, G.Show, G.DumpStruct, G.FindNames, G.CurrentMap
--   log(text)

local M = {}

M.seed = 0
M.PROBE_FIND_LINES = 150      -- lines of G.FindNames output logged per word
M.PROBE_ROWS = 2              -- rows of each table logged in full
M.MATCH = { "bgm", "music", "sound", "song", "track", "cue" }
M.KINDS = { IntProperty = "int", Int64Property = "int", UInt32Property = "int", ByteProperty = "int",
            EnumProperty = "int", NameProperty = "name", StrProperty = "text" }

local hooks = nil
local G = nil
local probed = false
local groups = nil            -- discovered: { { name = , fields = { { path = {..}, kind = , label = } } } }
local orig, wrote = {}, {}    -- row field key -> its shipped value, and the value last written
local remaps = {}             -- pool key -> { sig = , map = { [text] = value } }
local applied = false         -- the shuffle is in the tables (so going off must put them back)
local lastMap = nil
local lastDiscovery = nil   -- the last discovery's log lines
local mapTracks = {}          -- map id -> { label = { from, to } } from the last pass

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

local function RowStruct(dt)
    local s
    pcall(function() s = dt:GetRowStruct() end)
    if not s then pcall(function() s = dt.RowStruct end) end
    return s
end

-- The music fields of a row struct: { path = { "a", "b" }, kind = "int"|"name"|"text", label = "a.b" },
-- one struct deep. Fields named for music that cannot be written are logged.
function M.MusicFields(struct, say)
    local found = {}
    local function walk(s, prefix, depth)
        pcall(function()
            s:ForEachProperty(function(prop)
                local name = prop:GetFName():ToString()
                local kind = prop:GetClass():GetFName():ToString()
                local path = {}
                for i, p in ipairs(prefix) do path[i] = p end
                path[#path + 1] = name
                if kind == "StructProperty" and depth > 0 then
                    local child
                    pcall(function() child = prop:GetStruct() end)
                    if child then walk(child, path, depth - 1) end
                elseif NameMatches(name) then
                    local label = table.concat(path, ".")
                    if M.KINDS[kind] then
                        found[#found + 1] = { path = path, kind = M.KINDS[kind], label = label }
                    elseif say then
                        say(string.format("field %s is a %s, which the shuffle cannot write", label, kind))
                    end
                end
            end)
        end)
    end
    walk(struct, {}, 1)
    return found
end

-- The value of a field as text, or nil for no music.
function M.Read(row, field)
    local v = row
    for _, name in ipairs(field.path) do
        local ok, inner = pcall(function() return v[name] end)
        if not ok or inner == nil then return nil end
        v = inner
    end
    local text
    if field.kind == "int" then
        local n = G.Int(v)
        if n == nil and type(v) == "number" then n = v end
        text = n and tostring(math.floor(n)) or nil
    else
        text = G.ObjText(v)
    end
    return text
end

function M.Silent(field, text)
    if text == nil or text == "" then return true end
    if field.kind == "int" then return (tonumber(text) or 0) <= 0 end
    return text == "None"
end

function M.Write(row, field, text)
    local parent = row
    for i = 1, #field.path - 1 do parent = parent[field.path[i]] end
    local last = field.path[#field.path]
    if field.kind == "int" then
        parent[last] = tonumber(text)
    elseif field.kind == "name" then
        parent[last] = FName(text)
    else
        parent[last] = text
    end
end

local function Find(path)
    local ok, o = pcall(StaticFindObject, path)
    if ok and o and o:IsValid() then return o end
    return nil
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
        local fields, struct = {}, nil
        for _, dt in ipairs(tables) do
            struct = RowStruct(dt)
            if struct then break end
        end
        if struct then fields = M.MusicFields(struct, say) end
        local labels = {}
        for _, f in ipairs(fields) do labels[#labels + 1] = f.label .. " (" .. f.kind .. ")" end
        say(string.format("%s: %d tables, music fields: %s", name, #tables,
            #labels > 0 and table.concat(labels, ", ") or "none"))
        out[#out + 1] = { name = name, fields = fields, ready = #tables > 0 }
    end
    return out
end

-- ------------------------------------------------------------------------------- the probe

-- Once per game start with the shuffle on: what the game's tables and classes say about music.
function M.Probe()
    local function say(text) log("probe: " .. text) end
    for _, name in ipairs(GROUP_NAMES) do
        local tables = M.Tables(name)
        local dt = tables[1]
        if dt then
            local struct = RowStruct(dt)
            local full = "?"
            pcall(function() full = dt:GetFullName() end)
            say(string.format("%s table %s, row struct %s", name, full,
                struct and struct:GetFName():ToString() or "?"))
            local shown = 0
            pcall(function()
                dt:ForEachRow(function(rowName, row)
                    shown = shown + 1
                    if shown > M.PROBE_ROWS then return end
                    say("  row " .. G.ObjText(rowName))
                    if struct then G.DumpStruct(struct, row, "    ", 1, say) end
                end)
            end)
        else
            say(name .. ": no table loaded")
        end
    end
    -- Every loaded data table whose rows have a field named for music: the game's own track list
    -- is likely one of them.
    local ok, all = pcall(FindAllOf, "DataTable")
    local seen = {}
    for _, dt in ipairs(ok and all or {}) do
        pcall(function()
            if not G.Alive(dt) then return end
            local struct = RowStruct(dt)
            if not struct then return end
            local fields = M.MusicFields(struct)
            if #fields == 0 then return end
            local full = dt:GetFullName()
            if seen[full] then return end
            seen[full] = true
            local labels = {}
            for _, f in ipairs(fields) do labels[#labels + 1] = f.label end
            local samples, n = {}, 0
            dt:ForEachRow(function(rowName, row)
                n = n + 1
                if n > 3 then return end
                local vals = {}
                for _, f in ipairs(fields) do vals[#vals + 1] = f.label .. "=" .. tostring(M.Read(row, f)) end
                samples[#samples + 1] = G.ObjText(rowName) .. " {" .. table.concat(vals, ", ") .. "}"
            end)
            say(string.format("table %s (%s): %s; %s", full, struct:GetFName():ToString(),
                table.concat(labels, ", "), table.concat(samples, "; ")))
        end)
    end
    -- The classes, functions and fields named for music: where a hook on the play call could go.
    for _, word in ipairs({ "bgm", "music" }) do
        local lines = 0
        local okFind, n = pcall(G.FindNames, word, function(line)
            lines = lines + 1
            if lines <= M.PROBE_FIND_LINES then say("names " .. word .. ": " .. line) end
        end)
        say(string.format("names %s: %s matches%s", word, tostring(okFind and n or "failed"),
            lines > M.PROBE_FIND_LINES and (" (first " .. M.PROBE_FIND_LINES .. " logged)") or ""))
    end
end

-- -------------------------------------------------------------------------------- each tick

-- `on`: the seed's own save is loaded. Returns the rows written this pass.
function M.Tick(on)
    if not G then return 0 end
    local shuffle = on and M.seed ~= 0
    if M.seed ~= 0 and not probed then
        probed = true
        local okProbe, err = pcall(M.Probe)
        if not okProbe then log("probe failed: " .. tostring(err)) end
    end
    if not shuffle and not applied then return 0 end
    if groups == nil or not groups.ready then
        -- A table not loaded yet (the battle groups before a battle) is looked for again next pass;
        -- the same finding is logged once.
        local lines = {}
        local found = Discover(function(text) lines[#lines + 1] = text end)
        local said = table.concat(lines, "\n")
        if said ~= lastDiscovery then
            lastDiscovery = said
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
            -- Pass 1: the shipped value of every row's field (a value not ours is the game's).
            local values = {}
            for _, f in ipairs(g.fields) do values[f.label] = {} end
            for _, dt in ipairs(tables) do
                local path = "?"
                pcall(function() path = dt:GetFullName() end)
                pcall(function()
                    dt:ForEachRow(function(rowName, row)
                        local rkey = path .. "|" .. G.ObjText(rowName)
                        for _, f in ipairs(g.fields) do
                            local key = rkey .. "|" .. f.label
                            local now = M.Read(row, f)
                            if wrote[key] == nil or wrote[key] ~= now then orig[key] = now end
                            local o = orig[key]
                            if not M.Silent(f, o) then values[f.label][o] = true end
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
                            local key = rkey .. "|" .. f.label
                            local o = orig[key]
                            if o ~= nil then
                                local want = o
                                if shuffle and not M.Silent(f, o) then want = maps[f.label][o] or o end
                                local now = M.Read(row, f)
                                if now ~= want then
                                    local okW, err = pcall(M.Write, row, f, want)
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
                                    tracks[id][f.label] = { o, want }
                                end
                            end
                        end
                    end)
                end)
            end
        end
    end
    mapTracks = tracks
    applied = shuffle
    if changed > 0 then
        log(string.format("%s %d music fields", shuffle and "shuffled" or "put back", changed))
    end
    -- Each map the player comes to: what it plays now, for the test log.
    local okMap, map = pcall(G.CurrentMap)
    if okMap and map and map ~= lastMap then
        lastMap = map
        local t = mapTracks[map]
        if t then
            local parts = {}
            for label, pair in pairs(t) do
                parts[#parts + 1] = string.format("%s %s -> %s", label, tostring(pair[1]), tostring(pair[2]))
            end
            table.sort(parts)
            log(string.format("map %s: %s", tostring(map), table.concat(parts, ", ")))
        end
    end
    return changed
end

return M
