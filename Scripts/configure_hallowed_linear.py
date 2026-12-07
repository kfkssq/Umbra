"""Preserve the author's continuous route; append one widened copy of its chamber."""
import unreal as u,json,traceback,hashlib
from pathlib import Path
OUT=Path(u.Paths.project_saved_dir()).resolve()/'HallowedLinear';OUT.mkdir(exist_ok=True)
MAP='/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_LinearDemo'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
r={'map':MAP,'copies':[],'opened':[]}

def clone(s,dx,dy,label):
    a=actors.spawn_actor_from_class(s.get_class(),s.get_actor_location()+u.Vector(dx,dy,0),s.get_actor_rotation())
    a.set_actor_scale3d(s.get_actor_scale3d());a.set_actor_label(label);a.set_folder_path('Linear/03_BossRoom_SourceChamber')
    if isinstance(s,u.StaticMeshActor):
        sc=s.static_mesh_component;dc=a.static_mesh_component;dc.set_static_mesh(sc.static_mesh)
        for i in range(sc.get_num_materials()):dc.set_material(i,sc.get_material(i))
        dc.set_collision_profile_name(sc.get_collision_profile_name())
    if isinstance(s,u.PointLight):
        for k in ['intensity','intensity_units','light_color','use_temperature','temperature','attenuation_radius','cast_shadows']:
            a.light_component.set_editor_property(k,s.light_component.get_editor_property(k))
    if isinstance(s,u.DecalActor):
        sc=s.get_component_by_class(u.DecalComponent);dc=a.get_component_by_class(u.DecalComponent)
        for k in ['decal_material','decal_size','sort_order','fade_screen_size']:dc.set_editor_property(k,sc.get_editor_property(k))
    hidden=s.get_editor_property('hidden');a.set_actor_hidden_in_game(hidden)
    a.set_actor_enable_collision(s.get_actor_enable_collision())
    if hidden:a.set_is_temporarily_hidden_in_editor(True)
    r['copies'].append(dict(source=s.get_name(),target=a.get_name(),offset=[dx,dy,0]))
    return a

def hide(a):
    a.set_actor_hidden_in_game(True);a.set_is_temporarily_hidden_in_editor(True);a.set_actor_enable_collision(False);r['opened'].append(a.get_name())

try:
    assert not u.EditorAssetLibrary.does_asset_exist(MAP),'Refusing to overwrite existing map'
    root=Path(u.Paths.project_content_dir()).resolve()
    paths=list((root/'Asset/HallowedDepths').rglob('*.uasset'))+list((root/'Asset/HallowedDepths').rglob('*.umap'))+[root/'Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab.umap']
    (OUT/'source-before.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),encoding='utf8')
    assert level.new_level_from_template(MAP,'/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab')
    src=list(actors.get_all_level_actors());by={a.get_name():a for a in src}
    for a in src:
        if isinstance(a,u.UmbraEnemyCharacter):actors.destroy_actor(a);continue
        a.set_folder_path('Linear/01_OriginalRoute')
    # Keep each wall and its nearby props/lights together. Widen by translation, never scale architecture.
    for s in src:
        if not u.SystemLibrary.is_valid(s):continue
        o,e=s.get_actor_bounds(False)
        if not (-3500<o.x<-780):continue
        if not (isinstance(s,(u.StaticMeshActor,u.PointLight,u.DecalActor)) or s.get_class().get_name().startswith(('BP_CellDoor','CandleFire'))):continue
        dy=0
        if s.get_name()!='Cube19_237' and -3100<o.x<-850 and abs(o.y)>140:dy=800 if o.y>0 else -800
        clone(s,-2800,dy,'BossRoom_'+s.get_actor_label())
    # The source end wall becomes the short connection; keep the copied far wall as the terminus.
    for name in ['Cube19_164','StaticMeshActor_1','StaticMeshActor_56']:
        if name in by:hide(by[name])
    # Close the widened ends with original complete masonry compositions at their original scale.
    cap=by['Cube19_164']
    for y in [-1200,-600,600,1200]:
        a=clone(cap,-2800,y,'BossRoom_FarWall');a.set_actor_hidden_in_game(False);a.set_is_temporarily_hidden_in_editor(False);a.set_actor_enable_collision(True)
    for y in [-1200,-600,600,1200]:
        a=clone(cap,-300,y,'BossRoom_EntryShoulder');a.set_actor_hidden_in_game(False);a.set_is_temporarily_hidden_in_editor(False);a.set_actor_enable_collision(True)
    for a in actors.get_all_level_actors():
        if isinstance(a,u.NavMeshBoundsVolume):
            a.set_actor_location(u.Vector(-2200,0,200),False,False);a.set_actor_scale3d(u.Vector(10000/3800,4200/3800,2))
        if isinstance(a,u.RecastNavMesh):a.set_editor_properties({'runtime_generation':u.RuntimeGenerationType.DYNAMIC,'force_rebuild_on_load':True})
    for name,pos in [('Entrance',(1700,0,110)),('CorridorFight',(500,0,100)),('ChamberFight',(-1900,0,110)),('BossEntry',(-3600,0,110)),('BossArena',(-4900,0,110)),('Reward',(-5700,0,110))]:
        a=actors.spawn_actor_from_class(u.TargetPoint,u.Vector(*pos));a.set_actor_label('Route_'+name);a.set_folder_path('Linear/RouteMarkers')
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(-1800,0,6000),u.Rotator(pitch=-90,yaw=180))
    assert level.save_current_level();r.update(result='passed',actors=len(actors.get_all_level_actors()))
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(OUT/'authoring.json').write_text(json.dumps(r,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
