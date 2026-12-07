"""Close source wall-bay floor joints and prepare a neutral presentation backdrop."""
import unreal as u,json,sys,traceback
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from hallowed_samples_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSamples'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
r={'floor_extensions':0}
def place(m,pos,label):
    a=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector());a.static_mesh_component.set_static_mesh(m)
    o=m.get_bounds().origin;a.set_actor_location(u.Vector(pos[0]-o.x,pos[1]-o.y,pos[2]-o.z),False,False)
    a.set_actor_label(label);a.set_folder_path('SampleRefinements');return a
try:
    assert level.load_level(MAP)
    assert not any(a.get_actor_label()=='Samples_Backdrop' for a in actors.get_all_level_actors()),'Refinement already saved'
    floor=u.load_asset('/Game/Asset/HallowedDepths/Meshes/Modules/SM_Floor_Crypt_Var_01')
    cube=u.load_asset('/Engine/BasicShapes/Cube')
    for sample in SAMPLES:
        grid=cells(sample);extended=set()
        for i,j in grid:
            for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                if (i+dx,j+dy) not in grid:
                    extended.update([(i+dx,j+dy),(i+2*dx,j+2*dy)])
        for i,j in sorted(extended-grid):
            place(floor,((i+.5)*400,(j+.5)*400,-floor.get_bounds().box_extent.z),sample['id']+'_NicheFloor')
            r['floor_extensions']+=1
    mat_path='/Game/Dungeons/HallowedDepths/Review/M_Samples_Backdrop'
    mat=u.load_asset(mat_path) if u.EditorAssetLibrary.does_asset_exist(mat_path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_Samples_Backdrop','/Game/Dungeons/HallowedDepths/Review',u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    node=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionConstant3Vector)
    node.set_editor_property('constant',u.LinearColor(.006,.007,.009,1))
    u.MaterialEditingLibrary.connect_material_property(node,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    u.MaterialEditingLibrary.recompile_material(mat);assert u.EditorAssetLibrary.save_loaded_asset(mat,False)
    a=place(cube,(9000,3500,-220),'Samples_Backdrop');a.set_actor_scale3d(u.Vector(500,350,.2));a.static_mesh_component.set_material(0,mat);a.set_actor_enable_collision(False)
    for a in actors.get_all_level_actors():
        label=a.get_actor_label()
        if '_GroundWear' in label:a.set_actor_location(a.get_actor_location()+u.Vector(-150,250,0),False,False)
        if isinstance(a,u.PointLight) and '_Sconce' in label and 'light_parameters' not in r:
            r['light_parameters']={k:str(a.light_component.get_editor_property(k)) for k in ['intensity','intensity_units','light_color','temperature']}
    assert level.save_current_level();r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'refinement.json').write_text(json.dumps(r,indent=2),encoding='utf8')
