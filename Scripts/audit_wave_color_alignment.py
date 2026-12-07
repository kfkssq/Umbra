import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SlashWaveVFX'
for name,path in [('original','/Game/Asset/Barbar/Particles/Projectiles/PS_Projectile_Ground'),('current','/Game/Skills/Greystone/FX/NS_SlashWave_ArcOnly')]:
 s=u.load_asset(path)
 (out/('presentation-'+name+'.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(s,[]),encoding='utf8')
mat=u.load_asset('/Game/Asset/Barbar/Materials/Sparks/MI_Flare_Spike');r={}
for typ in ['scalar','vector']:
 names=getattr(u.MaterialEditingLibrary,'get_'+typ+'_parameter_names')(mat)
 r[typ]={str(n):str(getattr(u.MaterialEditingLibrary,'get_material_instance_'+typ+'_parameter_value')(mat,n)) for n in names}
r['parent']=str(mat.get_editor_property('parent'))
(out/'arc-material-parameters.json').write_text(json.dumps(r,indent=2),encoding='utf8')
