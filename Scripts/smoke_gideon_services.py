"""Rendered production-map PIE, real cursor/Enhanced Input, no asset saves."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'GideonMerchant'
out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib=u.UmbraSkillEditorLibrary
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state=dict(stage='start',checks=[])
began=time.monotonic()
stamp=began
world=player=pc=merchant=anvil=None
hud_widgets=[]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(value,label):
    assert value,label
    state['checks'].append(label)
def stage(name):
    global stamp
    state['stage']=name
    stamp=time.monotonic()
def shot(name):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global world,player,pc,merchant,anvil,hud_widgets
    try:
        assert time.monotonic()-began<150,'timeout '+state['stage']
        elapsed=time.monotonic()-stamp
        s=state['stage']
        if s=='start':
            level.editor_request_begin_play();stage('wait');return
        if s=='wait' and elapsed>8 and level.is_in_play_in_editor():
            world=editor.get_game_world()
            player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            pc=u.GameplayStatics.get_player_controller(world,0)
            hud_widgets=[w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,True) if w.get_owning_player()==pc and w.get_class().get_name() in ['WBP_CombatHUD_C','WBP_SkillBar_C']]
            check(any(w.get_class().get_name()=='WBP_CombatHUD_C' for w in hud_widgets),'combat HUD exists before dialogue')
            state['hud_visibility_before'] = [str(w.get_visibility()) for w in hud_widgets]
            pc.set_editor_property('show_attack_highlight_debug',False)
            services=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor)
            check(len(services)==2,'two saved service actors in production map')
            merchant=next(a for a in services if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            anvil=next(a for a in services if 'UmbraService_Anvil' in [str(t) for t in a.tags])
            check(merchant.character_mesh.get_anim_instance().get_class().get_name()=='UmbraServiceAnimInstance','Gideon service animation instance active')
            check(merchant.idle_animation.get_name()=='Idle_Relaxed','relaxed animation configured')
            check(not merchant.can_be_damaged,'merchant neutral and invulnerable')
            check(not merchant.conversation_indicator.is_visible(), 'conversation icon initially hidden')
            state['merchant_original_yaw'] = merchant.get_actor_rotation().yaw
            check(abs(anvil.prop_mesh.get_editor_property('relative_scale3d').x - 1.5) < .01, 'anvil mesh enlarged 1.5x')
            check(anvil.prop_blocker.get_collision_enabled() == u.CollisionEnabled.QUERY_AND_PHYSICS, 'anvil blocker enabled')
            check(anvil.prop_blocker.get_editor_property('can_character_step_up_on') == u.CanBeCharacterBase.ECB_NO, 'anvil blocker rejects stepping')
            check(not merchant.is_in_interaction_range(player),'merchant initially requires approach')
            state['diagnostic'] = dict(player=str(player.get_actor_location()),merchant=str(merchant.get_actor_location()),anvil=str(anvil.get_actor_location()),
                mesh=str(merchant.character_mesh.get_skeletal_mesh_asset()),mesh_location=str(merchant.character_mesh.get_world_location()),
                mesh_bounds=str(merchant.get_actor_bounds(False)),prop=str(anvil.prop_mesh.static_mesh),prop_bounds=str(anvil.get_actor_bounds(False)))
            shot('01-scene');stage('hover');return
        if s=='hover':
            lib.inject_lab_ground_click(player,merchant.get_actor_location()+u.Vector(0,0,110),False)
            if elapsed<1:return
            state['hover_hit'] = str(pc.get_hit_result_under_cursor_by_channel(u.TraceTypeQuery.ECC_VISIBILITY,False))
            state['projection'] = str(u.GameplayStatics.project_world_to_screen(pc,merchant.get_actor_location()+u.Vector(0,0,110)))
            shot('hover-diagnostic')
            check(pc.current_mouse_cursor==u.MouseCursor.HAND,'merchant hover selects interaction cursor')
            check(merchant.character_mesh.get_overlay_material()==merchant.hover_material,'merchant hover rim enabled')
            shot('02-merchant-hover')
            lib.inject_lab_ground_click(player,merchant.get_actor_location()+u.Vector(0,0,110),True)
            stage('release');return
        if s=='release':
            lib.inject_lab_ground_click(player,merchant.get_actor_location()+u.Vector(0,0,110),False)
            stage('approach');return
        if s=='approach':
            if not pc.get_service_screen():
                assert elapsed<18,'merchant click approach did not open dialogue'
                return
            check(merchant.is_in_interaction_range(player),'walked into range before opening')
            check(pc.get_service_screen().get_class().get_name()=='WBP_MerchantDialogue_C','authored dialogue opens')
            check(pc.is_character_menu_open(),'modal blocks gameplay')
            check(all(w.get_visibility()==u.SlateVisibility.COLLAPSED for w in hud_widgets),'dialogue hides combat HUD and skill bar')
            check(merchant.voice.is_playing(),'original greeting voice is playing')
            check(not merchant.play_service_voice(merchant.greeting_voice),'voice repeat throttled')
            stage('dialogue');return
        if s=='dialogue' and elapsed>1.6:
            check(merchant.conversation_indicator.is_visible(), 'conversation icon visible during dialogue')
            facing = u.MathLibrary.find_look_at_rotation(merchant.get_actor_location(), player.get_actor_location()).yaw
            yaw_error = (merchant.get_actor_rotation().yaw + 90 - facing + 180) % 360 - 180
            check(abs(yaw_error) < 1, 'NPC faces player with Paragon forward-axis correction')
            mesh = merchant.character_mesh
            toes = (mesh.get_socket_location('ball_l') - mesh.get_socket_location('foot_l')) + (mesh.get_socket_location('ball_r') - mesh.get_socket_location('foot_r'))
            toward = player.get_actor_location() - merchant.get_actor_location()
            state['model_forward_dot'] = toes.x*toward.x + toes.y*toward.y
            check(state['model_forward_dot'] > 0, 'actual animated feet face toward player')
            check(merchant.character_mesh.get_overlay_material() is None,'dialogue clears hover glow')
            check(pc.current_mouse_cursor==pc.default_mouse_cursor,'dialogue restores normal cursor')
            shot('03-dialogue')
            stage('dialogue_capture');return
        if s=='dialogue_capture' and elapsed>.5:
            pc.call_method('OpenServiceTrade')
            check(not merchant.conversation_indicator.is_visible(), 'trade transition clears conversation icon')
            check(pc.get_service_screen().get_class().get_name()=='WBP_Shop_C','trade response opens existing shop')
            check(all(w.get_visibility()==u.SlateVisibility.COLLAPSED for w in hud_widgets),'trade transition keeps HUD hidden per current shop contract')
            stage('shop');return
        if s=='shop' and elapsed>1.6:
            check(abs((merchant.get_actor_rotation().yaw - state['merchant_original_yaw'] + 180) % 360 - 180) < .1, 'dialogue exit smoothly restores NPC orientation')
            shot('04-shop')
            stage('shop_capture');return
        if s=='shop_capture' and elapsed>.5:
            key=u.Key();key.import_text('Escape')
            lib.inject_target_pointer(player,key,True)
            lib.inject_target_pointer(player,key,False)
            check(pc.get_service_screen() is None,'escape closes service screen')
            pc.begin_service_interaction(merchant)
            check(all(w.get_visibility()==u.SlateVisibility.COLLAPSED for w in hud_widgets),'reopening dialogue hides HUD again')
            pc.close_service_screen()
            check(not merchant.conversation_indicator.is_visible(), 'close clears conversation icon')
            check([str(w.get_visibility()) for w in hud_widgets]==state['hud_visibility_before'],'closing dialogue restores previous HUD visibility')
            stage('anvil_hover');return
        if s=='anvil_hover':
            lib.inject_lab_ground_click(player,anvil.get_actor_location()+u.Vector(0,0,55),False)
            if elapsed<1:return
            check(pc.current_mouse_cursor==u.MouseCursor.HAND,'anvil hover selects interaction cursor')
            check(anvil.prop_mesh.get_overlay_material()==anvil.hover_material,'anvil hover rim enabled')
            shot('05-anvil-hover')
            lib.inject_lab_ground_click(player,anvil.get_actor_location()+u.Vector(0,0,55),True)
            stage('anvil_release');return
        if s=='anvil_release':
            lib.inject_lab_ground_click(player,anvil.get_actor_location()+u.Vector(0,0,55),False)
            stage('forge');return
        if s=='forge':
            if not pc.get_service_screen():
                assert elapsed<18,'anvil click failed'
                return
            check(pc.get_service_screen().get_class().get_name()=='WBP_WeaponUpgrade_C','anvil opens authored forge UI')
            stage('forge_capture');return
        if s=='forge_capture' and elapsed>1:
            shot('06-forge')
            stage('forge_close');return
        if s=='forge_close' and elapsed>.5:
            pc.close_service_screen()
            check(not pc.is_character_menu_open(),'close restores gameplay input gate')
            pc.begin_service_interaction(anvil)
            check(pc.get_service_screen() is not None,'anvil can reopen')
            player.set_actor_location(player.get_actor_location()+u.Vector(-1000,0,0),False,True)
            stage('distance');return
        if s=='distance' and elapsed>.5:
            check(pc.get_service_screen() is None,'leaving range closes service UI')
            check(anvil.prop_mesh.get_overlay_material() is None,'leaving clears anvil glow')
            origin = anvil.get_actor_location()
            # Start clear of the obstacle and walk directly through its center, bypassing pathfinding.
            player.set_actor_location(origin + u.Vector(-240, 0, player.capsule_component.get_scaled_capsule_half_height()+2), False, True)
            stage('walk_blocker');return
        if s=='walk_blocker':
            player.add_movement_input(u.Vector(1,0,0),1.0,True)
            if elapsed < 3:return
            check(player.get_actor_location().x < anvil.get_actor_location().x, 'walking cannot cross anvil')
            check(player.get_actor_location().x > anvil.get_actor_location().x-230, 'walking actually advanced toward anvil')
            check(player.get_actor_location().z < anvil.get_actor_location().z+player.capsule_component.get_scaled_capsule_half_height()+10, 'walking cannot step onto anvil')
            shot('07-anvil-blocking')
            stage('blocker_capture');return
        if s=='blocker_capture' and elapsed>.5:
            finish()
    except Exception:
        finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
