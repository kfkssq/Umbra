"""Read-only load/dependency/animation audit in Umbra after migration."""
import unreal as u
import json
from pathlib import Path
roots = ['/Game/Asset/DarkKnight01', '/Game/Asset/BlinkAndDashVFX']
r = u.AssetRegistryHelpers.get_asset_registry()
r.search_all_assets(True)
result = {'assets': [], 'failed': [], 'missing_game_dependencies': [], 'old_root_dependencies': [], 'redirectors': []}
opts = u.AssetRegistryDependencyOptions(include_hard_package_references=True, include_soft_package_references=True)
mesh_tools = u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
for root in roots:
    for a in r.get_assets_by_path(root, recursive=True):
        path = str(a.package_name)
        row = {'path': path, 'class': str(a.asset_class_path.asset_name)}
        obj = a.get_asset()
        if not obj:
            result['failed'].append(path)
        if row['class'] == 'ObjectRedirector': result['redirectors'].append(path)
        if isinstance(obj, u.AnimSequence):
            row['length'] = obj.get_play_length()
            row['skeleton'] = obj.get_editor_property('skeleton').get_path_name()
        if isinstance(obj, u.SkeletalMesh):
            row['skeleton'] = obj.get_editor_property('skeleton').get_path_name()
            row['material_slots'] = len(obj.get_editor_property('materials'))
            row['lod_count'] = mesh_tools.get_lod_count(obj)
            row['lod_vertices'] = [mesh_tools.get_num_verts(obj, i) for i in range(row['lod_count'])]
            pp = obj.get_editor_property('post_process_anim_blueprint')
            row['post_process'] = pp.get_path_name() if pp else None
        if isinstance(obj, u.Blueprint):
            row['status'] = str(obj.get_editor_property('status'))
        for dep in r.get_dependencies(path, opts) or []:
            dep = str(dep)
            if dep.startswith(('/Game/IronSpear_Content','/Game/BlinkAndDashVFX')):
                result['old_root_dependencies'].append([path,dep])
            if dep.startswith('/Game/') and not r.get_assets_by_package_name(dep):
                result['missing_game_dependencies'].append([path,dep])
        result['assets'].append(row)
out = Path(u.Paths.project_saved_dir()) / 'ImportDarkKnightBlink/umbra-audit.json'
out.write_text(json.dumps(result,indent=2),encoding='utf8')
u.log('DARK_KNIGHT_BLINK_AUDIT_COMPLETE')
