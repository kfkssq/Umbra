"""Dedicated UE 5.8 session. Narrow mobile-core authoring; preserves current resource costs."""
import unreal as u
import json, os
from pathlib import Path
E=u.EditorAssetLibrary; L=u.UmbraSkillEditorLibrary
out=Path(u.Paths.project_saved_dir())/'RogueMobile';out.mkdir(exist_ok=True)
def load(p):
    a=u.load_asset(p);assert a,p;return a
def backup(a):
    p='/Game/Characters/Rogue/Review/RollbackMobileCore/'+a.get_name()
    if not E.does_asset_exist(p):assert E.duplicate_asset(a.get_path_name().split('.')[0],p);assert E.save_asset(p,False)
def export(a,name):
    t=u.AssetExportTask();t.object=a;t.filename=str(out/(name+'.copy'));t.automated=True;t.prompt=False
    assert u.Exporter.run_asset_export_task(t)
bp=load('/Game/Characters/Rogue/BP_Sparrow');cdo=u.get_default_object(bp.generated_class());backup(bp)
old=cdo.mesh.anim_class.get_path_name().split('.')[0]
dest='/Game/Characters/Rogue/Review/ABP_SparrowMobileCore'
report={'anim_before':old,'resource_policy':'preserve current asset costs (user correction)','skills':{}}
if old!=dest:export(load(old),'Sparrow-current-before-mobile')
export(load('/Game/Blueprints/Player/Greystone_AnimBlueprint'),'Greystone-current-reference')
spaces=[]
base='/Game/ParagonSparrow/Characters/Heroes/Sparrow/Animations/'
for phase,suffix in [('Start','_Start'),('Run',''),('Stop','_Stop')]:
    p='/Game/Characters/Rogue/Review/BS_MobileBow'+phase
    if E.does_asset_exist(p):space=load(p)
    else:
        space=L.create_bow_direction_space([load(base+'Jog_'+d+suffix) for d in ['Bwd','Left','Fwd','Right','Bwd']],p)
        assert space;assert E.save_loaded_asset(space,False)
    spaces.append(space)
if E.does_asset_exist(dest):abp=load(dest)
else:
    abp=E.duplicate_asset(old,dest);assert abp
    ok=L.configure_bow_mobile_graph(abp,*spaces)
    export(abp,'Sparrow-mobile-attempt')
    assert ok,'mobile graph authoring/compile failed'
    assert E.save_loaded_asset(abp,False)
raise_lower=load('/Game/Skills/Rogue/A_BasicBowOfficial')
for name in ['RapidFire','PenetratingShot']:
    d=load('/Game/Skills/Rogue/DA_'+name);backup(d);cost=d.resource_cost
    path='/Game/Skills/Rogue/AM_'+name+'_Mobile'
    m=load(path) if E.does_asset_exist(path) else E.duplicate_asset(d.montage.get_path_name().split('.')[0],path)
    assert m
    penetrating=name=='PenetratingShot'
    assert L.configure_bow_phase_montage(m,raise_lower,load(base+'RMB_Drawback'),load(base+('RMB_Fire' if penetrating else 'Primary_Fire_Fast')),penetrating)
    assert E.save_loaded_asset(m,False)
    d.set_editor_properties(dict(montage=m,cast_while_moving=True,mobile_cast_move_speed_multiplier=1.,use_bow_phase_timeline=True,
        bow_prepare_seconds=.22,bow_draw_seconds=.63125 if penetrating else .093333,bow_release_seconds=.135417 if penetrating else .038667,
        bow_recover_seconds=.166667 if penetrating else .108,bow_min_draw_seconds=.35 if penetrating else .12,
        bow_min_release_seconds=.12 if penetrating else .06,bow_min_recover_seconds=.06 if penetrating else .02,bow_hold_seconds=.25))
    assert d.resource_cost==cost
    assert E.save_loaded_asset(d,False)
    report['skills'][name]={'resource_cost':d.resource_cost,'arrows':d.arrow_count,'cooldown':d.cooldown_seconds,'montage':m.get_path_name(),'timeline':True}
    (out/(name+'-mobile.txt')).write_text(L.describe_sparrow_combat_animation(abp,m),encoding='utf8')
cdo.mesh.set_anim_instance_class(abp.generated_class());assert E.save_loaded_asset(bp,False)
export(abp,'Sparrow-mobile-final')
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
