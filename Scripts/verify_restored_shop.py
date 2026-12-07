"""Restore in Unreal, then inspect the actual merchant UI without saving a map."""
import unreal as u, runpy, json, time, traceback
from pathlib import Path
runpy.run_path(str(Path(u.Paths.project_dir()).resolve()/'Scripts/restore_shop_portrait_layout.py'))
out=Path(u.Paths.project_saved_dir()).resolve()/'PartyTemplateReview'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=stamp=time.monotonic();stage=0
report={'checks':[]}
def check(v,label):
    assert v,label
    report['checks'].append(label)
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'shop-restored-pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,stamp,world,pc,shop
    try:
        assert time.monotonic()-start<100,'timeout'
        if stage==0:level.editor_request_begin_play();stage=1;return
        if stage==1 and level.is_in_play_in_editor() and time.monotonic()-start>15:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            lib.prepare_skill_test(world)
            merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            pawn=u.GameplayStatics.get_player_pawn(world,0)
            pawn.set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False)
            pawn.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
            pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade');shop=pc.get_service_screen()
            stage=2;stamp=time.monotonic()
        elif stage==2 and time.monotonic()-stamp>3:
            check(isinstance(shop,u.UmbraTradeMenu),'original merchant screen opens')
            for name in ['PartyCharacter0','PartyCharacter1']:
                check(lib.find_presentation_widget(shop,name) is None,'shop removes '+name)
            for name in ['PlayerPortrait','PartyPortraitFrame0Scale']:
                check(lib.find_presentation_widget(shop,name).is_visible(),'old portrait layout visible '+name)
            for name in ['PartyPortraitFrame1Scale','PartyPortraitFrame2Scale']:
                check(lib.find_presentation_widget(shop,name).get_visibility()==u.SlateVisibility.COLLAPSED,'unused old frame hidden '+name)
            hud=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True) if w.get_class().get_name()=='WBP_CombatHUD_C')
            for name in ['PartyCharacter0','PartyCharacter1']:
                check(isinstance(lib.find_presentation_widget(hud,name),u.UmbraPartyEntry),'sidebar preserved '+name)
            check(bool(shop.get_merchant_stock().items),'merchant stock loaded')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'shop-restored.png').as_posix()+'" -nosuffix')
            stage=3;stamp=time.monotonic()
        elif stage==3 and time.monotonic()-stamp>2:finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
