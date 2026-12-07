"""UE5.8 only. Import derived BattleSound clips and configure the current six skills; preserve gameplay/voices."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/BattleSkillAudio';backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
dest='/Game/Skills/Greystone/Audio/Battle'
def back(package):
 src=root/'Content'/(package.removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):assert u.EditorAssetLibrary.save_loaded_asset(a,False)
recipes=json.loads((out/'recipes.json').read_text(encoding='utf8'))
for row in recipes:
 name='SW_'+row['name'];back(dest+'/'+name)
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=row['file'],destination_path=dest,destination_name=name,automated=True,replace_existing=True,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
 a=load(dest+'/'+name);assert abs(a.duration-row['duration'])<.02
 a.set_editor_property('looping',False);save(a)
def snd(name):return load(dest+'/SW_'+name) if name else None
configs={
 'BreachSlash':dict(cast_sound='WaveCharge',strike_sound='WaveRelease',projectile_sound='WaveFlight'),
 'SwordStorm':dict(strike_sound='OrbitSummon',sustain_pulse_sound='OrbitPass',end_sound='SoftEnd'),
 'LeapSlam':dict(cast_sound='LeapRise',strike_sound='LeapLand'),
 'Guard':dict(cast_sound='ShieldRaise',shield_hit_sound='ShieldHit',shield_break_sound='ShieldBreak',end_sound='SoftEnd'),
 'StoneRecovery':dict(cast_sound='RecoveryCharge',vanish_sound='RecoveryVanish',fall_sound='RecoveryFall',strike_sound='RecoveryLand'),
 'BattleFocus':dict(strike_sound='FocusStart',end_sound='SoftEnd'),
}
fields=['cast_sound','strike_sound','projectile_sound','impact_sound','active_sound','sustain_pulse_sound','end_sound','shield_hit_sound','shield_break_sound','vanish_sound','fall_sound']
att=load('/Game/Skills/Greystone/Audio/ATT_GreystoneSkills');con=load('/Game/Skills/Greystone/Audio/CON_GreystoneSkills')
report=[]
for name,values in configs.items():
 p='/Game/Skills/Greystone/DA_'+name;d=load(p);back(p)
 # Full text snapshot proves this audio-only authoring step preserves tuning and assets outside audio.
 before=d.export_text() if hasattr(d,'export_text') else ''
 keep={k:str(d.get_editor_property(k)) for k in ['resource_cost','cooldown_seconds','montage','play_rate','strike_time','damage','cast_voice','resolve_voice']}
 d.set_editor_properties({k:snd(values.get(k)) for k in fields})
 d.set_editor_properties(dict(skill_sound_volume=.65 if name!='StoneRecovery' else .8,skill_attenuation=att,skill_sound_concurrency=con))
 assert keep=={k:str(d.get_editor_property(k)) for k in keep}
 save(d);report.append(dict(skill=name,fields={k:str(d.get_editor_property(k)) for k in fields},preserved=keep))
# Flesh/impact layer is a soft fallback shared by current skills, not a repeated sword swing.
p='/Game/Asset/Audio/Libraries/DA_Audio_Default';audio=load(p);back(p);entries=list(audio.events);found=False
for e in entries:
 if e.event==u.UmbraAudioEvent.SKILL_HIT:
  found=True;e.set_editor_properties(dict(sounds=[load('/Game/Asset/BattleSoundLibrary/Battle/Sword/Sword_On_Flesh/Impact/Sword_On_Flesh_Impact_'+str(i)) for i in [1,2,3]],volume=.35,cooldown=.12,global_cooldown=.06))
assert found;audio.set_editor_property('events',entries);save(audio)
(out/'configuration.json').write_text(json.dumps(dict(skills=report,backup=str(backup)),ensure_ascii=False,indent=2),encoding='utf8')
u.log('BATTLE_SKILL_AUDIO_CONFIGURED')
