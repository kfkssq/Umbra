"""Promote the reviewed incremental graph, then run real-input combat regression."""
import unreal as u,json,traceback,hashlib,os
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/RogueOfficialBaseline';r={}
try:
 baseline=json.loads((out/'configuration.json').read_text())
 target='Content/Characters/Rogue/BP_Sparrow.uasset'
 assert hashlib.sha256((root/target).read_bytes()).hexdigest()==baseline['baseline_hashes'][target],'Player asset changed concurrently'
 E=u.EditorAssetLibrary;path='/Game/Characters/Rogue/ABP_SparrowLocomotion'
 assert not E.does_asset_exist(path),'Final asset already exists; inspect before replacing'
 bp=E.duplicate_asset('/Game/Characters/Rogue/Review/ABP_SparrowCalibratedTravel',path);assert bp
 assert E.save_loaded_asset(bp,False)
 player=u.load_asset('/Game/Characters/Rogue/BP_Sparrow');c=u.get_default_object(player.generated_class())
 r['before']=c.mesh.anim_class.get_path_name();c.mesh.set_anim_instance_class(bp.generated_class())
 u.BlueprintEditorLibrary.compile_blueprint(player);assert E.save_loaded_asset(player,False)
 r.update(status='promoted_pending_combat_regression',after=c.mesh.anim_class.get_path_name())
 (out/'promotion.json').write_text(json.dumps(r,indent=2),encoding='utf8')
except Exception:
 r.update(status='failed',error=traceback.format_exc());(out/'promotion.json').write_text(json.dumps(r,indent=2),encoding='utf8');u.log_error(r['error']);u.SystemLibrary.quit_editor()
else:
 os.environ['UMBRA_ROGUE_CAPTURE_ROOT']='RogueOfficialBaseline'
 os.environ['UMBRA_ROGUE_FPS']='0'
 os.environ['UMBRA_ROGUE_SPLIT_LOCOMOTION_CHECKS']='1'
 script=root/'Scripts/smoke_rogue_official_animation.py'
 exec(compile(script.read_text(encoding='utf-8-sig'),str(script),'exec'),globals())
