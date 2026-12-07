import unreal as u, json
from pathlib import Path
out = Path(u.Paths.project_saved_dir()) / 'GideonMerchant'
out.mkdir(exist_ok=True)
result = {'animations': [], 'dialogue': []}
base = '/Game/ParagonGideon/Characters/Heroes/Gideon/'
mesh = u.load_asset(base+'Meshes/Gideon')
result['mesh'] = mesh.get_path_name()
result['skeleton'] = mesh.get_editor_property('skeleton').get_path_name()
for name in ['Idle', 'Idle_Relaxed', 'Idle_Long', 'HeroPedestal_Idle']:
    a = u.load_asset(base+'Animations/'+name)
    result['animations'].append(dict(name=name, length=a.get_play_length(), skeleton=a.get_editor_property('skeleton').get_path_name(), additive=str(a.get_editor_property('additive_anim_type'))))
for path in u.EditorAssetLibrary.list_assets('/Game/ParagonGideon/Audio/DialogueWaves'):
    if any(s in path for s in ['ProfileIdle', 'ProfilePoke', 'Status_Idle', 'Draft', 'Emote_0']):
        a = u.load_asset(path)
        result['dialogue'].append(dict(path=path, text=str(a.get_editor_property('spoken_text'))))
(out/'inspection.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
u.SystemLibrary.quit_editor()
