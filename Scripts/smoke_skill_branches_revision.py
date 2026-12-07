"""Actual Slate pointer routing, revised page snapshots and real-input combat cases with normal cooldowns."""
import unreal as u,time,json,statistics,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillBranchesRevision';out.mkdir(exist_ok=True)
ui_only='-SkillBranchesUIOnly' in u.SystemLibrary.get_command_line()
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True);oldcd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');orbit=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
state={'stage':'start','checks':[],'cases':[]};start=time.monotonic();stamp=0;world=player=pc=p=menu=tree=target=cur=None;victims=[]
cases=[] if ui_only else ['wave_row','orbit_base','orbit_fast','orbit_multiple','orbit_tip']
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,text):
 assert ok,text
 if text not in state['checks']:state['checks'].append(text)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def find(n):return L.find_presentation_widget(tree,n)
def key(n,b):
 k=u.Key();k.import_text(n);L.inject_target_pointer(player,k,b)
def pools(e):return sum(L.read_test_attribute(e,n) for n in ('Health','Toughness','Shield'))
def shot(n):
 if n.startswith('tree'):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
 else:check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(player,str(out/(n+'.png'))),'Game viewport captures')
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:
  if player:key('LeftMouseButton',False);key('LeftShift',False)
  u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(oldcd))
 (out/('ui.json' if ui_only else 'pie.json')).write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,pc,p,menu,tree,target,victims,cur
 try:
  assert time.monotonic()-start<240,'timeout '+state['stage']
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-start<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   pc=u.GameplayStatics.get_player_controller(world,0);p=player.player_state.get_component_by_class(u.UmbraProgressionComponent)
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0');L.prepare_skill_test(world)
   pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
   menu.show_skills_page();tree=L.find_presentation_widget(menu,'SkillTreeView');tree.focus_skill(0);tree.select_node(0,1);stage('ui');return
  t=now()-stamp
  if s=='ui' and t>.8:
   check('当前' in str(find('SelectedSkillDescription').get_text()) and '下一级' in str(find('SelectedSkillDescription').get_text()),'Current and next values shown')
   before=p.skill_points;node=find('SkillNode_0_1');state['point_before']=before
   check(L.click_skill_node_for_test(node,False),'Slate left pointer routed')
   state['point_after']=p.skill_points;state['rank_after']=p.get_skill_branches(wave.skill_id).first
   check(p.skill_points==before-1 and p.get_skill_branches(wave.skill_id).first==1,'Left click buys exactly one rank')
   check(L.click_skill_node_for_test(node,True),'Slate right pointer routed')
   check(p.skill_points==before and p.get_skill_branches(wave.skill_id).first==0,'Right click refunds exactly one rank')
   for k in (1,2,3):
    check('Round' in find('SkillNode_0_'+str(k)).widget_style.normal.resource_object.get_name(),'Round bonus '+str(k))
   check(find('SchoolSourceName').justification==u.TextJustify.CENTER and find('SchoolSourceHeading').justification==u.TextJustify.CENTER,'School source centered')
   L.click_skill_node_for_test(node,False);stage('ui_shot');return
  if s=='ui_shot' and t>.5:shot('tree-wave');stage('ui_orbit');return
  if s=='ui_orbit' and t>.5:
   find('ResetBranchesButton').on_clicked.broadcast();tree.focus_skill(1);tree.select_node(1,1);stage('ui_orbit_shot');return
  if s=='ui_orbit_shot' and t>.5:shot('tree-orbit');stage('ui_end');return
  if s=='ui_end' and t>.5:pc.toggle_character_menu();pc.set_view_target_with_blend(player,0);stage('next');return
  if s=='next':
   if not cases:finish();return
   mode=cases.pop(0);p.reset_skill_branches(orbit.skill_id);p.reset_skill_branches(wave.skill_id)
   if mode=='orbit_fast':
    for i in range(3):p.upgrade_branch(orbit.skill_id,1)
   if mode=='orbit_multiple':p.upgrade_branch(orbit.skill_id,4)
   target=L.prepare_skill_test(world);check(bool(target),'Enemy fixture')
   origin=player.get_actor_location();victims=[target]
   if mode=='wave_row':
    victims=([target]+[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if e!=target])[:3]
    for e,pos in zip(victims,[u.Vector(-60,600,0),u.Vector(60,640,0),u.Vector(0,950,0)]):e.set_actor_location(origin+pos,False,True)
    aim=pc.get_component_by_class(u.UmbraSkillTargetingComponent)
    if not aim.is_wave_attack_mode():L.inject_skill_test_input(player,0)
    check(L.inject_lab_ground_click(player,origin+u.Vector(0,1100,-96),False),'Aim wave')
   else:target.set_actor_location(origin+u.Vector(0,350 if mode=='orbit_tip' else 180,0),False,True)
   cur={'mode':mode,'before':[pools(e) for e in victims],'samples':[],'hits':[],'shots':0};state['cases'].append(cur);stage('ready');return
  if s=='ready' and t>max(wave.cooldown_seconds,orbit.cooldown_seconds)+.5:
   if cur['mode']=='wave_row':key('LeftShift',True);key('LeftMouseButton',True)
   else:L.inject_skill_test_input(player,1,True)
   stage('sample');return
  if s=='sample':
   iswave=cur['mode']=='wave_row'
   if t>.1:key('LeftMouseButton',False);key('LeftShift',False);L.inject_skill_test_input(player,1,False)
   actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile if iswave else u.UmbraOrbitSword)
   v=pools(target);previous=cur['samples'][-1]['pool'] if cur['samples'] else cur['before'][0]
   if v<previous-.01:cur['hits'].append(round(t,4))
   cur['samples'].append({'t':round(t,4),'pool':v,'count':len(actors)})
   if actors and cur['shots']<3 and t>1+cur['shots']*.35:shot(cur['mode']+'-'+str(cur['shots']));cur['shots']+=1
   if t<(3 if iswave else 7):return
   cur['after']=[pools(e) for e in victims]
   if iswave:check([a<b for a,b in zip(cur['after'],cur['before'])]==[True,True,False],'Wave hits offset side-by-side front row but not rear row')
   else:
    check(len(cur['hits'])>=2,cur['mode']+' repeated physical contact')
    intervals=[b-a for a,b in zip(cur['hits'],cur['hits'][1:])];cur['median_interval']=statistics.median(intervals)
    check(min(intervals)>.08,cur['mode']+' no per-frame repeat')
    if cur['mode']=='orbit_fast':
     base=next(c for c in state['cases'] if c['mode']=='orbit_base')['median_interval']
     check(cur['median_interval']<base*.87,'Speed ranks shorten real damage interval')
    if cur['mode']=='orbit_multiple':
     base=next(c for c in state['cases'] if c['mode']=='orbit_base')['median_interval']
     check(cur['median_interval']<base*.6,'Each passing sword damages independently')
    L.inject_skill_test_input(player,1,True)
   stage('cleanup');return
  if s=='cleanup':
   L.inject_skill_test_input(player,1,False)
   if t<2:return
   check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword),'Whole group retires');stage('next')
 except Exception as e:u.log_error('BRANCH_REVISION_FAILED '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
