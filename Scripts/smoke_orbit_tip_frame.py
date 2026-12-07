"""Readback PIE: physical tip alignment, translating local frame, circular history and cleanup."""
import unreal as u,time,json,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'OrbitTipFrame';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','cases':[]};started=time.monotonic();stamp=started
cases=['fire_stationary','fire_moving','fire_recall','ice_stationary','ice_moving','ice_recall','neutral']
world=player=None
u.EditorPythonScripting.set_keep_python_script_alive(True)

def value(result):
    if isinstance(result,tuple):
        assert result[1],'missing Niagara user parameter'
        return result[0]
    return result

def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'result.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()

def inspect(c,orbit,d):
    center=player.get_actor_location()
    delta=orbit.get_actor_location()-center
    assert abs(math.hypot(delta.x,delta.y)-d.orbit_radius)<.2,'orbit radius'
    fx=next(x for x in orbit.get_components_by_class(u.NiagaraComponent) if x.is_active())
    prefab_class=d.orbit_fire_visual if c['name'].startswith('fire') else d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].source_visual
    actors=u.GameplayStatics.get_all_actors_of_class(world,prefab_class);assert len(actors)==1
    mesh=actors[0].get_component_by_class(u.SkeletalMeshComponent)
    bounds=mesh.get_editor_property('skeletal_mesh_asset').get_bounds()
    transform=mesh.get_world_transform()
    endpoints=[u.MathLibrary.transform_location(transform,bounds.origin+u.Vector(0,0,sign*bounds.box_extent.z)) for sign in [-1,1]]
    tip=max(endpoints,key=lambda p:math.hypot(p.x-center.x,p.y-center.y))
    facing=value(fx.get_variable_vec3('User.OrbitBladeFacing'))
    anchor=value(fx.get_variable_position('User.OrbitBladePosition'))
    sample_tip=value(fx.get_variable_position('User.OrbitBladeTipPosition'))
    width=value(fx.get_variable_float('User.OrbitTrailWidth'))
    error=(center+anchor+facing*(width*.5)-tip).length()
    assert error<.2,'ribbon outer edge is not at physical sword tip'
    assert (center+sample_tip-tip).length()<.2,'secondary particles not sampled at tip'
    assert (fx.get_world_location()-center).length()<.2,'trail frame left behind on ground'
    rotation=fx.get_world_rotation()
    assert abs(rotation.pitch)+abs(rotation.yaw)+abs(rotation.roll)<.01,'trail frame rotates with sword'
    c['tip_error_cm']=max(c.get('tip_error_cm',0),error);c['width_cm']=width
    positions=L.read_orbit_trail_positions(orbit,fx.get_asset())
    if c['name'].startswith('ice'):assert len(positions)>4,'missing continuous ice ribbon'
    if positions:
        radius=math.hypot(anchor.x,anchor.y)
        circle_error=max(abs(math.hypot(p.x,p.y)-radius) for p in positions)
        c['circle_error_cm']=max(c.get('circle_error_cm',0),circle_error)
        assert circle_error<2.,'history is not circular in the owner frame: '+str(circle_error)
    c['cpu_ribbon_samples']=len(positions)
    c['particles']=L.count_orbit_niagara_particles(orbit,fx.get_asset());assert c['particles']>0

def tick(dt):
    global world,player,stamp
    try:
        assert time.monotonic()-started<240,'timeout'
        if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-started<12:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            target=L.prepare_skill_test(world);target.set_actor_location(player.get_actor_location()+u.Vector(0,3000,0),False,True)
            player.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',550.)
            u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
            state['stage']='next'
        if state['stage']=='next':
            if not cases:finish();return
            name=cases.pop(0);school=-1 if name=='neutral' else 0 if name.startswith('fire') else 2
            assert L.configure_element_school_test(player,1,school)
            c={'name':name};state['case']=c;state['cases'].append(c)
            assert L.inject_skill_test_input(player,1);stamp=time.monotonic();state['stage']='run';return
        if state['stage']=='run':
            age=time.monotonic()-stamp;c=state['case'];d=player.player_state.initial_skill_slots[1].definition
            if age>.1:L.inject_skill_test_input(player,1,False)
            if age<2.5:return
            orbits=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword)
            if age<5.1:
                assert len(orbits)==1
                if c['name']=='neutral':assert not any(x.is_active() for x in orbits[0].get_components_by_class(u.NiagaraComponent))
                elif age>=c.get('next_check',0):
                    inspect(c,orbits[0],d);c['next_check']=age+.25
                if not c.get('snapshot'):
                    assert L.configure_element_school_test(player,1,-1);c['snapshot']=True
            # Capture after numeric sampling: synchronous screenshot readback can stall simulation.
            if age>5.1 and not c.get('captured'):
                u.SystemLibrary.execute_console_command(world,'Shot filename="'+(out/(c['name']+'.png')).as_posix()+'" -nosuffix');c['captured']=True
            if c['name'].endswith('recall') and age>5.2 and not c.get('recalled'):
                assert L.inject_skill_test_input(player,1);c['recalled']=True
            if c['name'].endswith('moving') and age<5.2:
                # Move after measurements; the next game tick updates all dependent components before rechecking.
                player.set_actor_location(player.get_actor_location()+u.Vector(250*dt,160*dt,0),False,True)
            if age<(10 if c['name'].endswith('recall') else 14):return
            assert not orbits,'orbit cleanup'
            for cls in [d.orbit_fire_visual,d.orbit_school_visuals[u.UmbraWeaponDamageType.COLD].source_visual]:
                assert not u.GameplayStatics.get_all_actors_of_class(world,cls),'prefab cleanup'
            c['cleanup']=True;state['stage']='next'
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
