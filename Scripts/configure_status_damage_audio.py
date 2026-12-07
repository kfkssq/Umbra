"""UE-only: audit existing periodic audio and add the shared poison damage family."""
import unreal as u
import json, shutil, datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/StatusDamageAudio';out.mkdir(exist_ok=True)
lib=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default');assert lib
report={'periodic':[], 'before':[]}
for path in u.EditorAssetLibrary.list_assets('/Game/Skills',recursive=True):
    if not path.rsplit('/',1)[-1].startswith('DA_'):continue
    asset=u.load_asset(path)
    if not isinstance(asset,u.UmbraSweepDefinition):continue
    report['periodic'].append({'asset':path,'elements':[
        dict(element=str(k),delivery=str(v.delivery),form=str(v.periodic_audio.form))
        for k,v in asset.enchantment_damage.items()]})
for e in lib.events:
    if e.event==u.UmbraAudioEvent.DAMAGE_IMPACT:
        report['before'].append(dict(form=str(e.match.damage_form),sounds=[s.get_path_name() for s in e.sounds],cooldown=e.cooldown,global_cooldown=e.global_cooldown))
backup=out/('backup_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));backup.mkdir()
shutil.copy2(root/'Content/Asset/Audio/Libraries/DA_Audio_Default.uasset',backup/'DA_Audio_Default.uasset')
sounds=[u.load_asset('/Game/Skills/Greystone/Audio/SW_Enchantment_'+name) for name in ['Sizzle14','Sizzle12']]
assert all(sounds) and all(not s.get_editor_property('looping') for s in sounds)
context=u.UmbraAudioContext();context.set_editor_property('damage_form',u.UmbraDamageAudioForm.POISON)
burn=next(e for e in lib.events if e.event==u.UmbraAudioEvent.DAMAGE_IMPACT and e.match.damage_form==u.UmbraDamageAudioForm.BURN)
row=u.UmbraAudioEntry()
row.set_editor_properties(dict(event=u.UmbraAudioEvent.DAMAGE_IMPACT,category=u.UmbraAudioCategory.COMBAT,
    match=context,sounds=sounds,spatial=True,volume=.5,pitch_min=.98,pitch_max=1.02,
    cooldown=1.,global_cooldown=.15,attenuation=burn.attenuation,concurrency=burn.concurrency))
rows=[e for e in lib.events if not (e.event==u.UmbraAudioEvent.DAMAGE_IMPACT and e.match.damage_form==u.UmbraDamageAudioForm.POISON)]
rows.append(row);lib.set_editor_property('events',rows)
assert u.EditorAssetLibrary.save_loaded_asset(lib,False)
report['poison']=dict(sounds=[s.get_path_name() for s in sounds],volume=.5,cooldown=1.,global_cooldown=.15)
(out/'binding.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('STATUS_DAMAGE_AUDIO_CONFIGURED')
