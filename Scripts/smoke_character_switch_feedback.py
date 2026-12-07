"""Rendered PIE: successful Q/menu/shop feedback, rejected selection silence, cleanup."""
import unreal as u, json, time, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterSwitchAudio'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
fx=u.load_asset('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/NS_Blink_Psionic')
report={'checks':[],'expected_audio_dispatches':3}
manifest=json.loads((Path(u.Paths.project_dir())/'Docs/CharacterSwitchAudioSource.json').read_text(encoding='utf-8-sig'))
audio_library=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
switch_entries=[e for e in audio_library.events if e.event==u.UmbraAudioEvent.CHARACTER_SWITCH]
assert len(switch_entries)==1
entry=switch_entries[0]
assert len(entry.sounds)==1 and entry.sounds[0].get_path_name().split('.')[0]==manifest['asset_path']
assert not entry.spatial and abs(entry.volume-.65)<.001
assert entry.pitch_min==1. and entry.pitch_max==1.
if 'derived_sha256' in manifest:
    assert abs(entry.sounds[0].duration-.3)<.002
    assert isinstance(u.load_asset(manifest['original_asset_path']),u.SoundWave)
elif isinstance(manifest.get('processing'),dict):
    assert abs(entry.sounds[0].duration-manifest['processing']['duration_seconds'])<.002
report.update(sound=entry.sounds[0].get_path_name(),duration=entry.sounds[0].duration,configuration_verified=True)
stage=0;start=stamp=time.monotonic()
def check(value,label):
    assert value,label
    report['checks'].append(label)
def bursts():
    return [c for c in u.ObjectIterator(u.NiagaraComponent) if c.get_asset()==fx and c.is_active()]
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'feedback-result.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,stamp,world,pc,merchant
    try:
        assert time.monotonic()-start<120,'timeout'
        if stage==0:level.editor_request_begin_play();stage=1;return
        if stage==1 and level.is_in_play_in_editor() and time.monotonic()-start>15:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            lib.prepare_skill_test(world)
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            check(pc.character_switch_effect==fx,'runtime controller uses approved Psionic')
            u.UmbraSurvivalTestLibrary.inspect_niagara_sources(fx)
            stage=2;stamp=time.monotonic()
        elif stage==2 and time.monotonic()-stamp>4:
            key=u.Key();key.set_editor_property('key_name','Q')
            check(lib.inject_target_pointer(u.GameplayStatics.get_player_pawn(world,0),key,True),'Q handled')
            lib.inject_target_pointer(u.GameplayStatics.get_player_pawn(world,0),key,False)
            check(pc.get_active_character_index()==1,'Q switched to Rogue')
            check(len(bursts())==1,'one Psionic burst on committed Q switch')
            stage=3;stamp=time.monotonic()
        elif stage==3 and time.monotonic()-stamp>.12:
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'psionic-switch.png').as_posix()+'" -nosuffix')
            stage=4
        elif stage==4 and time.monotonic()-stamp>3:
            check(not bursts(),'world burst finishes and releases')
            check(not pc.switch_to_character(1),'same character rejected')
            check(not pc.switch_to_character(-1),'invalid character rejected')
            check(not bursts(),'rejected selection has no VFX')
            pc.toggle_character_menu()
            check(pc.switch_to_character(0),'switch in character menu')
            check(pc.is_character_menu_open(),'character menu remains open')
            check(len(bursts())==1,'one burst in character menu')
            stage=5;stamp=time.monotonic()
        elif stage==5 and time.monotonic()-stamp>3:
            check(not bursts(),'menu burst finishes')
            pc.toggle_character_menu()
            merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            u.GameplayStatics.get_player_pawn(world,0).set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False)
            stage=6;stamp=time.monotonic()
        elif stage==6 and time.monotonic()-stamp>2:
            pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade')
            old=pc.get_service_screen()
            check(isinstance(old,u.UmbraTradeMenu),'shop opens')
            button=lib.find_presentation_widget(lib.find_presentation_widget(old,'ShopCharacter1'),'SelectCharacterButton')
            button.on_clicked.broadcast()
            check(pc.get_active_character_index()==1,'shop portrait selects Rogue')
            check(isinstance(pc.get_service_screen(),u.UmbraTradeMenu),'shop remains open')
            check(len(bursts())==1,'one burst for shop portrait click')
            stage=7;stamp=time.monotonic()
        elif stage==7 and time.monotonic()-stamp>3:
            check(not bursts(),'shop burst finishes')
            pc.close_service_screen();lib.set_skill_test_attribute(u.GameplayStatics.get_player_pawn(world,0),'Health',0.)
            check(not pc.switch_to_character(0),'dead character rejected')
            check(not bursts(),'dead rejection has no VFX')
            finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
