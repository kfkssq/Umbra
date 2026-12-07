"""Publish the accepted retarget compromise, retaining all AI tuning and damage gates."""
import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Playable';E=u.EditorAssetLibrary;report={}
try:
 data=json.loads((P/'Scripts/CaveTrollPlayable.json').read_text())
 clips={r['suffix']:u.load_asset(r['path']) for r in data['clips']};assert all(clips.values())
 bp=u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
 abppath=data.get('animation_blueprint','/Game/Enemies/CaveTroll/Boss/Playable/ABP_CaveTrollPlayable')
 abp=u.load_asset(abppath) if E.does_asset_exist(abppath) else u.UmbraEnemyRecoveryEditorLibrary.create_recovery_anim_blueprint(clips['Idle'],clips['MoveWalkForward'],abppath)
 assert abp
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Maps/L_Prototype')
 bosses=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraTrollBoss)];assert len(bosses)==1
 before={};g=data['grip']
 for label,b in [('blueprint',c),('map',bosses[0])]:
  before[label]={prop:b.get_editor_property(prop).get_path_name() for prop in ['alert_animation','kneel_start','kneel_loop','kneel_end']}
  if label=='blueprint':
   for prop,suffix in [('alert_animation','IdleRestless'),('kneel_start','CriticalHitKneelStart'),('kneel_loop','CriticalHitKneelLoop'),('kneel_end','CriticalHitKneelEnd')]:b.set_editor_property(prop,clips[suffix])
  for prop in (['attacks','turns'] if label=='blueprint' else []):
   entries=list(b.get_editor_property(prop))
   for row in entries:
    suffix=next(s for s in clips if row.animation.get_name().endswith('_'+s));row.set_editor_property('animation',clips[suffix])
   b.set_editor_property(prop,entries)
  b.mesh.set_anim_instance_class(abp.generated_class());club=b.get_editor_property('club')
  assert club.static_mesh.get_path_name().startswith('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe')
  club.set_editor_properties(dict(relative_location=u.Vector(*g['location']),relative_rotation=u.Rotator(**g['rotation']),relative_scale3d=u.Vector(1,1,1)))
  b.set_editor_properties(dict(behavior_test_only=True,ai_behavior_enabled=True))
 u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False);assert level.save_current_level()
 assert level.load_level('/Game/Maps/L_Prototype');b=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraTrollBoss))
 assert len(b.get_editor_property('attacks'))==6 and len(b.get_editor_property('turns'))==5
 assert all('/Playable/' in row.animation.get_path_name() for row in list(b.get_editor_property('attacks'))+list(b.get_editor_property('turns')))
 assert b.get_editor_property('behavior_test_only') and b.get_editor_property('ai_behavior_enabled')
 report=dict(result='passed',previous=before,map='/Game/Maps/L_Prototype',attacks=6,turns=5,damage_disabled=True)
except Exception:report=dict(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
