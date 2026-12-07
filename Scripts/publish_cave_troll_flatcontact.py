"""Publish reviewed foot contact and right-arm kneel contact; preserve combat and AI."""
import unreal as u,json,traceback,re
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/FlatContact';E=u.EditorAssetLibrary
def snapshot(b):
 def stable(v):return re.sub(r'0x[0-9A-Fa-f]+','ADDR',str(v))
 return {p:stable(b.get_editor_property(p)) for p in ['attacks','turns','alert_animation','behavior_test_only','ai_behavior_enabled']}|dict(weapon=stable(b.get_editor_property('club').get_relative_transform()),weapon_mesh=b.get_editor_property('club').static_mesh.get_path_name(),mesh=stable(b.mesh.get_relative_transform()))
try:
 data=json.loads((out/'feet.json').read_text());assert data['result']=='authored_pending_review'
 review=json.loads((out/'review.json').read_text());assert review['result']=='passed'
 assert abs(review['axe_head_world_cm']['KneelLoopContact'])<1.5
 assert all(abs(review['feet_world_cm']['IdleFeet'][side]['toe'])<.6 for side in ['r','l'])
 chain=json.loads((out/'axe-chain.json').read_text());assert chain['result']=='authored_pending_review'
 data['clips'].extend(chain['clips'])
 clips={r['suffix']:u.load_asset(r['path']) for r in data['clips']}
 path='/Game/Enemies/CaveTroll/Boss/FlatContact/ABP_CaveTrollFlatContact'
 abp=u.load_asset(path) if E.does_asset_exist(path) else u.UmbraEnemyRecoveryEditorLibrary.create_recovery_anim_blueprint(clips['Idle'],clips['MoveWalkForward'],path)
 assert abp
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Maps/L_Prototype')
 actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 b=next(a for a in actors.get_all_level_actors() if isinstance(a,u.UmbraTrollBoss))
 bp=u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
 before=dict(blueprint=snapshot(c),map=snapshot(b))
 bindings=[('kneel_start','CriticalHitKneelStart'),('kneel_loop','CriticalHitKneelLoop'),('kneel_end','CriticalHitKneelEnd')]
 previous_kneel={prop:c.get_editor_property(prop).get_path_name() for prop,_ in bindings}
 for prop,suffix in bindings:c.set_editor_property(prop,clips[suffix])
 c.mesh.set_anim_instance_class(abp.generated_class());b.mesh.set_anim_instance_class(abp.generated_class())
 u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False);assert level.save_current_level()
 assert level.load_level('/Game/Maps/L_Prototype')
 b=next(a for a in actors.get_all_level_actors() if isinstance(a,u.UmbraTrollBoss));c=u.get_default_object(bp.generated_class())
 after=dict(blueprint=snapshot(c),map=snapshot(b));assert before==after,'Unrequested configuration changed'
 for prop,suffix in bindings:assert b.get_editor_property(prop)==clips[suffix]
 cfgpath=P/'Scripts/CaveTrollPlayable.json';cfg=json.loads(cfgpath.read_text())
 for row in cfg['clips']:
  if row['suffix'] in clips:
   a=next(a for a in data['clips'] if a['suffix']==row['suffix']);row.update(path=a['path'],source=a['source'],changed_bones=a.get('changed_bones',[stem+'_'+side for side in ['r','l'] for stem in ['thigh','calf','foot','ball']]))
 cfg['animation_blueprint']=path;cfg['note']='Idle/walk support contact corrected. Kneel retains original-retarget body with right-arm axe-head contact and 0.8s entry/exit blend. Fingers, weapon grip, other combat and no-damage AI unchanged.'
 cfgpath.write_text(json.dumps(cfg,indent=2),encoding='utf8')
 report=dict(result='passed',before=before,after=after,previous_kneel=previous_kneel,animation_blueprint=path)
except Exception:report=dict(result='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
if report['result']=='passed':
 s=(P/'Scripts/smoke_cave_troll_flatcontact.py').read_text()
 exec(compile(s,'flat_behavior','exec'),{})
else:u.SystemLibrary.quit_editor()
