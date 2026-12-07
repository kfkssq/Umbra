"""Continuous PIE recording. Enhanced Input injection, NOT physical keyboard/mouse.
Fixtures: transient actor placements, attack speed and resource initial values; no saved assets,
no invulnerability/cooldown overrides. Optional COST fixtures alter DA costs only in this process.
"""
import unreal as u
import os,json,time,traceback,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'RogueMobile'/os.environ.get('UMBRA_MOBILE_TAKE','Take01');out.mkdir(exist_ok=False)
L=u.UmbraSkillEditorLibrary;S=u.UmbraSurvivalTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
settings=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
cases=[('travel_taps_move',-1,1),('rapid_taps_move',0,1),('penetrate_move',1,1),('rapid_fast_move',0,4)]
r={'input':'Enhanced Input actions injected into PIE; physical input isolated','audio':False,'cases':[],'frames':[],'fixture':'speed 1/2/10, resource 100, actor placement; formal cost unchanged','errors':[]}
p=pc=world=target=other=wall=None;state='boot';started=time.monotonic();stamp=0.;idx=0;last_frame=-1.;busy=False;case=None;click_release=None
definitions=[u.load_asset('/Game/Skills/Rogue/DA_'+s) for s in ['RapidFire','PenetratingShot']]
costs=[d.resource_cost for d in definitions]
level.editor_request_begin_play()
def vec(v):return [v.x,v.y,v.z]
def click(pos):
    global click_release
    assert L.inject_lab_ground_click(p,pos,True),'project click'
    click_release=pos
def finish(error=''):
    global state,stamp
    if error:r['errors'].append(error)
    for d,cost in zip(definitions,costs):d.set_editor_property('resource_cost',cost)
    (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if p:L.inject_movement_test_input(p,u.Vector2D());L.rogue_core_test_input(p,-1);L.set_lab_hardware_input_enabled(p,True)
    level.editor_request_end_play();state='exit';stamp=time.monotonic()
def tick(dt):
    global p,pc,world,target,other,state,stamp,idx,last_frame,busy,case,click_release,wall
    if busy:return
    busy=True
    try:
        if state=='exit':
            if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*settings);u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
        assert time.monotonic()-started<300,'wall timeout '+state
        if not level.is_in_play_in_editor():return
        world=ed.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(world)
        if state=='boot':
            if time.monotonic()-started<14:return
            pc=p.get_controller();L.set_lab_hardware_input_enabled(p,False)
            if pc.is_character_menu_open():pc.toggle_character_menu()
            r['origin']=vec(p.get_actor_location());state='setup'
        if click_release is not None:
            L.inject_lab_ground_click(p,click_release,False);click_release=None
        if state=='setup':
            if idx>=len(cases):finish();return
            name,slot,speed=cases[idx]
            L.interrupt_skill_test(p,False);L.rogue_core_test_input(p,-1);L.inject_movement_test_input(p,u.Vector2D())
            p.set_actor_location(u.Vector(*r['origin']),False,True)
            enemies=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter))
            enemies.sort(key=lambda a:L.read_test_attribute(a,'Health'),reverse=True);target,other=enemies[:2]
            for i,a in enumerate(enemies):a.set_actor_location(p.get_actor_location()+u.Vector(0 if i==0 else 230 if i==1 else 4000+i*200,650 if i<2 else 0,0),False,True)
            assert L.set_skill_test_attribute(p,'AttackSpeed',speed)
            for d,cost in zip(definitions,costs):d.set_editor_property('resource_cost',25. if name.startswith('cost_') else cost)
            assert L.set_skill_test_attribute(p,'Resource',25. if name=='cost_last' else 0. if name=='cost_empty' else 100.)
            progress=p.player_state.get_progression_component()
            for sid in ['RapidFire','PenetratingShot']:progress.reset_skill_branches(sid)
            if name=='accelerated':
                progress.upgrade_branch('RapidFire',5);assert progress.get_skill_branches('RapidFire').mutation==5
            if wall:wall.destroy_actor();wall=None
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS '+('15' if name=='lowfps' else '30'))
            case={'name':name,'slot':slot,'speed':speed,'start':t,'target':target.get_name(),'other':other.get_name(),'samples':[],'events':[]};r['cases'].append(case)
            state='ready';stamp=t
        if state=='ready' and t-stamp>.7:
            # Mode selection uses the existing handler; target/move actions below use Enhanced Input.
            assert L.rogue_core_test_input(p,case['slot'])
            if case['slot']>=0:click(target.get_actor_location())
            case['events'].append(['attack_click',t,target.get_name()]);case['cast']=t;state='run'
        if state=='run':
            e=t-case['cast'];name=case['name']
            if name.endswith('_move') or name in ['speed2','speed10','penetrate_speed10','lowfps']:
                axis=u.Vector2D(1,0) if .7<e<1.5 else u.Vector2D(0,-1) if 1.5<=e<2.3 else u.Vector2D(-1,0) if 2.3<=e<3.1 else u.Vector2D()
                if 'taps' in name:axis=u.Vector2D(0,-1) if .7<e<.9 or 1.4<e<1.55 or 2.2<e<2.55 else u.Vector2D()
                case['input_active']=abs(axis.x)+abs(axis.y)>0
                L.inject_movement_test_input(p,axis)
            if name=='moving_target':target.set_actor_location(u.Vector(r['origin'][0]+math.sin(e*2)*160,r['origin'][1]+650,r['origin'][2]),False,True)
            if name=='out_of_range' and e>.6 and not case.get('out'):
                target.set_actor_location(p.get_actor_location()+u.Vector(0,2500,0),False,True);case['out']=t;case['events'].append(['out_of_range',t])
            if name=='out_of_range' and e>2.2 and not case.get('back'):
                target.set_actor_location(p.get_actor_location()+u.Vector(0,650,0),False,True);case['back']=t;case['events'].append(['back_in_range',t])
            if name=='thin_wall' and e>.4 and not case.get('wall'):
                wall=L.spawn_skill_test_wall(p);assert wall
                wall.set_actor_location(p.get_actor_location()+u.Vector(0,350,0),False,True)
                wall.set_actor_scale3d(u.Vector(4,.02,3))
                case['wall']=t;case['events'].append(['thin_wall_added',t,wall.get_name()])
            if name=='mode_switch' and e>.6 and not case.get('mode'):
                L.rogue_core_test_input(p,1);case['mode']=t;case['events'].append(['mode_key2',t])
            if name=='mode_switch' and e>2.3 and not case.get('new_click'):
                click(target.get_actor_location());case['new_click']=t;case['events'].append(['new_mode_attack_click',t])
            if name=='target_death' and e>.6 and not case.get('killed'):
                L.apply_skill_audio_test_damage(target,100000.);case['killed']=t;case['events'].append(['settled_damage_fixture',t,L.read_test_attribute(target,'Health')])
            if name=='thermal_stun' and e>.6 and not case.get('stun'):
                results=[L.apply_elemental_status_test_hit(other,p,1.,3),L.apply_elemental_status_test_hit(other,p,1.,5)]
                case['stun']=t;case['events'].append(['real_fire_cold_reaction',t,results])
            if name in ['cost_cancel_before','cost_cancel_after'] and e>(.06 if name=='cost_cancel_before' else .48) and not case.get('cancelled'):
                click(p.get_actor_location()+u.Vector(80,0,-90));case['cancelled']=t;case['events'].append(['ground_click',t])
            if name=='same_target' and .4<e<3. and t-case.get('spam',0)>.25:
                click(target.get_actor_location());case['spam']=t;case['events'].append(['same_click',t])
            if name=='switch_target' and e>.65 and not case.get('switched'):
                click(other.get_actor_location());case['switched']=t;case['events'].append(['switch_click',t,other.get_name()])
            if name=='ground_cancel' and e>.6 and not case.get('cancelled'):
                click(p.get_actor_location()+u.Vector(80,0,-90));case['cancelled']=t;case['events'].append(['ground_click',t])
            if e>4.8:
                click(p.get_actor_location()+u.Vector(80,0,-90));case['events'].append(['end_ground_click',t]);state='settle';stamp=t
        if state in ['ready','run','settle']:
            anim=p.mesh.get_anim_instance();montage=anim.get_current_active_montage()
            sample={'t':t,'position':vec(p.get_actor_location()),'velocity':vec(p.get_velocity()),'resource':L.read_test_attribute(p,'Resource'),'montage':montage.get_name() if montage else '',
                'weight':S.read_evade_montage_weight(p,montage) if montage else 0,'source':anim.montage_get_position(montage) if montage else 0,
                'ground':u.UmbraSparrowBaselineLibrary.read_ground_playback(anim),'muzzle':vec(p.mesh.get_socket_location('BowEmitterSocket')),'health':L.read_test_attribute(p,'Health'),'target_health':L.read_test_attribute(target,'Health') if target else -1}
            case['samples'].append(sample)
            sample['pose_flow']=u.UmbraSparrowBaselineLibrary.read_mobile_pose_flow(anim)
            sample['left_foot_component']=vec(p.mesh.get_socket_transform('foot_l',u.RelativeTransformSpace.RTS_COMPONENT).translation)
            sample['right_foot_component']=vec(p.mesh.get_socket_transform('foot_r',u.RelativeTransformSpace.RTS_COMPONENT).translation)
            sample['input_active']=case.get('input_active',False)
            sample['yaw']=p.get_actor_rotation().yaw
            sample['core_rate']=float(anim.get_editor_property('CoreBowRate'))
            sample['travel_rate']=float(anim.get_editor_property('TravelRunPlayRate'))
            sample['core_bow_layer']=bool(anim.get_editor_property('CoreBowLayer'))
            sample['movement_direction']=float(anim.get_editor_property('CoreBowDirection'))
            sample['left_foot']=vec(p.mesh.get_socket_location('foot_l'));sample['right_foot']=vec(p.mesh.get_socket_location('foot_r'))
            if t-last_frame>.09:
                file='frame_%05d.png'%len(r['frames']);ok=S.capture_survival_viewport(p,str(out/file));r['frames'].append({'file':file,'t':t,'case':case['name'],'ok':bool(ok)});last_frame=t
        if state=='settle' and t-stamp>1.:
            case['arrows_after']=len([a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrow) if a.get_owner()==p]);idx+=1;state='setup'
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)


