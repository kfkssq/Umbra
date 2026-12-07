"""Import warrior-pack-style redraws; only replace Rogue icon references and frame override."""
import unreal as u
import json, hashlib
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/RogueIconReview'
out.mkdir(parents=True, exist_ok=True)
report = {'icons': [], 'widgets': []}
content = root / 'Content'
def hashes():
    paths = [content/'UI', content/'Skills/Rogue', content/'Skills/Greystone', content/'Characters/Rogue/UI']
    return {p.relative_to(content).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for d in paths for p in d.rglob('*.uasset')}
before = hashes()
for name in ['RapidFire','PenetratingShot','ArrowRain']:
    definition = u.load_asset('/Game/Skills/Rogue/DA_'+name)
    assert definition
    old = definition.icon.get_path_name()
    task = u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(root/'SourceArt/Rogue/SkillIconsWarriorStyle'/f'{name}.png'),
        destination_path='/Game/UI/Icons/Rogue',destination_name='T_'+name+'_WarriorStyle',
        automated=True,replace_existing=True,save=False))
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    texture = u.load_asset('/Game/UI/Icons/Rogue/T_'+name+'_WarriorStyle')
    assert isinstance(texture,u.Texture2D)
    texture.set_editor_properties(dict(compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
        lod_group=u.TextureGroup.TEXTUREGROUP_UI,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,
        srgb=True,never_stream=True))
    assert u.EditorAssetLibrary.save_loaded_asset(texture,False)
    definition.set_editor_property('icon',texture)
    assert u.EditorAssetLibrary.save_loaded_asset(definition,False)
    report['icons'].append({'definition':definition.get_path_name(),'before':old,'after':texture.get_path_name()})

green=u.load_asset('/Game/Asset/fantasy_gui_4/textures/quality/fg4_slotGreen')
assert isinstance(green,u.Texture2D)
for path in ['/Game/UI/Skills/WBP_SkillSlot','/Game/UI/Skills/WBP_SkillBar']:
    bp=u.load_asset(path)
    cdo=u.get_default_object(bp.generated_class())
    widgets=list(u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp))
    if isinstance(cdo,u.UmbraSkillSlotWidget): widgets.append(cdo)
    count=0
    for widget in widgets:
        if not isinstance(widget,u.UmbraSkillSlotWidget):continue
        original=widget.get_editor_property('frame_texture')
        widget.set_editor_property('rogue_frame_texture',green)
        assert widget.get_editor_property('frame_texture')==original
        report['widgets'].append({'asset':path,'widget':widget.get_name(),'original':str(original),'rogue':green.get_path_name()})
        count+=1
    assert count>0,path
    assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
after=hashes()
report['changed']=[p for p,h in after.items() if before.get(p)!=h]
allowed={'UI/Skills/WBP_SkillSlot.uasset','UI/Skills/WBP_SkillBar.uasset'}
allowed.update('Skills/Rogue/DA_'+n+'.uasset' for n in ['RapidFire','PenetratingShot','ArrowRain'])
allowed.update('UI/Icons/Rogue/T_'+n+'_WarriorStyle.uasset' for n in ['RapidFire','PenetratingShot','ArrowRain'])
assert set(report['changed'])<=allowed,report['changed']
report['result']='passed'
(out/'authoring.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
