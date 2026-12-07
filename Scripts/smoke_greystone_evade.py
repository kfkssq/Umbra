"""Rendered PIE: real starter talismans, normal-speed timing, slow-motion pose captures."""
import json,time,traceback
from pathlib import Path
import unreal as u

out=Path(u.Paths.project_saved_dir())/'GreystoneEvade/PIE';out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary;V=u.UmbraSurvivalTestLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector())
camera_name=camera.get_name()
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
legacy='-LegacyEvadeReview' in u.SystemLibrary.get_command_line()
if legacy:
    defaults=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class())
    defaults.survival_component.set_editor_properties(dict(dash_montage=u.load_asset('/Game/Skills/Survival/Animation/AM_Evade'),use_authored_dash_timing=False))
    defaults.initial_skill_slots[7].definition.set_editor_properties(dict(dash_duration=.32,dash_progress_curve=u.load_asset('/Game/Skills/Survival/C_EvadeProgress')))
started=time.monotonic();stage='warm';stamp=0;player=world=survival=definition=None
result={'checks':[],'frames':[]};cases=['legacy'] if legacy else ['ordinary','Fire','Lightning','Cold','Radiant','Poison','Shadow','slow','interrupt']
case_index=0;equipped=None;frames=[]
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(ok,label):
    assert ok,label
    result['checks'].append(label)

def finish(error=''):
    result.update(result='failed' if error else 'passed',error=error,stage=stage)
    (out/('legacy-result.json' if legacy else 'result.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf8')
    if world:u.GameplayStatics.set_global_time_dilation(world,1.)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global stage,stamp,player,world,survival,definition,case_index,equipped,frames,cam
    try:
        assert time.monotonic()-started<240,'PIE timeout'
        if stage=='warm':
            if time.monotonic()-started<8:return
            level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-started<16:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            assert player
            ps=player.player_state;survival=ps.survival_component;definition=ps.initial_skill_slots[7].definition
            check(survival.get_editor_property('use_authored_dash_timing')!=legacy,'expected playback mode')
            check(abs(definition.dash_duration-(.32 if legacy else .55))<.001,'expected movement duration')
            items=list(ps.get_inventory_component().get_snapshot().items)
            check(len(items)==42,'all 42 initial items actually granted')
            result['talismans']=[str(i.definition.display_name) for i in items if 'EvadeTalisman' in i.definition.get_name()]
            check(len(result['talismans'])==6,'six school talismans in initial bag')
            for enemy in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):enemy.destroy_actor()
            floor=L.spawn_skill_test_wall(player);floor.set_actor_scale3d(u.Vector(50,50,.1));floor.set_actor_location(u.Vector(5000,5000,-5),False,True)
            cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camera_name)
            focus=u.Vector(5250,5000,80);loc=focus+u.Vector(50,-750,480)
            cam.set_actor_location(loc,False,True);cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(loc,focus),False)
            u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0)
            u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
            stamp=u.GameplayStatics.get_time_seconds(world)-6;stage='ready';return
        now=u.GameplayStatics.get_time_seconds(world);elapsed=now-stamp;case=cases[case_index]
        if stage=='ready':
            if elapsed<5.3:return
            ps=player.player_state;eq=ps.get_equipment_component()
            if equipped:
                returned=ps.unequip_to_inventory(u.UmbraEquipmentSlot.AMULET,equipped)
                check(returned[0]==u.UmbraTransferResult.SUCCESS,'return prior talisman to bag')
                equipped=None
            if case in ['Fire','Lightning','Cold','Radiant','Poison','Shadow']:
                item=next(i for i in ps.get_inventory_component().get_snapshot().items if i.definition.get_name()=='DA_Item_EvadeTalisman'+case)
                check(ps.equip_from_inventory(u.UmbraEquipmentSlot.AMULET,item.instance_id)==u.UmbraTransferResult.SUCCESS,'equip '+case)
                equipped=item.instance_id;school=eq.read_first_accessory_school()
                check(school.has_school and school.unresolved_candidates==0 and school.element==getattr(u.UmbraWeaponDamageType,case.upper()),'resolve '+case)
            player.set_actor_location(u.Vector(5000,5000,90),False,True);player.set_actor_rotation(u.Rotator(0,0,0),False)
            u.GameplayStatics.set_global_time_dilation(world,.2 if case in ['slow','legacy'] else 1.)
            stage='settle';stamp=now;return
        if stage=='settle':
            if elapsed<.3:return
            frames=[.05,.15,.30,.50,.62,.80];result[case+'_start']=str(player.get_actor_location())
            L.inject_skill_test_input(player,7,True);stage='dash';stamp=now;return
        if stage=='dash':
            L.inject_skill_test_input(player,7,elapsed<.08)
            if case=='interrupt' and elapsed>.15 and not result.get('interrupted'):
                L.interrupt_skill_test(player,False);result['interrupted']=player.get_actor_location().x
            if frames and elapsed>=frames[0]:
                target=frames.pop(0);mesh=player.get_editor_property('mesh');anim=mesh.get_anim_instance()
                active=[c.get_asset().get_name() for c in player.get_components_by_class(u.NiagaraComponent) if c.get_asset() and c.is_active()]
                frame=dict(case=case,time=elapsed,x=player.get_actor_location().x,y=player.get_actor_location().y,montage=V.read_evade_montage_weight(player,survival.get_editor_property('dash_montage'))>.001,niagara=active,
                    left_foot=str(mesh.get_socket_location('foot_l')),right_foot=str(mesh.get_socket_location('foot_r')))
                result['frames'].append(frame)
                if case in ['ordinary','Fire','slow','legacy']:
                    check(V.capture_survival_viewport(player,str(out/(case+'-'+str(round(target*1000))+'.png'))),'capture '+case+' '+str(target))
            if elapsed<1:return
            selected=[f for f in result['frames'] if f['case']==case]
            if case=='interrupt':
                check(abs(player.get_actor_location().x-result['interrupted'])<5,'interruption stops displacement')
                check(not selected[-1]['montage'],'interruption clears montage')
            else:
                p=player.get_actor_location()
                check(abs(((p.x-5000)**2+(p.y-5000)**2)**.5-500)<5,case+' travels five metres')
                check(any(f['montage'] for f in selected),case+' montage actually plays')
                check(not selected[-1]['montage'],case+' montage completes')
                check(any('NS_Dash_Fire' in f['niagara'] for f in selected)==(case=='Fire'),case+' correct fire selection')
                if case not in ['legacy']:
                    check(selected[3]['montage'],case+' pose retained through late travel')
                    check(selected[4]['montage'],case+' recovery continues after movement')
            u.GameplayStatics.set_global_time_dilation(world,1.)
            case_index+=1
            if case_index==len(cases):finish();return
            stage='ready';stamp=now
    except Exception:finish(traceback.format_exc())

handle=u.register_slate_post_tick_callback(tick)
