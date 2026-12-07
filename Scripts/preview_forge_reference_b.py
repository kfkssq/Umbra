"""Render the approved forge layout at the reference size and 720p. Read-only."""
import unreal as u
from pathlib import Path
import time, json
out=Path(u.Paths.project_saved_dir()).resolve()/'ForgeReference'
bp=u.load_asset('/Game/UI/Forge/WBP_WeaponUpgrade')
assert bp
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=time.monotonic()
def tick(dt):
    if time.monotonic()-start<12:return
    try:
        for w,h in [(1920,1080),(1280,720)]:
            assert u.UmbraSkillEditorLibrary.render_service_screen(bp,str(out/('forge-b-'+str(w)+'.png')),u.Vector2D(w,h))
        (out/'render.json').write_text(json.dumps({'result':'passed','sizes':[[1920,1080],[1280,720]]}),encoding='utf8')
    except Exception as e:
        (out/'render.json').write_text(json.dumps({'result':'failed','error':str(e)}),encoding='utf8')
        u.log_error(str(e))
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
handle=u.register_slate_post_tick_callback(tick)
