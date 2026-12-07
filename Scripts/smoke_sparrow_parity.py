"""PIE checks for character identity, real inventory transfers, and shared UI; never saves fixtures."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueReview';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();stage='start';player=pc=menu=None;stamp=0
report={'checks':[]}
def check(ok,label):
 assert ok,label
 report['checks'].append(label)
def finish(error=''):
 report.update(result='failed' if error else 'passed',error=error)
 (out/'parity.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,player,pc,menu,stamp
 try:
  assert time.monotonic()-start<120,stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-start<15:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);pc=u.GameplayStatics.get_player_controller(world,0)
   ps=player.player_state
   check(str(ps.character_class_name)=='游侠','Sparrow character identity')
   check([str(s.definition.skill_id) for s in ps.initial_skill_slots[:3]]==['RapidFire','PenetratingShot','ArrowRain'],'three approved skill slots')
   check(all(not s.definition for s in ps.initial_skill_slots[3:6]),'unapproved slots empty')
   items=ps.get_inventory_component().get_snapshot().items
   bow=next(i for i in items if str(i.definition.definition_id)=='Rogue.StarterBow')
   report['inventory_count']=len(items)
   check(ps.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,bow.instance_id)==u.UmbraTransferResult.SUCCESS,'starter bow equips through real inventory transfer')
   report['attack_power']=ps.get_component_by_class(u.UmbraDerivedStatsComponent).get_snapshot().attack_power
   check(report['attack_power']>0,'equipped bow feeds GAS attack power')
   check(any(i.definition==bow.definition for i in ps.get_equipment_component().get_snapshot().items),'bow in authoritative equipment snapshot')
   pc.show_combat_hud();pc.toggle_character_menu();check(pc.is_character_menu_open(),'shared character menu opens')
   menus=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False);check(bool(menus),'shared character menu instance')
   menu=menus[0];menu.show_skills_page();stage='skills';stamp=time.monotonic();return
  if stage=='skills':
   if time.monotonic()-stamp<2:return
   world=editor.get_game_world()
   views=list(u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillTreeView,False));check(bool(views),'skill tree exists for Sparrow')
   nodes=[]
   for node in u.ObjectIterator(u.UmbraSkillTreeNode):
    outer=node.get_outer()
    while outer:
     if outer in views:nodes.append(node);break
     outer=outer.get_outer()
   check(bool(nodes),'skill tree nodes found')
   report['nodes']=[{'slot':n.skill_index,'kind':n.node_kind,'definition':str(n.definition.skill_id) if n.definition else None,'visible':str(n.get_visibility())} for n in nodes]
   for n in nodes:
    check((n.definition==player.player_state.initial_skill_slots[n.skill_index].definition),'skill tree binds character slot '+str(n.skill_index))
   portraits=list(u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraPortrait,False))
   check(bool(portraits),'class-aware HUD portrait exists')
   for portrait in portraits:
    image=u.UmbraSkillEditorLibrary.find_presentation_widget(portrait,'Image_253')
    check(isinstance(image.brush.resource_object,u.MaterialInstanceDynamic),'HUD uses live Sparrow portrait material')
   progression=player.player_state.get_progression_component()
   report['level_before']=progression.level
   progression.grant_experience(progression.get_required_experience()+1)
   check(progression.level==report['level_before']+1,'shared XP reward levels Sparrow')
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'skill-tree.png').resolve().as_posix()+'" -nosuffix')
   stage='character';stamp=time.monotonic();return
  if stage=='character':
   if time.monotonic()-stamp<2:return
   menu.show_character_page();stage='identity';stamp=time.monotonic();return
  if stage=='identity':
   if time.monotonic()-stamp<2:return
   heroes=u.WidgetLibrary.get_all_widgets_of_class(editor.get_game_world(),u.UmbraHeroInfo,False)
   check(bool(heroes),'shared character identity panel')
   for hero in heroes:
    picture=u.UmbraSkillEditorLibrary.find_presentation_widget(hero,'CharacterPortrait')
    check(picture.brush.resource_object==player.player_state.character_portrait,'character menu uses Sparrow portrait')
   u.SystemLibrary.execute_console_command(editor.get_game_world(),'Shot SHOWUI filename="'+(out/'character-menu.png').resolve().as_posix()+'" -nosuffix')
   stage='close';stamp=time.monotonic();return
  if stage=='close':
   if time.monotonic()-stamp<2:return
   pc.toggle_character_menu();check(not pc.is_character_menu_open(),'shared character menu closes');finish()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)
