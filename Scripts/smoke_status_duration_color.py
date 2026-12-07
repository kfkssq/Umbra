"""Verify saved status durations through GAS and live detail-panel material colors; no captures."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'StatusDurationColor'
out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
L=u.UmbraSkillEditorLibrary;began=time.monotonic();stage='start';checks=[];cases=[]
def finish(err=''):
 (out/'smoke.json').write_text(json.dumps(dict(result='failed' if err else 'passed',error=err,checks=checks),indent=2),encoding='utf-8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global stage,world,stamp
 try:
  assert time.monotonic()-began<100,'timeout'
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if time.monotonic()-began<10 or not level.is_in_play_in_editor():return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
   for e in enemies:e.set_editor_property('ai_behavior_enabled',False)
   for key,element,tagname,seconds in [('KnightNormal',3,'State.Burning',7.5),('SkeletonNormal',7,'State.Poisoned',10.),('KnightElite',5,'State.Frozen',5.)]:
    e=next(e for e in enemies if e.get_actor_label()=='Formation_'+key+'_R3C2')
    for n,v in [('MaxHealth',10000.),('Health',10000.),('HealthRegen',0.),('Shield',0.),('Toughness',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(e,n,v)
    assert L.apply_elemental_status_test_hit(player,e,1.,element)
    tag=u.GameplayTag();tag.import_text('(TagName="'+tagname+'")')
    asc=e.get_umbra_ability_system_component();assert asc.get_gameplay_tag_count(tag)>0
    cases.append(dict(asc=asc,tag=tag,seconds=seconds,early=False,done=False))
   panels=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraEnemyTargetPanel,False);assert panels
   palette=u.get_default_object(u.load_class(None,'/Script/Umbra.UmbraSchoolStyle'))
   for slot,element in [('W_Buff','fire'),('W_Buff_0','cold'),('W_Buff_1','poison')]:
    icon=L.find_presentation_widget(panels[0],slot+'.item_icon');assert icon
    material=icon.get_dynamic_material();assert material
    actual=material.get_vector_parameter_value('IconColor');expected=palette.get_editor_property(element)
    assert max(abs(getattr(actual,k)-getattr(expected,k)) for k in ['r','g','b','a'])<.0001,element+' color mismatch'
    checks.append(element+' live IconColor matches shared school palette')
   stamp=u.GameplayStatics.get_time_seconds(world);stage='active';return
  elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  for c in cases:
   active=c['asc'].get_gameplay_tag_count(c['tag'])>0
   if elapsed<c['seconds']-.4:
    assert active,'status ended early'
    if elapsed>c['seconds']-1.2:c['early']=True
   if elapsed>c['seconds']+.5 and not c['done']:
    assert c['early'] and not active,'status did not expire at configured duration'
    c['done']=True;checks.append(str(c['seconds'])+' seconds: active before deadline, expired after deadline')
  if all(c['done'] for c in cases):finish()
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
