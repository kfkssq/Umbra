import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GreystoneMobileCombat';out.mkdir(exist_ok=True)
c=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter').generated_class())
s=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class())
d=s.initial_skill_slots[0].definition
bp=u.load_asset(c.mesh.anim_class.get_path_name().split('.')[0])
def prop(o,n):
 v=o.get_editor_property(n)
 return v.get_path_name() if isinstance(v,u.Object) else v if isinstance(v,(float,int,bool,str)) else str(v)
r={'definition':d.get_path_name(),'class':d.get_class().get_name(),'anim':bp.get_path_name(),'slot':str(s.initial_skill_slots[0]),'definition_values':{k:prop(d,k) for k in ['execution','toggle_primary_attack_mode','cast_while_moving','scale_cast_with_attack_speed','cast_phase_minimum_seconds','montage','play_rate','windup_end_time','windup_duration','strike_time','resource_cost','cooldown_seconds','target_line_length','mobile_cast_move_speed_multiplier','branch_tuning']},'movement':{k:prop(c.character_movement,k) for k in ['max_acceleration','ground_friction','braking_deceleration_walking','rotation_rate']},'reference':prop(c,'locomotion_animation_reference_speed')}
(out/'baseline.json').write_text(json.dumps(r,indent=2),encoding='utf8')
for obj,name in [(bp,'greystone-before.copy'),(u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Greystone_AnimBlueprint'),'official.copy')]:
 if obj:
  t=u.AssetExportTask();t.object=obj;t.filename=str(out/name);t.automated=True;t.prompt=False;assert u.Exporter.run_asset_export_task(t)
(out/'montage.txt').write_text(u.UmbraSkillEditorLibrary.describe_sparrow_combat_animation(bp,d.montage),encoding='utf8')
u.SystemLibrary.quit_editor()
