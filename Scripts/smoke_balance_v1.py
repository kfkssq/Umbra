"""Short rendered PIE: live normal loot pickup, level reward, learned wave cast."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'BalanceV1';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=N.configure_play_settings(0,1,True)
started=stamp=time.monotonic();state={'stage':'start','kills':0};keep=[]
world=player=owner=target=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def stage(name):
    global stamp
    state['stage']=name;stamp=time.monotonic()
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    N.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(callback)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,player,owner,target
    try:
        assert time.monotonic()-started<150,state
        if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
        if state['stage']=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-stamp<8:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);owner=player.player_state
            state['origin']=[player.get_actor_location().x,player.get_actor_location().y,player.get_actor_location().z]
            progression=owner.get_progression_component()
            state['level_before']=progression.level;state['xp_required']=progression.get_required_experience()
            state['health_base_before']=L.read_test_attribute(player,'MaxHealth')
            assert state['xp_required']==120
            assert progression.grant_experience(120)
            state['level_after']=progression.level;state['primary_points']=progression.primary_points;state['skill_points']=progression.skill_points
            assert progression.level==2 and progression.primary_points==102 and progression.skill_points==100
            wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');progression.upgrade_skill(wave.skill_id)
            assert progression.skill_points==99
            for drop in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem):drop.destroy_actor()
            stage('loot');return
        if state['stage']=='loot':
            enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter));assert enemies
            for _ in range(8):
                enemy=N.spawn_enemy_for_loot_test(enemies[0]);keep.append(enemy)
                enemy.set_editor_property('loot_scatter_radius',400.)
                assert N.kill_enemy_for_loot_test(enemy);state['kills']+=1
                drops=[x for x in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem) if x.get_item_instance().definition.item_category!=u.UmbraItemCategory.MATERIAL]
                if not drops:continue
                drop=drops[0];item=drop.get_item_instance();state['item']=item.export_text()
                player.set_actor_location(drop.get_actor_location()+u.Vector(0,0,100),False,True)
                assert drop.try_pickup(u.GameplayStatics.get_player_controller(world,0))==u.UmbraPickupResult.SUCCESS
                bag=owner.get_inventory_component();entry=next(e for e in bag.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
                assert entry.instance.export_text()==state['item']
                slot=item.definition.get_allowed_equipment_slots()[0]
                existing=next((e for e in owner.get_equipment_component().get_snapshot().items if e.slot==slot),None)
                if existing:owner.unequip_to_inventory(slot,existing.instance_id)
                assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
                state['pickup_and_equip']=True
                # Fresh live target: a dead loot-test corpse cannot be revived by writing Health.
                fresh=N.spawn_enemy_for_loot_test(enemies[0]);keep.append(fresh)
                for old in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):
                    if old!=fresh:old.destroy_actor()
                player.set_actor_location(u.Vector(*state['origin']),False,True)
                target=L.prepare_skill_test(world);assert target
                state['fresh_target']=target.get_name()
                for stat in ['Armor','MagicResistance','SlashingResistance','FireResistance','Shield','DodgeChance','BlockChance']:
                    L.set_skill_test_attribute(target,stat,0.)
                L.set_skill_test_attribute(target,'MaxHealth',10000.);L.set_skill_test_attribute(target,'Health',10000.)
                L.set_skill_test_attribute(player,'CriticalChance',0.)
                L.set_skill_test_attribute(player,'Resource',100.)
                state['ad']=owner.get_component_by_class(u.UmbraDerivedStatsComponent).get_snapshot().attack_power
                state['health_before']=L.read_test_attribute(target,'Health')
                state['expected_unmodified_wave']=36+1.45*state['ad'] # initial rank 1, then upgraded once
                L.inject_skill_test_input(player,0);stage('aim');return
            assert state['kills']<250,'No normal equipment drop'
            return
        if state['stage']=='aim':
            if time.monotonic()-stamp<1:return
            target.set_actor_location(player.get_actor_location()+u.Vector(0,700,0),False,True)
            assert L.inject_lab_ground_click(player,target.get_actor_location(),False)
            key=u.Key();key.import_text('LeftShift');L.inject_target_pointer(player,key,True)
            stage('click');return
        if state['stage']=='click':
            if time.monotonic()-stamp<.3:return
            key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,True);stage('hit');return
        if state['stage']=='hit':
            if time.monotonic()-stamp>.15:
                key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,False)
            waves=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile))
            if waves:state['cast_snapshot']=L.read_school_projectile_snapshot(waves[0])
            if time.monotonic()-stamp<3:return
            state['health_after']=L.read_test_attribute(target,'Health');state['actual_loss']=state['health_before']-state['health_after']
            assert state['actual_loss']>0,'Configured skill caused no health loss'
            assert 'cast_snapshot' in state
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            finish()
    except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
