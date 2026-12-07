"""Rendered PIE: real GAS hits, layered overlay, status gates and untouched hero material widgets."""
import unreal as u,time,json,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
out=Path(u.Paths.project_saved_dir()).resolve()/'ToughnessPolish';out.mkdir(exist_ok=True)
state={'stage':'start','checks':[]};start=stamp=time.monotonic()
world=player=enemy=head=mid=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(v,label):
 assert v,label
 state['checks'].append(label)
def read(n):return L.read_test_attribute(enemy,n)
def setv(n,v):assert L.set_skill_test_attribute(enemy,n,v),n
def stage(s):
 global stamp
 state['stage']=s;stamp=time.monotonic();(out/'stage.txt').write_text(s)
def shot(s):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(s+'.png')).as_posix()+'" -nosuffix')
def hit(amount,magic=False):check(L.apply_toughness_test_hit(player,enemy,amount,magic),'real settled hit '+str(amount))
def near(a,b):return abs(a-b)<.01
def values(t,h,fill,layers):
 check(near(read('Toughness'),t),'absorption '+str(t))
 check(near(read('Health'),h),'health '+str(h))
 check(near(mid.get_scalar_parameter_value('Fill'),fill),'material fill '+str(fill))
 check(near(mid.get_scalar_parameter_value('Layers'),layers),'material layers '+str(layers))
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 u.log('TOUGHNESS_PIE_'+state['result'].upper())
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,enemy,head,mid
 try:
  assert time.monotonic()-start<240,state['stage']
  s=state['stage'];elapsed=time.monotonic()-stamp
  if s=='start':level.editor_request_begin_play();stage('wait');return
  if s=='wait' and elapsed>20 and level.is_in_play_in_editor():
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   for actor in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):
    defense=actor.get_component_by_class(u.UmbraEnemyDefenseComponent)
    count=defense.get_editor_property('toughness_layers')
    ratio=defense.get_editor_property('toughness_life_per_layer')
    maximum=L.read_test_attribute(actor,'MaxHealth')
    check(near(L.read_test_attribute(actor,'MaxToughness'),maximum*ratio*count),'spawn capacity matches enemy configuration')
   enemy=L.prepare_skill_test(world);assert enemy
   for n in ['DodgeChance','BlockChance','HealthRegen','Armor','MagicResistance','SlashingResistance','Shield']:setv(n,0.)
   # Runtime-only deterministic capacity; production defaults are checked separately.
   setv('MaxToughness',2000);setv('ToughnessLayerSize',1000);setv('Toughness',1000)
   head=enemy.get_component_by_class(u.UmbraEnemyHealthBarComponent).get_user_widget_object();assert head
   overlay=L.find_presentation_widget(head,'ToughnessOverlay');assert overlay
   mid=overlay.get_dynamic_material();assert mid
   frame=L.find_presentation_widget(head,'EnemyVitalsFrame');assert frame
   check(frame.get_editor_property('background').resource_object.get_name()=='M_EnemyVitalsFrame','stylized hollow frame material')
   check(frame.get_editor_property('background').draw_as==u.SlateBrushDrawType.IMAGE,'frame uses material geometry rather than rounded box outline')
   check(frame.get_editor_property('background').tint_color.specified_color.a==1,'frame material is not multiplied by transparent legacy tint')
   check(near(frame.get_parent().get_editor_property('height_override'),18),'thin framed height 18')
   check(not L.find_presentation_widget(head,'PhysicalResilienceBar'),'old physical strip removed')
   check(not L.find_presentation_widget(head,'MagicalToleranceBar'),'old magical strip removed')
   padding=overlay.slot.get_editor_property('padding')
   check(padding.left==padding.right==padding.top==padding.bottom==0,'zero overlay padding')
   widgets=u.WidgetLibrary.get_all_widgets_of_class(world,u.UserWidget,False)
   for cls,mat in [('WBP_PlayerHealthBar_C','Mat_GUI_ProgressBar_Yellow'),('WBP_PlayerResourceBar_C','Mat_GUI_ProgressBar_Red')]:
    instance=next(w for w in widgets if w.get_class().get_name()==cls)
    original=L.find_presentation_widget(instance,'W_ProgressBar_Red')
    check(original.get_editor_property('ProgressBarMaterial').get_name()==mat,'hero material unchanged '+cls)
   stage('full');return
  if s=='full' and elapsed>3:
   values(1000,10000,1,1);shot('full');stage('full_capture');return
  if s=='full_capture' and elapsed>6:
   hit(500);values(500,10000,.5,1);stage('half');return
  if s=='half' and elapsed>3:
   shot('half');stage('half_capture');return
  # A separate, explicitly labelled render-scale detail shot; restore before gameplay checks.
  if s=='half_capture' and elapsed>5 and 'detail' not in state:
   head.set_render_scale(u.Vector2D(3,3));state['detail']='scaled';return
  if s=='half_capture' and elapsed>7 and state.get('detail')=='scaled':
   shot('half_detail_3x');state['detail']='captured';return
  if s=='half_capture' and elapsed>9 and state.get('detail')=='captured':
   head.set_render_scale(u.Vector2D(1,1));state['detail']='restored';return
  if s=='half_capture' and elapsed>15:
   hit(499,True);values(1,10000,.001,1)
   hit(1,True);values(0,10000,0,0)
   # Attribute and MID checks are paired with the native status/control automation tests.
   hit(500);values(0,9500,0,0);stage('broken');return
  if s=='broken' and elapsed>3:
   shot('broken');stage('broken_capture');return
  if s=='broken_capture' and elapsed>10:
   values(0,9500,0,0);setv('Toughness',2000);values(2000,9500,1,2);stage('layers');return
  if s=='layers' and elapsed>3:
   shot('two_layers');stage('layers_capture');return
  if s=='layers_capture' and elapsed>6:
   hit(1250);values(750,9500,.75,1);hit(1000);values(0,9250,0,0)
   stage('verify');return
  if s=='verify' and elapsed>6:values(0,9250,0,0);finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
