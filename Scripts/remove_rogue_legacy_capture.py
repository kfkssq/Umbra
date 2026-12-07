"""Remove the inherited Greystone portrait rig only from the isolated Rogue map."""
import unreal as u,json,shutil,time
from pathlib import Path
assert '-run=' not in u.SystemLibrary.get_command_line().lower(), 'Use full UnrealEditor -ExecutePythonScript, not a commandlet'
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueParityRepair';out.mkdir(exist_ok=True)
map_path='/Game/Characters/Rogue/Maps/L_SparrowPrototype'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not level.is_in_play_in_editor()
assert level.load_level(map_path)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name()==map_path+'.L_SparrowPrototype',world.get_path_name()
legacy=u.load_class(None,'/Game/UI/HeroPortrait/BP_HerorPortraitCapture.BP_HerorPortraitCapture_C')
assert legacy
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
targets=[a for a in actors.get_all_level_actors() if a.get_class()==legacy]
if targets:
 source=root/'Content/Characters/Rogue/Maps/L_SparrowPrototype.umap'
 shutil.copy2(source,out/('L_SparrowPrototype-before-'+str(int(time.time()))+'.umap'))
 removed=[a.get_path_name() for a in targets]
 for a in targets:assert actors.destroy_actor(a)
 assert level.save_current_level()
else:removed=[]
(out/'legacy-capture-removal.json').write_text(json.dumps({'map':map_path,'removed':removed},indent=2),encoding='utf8')
