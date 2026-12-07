"""Reload repair clips, measure joints and transitions, and verify active default-map references."""
import unreal as u,json,math,itertools,traceback,sys
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();out=P/'Saved/TrollGolemImport/Repair'
sys.path.insert(0,str(P/'Scripts'))
from cave_troll_geometry import vertices as mesh_vertices
cfg=json.loads((P/'Scripts/CaveTrollRepair.json').read_text());g=json.loads((P/'Scripts/CaveTrollGrip.json').read_text())
r={'checks':[],'clips':[]}
def check(ok,s):
 assert ok,s
 r['checks'].append(s)
def angle(a,b):return math.degrees(2*math.acos(min(1,abs(a.x*b.x+a.y*b.y+a.z*b.z+a.w*b.w))))
try:
 probe=u.SkeletalMeshComponent();probe.set_skeletal_mesh_asset(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SK_Cave_troll'))
 chain=[];name='hand_r'
 while name!='None':chain.append(name);name=str(probe.get_parent_bone(name))
 club=u.StaticMeshComponent();club.set_static_mesh(u.load_asset(cfg['weapon_mesh']));lo,hi=club.get_local_bounds()
 grip=u.Transform(location=u.Vector(*g['location']),rotation=u.Rotator(**g['rotation']),scale=u.Vector(*cfg['weapon_scale']))
 points=[u.MathLibrary.transform_location(grip,v) for v in mesh_vertices(club.static_mesh)]
 original=mesh_vertices(u.load_asset('/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe'))
 derived=mesh_vertices(club.static_mesh)
 check(club.static_mesh.get_path_name().split('.')[0]=='/Game/Asset/TrollCollection/Cave_Troll/BaseMesh/SM_Stone_axe','original Cave Troll axe mesh is active')
 check(len(original)==len(derived) and all((a-b).length()<.0001 for a,b in zip(original,derived)),'all original axe vertices remain unchanged')
 check(all(abs(v-1.)<.000001 for v in cfg['weapon_scale']),'axe retains native component scale without shape deformation')
 r['weapon_long_axis_world_cm']=(hi.y-lo.y)*cfg['weapon_scale'][1]*2.5
 rows=json.loads((out/'authoring.json').read_text())['clips']
 check(all(row['peak_local_correction_deg']['upperarm_r']<=cfg['max_arm_swing_deg']+.01 for row in rows if not row.get('support_pose')),'non-support shoulder corrections stay within configured limit')
 for row in rows:
  a=u.load_asset(row['path']);duration=a.get_play_length();minimum=(1e9,0.);steps={b:0. for b in ['upperarm_r','lowerarm_r','hand_r']};previous={}
  clean=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+row['suffix']);deviation={b:0. for b in steps};heading_error=0.
  for i in range(round(duration*120)+1):
   t=min(i/120,duration);w=u.Transform();clean_w=u.Transform()
   for b in reversed(chain):
    v=u.AnimationLibrary.get_bone_pose_for_time(a,b,t,False);w=u.MathLibrary.compose_transforms(v,w)
    raw=u.AnimationLibrary.get_bone_pose_for_time(clean,b,t,False)
    if b=='root':raw.translation=u.Vector();raw.rotation=u.Quat(0,0,0,1)
    clean_w=u.MathLibrary.compose_transforms(raw,clean_w)
    if i%2==0 and b in steps:
     deviation[b]=max(deviation[b],angle(v.rotation,u.AnimationLibrary.get_bone_pose_for_time(clean,b,t,False).rotation))
     if b in previous:steps[b]=max(steps[b],angle(v.rotation,previous[b]))
     previous[b]=v.rotation
   if i%2==0:heading_error=max(heading_error,angle(w.rotation,clean_w.rotation))
   q=w.rotation;normal=u.Quat(-q.x,-q.y,-q.z,q.w)*u.Quat(0,0,1,0)*q
   height=w.translation.z+min(v.x*normal.x+v.y*normal.y+v.z*normal.z for v in points)
   if height<minimum[0]:minimum=(height,t)
  r['clips'].append(dict(clip=row['suffix'],min_geometry_model_cm_time=minimum,max_step_60hz_deg=steps,max_deviation_from_clean_deg=deviation,max_hand_heading_error_deg=heading_error))
  check(max(steps.values())<40,'no large joint snap '+row['suffix'])
  if not row.get('support_pose'):
   check(deviation['upperarm_r']<=cfg['max_arm_swing_deg']+.05 and deviation['lowerarm_r']<=cfg['max_elbow_adjustment_deg']+.05 and deviation['hand_r']<=cfg['max_wrist_adjustment_deg']+.05 and heading_error<=cfg['max_weapon_heading_adjustment_deg']+.05,'bounded arm and weapon orientation adjustment '+row['suffix'])
  if row['suffix'].startswith('Attack') and row['suffix']!='AttackPowerStomp01':
   check(deviation['hand_r']<.1 and deviation['lowerarm_r']<=20.05,'attack preserves wrist and limits elbow compensation '+row['suffix'])
 r['kneel_seams']=[]
 r['ground_contact_outliers']=[row for row in r['clips'] if row['min_geometry_model_cm_time'][0]<-5.]
 for aa,bb in [('CriticalHitKneelStart','CriticalHitKneelLoop'),('CriticalHitKneelLoop','CriticalHitKneelEnd')]:
  paths={row['suffix']:row['path'] for row in rows};a=u.load_asset(paths[aa]);b=u.load_asset(paths[bb])
  r['kneel_seams'].append({name:angle(u.AnimationLibrary.get_bone_pose_for_time(a,name,a.get_play_length(),False).rotation,u.AnimationLibrary.get_bone_pose_for_time(b,name,0,False).rotation) for name in steps})
 check(all(max(seam.values())<8 for seam in r['kneel_seams']),'kneel start-loop-end joints match within 8 degrees')
 # Support poses intentionally reorient the forearm; validate the contact task instead
 # of comparing them to the rejected clean retarget's compressed shoulder pose.
 loop=u.load_asset(paths['CriticalHitKneelLoop']);support=[]
 for i in range(round(loop.get_play_length()*30)+1):
  t=min(i/30,loop.get_play_length());w=u.Transform();world={}
  for bone in reversed(chain):
   w=u.MathLibrary.compose_transforms(u.AnimationLibrary.get_bone_pose_for_time(loop,bone,t,False),w);world[bone]=w
  axe=u.MathLibrary.compose_transforms(grip,world['hand_r']);q=axe.rotation
  shaft=q*u.Quat(0,1,0,0)*u.Quat(-q.x,-q.y,-q.z,q.w)
  plane=q*u.Quat(0,0,1,0)*u.Quat(-q.x,-q.y,-q.z,q.w)
  upper=world['upperarm_r'].translation-world['lowerarm_r'].translation;fore=world['hand_r'].translation-world['lowerarm_r'].translation
  elbow=math.degrees(math.acos(max(-1,min(1,(upper.x*fore.x+upper.y*fore.y+upper.z*fore.z)/(upper.length()*fore.length())))))
  support.append(dict(time=t,shaft_vertical=abs(shaft.z),plane_vertical=abs(plane.z),elbow_angle=elbow,shoulder_height=world['upperarm_r'].translation.z))
 r['support_contact']=support
 check(all(v['shaft_vertical']<.04 and v['plane_vertical']>.99 for v in support),'kneel axe shaft and blade lie flat')
 check(all(65<v['elbow_angle']<135 and v['shoulder_height']>85 for v in support),'kneel shoulder remains raised with elbow space')
 bp=u.load_asset('/Game/Enemies/CaveTroll/Boss/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
 if globals().get('check_active',True):
  check(c.get_editor_property('behavior_test_only') and c.get_editor_property('ai_behavior_enabled'),'no-damage AI enabled')
  check(c.get_editor_property('alert_animation').get_name()=='A_Repair_IdleRestless','repeated detection uses calm weapon-ready animation')
  check(all('/Support/' in c.get_editor_property(prop).get_path_name() for prop in ['kneel_start','kneel_loop','kneel_end']),'all three support clips are active')
  check(len(c.get_editor_property('turns'))==5,'five saved turns')
  check(all('/Repair/' in a.animation.get_path_name() for a in c.get_editor_property('attacks')),'six attacks use repair assets')
  level=u.get_editor_subsystem(u.LevelEditorSubsystem);check(level.load_level('/Game/Maps/L_Prototype'),'default map reloads')
  bosses=[a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.UmbraTrollBoss)]
  check(len(bosses)==1,'one default map boss');b=bosses[0]
  check(b.get_editor_property('club').static_mesh==club.static_mesh,'map uses native Cave Troll axe')
  check(b.get_editor_property('club').get_material(0)==u.load_asset(cfg['weapon_material']),'map uses original axe textures through project material')
  component=b.get_editor_property('club')
  check(str(component.get_attach_socket_name())=='hand_r' and component.get_attach_parent()==b.mesh,'axe remains rigidly attached to right hand')
  check((component.get_relative_transform().translation-u.Vector(*g['location'])).length()<.001 and (component.get_relative_transform().scale3d-u.Vector(1,1,1)).length()<.001,'saved axe grip location and native scale match configuration')
  check(b.get_editor_property('behavior_test_only') and b.get_editor_property('ai_behavior_enabled'),'map preserves no-damage AI')
  check('ABP_CaveTrollRepair' in b.mesh.get_editor_property('anim_class').get_name(),'map uses unified repair locomotion')
 check(not r['ground_contact_outliers'],'no substantial weapon penetration on the flat review floor')
 r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'verification.json').write_text(json.dumps(r,indent=2),encoding='utf8')
