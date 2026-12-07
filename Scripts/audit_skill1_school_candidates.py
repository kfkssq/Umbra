"""Read vendor showcase component transforms and full Niagara configurations. Never save."""
import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'Skill1Schools';out.mkdir(exist_ok=True)
rows=[]
maps=['/Game/Asset/StylizedSlashesVol1/Maps/Map_StylizedSlashesV1_EzrealSlashes','/Game/Asset/SlashTrailElemental/Map/Overview']
for path in maps:
 u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(path)
 for actor in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
  for c in actor.get_components_by_class(u.NiagaraComponent):
   s=c.get_asset()
   if s:
    rows.append(dict(map=path,actor=actor.get_actor_label(),system=s.get_path_name(),transform=str(c.get_world_transform())))
    (out/(s.get_name()+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(s,[]),encoding='utf8')
for name in ['NS_IceCrystal','NS_Iceicle3D','NS_PoisonSkullFish','NS_VenomDart','NS_FireBall']:
 s=u.load_asset('/Game/Asset/ProjectileHitVFX/NS/'+name)
 if s:(out/(name+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(s,[]),encoding='utf8')
(out/'showcase.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
d=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
fields=['skill_id','execution','projectile_visual_class','projectile_visual_rotation','projectile_visual_reference_width','projectile_initial_speed','projectile_max_speed','target_line_length','target_line_half_width','cooldown_seconds','projectile_sound','strike_sound','damage']
values={}
for k in fields:
 try:values[k]=str(d.get_editor_property(k))
 except Exception as e:values[k]=str(e)
(out/'definition-before.json').write_text(json.dumps(values,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
