"""Five isolated assembly samples. Coordinates in centimetres; intact 400 cm wall bays."""
MAP='/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_ModularSamples'
SAMPLES=[
 dict(id='01_Straight',name='Straight crypt corridor',rects=[(6000,0,2400,800)],ports=[('X',4800,0),('X',7200,0)],spawn=(5400,0),view=(6200,0),walk=[(6600,0)],camera=1300),
 dict(id='02_Corner',name='L corner',rects=[(12000,0,2400,800),(12800,800,800,1600)],ports=[('X',10800,0),('Y',1600,12800)],spawn=(11400,0),view=(12600,200),walk=[(12800,0),(12800,1200)],camera=1500),
 dict(id='03_Cross',name='Four-way junction',rects=[(18000,0,2400,800),(18000,0,800,2400)],ports=[('X',16800,0),('X',19200,0),('Y',-1200,18000),('Y',1200,18000)],spawn=(17400,0),view=(18000,0),walk=[(18600,0),(18000,0),(18000,800),(18000,-800)],camera=1700),
 dict(id='04_TombRoom',name='Small burial room',rects=[(6000,6000,1600,1600)],ports=[('X',5200,6000)],spawn=(5600,6000),view=(6000,6000),walk=[(6400,6000),(6000,6400),(5600,6000)],camera=1550),
 dict(id='05_WideHall',name='Expanded memorial hall',rects=[(12000,6000,2400,2400)],ports=[('X',10800,6000),('X',13200,6000)],spawn=(11400,6000),view=(12200,6000),walk=[(12600,6000),(12600,6800),(11400,6800),(11400,5200),(12600,5200)],camera=2000)]
def cells(sample):
    result=set()
    for x,y,sx,sy in sample['rects']:
        result.update((i,j) for i in range((x-sx//2)//400,(x+sx//2)//400) for j in range((y-sy//2)//400,(y+sy//2)//400))
    return result
