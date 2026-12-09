from dataclasses import dataclass

from Options import Choice, DefaultOnToggle, OptionGroup, OptionSet, PerGameCommonOptions, Range, Toggle, Visibility

from .data import BOSSES, CHESTS, CRYSTALS, FORGE, RADAR, SHINIES, SIDE_QUESTS, TABLET_SHINIES, SHOPS


class Goal(Choice):
    """
    What completes your seed.
    final_boss: win the last battle at the top of the Crystal Tower. The way up stays sealed until
    you have the party members, visions and Crystal Fragments that final_boss_characters,
    final_boss_visions and final_boss_fragments ask for.
    tablet_shards: receive the number of Tablet Shards set by tablet_shards_required. Only shards
    received from Archipelago count.
    """
    display_name = "Goal"
    option_tablet_shards = 0
    option_final_boss = 1
    alias_story_checkpoint = 1
    default = 1


FRAGMENT_BOSSES = len(BOSSES)   # every boss gives one (round 97)


class TabletShardsRequired(Range):
    """With the tablet_shards goal: how many of the 99 Tablet Shards you must receive."""
    display_name = "Tablet Shards Required"
    range_start = 1
    range_end = 99
    default = 50


class FinalBossCharacters(Range):
    """
    With the final_boss goal: how many party members you need before the way to the top of the
    Crystal Tower opens. Your starting party counts.
    """
    display_name = "Final Boss Characters"
    range_start = 0
    range_end = 8
    default = 6


class FinalBossVisions(Range):
    """With the final_boss goal: how many visions you need before the way to the top of the Crystal Tower opens."""
    display_name = "Final Boss Visions"
    range_start = 0
    range_end = 26
    default = 14


class FinalBossFragments(Range):
    """
    With the final_boss goal: how many Crystal Fragments you need before the way to the top of the
    Crystal Tower opens. Every story boss, cave master, optional boss and esper gives one when you
    beat it, and each Arena rank and Chamber of Arms fight turned on by options. A number above
    the fragments the seed has is lowered to that.
    """
    display_name = "Final Boss Fragments"
    range_start = 0
    range_end = FRAGMENT_BOSSES
    default = 34


class StartingContinent(Choice):
    """
    The continent you can land on at the start. Each other continent opens when you receive its
    Unlock item.
    """
    display_name = "Starting Continent"
    option_grandshelt = 0
    option_lanzelt = 1
    option_kolobos = 2
    option_dirnado = 3
    option_olderion = 4
    option_zoldaad = 5
    option_mysidia = 6
    option_gronoa = 7
    option_pharm = 8
    default = "random"


class StartingRoster(Range):
    """
    How many party members you start with, all at level 1. With shuffle_party_members on, the
    others are items you can find.
    """
    display_name = "Starting Roster"
    range_start = 1
    range_end = 4
    default = 2


class StartingCharacter(Choice):
    """A party member at the start. Only the first starting_roster of these four count."""
    option_rain = 1001
    option_lasswell = 1002
    option_fina = 1003
    option_lid = 1004
    option_nichol = 1005
    option_archwitch_fina = 1006
    option_jake = 1007
    option_sakura = 1008

    @classmethod
    def from_text(cls, text: str) -> "StartingCharacter":
        # So a yaml can say "Archwitch Fina" as well as "archwitch_fina".
        return super().from_text(text.strip().replace(" ", "_"))


class StartingCharacter1(StartingCharacter):
    """The first party member, who leads the party."""
    display_name = "Starting Character 1"
    default = "random"


class StartingCharacter2(StartingCharacter):
    """The second party member, if starting_roster is 2 or more. A repeat is swapped for someone else."""
    display_name = "Starting Character 2"
    default = "random"


class StartingCharacter3(StartingCharacter):
    """The third party member, if starting_roster is 3 or more. A repeat is swapped for someone else."""
    display_name = "Starting Character 3"
    default = "random"


class StartingCharacter4(StartingCharacter):
    """The fourth party member, if starting_roster is 4. A repeat is swapped for someone else."""
    display_name = "Starting Character 4"
    default = "random"


# The location options are always on for players; they stay settable for test seeds.
class IncludeShinies(DefaultOnToggle):
    """The shining spots on the world map are locations."""
    display_name = "Include Shinies"
    visibility = Visibility.none


class IncludeTabletShards(DefaultOnToggle):
    """The shinies that hold a Tablet Shard are locations, and the 99 shards are items."""
    display_name = "Include Tablet Shards"
    visibility = Visibility.none


class IncludeCrystals(DefaultOnToggle):
    """The crystals in the Sanctums of Light are locations."""
    display_name = "Include Crystals"
    visibility = Visibility.none


class IncludeBosses(DefaultOnToggle):
    """
    Boss fights are locations. Every story boss, cave master, optional boss and esper holds a
    shuffled item, and gives a Crystal Fragment too.
    """
    display_name = "Include Bosses"
    visibility = Visibility.none


class IncludeRadarTreasures(DefaultOnToggle):
    """
    The airship radar's 13 treasures, dug up at sea, are locations. Three Progressive Radars are
    items in their place: the first finds treasures 1 to 5, the second 6 to 9, the third 10 to 13.
    Each radar opens all of its treasures at once. They need the Airship.
    """
    display_name = "Include Radar Treasures"


class IncludeSideQuests(DefaultOnToggle):
    """
    The rewards of 28 quests from the game's quest log are locations: the character quests, the
    vision quests, the town quests and Mog Tag. A quest with a second reward (gil, an item or a
    vision) has a second location for it. A quest's own fetch items (Ruby Fragments, Viscus
    Vitae and the like) stay where they are, since the game tests the quest's progress, not them.
    On by default since v0.33.0.
    """
    display_name = "Include Side Quests"


class ArenaRanks(Range):
    """
    How many of the Colosseum's four Arena ranks are locations, from the first. Each rank's first
    clear holds an item and a Crystal Fragment, and each of its five battles' first-time rewards
    is a location too. The ranks are hard: rank 3 goes to level 70 and rank 4 ends with Omega at
    level 99 (scaled to your party when boss scaling is on).
    """
    display_name = "Arena Ranks"
    range_start = 0
    range_end = 4
    default = 2


class IncludeChamberOfArms(Toggle):
    """
    The Chamber of Arms' first awakenings are locations, each with a Crystal Fragment, for every
    pedestal whose base weapon a location holds. Each needs its base weapon, which becomes a
    progression item, and the awakened weapon goes into the pool. The Hammer and the Garment are
    radar treasures (include_radar_treasures), the Tome and the Cloak are merchant ship sales
    (include_merchant_ships), and the Greatsword and the Cuirass are Arena rewards (arena_ranks
    1 and 2). The fights are at level 50.
    """
    display_name = "Include Chamber of Arms"


class IncludeMerchantShips(Toggle):
    """
    The merchant ships' four one-time sales are locations: what you buy from each ship is an
    Archipelago item. They need the Airship, and cost 35,000 to 60,000 gil, which logic does not
    count. With the Chamber of Arms on, the Ancient Cloak and Tome they sell open two more
    pedestals.
    """
    display_name = "Include Merchant Ships"


class Shopsanity(Toggle):
    """
    Every slot of the shops you can reach in the open world is a location: about 430, in the towns,
    on the airship and at the Colosseum. A slot shows the Archipelago item it holds, at the price
    set by shop_price_min and shop_price_max, and its own item goes into the pool. Once bought it
    sells its own item again, unless restock_shop is off. Logic does not count gil. The Colosseum's slots need its Arena ranks cleared, as its
    Proofs of Victory open them, and a slot behind a rank past arena_ranks holds only filler.
    """
    display_name = "Shopsanity"


class ShopPriceMin(Range):
    """
    With shopsanity, each shop slot's price is picked at random between shop_price_min and
    shop_price_max (rounded to 10 gil). If the min is above the max, the two swap. The shops'
    own prices run from 100 to 250,000 gil, half of them under 2,200.
    """
    display_name = "Shop Price Min"
    range_start = 0
    range_end = 250000
    default = 500


class ShopPriceMax(Range):
    """
    With shopsanity, the most a shop slot can cost. See shop_price_min.
    """
    display_name = "Shop Price Max"
    range_start = 0
    range_end = 250000
    default = 7500


class RestockShop(DefaultOnToggle):
    """
    With shopsanity, a slot sells its own item again once its Archipelago item is bought. With this
    off, the slot is gone for good, and the shop's own items come only from the pool. Logic then
    counts shop gear (resistance rings and the like) only once you have received it.
    """
    display_name = "Restock Shop"


class IncludeAileensForge(Toggle):
    """
    Aileen's forge on the airship deck is eight locations: the first weapon you forge, the
    second, and so on. It opens after the quest Forger of Wills, and each weapon costs one
    Adamantite. Eight Adamantite go into the pool. You still get the weapon you choose.
    """
    display_name = "Include Aileen's Forge"


class HideQuestRewards(Toggle):
    """
    The Quests screen's Rewards show ??? for each quest location, in place of the item it holds.
    With this off, they name the item, coloured by its class. Only matters with
    include_side_quests on.
    """
    display_name = "Hide Quest Rewards"


class PriorityBosses(DefaultOnToggle):
    """
    The cave masters and the optional bosses (the two Dragon's Maw bosses and the Antlion) are
    priority locations: the generator puts items that someone needs on them first, so they are
    worth the fight. Sephiroth is left out, as he can be far too strong for the party.
    """
    display_name = "Priority Cave Masters"


class PriorityStoryBosses(DefaultOnToggle):
    """
    The story bosses are priority locations: the generator puts items that someone needs on them
    first.
    """
    display_name = "Priority Story Bosses"


class PriorityEspers(DefaultOnToggle):
    """
    The six esper fights (Ramuh, Titan, Ifrit, Shiva, Odin's Shadow and Bahamut) are priority
    locations: the generator puts items that someone needs on them first, so they are worth the
    fight.
    """
    display_name = "Priority Espers"


class ExcludedRegions(OptionSet):
    """
    Regions where you only find your own filler items, never anything another player needs. Use
    this for areas you do not want to play.
    """
    display_name = "Excluded Regions"
    valid_keys = sorted({loc["region"] for loc in CHESTS + SHINIES + CRYSTALS + TABLET_SHINIES + BOSSES + RADAR
                          + SIDE_QUESTS + FORGE + SHOPS})


class ShufflePartyMembers(DefaultOnToggle):
    """
    The party members you do not start with are items. One you receive joins at your party's
    average level. With this off, only your starting party plays.
    """
    display_name = "Shuffle Party Members"


class ShuffleVisions(DefaultOnToggle):
    """
    The 26 visions are items. With this off, you start with Tronn and Leah, and the rest stay at
    their Sanctums and locations in the world.
    """
    display_name = "Shuffle Visions"


class ShuffleKeyItems(DefaultOnToggle):
    """
    The key items are items: keys, key cards, quest items and Colosseum proofs. Some doors and
    chests need them.
    """
    display_name = "Shuffle Key Items"


class ShuffleSummons(DefaultOnToggle):
    """
    The nine esper summons (Siren, Ramuh, Titan, Ifrit, Shiva, Odin, Carbuncle, Leviathan and
    Bahamut) are items in the pool, and Carbuncle's quest (the Ruby Fragments) is a location. With
    this off, each summon comes from its esper fight or quest as in the game.
    """
    display_name = "Shuffle Summons"


class StartWithChocobo(DefaultOnToggle):
    """
    Your open world save has the Chocobo from the start. With this off, the Chocobo is an item
    you find.
    """
    display_name = "Start With Chocobo"


class StartingGil(Range):
    """
    The gil your new game starts with. The game's own new game has 1000.
    """
    display_name = "Starting Gil"
    range_start = 0
    range_end = 999999
    default = 5000


class StartWithAirship(Toggle):
    """
    You start in the airship. With this off, you start on foot on your starting continent, and the
    Airship is an item you find. Until then the ferry and two bridges are the only ways between
    continents, and Mysidia, Gronoa, Pharm and the Crystal Tower need the Airship.
    """
    display_name = "Start With Airship"


class ExtraMagicite(Range):
    """
    Magicite added to the pool beyond what the chests, shinies and bosses hold, split evenly
    between Magicite Shards, Magicite and Magicite Crysts. Each takes the place of a cheap
    consumable. A default seed holds about 37 of its own; awakening all 26 visions fully takes 78.
    """
    display_name = "Extra Magicite"
    range_start = 0
    range_end = 30
    default = 9


class EarlyHealingVision(DefaultOnToggle):
    """
    One vision that can cast Cure or Esuna from the start (Leah, Ayaka, Warrior of Light, Cecil,
    Tidus, Y'shtola or Lightning) is placed early in your own world. Only with shuffle_visions on.
    """
    display_name = "Early Healing Vision"


@dataclass
class FFResonanceOptions(PerGameCommonOptions):
    goal: Goal
    tablet_shards_required: TabletShardsRequired
    final_boss_characters: FinalBossCharacters
    final_boss_visions: FinalBossVisions
    final_boss_fragments: FinalBossFragments
    starting_continent: StartingContinent
    starting_roster: StartingRoster
    starting_character_1: StartingCharacter1
    starting_character_2: StartingCharacter2
    starting_character_3: StartingCharacter3
    starting_character_4: StartingCharacter4
    start_with_chocobo: StartWithChocobo
    start_with_airship: StartWithAirship
    starting_gil: StartingGil
    include_shinies: IncludeShinies
    include_crystals: IncludeCrystals
    include_tablet_shards: IncludeTabletShards
    include_bosses: IncludeBosses
    include_radar_treasures: IncludeRadarTreasures
    include_side_quests: IncludeSideQuests
    hide_quest_rewards: HideQuestRewards
    include_aileens_forge: IncludeAileensForge
    arena_ranks: ArenaRanks
    include_chamber_of_arms: IncludeChamberOfArms
    include_merchant_ships: IncludeMerchantShips
    shopsanity: Shopsanity
    shop_price_min: ShopPriceMin
    shop_price_max: ShopPriceMax
    restock_shop: RestockShop
    priority_bosses: PriorityBosses
    priority_story_bosses: PriorityStoryBosses
    priority_espers: PriorityEspers
    excluded_regions: ExcludedRegions
    shuffle_party_members: ShufflePartyMembers
    shuffle_visions: ShuffleVisions
    shuffle_key_items: ShuffleKeyItems
    shuffle_summons: ShuffleSummons
    extra_magicite: ExtraMagicite
    early_healing_vision: EarlyHealingVision


option_groups = [
    OptionGroup("Goal", [Goal, TabletShardsRequired, FinalBossCharacters, FinalBossVisions, FinalBossFragments]),
    OptionGroup("Start", [StartingContinent, StartingRoster, StartingCharacter1, StartingCharacter2,
                          StartingCharacter3, StartingCharacter4, StartWithChocobo,
                          StartWithAirship, StartingGil]),
    OptionGroup("Locations", [IncludeRadarTreasures, IncludeSideQuests, HideQuestRewards, IncludeAileensForge, ArenaRanks, IncludeChamberOfArms,
                              IncludeMerchantShips, PriorityBosses, PriorityStoryBosses, PriorityEspers,
                              ExcludedRegions]),
    OptionGroup("Sanities", [Shopsanity, ShopPriceMin, ShopPriceMax, RestockShop]),
    OptionGroup("Items", [ShufflePartyMembers, ShuffleVisions, ShuffleKeyItems, ShuffleSummons, ExtraMagicite, EarlyHealingVision]),
]
