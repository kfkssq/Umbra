"""Isolated stage-one/two review; never modify the active boss or default map."""
import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();E=u.EditorAssetLibrary
out=P/'Saved/TrollGolemImport/GripStudy';report={}
try:
 exec(compile((P/'Scripts/verify_cave_troll_skin_study.py').read_text(),'verify_skin','exec'),{})
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 path='/Game/Enemies/CaveTroll/Review/L_CaveTrollAnatomyStudy'
 assert level.load_level(path) if E.does_asset_exist(path) else level.new_level(path)
 existing={a.get_actor_label():a for a in actors.get_all_level_actors()}
 def actor(cls,label,pos):
  a=existing.get(label) or actors.spawn_actor_from_class(cls,pos)
  a.set_actor_label(label);return a
 floor=actor(u.StaticMeshActor,'StudyFloor',u.Vector(0,0,-20))
 floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(u.Vector(65,65,.4))
 light=actor(u.DirectionalLight,'StudyLight',u.Vector(0,0,1000));light.set_actor_rotation(u.Rotator(pitch=-45,yaw=135),False)
 light.light_component.set_intensity(5.)
 sky=actor(u.SkyLight,'StudySky',u.Vector(0,0,1000)).get_component_by_class(u.SkyLightComponent)
 sky.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
 sky.set_editor_property('cubemap',u.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'));sky.set_intensity(1.5)
 g=json.loads((out/'study.json').read_text())['grip'];rows=[]
 samples=['GripIdle','FingerIsolation','SmashContact','KneelContact']
 if E.does_asset_exist('/Game/Enemies/CaveTroll/Boss/Study/A_Study_KneelCycle'):samples+=['AttackSwingSmashDown01','KneelCycle']
 for i,suffix in enumerate(samples):
  a=actor(u.SkeletalMeshActor,'Study_'+suffix,u.Vector((i//2)*1400,(i%2)*1400-700,0));a.set_actor_scale3d(u.Vector(2.5,2.5,2.5))
  c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll'))
  anim=u.load_asset('/Game/Enemies/CaveTroll/Boss/Study/A_Study_'+suffix);assert anim
  c.override_animation_data(anim,True,True,0.,1.);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
  if suffix!='FingerIsolation':
   w=actor(u.StaticMeshActor,'Study_Axe_'+suffix,u.Vector());wc=w.static_mesh_component;wc.set_mobility(u.ComponentMobility.MOVABLE)
   wc.set_static_mesh(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe'))
   wc.set_material(0,u.load_asset('/Game/Enemies/CaveTroll/Boss/Repair/M_CaveTrollStoneAxe'));wc.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
   assert wc.attach_to_component(c,'hand_r',u.AttachmentRule.KEEP_RELATIVE,u.AttachmentRule.KEEP_RELATIVE,u.AttachmentRule.KEEP_RELATIVE,False)
   wc.set_relative_transform(u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(1,1,1)),False,True)
  rows.append(a.get_actor_label())
 pos=u.Vector(4000,2800,2200);rot=u.MathLibrary.find_look_at_rotation(pos,u.Vector(700,0,300))
 cam=actor(u.CameraActor,'StudyCamera',pos);cam.set_actor_rotation(rot,False);cam.set_editor_property('auto_activate_for_player',u.AutoReceiveInput.PLAYER0)
 u.EditorLevelLibrary.set_level_viewport_camera_info(pos,rot)
 assert level.save_current_level();assert level.load_level(path)
 labels={a.get_actor_label() for a in actors.get_all_level_actors()};assert all(r in labels for r in rows)
 report=dict(result='passed',map=path,actors=rows,scope='Isolated anatomy and motion candidates; not visual acceptance')
except Exception:report=dict(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'map.json').write_text(json.dumps(report,indent=2),encoding='utf8')
