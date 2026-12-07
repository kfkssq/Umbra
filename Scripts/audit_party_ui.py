"""Read-only audit of approved whole-template and current HUD/shop placement."""
import unreal as u, json
from pathlib import Path
paths = ['/Game/Asset/fantasy_gui_4/widgets/templates/nameplates/W_Nameplate_4',
 '/Game/Asset/fantasy_gui_4/widgets/templates/nameplates/W_EnemyIcon_1',
 '/Game/Asset/fantasy_gui_4/widgets/templates/progressbar/W_ProgressBar_Parent',
 '/Game/UI/HUD/WBP_CombatHUD', '/Game/UI/HeroPortrait/WBP_HeroPortrait',
 '/Game/UI/Shop/WBP_Shop', '/Game/Blueprints/Player/BP_UmbraPlayerState',
 '/Game/Characters/Rogue/BP_SparrowPlayerState']
data = {}
for path in paths:
    bp = u.load_asset(path)
    if not bp: continue
    cdo = u.get_default_object(bp.generated_class())
    row = {'defaults': {}, 'widgets': []}
    for prop in ['portrait_capture_class','dynamic_portrait_material','character_class_name']:
        try: row['defaults'][prop] = str(cdo.get_editor_property(prop))
        except: pass
    if isinstance(bp, u.WidgetBlueprint):
        row['behavior'] = u.UmbraSkillEditorLibrary.describe_template_behavior(bp)
        for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
            entry = {'name': w.get_name(), 'class': w.get_class().get_path_name(), 'parent': str(w.get_parent()), 'props': {}}
            for prop in ['brush','text','width_override','height_override','progress','percent','progress_bar_material','icon','icon_material','visibility']:
                try: entry['props'][prop] = str(w.get_editor_property(prop))
                except: pass
            if w.slot:
                for prop in ['layout_data','padding','size']:
                    try: entry['props']['slot_'+prop] = str(w.slot.get_editor_property(prop))
                    except: pass
            row['widgets'].append(entry)
    data[path] = row
out = Path(u.Paths.project_saved_dir())/'PartyTemplateReview'/'audit.json'
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
