-- cards.lua: which Archipelago game each save slot holds, for a line on the Load and Save
-- screens' slot cards (IDEAS.md idea 11, round 128). A record is kept with the save's timestamp,
-- so a slot saved over by another game, with the mod or without it, shows no line.
--
--   ap_saves.txt   one line per slot: slot <tab> save ticks <tab> session <tab> server <tab> player
--                  session is the client's seed:team:slot; server and player may be empty (a
--                  client older than round 128 did not send them).

local C = { path = nil, slots = {} }

function C.load(path)
    C.path, C.slots = path, {}
    local f = io.open(path, "r")
    if not f then return end
    for line in f:lines() do
        local slot, ticks, session, server, player = line:match("^(%d+)\t(%d+)\t([^\t]*)\t([^\t]*)\t([^\t\r]*)")
        if slot then C.slots[tonumber(slot)] = { ticks = ticks, session = session, server = server, player = player } end
    end
    f:close()
end

local function write()
    if not C.path then return end
    local f = io.open(C.path, "w")
    if not f then return end
    local slots = {}
    for slot in pairs(C.slots) do slots[#slots + 1] = slot end
    table.sort(slots)
    for _, slot in ipairs(slots) do
        local r = C.slots[slot]
        f:write(table.concat({ slot, r.ticks, r.session, r.server, r.player }, "\t"), "\n")
    end
    f:close()
end

-- The save in `slot` (timestamp `ticks`) holds this session's game. A server or player not given
-- keeps the slot's old one when the session is the same. Returns true when the record changed.
function C.set(slot, ticks, session, server, player)
    local old = C.slots[slot]
    local same = old and old.session == session
    local r = { ticks = tostring(ticks), session = session or "",
                server = server or (same and old.server) or "", player = player or (same and old.player) or "" }
    if old and old.ticks == r.ticks and old.session == r.session and old.server == r.server and old.player == r.player then
        return false
    end
    C.slots[slot] = r
    write()
    return true
end

-- The save in `slot` is another game's. Returns true when there was a record.
function C.clear(slot)
    if not C.slots[slot] then return false end
    C.slots[slot] = nil
    write()
    return true
end

-- The card's line for the save with the timestamp `ticks`, or nil. Round 128 in game: a card
-- knows its save's timestamp, which is all a record needs to match.
function C.line(ticks)
    local r
    for _, rec in pairs(C.slots) do
        if rec.ticks == tostring(ticks) then r = rec end
    end
    if not r then return nil end
    if r.player ~= "" and r.server ~= "" then return "Archipelago: " .. r.player .. " on " .. r.server end
    if r.player ~= "" then return "Archipelago: " .. r.player end
    return "Archipelago"
end

return C
