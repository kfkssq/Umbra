"""Umbra approved initial balance. Percentages here are display units, not GAS units.

Imported by UE authoring and offline verification; no runtime random rerolls.
"""
MAX_LEVEL = 30
MAX_SKILL_RANK = 5
SLOT_CATEGORIES = {
    'MainHand': [70, 0, 30], 'OffHand': [35, 40, 25],
    'Head': [15, 45, 40], 'Chest': [0, 80, 20],
    'Hands': [65, 15, 20], 'Legs': [10, 50, 40],
    'Relic': [50, 15, 35],
}
# Category order: Damage, Defense, Utility. Family/concrete weights default to 1.
FAMILIES = {
    'Primary': dict(category=2, unit='points', step=1, ranges=[(2,3),(4,5),(6,7),(8,9),(10,12),(18,18)]),
    'MaxHealth': dict(category=1, unit='points_scaled', step=1, ranges=[(12,18),(19,27),(28,38),(39,50),(51,64),(96,96)]),
    'Defense': dict(category=1, unit='points_scaled', step=1, ranges=[(6,10),(11,16),(17,23),(24,31),(32,40),(60,60)]),
    'Panel': dict(category=0, unit='percent', step=1, ranges=[(2,3),(4,5),(6,7),(8,9),(10,12),(18,18)]),
    'TypedDamage': dict(category=0, unit='percent', step=1, ranges=[(3,5),(6,8),(9,11),(12,15),(16,20),(30,30)]),
    'ConditionalDamage': dict(category=0, unit='percent', step=1, ranges=[(5,7),(8,11),(12,16),(17,21),(22,28),(42,42)]),
    'CriticalDamage': dict(category=0, unit='percent', step=1, ranges=[(6,9),(10,14),(15,19),(20,25),(26,32),(48,48)]),
    'CriticalChance': dict(category=0, unit='percentage_points', step=.1, ranges=[(.5,1),(1.1,1.5),(1.6,2),(2.1,2.5),(2.6,3),(4.5,4.5)]),
    'AttackSpeed': dict(category=0, unit='percent', step=1, ranges=[(1,2),(3,4),(5,6),(7,8),(9,10),(15,15)]),
    'Resistance': dict(category=1, unit='percentage_points', step=1, ranges=[(2,3),(4,5),(6,8),(9,11),(12,15),(22.5,22.5)]),
    'MoveSpeed': dict(category=2, unit='percent', step=1, ranges=[(1,2),(3,4),(5,6),(7,8),(9,10),(15,15)]),
    'CooldownReduction': dict(category=2, unit='percent', step=1, ranges=[(1,1),(2,2),(3,3),(4,4),(5,6),(9,9)]),
    'ResourceCostReduction': dict(category=2, unit='percent', step=1, ranges=[(2,2),(3,4),(5,6),(7,8),(9,10),(15,15)]),
}
TIER_WEIGHTS = [[55,32,11,2,0,0], [30,35,24,9,2,0], [12,28,32,21,7,0], [5,18,30,30,15,2]]
# Common / Magic / Rare / Legendary; probabilities conditional on equipment dropping.
RARITY_WEIGHTS = [[65,30,5,0], [35,43,20,2], [15,40,40,5], [5,25,58,12]]
AFFIX_COUNTS = [0,1,2,4]
ENEMIES = {
    'Normal': dict(guaranteed=0, extra_chance=.10, categories=[35,55,10], xp_multiplier=1),
    'Elite': dict(guaranteed=1, extra_chance=.20, categories=[35,50,15], xp_multiplier=5),
    'Boss': dict(guaranteed=2, extra_chance=0, categories=[30,45,25], xp_multiplier=20),
}
WEAPON_HAND_WEIGHTS = [70,30]
ARMOR_BASE = {'Head':20, 'Chest':45, 'Hands':12, 'Legs':23}
CAPS = dict(CooldownReduction=.35, ResourceCostReduction=.40, MoveSpeedBonus=.30, Resistance=.70)

def character_health(level):
    # Garen reference: HP 690, growth 98; LoL growth formula extended to Umbra's level 30.
    # https://wiki.leagueoflegends.com/en-us/Garen
    # https://wiki.leagueoflegends.com/en-us/Champion_statistic
    n = max(1, min(MAX_LEVEL, level)) - 1
    return 690 + 98 * n * (.7025 + .0175 * n)


def character_rows():
    levels = range(1, MAX_LEVEL + 1)
    return {
        'ExperienceNext': {l:(10+2*l)*(8+2*l) for l in levels},
        'MaxHealth': {l:character_health(l) for l in levels},
        'MaxResource': {l:100 for l in levels},
        'PrimaryPointsAward': {l:0 if l==1 else 3 for l in levels},
        'SkillPointsAward': {l:1 for l in levels},
        **{p:{l:10 for l in levels} for p in ('Strength','Dexterity','Intelligence','Faith')},
    }

def enemy_rows():
    return {'Experience':{l:10+2*l for l in range(1, MAX_LEVEL+1)}}

def item_scale(level):
    return .30 + .035 * max(1, min(MAX_LEVEL, level))

def weapon_damage(level):
    # Unreal round-to-nearest, half upward (Python round uses bankers' rounding).
    import math
    return math.floor(55+6.75*max(1,min(MAX_LEVEL,level))+.5)

def skill_rows():
    # User's named-skill mapping supersedes the six illustrative prototypes.
    values = {
        'BreachSlash.Base': (30,6), 'BreachSlash.AD': (1.40,.05),
        'SwordStorm.Base': (60,12), 'SwordStorm.AD': (3.00,.10),
        'LeapSlam.Base': (55,10), 'LeapSlam.AD': (1.85,.07),
        'StoneRecovery.Base': (40,8), 'StoneRecovery.AD': (1.20,.04),
        'StoneRecovery.LavaBase': (60,12), 'StoneRecovery.LavaAP': (1.80,.07),
        'Guard.Base': (50,10), 'Guard.AP': (.60,.03),
    }
    return {name:{r:base+increment*(r-1) for r in range(1,6)} for name,(base,increment) in values.items()}
