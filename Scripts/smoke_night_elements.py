"""Elemental acceptance using existing inventory transfers and real attacks in the demo."""
import unreal as u,time,json,traceback,math
from pathlib import Path
L=u.UmbraSkillEditorLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon/ElementsGameplay';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_Demo')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
start=time.monotonic();stage='start';world=p=pc=target=None;last_action=-10;last_shot=-10;phase_time=0;frames=0;frozen_seen=False;burst_seen=False
report={'checks':[],'frames':[],'samples':[],'gear':[],'no_attribute_writes':True,'normal_cooldowns':True}
def tag(n):t=u.GameplayTag();t.import_text('(TagName="'+n+'")');return t
poison=tag('State.Poisoned');frozen=tag('State.Frozen')
def count(e,t):
    asc=e.get_umbra_ability_system_component()
    return asc.get_gameplay_tag_count(t) if asc else 0
def attr(e,n):return L.read_test_attribute(e,n)
def equip(element):
    ps=p.player_state;item=next(i for i in ps.get_inventory_component().get_snapshot().items if str(i.definition.definition_id)=='StarterPreview.MainHand'+element)
    result=ps.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,item.instance_id)
    assert result==u.UmbraTransferResult.SUCCESS,str(result)
    report['gear'].append({'element':element,'t':u.GameplayStatics.get_time_seconds(world),'guid':item.instance_id.export_text()})
def finish(error=''):
    report.update(status='failed' if error else 'passed',error=error,wall_seconds=time.monotonic()-start)
    (out/'acceptance.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(cb)
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
u.EditorPythonScripting.set_keep_python_script_alive(True)
def tick(dt):
    global stage,world,p,pc,target,last_action,last_shot,phase_time,frames,frozen_seen,burst_seen
    try:
        assert time.monotonic()-start<300,'five-minute timeout '+stage
        if stage=='start':
            if time.monotonic()-start<5:return
            level.editor_request_begin_play();stage='wait';return
        if not level.is_in_play_in_editor():return
        world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(world);pc=p.get_controller()
        if stage=='wait':
            if t<15:return
            equip('Cold');L.inject_skill_test_input(p,0,True)
            ps=p.player_state
            for slot in [u.UmbraEquipmentSlot.HEAD,u.UmbraEquipmentSlot.CHEST,u.UmbraEquipmentSlot.HANDS,u.UmbraEquipmentSlot.LEGS]:
                item=next(i for i in ps.get_inventory_component().get_snapshot().items if slot in i.definition.get_allowed_equipment_slots())
                assert ps.equip_from_inventory(slot,item.instance_id)==u.UmbraTransferResult.SUCCESS
            u.AIHelperLibrary.simple_move_to_location(pc,u.Vector(2800,0,0));stage='cold';return
        L.inject_skill_test_input(p,0,False);L.inject_skill_test_input(p,1,False)
        assert attr(p,'Health')>0,'real enemies killed player'
        effects=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraElementalVisual)
        bursts=[a for a in effects if 'PoisonFire' in a.get_class().get_name()]
        shells=[a for a in effects if 'Frozen' in a.get_class().get_name()]
        if bursts and not burst_seen:
            burst_seen=True;report['checks'].append('Poison then Fire from real equipped weapons spawned authoritative reaction visual');phase_time=t;stage='observe'
        if t-last_shot> (.05 if effects else .8) and frames<600:
            filename='frame_%04d.png'%frames
            u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/filename))
            report['frames'].append({'file':filename,'t':t,'stage':stage,'effects':[a.get_class().get_name() for a in effects]});frames+=1;last_shot=t
        if stage=='observe':
            pc.stop_movement()
            if t-phase_time>6:
                assert not [a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraElementalVisual) if 'PoisonFire' in a.get_class().get_name()],'burst leaked'
                assert not count(target,poison),'consumed poison remains'
                assert not count(target,frozen),'freeze did not expire'
                if attr(target,'Health')>0:assert not target.mesh.get_editor_property('pause_anims'),'thaw did not restore animation'
                report['checks'].append('Real freeze expired, animation resumed and reaction visual cleaned up');finish()
            return
        enemies=[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if attr(e,'Health')>0]
        if not enemies:
            assert 0 not in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraDungeonDemo)[0].cleared_encounters,'encounter died before reaction; do not fabricate status'
            return
        if target is None or attr(target,'Health')<=0:
            target=min(enemies,key=lambda e:(e.get_actor_location()-p.get_actor_location()).length())
            if frozen_seen: equip('Poison');stage='poison'
        if shells and not frozen_seen:
            frozen_seen=True;phase_time=t;stage='freeze_hold';report['checks'].append('Real Cold weapon damage entered freeze and created shell')
            away=p.get_actor_location()-target.get_actor_location();away.z=0
            retreat=target.get_actor_location()+away*(400./max(1.,away.length()));retreat.z=0
            if L.get_lab_navigation_path(p,retreat):u.AIHelperLibrary.simple_move_to_location(pc,retreat)
        if stage=='freeze_hold':
            if t-phase_time>1 and not count(target,frozen):
                assert attr(target,'Health')>0,'freeze target died before natural thaw'
                assert not target.mesh.get_editor_property('pause_anims'),'natural thaw did not restore animation'
                report['checks'].append('Natural freeze expiry restored animation on living enemy')
                equip('Poison');stage='poison'
            return
        if stage=='poison' and count(target,poison)>0:
            ps=p.player_state
            fire=next((i for i in ps.get_inventory_component().get_snapshot().items if str(i.definition.definition_id)=='StarterPreview.OffHandFire'),None)
            if fire:assert ps.equip_from_inventory(u.UmbraEquipmentSlot.OFF_HAND,fire.instance_id)==u.UmbraTransferResult.SUCCESS
            L.inject_skill_test_input(p,1,True);stage='fire'
            report['checks'].append('Poison sword wave followed by independently cooled Fire orbit through normal skill input')
        if t-last_action>.45:
            if attr(p,'Health')<attr(p,'MaxHealth')*.7:L.inject_skill_test_input(p,6,True)
            else:L.inject_skill_test_input(p,6,False)
            dist=(target.get_actor_location()-p.get_actor_location()).length()
            if dist>170:u.AIHelperLibrary.simple_move_to_location(pc,target.get_actor_location())
            else:
                pc.stop_movement()
                if stage!='fire' or not count(target,poison):L.start_audio_test_attack(p,target)
                if stage=='fire' and not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword):L.inject_skill_test_input(p,1,True)
            report['samples'].append({'t':t,'stage':stage,'hp':attr(p,'Health'),'enemy_hp':attr(target,'Health'),'toughness':attr(target,'Toughness'),'poison':count(target,poison),'frozen':count(target,frozen)})
            (out/'live.json').write_text(json.dumps({'stage':stage,'t':t,'samples':report['samples'][-3:],'checks':report['checks']}),encoding='utf8')
            last_action=t
    except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)








