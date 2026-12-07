"""PIE: actual inventory transfers across ten slots and load-bar layout contracts."""
import unreal as u, time, json, traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'EquipmentLoad';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};kept=[]
def check(value,label):
    assert value,label
    state['checks'].append(label)
def stage(name):
    global stamp
    state['stage']=name;stamp=time.monotonic()
def find(name):return L.find_presentation_widget(view,name)
def validate(label):
    snap=equipment.get_snapshot();check(snap.valid,label+' valid snapshot')
    expected=sum(e.definition.weight for e in snap.items)
    check(abs(snap.equip_load-expected)<.001,label+' all equipped weights summed')
    fill=min(1,expected/snap.max_equip_load) if snap.max_equip_load else float(expected>0)
    check(abs(find('EquipLoadBar').get_editor_property('percent')-fill)<.001,label+' live bar')
    text=str(find('EquipLoadText').get_text())
    check(abs(float(text.split('/')[0].strip().replace(',',''))-expected)<.051,label+' live numeric load')
    state[label]={'load':expected,'capacity':snap.max_equip_load,'text':text,'items':[{'slot':str(e.slot),'path':e.definition.get_path_name(),'weight':e.definition.weight} for e in snap.items]}
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global pc,view,equipment,bag,inv,slots,world
    try:
        check_timeout=time.monotonic()-start<180
        assert check_timeout,state['stage']
        s=state['stage'];elapsed=time.monotonic()-stamp
        if s=='start':level.editor_request_begin_play();stage('open');return
        if s=='open' and level.is_in_play_in_editor() and elapsed>12:
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);L.prepare_skill_test(world)
            pc.toggle_character_menu()
            menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu))
            view=L.find_presentation_widget(menu,'WBP_Equipment');inv=L.find_presentation_widget(menu,'WBP_Inventory')
            equipment=pc.player_state.get_equipment_component();bag=pc.player_state.get_inventory_component()
            for entry in list(equipment.get_snapshot().items):check(pc.player_state.unequip_to_inventory(entry.slot,entry.instance_id)[0]==u.UmbraTransferResult.SUCCESS,'Clear starting equipment')
            validate('empty')
            table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
            category=next(c for c in table.categories if c.category==u.UmbraItemCategory.ACCESSORY)
            group=category.types[0];template=next(t for t in group.templates if t.item_definition.weight>0)
            one_group=u.UmbraLootTypeGroup();one_group.import_text(group.export_text());one_group.set_editor_property('templates',[template])
            one_category=u.UmbraLootCategoryGroup();one_category.import_text(category.export_text());one_category.set_editor_property('types',[one_group])
            targeted=u.new_object(u.UmbraLootTable);targeted.set_editor_properties(dict(use_type_groups=True,categories=[one_category]));kept.append(targeted)
            enemy=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)[0]
            for _ in range(4):
                spawned=u.UmbraEquipmentNetworkTestLibrary.spawn_enemy_for_loot_test(enemy)
                spawned.set_editor_properties(dict(enable_loot=True,loot_table=targeted,loot_item_level=1,loot_scatter_radius=300.0));kept.append(spawned)
                check(u.UmbraEquipmentNetworkTestLibrary.kill_enemy_for_loot_test(spawned),'Generate real relic drop')
            stage('pickup');return
        if s=='pickup' and elapsed>3:
            drops=[d for d in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem) if str(d.get_item_instance().definition_id).startswith('NativeV1.EquipParamAccessory_') and not isinstance(d.get_owner(),u.UmbraLootTestSpawner)]
            check(len(drops)>=4,'Four relic drops available')
            for drop in drops[:4]:
                pc.get_controlled_pawn().set_actor_location(drop.get_actor_location()+u.Vector(0,0,100),False,True)
                check(drop.try_pickup(pc)==u.UmbraPickupResult.SUCCESS,'Pickup actual relic')
            stage('equip');return
        if s=='equip' and elapsed>1:
            table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
            relic=next(t.item_definition for c in table.categories if c.category==u.UmbraItemCategory.ACCESSORY for g in c.types for t in g.templates if t.item_definition.weight>0)
            slots=[u.UmbraEquipmentSlot.HEAD,u.UmbraEquipmentSlot.CHEST,u.UmbraEquipmentSlot.HANDS,u.UmbraEquipmentSlot.LEGS,u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND,u.UmbraEquipmentSlot.AMULET,u.UmbraEquipmentSlot.AMULET2,u.UmbraEquipmentSlot.RING1,u.UmbraEquipmentSlot.RING2]
            for index,slot in enumerate(slots):
                entry=next(e for e in bag.get_snapshot().items if slot in e.definition.get_allowed_equipment_slots() and e.definition.weight>0)
                identity=entry.instance_id
                validate('bag_'+str(index))
                check(inv.request_equip_in_slot(identity,slot)==u.UmbraTransferResult.SUCCESS,'Inventory UI equip '+str(slot))
                validate('equip_'+str(index))
            check(len(equipment.get_snapshot().items)==10,'All ten slots contribute');stage('geometry');return
        if s=='geometry' and elapsed>1:
            # Python cached geometry may be zero under invalidation; assert saved layout
            # contracts and capture a rendered screenshot for actual visual inspection.
            widths=[find(n).get_editor_property('width_override') for n in ['EquipLoadLeft','EquipLoadBarSize','EquipLoadRight']]
            check(widths==[200,500,200],'Equal side widths center progress bar')
            check(find('EquipLoadFooter').slot.get_editor_property('horizontal_alignment')==u.HorizontalAlignment.H_ALIGN_CENTER,'Footer centered in equipment panel')
            icon_slot=find('EquipLoadIconSize').slot;text_slot=find('EquipLoadText').slot
            check(icon_slot.get_editor_property('padding').right==text_slot.get_editor_property('padding').left==16,'Equal 16-unit gaps')
            check(icon_slot.get_editor_property('horizontal_alignment')==u.HorizontalAlignment.H_ALIGN_RIGHT,'Icon hugs bar')
            check(text_slot.get_editor_property('horizontal_alignment')==u.HorizontalAlignment.H_ALIGN_LEFT,'Numbers hug bar')
            u.SystemLibrary.execute_console_command(world,'DisableAllScreenMessages')
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'equipped.png').as_posix()+'" -nosuffix')
            stage('unequip');return
        if s=='unequip' and elapsed>1:
            for entry in list(equipment.get_snapshot().items):
                check(pc.player_state.unequip_to_inventory(entry.slot,entry.instance_id)[0]==u.UmbraTransferResult.SUCCESS,'Unequip '+str(entry.slot));validate('remove_'+str(entry.slot))
            check(equipment.get_snapshot().equip_load==0,'Full backpack does not add equipped load')
            pc.toggle_character_menu();pc.toggle_character_menu();stage('reopen');return
        if s=='reopen' and elapsed>1:validate('reopened');finish()
    except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
