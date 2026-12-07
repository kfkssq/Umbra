"""Original-source review on knight and skeleton; one capture each, no production binding saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'PoisonStatus/ApprovedCenterRestored';out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
# User-selected CenterBoundReview restoration; no later material or source-max experiments.
root='/Game/Combat/Elements/Review/Poison/'
system=u.load_asset(root+'NS_PoisonCenterApproved') or u.EditorAssetLibrary.duplicate_asset('/Game/Asset/BuffLoop/NS/Vfx_GpuVolumetricPoison',root+'NS_PoisonCenterApproved');assert system
report=L.configure_poison_cloud_review(system)
(out/'tuning.txt').write_text(report,encoding='utf-8')
assert 'Valid=1 Ready=1' in report,report
assert u.EditorAssetLibrary.save_loaded_asset(u.load_asset(root+'NMS_PoisonCenterDensityBound'),False)
assert u.EditorAssetLibrary.save_loaded_asset(system,False)
assert level.load_level('/Game/Maps/L_Prototype')
classes=[]
for key,path in [('Knight','/Game/Enemies/DarkKnight/BP_KnightNormal'),('Skeleton','/Game/Enemies/Skeleton/BP_SkeletonNormal')]:
 dest='/Game/Combat/Elements/Review/Poison/BP_PoisonCenter_'+key
 bp=u.load_asset(dest) or u.EditorAssetLibrary.duplicate_asset(path,dest);assert bp
 statuses=u.get_default_object(bp.generated_class()).get_editor_property('statuses')
 statuses.set_editor_property('poisoned_effect',system);statuses.set_editor_property('effect_offset',u.Vector(0,0,0))
 u.BlueprintEditorLibrary.compile_blueprint(bp);assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
 classes.append((key,bp.generated_class()))
 u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(bp.generated_class(),u.Vector(0,0,100))
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector());camera_name=camera.get_name()
tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Poisoned")))')
state={'stage':'wait','checks':[],'shots':[]};began=time.monotonic();index=-1;enemy=world=player=cam=None;stamp=0

def finish(err=''):
 state.update(result='failed' if err else 'passed',error=err)
 (out/'result.json').write_text(json.dumps(state,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()

def fx():return [c for c in enemy.get_components_by_class(u.NiagaraComponent) if c.get_asset()==system]
def next_enemy():
 global enemy,index,stamp
 index+=1
 if index==len(classes):finish();return
 key,cls=classes[index];enemy=u.GameplayStatics.get_all_actors_of_class(world,cls)[0]
 enemy.set_actor_location(u.Vector(0,0,110),False,True)
 target=enemy.get_actor_location();cam.set_actor_location(target+u.Vector(430,-450,200),False,True)
 cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),target),False)
 u.AbilitySystemLibrary.add_loose_gameplay_tags(enemy,tags)
 assert len(fx())==1
 fx()[0].set_variable_float('User._height',0.)
 fx()[0].set_variable_float('User._Size',.45)
 state['component']=fx()[0].get_name();stamp=u.GameplayStatics.get_time_seconds(world);state['stage']='active'

def tick(dt):
 global world,player,cam
 try:
  assert time.monotonic()-began<240,'timeout'
  if state['stage']=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   L.prepare_skill_test(world)
   for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):a.set_actor_location(u.Vector(6000,6000,100),False,True)
   player.set_actor_location(u.Vector(700,0,100),False,True)
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camera_name)
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0)
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30');next_enemy();return
  if state['stage']!='active':return
  key=classes[index][0];elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  assert len(fx())==1 and fx()[0].get_name()==state['component'],'duplicate or missing component'
  growth=min(1.,elapsed/.8);growth=growth*growth*(3-2*growth)
  fx()[0].set_variable_float('User._AllAlpha',.55*growth)
  for second in [30]:
   label=key+'_'+str(second)
   if elapsed>=second and label not in state['shots']:
    state['shots'].append(label)
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(label+'.png')).as_posix()+'" -nosuffix');return
  if elapsed>15 and key+' refreshed' not in state['checks']:
   u.AbilitySystemLibrary.add_loose_gameplay_tags(enemy,tags);u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy,tags)
   state['checks'].append(key+' refreshed')
  if elapsed>32:
   u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy,tags);assert not fx(),'cleanup failed'
   state['checks'].append(key+' single component, refresh and removal passed')
   enemy.set_actor_location(u.Vector(6000,6000,100),False,True);next_enemy()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick);level.editor_request_begin_play()
