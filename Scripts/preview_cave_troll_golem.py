"""Create a separate animation review map and reusable presentation Blueprint."""
import unreal as u, json, traceback, time
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P.parent if P.name=='Stage' else P/'Saved/TrollGolemImport'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools()
root='/Game/Enemies/CaveTroll';report={}
def load(p):
    a=u.load_asset(p);assert a,p;return a
def save(a):assert E.save_loaded_asset(a,False)
try:
    mesh=load('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll')
    idle=load(root+'/Animations/A_CT_Idle')
    # This club's local pivot is authored for the source animation's right hand.
    club=load('/Game/Asset/GiantGolem/Demo/Props/GiantClub/SMGiantClubHandR')
    bp_path=root+'/BP_CaveTrollGolemPreview'
    if E.does_asset_exist(bp_path):bp=load(bp_path)
    else:
        bp=E.duplicate_asset('/Game/Asset/GiantGolem/Demo/Characters/Mannequins/Meshes/BPGiantGolemNoBeardMann',bp_path)
        assert bp
    sub=u.get_engine_subsystem(u.SubobjectDataSubsystem);lib=u.SubobjectDataBlueprintFunctionLibrary
    meshes=[];seen=[];report['components']=[]
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        obj=lib.get_object_for_blueprint(lib.get_data(h),bp)
        if not obj or obj in seen:continue
        seen.append(obj);report['components'].append({'name':obj.get_name(),'class':obj.get_class().get_name()})
        if isinstance(obj,u.SkeletalMeshComponent):
            if 'beard' in obj.get_name().lower():
                obj.set_skeletal_mesh_asset(None);obj.set_visibility(False)
                continue
            meshes.append(obj);obj.set_skeletal_mesh_asset(mesh)
            obj.override_animation_data(idle,True,True,0.,1.)
            obj.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        elif isinstance(obj,u.StaticMeshComponent):obj.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    assert len(meshes)==1,len(meshes)
    u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
    level=u.get_editor_subsystem(u.LevelEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    path=root+'/Review/L_CaveTrollGolemReview'
    if E.does_asset_exist(path):assert level.load_level(path)
    else:
        assert level.new_level(path)
        floor=actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,-20))
        floor.static_mesh_component.set_static_mesh(load('/Engine/BasicShapes/Cube'))
        floor.set_actor_scale3d(u.Vector(65,65,.4));floor.set_actor_label('ReviewFloor')
        light=actors.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,1000),u.Rotator(pitch=-45,yaw=135))
        lc=light.get_component_by_class(u.DirectionalLightComponent);lc.set_mobility(u.ComponentMobility.MOVABLE);lc.set_intensity(5.)
        sky=actors.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,1000)).get_component_by_class(u.SkyLightComponent)
        sky.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        sky.set_editor_property('cubemap',load('/Engine/MapTemplates/Sky/DaylightAmbientCubemap'));sky.set_intensity(1.5)
        rows=[('Idle','Idle'),('Walk','MoveWalkForward'),('Combo','Attack3SwingCombo'),('Smash','AttackSwingSmashDown01'),('Stomp','AttackPowerStomp01'),('Kneel','CriticalHitKneelLoop')]
        available=E.list_assets(root+'/Animations',recursive=True,include_folder=False)
        for i,(label,suffix) in enumerate(rows):
            p=root+'/Animations/A_CT_'+suffix
            if not E.does_asset_exist(p):
                matches=[x.split('.')[0] for x in available if 'Walk' in x and 'Forward' in x]
                assert label=='Walk' and matches,p
                p=matches[0]
            a=actors.spawn_actor_from_class(bp.generated_class(),u.Vector((i//3)*1600,(i%3-1)*1300,0))
            a.set_actor_label('Review_'+label);a.set_folder_path('GolemAnimationReview')
            a.set_actor_scale3d(u.Vector(2.5,2.5,2.5))
            a.get_component_by_class(u.SkeletalMeshComponent).override_animation_data(load(p),True,True,0.,1.)
        player=actors.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector(-300,-500,0))
        player.set_actor_label('UE4_HumanScale_Reference')
        player.skeletal_mesh_component.set_skeletal_mesh_asset(load('/Game/Asset/GiantGolem/Demo/Characters/MannequinUE4/Meshes/SKMannequin'))
        # A fixed review camera is presentation only, not the game's combat camera.
        pos=u.Vector(3500,3400,2300);rot=u.MathLibrary.find_look_at_rotation(pos,u.Vector(600,0,350))
        camera=actors.spawn_actor_from_class(u.CameraActor,pos,rot)
        camera.set_actor_label('ReviewCamera');camera.set_editor_property('auto_activate_for_player',u.AutoReceiveInput.PLAYER0)
        u.EditorLevelLibrary.set_level_viewport_camera_info(pos,rot)
        assert level.save_current_level()
    report.update(status='passed',map=path,blueprint=bp_path)
except Exception:
    report.update(status='failed',error=traceback.format_exc());u.log_error(report['error'])
(out/'preview_authoring.json').write_text(json.dumps(report,indent=2),encoding='utf8')


