"""Reload-only checks of final combat assets, map placement and calibrated clip bounds."""
import unreal as u,json,itertools,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport/Boss'
r={'checks':[],'bounds':[]};root='/Game/Enemies/CaveTroll/Boss'
def check(ok,label):
 assert ok,label
 r['checks'].append(label)
def run():
 bp=u.load_asset(root+'/BP_CaveTrollBoss');c=u.get_default_object(bp.generated_class())
 attacks=c.get_editor_property('attacks')
 check(len(attacks)==6,'six saved attack definitions')
 check('ABP_CaveTrollCombat' in c.mesh.get_editor_property('anim_class').get_path_name(),'final calibrated locomotion blueprint')
 for a in attacks:
  check('/A_Combat_' in a.animation.get_path_name(),'combat derivative '+str(a.id))
  check(all(0<=w.start<w.end<=a.animation.get_play_length() and w.start>a.facing_lock_time for w in a.windows),'valid ordered damage windows '+str(a.id))
  check(a.damage.typed.model==u.UmbraDamageModel.EXPLICIT_CHANNELS,'GAS typed damage '+str(a.id))
 club=c.get_editor_property('club');lo,hi=club.get_local_bounds();grip=club.get_relative_transform()
 points=[u.MathLibrary.transform_location(grip,u.Vector(*v)) for v in itertools.product(*[(getattr(lo,k),getattr(hi,k)) for k in ['x','y','z']])]
 chain=[];name='hand_r'
 while name!='None':chain.append(name);name=str(c.mesh.get_parent_bone(name))
 clips=[a.animation for a in attacks]+[c.get_editor_property(n) for n in ['kneel_start','kneel_loop','kneel_end']]
 for clip in clips:
  minimum=1e9
  for i in range(round(clip.get_play_length()*240)+1):
   t=min(i/240,clip.get_play_length());w=u.Transform()
   for name in reversed(chain):w=u.MathLibrary.compose_transforms(u.AnimationLibrary.get_bone_pose_for_time(clip,name,t,False),w)
   minimum=min(minimum,*[u.MathLibrary.transform_location(w,v).z for v in points])
  r['bounds'].append({'clip':clip.get_name(),'minimum_model_cm':minimum})
  check(minimum>=0,'weapon above model floor '+clip.get_name())
  for t in [0,clip.get_play_length()/2,clip.get_play_length()]:
   pose=u.AnimationLibrary.get_bone_pose_for_time(clip,'root',t,False)
   check(pose.translation.length()<.001 and abs(pose.rotation.w)> .99999,'in-place root '+clip.get_name())
 level=u.get_editor_subsystem(u.LevelEditorSubsystem);check(level.load_level('/Game/Maps/L_Prototype'),'default map loads')
 actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
 bosses=[a for a in actors if isinstance(a,u.UmbraTrollBoss)]
 check(len(bosses)==1,'one boss in default map')
 b=bosses[0];check(b.get_actor_label()=='Boss_CaveTroll' and b.get_editor_property('ai_behavior_enabled'),'placed boss AI enabled')
 check(str(b.get_editor_property('club').get_attach_socket_name())=='hand_r','weapon attached to hand_r')
 old=next(a for a in actors if a.get_actor_label()=='Review_CaveTroll_Golem')
 check(all(not x.is_visible() for x in old.get_components_by_class(u.PrimitiveComponent)),'old preview preserved but hidden')
 world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 path=u.NavigationSystemV1.find_path_to_location_synchronously(world,u.Vector(0,750,0),u.Vector(-1000,750,0))
 check(path and path.is_valid() and not path.is_partial(),'saved navigation path reloads')
 r['result']='passed'
try:run()
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'saved-verification.json').write_text(json.dumps(r,indent=2),encoding='utf8')
