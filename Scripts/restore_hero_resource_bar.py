"""Explicit resource-bar rollback. No other UI asset is allowed to change."""
import unreal as u
from pathlib import Path
import hashlib, json, gc

def main():
 root=Path(u.Paths.project_content_dir()).resolve()/'UI'
 out=Path(u.Paths.project_saved_dir()).resolve()/'ResourceBarRestore';out.mkdir(exist_ok=True)
 def hashes():return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*.uasset')}
 before=hashes()
 assert u.UmbraSkillEditorLibrary.restore_hero_resource_bar_style()
 after=hashes()
 changed=[p for p in after if before.get(p)!=after[p]]
 assert set(changed)<={'HUD/WBP_PlayerResourceBar.uasset'},changed
 (out/'configure.json').write_text(json.dumps({'result':'passed','changed':changed},indent=2),encoding='utf8')
 u.log('RESOURCE_BAR_RESTORED_ONLY')
main()
gc.collect()
