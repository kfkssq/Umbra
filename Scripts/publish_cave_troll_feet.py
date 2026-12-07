"""Restore original retarget kneel body and publish support-foot-only clips."""
import unreal as u,json,traceback,re
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/FootReview';E=u.EditorAssetLibrary;r={}
def snapshot(b):
 def stable(v):return re.sub(r'0x[0-9A-Fa-f]+','ADDR',str(v))
 club=b.get_editor_property('club');return dict(attacks=[stable(a) for a in b.get_editor_property('attacks')],turns=[stable(a) for a in b.get_editor_property('turns')],weapon=stable(club.get_relative_transform()),weapon_mesh=club.static_mesh.get_path_name(),mesh=stable(b.mesh.get_relative_transform()),alert=b.get_editor_property('alert_animation').get_path_name(),no_damage=b.get_editor_property('behavior_test_only'),ai=b.get_editor_property('ai_behavior_enabled'))
try:
 data=json.loads((out/'authoring.json').read_text());assert data['result']=='passed';clips={a['suffix']:u.load_asset(a['path']) for a in data['clips']}
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);assert level.load_level('/Game/Maps/L_Prototype');actors=u.get_editor_subsystem(u.EditorActorSubsystem)
 b=next(a for a in actors.get_all_level_actors() if isinstance(a,u.UmbraTrollBoss));before=snapshot(b)
 bp=u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
 path='/Game/Enemies/CaveTroll/Boss/FootContact/ABP_CaveTrollFootContact'
 abp=u.load_asset(path) if E.does_asset_exist(path) else u.UmbraEnemyRecoveryEditorLibrary.create_recovery_anim_blueprint(clips['Idle'],u.load_asset('/Game/Enemies/CaveTroll/Boss/Playable/A_Playable_MoveWalkForward'),path);assert abp
 bindings=[('kneel_start','CriticalHitKneelStart'),('kneel_loop','CriticalHitKneelLoop'),('kneel_end','CriticalHitKneelEnd')]
 already=all(c.get_editor_property(prop)==clips[suffix] and b.get_editor_property(prop)==clips[suffix] for prop,suffix in bindings) and b.mesh.get_editor_property('anim_class')==abp.generated_class()
 if not already:
  for prop,suffix in bindings:c.set_editor_property(prop,clips[suffix])
  c.mesh.set_anim_instance_class(abp.generated_class());b.mesh.set_anim_instance_class(abp.generated_class())
  u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False);assert level.save_current_level()
 assert level.load_level('/Game/Maps/L_Prototype')
 b=next(a for a in actors.get_all_level_actors() if isinstance(a,u.UmbraTrollBoss));after=snapshot(b)
 (out/'scope-comparison.json').write_text(json.dumps(dict(before=before,after=after),indent=2),encoding='utf8')
 assert after==before,'Unrequested boss properties changed'
 for prop,suffix in [('kneel_start','CriticalHitKneelStart'),('kneel_loop','CriticalHitKneelLoop'),('kneel_end','CriticalHitKneelEnd')]:assert b.get_editor_property(prop)==clips[suffix]
 cfgpath=P/'Scripts/CaveTrollPlayable.json';cfg=json.loads(cfgpath.read_text(encoding='utf-8-sig'))
 for row in cfg['clips']:
  if row['suffix'] in clips:
   authored=next(a for a in data['clips'] if a['suffix']==row['suffix']);row.update(path=authored['path'],source=authored['source'],changed_bones=authored['changed_bones']);row.pop('wrist_max',None)
 cfg['animation_blueprint']=path;cfg['note']='Original retarget KneelStart/Loop with support-foot correction only. Getup retains Playable upper body. Other combat clips, grip and AI unchanged.'
 cfgpath.write_text(json.dumps(cfg,indent=2),encoding='utf8');r=dict(result='passed',unchanged=before,animation_blueprint=path)
except Exception:r=dict(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'configuration.json').write_text(json.dumps(r,indent=2),encoding='utf8')
if r['result']=='passed':
 p=P/'Scripts/preview_cave_troll_feet.py';exec(compile(p.read_text(),str(p),'exec'),{})
else:u.SystemLibrary.quit_editor()
