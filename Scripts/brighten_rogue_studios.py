"""Increase Rogue studio key/fill lighting while preserving framing and capture plumbing."""
import unreal as u
import json, shutil, time
from pathlib import Path
project = Path(u.Paths.project_dir()).resolve()
out = project/'Saved/RogueStudioLighting'/time.strftime('%Y%m%d_%H%M%S')
out.mkdir(parents=True)
sub = u.get_engine_subsystem(u.SubobjectDataSubsystem)
lib = u.SubobjectDataBlueprintFunctionLibrary

def components(bp):
    result = {}
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        obj = lib.get_object_for_blueprint(lib.get_data(h), bp)
        if isinstance(obj, u.SceneComponent): result[obj.get_name().removesuffix('_GEN_VARIABLE')] = obj
    return result

report = {'reference': {}, 'changes': [], 'backup': str(out)}
for name in ('BP_HerorPortraitCapture', 'BP_CharacterFullBodyPreview'):
    bp = u.load_asset('/Game/UI/HeroPortrait/'+name)
    report['reference'][name] = {n: {'intensity': c.intensity, 'position': str(c.relative_location), 'units': str(c.intensity_units)} for n,c in components(bp).items() if isinstance(c, u.PointLightComponent)}

levels = {}
for kind in ('Portrait','FullBody'):
    path = '/Game/Characters/Rogue/UI/BP_Rogue'+kind+'Studio'
    bp = u.load_asset(path)
    file = project/('Content'+path.removeprefix('/Game')+'.uasset')
    shutil.copy2(file, out/file.name)
    cs = components(bp)
    levels[kind] = {}
    for name, factor in [('KeyLight',1.4),('FillLight',1.6)]:
        light = cs[name]
        before = light.intensity
        after = round(before*factor, 2)
        light.set_editor_property('intensity', after)
        levels[kind][name] = after
        report['changes'].append({'studio':kind,'light':name,'before':before,'after':after})
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp, False)
    for name, value in levels[kind].items(): assert abs(components(bp)[name].intensity-value)<.01

# Update the saved workbench's intensity overrides too, so a later publish keeps this pass.
map_path = '/Game/Characters/Rogue/Maps/L_RogueStudioWorkbench'
map_file = project/'Content/Characters/Rogue/Maps/L_RogueStudioWorkbench.umap'
shutil.copy2(map_file, out/map_file.name)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.load_level(map_path)
actors = u.get_editor_subsystem(u.EditorActorSubsystem)
for kind, values in levels.items():
    for name,value in values.items():
        actor=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Tune_Rogue_'+kind)
        light=next(c for c in actor.get_components_by_class(u.PointLightComponent) if c.get_name()==name)
        light.set_editor_property('intensity',value)
assert level.save_current_level()
report['result']='saved'
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
(project/'Saved/RogueStudioLighting/latest.json').write_text(json.dumps(report,indent=2),encoding='utf8')
source=(project/'Scripts/verify_portrait_character_switch.py').read_text(encoding='utf8')
source=source.replace("'PortraitSwitchRegression'", "'RogueStudioLighting/PIE'")
source=source.replace("sample('rogue_after_switch')", "sample('rogue_after_switch'); u.SystemLibrary.execute_console_command(world, 'Shot SHOWUI filename=\"' + (out/'rogue-hud.png').resolve().as_posix() + '\" -nosuffix')")
exec(compile(source,'verify_rogue_lighting.py','exec'),{})
