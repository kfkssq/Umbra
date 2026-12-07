"""UE-only targeted motion and static cooldown configuration; preserves user HUD geometry and other tuning."""
import unreal as u, os, json
assets=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools();matlib=u.MaterialEditingLibrary
root='/Game/Skills/Greystone';animroot='/Game/ParagonGreystone/Characters/Heroes/Greystone/Animations/'
def load(path):
    obj=u.load_asset(path);assert obj,path;return obj
def save(obj):assert assets.save_loaded_asset(obj,False)
report={}
assert u.UmbraSkillEditorLibrary.configure_static_progress_ui()
bar=load('/Game/UI/Skills/WBP_SkillBar');u.BlueprintEditorLibrary.compile_blueprint(bar);save(bar)

def set_montage(name,animation,loops):
    montage=load(root+'/AM_'+name)
    tracks=list(montage.get_editor_property('slot_anim_tracks'));tracks[0].set_editor_property('slot_name','UpperBody')
    track=tracks[0].get_editor_property('anim_track');segments=list(track.get_editor_property('anim_segments'))
    segments[0].set_editor_properties(dict(anim_reference=animation,anim_start_time=0.,anim_end_time=animation.get_play_length(),looping_count=loops,anim_play_rate=1.))
    track.set_editor_property('anim_segments',segments);tracks[0].set_editor_property('anim_track',track)
    montage.set_editor_property('slot_anim_tracks',tracks)
    assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,animation,loops)
    save(montage)
    assert montage.get_play_length()>3.7 if name=='SwordStorm' else montage.get_play_length()>4.
    report[name]={'animation':animation.get_path_name(),'montage_length':montage.get_play_length(),'loops':loops}
    return montage

storm=load(root+'/DA_SwordStorm')
set_montage('SwordStorm',load(animroot+'Ability_E'),3)
storm.set_editor_properties(dict(play_rate=1.2,strike_time=.48));save(storm)
source=load(animroot+'Ability_Ultimate');path=root+'/A_StoneRecovery_Slam'
slam=load(path) if assets.does_asset_exist(path) else assets.duplicate_asset(animroot+'Ability_Ultimate',path)
assert u.UmbraSkillEditorLibrary.scale_skill_root_height(source,slam,220.)
save(slam);set_montage('StoneRecovery',slam,1)
recovery=load(root+'/DA_StoneRecovery');recovery.set_editor_property('strike_time',3.333333);save(recovery)
report['root_samples']=[{'t':t,'root':str(u.AnimationLibrary.get_bone_pose_for_time(slam,'root',t,False))} for t in [1.1,2.3,3.1,3.333333,3.6]]
report['cooldown_fill']='Pb_Cooldown / native static texture'
with open(os.path.join(u.Paths.project_saved_dir(),'SkillPrototype','refinement-assets.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
u.log('GREYSTONE_REFINEMENT_ASSETS_PASSED')
