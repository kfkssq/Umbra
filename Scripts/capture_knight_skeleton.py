"""Capture complete formations, validate settled incoming hits and skeleton freeze recovery."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'KnightSkeleton';L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector(0,0,300));camera.set_actor_label('FormationCaptureCamera')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[]};began=time.monotonic();stamp=0;index=0;world=p=cam=target=cc=None;groups=[]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def attr(a,n):return L.read_test_attribute(a,n)
def stage(s):
 global stamp
 state['stage']=s;stamp=u.GameplayStatics.get_time_seconds(world)
def camera_at(location,look):
 cam.set_actor_location(location,False,True);cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(location,look),False)
def finish(err=''):
 state.update(result='failed' if err else 'passed',error=err)
 (out/'incoming-and-visual.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,p,cam,index,target,cc
 try:
  assert time.monotonic()-began<120,'timeout'
  s=state['stage']
  if s=='start':
   if time.monotonic()-began<4:return
   level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
   world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
   if not p:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   for a in enemies:a.set_editor_property('ai_behavior_enabled',False)
   for key in ['KnightNormal','KnightElite','SkeletonNormal','SkeletonElite']:
    group=[a for a in enemies if a.get_actor_label().startswith('Formation_'+key+'_')];check(len(group)==9,key+' intact saved formation')
    groups.append((key,group))
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='FormationCaptureCamera')
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0.)
   camera_at(u.Vector(5600,-5800,6600),u.Vector(0,100,0));stage('overview');return
  t=u.GameplayStatics.get_time_seconds(world)-stamp
  if s=='overview' and t>2:
   check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/'formations-overview.png')),'overview captured')
   stage('setup');return
  if s=='setup':
   key,group=groups[index];a=next(a for a in group if a.get_actor_label().endswith('R2C2'));origin=a.get_actor_location()
   camera_at(origin+u.Vector(1050,-1200,850),origin);stage('capture');return
  if s=='capture' and t>2:
   key,group=groups[index];check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/(key+'-formation.png'))),key+' formation captured')
   a=next(a for a in group if a.get_actor_label().endswith('R3C2'))
   for prop in ['DodgeChance','BlockChance','Armor','SlashingResistance']:L.set_skill_test_attribute(a,prop,0.)
   hp=attr(a,'Health');tough=attr(a,'Toughness');check(L.apply_defense_test_hit(p,a,False),key+' settled hit accepted')
   if 'Elite' in key:
    check(attr(a,'Health')==hp and attr(a,'Toughness')<tough,key+' extra layer absorbs damage')
    L.set_skill_test_attribute(a,'Toughness',.01);check(L.apply_defense_test_hit(p,a,False),key+' breaking hit accepted')
    check(attr(a,'Toughness')==0 and a.get_component_by_class(u.UmbraEnemyControlComponent).is_controlled(),key+' settled break causes control')
   else:check(attr(a,'Health')<hp,key+' damage reaches primary health')
   profile=a.definition.recovery;sk=a.mesh.get_skeletal_mesh_asset().skeleton
   for prop in ['knockback','knockdown','airborne','landing','downed','get_up']:
    clip=profile.get_editor_property(prop);check(clip.get_editor_property('skeleton')==sk and clip.get_editor_property('additive_anim_type')==u.AdditiveAnimationType.AAT_NONE,key+' valid '+prop)
   index+=1
   if index<len(groups):stage('setup');return
   target=next(a for a in groups[2][1] if a.get_actor_label().endswith('R1C1'));cc=target.get_component_by_class(u.UmbraEnemyControlComponent);cc.knockdown(.8);stage('down');return
  if s=='down' and 'DOWNED' in str(cc.state):
   tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))');u.AbilitySystemLibrary.add_loose_gameplay_tags(target,tags);stage('frozen');return
  if s=='frozen' and t>1.5:
   check('DOWNED' in str(cc.state) and target.mesh.get_editor_property('pause_anims'),'skeleton frozen downed pose pauses recovery')
   tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))');u.AbilitySystemLibrary.remove_loose_gameplay_tags(target,tags);stage('thaw');return
  if s=='thaw' and t>4:
   check(not cc.is_controlled(),'skeleton thaws and gets up')
   L.set_skill_test_attribute(target,'Health',.01);L.set_skill_test_attribute(target,'Armor',0.);check(L.apply_defense_test_hit(p,target,False),'settled lethal hit accepted');stage('death');return
  if s=='death' and t>2.5:
   check(attr(target,'Health')<=0 and not cc.is_controlled(),'settled damage produces terminal death');finish()
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)
