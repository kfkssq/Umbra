"""Measured Rogue cadence and central footstep routing; no gameplay speed or vendor edits."""
import unreal as u,json,time,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/RogueLocomotion'/('Configuration_'+time.strftime('%Y%m%d_%H%M%S'));out.mkdir(parents=True)
abp=u.load_asset('/Game/Characters/Rogue/ABP_RogueBowDown')
library=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
for a in [abp,library]:
    path=a.get_path_name().split('.')[0]
    file=root/('Content'+path.removeprefix('/Game')+'.uasset')
    shutil.copy2(file,out/file.name)
assert u.UmbraRogueLocomotionLibrary.configure_speed_blend(abp)
ad=u.get_default_object(abp.generated_class())
ad.set_editor_properties(dict(source_run_speed=775.,full_stride_speed=180.))
u.BlueprintEditorLibrary.compile_blueprint(abp)
assert u.EditorAssetLibrary.save_loaded_asset(abp,False)
rows=list(library.events)
existing=[e for e in rows if e.event==u.UmbraAudioEvent.FOOTSTEP and str(e.match.character_type)=='Sparrow']
assert len(existing)<=1,'Ambiguous Rogue footstep rows'
if existing:
    entry=existing[0]
else:
    # Reuse the project's existing footstep palette. Timbre is a user-audition item.
    source=next(e for e in rows if e.event==u.UmbraAudioEvent.FOOTSTEP and str(e.match.character_type)=='Player.Greystone')
    entry=source.copy()
    match=entry.match.copy();match.set_editor_property('character_type','Sparrow');entry.set_editor_property('match',match)
    entry.set_editor_properties(dict(volume=.4,pitch_min=.98,pitch_max=1.04,cooldown=.065,global_cooldown=0.,probability=1.))
    rows.append(entry)
library.set_editor_property('events',rows)
assert u.EditorAssetLibrary.save_loaded_asset(library,False)
report={'result':'saved','reference_speed_cm_s':775,'full_stride_speed_cm_s':180,
        'footstep_match':str(entry.match),'sounds':[s.get_path_name() for s in entry.sounds],
        'volume':entry.volume,'foot_contact_thresholds_changed':False,'backup':str(out),
        'graph':u.UmbraSkillEditorLibrary.describe_sparrow_combat_animation(abp,None)}
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
(root/'Saved/RogueLocomotion/configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log('ROGUE_LOCOMOTION_CONFIGURED')
u.SystemLibrary.quit_editor()
