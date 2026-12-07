"""Rendered PIE: unchanged production table, repeated real deaths until four representative drops.
No asset saves, no forced affixes/templates; test-only character level/position/AI setup.
"""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SchoolDrops';L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=N.configure_play_settings(0,1,True);started=time.monotonic();state={'stage':'start','kills':0,'cases':{},'failures':0};stamp=started
player=world=owner=bag=eq=target=origin=None;enemies=[];selected=[];keep=[];case_index=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def transfer_ok(result):
 return (result[0] if isinstance(result,tuple) else result)==u.UmbraTransferResult.SUCCESS
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(callback)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global player,world,owner,bag,eq,target,enemies,case_index,origin
 try:
  assert time.monotonic()-started<240,state
  if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-stamp<8:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);owner=player.player_state
   origin=player.get_actor_location()
   state['skill_configs']=[dict(path=s.definition.get_path_name(),execution=str(s.definition.execution),level_damage=bool(s.definition.use_level_damage),enchantment_count=len(s.definition.enchantment_damage)) for s in owner.get_editor_property('initial_skill_slots')]
   bag=owner.get_inventory_component();eq=owner.get_equipment_component();owner.get_progression_component().grant_experience(1000000)
   L.set_skill_test_attribute(player,'MaxHealth',100000.);L.set_skill_test_attribute(player,'Health',100000.)
   enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter));assert enemies
   table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype')
   assert all(e.get_editor_property('loot_table')==table for e in enemies)
   state['enemy_levels']=[e.get_editor_property('loot_item_level') for e in enemies]
   state['enemy_source_tags']=[e.get_editor_property('loot_source_tags').export_text() for e in enemies]
   state['category_weights']=[float(c.weight) for c in table.categories]
   assert state['category_weights']==[32.,48.,10.,10.]
   for drop in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem):drop.destroy_actor()
   stage('farm');return
  if state['stage']=='farm':
   for _ in range(12):
    assert state['kills']<1800,'No representative normal drop within 1800 deaths'
    enemy=N.spawn_enemy_for_loot_test(enemies[state['kills']%len(enemies)]);keep.append(enemy)
    enemy.set_editor_property('loot_scatter_radius',400.)
    assert N.kill_enemy_for_loot_test(enemy);state['kills']+=1
    drops=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem))
    if not drops:state['failures']+=1
    for drop in drops:
     item=drop.get_item_instance();definition=item.definition;key=None
     if str(item.definition_id).startswith('SchoolPilot.'):key='weapon'
     elif definition.item_category==u.UmbraItemCategory.ARMOR:
      elemental=[r for r in item.rolled_affixes if str(r.school_budget_group).startswith('School.')]
      key='A' if any(r.kind==u.UmbraAffixKind.DAMAGE for r in elemental) else 'resistance' if elemental else 'none'
     if key and key not in state['cases']:
      before=item.export_text();pc=u.GameplayStatics.get_player_controller(world,0)
      player.set_actor_location(drop.get_actor_location()+u.Vector(0,0,100),False,True)
      assert drop.try_pickup(pc)==u.UmbraPickupResult.SUCCESS
      carried=next(e for e in bag.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
      assert carried.instance.export_text()==before
      slot=definition.allowed_slots[0]
      tip=u.UmbraItemTooltipDataBuilder.from_inventory(bag.get_snapshot(),carried.slot_index,item.instance_id,definition,eq,False,slot)
      assert tip.valid and tip.school.has_school==(key!='none'),dict(key=key,tip=tip.export_text(),item=before,rules=str(eq.school_rules))
      state['cases'][key]=dict(definition=definition.get_path_name(),guid=item.instance_id.to_string(),element=str(tip.school.element) if tip.school.has_school else 'None',slot=str(slot),payload=before)
      selected.append((key,item,slot));keep.append(definition)
     else:drop.destroy_actor()
    enemy.destroy_actor()
    if len(selected)==4:stage('equip');return
   return
  if state['stage']=='equip':
   key,item,slot=selected[case_index]
   for worn in eq.get_snapshot().items:
    if worn.slot==slot:assert transfer_ok(owner.unequip_to_inventory(slot,worn.instance_id))
   assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
   worn=next(e for e in eq.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
   assert worn.instance.export_text()==state['cases'][key]['payload']
   tip=u.UmbraItemTooltipDataBuilder.from_equipment(eq.get_snapshot(),slot,item.instance_id,item.definition,eq)
   school=eq.read_school(slot);assert tip.school.element==school.element and tip.school.has_school==school.has_school
   mapping=[u.UmbraEquipmentSlot.MAIN_HAND,u.UmbraEquipmentSlot.OFF_HAND,u.UmbraEquipmentSlot.HEAD,u.UmbraEquipmentSlot.CHEST,u.UmbraEquipmentSlot.HANDS,u.UmbraEquipmentSlot.LEGS]
   widgets=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False)
   widget=next(w for w in widgets if w.slot_index==mapping.index(slot));widget.refresh_skill()
   view=widget.read_view_state()
   definition=owner.get_editor_property('initial_skill_slots')[mapping.index(slot)].definition
   auxiliary=definition.execution in [u.UmbraSkillExecution.GUARD,u.UmbraSkillExecution.BATTLE_FOCUS]
   assert view.school.has_school==(school.has_school and not auxiliary)
   if view.school.has_school:assert view.school.element==school.element
   tooltip=L.show_equipped_school_tooltip(player,[8,9,0,1,2,3][mapping.index(slot)])
   assert tooltip;keep.append(tooltip)
   school_text=L.find_presentation_widget(tooltip,'SchoolText')
   type_text=L.find_presentation_widget(tooltip,'ItemTypeText')
   assert school_text.font.export_text()==type_text.font.export_text()
   if view.school.has_school:
    icon=L.find_presentation_widget(widget,widget.get_editor_property('icon_widget_path'))
    c=icon.get_editor_property('color_and_opacity');t=school_text.color_and_opacity.specified_color
    assert all(abs(getattr(c,x)-getattr(t,x))<.0001 for x in ['r','g','b'])
   tooltip.remove_from_parent();state['cases'][key]['tooltip_color_and_font']=True
   state['cases'][key]['auxiliary']=auxiliary
   state['cases'][key]['skill']=definition.get_path_name()
   state['cases'][key]['use_level_damage']=bool(definition.use_level_damage)
   frame=L.find_presentation_widget(widget,widget.get_editor_property('frame_widget_path'))
   state['cases'][key]['frame']=frame.get_editor_property('background').export_text()
   state['cases'][key]['view']=view.export_text()
   assert transfer_ok(owner.unequip_to_inventory(slot,item.instance_id))
   carried=next(e for e in bag.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
   assert carried.instance.export_text()==state['cases'][key]['payload']
   assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
   widget.refresh_skill();assert frame.get_editor_property('background').export_text()==state['cases'][key]['frame']
   state['cases'][key]['pickup_equip_unequip_reequip_unchanged']=True
   if key=='weapon':
    # The same actual dropped weapon is also accepted by the real offhand transfer.
    assert transfer_ok(owner.unequip_to_inventory(slot,item.instance_id))
    assert owner.equip_from_inventory(u.UmbraEquipmentSlot.OFF_HAND,item.instance_id)==u.UmbraTransferResult.SUCCESS
    assert eq.read_school(u.UmbraEquipmentSlot.OFF_HAND).element==school.element
    assert transfer_ok(owner.unequip_to_inventory(u.UmbraEquipmentSlot.OFF_HAND,item.instance_id))
    assert owner.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
    state['cases'][key]['offhand_equipped']=True
   case_index+=1
   if case_index<len(selected):return
   player.set_actor_location(origin,False,True);target=L.prepare_skill_test(world)
   assert target
   state['health_before']=L.read_test_attribute(target,'Health')
   # Existing slot-1 wave input: mode toggle then the real pointer attack path.
   L.inject_skill_test_input(player,0);stage('aim');return
  if state['stage']=='aim':
   if time.monotonic()-stamp<1:return
   target.set_actor_location(player.get_actor_location()+u.Vector(0,700,0),False,True)
   assert L.inject_lab_ground_click(player,target.get_actor_location(),False)
   stage('aim_click');return
  if state['stage']=='aim_click':
   if time.monotonic()-stamp<.3:return
   k=u.Key();k.import_text('LeftMouseButton');L.inject_target_pointer(player,k,True);stage('hit');return
  if state['stage']=='hit':
   k=u.Key();k.import_text('LeftMouseButton')
   if time.monotonic()-stamp>.15:L.inject_target_pointer(player,k,False)
   if time.monotonic()-stamp<3:return
   state['health_after']=L.read_test_attribute(target,'Health');state['health_loss']=state['health_before']-state['health_after']
   assert state['health_loss']>0,'Real skill caused no health loss'
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI')
   # Separate diagnostic configuration, never saved: validate the existing mutation
   # framework with the actual dropped item, without claiming production variants exist.
   w=owner.get_editor_property('initial_skill_slots')[0].definition
   state['production_wave_level_damage']=bool(w.use_level_damage)
   state['production_wave_enchantments']=len(w.enchantment_damage)
   f=u.UmbraSkillDamageFormula();f.set_editor_property('minimum',u.ScalableFloat(90.));f.set_editor_property('maximum',u.ScalableFloat(90.))
   e=u.UmbraSkillDamageFormula();e.set_editor_property('minimum',u.ScalableFloat(35.));e.set_editor_property('maximum',u.ScalableFloat(35.))
   w.set_editor_property('use_level_damage',True);w.set_editor_property('base_hit_damage',f)
   w.set_editor_property('enchantment_damage',{getattr(u.UmbraWeaponDamageType,s):e for s in ['FIRE','LIGHTNING','COLD','RADIANT','POISON','SHADOW']})
   L.interrupt_skill_test(player,False);L.set_skill_test_attribute(player,'Resource',100.)
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   state['diagnostic_wave_mode']=aim.is_wave_attack_mode()
   if not aim.is_wave_attack_mode():L.inject_skill_test_input(player,0)
   state['diagnostic_projectiles']=[];state['diagnostic_health_before']=L.read_test_attribute(target,'Health')
   target.set_actor_location(player.get_actor_location()+u.Vector(0,700,0),False,True)
   assert L.inject_lab_ground_click(player,target.get_actor_location(),False)
   k=u.Key();k.import_text('LeftShift');L.inject_target_pointer(player,k,True)
   stage('diagnostic_aim');return
  if state['stage']=='diagnostic_aim':
   if time.monotonic()-stamp<1:return
   k=u.Key();k.import_text('LeftMouseButton');L.inject_target_pointer(player,k,True);stage('diagnostic');return
  if state['stage']=='diagnostic':
   waves=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile))
   for wave in waves:
    if wave.get_name() in state['diagnostic_projectiles']:continue
    snap=u.UmbraSkillDamageSnapshot();snap.import_text(L.read_school_projectile_snapshot(wave))
    if not snap.enabled:continue
    state['diagnostic_projectiles'].append(wave.get_name())
    if len(state['diagnostic_projectiles'])==1:
     assert snap.has_enchantment
     state['first_cast_snapshot']=L.read_school_projectile_snapshot(wave)
     _,item,slot=next(x for x in selected if x[0]=='weapon')
     assert transfer_ok(owner.unequip_to_inventory(slot,item.instance_id))
     assert L.read_school_projectile_snapshot(wave)==state['first_cast_snapshot']
     assert not eq.read_school(slot).has_school
     state['inflight_snapshot_preserved']=True
     k=u.Key();k.import_text('LeftMouseButton');L.inject_target_pointer(player,k,False)
     state['next_click_at']=time.monotonic()+5
    else:
     assert not snap.has_enchantment
     state['next_cast_reads_new_equipment']=True
     k=u.Key();k.import_text('LeftMouseButton');L.inject_target_pointer(player,k,False)
     k=u.Key();k.import_text('LeftShift');L.inject_target_pointer(player,k,False)
     state['diagnostic_health_loss']=state['diagnostic_health_before']-L.read_test_attribute(target,'Health')
     assert state['diagnostic_health_loss']>0
     finish();return
   if state.get('next_click_at') and time.monotonic()>=state['next_click_at']:
    k=u.Key();k.import_text('LeftMouseButton');L.inject_target_pointer(player,k,True)
    del state['next_click_at']
   assert time.monotonic()-stamp<20,'No two diagnostic projectiles'
 except Exception:finish(traceback.format_exc())
callback=u.register_slate_post_tick_callback(tick)








