"""Full dungeon spatial recipe. Centimetres; 400 cm floor grid; no encounter progression."""
ROOT='/Game/Dungeons/HallowedDepths'
MAP=ROOT+'/Maps/L_HallowedDepths_DungeonSkeleton'
CELL=400
ROOMS=[
 ('01_Entrance',0,0,1600,1600),
 ('02_CryptPassage',2800,0,2400,800),
 ('03_GuardHall',5600,0,2400,2400),
 ('04_SideTomb',5600,-4000,1600,1600),
 ('05_Treasure',9600,-4000,1600,1600),
 ('06_Prison',5600,4000,800,2400),
 ('07_RitualHall',10000,4000,3200,3200),
 ('08_Antechamber',13600,4000,1600,1600),
 ('09_BossCourt',17400,4200,3600,3600)]
CORRIDORS=[
 ('Main_Entrance',1200,0,800,800),('Main_Guard',4200,0,400,800),
 ('Main_Prison',5600,2000,800,1600),('Main_Ritual',7200,4000,2400,800),
 ('Main_Antechamber',12200,4000,1200,800),('Main_Boss',15000,4000,1200,800),
 ('Side_Tomb',5600,-2200,800,2000),('Side_Treasure',7600,-4000,2400,800),
 ('Side_ReturnNorth',9600,-2200,800,2000),('Side_ReturnWest',8400,-1600,2400,800),
 ('Side_ReturnJoin',7600,1400,800,5200),
 ('Shortcut_West',2800,4000,4800,800),('Shortcut_Corner',0,4000,800,800),
 ('Shortcut_South',0,2200,800,2800)]
PILLARS=[(4800,-800),(6400,-800),(4800,800),(6400,800),
 (8800,2800),(11200,2800),(8800,5200),(11200,5200),
 (16100,2900),(18700,2900),(16100,5500),(18700,5500)]
# Physical route includes side circuit, shortcut return, main route and Boss perimeter.
ROUTE=[(2800,0),(5600,0),(5600,-4000),(9600,-4000),(9600,-1600),(7600,-1600),
 (7600,4000),(5600,4000),(0,4000),(0,0),(5600,0),(5600,4000),
 (10000,4000),(13600,4000),(17400,4200),(18400,4200),(18400,5200),
 (16400,5200),(16400,3200),(18400,3200),(17400,4200)]
def cells():
    result=set()
    for _,x,y,sx,sy in ROOMS+CORRIDORS:
        assert all(v%CELL==0 for v in (x-sx//2,x+sx//2,y-sy//2,y+sy//2)),(_,x,y,sx,sy)
        result.update((i,j) for i in range((x-sx//2)//CELL,(x+sx//2)//CELL) for j in range((y-sy//2)//CELL,(y+sy//2)//CELL))
    return result
def runs(values):
    values=sorted(values)
    if not values:return
    start=last=values[0]
    for value in values[1:]:
        if value!=last+1:yield start,last+1;start=value
        last=value
    yield start,last+1
