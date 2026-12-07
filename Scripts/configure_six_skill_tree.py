"""Approved one-time skill-tree migration. Resolve current six definitions; preserve tuning."""
import unreal as u
import json, hashlib, shutil, datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved'/'SixSkillTree';out.mkdir(parents=True,exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bp=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
slots=list(u.get_default_object(bp.generated_class()).initial_skill_slots)
assert len(slots)==6, 'Expected current six production slots'
definitions=[s.definition for s in slots]
assert all(definitions) and len({d.get_path_name() for d in definitions})==6
paths=['UI/Skills/WBP_SkillTree.uasset','UI/CharacterMenu/WBP_CharacterMenu.uasset']
for path in paths:
    source=root/'Content'/path
    target=backup/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
def asset_hash(d):
    path=root/'Content'/(d.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
    return hashlib.sha256(path.read_bytes()).hexdigest()
before=[asset_hash(d) for d in definitions]
assert u.UmbraSkillEditorLibrary.migrate_six_skill_tree(definitions)
assert before==[asset_hash(d) for d in definitions], 'Skill tuning assets must remain unchanged'
tree=u.load_asset('/Game/UI/Skills/WBP_SkillTree')
widgets=list(u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(tree))
nodes=[w for w in widgets if isinstance(w,u.UmbraSkillTreeNode)]
assert len(nodes)==42
for i,d in enumerate(definitions):
    assert len([n for n in nodes if n.skill_index==i and not n.shortcut])==6
    assert all(n.definition==d for n in nodes if n.skill_index==i)
report={'backup':str(backup),'node_count':len(nodes),'skills':[{'name':str(d.display_name),'asset':d.get_path_name(),'icon':d.icon.get_path_name(),'description':str(d.description),'sha256':before[i]} for i,d in enumerate(definitions)]}
(out/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
