"""Saved production assets, ordinary/fire evade and potion feedback in rendered PIE."""
import unreal as u,time,json,traceback
from pathlib import Path
out=(Path(u.Paths.project_saved_dir())/'SurvivalPolish/Visual').resolve();out.mkdir(parents=True,exist_ok=True)
L=u.UmbraSkillEditorLibrary;V=u.UmbraSurvivalTestLibrary
for name in ['M_PotionGlass','M_PotionMetal','M_PotionCork','M_EvadeDust','M_RecoveryMote']:
 material=u.load_asset('/Game/Skills/Survival/'+name)
 u.log('SURVIVAL_MATERIAL '+name+' front='+str(u.MaterialEditingLibrary.get_material_property_input_node(material,u.MaterialProperty.MP_FRONT_MATERIAL)))
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector());camname=camera.get_name()
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
began=time.monotonic();stage='warm';world=player=survival=pickup=cam=None;stamp=0;frames=[];case='ordinary';result={'checks':[],'frames':[]}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,label):
 assert ok,label
 result['checks'].append(label)
def finish(error=''):
 result.update(result='failed' if error else 'passed',error=error,stage=stage)
 (out/'result.json').write_text(json.dumps(result,indent=2,default=str),encoding='utf8')
 if world:u.GameplayStatics.set_global_time_dilation(world,1.)
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def shot(name):check(V.capture_survival_viewport(player,str(out/(name+'.png'))),'capture '+name)
def pos():
 p=player.get_actor_location();return [p.x,p.y,p.z]
def tick(dt):
 global stage,world,player,survival,pickup,cam,stamp,frames,case
 try:
  assert time.monotonic()-began<210,'visual timeout'
  if stage=='warm':
   if time.monotonic()-began<10:return
   level.editor_request_begin_play();stage='wait';return
  if stage=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<20:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0);assert player
   for enemy in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter):enemy.destroy_actor()
   survival=player.player_state.survival_component
   check(L.verify_survival_accessory_order(player).startswith('passed'),'accessory order fixture')
   eq=player.player_state.get_component_by_class(u.UmbraEquipmentComponent);check(eq.unequip(u.UmbraEquipmentSlot.RING2),'ordinary evade has no accessory')
   for name in ['NS_Dash_Fire','NS_Blink_Fire']:V.inspect_niagara_sources(u.load_asset('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/'+name))
   player.set_actor_location(u.Vector(-2200,-2200,90),False,True)
   L.set_skill_test_attribute(player,'HealthRegen',0);L.set_skill_test_attribute(player,'HealingBonus',0)
   result['max_health']=L.read_test_attribute(player,'MaxHealth');L.set_skill_test_attribute(player,'Health',result['max_health']*.4)
   pickup=V.spawn_potion_fixture(player,u.Vector(-2150,-2110,28))
   cam=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_name()==camname)
   u.SystemLibrary.execute_console_command(world,'r.MotionBlurQuality 0')
   stamp=u.GameplayStatics.get_time_seconds(world);stage='ground';return
  now=u.GameplayStatics.get_time_seconds(world);elapsed=now-stamp
  if stage=='ground':
   if elapsed<1.2:return
   shot('potion-ground')
   player.set_actor_location(u.Vector(-2400,-2200,90),False,True)
   focus=pickup.get_actor_location()+u.Vector(0,0,2);loc=focus+u.Vector(95,-120,95)
   cam.set_actor_location(loc,False,True);cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(loc,focus),False)
   u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(cam,0)
   stamp=now;stage='close';return
  if stage=='close':
   if elapsed<.5:return
   shot('potion-close');u.GameplayStatics.get_player_controller(world,0).set_view_target_with_blend(player,0)
   player.set_actor_location(u.Vector(-2400,-2200,90),False,True)
   stamp=now;stage='drink_ready';return
  if stage=='drink_ready':
   if elapsed<.5:return
   u.GameplayStatics.set_global_time_dilation(world,.2);L.inject_skill_test_input(player,6,True)
   frames=[.08,.18,.35];stamp=now;stage='drink';return
  if stage=='drink':
   L.inject_skill_test_input(player,6,elapsed<.12)
   if frames and elapsed>=frames[0]:shot('drink-'+str(round(frames.pop(0)*1000)))
   if elapsed<.55:return
   check(survival.potion_charges==3,'drink consumes one');check(abs(L.read_test_attribute(player,'Health')-result['max_health']*.75)<.2,'polished drink preserves GAS healing')
   u.GameplayStatics.set_global_time_dilation(world,1.);player.set_actor_location(u.Vector(-2200,-2200,90),False,True)
   stamp=now;stage='pickup';return
  if stage=='pickup':
   if elapsed<.6:return
   check(survival.potion_charges==4,'pickup refills');check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraPotionPickup),'pickup shrink finishes and destroys actor')
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'survival-hud.png').as_posix()+'" -nosuffix')
   stamp=now;stage='dash_ready';return
  if stage=='dash_ready':
   if elapsed<1:return
   u.GameplayStatics.set_global_time_dilation(world,.2);result[case+'_start']=pos();frames=[.04,.10,.18,.28,.45]
   L.inject_skill_test_input(player,7,True);stamp=now;stage='dash';return
  if stage=='dash':
   L.inject_skill_test_input(player,7,elapsed<.12)
   if frames and elapsed>=frames[0]:
    at=frames.pop(0);shot(case+'-'+str(round(at*1000)))
    anim=player.get_editor_property('mesh').get_anim_instance()
    active=[c.get_asset().get_name() for c in player.get_components_by_class(u.NiagaraComponent) if c.get_asset() and c.is_active()]
    result['frames'].append(dict(case=case,time=elapsed,position=pos(),montage=anim.montage_is_playing(survival.get_editor_property('dash_montage')),niagara=active,dust=len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSurvivalVisual))))
    if case=='ordinary' and at==.18:
     result['billboards']=[]
     for actor in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSurvivalVisual):
      for component in actor.get_components_by_class(u.MaterialBillboardComponent):
       result['billboards'].append(dict(position=str(component.get_world_location()),visible=component.is_visible(),hidden=component.get_editor_property('hidden_in_game'),elements=[dict(size=e.base_size_x,opacity=e.material.get_scalar_parameter_value('Opacity')) for e in component.elements]))
     u.log('SURVIVAL_BILLBOARDS '+str(result['billboards']))
   if elapsed<.65:return
   p=pos();old=result[case+'_start'];dist=((p[0]-old[0])**2+(p[1]-old[1])**2)**.5;result[case+'_distance']=dist
   check(470<dist<=515,case+' travels five metres without doubled root motion')
   selected=[f for f in result['frames'] if f['case']==case]
   check(any(f['montage'] for f in selected),case+' full-body montage plays')
   check(any(f['dust'] for f in selected),case+' local feedback spawns')
   check(any('NS_Dash_Fire' in f['niagara'] for f in selected)==(case=='fire'),case+' correct elemental visual selection')
   u.GameplayStatics.set_global_time_dilation(world,1.);stamp=now;stage='cleanup';return
  if stage=='cleanup':
   if elapsed<5.2:return
   check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSurvivalVisual),case+' feedback actors cleaned')
   check(not player.get_editor_property('mesh').get_anim_instance().montage_is_playing(survival.get_editor_property('dash_montage')),case+' montage finishes')
   if case=='fire':finish();return
   check(L.verify_survival_accessory_order(player).startswith('passed'),'equip fire accessory')
   player.set_actor_location(u.Vector(-2200,-2200,90),False,True);case='fire';stamp=now;stage='dash_ready'
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
