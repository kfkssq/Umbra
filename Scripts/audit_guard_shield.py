import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GuardShield';out.mkdir(exist_ok=True)
d=u.load_asset('/Game/Skills/Greystone/DA_Guard');m=d.montage
a=u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/Deflect_InPlace')
p=u.load_asset('/Game/Asset/FANVFXCollection2/5_ParticleSystem/Shield/Shield_01/P_Shield_01_01')
r=dict(definition=d.get_path_name(),montage=m.get_path_name(),animation=a.get_path_name(),anim_length=a.sequence_length,play_rate=d.play_rate,duration=d.guard_duration,socket=str(d.cast_socket),offset=str(d.active_effect_offset),scale=str(d.active_effect_scale),particle=u.UmbraSkillEditorLibrary.describe_particle_system(p),emitters=u.UmbraSkillEditorLibrary.configure_storm_particle(p,0.))
(out/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
