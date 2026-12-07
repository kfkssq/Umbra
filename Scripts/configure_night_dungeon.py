import unreal as u,json,traceback,math
from pathlib import Path
OUT=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'
MAP='/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo'
ROGUE='/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Rogue'
E=u.EditorAssetLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
report={'map':MAP,'rogue_map':ROGUE}
ROOT='/Game/Asset/HallowedDepths/Meshes/Modules/'
def mesh_fit(label,path,center,size):
    mesh=u.load_asset(ROOT+path);assert mesh,path
    bounds=mesh.get_bounding_box();lo=bounds.min;hi=bounds.max
    ext=[hi.x-lo.x,hi.y-lo.y,hi.z-lo.z]
    scale=[size[i]/max(ext[i],1) for i in range(3)]
    mid=[(hi.x+lo.x)/2,(hi.y+lo.y)/2,(hi.z+lo.z)/2]
    pos=[center[i]-mid[i]*scale[i] for i in range(3)]
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*pos));a.set_actor_label(label)
    a.static_mesh_component.set_static_mesh(mesh);a.static_mesh_component.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(u.Vector(*scale));a.set_folder_path('NightDemo/Architecture')
    return a
def text(label,pos):
    a=actors.spawn_actor_from_class(u.TextRenderActor,u.Vector(*pos),u.Rotator(pitch=-90,yaw=0,roll=0))
    c=a.text_render;c.set_text(label);c.set_world_size(36);c.set_text_render_color(u.Color(235,200,120,255));a.set_actor_label('Sign_'+label)
try:
    assert not E.does_asset_exist(MAP),'Refusing overwrite'
    assert level.new_level_from_template(MAP,'/Game/Dungeons/AshenMonastery/Maps/L_AshenMonastery_Greybox')
    original=list(actors.get_all_level_actors())
    # Existing invisible collision floor and 110cm wall boundary remain exact; artwork cannot alter navigation.
    for a in original:
        label=a.get_actor_label()
        if not isinstance(a,u.StaticMeshActor):continue
        o,e=a.get_actor_bounds(False)
        if label.startswith('Floor_'):
            a.set_actor_hidden_in_game(True)
            nx=max(1,math.ceil(e.x*2/500));ny=max(1,math.ceil(e.y*2/500))
            for ix in range(nx):
                for iy in range(ny):
                    mesh_fit('Stone_'+label+f'_{ix}_{iy}','SM_Floor_Crypt_Var_01',[o.x-e.x+(ix+.5)*2*e.x/nx,o.y-e.y+(iy+.5)*2*e.y/ny,-12],[2*e.x/nx,2*e.y/ny,24])
        elif label.startswith('Wall_'):
            a.set_actor_hidden_in_game(True)
            along_x=e.x>e.y;length=max(e.x,e.y)*2;n=max(1,math.ceil(length/400))
            for i in range(n):
                center=[o.x,o.y,55];center[0 if along_x else 1]+= -length/2+(i+.5)*length/n
                size=[length/n,65,110] if along_x else [65,length/n,110]
                mesh_fit('Crypt_'+label+str(i),'SM_Wall_Crypt_Var_01',center,size)
        elif label.startswith('Pillar_'):
            a.set_actor_hidden_in_game(True)
            mesh_fit('Carved_'+label,'SM_Column_Crypt_Var_01',[o.x,o.y,140],[155,155,280])
    demo=actors.spawn_actor_from_class(u.UmbraDungeonDemo,u.Vector())
    demo.set_actor_label('AshenVigil_RunDirector')
    def cls(kind):return u.load_class(None,f'/Game/Enemies/DarkKnight/BP_DK_{kind}.BP_DK_{kind}_C')
    defs=[('01 CRYPT - defeat the sentries',(3000,0),['Soldier','Soldier'],1,False),
          ('02 COURTYARD - raider pressure',(6500,800),['Soldier','Raider','Raider'],1,False),
          ('OPTIONAL RELIQUARY - risk and reward',(6500,4400),['Elite','Soldier'],1,True),
          ('03 CHAPEL - two reinforcement waves',(10300,800),['Soldier','Raider','Soldier'],2,False),
          ('04 FINAL ELITE - temporary endpoint',(17500,800),['Elite','Raider','Soldier'],1,False)]
    encounters=[]
    for title,(x,y),types,waves,optional in defs:
        row=u.UmbraDungeonEncounter();row.set_editor_property('title',title);row.set_editor_property('center',u.Vector(x,y,0))
        row.set_editor_property('enemies',[cls(k) for k in types]);row.set_editor_property('waves',waves);row.set_editor_property('optional',optional)
        encounters.append(row);text(title,[x-500,y-500,5])
    demo.set_editor_property('encounters',encounters)
    demo.set_editor_property('world_item_class',u.load_class(None,'/Game/Items/Loot/BP_WorldItem.BP_WorldItem_C'))
    props=[('Ward shrine: +20 armor / 60 seconds',(-300,450),u.UmbraDungeonProp.SHRINE,-1),
           ('One potion charge',(4600,300),u.UmbraDungeonProp.SUPPLY,0),
           ('Reliquary reward',(6500,4900),u.UmbraDungeonProp.CHEST,2),
           ('One potion charge',(13600,1100),u.UmbraDungeonProp.SUPPLY,3),
           ('Final cache',(17900,1300),u.UmbraDungeonProp.CHEST,4),
           ('EXIT - complete the vigil',(18800,800),u.UmbraDungeonProp.EXIT,4)]
    interactions=[]
    for i,(title,(x,y),kind,required) in enumerate(props):
        row=u.UmbraDungeonInteraction();row.set_editor_property('title',title);row.set_editor_property('location',u.Vector(x,y,90))
        row.set_editor_property('kind',kind);row.set_editor_property('required_encounter',required)
        if kind==u.UmbraDungeonProp.CHEST:row.set_editor_property('reward',u.load_asset('/Game/Items/Weapons/DA_Item_TestSword'))
        interactions.append(row)
        mesh_fit('Interact_'+str(i),'SM_Column_Detail_Crypt_Var_01',[x,y,65],[130,130,130])
        mesh_fit('Candle_'+str(i),'AssetsBook/SM_LightCandle_01',[x,y,145],[60,60,35])
        light=actors.spawn_actor_from_class(u.PointLight,u.Vector(x,y,200));light.light_component.set_editor_property('intensity',1200.)
        light.light_component.set_editor_property('attenuation_radius',600.);light.light_component.set_light_color(u.LinearColor(.3,.6,1,1) if i==2 else u.LinearColor(1,.55,.2,1))
        text(title,[x-300,y-180,5])
    demo.set_editor_property('interactions',interactions)
    for x,y in [(2200,-650),(3700,650),(5700,-100),(7500,1700),(9700,-300),(11000,1800),(16600,-500),(18300,2100)]:
        mesh_fit('Crypt_Remains','Skeleton/SM_Skeleton_01',[x,y,22],[140,65,44])
        mesh_fit('Crypt_Books','AssetsBook/SM_Book_01',[x+100,y,15],[45,65,30])
    text('ASHEN VIGIL  |  F interact  |  R potion  |  Gold main route / Blue optional',[-600,-450,5])
    assert level.save_current_level()
    assert not E.does_asset_exist(ROGUE)
    assert level.new_level_from_template(ROGUE,MAP)
    u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_world_settings().set_editor_property('default_game_mode',u.load_class(None,'/Game/Characters/Rogue/BP_SparrowGameMode.BP_SparrowGameMode_C'))
    assert level.save_current_level()
    report.update(status='passed',encounters=len(encounters),interactions=len(interactions),actors=len(actors.get_all_level_actors()))
except Exception:report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
(OUT/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()

