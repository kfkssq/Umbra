"""UE editor only: skill hit families, melee variants, contact-footstep tuning, rage effort voice."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/AudioRefinement';backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 p=a.get_path_name().split('.')[0];src=root/'Content'/(p.removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
lib=load('/Game/Asset/Audio/Libraries/DA_Audio_Default');rows=list(lib.events)
base='/Game/Asset/BattleSoundLibrary/'
def variants(path,indices,suffix=''):return [load(base+path+str(i)+suffix) for i in indices]
profiles={
 'BreachSlash':variants('Magic__Mono/Air/Hit/Air_Hit_',[1,2,3],'_M'),
 'SwordStorm':variants('Combined_Clips__Battle/Sword/OnFlesh/SwordOnFlesh_',[6,37,68]),
 'LeapSlam':variants('Magic__Mono/Earth/Hit/Earth_Hit_',[1,2,3],'_M'),
 'StoneRecovery':variants('Combined_Clips__Battle/Club/OnFlesh/ClubOnFlesh_',[0,31,62,93,124]),
}
# Replace only this set of explicit skill profiles; retain the generic fallback and other skills.
rows=[e for e in rows if not (e.event==u.UmbraAudioEvent.SKILL_HIT and str(e.match.skill_id) in profiles)]
for name,sounds in profiles.items():
 d=load('/Game/Skills/Greystone/DA_'+name);c=u.UmbraAudioContext();c.skill_id=d.skill_id
 e=u.UmbraAudioEntry();e.set_editor_properties(dict(event=u.UmbraAudioEvent.SKILL_HIT,category=u.UmbraAudioCategory.COMBAT,match=c,sounds=sounds,spatial=True,volume=.5 if name=='StoneRecovery' else .42,pitch_min=.97,pitch_max=1.03,probability=1.,cooldown=.08,global_cooldown=.025,attenuation=d.skill_attenuation,concurrency=d.skill_sound_concurrency));rows.append(e)
# Player-specific swing override leaves enemy audio unchanged.
rows=[e for e in rows if not (e.event==u.UmbraAudioEvent.ATTACK_SWING and str(e.match.character_type)=='Player.Greystone')]
c=u.UmbraAudioContext();c.character_type='Player.Greystone'
e=u.UmbraAudioEntry();e.set_editor_properties(dict(event=u.UmbraAudioEvent.ATTACK_SWING,match=c,category=u.UmbraAudioCategory.COMBAT,sounds=[load('/Game/Asset/Audio/Asset/Attack/swordswing_fast_02')],spatial=True,volume=.85,pitch_min=.96,pitch_max=1.04,probability=1.,cooldown=.03,global_cooldown=0.,attenuation=load('/Game/Skills/Greystone/Audio/Damage/ATT_DamageImpact')));rows.append(e)
for e in rows:
 if e.event==u.UmbraAudioEvent.FOOTSTEP and str(e.match.character_type)=='Player.Greystone':
  e.set_editor_properties(dict(volume=.5,pitch_min=.98,pitch_max=1.02,cooldown=.065,global_cooldown=0.,probability=1.))
# Sword impacts are never a generic damage fallback (also applied on future reruns).
rows=[e for e in rows if not (e.event==u.UmbraAudioEvent.HIT and str(e.match.skill_id)=='None' and str(e.match.character_type)=='None' and e.match.weapon in [u.UmbraWeaponType.UNKNOWN,u.UmbraWeaponType.ONE_HANDED_SWORD,u.UmbraWeaponType.TWO_HANDED_SWORD,u.UmbraWeaponType.RAPIER])]
for weapon in [u.UmbraWeaponType.ONE_HANDED_SWORD,u.UmbraWeaponType.TWO_HANDED_SWORD,u.UmbraWeaponType.RAPIER]:
 c=u.UmbraAudioContext();c.weapon=weapon
 e=u.UmbraAudioEntry();e.set_editor_properties(dict(event=u.UmbraAudioEvent.HIT,match=c,category=u.UmbraAudioCategory.COMBAT,sounds=variants('Combined_Clips__Battle/Sword/OnFlesh/SwordOnFlesh_',[0,31,62,93,124]),spatial=True,volume=.6,pitch_min=.97,pitch_max=1.03,cooldown=.045,global_cooldown=.015));rows.append(e)
for e in rows:
 if e.event==u.UmbraAudioEvent.SKILL_HIT and str(e.match.skill_id)=='None':e.set_editor_property('sounds',[])
lib.set_editor_property('events',rows);save(lib)
bp=load('/Game/Blueprints/Player/BP_UmbraPlayerCharacter');component=u.get_default_object(bp.generated_class()).get_component_by_class(u.UmbraAudioComponent)
component.set_editor_properties(dict(default_weapon=u.UmbraWeaponType.ONE_HANDED_SWORD,foot_contact_steps=True,foot_bones=['foot_l','foot_r'],foot_contact_height=5.,foot_lift_height=12.));save(bp)
d=load('/Game/Skills/Greystone/DA_BattleFocus');d.set_editor_properties(dict(cast_voice=None,resolve_voice=load('/Game/ParagonGreystone/Audio/Cues/Greystone_Effort_Attack'),skill_voice_volume=.6));save(d)
guard=load('/Game/Skills/Greystone/DA_Guard');guard.set_editor_properties(dict(cast_voice=load('/Game/ParagonGreystone/Audio/Cues/Greystone_Status_Buffed'),resolve_voice=None,skill_voice_volume=.55));save(guard)
report=dict(guard_voice=guard.cast_voice.get_path_name(),backup=str(backup),voice=d.resolve_voice.get_path_name(),foot_contact=component.foot_contact_steps,rows=[dict(event=str(e.event),skill=str(e.match.skill_id),character=str(e.match.character_type),sounds=[s.get_path_name() for s in e.sounds],volume=e.volume) for e in rows if e.event in [u.UmbraAudioEvent.ATTACK_SWING,u.UmbraAudioEvent.HIT,u.UmbraAudioEvent.SKILL_HIT,u.UmbraAudioEvent.FOOTSTEP]])
(out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('AUDIO_REFINEMENT_CONFIGURED')


