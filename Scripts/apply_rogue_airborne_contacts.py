"""Promote the reviewed contact candidate; only the formal dash montage reference changes."""
import unreal as u,json,math
from pathlib import Path
E=u.EditorAssetLibrary;out=Path(u.Paths.project_saved_dir()).resolve()/'RogueAirborneRepair_20261207'
e=json.loads((out/'Contact/PIE/evidence.json').read_text(encoding='utf8'));assert e['result']=='recorded'
rows=[r for r in e['samples'] if r['case']=='idle_dash'];idle=next(r for r in rows if .5<r['t']<.7)
floor=min(idle['bones'][n][2] for n in ['foot_l','foot_r'])
landing=[r for r in rows if 1.4<r['t']<1.56];assert len(landing)>=4
errors=[min(r['bones'][n][2] for n in ['foot_l','foot_r'])-floor for r in landing]
assert max(abs(x) for x in errors)<1.,errors
bp=E.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState');ps=u.get_default_object(bp.generated_class());sc=ps.survival_component
old=sc.get_editor_property('dash_montage');assert old.get_path_name()=='/Game/Characters/Rogue/Animation/AirborneEvade/AM_RogueAirborneEvade.AM_RogueAirborneEvade'
backup='/Game/Characters/Rogue/Review/AirborneRepairRollback_20261207/BP_SparrowPlayerState'
assert not E.does_asset_exist(backup),'Preserve original rollback snapshot'
b=E.duplicate_asset(bp.get_path_name().split('.')[0],backup);assert b and E.save_loaded_asset(b,False)
c=u.get_default_object(E.load_asset('/Game/Characters/Rogue/BP_Sparrow').generated_class())
sockets={}
for n in ['foot_l','foot_r']:
 socket=c.mesh.get_skeletal_mesh_asset().find_socket(n)
 sockets[n]=None if not socket else {k:str(socket.get_editor_property(k)) for k in ['bone_name','relative_location','relative_rotation']}
new=E.load_asset('/Game/Characters/Rogue/Animation/AirborneRepair/AM_Airborne_Contact');assert new
sc.set_editor_property('dash_montage',new);u.BlueprintEditorLibrary.compile_blueprint(bp);assert E.save_loaded_asset(bp,False)
(out/'application.json').write_text(json.dumps({'result':'applied_pending_formal60','old':old.get_path_name(),'new':new.get_path_name(),'backup':backup,'contact_marker_socket_metadata':sockets,'candidate_landing_max_error_cm':max(abs(x) for x in errors)},indent=2),encoding='utf8')
