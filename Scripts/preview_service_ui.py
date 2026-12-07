"""Render the actual saved Designer trees at two sizes. No asset writes."""
import unreal as u
from pathlib import Path
import json
import time

out = Path(u.Paths.project_saved_dir()).resolve() / 'ServiceUI'
out.mkdir(parents=True, exist_ok=True)
paths = ['/Game/UI/Shop/WBP_Shop', '/Game/UI/Forge/WBP_WeaponUpgrade', '/Game/UI/Skills/WBP_SkillTree']
assets = [u.load_asset(p) for p in paths]
assert all(assets)
u.EditorPythonScripting.set_keep_python_script_alive(True)
start = time.monotonic()
state = {'index': 0, 'results': []}

def tick(delta):
    if time.monotonic() - start < 12:
        return
    try:
        i = state['index']
        if i < 6:
            bp = assets[i % 3]
            size = (1440, 900) if i < 3 else (1280, 720)
            filename = out / (bp.get_name() + '_' + str(size[0]) + '.png')
            assert u.UmbraSkillEditorLibrary.render_service_screen(bp, str(filename), u.Vector2D(*size)), str(filename)
            state['results'].append(str(filename))
            state['index'] += 1
            return
        (out / 'render.json').write_text(json.dumps(state, indent=2), encoding='utf8')
    except Exception as e:
        (out / 'render_error.txt').write_text(str(e), encoding='utf8')
        u.log_error(str(e))
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

handle = u.register_slate_post_tick_callback(tick)
