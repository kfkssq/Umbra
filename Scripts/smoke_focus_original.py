"""Rendered held-sword checks. Numeric inputs supplement, never replace, screenshot review."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'FocusOriginal';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
cases=[0]
if '-FocusOtherElements' in u.SystemLibrary.get_command_line():cases=[2,4,-1,1,3,5]
state={'stage':'start','cases':[]};started=time.monotonic();world=player=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def value(v):return v[0] if isinstance(v,tuple) else v
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/('other_pie.json' if '-FocusOtherElements' in u.SystemLibrary.get_command_line() else 'fire_pie.json')).write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def inspect(actor,c,d):
    style=dict(d.focus_school_visuals).get([u.UmbraWeaponDamageType.FIRE,u.UmbraWeaponDamageType.LIGHTNING,u.UmbraWeaponDamageType.COLD,u.UmbraWeaponDamageType.RADIANT,u.UmbraWeaponDamageType.POISON,u.UmbraWeaponDamageType.SHADOW][c['school']]) if c['school']>=0 else None
    if not style:return
    children=u.GameplayStatics.get_all_actors_of_class(world,style.source_visual);assert len(children)==1,'source prefab missing/stacked'
    mesh=children[0].get_component_by_class(u.SkeletalMeshComponent);bounds=mesh.skeletal_mesh_asset.get_bounds()
    tip=u.MathLibrary.transform_location(mesh.get_world_transform(),bounds.origin+u.Vector(0,0,bounds.box_extent.z))
    fx=next(x for x in actor.get_components_by_class(u.NiagaraComponent) if x.get_name()=='FocusSwordTrail')
    assert fx.get_asset()==style.trail and fx.is_active()
    center=player.get_actor_location();anchor=value(fx.get_variable_position('User.OrbitBladePosition'));facing=value(fx.get_variable_vec3('User.OrbitBladeFacing'));width=value(fx.get_variable_float('User.OrbitTrailWidth'))
    error=(center+anchor+facing*(width*.5)-tip).length();assert error<.2,('tip',error)
    assert (fx.get_world_location()-center).length()<.2,'history frame left behind'
    assert abs(fx.get_world_rotation().pitch)+abs(fx.get_world_rotation().yaw)+abs(fx.get_world_rotation().roll)<.01
    c['max_tip_error_cm']=max(c.get('max_tip_error_cm',0),error)
    positions=L.read_orbit_trail_positions(actor,style.trail)
    if positions:
        gap=min((p-anchor).length() for p in positions);c['max_cpu_head_gap_cm']=max(c.get('max_cpu_head_gap_cm',0),gap)
        assert gap<2.,('ribbon head gap',gap)
    c['cpu_samples']=max(c.get('cpu_samples',0),len(positions));c['sample_count']=c.get('sample_count',0)+1
def tick(dt):
    global world,player
    try:
        assert time.monotonic()-started<300,'timeout'
        if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);assert player
            target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
            player.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',500.)
            u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0');u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            state['materials']=[str(x) for x in player.mesh.get_materials()];state['stage']='next'
        if state['stage']=='next':
            if not cases:finish();return
            school=cases.pop(0);assert L.configure_element_school_test(player,5,school)
            c={'school':school};state['case']=c;state['cases'].append(c);state['stamp']=u.GameplayStatics.get_time_seconds(world)
            assert L.inject_skill_test_input(player,5);state['stage']='run';return
        if state['stage']!='run':return
        c=state['case'];age=u.GameplayStatics.get_time_seconds(world)-state['stamp'];d=player.player_state.initial_skill_slots[5].definition
        if age>.1:L.inject_skill_test_input(player,5,False)
        actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraFocusVisual)
        if 1.3<age<5.7:
            assert len(actors)==1,'focus missing or stacked'
            if age<2 or 2.6<age<3 or 4<age<4.4:inspect(actors[0],c,d)
            if not c.get('snapshot'):
                assert L.configure_element_school_test(player,5,-1);c['snapshot']=True
        if age>2 and not c.get('idle'):shot(str(c['school'])+'_idle');c['idle']=True
        if 2.1<age<3.1:L.inject_movement_test_input(player,u.Vector2D(-1,0))
        if age>3.05 and not c.get('move'):shot(str(c['school'])+'_moving');c['move']=True
        if age>3.5 and not c.get('swing'):
            montage=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash').montage
            assert player.mesh.get_anim_instance().montage_play(montage,1.)>0
            c['swing']=True
        for t in [3.75,3.95,4.5,4.75]:
            key='swing_'+str(t)
            if age>t and not c.get(key):shot(str(c['school'])+'_'+key);c[key]=True
        if age>d.focus_duration+2:
            assert not actors,'expiry leaked focus actor'
            for style in d.focus_school_visuals.values():assert not u.GameplayStatics.get_all_actors_of_class(world,style.source_visual),'prefab leak'
            assert state['materials']==[str(x) for x in player.mesh.get_materials()],'character materials changed'
            c['cleanup']=True;state['stage']='next'
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)

