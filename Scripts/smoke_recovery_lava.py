"""Rendered slot5: pull/LOS, stagger, fire ticks, area exit/reentry, timed eruption, cancellation/death cleanup."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryLava';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery');eruption=u.load_asset('/Game/Asset/Barbar/Particles/Impacts/PS_Impact_ExplosionHeavy_LavaPuddle')
state=dict(stage='start',checks=[],cases=[]);cases=['full','boundary','leave_reenter','cancel_pull','wall_pull','late_entry','death_stagger']
began=time.monotonic();world=player=aim=case=wall=None;enemies=[];start=point=None;stamp=0.;cd=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def now():return u.GameplayStatics.get_time_seconds(world)
def hp(a):return lib.read_test_attribute(a,'Health')
def cc(a):return a.get_component_by_class(u.UmbraEnemyControlComponent)
def check(v,s):
 assert v,s
 state['checks'].append(s)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def snapshot():
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8')
def shot(n):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
def mouse(name):
 k=u.Key();k.import_text(name);lib.inject_target_pointer(player,k,True);lib.inject_target_pointer(player,k,False)
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if aim:aim.set_component_tick_enabled(True)
 if world:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cd))
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 snapshot();u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def place(e,delta):
 e.set_actor_location(start+delta,False,True);e.get_component_by_class(u.CharacterMovementComponent).stop_movement_immediately()
def tick(dt):
 global world,player,aim,case,wall,enemies,start,point,cd
 try:
  assert time.monotonic()-began<260,'timeout '+state['stage']
  if state['stage']=='start':level.editor_request_begin_play();state['stage']='wait';return
  if state['stage']=='wait' and level.is_in_play_in_editor() and time.monotonic()-began>8:
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   start=player.get_actor_location();point=start-u.Vector(0,0,player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
   aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
   check(d.recovery_lava and d.resource_cost==0,'saved lava defaults')
   cd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns');u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
   stage('next');return
  if state['stage']=='next':
   if not cases:finish();return
   if u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava) or u.GameplayStatics.get_all_actors_of_class(world,d.strike_visual_class):return
   if wall:wall.destroy_actor();wall=None
   player.set_actor_location(start,False,True);target=lib.prepare_skill_test(world)
   enemies=[target]+[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if e!=target and hp(e)>0][:2]
   check(len(enemies)==3,'three enemy fixtures')
   for e in enemies:
    e.set_editor_property('ai_behavior_enabled',False)
    e.get_component_by_class(u.CharacterMovementComponent).set_movement_mode(u.MovementMode.MOVE_WALKING)
    lib.set_skill_test_attribute(e,'Health',100. if e!=target else 10000.);lib.set_skill_test_attribute(e,'HealthRegen',0.)
   place(enemies[0],u.Vector(600,0,0));place(enemies[1],u.Vector(0,600,0));place(enemies[2],u.Vector(900,0,0))
   lib.set_skill_test_attribute(player,'Resource',0.);lib.set_skill_test_attribute(player,'Health',40.);lib.set_skill_test_attribute(player,'HealthRegen',0.)
   name=cases.pop(0);case=dict(name=name,stagger=False,burn=False,launch=False);state['cases'].append(case)
   if name=='wall_pull':
    wall=lib.spawn_skill_test_wall(player);wall.set_actor_scale3d(u.Vector(.2,5,4));wall.set_actor_location(start+u.Vector(300,0,100),False,True)
   stage('settle');return
  if state['stage']=='settle':
   if now()-stamp<.4:return
   check(lib.inject_skill_test_input(player,4),'slot5 '+case['name']);stage('pull');return
  if state['stage']=='pull':
   t=now()-stamp;n=case['name'];dist=(enemies[0].get_actor_location()-start).length()
   if n=='full' and .08<t<.15:
    check(600-dist<70,'gravity starts smoothly instead of constant-speed snap');case['gravity_ramp']=True
   if n=='late_entry' and t>.2 and not case.get('entered'):
    place(enemies[2],u.Vector(-650,0,0));case['entered']=True
   if n=='cancel_pull' and t>.2:
    check(cc(enemies[0]).is_controlled(),'pull holds control');lib.interrupt_skill_test(player,True);stage('cancelled');return
   if t<1.2:return
   if n=='wall_pull':
    check(dist>580,'wall prevents pull');lib.interrupt_skill_test(player,True);stage('cancelled');return
   check(dist<230,'enemy pulled near caster')
   check((enemies[1].get_actor_location()-start).length()<230,'multiple enemies gathered')
   if n=='late_entry':check((enemies[2].get_actor_location()-start).length()<250,'gravity captures enemy entering during pull')
   else:check((enemies[2].get_actor_location()-start).length()>880,'outside pull radius unchanged')
   stage('aim');return
  if state['stage']=='aim':
   if not aim.is_targeting():
    assert now()-stamp<4,'post-ascent aim missing';return
   aim.set_component_tick_enabled(False)
   if case['name']=='boundary':
    place(enemies[0],u.Vector(d.radius-10,0,0));place(enemies[1],u.Vector(0,d.radius+10,0))
   check(aim.update_target_location(point),'landing target valid');point=aim.aim_location
   case['pre_hp']=[hp(e) for e in enemies];mouse('LeftMouseButton');stage('fall');return
  if state['stage']=='fall':
   zones=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava)
   if not zones:
    assert now()-stamp<3,'landing zone missing';return
   check(len(zones)==1,'one committed lava zone')
   check('STAGGERED' in str(cc(enemies[0]).state),'landing staggers enemy')
   check(hp(enemies[0])<case['pre_hp'][0],'landing deals original hit')
   case['stagger']=True;case['land_hp']=[hp(e) for e in enemies]
   case['launch_xy']=[enemies[0].get_actor_location().x,enemies[0].get_actor_location().y]
   if case['name']=='boundary':check(not cc(enemies[1]).is_controlled(),'outside radius not knocked down')
   if case['name']=='death_stagger':lib.set_skill_test_attribute(enemies[0],'Health',0.)
   stage('lava');return
  if state['stage']=='lava':
   t=now()-stamp;n=case['name'];e=enemies[0]
   if n=='death_stagger' and .2<t<.5:
    check(hp(e)<=0 and not cc(e).is_controlled(),'dead enemy stays dead and releases control');case['death_cleaned']=True
   if .2<t<.4 and not case.get('pose_shot'):
    if n=='full':
     shot('stagger');check('ANIMATION_BLUEPRINT' in str(e.mesh.get_animation_mode()),'additive stagger uses enemy animation blueprint')
     check(cc(e).get_editor_property('stagger_animation').get_name()=='HitReact_Front','actual existing hit reaction bound')
     anim=e.mesh.get_anim_instance();montage=anim.get_current_active_montage()
     check(montage is not None,'stagger montage actively playing')
     check(abs(anim.montage_get_position(montage)-t)<.12,'stagger plays forward at natural speed')
    case['pose_shot']=True
   if .6<t<1.4 and n!='death_stagger':
    check(hp(e)<case['land_hp'][0],'lava fire damage after impact');case['burn']=True
   if n=='full' and .85<t<1.1:
    check('ANIMATION_BLUEPRINT' in str(e.mesh.get_animation_mode()),'finished flinch restores ABP without frozen pose')
    check(e.mesh.get_anim_instance().get_current_active_montage() is None,'flinch naturally blends out')
    check(cc(e).is_controlled(),'control duration independent of short flinch')
   if n=='leave_reenter' and t>.75 and not case.get('left'):
    case['left_hp']=hp(e);place(e,u.Vector(800,0,0));case['left']=True
   if n=='leave_reenter' and 1.8<t<2.1 and not case.get('reentered'):
    check(hp(e)==case['left_hp'],'outside lava stops burn');check('AIRBORNE' not in str(cc(e).state),'outside eruption not launched')
    place(e,u.Vector(100,0,0));case['reentered']=True;case['reenter_hp']=hp(e)
   if t<d.recovery_eruption_delay-.1:
    check(not case['launch'],'no premature eruption')
   if d.recovery_eruption_delay+.18<t<d.recovery_eruption_delay+.5 and n not in ['leave_reenter','death_stagger']:
    check('AIRBORNE' in str(cc(e).state),'eruption launches enemy');check(e.get_actor_location().z>start.z+35,'physical upward displacement')
    loc=e.get_actor_location();check((loc.x-case['launch_xy'][0])**2+(loc.y-case['launch_xy'][1])**2<25,'eruption remains vertical at original XY')
    check(lib.count_skill_test_niagara(player,eruption)>0,'launch accompanies second Niagara eruption');case['launch']=True
    if n=='full' and not case.get('launch_shot'):shot('eruption-launch');case['launch_shot']=True
   if n=='boundary' and t>1.7:
    check(not cc(enemies[1]).is_controlled() and hp(enemies[1])==case['pre_hp'][1],'outside boundary never damaged or launched')
   if t<6:return
   check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava),'lava expires')
   check(not u.GameplayStatics.get_all_actors_of_class(world,d.strike_visual_class),'lava VFX expires with damage area')
   if n=='death_stagger':check(case.get('death_cleaned',False),'death clears control without resurrection')
   else:
    check(not cc(e).is_controlled(),'enemy control fully restored')
    check(case['burn'],'observed burn')
    if n=='leave_reenter':check(hp(e)<case['reenter_hp'],'return to lava resumes burn')
    else:check(case['launch'],'observed eruption')
   if n!='late_entry':check(hp(enemies[2])==case['pre_hp'][2],'outside area unaffected')
   check(lib.read_test_attribute(player,'Resource')==0,'zero resource cost');case['result']='passed';snapshot();stage('next');return
  if state['stage']=='cancelled' and now()-stamp>.7:
   check(not cc(enemies[0]).is_controlled(),'cancel releases pulled enemies')
   check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava),'cancel spawns no lava')
   case['result']='passed';snapshot();stage('next')
 except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)



