import unreal as u,json
from pathlib import Path
assert u.UmbraSkillEditorLibrary.configure_primary_allocation_ui()
r={}
for path in ['/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute','/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry']:
 b=u.load_asset(path);r[path]=u.UmbraSkillEditorLibrary.describe_widget(b)
Path(u.Paths.project_saved_dir(),'primary_authored.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
