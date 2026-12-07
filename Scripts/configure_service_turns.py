"""Assign audited original Gideon turn clips; never rewrite third-party animations."""
import unreal as u, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ServicePresentation'
r={}
try:
 bp=u.load_asset('/Game/Blueprints/Services/BP_GideonMerchant')
 c=u.get_default_object(bp.generated_class())
 r['clips']=[]
 for prop,name in [('turn_left90','Turn_Left_90'),('turn_right90','Turn_Right_90'),('turn_left180','Turn_Left_180'),('turn_right180','Turn_Right_180')]:
  a=u.load_asset('/Game/ParagonGideon/Characters/Heroes/Gideon/Animations/'+name)
  assert a and a.get_editor_property('skeleton')==c.idle_animation.get_editor_property('skeleton')
  assert a.get_editor_property('additive_anim_type')==u.AdditiveAnimationType.AAT_NONE
  assert not u.AnimationLibrary.get_animation_notify_events(a)
  c.set_editor_property(prop,a)
  r['clips'].append(dict(name=name,root_samples=[str(u.AnimationLibrary.get_bone_pose_for_time(a,'root',a.sequence_length*t,False)) for t in [0,.5,1]]))
 c.set_editor_property('conversation_turn_speed',90.0)
 u.BlueprintEditorLibrary.compile_blueprint(bp)
 assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
 r['result']='passed'
except Exception:
 r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
finally:
 (out/'turn-configuration.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
 u.SystemLibrary.quit_editor()
