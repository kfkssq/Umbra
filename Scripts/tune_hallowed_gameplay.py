"""Map-local visibility and exposure adjustments after the first rendered pass."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedGameplay'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
r={'changes':[]}
try:
    assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab')
    for a in actors.get_all_level_actors():
        if a.get_name()=='StaticMeshActor_52' or a.get_class().get_name()=='BP_Chain_C' or a.get_actor_label().startswith('SM_Chain_Chamber'):
            a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False)
            r['changes'].append('clear foreground '+a.get_actor_label())
        if a.get_name() in ['StaticMeshActor_7','Cube19_25','Cube19_91']:
            # Source doorway meshes have coarse collision across the opening and overhead occlusion.
            # Keep source meshes intact; replace only these instances with a low cutaway boundary.
            a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False)
            r['changes'].append('cutaway doorway '+a.get_actor_label())
        if isinstance(a,u.InstancedFoliageActor):
            a.set_actor_hidden_in_game(True);a.set_actor_enable_collision(False)
            for c in a.get_components_by_class(u.PrimitiveComponent):c.set_visibility(False,True)
            r['changes'].append('hide canopy foliage '+a.get_name())
        if isinstance(a,u.DirectionalLight):
            r['changes'].append({'sun_before':a.light_component.get_editor_property('intensity')})
            a.light_component.set_editor_property('intensity',1.)
        if isinstance(a,u.PostProcessVolume):
            a.set_editor_property('enabled',False)
        if isinstance(a,u.ExponentialHeightFog):
            a.set_actor_hidden_in_game(True)
    for x in [-480,-740]:
        for y in [-260,260]:
            label='CombatLab_DoorBoundary_'+str(x)+'_'+str(y)
            if any(a.get_actor_label()==label for a in actors.get_all_level_actors()):continue
            a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(x,y,65))
            a.set_actor_label(label);a.set_folder_path('CombatLab/DoorCutaway')
            a.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
            a.set_actor_scale3d(u.Vector(.6,2.,1.0))
            a.static_mesh_component.set_collision_profile_name('BlockAll')
            a.set_actor_hidden_in_game(True)
    existing=[a for a in actors.get_all_level_actors() if a.get_actor_label()=='CombatLab_Exposure']
    pp=existing[0] if existing else actors.spawn_actor_from_class(u.PostProcessVolume,u.Vector())
    pp.set_editor_property('enabled',True)
    pp.set_actor_label('CombatLab_Exposure');pp.set_folder_path('CombatLab')
    pp.set_editor_property('unbound',True);pp.set_editor_property('priority',100.)
    s=pp.get_editor_property('settings')
    for k,v in {'override_auto_exposure_method':True,'auto_exposure_method':u.AutoExposureMethod.AEM_MANUAL,'override_auto_exposure_bias':True,'auto_exposure_bias':9.5,'override_bloom_intensity':True,'bloom_intensity':.2,'override_scene_fringe_intensity':True,'scene_fringe_intensity':0.}.items():s.set_editor_property(k,v)
    pp.set_editor_property('settings',s)
    assert level.save_current_level()
    r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'tuning.json').write_text(json.dumps(r,indent=2),encoding='utf8')
