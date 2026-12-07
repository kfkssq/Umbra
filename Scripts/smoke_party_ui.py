"""Rendered UI selection, isolated animated captures, and shop lifecycle."""
import unreal as u, time, json, traceback, re
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PartyTemplateReview'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'samples':[]}
start=stamp=time.monotonic();stage=0
def check(v,label):
    assert v,label
    report['checks'].append(label)
def widgets(root):
    prefix='ShopCharacter' if isinstance(root,u.UmbraTradeMenu) else 'PartyCharacter'
    return [lib.find_presentation_widget(root,prefix+str(i)) for i in range(2)]
def hud():
    return next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True) if w.get_class().get_name()=='WBP_CombatHUD_C')
def capture_entries(root,label):
    rows=[]
    for w in widgets(root):
        check(isinstance(w,u.UmbraPartyEntry),label+' entry exists')
        check(w.selected==(w.character_index==pc.get_active_character_index()),label+' selected state agrees')
        icon=lib.find_presentation_widget(w,'W_EnemyIcon_2')
        image=lib.find_presentation_widget(icon,'item_icon') if icon else lib.find_presentation_widget(w,'PortraitImage')
        mat=image.brush.resource_object
        if isinstance(root,u.UmbraTradeMenu):
            check(not w.use_dynamic_portrait and isinstance(mat,u.Texture2D),label+' uses static texture')
            rows.append({'index':w.character_index,'target':mat.get_path_name(),'selected':w.selected})
            continue
        check(isinstance(mat,u.MaterialInstanceDynamic),label+' uses dynamic material')
        target=mat.get_texture_parameter_value('PortraitTexture')
        check(isinstance(target,u.TextureRenderTarget2D),label+' uses render target')
        rows.append({'index':w.character_index,'target':target.get_path_name(),'selected':w.selected})
    check(rows[0]['target']!=rows[1]['target'],label+' independent portrait resources')
    report['samples'].append({'label':label,'entries':rows})
def studios():
    data={}
    for a in u.GameplayStatics.get_all_actors_of_class(world,u.Actor):
        preview=a.get_component_by_class(u.UmbraCharacterPreviewComponent)
        if not preview or abs(a.get_actor_location().z+140000)>1: continue
        mesh=a.get_component_by_class(u.SkeletalMeshComponent)
        data[a.get_path_name()]={'active':preview.is_preview_active(),'head':re.sub(r'0x[0-9a-fA-F]+','ADDRESS',str(mesh.get_socket_transform('head',u.RelativeTransformSpace.RTS_COMPONENT)))}
    return data
def shot(name):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error)
    (out/'ui-result.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,stage,stamp,first_studios,merchant,shop_studios
    try:
        assert time.monotonic()-start<180,'timeout'
        if stage==0:level.editor_request_begin_play();stage=1;return
        if not level.is_in_play_in_editor() or time.monotonic()-start<16 or time.monotonic()-stamp<3:return
        world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
        if stage==1:
            lib.prepare_skill_test(world)
            capture_entries(hud(),'initial HUD')
            check(pc.get_character_state(1) is None,'inactive portrait does not spawn gameplay state')
            first_studios=studios();check(len(first_studios)==2,'two roster studios')
            shot('party-hud-greystone')
        elif stage==2:
            later=studios()
            check(all(later[k]['head']!=v['head'] for k,v in first_studios.items()),'both portrait idle poses animate')
            button=lib.find_presentation_widget(widgets(hud())[1],'SelectCharacterButton')
            button.on_clicked.broadcast()
            check(pc.get_active_character_index()==1,'actual entry button selects Sparrow')
        elif stage==3:
            capture_entries(hud(),'Sparrow HUD')
            check(len(studios())==2,'old HUD studios released after switch')
            shot('party-hud-sparrow')
            merchant=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            u.GameplayStatics.get_player_pawn(world,0).set_actor_location(merchant.get_actor_location()+u.Vector(-120,0,96),False,False)
        elif stage==4:
            pc.begin_service_interaction(merchant);pc.call_method('OpenServiceTrade')
        elif stage==5:
            capture_entries(pc.get_service_screen(),'original-style shop Sparrow')
            shop_studios=studios()
            check(sum(x['active'] for x in shop_studios.values())==0,'static shop creates no captures and HUD is paused')
            shot('party-shop-sparrow')
        elif stage==6:
            check(len(studios())==2,'only paused HUD studios exist in static shop')
            lib.find_presentation_widget(widgets(pc.get_service_screen())[0],'SelectCharacterButton').on_clicked.broadcast()
            check(pc.get_active_character_index()==0,'shop frame click selects Greystone')
        elif stage==7:
            check(lib.find_presentation_widget(pc.get_service_screen(),'PartyCharacter0') is None,'restored shop has no C cards')
            capture_entries(pc.get_service_screen(),'original-style shop Greystone')
            check(sum(x['active'] for x in studios().values())==0,'shop remains static after switch')
            shot('party-shop-greystone')
        elif stage==8:
            pc.close_service_screen()
        elif stage==9:
            capture_entries(hud(),'restored HUD')
            check(len(studios())==2 and all(x['active'] for x in studios().values()),'shop studios released and HUD captures resumed')
            finish();return
        stage+=1;stamp=time.monotonic()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
