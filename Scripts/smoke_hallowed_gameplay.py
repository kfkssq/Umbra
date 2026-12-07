"""Rendered PIE acceptance: real movement and existing GAS combat in the copied scene."""
import unreal as u
import json,time,math,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'HallowedGameplay'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
L=u.UmbraSkillEditorLibrary
assert level.load_level('/Game/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'route':[],'camera':[]}
state='start';began=time.monotonic();stamp=began;busy=False
world=p=pc=aim=None;enemies=[];index=0
route=[(1300,0,0),(800,0,0),(250,0,0),(-200,0,0),(-650,0,15),(-1000,0,15),(-1600,0,15),(-2200,0,15),(-2800,0,15),(-2000,140,15),(-1400,-140,15)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,n):
    assert v,n
    report['checks'].append(n)
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic()
    (out/'live.json').write_text(json.dumps({'state':s,'route_index':index}),encoding='utf8')
def shot(n):
    assert u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/(n+'.png'))),'game viewport capture'
def finish(error=''):
    report.update(result='failed' if error else 'passed',error=error,stage=state,elapsed=time.monotonic()-began)
    (out/'pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def camera(name):
    origin=p.get_component_by_class(u.CameraComponent).get_world_location()
    hits=[]
    for z in (25,70):
        h=u.SystemLibrary.line_trace_single(world,origin,p.get_actor_location()+u.Vector(0,0,z),u.TraceTypeQuery.TRACE_TYPE_QUERY1,False,[p]+enemies,u.DrawDebugTrace.NONE,True)
        hits.append(str(h.to_tuple()) if h else '')
    report['camera'].append({'name':name,'position':str(p.get_actor_location()),'hits':hits})
def tick(dt):
    global world,p,pc,aim,enemies,index,busy
    if busy:return
    busy=True
    try:
        assert time.monotonic()-began<600,'overall timeout'
        t=time.monotonic()-stamp
        if state=='start':
            if t<8:return
            level.editor_request_begin_play();stage('wait');return
        if state=='wait':
            world=editor.get_game_world()
            if not world:return
            p=u.GameplayStatics.get_player_character(world,0)
            if not p:return
            enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraARPGEnemyCharacter))
            for e in enemies:
                e.set_editor_property('ai_behavior_enabled',False)
                # Isolate static layout traversal; restore enemy collision for combat below.
                e.set_actor_enable_collision(False)
                e.character_movement.set_movement_mode(u.MovementMode.MOVE_NONE)
                if e.get_controller():e.get_controller().stop_movement()
            if t<18:return
            pc=p.get_controller()
            check('BP_UmbraPlayerCharacter' in p.get_class().get_name(),'production player')
            check(len(enemies)==4,'four authored knights')
            report['camera_config']={'arm_cm':p.get_component_by_class(u.SpringArmComponent).target_arm_length,'fov':p.get_component_by_class(u.CameraComponent).field_of_view}
            report['nav']=[{'radius':a.get_editor_property('agent_radius'),'height':a.get_editor_property('agent_height')} for a in u.GameplayStatics.get_all_actors_of_class(world,u.RecastNavMesh)]
            camera('spawn');shot('01_spawn');stage('corridor_click_start');return
        if state=='corridor_click_start':
            check(L.inject_lab_ground_click(p,u.Vector(1300,0,0),True),'real corridor ground click pressed')
            stage('corridor_click');return
        if state=='corridor_click':
            L.inject_lab_ground_click(p,u.Vector(1300,0,0),False)
            if math.hypot(p.get_actor_location().x-1300,p.get_actor_location().y)>90:
                assert t<8,'ground click failed to move player'
                return
            pc.stop_movement();check(True,'real ground click reaches corridor target')
            for e in enemies:e.set_actor_enable_collision(True)
            aim=pc.get_component_by_class(u.UmbraSkillTargetingComponent)
            report['wave_before']=[L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness') for e in enemies]
            check(L.inject_skill_test_input(p,0,True),'corridor slot 1 input')
            stage('wave_aim');return
        if state=='wave_aim':
            L.inject_skill_test_input(p,0,False)
            if t<.3:return
            check(aim.is_wave_attack_mode(),'slot 1 enables production wave attack mode')
            target=min(enemies,key=lambda e:(e.get_actor_location()-p.get_actor_location()).length())
            L.inject_lab_ground_click(p,target.get_actor_location(),False)
            stage('wave_confirm');return
        if state=='wave_confirm':
            target=min(enemies,key=lambda e:(e.get_actor_location()-p.get_actor_location()).length())
            L.inject_lab_ground_click(p,target.get_actor_location(),False)
            if t<.4:return
            shot('04_corridor_preview')
            key=u.Key();key.import_text('LeftMouseButton')
            check(L.inject_target_pointer(p,key,True),'confirm sword wave')
            stage('wave_flight');return
        if state=='wave_flight':
            if t>.12:
                key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(p,key,False)
            if t>.15 and not report.get('wave_shot'):shot('05_corridor_wave');report['wave_shot']=True
            if t<2:return
            report['wave_after']=[L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness') for e in enemies]
            check(any(b>a for b,a in zip(report['wave_before'],report['wave_after'])),'corridor sword wave settles damage')
            L.interrupt_skill_test(p,False)
            L.inject_skill_test_input(p,0,True)
            L.inject_movement_test_input(p,u.Vector2D(0,1))
            for e in enemies:e.set_actor_enable_collision(False)
            stage('walk_start');return
        if state=='walk_start':
            L.inject_movement_test_input(p,u.Vector2D(0,0))
            dest=u.Vector(*route[index])
            path=L.get_lab_navigation_path(p,dest)
            report['route'].append({'target':route[index],'path':[[v.x,v.y,v.z] for v in path]})
            check(bool(path),'complete path '+str(index))
            u.AIHelperLibrary.simple_move_to_location(pc,dest)
            stage('walking');return
        if state=='walking':
            pos=p.get_actor_location();dest=route[index]
            distance=math.hypot(pos.x-dest[0],pos.y-dest[1])
            assert pos.z>-100,'fell below floor'
            if distance>90:
                assert t<18,'route stalled '+str(index)+' '+str(pos)
                return
            pc.stop_movement();report['route'][-1].update(seconds=t,remaining_cm=distance)
            stage('settle');return
        if state=='settle':
            if t<.7:return
            camera('route'+str(index))
            if index in [1,4,6,8,10]:shot('route_%02d'%index)
            index+=1
            stage('walk_start' if index<len(route) else 'combat_start');return
        if state=='combat_start':
            for e in enemies:
                e.set_actor_enable_collision(True)
                e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
                e.set_editor_property('ai_behavior_enabled',True)
            for attr,value in [('Health',180),('Shield',0),('DodgeChance',0),('BlockChance',0)]:L.set_skill_test_attribute(p,attr,value)
            report.update(damage_events=0,max_attacking=0)
            stage('combat');return
        if state=='combat':
            if L.read_test_attribute(p,'Health')<179:report['damage_events']+=1
            L.set_skill_test_attribute(p,'Health',180)
            report['max_attacking']=max(report['max_attacking'],sum(e.mesh.get_anim_instance().get_current_active_montage() is not None for e in enemies))
            if t<12:return
            shot('02_room_combat')
            report['repaths']=[e.get_controller().repath_count for e in enemies]
            check(report['damage_events']>0,'authored enemies navigate and damage player')
            report['before']=[L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness') for e in enemies]
            stage('skill');return
        if state=='skill':
            L.set_skill_test_attribute(p,'Health',180)
            check(L.inject_skill_test_input(p,1,True),'slot 2 input') if t<.1 else L.inject_skill_test_input(p,1,True)
            if t>1 and not report.get('skill_shot'):shot('03_room_skill');report['skill_shot']=True
            if t<3:return
            L.inject_skill_test_input(p,1,False)
            report['after']=[L.read_test_attribute(e,'Health')+L.read_test_attribute(e,'Toughness') for e in enemies]
            check(any(b>a for b,a in zip(report['before'],report['after'])),'room AoE causes settled GAS damage')
            stage('finish');return
        if state=='finish' and t>2:
            check(not any(any(r['hits']) for r in report['camera']),'camera torso and head clear along route')
            finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
cb=u.register_slate_post_tick_callback(tick)
