"""Fresh-process readback only: persisted nav paths, no rebuild and no asset saves."""
import unreal as u,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonCameraNavigation'
r={}
try:
    prior=json.loads((out/'report.json').read_text(encoding='utf8'));assert prior['result']=='passed'
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(prior['map'])
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
    assert not any(a.actor_has_tag('UmbraCameraTestFixture') for a in actors),'Test fixture was saved'
    r['volumes']=sum(isinstance(a,u.NavMeshBoundsVolume) for a in actors)
    r['nav_data']=[dict(name=a.get_name(),generation=str(a.get_editor_property('runtime_generation'))) for a in actors if isinstance(a,u.RecastNavMesh)]
    r['paths']=[]
    for row in prior['paths']:
        path=u.NavigationSystemV1.find_path_to_location_synchronously(world,u.Vector(*row['start']),u.Vector(*row['end']))
        valid=bool(path and path.is_valid());partial=bool(path and path.is_partial())
        r['paths'].append(dict(valid=valid,partial=partial))
        assert valid==row['valid'] and partial==row['partial'],'Saved navigation differs from built data'
    r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc());u.log_error(r['error'])
(out/'readback.json').write_text(json.dumps(r,indent=2),encoding='utf8')
