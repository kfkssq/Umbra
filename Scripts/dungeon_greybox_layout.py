"""Ashen Monastery stage-one authoring data. Coordinates and sizes are centimetres."""
ROOT = '/Game/Dungeons/AshenMonastery'
MAP = ROOT + '/Maps/L_AshenMonastery_Greybox'
TEMPLATE = '/Game/Enemies/DarkKnight/Maps/L_DarkKnightEncounter'
CELL = 100
# name, centre X/Y, width along X/Y. These are floor extents before 40 cm walls.
ROOMS = [
    ('01_Entrance', 0, 0, 1800, 1800),
    ('02_Tombs', 3000, 0, 2400, 1800),
    ('03_Courtyard', 6500, 800, 3000, 2800),
    ('04_SideChamber', 6500, 4400, 2200, 2000),
    ('05_Chapel', 10300, 800, 2800, 3000),
    ('06_Antechamber', 13600, 800, 1800, 2000),
    ('07_BossArena', 17500, 800, 4000, 4000),
]
CORRIDORS = [
    ('EntryPassage', 1350, 0, 900, 800),
    ('TombExit', 4600, 0, 800, 800),
    ('ChapelApproach', 8450, 800, 900, 900),
    ('SanctumPassage', 12200, 800, 1000, 900),
    ('BossApproach', 15000, 800, 1000, 1000),
    ('SideEntrance', 6500, 2800, 800, 1200),
    ('SideReturnEast', 8950, 4400, 2700, 800),
    ('SideReturnSouth', 10300, 3350, 800, 2100),
]
# Full-height blockers stay away from the route and main combat centres.
PILLARS = [(5750,-50), (7250,-50), (5750,1650), (7250,1650),
           (9550,-150), (11050,-150), (9550,1750), (11050,1750),
           (16000,-700), (19000,-700), (16000,2300), (19000,2300)]
ROUTE = [(0,0), (3000,0), (5300,0), (6500,800), (6500,4400),
         (10300,4400), (10300,800), (13600,800), (17500,800)]

def floor_cells():
    cells = set()
    for _, x, y, sx, sy in ROOMS + CORRIDORS:
        for ix in range((x-sx//2)//CELL, (x+sx//2)//CELL):
            for iy in range((y-sy//2)//CELL, (y+sy//2)//CELL):
                cells.add((ix,iy))
    return cells

def runs(values):
    values = sorted(values)
    if not values:
        return
    start = last = values[0]
    for value in values[1:]:
        if value != last+1:
            yield start, last+1
            start = value
        last = value
    yield start, last+1
