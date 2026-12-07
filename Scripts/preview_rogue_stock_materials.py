"""Disposable original-system gallery. No assets saved or Niagara overrides applied."""
import unreal as u,time,json,traceback,math,os
from pathlib import Path
extended=os.environ.get('UMBRA_STOCK_EXTENDED')=='1'
palette=os.environ.get('UMBRA_STOCK_PALETTE')=='1'
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueStockGallery'/os.environ.get('UMBRA_STOCK_TAKE','Take02')
out.mkdir(parents=True,exist_ok=False)
root='/Game/Asset/ProjectileHitVFX/NS/NS_'
items=[('A','/Game/ParagonSparrow/FX/Meshes/Heroes/Sparrow/Abilities/SM_Sparrow_Arrow'),
 ('B',root+'Arrow'),('C',root+'IceCrystal'),('D',root+'FireBall'),('E',root+'VenomDart'),
 ('F1','/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Ice'),
 ('F2','/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Fire'),
 ('G','/Game/Asset/Fire_EXP_Vol01_Free/Niagara/Fire/Rate/NS_Sub_FireSmall_Rate_001'),
 ('H1',root+'Hit_Arrow'),('H2',root+'Hit_Ice_01'),('H3',root+'Hit_Fire_01'),('H4',root+'Hit_Poison')]
if extended:
 trail='/Game/Asset/SlashTrailElemental/Niagara/'
 fire='/Game/Asset/Fire_EXP_Vol01_Free/Niagara/'
 items=[('I',root+'Iceicle3D'),('J',root+'MeteoriteStraight'),('K',root+'Comet'),('L',root+'PoisonSkullFish'),
  ('M',root+'SonicBlade'),('N',root+'MagicLanceShuriken'),('O',trail+'SlashTrail/NS_SlashTrail_Basic'),
  ('P',trail+'SlashTrail/NS_SlashTrail_TwoColor'),('Q',trail+'Sword/NS_Sword_Fire'),
  ('R',fire+'Fire/Loop/NS_Sub_FireTorch_Loop_002'),('S',fire+'Fire/Loop/NS_Sub_FireSmall_Loop_001'),
  ('T',fire+'Fire/Rate/NS_Sub_FireMid_Rate_001'),('U',root+'Hit_ColdBlood'),('V',root+'Hit_Blade'),
  ('W',root+'HIt_Explosion'),('X',fire+'EXP/NS_Sub_EXP_Small_002')]
if palette:items=[('V'+str(i),root+'VenomDart') for i in range(4)]+[('H'+str(i),root+'Hit_Poison') for i in range(4)]
assets=[u.load_asset(p) for _,p in items];assert all(assets)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem);actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
world=editor.get_editor_world();world.get_world_settings().set_editor_property('default_game_mode',u.GameModeBase)
origin=u.Vector(20000,0,200)
floor=actors.spawn_actor_from_class(u.StaticMeshActor,origin-u.Vector(0,0,110))
floor.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'));floor.set_actor_scale3d(u.Vector(100,100,.2))
cam=actors.spawn_actor_from_class(u.CameraActor,origin+u.Vector(50,-700,220))
cam.set_actor_label('StockGalleryCamera');cam.set_actor_rotation(u.MathLibrary.find_look_at_rotation(cam.get_actor_location(),origin),False)
cam.camera_component.set_editor_property('field_of_view',45.)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
if not extended and not palette:
 arrow=actors.spawn_actor_from_class(u.StaticMeshActor,origin,u.Rotator(90,0,0))
 arrow.set_actor_label('StockArrow');arrow.static_mesh_component.set_static_mesh(assets[0])
report={'items':[],'saved_assets':False,'scale':1,'niagara_overrides':False,'audio':False}
state='wait';began=time.monotonic();index=-1;component=mesh=None;last=-1;busy=False
level.editor_request_begin_play()
def finish(error=''):
 global state,closing
 report.update(error=error,status='failed' if error else 'captured')
 (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
 level.editor_request_end_play();state='close';closing=time.monotonic()
def next_item():
 global index,component,mesh,stamp,last
 if component:component.destroy_component(component);component=None
 if mesh:mesh.destroy_actor();mesh=None
 index+=1
 if index==len(items):finish();return
 key,path=items[index];(out/key).mkdir();report['items'].append({'id':key,'asset':path,'frames':[]})
 if key=='A':
  mesh=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label()=='StockArrow')
 else:
  component=u.NiagaraFunctionLibrary.spawn_system_at_location(world,assets[index],origin,u.Rotator(),u.Vector(1,1,1),False,False)
  if palette:
   hue=int(key[1:])*.25
   param='User._ColorHUe' if key.startswith('V') else 'User.ColorHue'
   report['items'][-1]['hue']={'parameter':param,'value':hue,'original':str(component.get_variable_float(param))}
   report['niagara_overrides']=True
   component.set_variable_float(param,hue)
  component.activate(True)
 stamp=u.GameplayStatics.get_time_seconds(world);last=-1
def tick(dt):
 global busy,state,world,last
 if busy:return
 busy=True
 try:
  if state=='close':
   if time.monotonic()-closing<3:return
   u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
   u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
  assert time.monotonic()-began<240,'timeout'
  if state=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0)
   if not pc:return
   camera=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='StockGalleryCamera')
   pc.set_view_target_with_blend(camera,0)
   u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
   state='capture';next_item();return
  elapsed=u.GameplayStatics.get_time_seconds(world)-stamp
  key=items[index][0]
  # Ribbon systems need source motion. Original parameters remain untouched.
  if key in ['F1','F2','O','P']:
   component.set_world_location(origin+u.Vector(150*math.sin(elapsed*3),0,70*math.cos(elapsed*3)),False,False)
  if elapsed>4:next_item();return
  if elapsed-last<.10:return
  last=elapsed;frames=report['items'][-1]['frames'];path=out/key/('frame_%03d.png'%len(frames))
  assert u.UmbraSurvivalTestLibrary.capture_survival_viewport(u.GameplayStatics.get_player_controller(world,0),str(path))
  frames.append({'file':str(path),'t':elapsed})
 except Exception:finish(traceback.format_exc())
 finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_slate_post_tick_callback(tick)
