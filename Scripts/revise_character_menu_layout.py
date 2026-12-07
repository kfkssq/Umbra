"""Explicit five-item Designer revision and focused PIE smoke check. No gameplay asset writes."""
import unreal as u, time, json, traceback, re
from pathlib import Path

out=Path(u.Paths.project_saved_dir()).resolve()/'CharacterMenuPolishV2'
out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary
r={'checks':[]}
def check(ok,label):
    assert ok,label
    r['checks'].append(label)
def widgets(path):
    return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(u.load_asset(path))}
def canonical(v):return re.sub(r'0x[0-9a-fA-F]+','PTR',str(v))

try:
    assert L.polish_character_menu()
    h=widgets('/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo')
    p=widgets('/Game/UI/CharacterMenu/AttributeMenu/WBP_PrimaryAttribute')
    if 'LegendaryPowerEntry' in p:
        p.update(widgets('/Game/UI/CharacterMenu/StatEntry/WBP_LegendaryPowerEntry'))
    e=widgets('/Game/UI/CharacterMenu/StatEntry/WBP_StatEntry')
    t=widgets('/Game/Asset/fantasy_gui_4/widgets/templates/buttons/W_ButtonBrownSquare_Icon')
    source=next(w for w in t.values() if isinstance(w,u.Button))
    check(all(canonical(getattr(e['AllocateButton'].widget_style,k))==canonical(getattr(source.widget_style,k)) for k in ['normal','hovered','pressed','disabled']),'Button uses original pack brushes')
    check('fg4_iconsGold_plus' in str(e['AllocateIcon'].brush.resource_object),'Direct Entry image uses pack plus')
    check(e['AllocateIcon'].get_parent().get_parent()==e['AllocateButton'],'Icon editable inside Entry button')
    check(h['CharacterNameText'].slot.get_position().x>h['CharacterPortraitFrame'].slot.get_position().x+h['CharacterPortraitFrame'].slot.get_size().x,'Portrait left, identity text right')
    check('CharacterExperienceBar' not in h,'Experience text only')
    check(str(p['PrimaryPointsLabel'].get_text()).endswith(': '),'Points label colon format')
    check(p['PrimaryPointsText'].get_parent()==p['PrimaryPointsUnderline'].get_parent(),'Underline tracks number width')
    check(p['CharacterStatusSeparator'].get_class()==p['W_Separator_1'].get_class(),'Same separator class')
    check(canonical(p['CharacterStatusSeparator'].slot.padding)==canonical(p['W_Separator_1'].slot.padding),'Same separator spacing')
    check('LegendaryPreviewDescription' not in p,'No second power text line')
    check(p['LegendaryPreviewName'].get_parent()==p['LegendaryPreviewIcon'].get_parent().get_parent(),'Power icon and name share one row')
except Exception:
    r.update(result='failed',error=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    u.SystemLibrary.quit_editor()
    raise

level=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
phase='boot';stamp=began=time.monotonic();busy=False
def stage(name):
    global phase,stamp
    phase=name;stamp=time.monotonic()
def find(w,n):return L.find_presentation_widget(w,n)
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error)
    (out/'result.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,world,pc,primary,progress,menu
    if busy:return
    busy=True
    try:
        assert time.monotonic()-began<110,phase
        if phase=='boot':level.editor_request_begin_play();stage('wait');return
        if time.monotonic()-stamp<(12 if phase=='wait' else 2):return
        if phase=='wait':
            world=ed.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
            L.prepare_skill_test(world);pc.remove_attribute_debug_panel();pc.toggle_character_menu();stage('menu');return
        if phase=='menu':
            primary=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterStatsPanel,False) if find(w,'PrimaryPointsText'))
            menu=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False) if w.is_in_viewport())
            progress=pc.player_state.get_component_by_class(u.UmbraProgressionComponent)
            progress.set_editor_property('primary_points',99);progress.on_progression_changed.broadcast()
            check(str(find(primary,'PrimaryPointsText').get_text())=='99','Live points show 99')
            check(find(primary,'PrimaryPointsText').get_parent().get_name()=='PrimaryPointsValue','Live number uses underlined value')
            shot('greystone-menu');stage('allocate');return
        if phase=='allocate':
            find(find(primary,'StrengthEntry'),'AllocateButton').on_clicked.broadcast();stage('allocated');return
        if phase=='allocated':
            check(progress.primary_points==98 and str(find(primary,'PrimaryPointsText').get_text())=='98','Asset button spends one point and refreshes text')
            progress.set_editor_property('primary_points',0);progress.on_progression_changed.broadcast()
            check(not find(find(primary,'StrengthEntry'),'AllocateButton').get_is_enabled(),'Zero points disables asset button')
            check(pc.switch_to_character(1),'Switch to Sparrow')
            check(menu.is_in_viewport(),'Menu remains attached across switch')
            stage('sparrow');return
        if phase=='sparrow':
            hero=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraHeroInfo,False) if 'Forge' not in w.get_class().get_name())
            r['identity']={n:{'text':str(find(hero,n).get_text()),'visibility':str(find(hero,n).get_visibility())} for n in ['CharacterNameText','CharacterClassText','CharacterLevelText','CharacterExperienceText']}
            check('等级' in r['identity']['CharacterLevelText']['text'] and '经验' in r['identity']['CharacterExperienceText']['text'],'Identity values remain populated after switch')
            shot('sparrow-menu');stage('done');return
        if phase=='done':finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
