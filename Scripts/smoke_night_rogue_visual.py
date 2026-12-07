"""Real Rogue encounter, continuous frames and measured mesh-tip direction; no combat overrides."""
import unreal as u,time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
rain_probe='-RainProbe' in u.SystemLibrary.get_command_line()
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'/('RogueRainVisual' if rain_probe else 'RogueVisual');out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Rogue')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();stage='start';world=p=pc=None;began=0;last_action=-10;last_frame=-10;frames=0;slot=0
report={'frames':[],'arrows':[],'attacks':[],'audio_audition':False,'direct_attribute_writes':False}
def finish(error=''):
    report.update(status='failed' if error else 'passed',error=error)
    (out/'acceptance.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def tick(dt):
    global stage,world,p,pc,began,last_action,last_frame,frames,slot
    try:
        assert time.monotonic()-start<180,'timeout'
        if stage=='start':
            if time.monotonic()-start<5:return
            level.editor_request_begin_play();stage='wait';return
        if not level.is_in_play_in_editor():return
        world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(world);pc=p.get_controller()
        if stage=='wait':
            if t<15:return
            ps=p.player_state;items=list(ps.get_inventory_component().get_snapshot().items)
            bow=next(i for i in items if str(i.definition.definition_id)=='Rogue.StarterBow')
            assert ps.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,bow.instance_id)==u.UmbraTransferResult.SUCCESS
            for s in [u.UmbraEquipmentSlot.HEAD,u.UmbraEquipmentSlot.CHEST,u.UmbraEquipmentSlot.HANDS,u.UmbraEquipmentSlot.LEGS]:
                item=next(i for i in items if s in i.definition.get_allowed_equipment_slots())
                assert ps.equip_from_inventory(s,item.instance_id)==u.UmbraTransferResult.SUCCESS
            assert L.inject_lab_ground_click(p,u.Vector(600,0,0),True)
            stage='walk';return
        if stage=='walk':
            L.inject_lab_ground_click(p,u.Vector(600,0,0),False)
            assert t<45,'nearby ground-click path stalled'
            if (p.get_actor_location()-u.Vector(600,0,90)).length()>160:return
            u.AIHelperLibrary.simple_move_to_location(pc,u.Vector(2300,0,0));stage='approach';return
        if stage=='approach':
            assert t<60,'navigation to first encounter stalled'
            if (p.get_actor_location()-u.Vector(2300,0,90)).length()>160:return
            pc.stop_movement();began=t;stage='fight'
        assert L.read_test_attribute(p,'Health')>0,'player died'
        if t-last_frame>.05 and frames<600:
            name='frame_%04d.png'%frames
            u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/name))
            report['frames'].append({'file':name,'t':t});last_frame=t;frames+=1
        for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrow):
            for mesh in a.get_components_by_class(u.StaticMeshComponent):
                if not mesh.is_visible() or not mesh.get_editor_property('static_mesh'):continue
                up=mesh.get_up_vector();tip=u.Vector(-up.x,-up.y,-up.z)
                rain=mesh.get_name()!='ArrowMesh'
                forward=u.Vector(0,0,-1) if rain else a.get_actor_forward_vector()
                report['arrows'].append({'t':t,'actor':a.get_name(),'component':mesh.get_name(),'rain':rain,'tip_forward_dot':tip.x*forward.x+tip.y*forward.y+tip.z*forward.z})
        enemies=[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if L.read_test_attribute(e,'Health')>0]
        if enemies and t-last_action>1.2:
            target=min(enemies,key=lambda e:(e.get_actor_location()-p.get_actor_location()).length())
            if (target.get_actor_location()-p.get_actor_location()).length()<250:
                away=p.get_actor_location()-target.get_actor_location();away.z=0
                retreat=p.get_actor_location()+away*(350/max(1,away.length()));retreat.z=0
                if L.get_lab_navigation_path(p,retreat):u.AIHelperLibrary.simple_move_to_location(pc,retreat)
            else:
                pc.stop_movement();accepted=L.activate_sparrow_test_skill(p,2 if rain_probe else slot%3,target.get_actor_location()-u.Vector(0,0,90));slot+=1
                if not accepted and not rain_probe:accepted=L.start_audio_test_attack(p,target)
                report['attacks'].append({'t':t,'accepted':accepted,'enemy_hp':L.read_test_attribute(target,'Health')})
            last_action=t
        if t-began>(8 if rain_probe else 30):
            assert report['arrows'],'no real arrow observed'
            assert any(a['rain']==rain_probe for a in report['arrows']),'requested arrow form was not observed'
            assert all(a['tip_forward_dot']>.98 for a in report['arrows']),'mesh tip points away from flight'
            report['checks']=['normal nearby ground click followed by navigation entered encounter','all observed mesh tips align to flight; required form='+('rain downward' if rain_probe else 'straight arrows'),'continuous 20fps target capture; inspect actual timestamps']
            finish()
    except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)





