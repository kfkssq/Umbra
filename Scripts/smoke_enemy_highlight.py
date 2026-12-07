"""Rendered PIE hover and overlay lifecycle regression; no map saves."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'EnemyHighlight'
out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',checks=[])
began=stamp=time.monotonic()
world=pc=player=enemy=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,label):
    assert v,label
    state['checks'].append(label)
def stage(name):
    global stamp
    state['stage']=name;stamp=time.monotonic()
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,player,enemy
    try:
        assert time.monotonic()-began<100,'timeout '+state['stage']
        elapsed=time.monotonic()-stamp;s=state['stage']
        if s=='start':level.editor_request_begin_play();stage('wait');return
        if s=='wait' and elapsed>8 and level.is_in_play_in_editor():
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            pc=u.GameplayStatics.get_player_controller(world,0)
            pc.set_editor_property('show_attack_highlight_debug',False)
            enemy=lib.prepare_skill_test(world)
            check(enemy is not None,'production enemy fixture')
            check(enemy.get_editor_property('attack_highlight_material').get_name()=='M_EnemyHover','saved red material reference')
            check(enemy.mesh.get_overlay_material() is None,'startup has no overlay')
            stage('hover');return
        if s=='hover':
            lib.inject_lab_ground_click(player,enemy.get_actor_location(),False)
            if elapsed<.8:return
            check(pc.current_mouse_cursor==u.MouseCursor.CROSSHAIRS,'enemy retains attack cursor')
            check(enemy.mesh.get_overlay_material()==enemy.get_editor_property('attack_highlight_material'),'hover enables red overlay')
            check(not enemy.mesh.get_editor_property('render_custom_depth'),'old outline disabled')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'red-hover.png').as_posix()+'" -nosuffix')
            stage('capture');return
        if s=='capture' and elapsed>.5:stage('leave');return
        if s=='leave':
            lib.inject_lab_ground_click(player,player.get_actor_location()+u.Vector(0,-300,0),False)
            if elapsed<.7:return
            check(enemy.mesh.get_overlay_material() is None,'mouse leave clears overlay')
            check(pc.current_mouse_cursor==pc.default_mouse_cursor,'ground restores cursor')
            # Exercise interface used by persistent attack target and death cleanup.
            enemy.set_attack_highlighted(True)
            check(enemy.mesh.get_overlay_material() is not None,'attack interface enables overlay')
            enemy.set_attack_highlighted(False)
            check(enemy.mesh.get_overlay_material() is None,'attack interface clears overlay')
            services=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor)
            check(all(a.hover_material.get_name()=='M_ServiceHover' for a in services),'service gold material unchanged')
            enemy.set_attack_highlighted(True)
            check(lib.apply_skill_audio_test_damage(enemy,1000000),'apply lethal test damage')
            check(not enemy.can_be_attacked(),'enemy is dead')
            check(enemy.mesh.get_overlay_material() is None,'death clears red overlay')
            enemy.set_attack_highlighted(True)
            check(enemy.mesh.get_overlay_material() is None,'dead enemy rejects highlight')
            finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
