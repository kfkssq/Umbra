"""Open the real anvil service and verify reference-B geometry in rendered PIE."""
import unreal as u
import json,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeReference'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic()
state={'stage':'start','checks':[]}
pc=world=view=anvil=None
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global stamp,pc,world,view,anvil
    try:
        assert time.monotonic()-start<90, state['stage']
        s=state['stage']
        if s=='start':level.editor_request_begin_play();state['stage']='prepare';return
        if s=='prepare' and level.is_in_play_in_editor() and time.monotonic()-start>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            player=u.GameplayStatics.get_player_pawn(world,0)
            anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
            player.set_actor_location(anvil.get_actor_location()+u.Vector(-120,0,96),False,False)
            player.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            pc.begin_service_interaction(anvil)
            view=pc.get_service_screen()
            assert view and view.get_class().get_name()=='WBP_WeaponUpgrade_C'
            state['checks'].append('Existing anvil opens the same forge asset')
            stamp=time.monotonic();state['stage']='inspect';return
        if s=='inspect' and time.monotonic()-stamp>3:
            assert pc.get_service_screen()==view, 'Service closed before geometry inspection'
            state['geometry']={}
            expected={'ForgeWorkbench':[8,62,684,966],'ForgeInventory':[1226,62,686,966],'ForgeWeaponGrid':[40,662,606,242]}
            if lib.find_presentation_widget(view,'ForgeBackpack'):
                expected.pop('ForgeWeaponGrid');expected['ForgeBackpack']=[18,606,650,344]
            for name,rect in expected.items():
                slot=lib.find_presentation_widget(view,name).slot
                p=slot.get_position();size=slot.get_size();actual=[p.x,p.y,size.x,size.y]
                state['geometry'][name]=actual
                assert all(abs(a-b)<2 for a,b in zip(actual,rect)),(name,actual)
            assert not lib.find_presentation_widget(view,'UpgradeButton').get_is_enabled()
            state['checks']+=['Runtime canvas slots match reference within 2 design pixels','Upgrade remains disabled']
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'pie-forge-b.png').as_posix()+'" -nosuffix')
            stamp=time.monotonic();state['stage']='shot';return
        if s=='shot' and time.monotonic()-stamp>2:
            pc.close_service_screen();assert not pc.get_service_screen()
            state['checks'].append('Service closes normally')
            level.editor_request_end_play();state['stage']='end';return
        if s=='end' and not level.is_in_play_in_editor():finish()
    except Exception as e:
        u.log_error('FORGE_REFERENCE_B: '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
