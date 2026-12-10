# Playtester guide

Thanks for helping test the Final Fantasy Resonance Archipelago randomizer. This is an early playtest of the open-world mode, so we are looking for broad feedback on how a full run feels, where logic or progression breaks down, and whether anything crashes.

## What to expect in this build

Selecting **New Game (Archipelago)** on the title screen skips the main story and drops you into an open-world start on your starting continent with your starting party. Continents are locked by airship landing restrictions, bridge blockers, and ferry routes until you receive their Unlock items.

This build needs the game as updated on 2026-12-10, the game's first patch. Steam installs it for you.

Locations in the pool include treasure chests, world-map shinies, Tablet Shard shinies, Sanctum crystals, story and cave bosses, airship radar treasures, and (on by default from v0.33.0) the rewards of 28 side quests from the quest log. Aileen's forge on the airship deck can be added with `include_aileens_forge`. Party members, visions, key items, the Chocobo, the Airship, and Progressive Radars can all be shuffled depending on your YAML options.

Two goals are supported:
- `final_boss`: collect the required party members, visions, and Crystal Fragments (dropped by story bosses) to open the top of the Crystal Tower and defeat the final boss.
- `tablet_shards`: receive the required number of Tablet Shards.

Universal Tracker is supported if you want to check what is currently in logic while playing.

Known work in progress:
- A few NPCs and pickup spots that hold key items or visions in the base game are not shuffled locations yet and still give their normal contents, so you may get a key item or vision you already received from the multiworld. A quest's own fetch items (Ruby Fragments and the like) also stay where they are.
- Espers (Ramuh, Titan, Ifrit, Shiva, Odin's Shadow, and Bahamut) are always boss locations alongside story bosses, cave masters, and optional bosses. The Gaia Hammer is in the pool and the Arena no longer gives it; keep the hammer in the bag for Titan's rock. Bahamut shows up on the airship once the other espers' fights and quests are done.
- By default (`shuffle_summons` on), all nine esper summons are items in the pool and Carbuncle's quest (the Ruby Fragments) is a location. With `shuffle_summons` off, each summon comes from beating its esper or finishing its quest as in the base game.
- A default yaml (round 166) starts you on foot on a random continent with two random party members, and the Airship is an item. The tower needs 14 visions, and story bosses are priority locations.
- `starting_gil` is the gil an Archipelago new game starts with (5,000 by default; the game's own is 1,000).
- `shopsanity` makes every open shop slot a location. Each slot's price is picked between `shop_price_min` and `shop_price_max` (500 to 5,000 gil by default). With `restock_shop` off, a bought slot never sells its own item again.
- The Arena's ranks can be locations with `arena_ranks`, up to eleven Chamber of Arms fights with `include_chamber_of_arms`, and the merchant ships' sales with `include_merchant_ships`. The first two Arena ranks are on by default (round 166); the other two options are off. A ship's sale still costs its gil.

## Installing a release

Download the `FFRArchipelago` mod zip and `ff_resonance.apworld` from the [latest GitHub release](https://github.com/wrjones104/ffresonance-archipelago/releases/latest).

1. Install a UE 5.6 build of [UE4SS](https://github.com/UE4SS-RE/RE-UE4SS/releases) into `...\FINAL FANTASY RESONANCE\FFRS\Binaries\Win64\` if you do not already have it (see the [README](../README.md#1-install-ue4ss) for details).
2. Extract the `FFRArchipelago` zip into `...\FINAL FANTASY RESONANCE\FFRS\Binaries\Win64\ue4ss\Mods\` so `enabled.txt`, `Scripts/`, and `Assets/` sit directly inside `Mods\FFRArchipelago\`.
3. If you are updating in the middle of a seed, replace `Scripts` and `Assets` only. Before a new seed you can delete `ap_in.txt`, `ap_out.txt`, and `ap_state.txt` from `Mods\FFRArchipelago\` (keep `seen.tsv` if present). From mod 0.60.0 a save records its seed and items, so it works on another PC without `/bind`.
4. Install `ff_resonance.apworld` by double-clicking it or copying it into your Archipelago `custom_worlds` folder, overwriting any previous version.

## Before you start

- Most other mods have not been tested alongside this mod; use other mods at your own risk.
- If you have it, make sure `FFRRandomizer` is disabled. If you use `FFRS_QoL` for map markers, leave its encounter rate at `1` and turn off its EXP, Gil, MRP, and encounter overrides so they do not conflict with `FFRArchipelago`.
- Known conflict: the `ModSettings` Lua mod (`Mods/ModSettings`) can crash the game a second or two after a map change. Turn off **Hint on map load** in its F10 panel, or set `ModSettings : 0` in `Mods/mods.txt`.
- Connect the **Final Fantasy Resonance Client** to the server before starting a new game, and start the run from **New Game (Archipelago)** on the title screen (not the regular **New Game**).
- You can change EXP, Gil, MRP, random encounters, encounter rate, and enemy and boss scaling at any time on the **Settings** tab of the **Archipelago** entry in the main menu. Enemies and bosses each have a switch and a strength (`Casual`, `Normal`, `Expert`), and both strengths stack with the game's own difficulty setting. **AP: Custom scaling** swaps the strengths for six sliders: level, HP and power for enemies and for bosses. **AP: Instant scene skip** (on by default) skips a scene on one press of the skip button (1, or the pad's View button) instead of a hold.
- Scaling is not a gate. With it on, enemies follow your party's level, so no area is out of reach; the **Seed** tab of the same page says whether it is on. What gates you is continent unlocks, key items, and bosses that logic wants you to be able to beat. Bosses also wait for your progress. Each boss has a tier: tier B needs 3 party members, 2 open continents and 3 Visions; tier C needs 4, 4 and 4; tier D needs 5, 6 and 5, and the Airship. Your starting party counts. A boss that acts twice a turn asks for one more party member and Vision, up to 5. Behemoth and the top of the Crystal Tower are tier D.

Feel free to play with whatever YAML settings look fun to you. Testing different combinations (`final_boss` vs. `tablet_shards`, starting with or without the Airship or Chocobo, different starting continents and party sizes, solo or multiworld) helps catch issues we have not hit yet.

## What to look out for and report

### 1. Enemy and boss scaling

Enemy levels and stats scale to your party level by default, with bosses scaling higher than regular encounters. We want to know how combat feels across the whole curve of a run:
- Which **AP: Enemy strength** and **AP: Boss strength** (or Custom slider values) and in-game difficulty did you use? The log's `scale:` and `battle: won` lines name them.
- From v0.31.0 the log has a `battle: won` line per battle, with the time off the field. Sending `UE4SS.log` helps us see how long fights take.
- How did fights feel early on (around levels 1 to 15 with a small party and limited gear), in the mid-game (around levels 20 to 35), and near the end?
- Did any specific boss or regular enemy feel unfair, overly spongy, or trivial for the point where logic expected you to fight it?
- From world 0.25.0, logic puts a boss in reach only when your party can hit its weakness and heal, and for some bosses get through their worst attack (cleanse a status, resist an element). A skill counts once a character would have learned it by the boss's own level. A Vision skill counts once you have the Magicite for that awakening: two of each tier up to it (from world 0.28.0; before, opened continents stood in for Magicite). Places behind a boss wait for that boss. Gear counts only when a shop you can reach sells it, never from a chest. If a boss was in logic and you could not beat it, tell us your party (members and levels), your Visions, your Magicite and your gear.
- From world 0.33.7 every boss from tier B needs a Vision for each party member its tier asks for, and Behemoth is tier D. With `shuffle_visions` on you start with no Visions, so the first tier B bosses wait for three. Did the early bosses come at a fair pace?
- Did turning scaling off or adjusting the multipliers behave as expected?

### 2. Crashes, freezes, and softlocks

Stability is a high priority. If the game crashes, freezes, or gets stuck in an unrecoverable state:
- Note what you were doing right before it happened (changing maps, entering or leaving battle, opening a menu, boarding or landing the airship, talking to an NPC) and roughly how long the game had been running.
- Check `%LOCALAPPDATA%\FFRS\Saved\Crashes\` for a crash folder matching the timestamp and send it along with your report.
- Send your `UE4SS.log` from `...\FINAL FANTASY RESONANCE\FFRS\Binaries\Win64\ue4ss\UE4SS.log` (or at least the `[FFRAP]` lines near the end).

### 3. Logic and reachability

Tell me anytime the randomizer's expectations do not match the actual game world:
- Was there any location that Universal Tracker or logic said was reachable, but you could not physically get to in game (for example, an area with no airship landing spot, a door or story blocker still closed, a missing key item requirement, or a boss trigger that would not start)?
- Did you reach any location or continent without the item that was supposed to gate it (for example, slipping past a bridge blocker, taking a ferry to a locked continent, or fast-traveling past a lock)?
- Did any check fail to send when you opened, picked up, or defeated it, or send by mistake before you touched it?
- When reporting a location issue, include the exact Archipelago location name (and the map or continent you were on).

### 4. The run as a whole

Let me know how the experience felt from setup to goal:
- Was anything in the installation, YAML setup, or client connection confusing?
- How did the HUD item feed, chest pop-ups, and the **Archipelago** page in the main menu (its **Seed** and **Settings** tabs) feel to use?
- How was the pacing? Did progression feel too slow, too fast, or bottlenecked anywhere?
- Did received items, party members, visions, vehicles, and continent unlocks work cleanly when they arrived?
- What worked well, and what felt rough or frustrating?

## Where to find logs

If you hit a bug, crash, or missed check, these files help me track it down:
- Game mod log: `...\FINAL FANTASY RESONANCE\FFRS\Binaries\Win64\ue4ss\UE4SS.log`
- Unreal crash reports: `%LOCALAPPDATA%\FFRS\Saved\Crashes\`
- Archipelago client log: inside your Archipelago installation's `logs\` folder

## Feedback template

You can copy and fill out whatever parts apply when posting your feedback:

```text
Version (mod / apworld):
Seed type (solo / multiworld) and goal:
Notable YAML options (start_with_airship, start_with_chocobo, starting_roster, etc.):
Game difficulty + AP scaling strength:

1. Scaling feel (early / mid / late / bosses):
2. Crashes or freezes (and what happened right before):
3. Logic or reachability issues (exact location names if any):
4. Checks, items, or gates that behaved strangely:
5. General experience (setup, UI, pacing, fun factor, friction points):

Attached logs (if any): UE4SS.log / crash folder / client log
```
