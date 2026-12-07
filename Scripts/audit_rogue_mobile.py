"""Read-only asset audit; run in a dedicated UE session, not a user's editor."""
import unreal as u
import json
from pathlib import Path
out = Path(u.Paths.project_saved_dir()) / 'RogueMobile'
out.mkdir(exist_ok=True)
bp = u.load_asset('/Game/Characters/Rogue/BP_Sparrow')
cdo = u.get_default_object(bp.generated_class())
anim = cdo.mesh.anim_class
abp = u.load_asset(anim.get_path_name().split('.')[0])
report = {'anim_class': anim.get_path_name()}
for name in ['RapidFire', 'PenetratingShot']:
    d = u.load_asset('/Game/Skills/Rogue/DA_' + name)
    report[name] = {p: str(d.get_editor_property(p)) for p in ['arrow_count','arrow_interval','resource_cost','cooldown_seconds','play_rate','strike_time','cast_while_moving','cast_socket']}
    (out / (name + '-before.txt')).write_text(u.UmbraSkillEditorLibrary.describe_sparrow_combat_animation(abp,d.montage),encoding='utf8')
for name, obj in [('Sparrow-before',abp),('Greystone-before',u.load_asset('/Game/ParagonGreystone/Characters/Heroes/Greystone/Greystone_AnimBlueprint'))]:
    if not obj: continue
    task=u.AssetExportTask();task.object=obj;task.filename=str(out/(name+'.copy'));task.automated=True;task.prompt=False
    report[name]=u.Exporter.run_asset_export_task(task)
(out/'assets-before.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
