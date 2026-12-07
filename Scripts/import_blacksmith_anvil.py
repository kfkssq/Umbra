"""Import the user-downloaded Quixel FBX through UE; never modify source binaries."""
import unreal as u
import json, hashlib
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
source = root / 'SourceAssets/QuixelBlacksmithAnvil'
dest = '/Game/Asset/QuixelBlacksmithAnvil'
out = root / 'Saved/BlacksmithAnvil'
out.mkdir(parents=True, exist_ok=True)
tools = u.AssetToolsHelpers.get_asset_tools()
assets = {}
for file in sorted(source.glob('*')):
    if file.suffix.lower() not in ('.fbx', '.jpg'):
        continue
    path = dest + '/' + file.stem
    obj = u.load_asset(path) if u.EditorAssetLibrary.does_asset_exist(path) else None
    if not obj:
        task = u.AssetImportTask()
        task.set_editor_properties(dict(filename=str(file), destination_path=dest,
            destination_name=file.stem, automated=True, replace_existing=False, save=True))
        if file.suffix.lower() == '.fbx':
            opts = u.FbxImportUI()
            opts.set_editor_properties(dict(import_mesh=True, import_materials=False,
                import_textures=False, import_as_skeletal=False,
                mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH))
            opts.static_mesh_import_data.combine_meshes = True
            opts.static_mesh_import_data.auto_generate_collision = False
            task.options = opts
        tools.import_asset_tasks([task])
        obj = u.load_asset(path)
    assert obj, str(file)
    assets[file.stem] = obj

mesh = assets['Blacksmith_Anvil_tmgtaedfa_Mid']
assert isinstance(mesh, u.StaticMesh)
prefix = 'Blacksmith_Anvil_tmgtaedfa_Mid_2K_'
for name, tex in assets.items():
    if not isinstance(tex, u.Texture2D):
        continue
    kind = name.removeprefix(prefix)
    tex.set_editor_property('srgb', kind == 'BaseColor')
    if kind == 'Normal':
        tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_NORMALMAP)
    elif kind != 'BaseColor':
        tex.set_editor_property('compression_settings', u.TextureCompressionSettings.TC_MASKS)
    u.EditorAssetLibrary.save_loaded_asset(tex, False)

mpath = dest + '/M_BlacksmithAnvil'
material = u.load_asset(mpath) if u.EditorAssetLibrary.does_asset_exist(mpath) else None
if not material:
    material = tools.create_asset('M_BlacksmithAnvil', dest, u.Material, u.MaterialFactoryNew())
    lib = u.MaterialEditingLibrary
    for i, (kind, prop) in enumerate([
        ('BaseColor', u.MaterialProperty.MP_BASE_COLOR),
        ('Normal', u.MaterialProperty.MP_NORMAL),
        ('Roughness', u.MaterialProperty.MP_ROUGHNESS),
        ('AO', u.MaterialProperty.MP_AMBIENT_OCCLUSION),
        ('Specular', u.MaterialProperty.MP_SPECULAR)]):
        node = lib.create_material_expression(material, u.MaterialExpressionTextureSampleParameter2D, -400, i * 220)
        node.set_editor_property('parameter_name', kind)
        node.set_editor_property('texture', assets[prefix + kind])
        node.set_editor_property('sampler_type', u.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind == 'Normal'
            else u.MaterialSamplerType.SAMPLERTYPE_COLOR if kind == 'BaseColor'
            else u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        assert lib.connect_material_property(node, 'RGB' if kind in ('BaseColor','Normal') else 'R', prop)
    # The supplied scan has specular/roughness, not a metallic mask. Do not make its wooden base metallic.
    lib.recompile_material(material)
for index in range(len(mesh.get_editor_property('static_materials'))):
    mesh.set_material(index, material)
sub = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
sub.remove_collisions(mesh)
assert sub.set_convex_decomposition_collisions(mesh, 8, 16, 100000)
mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag', u.CollisionTraceFlag.CTF_USE_SIMPLE_AND_COMPLEX)
assert u.EditorAssetLibrary.save_loaded_asset(material, False)
assert u.EditorAssetLibrary.save_loaded_asset(mesh, False)
report = {'mesh': mesh.get_path_name(), 'bounds_cm': str(mesh.get_bounds()),
    'lod_count': sub.get_lod_count(mesh), 'convex_collision_count': sub.get_convex_collision_count(mesh),
    'material': material.get_path_name(), 'assets': [v.get_path_name() for v in assets.values()],
    'source_sha256': {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in source.iterdir() if f.is_file()}}
assert report['convex_collision_count'] > 0
(out / 'import.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
u.log('ANVIL_IMPORT_PASS ' + json.dumps(report))
