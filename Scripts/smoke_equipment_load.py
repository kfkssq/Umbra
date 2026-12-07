"""PIE check of equipment-load projection: empty, equipped, overweight and cleared."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterInventory'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};pc=world=menu=equipment=view=None;fixtures=[]
def check(v,label):
    assert v,label
    state['checks'].append(label)
def find(n):return u.UmbraSkillEditorLibrary.find_presentation_widget(view,n)
def stage(s):
    global stamp
    state['stage']=s;stamp=time.monotonic()
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'load-pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def grant(weight,num):
    d=u.new_object(u.UmbraItemDefinition);d.set_editor_properties(dict(display_name='临时负重验证',item_category=u.UmbraItemCategory.ARMOR,allowed_slots=[u.UmbraEquipmentSlot.HEAD],weight=weight))
    fixtures.append(d);g=u.Guid();g.import_text('(A=1985,B=24,C=11,D='+str(num)+')')
    check(equipment.equip(u.UmbraEquipmentSlot.HEAD,d,g)==u.UmbraEquipResult.SUCCESS,'Equip temporary item '+str(num))
def validate(label):
    snap=equipment.get_snapshot();check(snap.valid,'Valid equipment snapshot')
    expected=min(1,snap.equip_load/snap.max_equip_load) if snap.max_equip_load>0 else (1 if snap.equip_load>0 else 0)
    check(abs(find('EquipLoadBar').get_editor_property('percent')-expected)<.001,label+' fill matches snapshot')
    state[label]={'load':snap.equip_load,'maximum':snap.max_equip_load,'text':str(find('EquipLoadText').get_text()),'fill':expected}
    check(state[label]['text']!='— / —',label+' numeric summary ready')
def tick(dt):
    global pc,world,menu,equipment,view
    try:
        assert time.monotonic()-start<120,state['stage']
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='start':level.editor_request_begin_play();stage('open');return
        if s=='open' and level.is_in_play_in_editor() and elapsed>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);u.UmbraSkillEditorLibrary.prepare_skill_test(world)
            pc.toggle_character_menu();stage('empty');return
        if s=='empty' and elapsed>2:
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu))
            view=u.UmbraSkillEditorLibrary.find_presentation_widget(menu,'WBP_Equipment');equipment=pc.player_state.get_equipment_component()
            validate('initial');check(bool(find('EquipLoadIcon')),'Weight icon present')
            background=find('EquipLoadBar').get_editor_property('widget_style').background_image
            check(background.draw_as!=u.SlateBrushDrawType.NO_DRAW_TYPE,'Load track draws even at zero load')
            check(background.tint_color.specified_color.a>0,'Load track is not transparent')
            grant(equipment.get_snapshot().max_equip_load*.5,1);stage('half');return
        if s=='half' and elapsed>.5:
            validate('equipped');check(find('EquipLoadBar').get_editor_property('percent')>0,'Equipping fills white bar')
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'06-equipment-load.png').as_posix()+'" -nosuffix')
            stage('overweight_setup');return
        if s=='overweight_setup' and elapsed>1:
            equipment.unequip(u.UmbraEquipmentSlot.HEAD);grant(equipment.get_snapshot().max_equip_load*2,2);stage('overweight');return
        if s=='overweight' and elapsed>.5:
            validate('overweight');check(find('EquipLoadBar').get_editor_property('percent')==1,'Overweight clamps bar to full')
            equipment.unequip(u.UmbraEquipmentSlot.HEAD);stage('clear');return
        if s=='clear' and elapsed>.5:
            validate('unequipped');check(state['unequipped']['load']==state['initial']['load'],'Unequip restores initial load')
            pc.toggle_character_menu();pc.toggle_character_menu();stage('reopen');return
        if s=='reopen' and elapsed>.5:validate('reopened');finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
