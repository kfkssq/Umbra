"""Explicit migration to six parchment pages. Existing production skills stay unchanged."""
import unreal as u
import json,hashlib,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved'/'SkillPages';out.mkdir(parents=True,exist_ok=True)
definitions=[s.definition for s in u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class()).initial_skill_slots]
assert len(definitions)==6 and all(definitions)
def digest(d):return hashlib.sha256((root/'Content'/(d.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')).read_bytes()).hexdigest()
before=[digest(d) for d in definitions]
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for path in ['UI/Skills/WBP_SkillTree.uasset','UI/CharacterMenu/WBP_CharacterMenu.uasset']:
    dest=backup/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/'Content'/path,dest)
assert u.UmbraSkillEditorLibrary.migrate_skill_pages(definitions)
assert before==[digest(d) for d in definitions]
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree');ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
assert 'OverviewButton' not in ws and 'StoneBackdrop' not in ws
assert ws['SkillPageSwitcher'].get_num_widgets()==6
assert 'ViewportScale' not in ws
assert ws['ScreenCanvas'].get_parent()==ws['SkillPageRoot']
assert ws['ParchmentSkillPages'].get_parent()==ws['ScreenCanvas']
assert ws['ParchmentSkillPages'].slot.get_size()==u.Vector2D(1110,620)
assert 'CompactSkillPanels' in ws
for removed in ['NavigationHint','UpgradeAvailability','NextLevelHeading','SelectedSkillLevel','SelectedSkillName','SelectedSkillIcon','PreviewCurrent0','UpgradeRequirements','DescriptionHeading']:
    assert removed not in ws,removed
assert ws['HeaderPanel'].slot.get_position()==u.Vector2D(0,0)
assert ws['HeaderPanel'].slot.get_size()==u.Vector2D(1695,110)
assert ws['DetailPanel'].slot.get_position().x+ws['DetailPanel'].slot.get_size().x==1695
assert len({ws[name].brush.resource_object.get_path_name() for name in ['HeaderPanel','ShortcutPanel','DetailPanel']})>=2
for w in ws.values():
    brushes=[w.brush] if isinstance(w,u.Image) else []
    if isinstance(w,u.Button):
        brushes += [w.widget_style.normal,w.widget_style.hovered,w.widget_style.pressed,w.widget_style.disabled]
    for brush in brushes:
        assert not brush.resource_object or '/SpecialFrames/' not in brush.resource_object.get_path_name(),w.get_name()
for name in ['AvailablePoints','ZoomLabel']+[f'ShortcutLevel{i}' for i in range(6)]:
    assert name+'Frame' in ws,name
assert len([w for w in ws.values() if isinstance(w,u.UmbraSkillTreeNode)])==42
for i in range(6):
    assert ws['SkillNode_%d_0'%i].get_parent()==ws['SkillPage%d'%i]
assert 'Paper_01' in ws['ParchmentSkillPages'].brush.resource_object.get_path_name()
(out/'assets.json').write_text(json.dumps({'backup':str(backup),'pages':6,'nodes':42,'paper':ws['ParchmentSkillPages'].brush.resource_object.get_path_name(),'definitions_unchanged':True},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
