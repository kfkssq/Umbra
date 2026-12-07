"""Skill-tree OnClicked handlers and real ability casts; never saves PIE fixtures."""
import unreal as u,json,time,traceback,os
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueVariants'/os.environ.get('UMBRA_VARIANT_TAKE','Take01');out.mkdir(exist_ok=False)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
settings=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
cases=[('cold_lowfps',0,0,8),('base',0,0,30),('accelerated',0,5,30),('bounce',0,4,30),('split',1,4,30),('giant',1,5,30),('cancel_after',0,0,30),('cancel_before',0,0,30),('held',0,0,30),('speed_snapshot',0,0,30),('speed_double',0,0,30),('school_snapshot',0,0,30),('giant_wall',1,5,30)]
r={'checks':[],'cases':[],'frames':[],'audio_audition':False,'damage_overrides':False}
state='start';started=time.monotonic();stamp=0;index=0;last=-1;p=pc=world=tree=menu=progress=None;targets=[];case=None;busy=False
def check(ok,label):
 assert ok,label
 r['checks'].append(label)
def read_property(obj,*names):
 for name in names:
  try:return str(obj.get_editor_property(name))
  except Exception:pass
 return 'unavailable; use native log, not a snapshot validation'
def finish(error=''):
 global state,stamp
 r.update(error=error,status='failed' if error else 'recorded_pending_review')
 if error and p:u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/'failure.png'))
 (out/'evidence.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if p:L.inject_skill_test_input(p,0,False);L.set_lab_hardware_input_enabled(p,True)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 state='shutdown';stamp=time.monotonic()
def tick(dt):
 global state,stamp,p,pc,world,tree,menu,progress,targets,index,last,case,busy
 if busy:return
 busy=True
 try:
  if state=='shutdown':
   if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
   u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*settings)
   u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-started<240,'timeout '+state
  if state=='start':level.editor_request_begin_play();state='boot';return
  if not level.is_in_play_in_editor():return
  world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
  if not p:return
  t=u.GameplayStatics.get_time_seconds(world)
  if state=='boot':
   if time.monotonic()-started<14:return
   pc=p.get_controller();progress=p.player_state.get_progression_component()
   check(L.set_lab_hardware_input_enabled(p,False),'disable external input for recording')
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0')
   p.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',1150.)
   targets=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter));targets.sort(key=lambda a:(a.get_actor_location()-p.get_actor_location()).length())
   check(len(targets)>=3,'three existing training targets')
   pc.toggle_character_menu();menu=next(w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraCharacterMenu,False) if w.get_owning_player()==pc)
   menu.show_skills_page();tree=L.find_presentation_widget(menu,'SkillTreeView');stamp=t;state='ui';return
  if state=='ui':
   if t-stamp<2:return
   for slot in [0,1]:
    tree.focus_skill(slot)
    for kind in [1,2,3]:check(L.find_presentation_widget(tree,'SkillNode_%d_%d'%(slot,kind)).get_visibility()==u.SlateVisibility.COLLAPSED,'no unapproved bonus '+str((slot,kind)))
    for kind in [4,5]:check(L.find_presentation_widget(tree,'SkillNode_%d_%d'%(slot,kind)).get_visibility()==u.SlateVisibility.VISIBLE,'mutation visible '+str((slot,kind)))
   tree.focus_skill(0);stamp=t;state='ui_click';return
  if state=='ui_click':
   if t-stamp<2:return
   budget=progress.skill_points
   r['ui_before']={'budget':budget,'can':progress.can_upgrade_branch('RapidFire',4),'state':str(progress.get_skill_branches('RapidFire'))}
   L.find_presentation_widget(tree,'SkillNode_0_4').activate_node()
   r['checks'].append('node OnClicked handler bounce (synthetic pointer helper unreliable)')
   r['ui_after']={'budget':progress.skill_points,'state':str(progress.get_skill_branches('RapidFire')),'selected':tree.selected_node_kind}
   stamp=t;state='ui_verify';return
  if state=='ui_verify':
   if t-stamp<1:return
   budget=r['ui_before']['budget']
   check(progress.get_skill_branches('RapidFire').mutation==4 and progress.skill_points==budget-1,'bounce unlock spends one point')
   L.find_presentation_widget(tree,'SkillNode_0_5').activate_node()
   stamp=t;state='ui_exclusive';return
  if state=='ui_exclusive':
   if t-stamp<1:return
   budget=r['ui_before']['budget']
   check(progress.get_skill_branches('RapidFire').mutation==4 and progress.skill_points==budget-1,'mutations exclusive')
   tree.select_node(0,4)
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'tree-bounce.png').resolve().as_posix()+'" -nosuffix')
   stamp=t;state='ui_reset';return
  if state=='ui_reset':
   if t-stamp<1:return
   tree.refund_selected_node()
   r['checks'].append('node refund UI handler')
   stamp=t;state='ui_reset_verify';return
  if state=='ui_reset_verify':
   if t-stamp<1:return
   budget=r['ui_before']['budget']
   check(progress.get_skill_branches('RapidFire').mutation==0 and progress.skill_points==budget,'reset refunds once')
   tree.focus_skill(1);tree.select_node(1,5);stamp=t;state='ui_pen';return
  if state=='ui_pen':
   if t-stamp<1:return
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'tree-giant.png').resolve().as_posix()+'" -nosuffix')
   stamp=t;state='ui_close';return
  if state=='ui_close':
   if t-stamp<1:return
   pc.toggle_character_menu();state='setup'
  if state=='setup':
   if index>=len(cases):finish();return
   name,slot,mutation,fps=cases[index]
   for sid in ['RapidFire','PenetratingShot']:progress.reset_skill_branches(sid)
   sid='RapidFire' if slot==0 else 'PenetratingShot'
   if mutation:progress.upgrade_branch(sid,mutation)
   check(progress.get_skill_branches(sid).mutation==mutation,'selected '+name)
   check(L.configure_element_school_test(p,slot,-1),'base school '+name)
   check(L.set_skill_test_attribute(p,'AttackSpeed',2. if name=='speed_double' else 1.),'isolated attack speed fixture '+name)
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS '+str(fps))
   for i,a in enumerate(targets):
    offsets=[u.Vector(0,650,0),u.Vector(210,950,0),u.Vector(-210,950,0)]
    a.set_actor_location(p.get_actor_location()+(offsets[i] if i<3 else u.Vector(4000+i*200,0,0)),False,True)
   if name=='giant_wall':
    wall=L.spawn_skill_test_wall(p);check(bool(wall),'thin wall exists');wall.set_actor_scale3d(u.Vector(3,.02,3))
   case={'name':name,'skill':sid,'school':'Base','mutation':mutation,'start':t,'arrows':{},'health_before':[L.read_test_attribute(a,'Health') for a in targets[:3]],'giant_candidate':False}
   r['cases'].append(case);stamp=t;state='ready'
  if state in ['ready','run']:
   if t-last>=.065:
    f='frame_%05d.png'%len(r['frames']);ok=u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/f));r['frames'].append(dict(file=f,t=t,case=index,ok=bool(ok)));last=t
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrow):
    if a.get_owner()==p and a.get_name() not in case['arrows']:case['arrows'][a.get_name()]={'first':t,'secondary':read_property(a,'bSecondary','b_secondary','secondary'),'branches':read_property(a,'Branches','branches'),'school':read_property(a,'VisualSchool','visual_school')}
  if state=='ready' and t-stamp>1:
   slot=cases[index][1]
   check(L.activate_sparrow_test_skill(p,slot,targets[0].get_actor_location()-u.Vector(0,0,90)),'actual cast '+case['name'])
   case['cast']=t;state='run'
  if state=='run':
   elapsed=t-case['cast'];name=case['name']
   if name in ['cancel_before','cancel_after'] and not case.get('cancelled') and elapsed>(.02 if name=='cancel_before' else .24):
    L.interrupt_skill_test(p,name=='cancel_after');case['cancelled']=t
   if name=='held':L.inject_skill_test_input(p,0,elapsed<5.2)
   if name=='speed_snapshot' and elapsed>.24 and not case.get('changed'):
    check(L.set_skill_test_attribute(p,'AttackSpeed',2.),'change speed during volley');case['changed']=t
   if name=='school_snapshot' and elapsed>.24 and not case.get('changed'):
    check(L.configure_element_school_test(p,0,0),'change school during volley');case['changed']=t
   if elapsed>7:
    case['health_after']=[L.read_test_attribute(a,'Health') for a in targets[:3]]
    case['trails_after_recovery']=len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrowTrail))
    check(case['trails_after_recovery']==0,'no residual trails '+name)
    index+=1;state='setup'
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
