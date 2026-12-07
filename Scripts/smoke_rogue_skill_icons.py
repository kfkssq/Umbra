"""Actual HUD icon/frame binding and roster restoration. PIE only, no asset saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueIconReview'
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'states':[]};began=time.monotonic();stage='start';stamp=began
def check(ok,label):
    assert ok,label
    report['checks'].append(label)
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def inspect(rogue):
    roots=list(u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True))
    def attached(widget):
        outer=widget.get_outer()
        while outer:
            if outer in roots:return True
            outer=outer.get_outer()
        return False
    # Switching replaces the HUD; detached widgets can survive until the next GC.
    slots=[w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if attached(w)]
    check(len(slots)==10,'Ten actual HUD slots')
    rows=[]
    for slot in slots:
        i=slot.slot_index
        frame=L.find_presentation_widget(slot,'ContentBorder').get_editor_property('background').get_editor_property('resource_object')
        expected=u.load_asset('/Game/Asset/fantasy_gui_4/textures/quality/fg4_slotGreen') if rogue else slot.get_editor_property('frame_texture')
        check(frame==expected,('Rogue' if rogue else 'Warrior')+' frame '+str(i))
        view=slot.read_view_state()
        if rogue and i<3:
            icon=u.load_asset('/Game/UI/Icons/Rogue/T_'+['RapidFire','PenetratingShot','ArrowRain'][i]+'_WarriorStyle')
            check(view.icon==icon,'View icon '+str(i))
            image=L.find_presentation_widget(slot,str(slot.get_editor_property('icon_widget_path')))
            mat=image.get_dynamic_material()
            rendered=mat.get_texture_parameter_value('IconTexture') if mat else image.get_editor_property('brush').get_editor_property('resource_object')
            check(rendered==icon,'Rendered icon '+str(i))
        rows.append({'index':i,'frame':frame.get_path_name(),'icon':view.icon.get_path_name() if view.icon else None})
    report['states'].append({'rogue':rogue,'slots':rows})
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,stage,stamp
    try:
        assert time.monotonic()-began<120,stage
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-began<14:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            if not pc:return
            L.prepare_skill_test(world)
            inspect(True);shot('rogue-hud');stage='switch';stamp=time.monotonic();return
        if time.monotonic()-stamp<1:return
        if stage=='switch':
            check(pc.switch_to_next_character(),'Switch to Warrior');stage='warrior';stamp=time.monotonic();return
        if stage=='warrior':
            inspect(False);shot('warrior-preserved');stage='back';stamp=time.monotonic();return
        if stage=='back':
            check(pc.switch_to_next_character(),'Switch back to Rogue');stage='returned';stamp=time.monotonic();return
        if stage=='returned':
            inspect(True);shot('rogue-returned');stage='done';stamp=time.monotonic();return
        if stage=='done':finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
