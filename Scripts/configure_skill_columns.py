"""User-approved three-column migration; edit/save assets only through Unreal."""
import unreal as u,json,shutil,datetime,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved'/'SkillColumns';out.mkdir(parents=True,exist_ok=True)
definitions=[s.definition for s in u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class()).initial_skill_slots]
def digest(d):return hashlib.sha256((root/'Content'/(d.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')).read_bytes()).hexdigest()
before=[digest(d) for d in definitions]
backup=out/('before_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'.uasset');shutil.copy2(root/'Content/UI/Skills/WBP_SkillTree.uasset',backup)
assert u.UmbraSkillEditorLibrary.migrate_skill_columns()
assert before==[digest(d) for d in definitions]
bp=u.load_asset('/Game/UI/Skills/WBP_SkillTree');ws={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for name in ['HeaderPanel','ShortcutPanel']:assert 'info_window_2' in ws[name].brush.resource_object.get_path_name()
assert ws['LeftPanel'].brush.resource_object==ws['DetailPanel'].brush.resource_object
for i in range(6):
    assert f'ShortcutLabel{i}' not in ws and f'SkillTitle{i}' not in ws
    assert 'fg4_slotYellow' in ws[f'SkillShortcut{i}'].widget_style.normal.resource_object.get_path_name()
    assert 'fg4_slotTooltip1' in ws[f'ShortcutLevel{i}Frame'].brush.resource_object.get_path_name()
assert ws['SkillDescriptionScroll'].get_parent()==ws['RightColumn']
assert ws['TreeViewport'].get_parent()==ws['MiddleColumn']
assert ws['SkillTabs'].get_parent()==ws['MiddleColumn']
assert len([w for w in ws.values() if isinstance(w,u.UmbraSkillTreeNode)])==42
(out/'assets.json').write_text(json.dumps({'result':'passed','backup':str(backup),'body_font':str(ws['SelectedSkillDescription'].font),'frame':ws['HeaderPanel'].brush.resource_object.get_path_name(),'definition_hashes_unchanged':True},ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
