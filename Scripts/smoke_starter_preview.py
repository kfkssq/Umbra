"""Short rendered PIE: live normal loot pickup, level reward, learned wave cast."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'StarterPreview';out.mkdir(exist_ok=True)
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
            bag=owner.get_inventory_component();eq=owner.get_equipment_component()
            entries=[e for e in bag.get_snapshot().items if str(e.instance.definition_id).startswith('StarterPreview.')]
            assert len(entries)==33,len(entries)
            state['kit_count']=len(entries);state['checks']=[]
            widgets=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False)
            state['slots']={}
            for w in widgets:
                v=w.read_view_state();state['slots'][str(w.slot_index)]=dict(granted=v.granted,blocked=v.blocked,affordable=v.affordable)
                assert v.granted and not v.blocked and v.affordable
            assert len(state['slots'])==6
            assert owner.get_progression_component().skill_points==1
            for entry in entries:
                item=entry.instance;payload=item.export_text();control=any(x in str(item.definition_id) for x in ['Control','Secondary'])
                slots=list(item.definition.get_allowed_equipment_slots())
                tip=u.UmbraItemTooltipDataBuilder.from_inventory(bag.get_snapshot(),entry.slot_index,item.instance_id,item.definition,eq,False,slots[0])
                assert tip.valid and tip.school.has_school!=control
                for row in tip.affix_entries:
                    assert not any('T'+str(i) in str(row.value_text) for i in range(1,7)),str(row.value_text)
                for slot in slots:
                    assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS,(str(item.definition_id),str(slot))
                    school=eq.read_school(slot);assert school.has_school!=control
                    if not control:assert school.element==tip.school.element
                    worn=next(e for e in eq.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
                    assert worn.instance.export_text()==payload
                    result=owner.unequip_to_inventory(slot,item.instance_id)
                    assert (result[0] if isinstance(result,tuple) else result)==u.UmbraTransferResult.SUCCESS
                    carried=next(e for e in bag.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
                    assert carried.instance.export_text()==payload
                state['checks'].append(dict(id=str(item.definition_id),element=str(tip.school.element) if not control else 'None',slots=len(slots)))
            fire=next(e.instance for e in entries if str(e.instance.definition_id)=='StarterPreview.SwordFire')
            assert owner.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,fire.instance_id)==u.UmbraTransferResult.SUCCESS
            target=L.prepare_skill_test(world);assert target
            for stat in ['Armor','MagicResistance','SlashingResistance','FireResistance','Shield','DodgeChance','BlockChance']:
                L.set_skill_test_attribute(target,stat,0.)
            L.set_skill_test_attribute(player,'CriticalChance',0.)
            L.set_skill_test_attribute(player,'Resource',100.)
            state['ad']=owner.get_component_by_class(u.UmbraDerivedStatsComponent).get_snapshot().attack_power
            state['health_before']=L.read_test_attribute(target,'Health')
            state['expected']=30+1.4*state['ad']
            L.inject_skill_test_input(player,0);stage('aim');return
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
            assert abs(state['actual_loss']-state['expected'])<.02,(state['actual_loss'],state['expected'])
            assert 'cast_snapshot' in state
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
            finish()
    except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)
