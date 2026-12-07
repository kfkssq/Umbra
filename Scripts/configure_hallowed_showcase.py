"""Author an isolated linear spatial pass from the artist's chamber ensembles.

Only saves the new map. Dimensions are cm; source architecture is translated,
not scaled. Floor surfaces alone are fitted underneath the masonry boundaries.
"""
import unreal as u
import json, math, traceback, hashlib
from pathlib import Path

MAP = '/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatShowcase'
OUT = Path(u.Paths.project_saved_dir()).resolve() / 'HallowedShowcase'
OUT.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
rooms = [('01_Preparation',0,1600,1800),('02_Basic',2600,2000,2000),
         ('03_Group',5400,2400,2400),('04_Elite',8400,2400,2400),
         ('05_Antechamber',10600,800,1200),('06_Boss',12800,2400,2800)]
report = {'map':MAP,'rooms':rooms,'source_instances':[],'stage':'spatial'}
folder = ''

def clone(s, dx=0, dy=0, label=None):
    a=actors.spawn_actor_from_class(s.get_class(),s.get_actor_location()+u.Vector(dx,dy,0),s.get_actor_rotation())
    a.set_actor_scale3d(s.get_actor_scale3d())
    a.set_actor_label(label or s.get_actor_label());a.set_folder_path(folder)
    if isinstance(s,u.StaticMeshActor):
        sc=s.static_mesh_component;dc=a.static_mesh_component
        dc.set_static_mesh(sc.static_mesh)
        for i in range(sc.get_num_materials()):dc.set_material(i,sc.get_material(i))
        dc.set_collision_profile_name(sc.get_collision_profile_name())
    if isinstance(s,u.PointLight):
        for k in ['intensity','intensity_units','light_color','use_temperature','temperature','attenuation_radius','cast_shadows']:
            a.light_component.set_editor_property(k,s.light_component.get_editor_property(k))
        a.light_component.set_editor_property('cast_shadows',False)
    if isinstance(s,u.DecalActor):
        for k in ['decal_material','decal_size','sort_order','fade_screen_size']:
            a.decal.set_editor_property(k,s.decal.get_editor_property(k))
    report['source_instances'].append([s.get_name(),a.get_name()])
    return a

def centered(mesh,xyz,size=None,label=''):
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
    a.static_mesh_component.set_static_mesh(mesh)
    b=mesh.get_bounds();e=b.box_extent;o=b.origin
    sc=u.Vector(size[0]/(2*e.x),size[1]/(2*e.y),size[2]/(2*e.z)) if size else u.Vector(1,1,1)
    a.set_actor_scale3d(sc)
    a.set_actor_location(u.Vector(xyz[0]-o.x*sc.x,xyz[1]-o.y*sc.y,xyz[2]-o.z*sc.z),False,False)
    a.set_actor_label(label);a.set_folder_path(folder);return a

try:
    assert not u.EditorAssetLibrary.does_asset_exist(MAP),'Refusing to overwrite a reviewed map'
    content=Path(u.Paths.project_content_dir()).resolve()
    source_files=list((content/'Asset/HallowedDepths').rglob('*.uasset'))+list((content/'Asset/HallowedDepths').rglob('*.umap'))+[content/'Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab.umap']
    before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in source_files}
    assert level.new_level_from_template(MAP,'/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab')
    src=list(actors.get_all_level_actors());by={a.get_name():a for a in src}
    floor=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Floor_Crypt_Var_02')
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    stone=by['Cube19_39'].static_mesh_component.get_material(0)
    # Explicit cutaway selection: the inherited full roof remains in the source map.
    # Preserve complete lower walls, niches, cell doors and their authored dressing.
    chamber=[]
    for s in src:
        o,e=s.get_actor_bounds(False)
        if not (-3200<o.x<-800) or s.get_editor_property('hidden'):continue
        if s.get_name() in ['Cube19_237','StaticMeshActor_56','StaticMeshActor_1']:continue
        if not (isinstance(s,(u.StaticMeshActor,u.PointLight,u.DecalActor)) or s.get_class().get_name().startswith(('BP_CellDoor','CandleFire'))):continue
        chamber.append(s)
    report['chamber_source_count']=len(chamber)
    for name,cx,length,width in rooms:
        folder='Showcase/'+name+'/OriginalEnsemble'
        for s in chamber:
            o,e=s.get_actor_bounds(False)
            # Shorter rooms use complete 400 cm source bays rather than compressed walls.
            if abs(o.x+2000)>length/2-100:continue
            side=1 if o.y>=0 else -1
            dy=side*(width/2-300) if abs(o.y)>130 else 0
            clone(s,cx+2000,dy,name+'_'+s.get_actor_label())
        folder='Showcase/'+name+'/Boundary'
        # A solid backing course closes wall backs and hides the floor perimeter.
        # These are new-map masonry fillers, not changes to the vendor meshes/materials.
        for side in [-1,1]:
            a=centered(cube,(cx,side*(width/2+500),170),(length+600,500,420),'MasonryBacking')
            a.static_mesh_component.set_material(0,stone)
        # The artist's complete closed doorway assembly also makes the shoulders.
        cap=by['Cube19_164'];co,ce=cap.get_actor_bounds(False)
        for edge in [-1,1]:
            end=cx+edge*(length/2+100)
            ys=list(range(600,int(width/2)+401,600))
            if (name=='01_Preparation' and edge==-1) or (name=='06_Boss' and edge==1):ys=[0]+ys
            for y in ys:
                for sign in ([1] if y==0 else [-1,1]):
                    clone(cap,end-co.x,sign*y-co.y,name+'_EndMasonry')
        folder='Showcase/'+name+'/Floor'
        a=centered(floor,(cx,0,-40),(length+400,width+850,100),'ChamberFloor')
        # Keep the source floor material; trim its extent beneath wall bases.
        for i in range(by['Cube19_237'].static_mesh_component.get_num_materials()):
            a.static_mesh_component.set_material(i,by['Cube19_237'].static_mesh_component.get_material(i))
        folder='Showcase/'+name+'/Lighting'
        for off in [-length/4,length/4]:
            a=actors.spawn_actor_from_class(u.PointLight,u.Vector(cx+off,0,650))
            a.set_actor_label(name+'_InteriorFill');a.set_folder_path(folder)
            c=a.light_component;c.set_editor_property('intensity_units',u.LightUnits.CANDELAS)
            c.set_editor_property('intensity',85.);c.set_editor_property('attenuation_radius',1800.)
            c.set_editor_property('cast_shadows',False);c.set_light_color(u.LinearColor(.65,.74,1,1))
        a=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(cx,0,100));a.set_actor_label(name+'_ReviewPoint');a.set_folder_path('Showcase/Route')
    # Reuse one complete authored crypt stretch in each connecting passage.
    corridor=[]
    for s in src:
        o,e=s.get_actor_bounds(False)
        if not (0<o.x<800) or s.get_editor_property('hidden'):continue
        if s.get_name()=='Cube19_29':continue
        if isinstance(s,(u.StaticMeshActor,u.PointLight,u.DecalActor)) or s.get_class().get_name().startswith('CandleFire'):corridor.append(s)
    for i,(left,right) in enumerate(zip(rooms,rooms[1:])):
        start=left[1]+left[2]/2;end=right[1]-right[2]/2;mid=(start+end)/2
        folder='Showcase/Passage%02d'%i
        for s in corridor:
            o,e=s.get_actor_bounds(False)
            if abs(o.x-400)<(end-start)/2:clone(s,mid-400,0,'Passage_'+s.get_actor_label())
        a=centered(floor,(mid,0,-40),(end-start+300,1300,100),'PassageFloor')
        for sign in [-1,1]:
            a=centered(cube,(mid,sign*650,170),(end-start+200,400,420),'PassageBacking');a.static_mesh_component.set_material(0,stone)
    # Existing gameplay service Blueprints retain all their current asset/UI defaults.
    folder='Showcase/01_Preparation/Services'
    for asset,pos,label in [('BP_GideonMerchant',(0,-530,10),'Merchant'),('BP_InteractiveAnvil',(0,530,10),'Anvil')]:
        cls=u.load_class(None,'/Game/Blueprints/Services/'+asset+'.'+asset+'_C');assert cls,asset
        a=actors.spawn_actor_from_class(cls,u.Vector(*pos),u.Rotator(yaw=180));a.set_actor_label(label);a.set_folder_path(folder)
    a=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(-400,530,50));a.set_actor_label('EquipmentStash_PendingFunctionalImplementation');a.set_folder_path(folder)
    # Retain only map-wide rendering/settings and the genuine navigation brush from template.
    for a in src:
        if isinstance(a,u.NavMeshBoundsVolume):
            a.set_actor_location(u.Vector(6600,0,200),False,False);a.set_actor_scale3d(u.Vector(17000/3800,6000/3800,2));continue
        if isinstance(a,u.RecastNavMesh):a.set_editor_properties({'runtime_generation':u.RuntimeGenerationType.DYNAMIC,'force_rebuild_on_load':True});continue
        if isinstance(a,(u.WorldSettings,u.PostProcessVolume,u.DirectionalLight,u.SkyLight,u.ExponentialHeightFog)):continue
        actors.destroy_actor(a)
    a=actors.spawn_actor_from_class(u.PlayerStart,u.Vector(-450,0,120),u.Rotator(yaw=0));a.set_actor_label('Showcase_PlayerStart');a.set_folder_path('Showcase/Route')
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(-1300,0,1900),u.Rotator(pitch=-60,yaw=0))
    assert level.save_current_level()
    report.update(result='passed',actors=len(actors.get_all_level_actors()),sources_unchanged=all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==h for p,h in before.items()))
except Exception:
    report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(OUT/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
