"""Rendered PIE: real primary-attack kill, one reward, ground mesh, auto pickup and HUD."""
import unreal as u
import time, json, traceback
from pathlib import Path

L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
out=Path(u.Paths.project_saved_dir()).resolve()/'GoldCurrency';out.mkdir(exist_ok=True)
state={'stage':'start'}; began=time.monotonic(); stamp=0
world=player=target=p=coin=None

def gold_entries():
    return [e for e in player.player_state.get_inventory_component().get_snapshot().items if str(e.definition.definition_id)=='Currency.Gold']
def gold():return sum(e.instance.quantity for e in gold_entries())
u.EditorPythonScripting.set_keep_python_script_alive(True)

def stage(name):
    global stamp
    state['stage']=name;stamp=time.monotonic()

def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global world,player,target,p,coin
    try:
        assert time.monotonic()-began<130,state
        if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<10:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            p=player.player_state.get_progression_component()
            assert (p.level,p.experience,gold())==(1,0,0)
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            target=L.prepare_skill_test(world);assert target
            target.set_editor_property('experience_reward',25)
            target.set_editor_property('gold_min',7);target.set_editor_property('gold_max',7)
            target.set_editor_property('enable_loot',False)
            L.set_skill_test_attribute(target,'HealthRegen',0)
            L.set_skill_test_attribute(target,'Shield',0)
            L.set_skill_test_attribute(target,'Health',1)
            assert L.start_audio_test_attack(player,target)
            stage('kill');return
        if state['stage']=='kill':
            if p.experience!=25:
                assert time.monotonic()-stamp<15,'Real attack did not award XP';return
            coins=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup)
            assert len(coins)==1,('Drop count',len(coins))
            coin=coins[0]
            assert coin.amount==7
            assert coin.mesh.static_mesh,'No rendered coin mesh'
            state['mesh']=coin.mesh.static_mesh.get_path_name()
            state['bounds']=str(coin.mesh.static_mesh.get_bounds())
            state['kill_xp']=p.experience
            for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraAttributeDebugPanel,False):w.set_visibility(u.SlateVisibility.COLLAPSED)
            player.set_actor_location(coin.get_actor_location()+u.Vector(-350,0,100),False,True)
            stage('ground');return
        if state['stage']=='ground':
            if time.monotonic()-stamp<2:return
            assert gold()==0,'Out-of-range gold collected'
            assert p.experience==25,'Duplicate kill reward'
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            stage('ground_capture');return
        if state['stage']=='ground_capture':
            if time.monotonic()-stamp<1:return
            position=coin.get_actor_location()
            player.set_actor_location(position+u.Vector(0,0,100),False,True)
            stage('pickup');return
        if state['stage']=='pickup':
            if gold()!=7:
                assert time.monotonic()-stamp<8,'Auto pickup did not enter inventory';return
            assert len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup))==0
            assert p.grant_experience(75)
            assert p.level==2 and p.experience==0
            assert player.player_state.get_equipment_component().character_level==2
            assert p.grant_experience(45)
            stage('hud');return
        if state['stage']=='hud':
            if time.monotonic()-stamp<1:return
            widgets=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraProgressionBar,False)
            xp=next(w for w in widgets if w.get_class().get_name()=='WBP_PlayerExperienceBar_C')
            badge=next(w for w in widgets if w.get_class().get_name()=='WBP_PlayerLevelBadge_C')
            progress=L.find_presentation_widget(xp,'W_ProgressBar_Red')
            fill=progress.get_editor_property('percent')
            text=str(L.find_presentation_widget(xp,'ValueText').get_text())
            assert abs(fill-.3)<.001,(fill,text)
            assert text=='' and L.find_presentation_widget(xp,'ValueText').get_visibility()==u.SlateVisibility.COLLAPSED,text
            assert str(L.find_presentation_widget(badge,'LevelText').get_text())=='2'
            state.update(level=p.level,xp=p.experience,gold=gold(),hud=text,fill=fill)
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            stage('merge_spawn');return
        if state['stage']=='merge_spawn':
            if time.monotonic()-stamp<1:return
            source=next(e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if L.read_test_attribute(e,'Health')>0)
            second=u.UmbraEquipmentNetworkTestLibrary.spawn_enemy_for_loot_test(source)
            second.set_editor_property('gold_min',8);second.set_editor_property('gold_max',8)
            second.set_editor_property('enable_loot',False)
            second.set_actor_location(player.get_actor_location()+u.Vector(300,0,0),False,True)
            assert u.UmbraEquipmentNetworkTestLibrary.kill_enemy_for_loot_test(second)
            coin=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraGoldPickup)[0]
            player.set_actor_location(coin.get_actor_location()+u.Vector(0,0,100),False,True)
            stage('merge');return
        if state['stage']=='merge':
            if gold()!=15:
                assert time.monotonic()-stamp<8,'Second pickup did not merge';return
            entries=gold_entries();assert len(entries)==1
            assert entries[0].definition.icon
            pc=u.GameplayStatics.get_player_controller(world,0)
            pc.toggle_character_menu()
            state['slot']=entries[0].slot_index
            stage('bag');return
        if state['stage']=='bag':
            if time.monotonic()-stamp<1:return
            pc=u.GameplayStatics.get_player_controller(world,0)
            menu=next(w for w in u.ObjectIterator(u.UmbraInventoryMenu) if w.get_owning_player()==pc)
            count=str(menu.get_inventory_slot(state['slot']).get_editor_property('stack_count_text').get_text())
            assert count=='15',count
            state.update(inventory_gold=gold(),gold_stacks=len(gold_entries()),quantity_text=count)
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            stage('capture');return
        if state['stage']=='capture' and time.monotonic()-stamp>2:finish()
    except Exception:finish(traceback.format_exc())

callback=u.register_slate_post_tick_callback(tick)

