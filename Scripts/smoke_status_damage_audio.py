"""Short real PIE status audio audit. No screenshots or asset saves."""
import unreal as u,time,json,traceback
from pathlib import Path
small_damage='-SmallDamageSmoke' in u.SystemLibrary.get_command_line()
out=Path(u.Paths.project_saved_dir()).resolve()/('SmallDamageNumbers' if small_damage else 'StatusDamageAudio');out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
old=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
L=u.UmbraSkillEditorLibrary;began=time.monotonic();stage='start';report={'targets':[], 'labels':[]}
def finish(error=''):
    report['error']=error;(out/'pie.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',old)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,stamp,world,player,targets
    try:
        now=time.monotonic();assert now-began<150,'timeout'
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if now-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            L.prepare_skill_test(world)
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            u.SystemLibrary.execute_console_command(world,'log LogUmbra Verbose')
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            for e in enemies:
                e.set_editor_property('ai_behavior_enabled',False);e.set_actor_location(u.Vector(6000,6000,110),False,True)
            targets=[next(e for e in enemies if e.get_class().get_name()==name) for name in ['BP_KnightNormal_C','BP_SkeletonNormal_C']]
            L.set_skill_test_attribute(player,'AbilityPower',100.)
            for i,e in enumerate(targets):
                e.set_actor_location(u.Vector(i*700,0,110),False,True)
                for key,value in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(e,key,value)
                element=3 if i==0 else 7
                if small_damage:L.set_skill_test_attribute(e,'MagicResistance',400.)
                assert L.apply_status_damage_audio_test_hit(player,e,element)
                report['targets'].append(dict(name=e.get_name(),element=element,start=u.GameplayStatics.get_time_seconds(world),health_after_hit=L.read_test_attribute(e,'Health')))
            stamp=now;stage='listen';return
        if stage=='listen' and small_damage and now-stamp>1.2:
            for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraDamageNumber,False):
                if not w.is_in_viewport():continue
                text=L.find_presentation_widget(w,'DamageText')
                if text:
                    value=str(text.get_text())
                    assert value!='0','Positive DOT displayed as zero'
                    if value not in report['labels']:report['labels'].append(value)
        if stage=='listen' and now-stamp>12:
            for e,r in zip(targets,report['targets']):
                r['health_after_dot']=L.read_test_attribute(e,'Health')
                assert r['health_after_dot']<r['health_after_hit'],'No actual status damage'
            if small_damage:assert any('.' in value for value in report['labels']),report['labels']
            report['end']=u.GameplayStatics.get_time_seconds(world);finish()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
