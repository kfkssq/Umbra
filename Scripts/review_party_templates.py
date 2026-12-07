"""Render existing Fantasy GUI templates for user selection; never save assets."""
import unreal as u
import json
import time
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'PartyTemplateReview' / 'CompleteTemplates'
out.mkdir(parents=True, exist_ok=True)
base = '/Game/Asset/fantasy_gui_4/widgets/'
paths = [
    'templates/nameplates/W_Nameplate_1',
    'templates/nameplates/W_Nameplate_2',
    'templates/nameplates/W_Nameplate_3',
    'templates/nameplates/W_Nameplate_4',
    'templates/nameplates/W_NameplateSmall_1',
    'templates/nameplates/W_NameplateSmall_2',
    'templates/nameplates/W_NameplateSmall_3',
    'templates/nameplates/W_NameplateSmall_4',
    'templates/nameplates/W_NameplateSmall_5',
    'templates/nameplates/W_NameplateSmall_6',
    'sample_windows/W_Window_GameView',
    'sample_windows/W_Window_Nameplates',
    'sample_windows/W_Window_Character_Select',
]
report = []
for path in paths:
    bp = u.load_asset(base + path)
    name = path.rsplit('/', 1)[-1]
    size = u.Vector2D(1920, 1080) if path.startswith('sample') else u.Vector2D(640, 240)
    ok = bool(bp) and u.UmbraSkillEditorLibrary.render_service_screen(bp, str(out / (name + '.png')), size)
    widgets = u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp) if bp else []
    report.append({'asset': base + path, 'rendered': ok, 'widgets': [{'name': w.get_name(), 'class': w.get_class().get_path_name()} for w in widgets]})
(out / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
# Initial draws queue material/shader resources. Render again after editor frames
# have processed them rather than presenting fallback checkerboards as the art.
started = time.monotonic()
def redraw(dt):
    if time.monotonic() - started < 20:
        return
    for path in paths:
        bp = u.load_asset(base + path)
        name = path.rsplit('/', 1)[-1]
        size = u.Vector2D(1920, 1080) if path.startswith('sample') else u.Vector2D(640, 240)
        u.UmbraSkillEditorLibrary.render_service_screen(bp, str(out / (name + '.png')), size)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(redraw)
