"""Rendered PIE: real pawn navigation, default camera, temporary combat fixtures.

Never saves PIE changes or edits production characters, abilities, or enemy definitions.
"""
import unreal as u
import json, math, sys, time, traceback
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from dungeon_greybox_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonGreybox'
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level(MAP)
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
state={'stage':'start','checks':[],'route':[],'camera_samples':[],'paths':[]}
began=time.monotonic()
world=p=pc=None
stamp=0
index=0
enemies=[]
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(value,name):
    assert value,name
    state['checks'].append(name)

def now():
    return u.GameplayStatics.get_time_seconds(world)

def stage(name):
    global stamp
    state['stage']=name
    stamp=now() if world else 0

def shot(name):
    u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')

def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error,elapsed_seconds=time.monotonic()-began)
    (out/'pie.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def camera_sample(name):
    cam=p.get_component_by_class(u.CameraComponent)
    # Sample torso/head rays, not floor-level rays that intentionally meet the low perimeter.
    origin=cam.get_world_location()
    for z in (25,70):
        target=p.get_actor_location()+u.Vector(0,0,z)
        hit=u.SystemLibrary.line_trace_single(world,origin,target,u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[p],u.DrawDebugTrace.NONE,True)
        state['camera_samples'].append({'name':name,'height_above_capsule':z,'blocked':hit is not None})
        check(hit is None,'camera clear '+name+' z='+str(z))

def destination(i):
    return u.Vector(*walk[i],0)

# Walk the full side loop, then return through the direct main route and circle the Boss arena.
walk=ROUTE+[(17500,-500),(18700,800),(17500,2100),(16300,800),(17500,800),
            (13600,800),(10300,800),(8450,800),(6500,800)]

def tick(dt):
    global world,p,pc,index,enemies
    try:
        assert time.monotonic()-began<480,'overall timeout '+state['stage']
        s=state['stage']
        if s=='start':
            if time.monotonic()-began<4:return
            level.editor_request_begin_play();state['stage']='wait';return
        if s=='wait':
            if not level.is_in_play_in_editor():return
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p:return
            if not state.get('spawn_probe') and now()>3:
                state['spawn_probe']=str(p.get_actor_location())
                shot('spawn_probe')
            if now()<12:return
            pc=p.get_controller()
            check(p.get_class().get_name().startswith('BP_'),'production Blueprint player spawned')
            check(len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemySpawner))==0,'no template spawners retained')
            check(len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraARPGEnemyCharacter))==0,'no template enemies retained')
            arm=p.get_component_by_class(u.SpringArmComponent)
            cam=p.get_component_by_class(u.CameraComponent)
            state['camera']={'arm_cm':arm.target_arm_length,'rotation':str(arm.get_world_rotation()),'fov':cam.field_of_view,'pawn':p.get_class().get_path_name()}
            state['nav']=[{'radius':n.get_editor_property('agent_radius'),'height':n.get_editor_property('agent_height'),'runtime':str(n.get_editor_property('runtime_generation'))} for n in u.GameplayStatics.get_all_actors_of_class(world,u.RecastNavMesh)]
            state['actual_spawn']=str(p.get_actor_location())
            for name,x,y,sx,sy in ROOMS:
                for ox,oy in [(0,0),(-sx*.3,0),(sx*.3,0),(0,-sy*.3),(0,sy*.3)]:
                    # UE's path validity requires movement; a zero-length origin path is not a failure of connectivity.
                    if x==0 and y==0 and ox==0 and oy==0:ox=150
                    path=L.get_lab_navigation_path(p,u.Vector(x+ox,y+oy,0))
                    check(len(path)>=1,'full path '+name+' '+str((ox,oy)))
                    state['paths'].append({'room':name,'target':[x+ox,y+oy],'points':len(path)})
            check(not L.get_lab_navigation_path(p,u.Vector(3000,6500,0)),'void outside map is not navigable')
            camera_sample('Entrance')
            shot('01_Entrance')
            index=1
            stage('walk_start');return
        t=now()-stamp
        if s=='walk_start':
            if t<1:return
            dest=destination(index)
            check(bool(L.get_lab_navigation_path(p,dest)),'route path '+str(index))
            state['leg_start']=[p.get_actor_location().x,p.get_actor_location().y]
            u.AIHelperLibrary.simple_move_to_location(pc,dest)
            stage('walk');return
        if s=='walk':
            pos=p.get_actor_location();dest=destination(index)
            distance=math.hypot(pos.x-dest.x,pos.y-dest.y)
            check_height=40<pos.z<180
            assert check_height,'fell off floor: '+str(pos)
            assert t<45,'navigation stalled on leg '+str(index)+' remaining '+str(distance)
            if distance>100:return
            pc.stop_movement()
            state['route'].append({'leg':index,'target':walk[index],'seconds':t,'remaining_cm':distance})
            stage('settle');return
        if s=='settle':
            if t<.7:return
            camera_sample('Route'+str(index))
            shot('route_%02d'%index)
            index+=1
            stage('walk_start' if index<len(walk) else 'click_start');return
        if s=='click_start':
            if t<1:return
            state['click_target']=p.get_actor_location()+u.Vector(0,400,-p.get_actor_location().z)
            check(L.inject_lab_ground_click(p,state['click_target'],True),'real ground click injected')
            stage('click');return
        if s=='click':
            if t>.1 and not state.get('click_released'):
                L.inject_lab_ground_click(p,state['click_target'],False)
                state['click_released']=True
            pos=p.get_actor_location();dest=state['click_target']
            distance=math.hypot(pos.x-dest.x,pos.y-dest.y)
            if distance>100:
                assert t<8,'real ground click did not reach destination'
                return
            state['click_remaining_cm']=distance
            del state['click_target']
            check(True,'production click-to-move reached ground target')
            pc.stop_movement()
            stage('combat_start');return
        if s=='combat_start':
            if t<1:return
            # Transient PIE-only enemies; use existing definitions and real AI/attacks.
            for i in range(6):
                name=['Soldier','Raider','Soldier','Raider','Soldier','Elite'][i]
                cls=u.load_class(None,'/Game/Enemies/DarkKnight/BP_DK_'+name+'.BP_DK_'+name+'_C')
                angle=math.tau*i/6
                loc=p.get_actor_location()+u.Vector(math.cos(angle)*650,math.sin(angle)*650,0)
                e=u.AIHelperLibrary.spawn_ai_from_class(world,cls,None,loc,u.Rotator(),True)
                check(e is not None,'temporary combat enemy '+str(i))
                enemies.append(e)
            for attr,value in [('DodgeChance',0),('BlockChance',0),('Shield',0),('Health',180)]:L.set_skill_test_attribute(p,attr,value)
            state['combat_damage_events']=0
            state['combat_hp']=L.read_test_attribute(p,'Health')
            state['max_attacking']=0
            stage('combat');return
        if s=='combat':
            hp=L.read_test_attribute(p,'Health')
            if hp<state['combat_hp']-.01:state['combat_damage_events']+=1
            L.set_skill_test_attribute(p,'Health',180)
            state['combat_hp']=L.read_test_attribute(p,'Health')
            active=sum(e.mesh.get_anim_instance().get_current_active_montage() is not None for e in enemies)
            state['max_attacking']=max(active,state['max_attacking'])
            if t>5 and not state.get('combat_shot'):
                shot('courtyard_group');state['combat_shot']=True
            if t<12:return
            check(state['combat_damage_events']>0,'group navigates and applies actual damage')
            check(state['max_attacking']>=2,'multiple enemies can attack in courtyard')
            check(all(e.get_controller().repath_count>0 for e in enemies),'all six enemies used navigation')
            check(L.inject_skill_test_input(p,1,True),'actual slot 2 skill input')
            state['enemy_hp_before']=[L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness') for e in enemies]
            stage('skill');return
        if s=='skill':
            L.set_skill_test_attribute(p,'Health',180)
            L.inject_skill_test_input(p,1,True)
            if t>1 and not state.get('skill_shot'):
                shot('courtyard_skill');state['skill_shot']=True
            if t<3:return
            L.inject_skill_test_input(p,1,False)
            state['enemy_hp_after']=[L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness') for e in enemies]
            check(any(b>a for b,a in zip(state['enemy_hp_before'],state['enemy_hp_after'])),'actual player skill damages group through GAS')
            for e in enemies:e.destroy_actor()
            # Overview is an explicit review camera, separate from the unchanged gameplay camera.
            transform=u.Transform(location=u.Vector(9300,1800,23500),rotation=u.Rotator(pitch=-90,yaw=0,roll=0))
            camera=u.GameplayStatics.begin_deferred_actor_spawn_from_class(world,u.CameraActor,transform,u.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN)
            camera=u.GameplayStatics.finish_spawning_actor(camera,transform)
            pc.set_view_target_with_blend(camera,0)
            stage('overview');return
        if s=='overview' and t>1:
            shot('overview');stage('finish');return
        if s=='finish' and t>1:finish()
    except Exception:
        # Avoid serializing transient engine structs on a failed click case.
        if 'click_target' in state:state['click_target']=str(state['click_target'])
        finish(traceback.format_exc())

cb=u.register_slate_post_tick_callback(tick)
