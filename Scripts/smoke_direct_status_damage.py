"""Actual ranged skill input -> direct fire -> three status ticks, without screenshots or saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ElementalStatusRevision';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
began=time.monotonic();state='start';report={'losses':[]};player=world=None
def key(name,down):
    k=u.Key();k.import_text(name);L.inject_target_pointer(player,k,down)
def finish(error=''):
    global closing,closecb
    report.update(result='failed' if error else 'passed',error=error)
    (out/'direct_skill_pie.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if player:key('LeftMouseButton',False)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);closing=time.monotonic();closecb=u.register_slate_post_tick_callback(close)
def close(dt):
    if level.is_in_play_in_editor() or time.monotonic()-closing<3:return
    u.unregister_slate_post_tick_callback(closecb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global state,world,player,target,stamp,last,hit_time
    try:
        assert time.monotonic()-began<120,'timeout '+state
        if state=='start':level.editor_request_begin_play();state='wait';return
        if state=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            # Keep the actual projectile path clear of the prototype's service
            # props (the origin currently contains an interactive anvil).
            player.set_actor_location(u.Vector(3000,3000,100),False,True)
            target=L.prepare_skill_test(world)
            target.set_actor_location(player.get_actor_location()+u.Vector(450,0,0),False,True)
            # prepare_skill_test already sets MaxHealth; the bounded attribute
            # helper intentionally does not expose all attributes for writing.
            for name,value in [('Health',10000.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('Armor',0.),('MagicResistance',0.),('DodgeChance',0.),('BlockChance',0.)]:assert L.set_skill_test_attribute(target,name,value),name
            assert L.read_test_attribute(target,'FireResistance')==0
            assert L.configure_periodic_enchantment_test(player,0)
            definition=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
            formulas=definition.get_editor_property('enchantment_damage')
            fire=formulas[u.UmbraWeaponDamageType.FIRE]
            fire.set_editor_property('delivery',u.UmbraEnchantmentDelivery.DIRECT)
            formulas[u.UmbraWeaponDamageType.FIRE]=fire;definition.set_editor_property('enchantment_damage',formulas)
            # ConfigurePeriodicEnchantmentTest returns true only after checking
            # DerivedStats.AbilityPower == 100; ReadTestAttribute has no AP accessor.
            report['ap_verified_by_fixture']=100.
            L.inject_skill_test_input(player,0)
            stamp=time.monotonic();state='click';last=10000.;return
        if state=='click' and time.monotonic()-stamp>.5:
            assert L.inject_lab_ground_click(player,target.get_actor_location(),False)
            key('LeftMouseButton',True);stamp=time.monotonic();state='hit';return
        if state=='hit':
            if time.monotonic()-stamp>.1:key('LeftMouseButton',False)
            health=L.read_test_attribute(target,'Health')
            if health>=last:return
            report['losses'].append(round(last-health,3));last=health
            L.inject_skill_test_input(player,0) # stop automatic repeats after the first settled projectile
            hit_time=u.GameplayStatics.get_time_seconds(world);state='ticks';return
        if state=='ticks':
            health=L.read_test_attribute(target,'Health')
            if health<last:report['losses'].append(round(last-health,3));last=health
            if u.GameplayStatics.get_time_seconds(world)-hit_time<4:return
            assert len(report['losses'])==4,report['losses']
            assert all(abs(a-b)<.05 for a,b in zip(report['losses'],[101.,20.,20.,20.])),report['losses']
            finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
