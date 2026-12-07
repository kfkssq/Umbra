"""Disable only placed new enemies, then inspect vendor mesh/material capabilities in UE."""
import unreal as u
import json
from pathlib import Path
out = Path(u.Paths.project_saved_dir()).resolve() / 'EnemyClassReview'
out.mkdir(exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
report = {'disabled': [], 'assets': []}
for a in actors.get_all_level_actors():
    if a.get_actor_label().startswith('Prototype_ARPG_'):
        a.set_editor_property('ai_behavior_enabled', False)
        report['disabled'].append(a.get_actor_label())
assert len(report['disabled']) == 3
assert level.save_current_level()
assert level.load_level('/Game/Maps/L_Prototype')
assert all(not a.get_editor_property('ai_behavior_enabled') for a in actors.get_all_level_actors()
           if a.get_actor_label().startswith('Prototype_ARPG_'))
for root in ['/Game/Asset/DarkKnightMaleFemale', '/Game/Asset/Undead_Knight']:
    for p in u.EditorAssetLibrary.list_assets(root):
        if not any(t in p for t in ['/Meshes/', '/Materials/', '/Blueprints/']):
            continue
        a = u.load_asset(p)
        if isinstance(a, u.SkeletalMesh):
            report['assets'].append({'path': p, 'type': 'SkeletalMesh', 'skeleton': a.get_editor_property('skeleton').get_path_name(),
                                     'materials': [str(m.material_slot_name) for m in a.materials]})
        elif isinstance(a, u.MaterialInstanceConstant):
            names = u.MaterialEditingLibrary.get_scalar_parameter_names(a)
            report['assets'].append({'path': p, 'type': 'MaterialInstance',
                'scalars': {str(n): u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(a,n) for n in names},
                'switches': {str(n): u.MaterialEditingLibrary.get_material_instance_static_switch_parameter_value(a,n) for n in u.MaterialEditingLibrary.get_static_switch_parameter_names(a)}})
(out/'inventory.json').write_text(json.dumps(report,indent=2),encoding='utf8')
