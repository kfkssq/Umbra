"""Rendered PIE acceptance: allocation buttons, live budgets and skill upgrade."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PrimaryAllocation';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=N.configure_play_settings(0,1,True)
start=stamp=time.monotonic();state={'stage':'start','checks':[]};world=pc=menu=panel=p=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,label):
 assert v,label
 state['checks'].append(label)
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic()
def find(w,n):return L.find_presentation_widget(w,n)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,pc,menu,panel,p
 try:
  assert time.monotonic()-start<150,state
  if state['stage']=='start':level.editor_request_begin_play();stage('wait');return
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-stamp<10:return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);p=pc.player_state.get_progression_component()
   check(p.primary_points==99 and p.skill_points==99,'Both initial budgets are 99')
   state['primaries']={n:L.read_test_attribute(pc.player_state,n) for n in ['Strength','Dexterity','Intelligence','Faith']}
   check(all(v==10 for v in state['primaries'].values()),'Initial GAS primaries are 10/10/10/10')
   pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu))
   panel=find(menu,'WBP_AttributeMenu.WBP_PrimaryAttribute');check(panel is not None,'Primary panel exists');stage('initial');return
  if time.monotonic()-stamp<1:return
  if state['stage']=='initial':
   check(str(find(panel,'PrimaryPointsText').get_text())=='99','Budget displays 99')
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'initial.png').as_posix()+'" -nosuffix')
   stage('allocate');return
  if state['stage']=='allocate':
   for name in ['Strength','Dexterity','Intelligence','Faith']:
    find(panel,name+'Entry.AllocateButton').on_clicked.broadcast()
    check(L.read_test_attribute(pc.player_state,name)==11,name+' button adds one GAS point')
   check(p.primary_points==95 and str(find(panel,'PrimaryPointsText').get_text())=='95','Four clicks cost four points and refresh text')
   p.allocate_primary(u.UmbraPrimaryAttribute.STRENGTH,96)
   check(p.primary_points==95,'Overspend rejected')
   p.allocate_primary(u.UmbraPrimaryAttribute.STRENGTH,95)
   check(p.primary_points==0,'Budget can be exhausted')
   check(all(not find(panel,n+'Entry.AllocateButton').get_is_enabled() for n in ['Strength','Dexterity','Intelligence','Faith']),'All plus buttons disable at zero')
   p.allocate_primary(u.UmbraPrimaryAttribute.FAITH,1);check(p.primary_points==0,'Zero budget rejects further allocation')
   p.grant_experience(p.get_required_experience())
   check(p.primary_points==3 and all(find(panel,n+'Entry.AllocateButton').get_is_enabled() for n in ['Strength','Dexterity','Intelligence','Faith']),'Level reward refreshes all buttons')
   menu.show_skills_page();stage('skills');return
  if state['stage']=='skills':
   tree=find(menu,'SkillTreeView');tree.select_node(0,0)
   check(str(find(tree,'AvailablePoints').get_text())=='100','Skill page displays initial 99 plus level reward')
   find(tree,'LearnSkillButton').on_clicked.broadcast();stage('learned');return
  if state['stage']=='learned':
   check(p.skill_points==99,'Skill learning consumes one point')
   finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
