"""Read-only UE audit of BattleFocus audio, animation notifies and shared library."""
import unreal as u, json, traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'FocusStartAudio';out.mkdir(exist_ok=True)
r={}
def props(obj,names):
 result={}
 for p in names:
  try:result[p]=str(obj.get_editor_property(p))
  except Exception:pass
 return result
try:
 d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
 r['definition']=props(d,['cast_sound','cast_voice','strike_sound','resolve_voice','active_sound','end_sound','focus_loop_sound','focus_loop_volume','skill_sound_volume','skill_voice_volume','skill_attenuation','skill_sound_concurrency','school_gated_fire','montage','strike_time','play_rate','cooldown_seconds','focus_duration'])
 r['enchantment_audio']=str(d.enchantment_audio)
 r['sounds']={s.get_path_name():props(s,['duration','volume','volume_multiplier','sound_class_object','concurrency_set','override_concurrency','concurrency_overrides']) for s in [d.resolve_voice,d.strike_sound,d.focus_loop_sound]}
 r['attenuation']=str(d.skill_attenuation.get_editor_property('attenuation'))
 r['concurrency']=str(d.skill_sound_concurrency.get_editor_property('concurrency'))
 r['animations']=[dict(path=a.get_path_name(),notifies=[str(n) for n in u.AnimationLibrary.get_animation_notify_events(a)]) for a in [d.montage,u.load_asset('/Game/Skills/Greystone/A_BattleFocus_Mobile')]]
 r['library']=[str(e) for e in u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default').events if str(e.match.skill_id)=='BattleFocus']
 registry=u.AssetRegistryHelpers.get_asset_registry()
 r['montage_dependencies']=[str(x) for x in registry.get_dependencies('/Game/Skills/Greystone/AM_BattleFocus',u.AssetRegistryDependencyOptions())]
 r['voice_dependencies']=[str(x) for x in registry.get_dependencies('/Game/ParagonGreystone/Audio/Cues/Greystone_Effort_Attack',u.AssetRegistryDependencyOptions())]
 r['result']='passed'
except:r['error']=traceback.format_exc()
(out/'audit.json').write_text(json.dumps(r,indent=2),encoding='utf8')
if __name__ == '__main__':
 u.SystemLibrary.quit_editor()
