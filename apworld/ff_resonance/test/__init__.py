from test.bases import WorldTestBase

# Most tests look at a small pool: chests only. A test of shinies, crystals, shards, bosses or side
# quests turns its own option on. Round 104: no extra Magicite, as so small a pool has little filler
# to give. Round 121: side quests are on by default, so they are turned off here.
CHESTS_ONLY = {"goal": "final_boss", "include_shinies": False, "include_crystals": False,
               "include_tablet_shards": False, "include_bosses": False, "include_radar_treasures": False,
               "include_side_quests": False, "shuffle_summons": False, "extra_magicite": 0,
               # Round 166 made the start random, on foot, with two Arena ranks; these tests keep
               # the fixed start they were written for.
               "starting_continent": "grandshelt", "starting_character_1": "rain",
               "starting_character_2": "lasswell", "starting_character_3": "fina",
               "starting_character_4": "lid", "start_with_airship": True, "arena_ranks": 0,
               "final_boss_visions": 12, "priority_story_bosses": False}


class FFResonanceTestBase(WorldTestBase):
    game = "Final Fantasy Resonance"

    def __init_subclass__(cls, real_defaults: bool = False, **kwargs) -> None:
        """A test class made with real_defaults=True runs with the options a player gets."""
        super().__init_subclass__(**kwargs)
        cls.options = {**({} if real_defaults else CHESTS_ONLY), **cls.__dict__.get("options", {})}
