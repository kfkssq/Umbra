"""UE-only import/configuration of split Paragon voice; never modifies the vendor recording or cue."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryRoarSync'
recipe=json.loads((out/'segments.json').read_text())
dest='/Game/Skills/Greystone/Audio/Recovery'
cue=u.load_asset('/Game/ParagonGreystone/Audio/Cues/Greystone_Effort_Ability_Ultimate_Rebirth')
clips=[]
for row in recipe['segments']:
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=row['file'],destination_path=dest,destination_name=row['name'],automated=True,replace_existing=True,save=True))
 u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert task.imported_object_paths
 a=u.load_asset(dest+'/'+row['name']);assert abs(a.duration-row['duration'])<.001
 a.set_editor_properties(dict(looping=False,volume=cue.volume_multiplier,sound_class_object=cue.sound_class_object,
     loading_behavior=u.SoundWaveLoadingBehavior.FORCE_INLINE))
 assert u.EditorAssetLibrary.save_loaded_asset(a,False);clips.append(a)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
# 4200/1.43 ~= the former 2500/.85 cm/s; allow about 60ms for the final physical floor contact.
d.set_editor_properties(dict(resolve_voice=clips[0],recovery_landing_voice=clips[1],recovery_sky_height=4200.,recovery_fall_duration=1.43))
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
recipe.update(height_cm=d.recovery_sky_height,move_seconds=d.recovery_fall_duration,resolve_voice=d.resolve_voice.get_path_name(),landing_voice=d.recovery_landing_voice.get_path_name(),voice_volume=d.skill_voice_volume)
if d.skill_attenuation:
 settings=d.skill_attenuation.attenuation
 recipe['attenuation']=dict(shape=str(settings.attenuation_shape_extents),falloff=settings.falloff_distance,enabled=settings.attenuate)
(out/'configuration.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('RECOVERY_ROAR_SYNC_CONFIGURED')
