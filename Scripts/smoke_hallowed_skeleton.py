"""Rendered traversal, edge-camera probes and temporary combat fixtures. No asset saves."""
import unreal as u,json,sys,time,math,traceback
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir()).resolve()/'Scripts'))
from hallowed_skeleton_layout import *
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedSkeleton'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
L=u.UmbraSkillEditorLibrary
assert level.load_level(MAP)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'route':[],'camera':[],'combat':[]}
world=p=pc=aim=None;enemies=[];state='warm';began=stamp=time.monotonic();busy=False;index=0;probe=0;combat=0
probes=[(n,x+ox,y+oy) for n,x,y,sx,sy in ROOMS for ox,oy in [(-sx/2+220,0),(sx/2-220,0),(0,-sy/2+220),(0,sy/2-220)]]
arenas=[('GuardHall',5600,0),('RitualHall',10000,4000),('BossCourt',17400,4200)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,n):
    assert v,n
    if n not in report['checks']:report['checks'].append(n)
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic()
    (out/'live.json').write_text(json.dumps(dict(stage=s,route=index,camera_probe=probe,combat=combat)),encoding='utf8')
def shot(n):check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/(n+'.png'))),'viewport '+n)
def camera(n):
    origin=p.get_component_by_class(u.CameraComponent).get_world_location();hits=[]
    for z in [25,70]:
        h=u.SystemLibrary.line_trace_single(world,origin,p.get_actor_location()+u.Vector(0,0,z),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[p]+enemies,u.DrawDebugTrace.NONE,True)
        hits.append(str(h.to_tuple()) if h else '')
    report['camera'].append(dict(name=n,location=str(p.get_actor_location()),hits=hits))
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error,stage=state,elapsed=time.monotonic()-began)
    (out/'pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def total(e):return L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness')
def tick(dt):
    global world,p,pc,aim,enemies,index,probe,combat,busy
    if busy:return
    busy=True
    try:
        assert time.monotonic()-began<1000,'overall timeout'
        t=time.monotonic()-stamp
        if state=='warm':
            if t<18:return
            u.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out/'overview.png'))
            stage('overview');return
        if state=='overview':
            if t<3:return
            level.editor_request_begin_play();stage('wait');return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p or t<20:return
            pc=p.get_controller();pc.stop_movement()
            check('BP_UmbraPlayerCharacter' in p.get_class().get_name(),'production player')
            check(len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraARPGEnemyCharacter))==0,'no authored encounters in skeleton')
            report['camera_config']=dict(arm=p.get_component_by_class(u.SpringArmComponent).target_arm_length,fov=p.get_component_by_class(u.CameraComponent).field_of_view)
            for n,x,y,sx,sy in ROOMS:
                dest=u.Vector(x if x else 200,y,0)
                check(bool(L.get_lab_navigation_path(p,dest)),'connected room '+n)
            shot('entrance');camera('entrance');stage('walk_start');return
        if state=='walk_start':
            dest=u.Vector(*ROUTE[index],0);path=L.get_lab_navigation_path(p,dest)
            report['route'].append(dict(target=ROUTE[index],path_points=len(path)))
            check(bool(path),'route path '+str(index))
            u.AIHelperLibrary.simple_move_to_location(pc,dest);stage('walk');return
        if state=='walk':
            pos=p.get_actor_location();d=math.hypot(pos.x-ROUTE[index][0],pos.y-ROUTE[index][1])
            assert 40<pos.z<220,'floor height '+str(pos)
            if d>95:
                assert t<45,'stalled route '+str(index)+' '+str(pos)
                return
            pc.stop_movement();report['route'][-1].update(seconds=t,remaining_cm=d)
            stage('settle');return
        if state=='settle':
            if t<.7:return
            camera('route_'+str(index))
            if index in [1,2,3,6,7,8,12,13,14,17]:shot('route_%02d'%index)
            index+=1;stage('walk_start' if index<len(ROUTE) else 'probe_place');return
        if state=='probe_place':
            n,x,y=probes[probe]
            p.set_actor_location(u.Vector(x,y,96),False,True);stage('probe');return
        if state=='probe':
            if t<.8:return
            n,x,y=probes[probe];camera(n+'_edge_'+str(probe))
            check(p.get_actor_location().z>50,'edge retains floor '+str(probe))
            if any(report['camera'][-1]['hits']):shot('blocked_'+str(probe))
            probe+=1;stage('probe_place' if probe<len(probes) else 'combat_place');return
        if state=='combat_place':
            n,x,y=arenas[combat];p.set_actor_location(u.Vector(x,y,96),False,True)
            for attr,value in [('Health',180),('Shield',0),('DodgeChance',0),('BlockChance',0)]:L.set_skill_test_attribute(p,attr,value)
            stage('combat_spawn');return
        if state=='combat_spawn':
            if t<.8:return
            n,x,y=arenas[combat];enemies=[]
            for i in range(6):
                kind='Elite' if i==5 else 'Soldier' if i%2==0 else 'Raider'
                cls=u.load_class(None,'/Game/Enemies/DarkKnight/BP_DK_'+kind+'.BP_DK_'+kind+'_C')
                angle=math.tau*i/6
                e=u.AIHelperLibrary.spawn_ai_from_class(world,cls,None,u.Vector(x+math.cos(angle)*650,y+math.sin(angle)*650,100),u.Rotator(),True)
                check(e is not None,'spawn fixture '+n+str(i));enemies.append(e)
            report['combat'].append(dict(arena=n,damage_events=0,max_attacking=0))
            stage('combat');return
        if state=='combat':
            c=report['combat'][-1]
            if L.read_test_attribute(p,'Health')<179:c['damage_events']+=1
            L.set_skill_test_attribute(p,'Health',180)
            c['max_attacking']=max(c['max_attacking'],sum(e.mesh.get_anim_instance().get_current_active_montage() is not None for e in enemies))
            if t<12:return
            c['repaths']=[e.get_controller().repath_count for e in enemies]
            check(c['damage_events']>0,'actual enemy damage '+c['arena'])
            check(c['max_attacking']>=2,'simultaneous attackers '+c['arena'])
            check(all(v>0 for v in c['repaths']),'six enemies navigate '+c['arena'])
            c['before']=[total(e) for e in enemies];stage('aoe');return
        if state=='aoe':
            L.set_skill_test_attribute(p,'Health',180);L.inject_skill_test_input(p,1,True)
            if t>1 and not report['combat'][-1].get('shot'):shot('combat_'+arenas[combat][0]);report['combat'][-1]['shot']=True
            if t<3:return
            L.inject_skill_test_input(p,1,False)
            c=report['combat'][-1];c['after']=[total(e) for e in enemies]
            check(any(b>a for b,a in zip(c['before'],c['after'])),'GAS AoE damage '+c['arena'])
            L.interrupt_skill_test(p,False)
            for e in enemies:e.destroy_actor()
            enemies=[];combat+=1
            stage('combat_place' if combat<len(arenas) else 'dash_ready');return
        if state=='dash_ready':
            if t<1:return
            p.set_actor_location(u.Vector(17400,4200,96),False,True);p.set_actor_rotation(u.Rotator(yaw=0),True)
            stage('dash_press');return
        if state=='dash_press':
            if t<1:return
            report['dash_start']=[p.get_actor_location().x,p.get_actor_location().y]
            check(L.inject_skill_test_input(p,7,True),'dash input');stage('dash');return
        if state=='dash':
            L.inject_skill_test_input(p,7,t<.12)
            if t<.7:return
            pos=p.get_actor_location();start=report['dash_start'];d=math.hypot(pos.x-start[0],pos.y-start[1]);report['dash_distance']=d
            check(400<d<520,'Boss arena full dash clearance');shot('boss_dash');stage('leap_press');return
        if state=='leap_press':
            if t<1:return
            aim=pc.get_component_by_class(u.UmbraSkillTargetingComponent)
            check(L.inject_skill_test_input(p,2,True),'leap input');stage('leap_aim');return
        if state=='leap_aim':
            if t<.35:return
            check(aim.is_targeting(),'leap targeting active')
            L.inject_lab_ground_click(p,u.Vector(17400,4600,0),False);stage('leap_confirm');return
        if state=='leap_confirm':
            L.inject_lab_ground_click(p,u.Vector(17400,4600,0),False)
            if t<.4:return
            check(aim.update_target_location(u.Vector(17400,4600,0)),'Boss arena leap landing valid')
            report['leap_start']=str(p.get_actor_location());report['leap_apex']=0
            key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(p,key,True);L.inject_target_pointer(p,key,False)
            stage('leap');return
        if state=='leap':
            report['leap_apex']=max(report['leap_apex'],p.get_actor_location().z)
            if t<3:return
            pos=p.get_actor_location();report['leap_end']=str(pos)
            check(report['leap_apex']>140 and math.hypot(pos.x-17400,pos.y-4600)<150,'Boss arena leap takes off and lands')
            shot('boss_landing');stage('finish');return
        if state=='finish' and t>2:
            check(not any(any(s['hits']) for s in report['camera']),'all route and edge camera rays clear')
            finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
