"""Run through matching UE Editor. Import five approved sources and bind cold/poison sustain."""
import unreal as u
from pathlib import Path
import json, shutil, datetime
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/EnchantmentAudio'
records=json.loads((root/'Docs/EnchantmentAudioSources.json').read_text())['sources']
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def save(a):
    assert u.EditorAssetLibrary.save_loaded_asset(a,False),a.get_path_name()
sounds={}
for r in records:
    for filekey,assetkey,isloop in [('original_wav','original_asset',False),('derived_wav','derived_asset',r['looping'])]:
        path=r[assetkey]
        task=u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(root/r[filekey]),destination_path=path.rsplit('/',1)[0],destination_name=path.rsplit('/',1)[1],automated=True,replace_existing=True,save=True))
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        sound=u.load_asset(path);assert isinstance(sound,u.SoundWave)
        sound.set_editor_property('looping',isloop)
        sound.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
        save(sound)
        if assetkey=='derived_asset':sounds[r['name']]=sound
for path in ['/Game/Skills/Greystone/DA_SwordStorm','/Game/Skills/Greystone/DA_BattleFocus']:
    d=u.load_asset(path);assert d
    src=root/'Content'/(path.removeprefix('/Game/')+'.uasset')
    dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    rows=dict(d.get_editor_property('enchantment_audio'))
    cold=u.UmbraEnchantmentAudio();cold.set_editor_properties(dict(loop=sounds['ColdWind'],detail_loop=sounds['Sparkly'],loop_volume=.4,detail_volume=.22))
    poison=u.UmbraEnchantmentAudio();poison.set_editor_properties(dict(loop=sounds['Underwater'],accents=[sounds['Sizzle14'],sounds['Sizzle12']],loop_volume=.4,accent_volume=.5,interval_min=.15,interval_max=.5))
    rows[u.UmbraWeaponDamageType.COLD]=cold;rows[u.UmbraWeaponDamageType.POISON]=poison
    d.set_editor_property('enchantment_audio',rows);save(d)
    assert len(d.enchantment_audio[u.UmbraWeaponDamageType.POISON].accents)==2
(out/'imported.json').write_text(json.dumps(dict(result='passed',sources=5,derived=5,skills=['SwordStorm','BattleFocus']),indent=2))
u.SystemLibrary.quit_editor()
