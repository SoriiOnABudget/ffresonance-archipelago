# Ideas and to-investigate

A scratch pad for ideas that are not on the test plan yet. Each one lists what we already know, from logs, dumps and the installed mods, and what to find out.

The chapter-by-chapter progression (party, vehicles, gates, Visions, Espers) is in [docs/progression.md](docs/progression.md). The logic design built on it is in [docs/logic.md](docs/logic.md). Resolved and parked ideas (1–6, 11, 13–19, 21–24, 26, 27, 29, 31–40, 42–44, 48, 49, 51–59, 61, 63, 65, 68, plus boss fights and gil hints from 25) are archived in [docs/ideas_archive.md](docs/ideas_archive.md).

## 7. Enemy randomization

**Idea:** shuffle which enemies appear in each encounter, and maybe the bosses.

**Known so far:**
- Battles start from a table entry: FFRRandomizer's probe hooks `CPP_MapManager:Encount`, whose battle entry carries `battleGroupId`, `battleEventId` and `isEvent` (idea 3). FFRRandomizer already tells boss and event fights apart in the battle tables.
- FFRBestiary maps enemies to areas from the game data (`data.entries`, `mapArea`), so the encounter and enemy tables are readable.

**To find out:**
- Which data tables hold the encounter groups (the enemies in each `battleGroupId`) and the enemy stats.
- How to keep it fair: shuffle within a level band, or scale stats to the area.
- Story and event battles: scripted fights (Iron Giant, bosses) may expect a certain enemy and break if swapped. Start with normal encounters only.
- Whether FFRRandomizer already does some of this, and whether we should build on it or stay out of its way (idea 10).

## 8. Stat, weakness and resistance randomization

**Idea:** randomize enemy stats, elemental weaknesses and resistances, and maybe the party's growth.

**Known so far:**
- The save keeps per-enemy scan data (`unitList[n].analyzedElments{element}`), so elements are keyed per unit in the game data.
- `CPP_BFL_SaveDataUnit` has `GetBaseParameter`, `AddBaseParameter` and `IsAnayzedElement` (from `ffrap_functions`).

**To find out:**
- Which table rows hold enemy stats and element tables, and whether a row change applies at once or needs a map change. Chest rows applied at once (rounds 3 and 4), so data-table patching is a good first guess.
- The Libra / scan display: it should show the randomized weaknesses, or players learn wrong ones.

## 9. Music randomization

**Idea:** shuffle the music for each map and battle.

**Known so far:**
- The game's map data carries the BGM for each map (FFRSLib's notes on `MAP_DATA`: camera id, encounter group, battle stage, BGM, spawn points).
- The save keeps sound settings (`SaveData_Sound_BGMData`, `SaveData_Sound_SaveData`).

**To find out:**
- The BGM ids or cue names in `MAP_DATA` and the battle tables, and whether changing one changes what plays.
- Whether music can be swapped by table rows only, or needs a hook on the play call.

**From a tester (2026-11-26):** with cosmetics or music in the seed, a menu in game to roll them again or change them. The Archipelago page in the main menu (archived ideas 38 and 39) could hold it.

**Round 189 (a contributor, 2026-12-14; mod build 94b12489, apworld build 1c8c5700):** the `music_shuffle` option (off by default, group Cosmetics). The world rolls a seed into slot data (`music_seed`), the client writes `cfg music <seed>`, and `music.lua` remaps each track to another track of its own pool, the same one wherever it plays: map music among map music (`DT_MapData`, row struct `MAP_DATA`), battle music among battle music (`DT_BattleGroup`). Rows with no music are left alone. It writes the seed's save only, checks the tables again every 10 ticks (the game reloads them), and puts the shipped values back for any other save.
- The field names are still a guess. No usmap or dump was at hand, so the mod finds them itself: any number, name or text field (one struct deep) whose name holds bgm, music, sound, song, track or cue. It logs what it finds once per game start (`music: probe:` lines): the first two rows of each table, every loaded data table with such a field, and the classes, functions and fields named for bgm or music.
- If the music is not in these tables (a soft reference to a sound asset, say), the probe's names show where a hook on the play call could go instead.

**Round 189 result:** the music did not change; no field was found. The struct a table hands back reads as having no fields on UE4SS v4. The probe named the fields: `MAP_DATA.bgmList` (array of `_MAP_BGM_DATA`), `BATTLE_GROUP_DATA.bgmCueName`, `MAP_BGM_CONTROLLE_DATA.bgmId`, `CPP_MapManager.m_BGMId`, and `CPP_SoundManager.PlayBGM` and `GetCurrentPlayBGMId`.

**Round 190 (mod build f3a75b16):** the struct is taken by name from `/Script/mucha`, and arrays of structs are walked. Inside a music list, a name or text field (a cue name) or a number ending in id is music; flags and conditions are not. The mod logs what the sound manager plays each time it changes. If the tables are written but the music stays, the next step is a pre-hook on `CPP_SoundManager.PlayBGM`.

**Round 190 result:** it works. The music is `MAP_DATA.bgmList[].CueName` (text, with a `Condition` per entry, 56 tracks) and `BATTLE_GROUP_DATA.bgmCueName` (29 tracks). The contributor asked for new music each time an area is entered: going back and forth played the same track each time.

**Round 191 (mod build e2780985, apworld build 86efb454):** `music_shuffle` is a choice now: `off`, `per_track` (round 190's scheme) and `every_area` (a new roll each time an area is entered, from the seed and the count of areas entered). The tables are written only when something changed (round 190's 90 ms pass every 5 s was a stutter).
**Round 191 result:** passed. New music on each area entered, and no stutter (a new roll costs about 20 ms on arrival).
- To find out: whether the map pool should leave event cues (`BGM_PP_EVENT_*`) and battle cues found in map rows out, and whether battles should roll on each battle in every_area mode. The tester's in-game menu to roll again (above) would fit here too.

## 10. Conflicts with other mods

**Idea:** know where this mod can clash with others, say so to the player, and avoid the clashes we can.

**Known so far:**
- **FFRRandomizer** patches the same chest table (`CDT_MapGimmickTreasureBox`) that chest blanking changes. Every test plan says to keep it disabled.
- **Round 33: FFRRandomizer was on during a test** (the first round on the user's laptop, where it was still enabled), and it explained the enemy levels that made no sense.
  - It writes its whole plan again every 3 seconds (`CHECK_INTERVAL_MS = 3000`, through `LoopAsync`). Its 1.0.1 plan had 8405 changes: chests, shops, visions, enemies and bosses.
  - Its enemy shuffle gives a swapped-in enemy the replaced enemy's level, stats, EXP, gil, drops and steals (`ENEMY_SPOT_FIELDS`). Steel Bat fought in place of Nanochu (level 47), so Steel Bat's row read level 47, HP 4800. Metal Gigantuar fought in place of Thunder Gigas (level 45), so it showed level 45.
  - 1.5 seconds after our rescale changed 357 rows, it logged `Applied 2147 field changes`: our rescale was gone.
  - From one second after the save was linked to the seed, its count went 9, 693, 9, 693... every 3 seconds. That fits our chest blanks and its item shuffle writing the same chest rows in turn.
  - How to tell: `[FFRRandomizer]` lines in `UE4SS.log`, and `Mods/FFRRandomizer/Status.txt` with `state=applied`.
- **FFRBestiary** reads the same save state (slots, timestamps, visited maps). Nothing has gone wrong running it with this mod: it is a neighbour, not a known conflict. Its notes mention a start-up crash once, in its own code.
- **FFRSLib** adds entries to the System Menu data asset and hooks its view model. A title-menu entry (idea 6) works the same way on a different asset, so both should be able to live together. Two mods writing the same list at once could still clash.
- **ModSettings Lua mod (`Mods/ModSettings`, from FFR Modding Tools):** can crash the game 1 to 2 seconds after a map change when **Hint on map load** is enabled (round 77, `ac54844`). Happens with or without `FFRArchipelago`; the workaround is disabling Hint on map load or setting `ModSettings : 0` in `Mods/mods.txt`.
- **FFRS_QoL:** writes difficulty and encounter fields (`ExpRate`, `MoneyRate`, `MRPointRate`, `ap`, encounters). Mod 0.49.0's fast tick overrides its difficulty writes, and the README advises leaving its encounter rate at 1 and disabling its multiplier and encounter overrides.
- **FFR_MapMarkers and FFRBestiary:** one crash seen about 6 hours into a run after landing the airship with both active (v0.31.0 known issues / `docs/playtesting.md`); still being isolated.
- Any mod that edits the save while we skip the prologue, or that grants items, can confuse the per-save item count.

**To find out:**
- **A start-up check:** done for FFRRandomizer in mod 0.15.2. If `Mods/FFRRandomizer/enabled.txt` exists, or `mods.txt` has `FFRRandomizer : 1`, the mod logs a warning at start and shows it once when the first save loads. Other known clashes can go in the same place.
- **Shared tables:** patch them through one place. Offer a small shared helper, or agree on an order with the other mod authors.
- **A compatibility list** in the README: done (`README.md` now has a "Mod compatibility" section covering `FFRRandomizer`, `FFRS_QoL`, and `ModSettings`, kept updated as new clashes turn up).
- The other conflicts you have seen outside this project: which mods, and what happened.

## 12. The client inside the game

**Idea:** no separate client window. The player types the server, slot name and password in the game and connects from there.

**What is realistic:**
- **UE4SS Lua has no sockets.** The mod can read and write files, start programs and call the game's functions, but cannot open a websocket. That is why the client is a Python program and the two talk through files.
- **Option A, a UE4SS C++ mod.** UE4SS also loads C++ mods (DLLs). APCpp, the C++ Archipelago client library that several PC ports use, could be built into one and called from Lua. That is a real in-game client. The cost: a C++ build against the matching UE4SS version, websocket and TLS libraries, and more to fix when the game or UE4SS updates.
- **Option B, start the existing client from the game.** An in-game connect screen writes host, slot and password to a file. The mod then starts the Archipelago client without its window, using `os.execute` or the launcher with the component's arguments. The player never touches the client, but the Archipelago install is still needed. Generating seeds needs it anyway.
- **Recommendation:** B first, because it reuses the tested client and the file bridge. Then A, if the separate install is still a sticking point. With A the connect screen from B stays, and only what is behind it changes.

**To find out:**
- For B: whether the launcher can start our client with no window and connection arguments, and how to find the install folder (a setting in the mod's config).
- For A: whether APCpp builds against UE4SS's C++ template, and how big a release that makes.

## 20. Trap items, banked until the next battle

**Idea:** trap items that hit the party: "Bad Breath" (random status ailments), and stat downs such as Deprotect (defence down) and Deshell (magic defence down). Status ailments end with the battle. So a trap that arrives on a map or in a menu is banked by the mod and fires at the start of the next battle.

**Known so far:**
- **The statuses, from the game's enums (`eUnitStatusCondition`):** Poison 1, Blind 2, Sleep 3, Silence 4, Paralyzation 5, Confusion 6, Stoned 7, Charme 8, Stop 9, Berserk 10, Doom 11, Slow 12, and the stat downs AttackDown 15, DeffenceDown 16, IntelligenceDown 17, MindDown 18, BreakDmgDown 19, BreakDmgTakenUp 20. There are 87 in all, buffs too (Haste 33, Regene 30).
- **Bad Breath is in the game.** It is skill `くさいいき` in `DT_SkillData` ("Bad Breath"), plus "Super Bad Breath" (`ちょ～くさいいき`). Its effect is row 1376 of `DT_SkillEffectData`: an `AddEffect` with a 50% chance that lasts 3 actions. Its `ParamList` holds 1023, 1027, 1028 and 1029, which look like the ailment effect rows it picks from.
- **A battle start can be seen.** FFRSLib hooks `/Script/mucha.CPP_MapManager:Encount` for field encounters.

**The design:**
- The apworld gets trap items and a `trap_chance` option (filler replaced by traps).
- The mod queues a trap (a new item kind `trap`) and keeps the queue in its state file, so a restart keeps it. At the next battle, once the party's battle units exist, it applies each banked trap and says so in the feed ("Bad Breath! Poison, Blind").
- Traps never fire in a story battle with a fixed party, or in a boss battle, if that can be told apart (a setting).

**Probe results (round 30, `ffrap_find` in a battle):**
- **No call adds a status directly.** `ffrap_find AddStatus` found only the class `CPP_ContFxAddStatusCondRegist`.
- **The game adds statuses through continuous effects.** `CPP_ContFxAddRandStatusCondition` adds a random status (which is what Bad Breath does), and `CPP_ContFxCureStatusCondition` cures one. `CPP_ContEffect.GetStatusCondition` reads an effect's status.
- **Units read their statuses** through `CPP_UnitParameter`: `GetStatusConditionList`, `HasStatusCondition`, `GetStatusConditionEffect`. `CPP_VM_UnitParam` has the same for the UI.
- **Battle units can be found** through `CPP_BFL_Battle`: `GetBattleUnitByUnitId`, `GetBattleUnitListByRelation`, `GetBattleUnitParameterByUnitId` and others. `GetStatusConditionList` is there too.
- There is a debug call, `CPP_DBG_BFL_Battle.DBG_ShowStatusConditionResistances`. The debug battle menu (`DT_DebugMenu_BattleUnit`, 38 entries) may have a "give status" entry to copy.

**To find out (round 31):**
- The parameters of those calls: `ffrap_functions CPP_BFL_Battle CPP_UnitParameter CPP_ContFxAddRandStatusCondition` in a battle.
- How to start a continuous effect on a unit: through a skill (Bad Breath's effect 1376), or by making a `CPP_ContFxAddRandStatusCondition` and adding it to the unit.
- Whether a status set at the very start of a battle is cleared by the battle's own setup.

## 25. Making the run more than picking up checks

**The concern (round 49, 2026-11-09):** the game feels like exploration only: go to an area, get the chests, go to the next. Battles in between are mostly grinding. The user pictures something like FF4 Free Enterprise, where bosses are the real fun and your current setup is what makes each one a puzzle. The hard part is MRP, which needs battles. The likely answer is sliders: grind as much as you like, then turn encounters off until you want more (idea 18).

Boss fights as checks (all 72 bosses, including story bosses, cave masters, optional bosses, espers, Arena ranks and battles, and Chamber of Arms awakenings) are built and archived in [docs/ideas_archive.md](docs/ideas_archive.md) and documented in [docs/bosses.md](docs/bosses.md). Hints bought with gil were dropped on 2026-12-07.

**Still open:**
1. **Bosses pay for growth.** Enemy and boss scaling and MRP retention are in (v0.31.0); dedicated bonus boss EXP and MRP payouts remain open.
2. **Bosses in a shuffled order.** Level sync makes any order fair. What you hold when you meet a boss is the puzzle.
3. **Random objectives each seed.** Configurable static objectives (characters, visions, Crystal Fragments) are in (idea 24); random per-seed objective rolls remain open.
4. **Traps and DeathLink** for multiworld spice (ideas 20 and 41).
5. **Party slots as items.** Start with one or two slots and find the others, if the party limit can be changed.

## 28. Character abilities as checks

**Idea:** party member abilities (Fire, Provoke, etc.) are locked until found in the multiworld. When characters level up and would normal get one or more abilities on that level, instead we would send checks to the server.

**Deferred to the 1.1 line (was v0.35.0) (the user, 2026-11-30),** with 30 and 45, for want of a filler design. The 2026-12-10 survey below shows party skills need none: each level location brings its own skill item. Party skills, vanilla, are planned for 1.1 ([docs/roadmap.md](docs/roadmap.md)).

**The user, round 133:** when abilities are shuffled, Lid's six Mechabo skills (from the Mechabo quests' rows' `AbilitySettings`) go in the pool too.

**The user, 2026-12-10:** the feature Discord asks for most. Two settings:
- Vanilla: each skill's level is a location. Rain reaching level 3 sends the Tackle location, and Rain can use Tackle only once the Tackle item comes in.
- Chaos: skills are shuffled between characters before they go into the multiworld (Rain might get Rampant Elements, Sakura Ice Splitter).

Visions the same way, in two layers: awakening levels, and per-character skills (Lasswell taking Clive to MRP level 2 sends a "Clive, Lasswell, MRP 2" location).

**Feasibility survey (2026-12-10, off-line, from `dump/`):**

Party skills. Each `DT_UnitLevelParameter<name>` row has an `AddSkills` list. The 8 tables hold 127 skills. 17 are learned at level 1 (Limit Bursts and first spells): keep those as the starting kit. That leaves about 110 level locations, plus the 3 story skills (`G.STORY_ABILITIES`) and Lid's 6 Mechabo skills as items. Each location brings its own item, so the pool stays balanced and needs no new filler. Late levels: Archwitch Fina's last skill is at 61, Fina's at 59, Sakura's at 56. An option could cap them.

The mod already has both levers:
- `G.StoryLevelRows` writes level table rows (round 122). Clear the shuffled skills from them so the game never gives them.
- `G.GrantStoryAbilities` appends to a unit's `activeSkillIdList` (round 121). Use it when a skill item comes in.

Also remove, each tick, any shuffled skill a unit holds but has not received. That catches every other way the game gives skills, such as a member who joins at level 40.

The logic work:
- A level location needs the member plus the tier where that level is fair. The boss tiers already think in levels.
- Boss logic takes heal, revive and element capabilities from skills by level (`capabilities.tsv`). With shuffled skills it must count the skill items. Fina's Cure can land anywhere, so seeds may need a healing guarantee like `early_healing_vision`.

Chaos mode. `DT_SkillAsset` gives each skill a Level Sequence, and some are one member's by name (`レイン_LB`, `フィーナ_AB小_いのり` for Pray). Another member using one may play wrong or hang the battle. Generic spells are safe: Visions give Fire, Blizzard and Cure to anyone. Probe first: a test command that gives a unit another member's unique skill, then use it in battle. If unique skills fail, chaos shuffles only the generic spells and each member keeps their own.

Vision awakening. `DT_VisionAwakeningMasteryData` has 4 rows per Vision (levels 0 to 3; `masteryPoint` equals the level). Each row lists up to 8 active or passive skills: 505 in all over the 26 Visions. Awakening is per Vision and is bought with Magicite at the moogle. Levels 1 to 3 make 78 locations. One item per skill would be about 400 items for 78 locations, so use one item per awakening level ("Clive Awakening 2"). Gating means rewriting the table's rows, again each tick (rows come back on a table reload). To find out: in chaos mode, where a received Vision skill goes. In the Vision's row it works only while that Vision is equipped. In the unit's list it stays for good.

Per-character synchro (the "Clive, Lasswell, MRP 2" layer). Each `visionList` entry has `synchroPoints`, keyed by party member (`G.VISION_SYNCHRO_KEYS`). `DT_VisionSynchroMasteryData` has 10 levels per Vision (0 to 9). The usual thresholds are 10, 35, 95, 195, 395, 695 and 1195 points, and some Visions differ. Over the 26 Visions the levels give 130 stat bonuses, 92 passives, 38 actives and 26 Master Skills. All of it per member would be about 1,870 locations, most of them grinding. Scope it down: only the 26 Master Skill levels, or the first member to reach each level. To find out: whether a Master Skill stays on the member when the Vision is taken off.

**Decided with the user (2026-12-11), for the 1.1 line:**
- Limit Bursts are never shuffled, in either mode: each member keeps their own. Every other skill is shuffled, the level 1 spells too.
- A yaml option sets a level cutoff. A skill learned past it is not a location, and the member learns it as in the base game. The highest useful cutoff is the highest level any member learns a skill at (61), which shuffles them all.
- A yaml option picks one item per skill or progressive skills (each member's next skill in level order), as other Archipelago worlds do.
- With Limit Bursts out, chaos mode loses its biggest animation risk. Other member-named skills (Fina's Pray, `フィーナ_AB小_いのり`) still need the animation probe, or chaos leaves them with their member.

**Suggested order:**
1. Party skills, vanilla.
2. The animation probe, then chaos.
3. Vision awakening.
4. Synchro, once Master Skills are understood.

Step 1 needs none of the Vision answers and can ship alone.

## 30. Libra options

**Idea(s):** Users have expressed interest in a "Librasanity" option, which basically means there's a check in the multiworld for scanning each enemy. This would introduce a bunch of extra locations, which would need lots of filler to be populated (gil, consumables, magicite, etc.). To help this out, I would want to introduce some supporting stuff:
- start with all characters knowing Libra
- all characters can learn Libra, either naturally or via AP items

Along the same lines, I would also want an option for players to start with all enemies already scanned. If this option is enabled, it would need to disable Librasanity though, otherwise the player would send out hundreds of checks immediately - unless we could set it up where the game needed to "see" the enemy to trigger the check. That's probably more work, but probably doable. Eventually I think I would also want an Enemysanity option, very similar where you get a check for each time you defeat a unique enemy.

**Deferred to the 1.1 line (was v0.35.0) (the user, 2026-11-30),** with 28 and 45.

## 41. Deathlink

**Idea**: when the user's party falls in battle, send out a deathlink to the multiworld. Similarly, when a deathlink is received from the multiworld, the party falls.

**Look into**
* What happens if the player is not in a battle?
  * bank until next battle? Inflict death on all party members?
  * what happens if you enter a battle with all party members in death status?
* What happens if the player is in a cutscene or shopping?

**A contributor's pull request (2026-12-11, [wrjones104/ffresonance-archipelago#1](https://github.com/wrjones104/ffresonance-archipelago/pull/1)), merged into `main` in round 180 with its kill replaced (see round 180 below).** A `death_link` option and protocol 3 of the bridge (`cfg deathlink`, `death` lines, `ap_death_in.txt`). A wipe in a battle sends one. One received in a battle sets every party member's HP to 0, and the game ends the battle with its game over screen (Retry, Load, Return to Title). One received outside a battle is ignored. The game has no setter for battle HP that they found, so the PR scans `CPP_BtlUnitParameter` for ints equal to each member's HP and writes 0 at every match (three copies, `0x10C`, `0x434`, `0x5AC`). A lowered HP came back on the next action, so only 0 is used. Review points: the scan also matches max HP when everyone is at full HP; `G.BattleParty()` runs twice a tick in battle; it ignores the user's field design; it branched before 1.0.0.

**Off-line survey (2026-12-11):**
- The save keeps each member's field HP: `SaveData_UnitParameter.HitPoint`, a reflected int in `unitParameterList`, which the mod already writes at the new start (`game.lua`, the `HitPoint` 200 row). There is no KO field; a KO is HP 0. Rows with `IsRecover` (recovery points) refill it, so field HP carries from battle to battle.
- The exe has setters that are not debug calls: `SetPlayableUnitHitPoint`, `AddPlayableUnitHitPoint`, `SetSaveDataUnitHitPoint`, `GetSaveDataUnitHitPoint`, `SetGuestUnitHitPoint`. Likely on `CPP_BFL_Unit`, beside `SetPlayableUnitExperience` (`G.SetUnitLevel`). Signatures to take with `ffrap_functions CPP_BFL_Unit`.
- The debug battle calls are in the exe too: `DBG_ForceDeathInUnitDM`, `DBG_ForceRevivalInUnitDM`, `DBG_SetUnitHitPointSelectedInUnitDM`. They work on the unit selected in the debug menu, and a shipping build may have emptied them.
- **The game has a field game over.** Talk rows have `IsGameOver` (and `IsEndBattle`, `IsRecover`). `C02_CountDown_GameOver_02` (`DT_TalkEventData_Chapter02`, the Mobliz countdown failure) sets it, and the mod can play a row with `CPP_BFL_TalkEvent:PlayEvent`, as it does for Lazarov. A copy of that row with no scene of its own would be the game's own game over, on any map.
- The game over menu (`DT_Btl_Gameover_Command`) has Retry (`RestartBattle`), Load and Return to Title. `EGameoverFunctionType` also has `ContinueBattle` and `Continue`, not in the table.

**Ways to apply a received DeathLink outside a battle (to choose after the probe):**
1. The party falls on the field (the user's idea): each party member's field HP to 0, by `SetPlayableUnitHitPoint` or the save row. The player has to heal or reach a recovery point before the next fight. To find out: what the field menus show, whether the next battle starts with the party down and loses at once, and what Retry then restores.
2. A field game over: a mod row copied from `C02_CountDown_GameOver_02`. The game's own screen, but the autosave on each map change makes it cheap (the contributor found the same).
3. Bank it and lose the next battle, with the PR's battle path.

**Round 172's results (the user, mod build f386c208; full notes in the playtesting archive):**
- `CPP_BFL_Unit:SetPlayableUnitHitPoint(UnitId, hp)` sets a member's field HP. At 0 the member is dead in the menu: Potions do nothing, a Phoenix Down brings them back.
- A battle entered with the whole party at 0 goes straight to "The party has fallen..." (Retry, Load, Return to Title). Retry starts the same fight with the party still down; Load is the way out. One member at 0 starts the battle knocked out.
- In a battle the setter reaches the battle units (HP 0, dead), but the bars stay, the command menu goes, and the battle never ends: a soft lock. Never set HP in a battle this way.
- The debug calls (`CPP_DBG_BFL_Unit`) are empty in the release build.
- `C02_CountDown_GameOver_02` plays its whole Mobliz scene, then loads the last autosave. Not usable.

**Proposed design (dropped: round 172 found that a party put down on the field starts the next battle down, and Retry does too; round 180 holds a DeathLink for the next battle instead):** a received DeathLink kills the party on the field with `SetPlayableUnitHitPoint`, at once when not in a battle (field, town, menu, shop, scene: it is only data). One received in a battle waits until the battle is over, then applies, so there is no memory scan and no battle soft lock. The player revives with Phoenix Downs, a recovery point or an inn, or fast travels to one; walking into a battle first is a game over. A wipe sends one DeathLink only when the party went into the battle alive, so a battle lost to a DeathLink sends nothing back (the PR already does this). 

**Decided with the user (2026-12-11):** a DeathLink takes out every joined member, not only the battle party, so swapping in a reserve is no way out. And it must work in a battle too: holding it until the battle ends loses the most dramatic use of the feature. Next: a way to kill the party in a battle that runs the game's own defeat check, such as the Death status that Blaster gives.

**Off-line, for a death in a battle (2026-12-11):**
- `eUnitStatusCondition` has `InstantDeath` (13) and `Doom` (11). `DT_SkillEffectData` row 1357 is a certain instant death that ignores resistance (`InstantDeath`, ParamList 1, 1); 1046 is the plain one; 1071 is Doom, an `AutomaticSkill` effect with `statusCondition` Doom that ends after 3 actions. Skill 死亡演出 ("Death Animation") targets its own unit with effect 1369, `PlayDeathAnim`: likely what scripted scenes use.
- The exe has battle calls that may run the game's own path: `AddContEffect`, `AddContEffectRandom`, `CreateContEffect`, `AddEffect`, `AddStatusConditionRegist`, `DealDamage`, `DealRegistDamage`, `AppendDamage`, `ActivateSkill`, `OnExecuteUpdateDeadState` (perhaps the dead-state update the HP setter skipped), `HandleBeginGameOver` and `GameOver`. None is called from a dumped Blueprint, so their classes and arguments come from the game.
- Battles run their own events (`DT_BtlEventDataBundle`): a condition (`BattleBegin`, `DeadUnit`, `TurnNum`, `Break`, ...) plays talk rows mid-battle.

**Round 173 (mod build 80310583):** `bfind` found `CPP_BtlUnitAI.ActivateSkill(SkillId, Targets, doCalcOrder, isAddHead)` on each battle unit's AI, `CPP_BFL_Skill.CreateContEffect` (needs a whole effect row as a struct), `CPP_BtlDelEventUnit.OnExecuteUpdateDeadState(pValue)`, `CPP_BFL_Battle.IsUnitDead` and `EndBattle`, and `CPP_UI_BattleSubsystem.HandleBeginGameOver`. The damage and status names are not callable. So the way in is a skill: 501090 "Vanish" kills its own user (effect 1357, certain death that ignores resistance), 501620 is the same death on a target (Doom's countdown ends with it), 503140 "Execution" hits a group, and 500710 is Doom. None has a sequencer of its own.

**Round 174 (mod build 7d868546):** the game's own death skills work in a battle. From an enemy's AI at the head of the order, Execution (503140) and 501620 killed the party at once, with the skill's name shown (the user likes Execution). Doom (500710) "works fine". But a death while the player's command input is open leaves the input waiting on a dead member, and the battle soft-locks. A party member's own skill (Vanish from `aiN`) waits until that member acts. Doom works because its death comes inside an action. 

**Round 175 (no build):** Doom wipes the party and the battle ends in defeat. Execution on the enemy's own turn (`false false`, `true false`) still hands the next turn to a dead member: the battle does not count these deaths at all, whatever the timing. The task classes (`CPP_BtlTaskCommand`, `CPP_BtlTaskLose`, ...) have no functions Lua can call. `CPP_BtlTaskCommand` keeps `m_UnitDeadStateList` (`TMap<int32, bool>`, unit unique id to dead), fed most likely by `CPP_BtlDelEventUnit.OnExecuteUpdateDeadState`. Next (round 176, no build): `ffrap_bossfight watch` on the `CPP_BtlDelEvent*` classes for a normal death, a Doom wipe and an Execution wipe; Defend on a dead member's menu; and Vanish from each member's own AI on itself, which should die inside its own action like Doom.

**Round 176 (no build):** after each action the battle sends `CPP_BtlDelEventUnit.OnExecuteUpdateDeadState` (a `CPP_BtlUnitStateUpdateDeadDelVal`: `UniqueID` and a tag) for each unit. After an Execution wipe, picking Defend on the dead member's menu brings up "The party has fallen". Vanish from each member's own AI kills each member at once, but the battle still waits for one more command. Doom failed twice this time (Doom on a member already dead; Jake's count ran out and he lived), so Doom is out.

**Round 177 (mod build 6c308307):** `ffrap_dlprobe uids`, `deadwatch [off]` and `dead <uid,uid>`. The battle sends the dead state update (tag `Delegate.Battle.Unit.State.Update.Dead`) for every unit as it starts, then for the actor and each unit it hit after every action. Execution's deaths do send it, for both members, and the battle still asked dead Rain for a command. Sending it again ourselves did nothing. So the wipe check runs once a command is decided, not on the update. The `CPP_BtlTaskCommand` the probe finds is not the running one (its dead list stayed all false).

**Round 178 (mod build e27ee162):** `decidewatch` reads each decided command: Defend is skill 400010 with command -1 and the member as its only target (`keys [1:400010]`), Attack is the member's own skill (Rain 401010, Jake 406010), Skills are command 1 and Items command 7 with two keys. After an Execution wipe, the handler's `m_pCmdValue` held Rain's Defend, the very command to send for dead Rain. `decide` crashed the game writing a Lua table over `cmdDecideDataList` (UE4SS `push_arrayproperty`, an access violation).

**Round 179 (mod build 354c60ac):** it works. After Jake's Defend and an Execution wipe, `decide` wrote dead Rain's uid into the handler's `m_pCmdValue` in place and sent it, and "The party has fallen..." came up. So the in-battle DeathLink is: an enemy's Execution (503140, `ActivateSkill` with `true true`), then a Defend decided for the dead member whose menu is up. Open for the build: a battle with no decided command yet (no `m_pCmdValue`, or an old one), and a last command of another shape (Skills and Items carry two action keys, and UE4SS cannot resize the arrays). On the field, `SetPlayableUnitHitPoint(id, 0)` puts the party down, but the next battle's Retry starts it down again (round 172): Load is the only way out.

**Round 180 (mod build b5c6e8f6): the DeathLink build.** The PR's commit is merged under its author's name (option, client, bridge protocol 3, `deathlink.lua`'s files and wipe watch). Its memory scan is gone. A DeathLink received in a battle has the first living enemy cast Execution, then Defend is decided for the dead member whose menu comes up, written in place into the handler's `m_pCmdValue` (`G.DeathLinkKill`, `G.DeathLinkDefend`). One received off a battle is held and applies about 2 s into the next battle; the user's "every joined member" holds because the battle's loss is the game over. When no Defend can be sent (no command decided yet in this game, or a last command with two keys), the mod asks the player to pick any command. The user wants the Skill and Item case handled too, since it is likely the most common last command (2026-12-11), so the round also probes it: `ffrap_dlprobe defend keep` writes only the decide data into a two-key value (Defend by and on the member, no item), `defend skill` also makes it Defend under the Skills command (keys `[1:1, 1:400010]`), `values` lists the handler's values and every live one (older one-key values to reuse?), and `arrays` tests whether UE4SS can grow and empty the arrays of a value never sent (a Defend built from nothing would also cover a game with no command yet). `ffrap_functions` on the command menu and auto-battle classes (`CPP_BtlAutoCmdManager`, `CPP_UI_BtlCmdManager`, `CPP_BtlDelEventSystem`) is the fallback: the game has an auto-battle input (`IA_Battle_AutoBattle`), and the menu's decide runs in C++. A Retry is a new battle. Review fixes: the option class is `FFRDeathLink`, the unread `death_link_protocol` slot data and the client's 20 s echo window are gone (the mod never reports a battle a DeathLink lost, and a held one can apply minutes later), `Utils.async_start` for the DeathLink tag, one `FindAllOf` per tick for the battle's units, and the test's Windows path. Results: round 180 in `docs/playtesting_archive.md`. Field writes on a Skill or Item value (`keep` and `skill`) each ended the battle; the handler and its `m_pCmdValue` are new each battle, so a held DeathLink always found none (the user: "Execution yes, but then nothing happens"); and `arrays` showed that one element can be added to the value's arrays from a Lua table.

**Round 181 (mod build 29c80ef8): Defend after any command.** `G.DeathLinkDefend` rewrites a one-target Attack, Defend or Escape as Defend's own shape (as before), and a one-target Skill or Item as Defend under the Skills command (round 180's `skill`, which drops the item key). With no value in the battle, or any other shape (a Skill on all enemies, no action key), it makes a new `CPP_BtlCmdDecideDelegateVal` (outer: the handler), adds Defend's decide data, target and key, writes the game's tag, and sends it. The probe's `keep` and `skill` modes are gone; `ffrap_dlprobe defend` runs DeathLink's own step 2. Then, after the user talked it over with a contributor (2026-12-11): with Retry on the game over screen, a DeathLink cost only the battle's time. The game over menu is built from `DT_Btl_Gameover_Command` each time it opens, and an entry is enabled only when its row's `ItemId` is 0 or less or the player holds that item (`WBP_Btl_Gameover_Dialog.InitCommand`, from its bytecode). So while a DeathLink's battle lasts, Retry's row gets `ItemId` 99999 (no such item) and the game greys it out in place (`G.RetryLock`), a lease renewed each tick by `deathlink.lua` and given back by the main tick on the first tick without a renewal. The option's help, the yaml, the setup guide and the README say so (apworld build c8ad7e20, mod build c19079ed). Round 181's test log had no battle at all in a minute of walking after a new game (nothing in the build touches encounters; round 182 asks for `ffrap_encounters`), so neither the new value nor the greyed-out Retry has run in game yet.

**Round 182 (mod build 12c9a2ee, apworld build c422c9ff): three modes (the user, from testers' feedback).** `death_link_mode` (death by default, doom, hp_loss) and `death_link_hp_loss` (1 to 99, 30 by default), sent as `cfg deathlink_mode` and `cfg deathlink_hp`. Each mode is an enemy casting one of the game's skills, found in `DT_SkillData` and `DT_SkillEffectData` off-line: death is Execution (503140); doom is Doom (500710, one target in its row, cast with the whole party as targets; effect 1071 ends after the member's third action with 501620, certain death; Nullify Doom, passive 1115, blocks it); hp is Knockdown (571040, group damage as a share of max HP, `TargetMaxHPRatio`), with its row's `magnification` written to the seed's percent and its `accuracy` to 500 just before the cast. Graviga (220290) was passed over: it takes a share of current HP, and Reflect would bounce it. A Doom battle is the DeathLink's to its end (a wipe is not sent, Retry greyed out from the cast); a party that lives through Knockdown gets the battle back about 20 s after the cast. Off a battle all three wait for the next one: the field has max HP only in objects not probed yet (`CPP_MapUnitParameterStorage`, the unit view models), so an at-once HP loss on the field is left for later. The Retry lock became `G.DeathLinkLease`, which also puts Knockdown's row back. `ffrap_deathlink mode <death|doom|hp> [percent]` tries a mode without a new seed. To test: round 182 in `docs/playtesting.md` (whether one Doom cast dooms the whole party, and whether the battle reads Knockdown's row at the cast).

**Round 182 results and round 183 (mod build ed2ba987, apworld unchanged): Retry off, the HP pin.** In round 182 every death check passed (Defend after an Attack, a one-target Skill, a Skill on all, a Potion, and with no command yet). Doom works: one cast dooms the party, each member falls after three of their own turns, a win in time costs nothing, nothing cures it, and gear such as the Safety Bit prevents it. The battle reads Knockdown's row at the cast (30% and 90% hit as set), but the damage came back at each member's next turn unless it knocked them out, as the PR's memory writes did. Retry was greyed out but could still be picked: `WBP_Btl_Gameover_Dialog.PressCommand` never asks whether an entry is enabled, and switches on the row's `Type`. Round 183 gives Retry's row `Type` None (0), which has no branch, while the lease holds. For hp, each member still up after the hit gets that HP written as its field HP (`SetPlayableUnitHitPoint`, never 0), on the guess that the battle restores HP from there at the member's turn; the log says whether HP still rises after it. If it does, the next step is a probe of what the battle restores from (the contributor's three HP copies).

**Round 183 results and round 184 (mod build d420aa21): Retry done, the pin dropped.** Retry with `Type` None does nothing when picked: done. The field HP pin did not hold: both members' HP came back 3.6 s after the hit, in the same tick, and the battle's end wrote its own HP over the field HP. A Retry after the user's own loss even started at the pinned HP, so the pin is gone; the hit and the rise are still logged. The battle keeps the party's HP in a copy of its own, which `ActivateSkill(..., true, true)` does not change (death is a state, so Execution stays). Round 184 uses `ffrap_dlprobe call` (no build needed) to try Missile with the same flags, Knockdown with the other flag pairs, and a counter (`SetCounterSkillId`), to find a cast whose damage stays. If none does, hp_loss may have to be dropped or changed (a status in place of damage).

**Round 184 results and round 185 (mod build 9e4d18d6): no cast keeps its damage.** Missile and Knockdown with every `ActivateSkill` flag pair landed and came back; the counter never fired. A death or a status stays, damage doesn't. The battle does start from the field HP, so hp_loss could lower the field HP between battles (right away off a battle, after the battle when one arrives in it). Waiting on the user's call. Dirnado: threshold, ratio, the manager's encounter spot and the sensor read the same before and after the map change; only the box count differs (124 to 28). Round 185 reads the rate overwrite boxes and world map regions holding the player and the player's last arrival.

**Round 185 results and round 186 (mod build 530f407b): the enemy's own turn.** An enemy AI's turn runs its `ExecuteInner`, which calls `CPP_BtlUnitAI.SetSkill(id)` and `SetTargetRandom(id)` (the base AI Blueprint's bytecode). `ffrap_dlprobe swap <skill>` pre-hooks both native calls and rewrites the id once, on the next enemy's turn (party AIs are left alone), so the skill runs as that enemy's own action. Round 186 tests whether Knockdown's damage stays that way. If it does, the hp mode can use the swap in place of `ActivateSkill`, and maybe the other modes too. Dirnado: region, arrival and rate boxes read the same before and after the map change; the Olderion start has the same 124 boxes, so round 186 asks whether it has battles.

**Round 186 results and round 187 (mod build 49cb9d82): the hp mode on the enemy's turn.** With the swap, an Elemental cast Knockdown on its own turn and the damage stayed (about 20% each, still there a minute later); Missile swapped the same way. Round 187 builds the hp mode on it: the strike writes Knockdown's row and arms the swap, and the hit lands on the next enemy's turn. Until then the battle is still the player's (Retry kept, a wipe of their own is sent). A battle that ends, or a Retry, before any enemy acts passes the DeathLink on to the next battle. The lease disarms the swap with the row. Death and doom stay on `ActivateSkill`, as their effects stay. Dirnado: an Olderion start gets battles at once, so the missing battles are a Dirnado start's alone; its encounter table has no conditions.

**Round 187 results and round 188 (mod build d29bddc0): hp_loss works, and the skill says DeathLink.** Every hp check passed in round 187: the loss stays, a Retry or a won battle before an enemy acts passes it on, a wiping hit ends the battle with no Retry and nothing sent, and the next battle's enemies have their own skills. Once the second enemy cast it, not the first: a held DeathLink arms about 2 s into the battle, so an enemy acting before then goes first. Round 188 (the user): the battle's skill banner (`WBP_Btl_SkillMsg`) reads "DeathLink: <name>" for the DeathLink's skill in all three modes. A post hook on its Blueprint `SetMsgData` rewrites its `Text` when it matches the skill's name, read from `ST_SkillName` (`SkillName<id>`) through `KismetTextLibrary.TextFromStringTable`, once per strike. The Dirnado start moved to idea 72.

**Round 188 results: done.** The banner read DeathLink: Knockdown, Doom and Execution in round 188, and each mode ended as it should. DeathLink is feature-complete for 1.1. Left: the `ffrap_dlprobe` probes (rounds 172 to 186) can be trimmed before the release, and the PR #1 replies go out when main is pushed.

**The probe (built in round 172, mod 1.1.0 build f386c208, tested in round 172; `ffrap_dlprobe`, each step logged before it runs):** the `CPP_BFL_Unit` signatures; set one member's field HP, then all; open the menu; walk into a battle; play the copied game over row on the field. In a battle: whether `SetPlayableUnitHitPoint` or the save row reaches the battle unit, and whether a debug call does anything, as a way around the memory scan.

## 45. Quest second rewards, and stat bonuses as items

**From the user, 2026-11-19 (round 97).** A quest with two rewards gives both as Archipelago items, to make quests worth doing. Leave out the stat bonuses, unless they can be items too.

**Built (round 98, build 22b9afbc, v0.30.0 `0662c63`):** 17 quests give a second reward (8 gil, 2 an item, 7 a vision), and each is a location of its own, `quest2:<id>` (docs/side_quests.md, section 6).

**Round 106 (mod build 5f911663, shipped in v0.32.0 `c2e8b3a`):** the pop-up's two names touched (the user). The second now has 10 px of space above it.

**To find out (stat bonuses only; second rewards and pop-up spacing shipped):** what writes a character quest's stat bonus ("Attribute Bonus: Fina" in the Rewards list, an ID 0 entry). If it is a field of the reward row, a stat bonus could be an item the mod applies when it comes in. Not looked at yet. Deferred to v0.35.0 with 28 and 30 (the user, 2026-11-30).

## 46. Supporting custom vision mods

**Idea:** Many users have asked for the ability to use custom visions in the AP mod. I haven't looked into how custom visions are done in-game and what sorts of data tables they manipulate, so I don't know how feasible this is technically. We'd also need to think through how this could work functionally in the game. Without having dynamic custom locations, I'm not sure that we could support more than the base number of visions that FFRS has. I do think (and users have suggested) that we could possibly just take the user's full list of available visions (base + mods) and put them into the pool, either with amount caps (pool of 50 total visions gets truncated to 26 for the final available pool), or possibly sacrifice some filler for others. I lean towards truncating to 26, but open to exploring other options.

**Research:** I believe most custom visions are created with https://github.com/FFBE-JP-Translation/FFR-Vision-Studio, though I'm sure there are other methods. An example of a custom vision mod: https://www.nexusmods.com/finalfantasyresonance/mods/321
## 47. A PopTracker pack

**From the user and a tester, 2026-11-22.** [PopTracker](http://poptracker.github.io/) is a map-based tracker with Archipelago auto-tracking. Players like it for the overview a map gives. On the list, not a priority ([docs/roadmap.md](docs/roadmap.md), milestone 5).

**Known so far (PopTracker's PACKS.md and AUTOTRACKING.md):**
- A pack is a folder or zip: `manifest.json`, `scripts/init.lua`, JSON for items, locations, maps and layouts, and the images.
- Logic is rule strings in the locations' JSON: comma-separated codes are AND, array entries are OR, `item:3` is a count, `$func|arg` calls the pack's Lua, `@location/section` reuses another location's rule.
- Map pins are `map_locations` with x and y in the map image's pixels.
- Auto-tracking: the variant's `ap` flag, then `Archipelago:AddClearHandler` (gets slot data), `AddItemHandler` and `AddLocationHandler`. The pack maps Archipelago's ids to its own codes itself.
- Universal Tracker already rebuilds our logic from slot data (round 72), so players have a logic tracker today, without a map.

**To find out:**
- Map images: the world map, and one picture per town or dungeon, or one pin per place with its checks as sections.
- Pin positions: `data/game` has x and y for chests, shinies and radar treasures. A script can turn them into image pixels, as the location names (idea 34) use them.
- Generating the pack's locations and rules from `data.py` and the apworld's rules, so the pack does not drift from the logic. Boss rules (`boss_logic.py`) are the hard part: they count party, visions and Magicite, which suits `$func` rules.
- The options that change the location list (`include_side_quests` and the like), read from slot data in the clear handler.

**Order:** after idea 40, side quests on by default, and the last location renames, so the pack is not rebuilt each round. `data/location_names.tsv` names are all filled (the last three, the Research Center Ruins lab key card shinies, in round 133).

## 50. The field character follows the party leader

**From the user and a tester, 2026-11-22. The user had this idea before, but it was not written down.** On the field the player is always Rain. With `shuffle_party_members` the starting party can be anyone, so the field character could be the party's leader.

**Known so far (from [Change field Leader](https://www.nexusmods.com/finalfantasyresonance/mods/124) on Nexus, version 1.1, read 2026-11-22):**
- It is a UE4SS Lua mod (`ChangeLeader`), with a pak (`000_FFRS_AnimTiming_P`) that fixes diagonal walk animations. F6 or holding L3 changes the field character. It is based on YeOldeTreeStump's FinaLeader script.
- It changes the field look only. Rain comes back for cutscenes and story events it detects, and the chosen character returns after them and after map changes. It has a 2-second cooldown between changes.
- A "Party Members Only (Experimental)" version cycles only the current party and follows party changes. The page says this version may still crash now and then.
- Known gaps: some characters have no ladder climb animation, and some have diagonal movement glitches.
- **Its permissions:** use of its files, changes to them, forks, and changes made with generative AI all need the author's permission first. So we may not take its code. We can find the method ourselves with our own probes, or ask the author.

**Ways to do it:**
1. Compatibility only: test our mod with its Party Members Only version and list it in the README (idea 10). In an Archipelago seed that version already follows our party. Cheap.
2. Our own: the field character is the party's leader, and the swap happens on its own (no key). This needs our own probes: what the field pawn is made from, and how the game plays as Fina in her own story parts.

**To find out:**
- Whether their mod and ours conflict. Our mod checks the pawn's class (`BP_MapUnit_Player_Field_C` on the world map) before it trusts a world-map position (round 69). If the swap changes that class, the airship position and the gate crossings could break.
- Off-line, before a probe: the player pawn Blueprints and any data table that ties a unit to a field mesh and animation set (`dump_game structs` and `assets`).
- How cutscenes find Rain. A scene that looks for Rain's actor may break if the field pawn is someone else. Their mod puts Rain back for scenes, so this risk is real.

## 60. No achievements a seed gives for free

**Asked (the user, round 145, 2026-12-04):** the Steam achievement "Conscience Renewed" (clear all party member substories) unlocked on loading a seed's save. A player who has not earned it would be let down to have it given.

**Found off-line (round 146):**
- The trophy names are 1-based: `ST_TrophyName_011` is `Achievement0010`. Talk rows give some achievements directly (`AchievementData.AchievementId`, such as `Tutorial_Chocobo` for "Kweh!"); `DT_AchievementCondition` lists others' conditions (all party members, all espers, the cave masters).
- "Conscience Renewed" is checked as a talk scene ends, against `DA_TrophyCharaQuestComplete`: counters 1 to 8, 31 and 33 at 50 or 60. The mod writes none of them, and Twin Titleholders was still open, so the cause is not known.

**Built in round 146 (mod build e76bd4e0):** on a seed's save the asset's values are out of reach (`G.CharaTrophyHold`), and the counters are logged once a save. Round 154 (mod build e66d34aa) throttled the `DA_TrophyCharaQuestComplete` log spam, and took "Conscience Renewed" off the test list because the user's Steam account already has it.

**To find out:** whether other achievements come free in a seed (the chapter clears from skipping the story, "Those Who Defy Fate" from party members as items, the espers as items), and the logged counters from an account that does not have "Conscience Renewed" yet.

## 62. The jump rope minigame as locations

**Idea (the user, the scratchpad, 2026-12-06):** the jump rope minigame's rewards as Archipelago locations, behind their own option, off by default. Deferred to the 1.1 line (was v0.35.0) (the user, 2026-12-07).

**To find out:** where the minigame is, what it rewards and at which scores, and which flag or counter records each reward.

## 64. Two scaling strengths instead of three

**Idea (Lostii, a Discord tester, 2026-12-09):** "Maybe 3 difficulty levels is too much and we should reduce it to two?" The game's own difficulty (Casual, Normal, Expert) stacks on top of ours, so a player already has nine pairs.

**Built in round 159 (mod 0.64.6 build 24996ecd):** not this, but each strength moved up one, so Normal is round 158's Expert. Testing that first.

**Round 166:** the user and a tester say the scaling feels better on Normal; nobody has compared the three yet.

**Round 167 (the user):** the scaling "feels great all around now" on Normal. Still nobody has compared the three strengths.

**To find out:** whether testers can tell the three apart after round 159. Dropping one means a strength row of two choices (every radio button table in the game is in use, round 52), and saved settings of 2 must map to the new top.

## 66. The game slows to a crawl in a long session

**Finding (the user, round 161, 2026-12-09):** about 40 minutes into a session on mod build 44f95208, the game slowed until it was hard to play. It got bad in the Phantom Train battle and stayed slow after it.

**What is known (round 161):** the mod's ticks cost the same through the whole session. Two 100 ms loops (ours and FFR_MapMarkers') ran less often from the Phantom Train battle on: the frames got longer while our Lua work did not. Round 161 logs the Lua heap and each loop's time between runs in the perf summary (mod build d70aea69).

**Round 166 (the user):** not seen again in later sessions; the user takes it for a one-off. Open until a long session shows the heap flat.

**To find out:** whether the Lua heap grows over a session; whether a restart brings the speed back; whether it happens with `fastskip` off, or on v0.33.5 (round 159's scaling only); whether hooks that run outside the ticks cost more as the session goes on.

## 67. Bosses that open with a party-wide attack

**Finding (Lostii, a Discord tester, 2026-12-09, on round 159's scaling):** at party level 42 to 47 Behemoth opened with Flame Blast, twice in a row, and killed the whole party. In his third phase Meteor hit for 8000 against 2000 HP. Field enemies in the Crystal Tower hit for 1600 with a plain attack. The user: the Sworn Six open with party-wide attacks too.

**What is known (round 162):** the tester met Behemoth with two continents of shops, as tier B let him in. Round 162 moved him to tier C, so a seed now gives four continents' gear first. Scaled bosses stand a few levels over the party (`bossAt` 107% to 112%), so levelling up does not make one easier.

**Built in round 163 (mod build 7a86c925):** power tapers past counted level 30, enemies 1.5% a counted level (floor 50%) and bosses 1% (floor 60%), as HP has since round 158. Lostii's hard hitters in the Crystal Tower were the Chameleons.

**Round 166 (the user, level 48):** field enemies feel good, and bosses fight back but can be beaten; a tester agrees. Boss HP may still be high. Behemoth stayed out of logic until tier C (passed).

**Round 167 (the user, mod build 19c49d8c, apworld build 7a95ed67):** scaling passed: it "feels great all around now". But a tester on v0.33.6 met Behemoth in logic with every tier need and no Vision, and could not beat him, and others found him hard too. Behemoth is tier D at 52 now (five members, six continents, the Airship), and every tier from B asks for a Vision per party member (docs/boss_logic.md, section 1).

**Round 169 (the user):** Behemoth in tier D passed: a party with five members and five Visions can beat him when he comes into logic. The Vision pacing passed too.

**To find out:** whether boss HP past level 40 is still too high; whether the top of the scaling is too steep past party level 40 (field attack 115% on Normal since round 159); whether bosses whose first turn hits the whole party need a fire or other resist in logic, or a lower power.

## 69. The game's updates

**Finding (round 167, 2026-12-10):** the game's first update is a patch pak (`FFRS-Windows_0_P`, 606 files) and a new exe. Its notes: a 3D Resonance movie skip, the Colosseum's first-time rewards, calling the airship before the story gives it, typos. Off-line, against our November dump:
- No Blueprint the mod hooks changed, and every native class and function the mod calls is still in the exe.
- `data/game/` changes in three rows, none a location: the Colosseum's new shiny (uid 5, `{IsCompensationItem}`), and the Bow pedestal and Chloe's quest step in the Chamber of Arms, which test the Bow's awakening flags (903, 933) in place of the Artemis Bow.
- The Colosseum's shiny runs `BP_CompensationEntry`: native code (`CPP_BFL_Compensation::GetCompensationItemData`) lists the items owed from `CDT_Colosseum_RankBattle`, the Blueprint adds them to the bag, and `UpdateReceivedFlags` marks them. The mod writes the stand-in into that table's `FirstWinItemList` for the seed's ranks.
- The airship fix is in the exe only.
- Our usmap is the old exe's: the skill animation tables read empty, and `eDataTableType` gained a member.

**Round 168 (the user's test):** on a seed's save the shiny did not show until the third Arena battle was won, the one whose first-time reward is the Ancient Greatsword. Then it showed and gave the Greatsword a second time. So the game checks the Arena wins against the bag. **Built in round 168** (mod build `bcc239d2`, to test): on a seed's save the spot gets a condition that never holds (`{IsCompensationItem}&!{IsCompensationItem}`) and is hidden with no collision, every tick on map 2016 (`G.HideCompensationSpot`). Passed in round 169, and so did the airship call: it cannot be called before the Airship item.

**Round 168 (the new usmap):** with the new exe's usmap, `DT_CompensationColosseumData` reads 14 rows. The spot does not read `CDT_Colosseum_RankBattle`: each row is one Arena battle (`ColosseumArenaId`) with its own item and two event flags, `CompensationFlagIndex` and `ReceivedFlagIndex` (1500 to 1527). The items: Adamantite (rank 1 battle 2, rank 2 battles 2 and 3), Ancient Greatsword, Gaia Hammer, Ancient Cuirass, Reflect, Barrier and Protect Rings, and rank 4's Super Ribbon, Lorica Sancta, Lorica Apocalyptica, Dragon Seal and Omega Badge. So on a seed's save it would hand out real copies of Arena locations' items, three extra Adamantite (Aileen's forge counts them) and a second Gaia Hammer. Hiding the spot covers all of it. The mod and the apworld use none of these flags. The skill animation tables read again (430, 942 and 1355 rows), and `eDataTableType` reads right; `data/game/` is unchanged.

**After each update:** make a fresh usmap (press **Ctrl+Numpad 6** in game (UE4SS's built-in Keybinds mod), or click **Generate .usmap file** on the **Dumpers** tab of the UE4SS console. UE4SS v4 writes `FFRS\Binaries\Win64\ue4ss\FFRS-<version>+UE5-<UE4SS sha>.usmap`, and the dump tool takes the newest usmap by itself), dump the game again (`tools/dump_game`), run `python tools/gen_from_dump.py`, and diff `data/game/` and the dump against the last one. List the patch pak's files first: they are what changed.

## 70. Merchant ship 5 as a location

**What we know (round 135's survey, round 136's build):** `include_merchant_ships` makes ships 1 to 4 locations. Ship 5 (`GimEv_MerchantShip_05`, actor 207) sells a radar part, the High-Power Generator (27008), for 60,000 gil. Its flag is 949. It shows at story 8000, and only once the radar quest's counter (51) is at 23 or more, since it is a step of that quest (`quest_steps.tsv`). It was left out because of that radar step.

**To do:** make it a location with the radar treasures, as the Magi-tenna's gift is.

## 71. Gear shuffled or progressive

**Idea (the user, 2026-12-11):** as with skills (idea 28), a yaml option for gear: fully shuffled (today), or progressive, so a first chest cannot hold end-game gear. Progressive gear would come in tiers per slot or weapon type, each copy giving the next tier.

**To find out:** how to group the gear into lines (weapon types, armor slots) and order each line (`data/game/` item stats), what to do with unique gear outside any line (Ribbons, quest rewards, Chamber of Arms awakenings), and how the boss tiers' gear needs change when gear comes in order. Logic would need the Airship and whatever brings the radar counter to 23. Check that the ship still shows on a seed's save when the counter is reached through received radar items, and that the stand-in sale does not hold the radar quest back.

## 72. No battles on a Dirnado start until the map loads again

**Found (the user, rounds 182 to 187):** on a new game that starts at Dirnado, no random battles come on the world map, on foot or on a chocobo. A map change (into Dirnado and back) or saving and loading the save fixes it. Olderion starts get battles at once.

**Known:** the encounter boxes holding the player (3101, 3102), the region (4000), the walker's threshold and ratio, and the arrival data read the same before and after the fix. Boxes 3101 and 3102 and their table (`DT_04Dir_Wld_01_Encount`, no conditions) look like Olderion's. After a map change the map lists 28 encounter boxes and 0 rate boxes in place of 124 and 2. The mod moves the player from the new game's spot (17214, 20957, region 1000) to Dirnado (13190, 3210) with `K2_SetActorLocation`, as it does for Olderion.

**Decided (the user, 2026-12-14):** a known issue for now, with the workaround (save, then load). Fix it after the 1.1 feature work.

**To find out:** what a map load resets that a teleport within the world map does not, and why only Dirnado needs it. One fix to try: reload the map once after a Dirnado start, as a save and load does.
