"""Author only service presentation assets and add two tagged actors to L_Prototype.
Existing UI and original Paragon/Quixel assets are read, never rewritten.
"""
import unreal as u, json, traceback
from pathlib import Path
out = Path(u.Paths.project_saved_dir())/'GideonMerchant'
out.mkdir(exist_ok=True)
report = {}
try:
    tools = u.AssetToolsHelpers.get_asset_tools()
    dest = '/Game/Blueprints/Services'
    def asset(path):
        a = u.load_asset(path)
        assert a, path
        return a
    def widget(path):
        return asset(path).generated_class()
    def blueprint(name):
        path = dest+'/'+name
        if u.EditorAssetLibrary.does_asset_exist(path): return asset(path)
        f = u.BlueprintFactory()
        f.set_editor_property('parent_class', u.UmbraServiceActor)
        return tools.create_asset(name, dest, u.Blueprint, f)
    matpath = dest+'/M_ServiceHover'
    if u.EditorAssetLibrary.does_asset_exist(matpath):
        mat = asset(matpath)
    else:
        mat = tools.create_asset('M_ServiceHover', dest, u.Material, u.MaterialFactoryNew())
        mat.set_editor_property('blend_mode', u.BlendMode.BLEND_ADDITIVE)
        mat.set_editor_property('shading_model', u.MaterialShadingModel.MSM_UNLIT)
        lib = u.MaterialEditingLibrary
        lib.set_material_usage(mat, u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
        rim = lib.create_material_expression(mat, u.MaterialExpressionFresnel, -400, 0)
        rim.set_editor_property('exponent', 3.0)
        rim.set_editor_property('base_reflect_fraction', .035)
        color = lib.create_material_expression(mat, u.MaterialExpressionConstant3Vector, -400, 200)
        color.set_editor_property('constant', u.LinearColor(1.5,.8,.15))
        lib.connect_material_property(color, '', u.MaterialProperty.MP_EMISSIVE_COLOR)
        lib.connect_material_property(rim, '', u.MaterialProperty.MP_OPACITY)
        lib.recompile_material(mat)
        assert u.EditorAssetLibrary.save_loaded_asset(mat, False)
    merchant = blueprint('BP_GideonMerchant')
    cdo = u.get_default_object(merchant.generated_class())
    cdo.set_editor_property('conversation_icon', asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/BonusIcons/TransparentVersion/Chat_eq_icon_nb'))
    cdo.set_editor_property('conversation_yaw_offset', -90.0)
    cdo.set_editor_property('conversation_turn_speed', 90.0)
    base = '/Game/ParagonGideon/Characters/Heroes/Gideon/'
    for field, name in [('turn_left90','Turn_Left_90'), ('turn_right90','Turn_Right_90'),
                        ('turn_left180','Turn_Left_180'), ('turn_right180','Turn_Right_180')]:
        cdo.set_editor_property(field, asset(base+'Animations/'+name))
    mesh = asset(base+'Meshes/Gideon')
    idle = asset(base+'Animations/Idle_Relaxed')
    assert idle.get_editor_property('skeleton') == mesh.get_editor_property('skeleton')
    notifies = u.AnimationLibrary.get_animation_notify_events(idle)
    report['idle_notifies'] = [str(n) for n in notifies]
    # Avoid imported gameplay/VFX/audio notifies on a stationary service actor.
    if notifies:
        idlepath = dest+'/A_GideonMerchant_Idle'
        idle = asset(idlepath) if u.EditorAssetLibrary.does_asset_exist(idlepath) else tools.duplicate_asset('A_GideonMerchant_Idle',dest,idle)
        u.AnimationLibrary.remove_all_animation_notify_tracks(idle)
        assert not u.AnimationLibrary.get_animation_notify_events(idle)
        u.EditorAssetLibrary.save_loaded_asset(idle, False)
    cdo.character_mesh.set_skeletal_mesh_asset(mesh)
    cdo.character_mesh.set_editor_property('animation_mode', u.AnimationMode.ANIMATION_SINGLE_NODE)
    data = cdo.character_mesh.get_editor_property('animation_data')
    data.set_editor_property('anim_to_play', idle)
    data.set_editor_property('saved_looping', True)
    cdo.character_mesh.set_editor_property('animation_data', data)
    for name, value in dict(display_name='行商', idle_animation=idle, hover_material=mat,
        service_widget_class=widget('/Game/UI/Dialogue/WBP_MerchantDialogue'),
        trade_widget_class=widget('/Game/UI/Shop/WBP_Shop'), forge_widget_class=widget('/Game/UI/Forge/WBP_WeaponUpgrade'),
        greeting_voice=asset('/Game/ParagonGideon/Audio/Wavs/Gideon_Emote_050'),
        farewell_voice=asset('/Game/ParagonGideon/Audio/Wavs/Gideon_Emote_010'),
        response_voice=asset('/Game/ParagonGideon/Audio/Wavs/Gideon_DraftLock_010')).items():
        cdo.set_editor_property(name,value)
    u.BlueprintEditorLibrary.compile_blueprint(merchant)
    assert u.EditorAssetLibrary.save_loaded_asset(merchant,False)
    anvil = blueprint('BP_InteractiveAnvil')
    cdo = u.get_default_object(anvil.generated_class())
    prop = asset('/Game/Asset/QuixelBlacksmithAnvil/Blacksmith_Anvil_tmgtaedfa_Mid')
    cdo.prop_mesh.set_static_mesh(prop)
    bounds = prop.get_bounds()
    cdo.prop_mesh.set_relative_scale3d(u.Vector(1.5,1.5,1.5))
    cdo.prop_mesh.set_relative_location(u.Vector(0,0,(bounds.box_extent.z-bounds.origin.z)*1.5),False,False)
    cdo.set_editor_property('block_prop_walking', True)
    cdo.set_editor_property('display_name','铁砧 · 武器强化')
    cdo.set_editor_property('hover_material',mat)
    cdo.set_editor_property('service_widget_class',widget('/Game/UI/Forge/WBP_WeaponUpgrade'))
    u.BlueprintEditorLibrary.compile_blueprint(anvil)
    assert u.EditorAssetLibrary.save_loaded_asset(anvil,False)
    pc = asset('/Game/Blueprints/Player/BP_UmbraPlayerController')
    u.get_default_object(pc.generated_class()).set_editor_property('interaction_cursor_texture',asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/Cursors/Cursor_Hand'))
    u.BlueprintEditorLibrary.compile_blueprint(pc)
    assert u.EditorAssetLibrary.save_loaded_asset(pc,False)
    level = u.get_editor_subsystem(u.LevelEditorSubsystem)
    actors = u.get_editor_subsystem(u.EditorActorSubsystem)
    assert level.load_level('/Game/Maps/L_Prototype')
    allactors = actors.get_all_level_actors()
    starts = [a for a in allactors if isinstance(a,u.PlayerStart)]
    assert starts, 'No player start; do not guess placement'
    start = starts[0].get_actor_location()
    report['player_start'] = str(start)
    report['scene_actors'] = [dict(label=a.get_actor_label(), location=str(a.get_actor_location())) for a in allactors if isinstance(a,u.StaticMeshActor) or isinstance(a,u.PlayerStart)]
    report['placed'] = []
    world = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    for bp, tag, offset in [(merchant,'UmbraService_Gideon',u.Vector(320,-240,0)),(anvil,'UmbraService_Anvil',u.Vector(320,20,0))]:
        existing = [a for a in allactors if tag in [str(t) for t in a.tags]]
        assert len(existing)<=1
        if existing:
            actor = existing[0]
        else:
            point = start+offset
            # Trace the actual level floor; ignore other actors' presentation volumes.
            hit = u.SystemLibrary.line_trace_single(world,point+u.Vector(0,0,300),point-u.Vector(0,0,1000),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[],u.DrawDebugTrace.NONE,True)
            assert hit, 'No floor at proposed service position'
            loc = hit.to_tuple()[4]
            actor = actors.spawn_actor_from_object(bp,loc,u.Rotator(pitch=0,yaw=180,roll=0))
            actor.tags = [tag]
            actor.set_actor_label('Gideon Merchant' if bp==merchant else 'Interactive Blacksmith Anvil')
        actor.set_actor_rotation(u.Rotator(pitch=0,yaw=180,roll=0),True)
        report['placed'].append(dict(path=actor.get_path_name(),location=str(actor.get_actor_location()),class_path=actor.get_class().get_path_name()))
    assert level.save_current_level()
    report['result']='passed'
except Exception:
    report.update(result='failed',error=traceback.format_exc())
    u.log_error(report['error'])
finally:
    (out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    u.SystemLibrary.quit_editor()
