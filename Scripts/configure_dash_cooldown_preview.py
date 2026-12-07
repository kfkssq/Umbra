"""UE editor: temporary zero dash cooldown; pass -RestoreDashCooldown for 5 seconds."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/DashCooldownPreview'
out.mkdir(parents=True, exist_ok=True)
seconds = 5. if '-RestoreDashCooldown' in u.SystemLibrary.get_command_line() else 0.
backup = out / 'Backup' / datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
paths = {'/Game/Skills/Survival/DA_BlinkDash', '/Game/Skills/Survival/DA_GreystoneEvade'}
for path in ['/Game/Blueprints/Player/BP_UmbraPlayerState', '/Game/Characters/Rogue/BP_SparrowPlayerState']:
    bp = u.load_asset(path)
    assert bp, path
    definition = u.get_default_object(bp.generated_class()).initial_skill_slots[7].definition
    assert definition.execution == u.UmbraSkillExecution.BLINK_DASH
    paths.add(definition.get_path_name().split('.')[0])
report = []
for path in sorted(paths):
    asset = u.load_asset(path)
    assert asset and asset.execution == u.UmbraSkillExecution.BLINK_DASH, path
    src = root / 'Content' / (path.removeprefix('/Game/') + '.uasset')
    dst = backup / src.relative_to(root / 'Content')
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    report.append(dict(asset=path, previous=asset.cooldown_seconds, current=seconds))
    asset.set_editor_property('cooldown_seconds', seconds)
    assert u.EditorAssetLibrary.save_loaded_asset(asset, False)
(out / 'configuration.json').write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('DASH_COOLDOWN_PREVIEW_SAVED ' + str(seconds))
