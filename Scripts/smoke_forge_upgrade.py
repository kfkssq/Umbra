"""Rendered PIE: actual anvil/button/transaction/equip. Fixtures only grant materials and generated items."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ForgeUpgrade';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary;F=u.UmbraForgeUpgradeEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=N.configure_play_settings(0,1,True);u.EditorPythonScripting.set_keep_python_script_alive(True)
started=stamp=time.monotonic();state={'stage':'start','checks':[],'cases':[]};cases=[];index=0
world=pc=player=owner=inv=eq=view=bag=None
def check(ok,text):
 assert ok,text
 state['checks'].append(text)
def find(name):return L.find_presentation_widget(view,name)
def valid_guid(value):return value.to_string()!=u.Guid().to_string()
def entry(identity):return next(e for e in inv.get_snapshot().items if e.instance_id.to_string()==identity.to_string())
def ok(result):return (result[0] if isinstance(result,tuple) else result)==u.UmbraTransferResult.SUCCESS
def phase(name):
 global stamp
 state['stage']=name;stamp=time.monotonic()
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*previous);u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,pc,player,owner,inv,eq,view,bag,cases,index
 try:
  assert time.monotonic()-started<180,state['stage']
  s=state['stage'];elapsed=time.monotonic()-stamp
  if s=='start':level.editor_request_begin_play();phase('open');return
  if s=='open' and level.is_in_play_in_editor() and time.monotonic()-started>12:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);player=pc.get_controlled_pawn();owner=pc.player_state
   inv=owner.get_inventory_component();eq=owner.get_equipment_component()
   owner.get_progression_component().grant_experience(1000000)
   for name,points in (('STRENGTH',70),('DEXTERITY',45),('INTELLIGENCE',35),('FAITH',35)):owner.get_progression_component().allocate_primary(getattr(u.UmbraPrimaryAttribute,name),points)
   for enemy in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):
    ctrl=enemy.get_controller()
    if ctrl and isinstance(ctrl,u.AIController) and ctrl.brain_component:ctrl.brain_component.stop_logic('Forge isolated fixture')
   anvil=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraServiceActor) if 'UmbraService_Anvil' in [str(t) for t in a.tags])
   player.set_actor_location(anvil.get_actor_location()+u.Vector(-120,0,96),False,True);player.character_movement.set_movement_mode(u.MovementMode.MOVE_FLYING)
   pc.begin_service_interaction(anvil);view=pc.get_service_screen();check(isinstance(view,u.UmbraForgeMenu),'Actual anvil opens forge');bag=find('ForgeBackpack')
   table=u.load_asset('/Game/Items/NativeAccessoriesV1/DA_Loot_Prototype');defs=[t.item_definition for c in table.categories for g in c.types for t in g.templates if t.weight>0]
   sword=next(d for d in defs if d.weapon and d.equipping_enabled)
   chest=next(d for d in defs if u.UmbraEquipmentSlot.CHEST in d.get_allowed_equipment_slots() and d.equipping_enabled)
   for definition,rank in ((sword,0),(chest,0),(sword,24)):
    identity=F.grant_fixture(inv,definition,1,rank);check(valid_guid(identity),'Generated fixture granted');cases.append({'id':identity,'slot':definition.get_allowed_equipment_slots()[0],'rank':rank})
   phase('insufficient');return
  if s=='insufficient' and elapsed>.7:
   bag.get_inventory_slot(entry(cases[0]['id']).slot_index).request_selection();phase('fund');return
  if s=='fund' and elapsed>.7:
   check(not find('UpgradeButton').get_is_enabled(),'Missing material disables upgrade')
   for row in [*range(10100,10108),10140]:check(valid_guid(F.grant_fixture(inv,u.load_asset(f'/Game/Items/NativeAccessoriesV1/Items/DA_Item_EquipParamGoods_{row}'),12,0)),'Stone fixture '+str(row))
   check(valid_guid(F.grant_fixture(inv,u.load_asset('/Game/Items/Currency/DA_Gold'),100000,0)),'Gold fixture')
   phase('select');return
  if s=='select' and elapsed>.7:
   case=cases[index];bag.get_inventory_slot(entry(case['id']).slot_index).request_selection();phase('upgrade');return
  if s=='upgrade' and elapsed>.7:
   case=cases[index];item=entry(case['id']).instance
   case['raw']=[r.export_text() for r in item.rolled_affixes];case['level']=item.item_level;case['rarity']=item.rarity;case['seed']=item.generation_seed
   case['quote']=u.UmbraUpgradeRules.quote(inv.get_snapshot(),case['id'])
   check(find('UpgradeButton').get_is_enabled(),'Ready button '+str(index));check(find('UpgradeRankPreview').get_visibility()!=u.SlateVisibility.COLLAPSED,'Rank visible')
   rank=str(find('UpgradeRankPreview').get_text())
   names=['MasterworkPrimaryDamage'] if item.definition.weapon else ['MasterworkPrimaryArmor','MasterworkPrimaryResistance']
   for name in names:
    row=find(name+'Table')
    before=find(name+'Before');after=find(name+'After')
    check(row and row.get_visibility()!=u.SlateVisibility.COLLAPSED and str(before.get_text()) and str(after.get_text()) and '→' not in str(after.get_text()),'Three-column primary row '+name)
    check(before.get_editor_property('font').size==17 and after.get_editor_property('font').size==17,'Fixed primary typography '+name)
    if name!='MasterworkPrimaryDamage':
     icon=find(name+'Icon')
     check(icon and icon.get_visibility()!=u.SlateVisibility.COLLAPSED,'Tooltip icon '+name)
   check(find('MasterworkComparisonStatus').get_visibility()==u.SlateVisibility.COLLAPSED,'Plain primary line replaced '+str(index))
   check(all(word not in rank for word in ('伤害','护甲','魔抗')),'Outside line contains rank only '+str(index))
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/('primary-'+str(index)+'.png')).as_posix()+'" -nosuffix')
   find('UpgradeButton').on_clicked.broadcast();phase('verify');return
  if s=='verify' and elapsed>.8:
   case=cases[index];item=entry(case['id']).instance;q=case['quote']
   check(item.upgrade_level==case['rank']+1,'Button upgrades once '+str(index))
   check([r.export_text() for r in item.rolled_affixes]==case['raw'],'Raw affixes unchanged '+str(index))
   check(item.item_level==case['level'] and item.rarity==case['rarity'] and item.generation_seed==case['seed'],'Identity metadata unchanged '+str(index))
   stones=sum(e.instance.quantity for e in inv.get_snapshot().items if e.definition==q.material)
   gold=sum(e.instance.quantity for e in inv.get_snapshot().items if str(e.definition.definition_id)=='Currency.Gold')
   check(stones==q.material_owned-q.material_required and gold==q.gold_owned-q.gold_required,'Exact UI transaction cost '+str(index))
   tip=u.UmbraItemTooltipDataBuilder.from_inventory(inv.get_snapshot(),entry(case['id']).slot_index,item.instance_id,item.definition,eq,False,case['slot'])
   payload=item.export_text();old=next((e for e in eq.get_snapshot().items if e.slot==case['slot']),None)
   if old:check(ok(owner.unequip_to_inventory(case['slot'],old.instance_id)),'Clear fixture equip slot')
   check(owner.equip_from_inventory(case['slot'],item.instance_id)==u.UmbraTransferResult.SUCCESS,'Equip upgraded item '+str(index))
   equipped=next(e for e in eq.get_snapshot().items if e.instance_id.to_string()==item.instance_id.to_string())
   check(equipped.instance.export_text()==payload,'Equip preserves instance '+str(index))
   gear=u.UmbraItemTooltipDataBuilder.from_equipment(eq.get_snapshot(),case['slot'],item.instance_id,item.definition,eq)
   check([str(x.value_text) for x in gear.affix_entries]==[str(x.value_text) for x in tip.affix_entries],'Equipment and inventory tooltip agree '+str(index))
   check(ok(owner.unequip_to_inventory(case['slot'],item.instance_id)),'Unequip upgraded item '+str(index))
   check(entry(item.instance_id).instance.export_text()==payload,'Unequip does not reroll '+str(index))
   state['cases'].append({'definition':item.definition.get_path_name(),'upgrade':item.upgrade_level,'gold':q.gold_required,'stones':q.material_required,'payload':payload})
   if index==2:
    bag.get_inventory_slot(entry(item.instance_id).slot_index).request_selection();phase('cap');return
   index+=1;phase('select');return
  if s=='cap' and elapsed>.7:
   check(not find('UpgradeButton').get_is_enabled(),'Cap disables upgrade');before=inv.get_snapshot().revision
   find('UpgradeButton').on_clicked.broadcast();check(inv.get_snapshot().revision==before,'Cap does not charge')
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'max-level.png').as_posix()+'" -nosuffix');phase('close');return
  if s=='close' and elapsed>2:
   bag.get_inventory_slot(entry(cases[1]['id']).slot_index).request_selection()
   rows=[u.UmbraForgeAffixChange(label=label,before='123.45%',after='128.39%',change=u.UmbraForgeChangeKind.IMPROVED) for label in ('火焰伤害','生命恢复','治疗加成','无条件单元素伤害加成')]
   check(view.show_affix_comparison(False,cases[1]['id'],rows,'',False),'Four affix layout preview')
   check(find('MasterworkAffixList').get_children_count()==4,'Four affix rows present')
   u.GameplayStatics.set_game_paused(world,True)
   phase('layout');return
  if s=='layout' and elapsed>.7:
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'layout-four-affixes.png').as_posix()+'" -nosuffix');phase('temper-layout');return
  if s=='temper-layout' and elapsed>.7:
   find('TemperingButton').on_clicked.broadcast()
   phase('temper-shot');return
  if s=='temper-shot' and elapsed>.7:
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'layout-temper.png').as_posix()+'" -nosuffix');phase('finish');return
  if s=='finish' and elapsed>1:
   u.GameplayStatics.set_game_paused(world,False)
   pc.close_service_screen();check(not pc.get_service_screen(),'Forge closes');finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
