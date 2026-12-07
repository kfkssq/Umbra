"""Explicit presentation migration. Run with the associated UE Editor; never rewrites skill definitions."""
import unreal as u,json,traceback,hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/CharacterMenuPolish'
out.mkdir(exist_ok=True)
r={'scrollbars':[],'slots':[]}
try:
    protected=['Content/Skills/Rogue/DA_RapidFire.uasset','Content/Skills/Rogue/DA_PenetratingShot.uasset',
               'Content/Characters/Rogue/UI/BP_RoguePortraitStudio.uasset','Content/Characters/Rogue/UI/BP_RogueFullBodyStudio.uasset']
    before={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in protected}
    assert u.UmbraSkillEditorLibrary.polish_character_menu()
    source=u.load_asset('/Game/UI/CharacterMenu/AttributeMenu/WBP_AttributeMenu')
    scroll=next(w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(source) if isinstance(w,u.ScrollBox) and w.get_name()=='HeroInfo')
    style=scroll.get_editor_property('widget_bar_style');thickness=scroll.get_editor_property('scrollbar_thickness')
    for path in u.EditorAssetLibrary.list_assets('/Game/UI',True,False):
        bp=u.load_asset(path)
        if not isinstance(bp,u.WidgetBlueprint):continue
        changed=False
        for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
            if isinstance(w,u.ScrollBox) and w.get_editor_property('orientation')==u.Orientation.ORIENT_VERTICAL:
                w.set_editor_property('widget_bar_style',style)
                w.set_editor_property('scrollbar_thickness',thickness)
                r['scrollbars'].append([path,w.get_name()]);changed=True
        if changed:assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
    # Every actual slot instance keeps the warrior-approved presentation parameters and green variant.
    for path in ['/Game/UI/Skills/WBP_SkillSlot','/Game/UI/Skills/WBP_SkillBar']:
        bp=u.load_asset(path);items=list(u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp))
        default=u.get_default_object(bp.generated_class())
        if isinstance(default,u.UmbraSkillSlotWidget):items.append(default)
        changed=False
        for w in items:
            if isinstance(w,u.UmbraSkillSlotWidget):
                w.set_editor_property('enable_refined_frame',True)
                r['slots'].append(w.get_path_name());changed=True
        if changed:assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
    warrior=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class())
    rogue_bp=u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState')
    rogue=u.get_default_object(rogue_bp.generated_class());slots=list(rogue.initial_skill_slots)
    r['utility_keys']=[]
    for i in [6,7]:
        slots[i].set_editor_property('key_label',warrior.initial_skill_slots[i].key_label)
        r['utility_keys'].append(str(slots[i].key_label))
    rogue.set_editor_property('initial_skill_slots',slots)
    u.BlueprintEditorLibrary.compile_blueprint(rogue_bp)
    assert u.EditorAssetLibrary.save_loaded_asset(rogue_bp,False)
    after={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in protected}
    assert before==after,'Protected gameplay/studio assets changed'
    r['protected_hashes']=after;r['result']='passed'
except Exception:r.update(result='failed',error=traceback.format_exc())
finally:
    (out/'configuration.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
    u.SystemLibrary.quit_editor()
