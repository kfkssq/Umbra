"""Grey shield and edge-flash regression check. Temporary PIE changes only."""
import unreal as u, time, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'GreyShield';out.mkdir(exist_ok=True)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem); editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'checks':[],'samples':[]};began=time.monotonic();stage='start';stamp=0;cases=[]
world=player=None
def check(ok,label):
 assert ok,label
 report['checks'].append(label)
def read(name):return L.read_test_attribute(player,name)
def setv(name,value):assert L.set_skill_test_attribute(player,name,value),name
def widget(root,name):return L.find_presentation_widget(root,name)
def advance(s):
 global stage,stamp
 stage=s;stamp=u.GameplayStatics.get_time_seconds(world)
def shot(name):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
def finish(error=''):
 report.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle)
 u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,health,mana,status,shield,hr,mr,start_values,initial_shield,guard_min,focus_min,stage,enemy
 try:
  assert time.monotonic()-began<150,stage
  if stage=='start':level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   L.prepare_skill_test(world)
   bars=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraPlayerAttributeBar,False)
   health=next(w for w in bars if w.get_class().get_name()=='WBP_PlayerHealthBar_C')
   mana=next(w for w in bars if w.get_class().get_name()=='WBP_PlayerResourceBar_C')
   status=u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraPlayerStatusBar,False)[0]
   report['status_widget']=status.get_path_name()
   report['guard_icon']=str(status.get_editor_property('guard_icon'))
   check(status.get_editor_property('guard_icon')==u.load_asset('/Game/Skills/Greystone/DA_Guard').icon,'Embedded shield status uses current skill 4 icon')
   shield=widget(health,'ShieldOverlay');hr=widget(health,'RecoveryText');mr=widget(mana,'RecoveryText')
   check(bool(shield and hr and mr),'Authored overlay and two recovery labels exist')
   setv('HealthRegen',2.5);setv('ResourceRegen',1.75);setv('Health',400);setv('Resource',40)
   start_values=(read('Health'),read('Resource'))
   advance('recovery');return
  elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  if stage=='recovery' and elapsed>2:
   check(str(hr.get_text())=='+2.5' and str(mr.get_text())=='+1.75','HUD retains fractional per-second rates')
   actual=(read('Health')-start_values[0],read('Resource')-start_values[1])
   check(abs(actual[0]-elapsed*2.5)<.8 and abs(actual[1]-elapsed*1.75)<.6,'Both real recovery deltas match rates and elapsed game time')
   report['recovery']={'elapsed':elapsed,'health':actual[0],'mana':actual[1]}
   shot('recovery');advance('recovery-shot');return
  if stage=='recovery-shot' and elapsed>.2:
   setv('Health',read('MaxHealth'));setv('Resource',100);advance('full');return
  if stage=='full' and elapsed>.4:
   check(hr.get_visibility()==u.SlateVisibility.HIDDEN and mr.get_visibility()==u.SlateVisibility.HIDDEN,'Full bars hide regeneration')
   setv('HealthRegen',2.5);setv('ResourceRegen',1.75);setv('Health',400);setv('Resource',40)
   assert L.inject_skill_test_input(player,3);advance('guard');return
  if stage=='guard':
   L.inject_skill_test_input(player,3,False)
   if read('Shield')<=0 or elapsed<1:return
   initial_shield=read('Shield');guard_min=1.;focus_min=1.
   check(shield.get_visibility()!=u.SlateVisibility.HIDDEN,'Guard creates white overlay')
   check(hr.get_visibility()==u.SlateVisibility.VISIBLE,'Shield and recovery visible together')
   shot('shield-full');advance('shield-shot');return
  if stage=='shield-shot' and elapsed>.2:
   setv('Shield',initial_shield*.5);advance('half');return
  if stage=='half' and elapsed>.2:
   check(abs(shield.get_dynamic_material().get_scalar_parameter_value('Fill')-.5)<.01,'Shield overlay follows half of authoritative initial shield')
   check(widget(status,'GuardStatusSlot').get_visibility()!=u.SlateVisibility.COLLAPSED,'Guard appears in player status row')
   icon=widget(status,'GuardStatusVisual.item_icon')
   material=icon.get_dynamic_material()
   actual=material.get_texture_parameter_value('IconTexture') if material else icon.get_editor_property('brush').get_editor_property('resource_object')
   check(actual==u.load_asset('/Game/Skills/Greystone/DA_Guard').icon,'Rendered shield status icon matches skill 4')
   shot('shield-half');advance('matte-preview');return
  if stage=='matte-preview' and elapsed>.5:
   setv('Shield',123456);setv('HealthRegen',123.45);advance('large');return
  if stage=='large' and elapsed>.1:
   shot('large-shield-and-regen');advance('large-shot');return
  if stage=='large-shot' and elapsed>.2:
   setv('Shield',0);advance('zero');return
  if stage=='zero' and elapsed>.2:
   check(shield.get_visibility()==u.SlateVisibility.HIDDEN,'Zero shield hides overlay');shot('shield-zero');advance('done');return
  if stage=='done' and elapsed>.2:
   setv('HealthRegen',10);setv('Health',300)
   bar=widget(health,'W_ProgressBar_Red')
   check(bar.get_editor_property('EdgeGlowIntensity_current')>1,'Value loss triggers one transient flash')
   report['steady_glow']=[];report['decay_speed']=bar.get_editor_property('EdgeGlowIntensity_decaySpeed');advance('regen-stability');return
  if stage=='regen-stability':
   if elapsed>2:
    bar=widget(health,'W_ProgressBar_Red')
    current=bar.get_editor_property('EdgeGlowIntensity_current')
    material=bar.get_editor_property('DynamicMaterial').get_scalar_parameter_value('FluidEdgeGlowIntensity')
    if report['steady_glow']: assert current<=report['steady_glow'][-1][0]+.001,'Recovery restarted flash'
    report['steady_glow'].append([current,material])
    check(current<4.9 and abs(current-material)<.01,'Recovery preserves declining edge glow') if not report.get('regen_checked') else None
    report['regen_checked']=True
    assert abs(current-material)<.01,'Material differs from fading glow'
   if elapsed>4:
    setv('HealthRegen',0);advance('idle-stability')
   return
  if stage=='idle-stability' and elapsed>2:
   bar=widget(health,'W_ProgressBar_Red')
   if bar.get_editor_property('EdgeGlowIntensity_current')>=.01:
    assert elapsed<30,'Idle glow never finishes'
    return
   check(True,'Unchanged health remains idle')
   check(bar.get_editor_property('DynamicMaterial').get_scalar_parameter_value('FluidEdgeGlowIntensity')<.01,'Idle material has no edge flash')
   finish();return
 except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle=u.register_slate_post_tick_callback(tick)






