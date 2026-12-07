"""Bind the user-approved upper-body + feet composition on four enemy variants."""
import unreal as u, json
from pathlib import Path
upper = u.load_asset('/Game/Asset/Vefects/Free_Fire/Shared/Particles/NS_Fire_Small_Simple')
feet = u.load_asset('/Game/Combat/Elements/NS_PerfectFire_Feet_Preview')
assert upper and feet
paths = ['/Game/Enemies/DarkKnight/BP_KnightNormal', '/Game/Enemies/DarkKnight/BP_KnightElite',
         '/Game/Enemies/Skeleton/BP_SkeletonNormal', '/Game/Enemies/Skeleton/BP_SkeletonElite']
report = []
for path in paths:
    bp = u.load_asset(path)
    cdo = u.get_default_object(bp.generated_class())
    status = cdo.get_editor_property('statuses')
    rows = []
    for bone, scale in [('spine_02', .55), ('upperarm_l', .35), ('upperarm_r', .35), ('foot_l', 1.), ('foot_r', 1.)]:
        row = u.UmbraBurningAttachment()
        row.set_editor_property('system', feet if bone.startswith('foot') else upper)
        row.set_editor_property('bone', bone)
        row.set_editor_property('scale', u.Vector(scale, scale, scale))
        row.set_editor_property('height_offset', 5. if bone.startswith('foot') else 0.)
        row.set_editor_property('surface_offset', 9. if bone.startswith('foot') else 0.)
        rows.append(row)
    status.set_editor_property('burning_attachments', rows)
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    status = u.get_default_object(bp.generated_class()).get_editor_property('statuses')
    assert len(status.get_editor_property('burning_attachments')) == 5
    report.append({'enemy': path, 'attachments': 5, 'burning_duration': status.get_editor_property('burning_duration'),
                   'reaction_damage': status.get_editor_property('poison_fire_damage'),
                   'reaction_radius': status.get_editor_property('poison_fire_radius'),
                   'reaction_interval': status.get_editor_property('poison_fire_minimum_interval')})
(Path(u.Paths.project_saved_dir()) / 'EnemyFreeFireReview/bindings.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
