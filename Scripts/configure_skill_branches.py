"""Opt in the two Greystone definitions and extend the existing skill tree in UE Editor."""
import unreal as u
import json, hashlib, shutil, datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/SkillBranches'/datetime.datetime.now().strftime('author_%Y%m%d_%H%M%S')
out.mkdir(parents=True)
paths=['Skills/Greystone/DA_BreachSlash','Skills/Greystone/DA_SwordStorm','UI/Skills/WBP_SkillTree']
report={'before':{},'after':{},'assets':paths}
for path in paths:
    source=root/'Content'/(path+'.uasset')
    report['before'][path]=hashlib.sha256(source.read_bytes()).hexdigest()
    shutil.copy2(source,out/source.name)
for path in paths[:2]:
    asset=u.load_asset('/Game/'+path)
    assert asset and asset.use_level_damage
    asset.set_editor_property('enable_branches',True)
    assert u.EditorAssetLibrary.save_loaded_asset(asset)
assert u.UmbraSkillEditorLibrary.configure_greystone_branches()
bp=u.load_asset('/Game/'+paths[2])
widgets={w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
for name in ('SelectedSkillLevel','HeaderLevel','LearnSkillButton'):
    if name in widgets:widgets[name].set_tool_tip_text('')
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
assert 'ResetBranchesButton' in widgets
for i in range(2):
    for k in range(1,6):
        assert widgets['BranchIcon_%d_%d'%(i,k)].brush.resource_object
        assert widgets['NodeCaption_%d_%d'%(i,k)].get_text()
for path in paths:
    report['after'][path]=hashlib.sha256((root/'Content'/(path+'.uasset')).read_bytes()).hexdigest()
report['result']='passed'
(out/'result.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('SKILL_BRANCHES_AUTHORING_PASSED '+str(out))
