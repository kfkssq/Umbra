"""Create an isolated, cutaway combat copy using editor APIs; never save vendor assets."""
import unreal as u
import json, traceback, hashlib
from pathlib import Path
MAP='/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab'
SOURCE='/Game/Asset/HallowedDepths/Levels/LVL_HallowedDepths_Main'
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedGameplay'
report={'map':MAP,'hidden':[]}
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
try:
    if u.EditorAssetLibrary.does_asset_exist(MAP):
        prior=json.loads((out/'authoring.json').read_text())
        assert prior['result']=='failed' and not prior['hidden'],'Refusing to overwrite authored map'
    files=Path(u.Paths.project_content_dir()).resolve()/'Asset/HallowedDepths'
    baseline={str(p.relative_to(files)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files.rglob('*') if p.is_file()}
    (out/'vendor-before.json').write_text(json.dumps(baseline),encoding='utf8')
    assert level.load_level(MAP) if u.EditorAssetLibrary.does_asset_exist(MAP) else level.new_level_from_template(MAP,SOURCE)
    world=editor.get_editor_world()
    world.get_world_settings().set_editor_property('default_game_mode',u.load_class(None,'/Game/Blueprints/Core/BP_UmbraGameMode.BP_UmbraGameMode_C'))
    # The source has no navigation. The editor helper builds a real brush with project agents.
    assert u.UmbraSkillEditorLibrary.configure_lab_navigation(world)
    navs=u.GameplayStatics.get_all_actors_of_class(world,u.NavMeshBoundsVolume)
    assert len(navs)==1,'navigation template must contain one built brush'
    nav=navs[0]
    nav.set_actor_location(u.Vector(-550,0,200),False,False)
    nav.set_actor_scale3d(u.Vector(6200/3800,3000/3800,2))
    nav.set_actor_label('CombatLab_NavigationBounds')
    nav.set_folder_path('CombatLab/Navigation')
    origin,extent=nav.get_actor_bounds(False)
    assert extent.x>3000 and extent.y>1400,str((origin,extent))
    for recast in u.GameplayStatics.get_all_actors_of_class(world,u.RecastNavMesh):
        recast.set_editor_property('runtime_generation',u.RuntimeGenerationType.DYNAMIC)
        recast.set_editor_property('force_rebuild_on_load',True)
    assert u.UmbraSkillEditorLibrary.configure_lab_navigation(world)
    for a in actors.get_all_level_actors():
        comps=a.get_components_by_class(u.StaticMeshComponent)
        o,e=a.get_actor_bounds(False)
        # Fixed cutaway is intentionally local to this map. Retain ground walls and props.
        if comps and ('SM_Roof' in a.get_actor_label() or o.z-e.z>300):
            a.set_actor_hidden_in_game(True)
            a.set_is_temporarily_hidden_in_editor(True)
            a.set_actor_enable_collision(False)
            report['hidden'].append(a.get_actor_label())
        # This test has no door interaction system; leave the passage open in the copy.
        if a.get_class().get_name() in ['BP_LeftDoor_C','BP_RightDoor_C']:
            a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False)
            report['hidden'].append(a.get_actor_label())
    start=actors.spawn_actor_from_class(u.PlayerStart,u.Vector(1700,0,110),u.Rotator(yaw=180))
    start.set_actor_label('CombatLab_PlayerStart');start.set_folder_path('CombatLab')
    report['enemies']=[]
    for i,(kind,x,y,z) in enumerate([('Soldier',650,0,100),('Raider',0,100,100),('Soldier',-1500,-90,120),('Raider',-2000,130,120)]):
        a=actors.spawn_actor_from_class(u.load_class(None,'/Game/Enemies/DarkKnight/BP_DK_'+kind+'.BP_DK_'+kind+'_C'),u.Vector(x,y,z))
        a.set_actor_label('CombatLab_Enemy_'+str(i)+'_'+kind);a.set_folder_path('CombatLab/Enemies')
        a.set_editor_property('appearance_seed',410+i)
        report['enemies'].append({'label':a.get_actor_label(),'location':[x,y,z]})
    u.EditorLevelLibrary.set_level_viewport_camera_info(u.Vector(-500,0,4200),u.Rotator(pitch=-90,yaw=0,roll=0))
    assert level.save_current_level()
    report.update(result='passed',nav_bounds=str((origin,extent)))
except Exception:report.update(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')
