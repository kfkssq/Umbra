"""Scoped identity text/crop update; preserve source images, studio rigs and Designer layout."""
import unreal as u, json, hashlib, traceback
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/IdentityUISync';out.mkdir(exist_ok=True)
report={'changed_widgets':[], 'maps':[], 'states':[]}
try:
    bp=u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState')
    state=u.get_default_object(bp.generated_class())
    preserved={p:str(state.get_editor_property(p)) for p in ['character_portrait','portrait_capture_class','full_body_preview_class','dynamic_portrait_material']}
    state.set_editor_property('character_display_name','Sparrow')
    # Original 190x246 hood portrait: tighter head/shoulders framing, no image rewrite.
    state.set_editor_property('character_portrait_uv',u.Vector4(24/190,8/246,143/190,175/246))
    u.BlueprintEditorLibrary.compile_blueprint(bp)
    assert u.EditorAssetLibrary.save_loaded_asset(bp,False)
    state=u.get_default_object(bp.generated_class())
    assert preserved=={p:str(state.get_editor_property(p)) for p in preserved}
    report['portrait_preserved']=preserved
    report['portrait_uv']=str(state.get_editor_property('character_portrait_uv'))
    report['source_sha256']=hashlib.sha256((root/'SourceArt/Rogue/FabSparrowHoodPortrait.png').read_bytes()).hexdigest()

    merchant_path='/Game/Blueprints/Services/BP_GideonMerchant'
    merchant=u.load_asset(merchant_path)
    u.get_default_object(merchant.generated_class()).set_editor_property('display_name','行商')
    u.BlueprintEditorLibrary.compile_blueprint(merchant)
    assert u.EditorAssetLibrary.save_loaded_asset(merchant,False)
    def renamed(text):
        return text.replace('Gideon · 星术行商','行商').replace('庇护所商人','行商').replace('商人','行商')
    for path in u.EditorAssetLibrary.list_assets('/Game/UI',True,False):
        # Only authored service text, never re-run a layout authoring pass.
        if not any(part in path for part in ['/Shop/','/Dialogue/','/Forge/']):continue
        asset=u.load_asset(path)
        if not isinstance(asset,u.WidgetBlueprint):continue
        changes=[]
        for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(asset):
            if isinstance(w,u.TextBlock):
                old=str(w.get_text());new=renamed(old)
                if old!=new:w.set_text(new);changes.append([w.get_name(),old,new])
        if changes:
            assert u.UmbraSkillEditorLibrary.save_authored_widget(asset)
            report['changed_widgets'].append({'asset':path,'changes':changes})
    registry=u.AssetRegistryHelpers.get_asset_registry()
    refs=u.EditorAssetLibrary.find_package_referencers_for_asset(merchant_path,False)
    maps=set(['/Game/Maps/L_Prototype','/Game/Characters/Rogue/Maps/L_SparrowPrototype'])
    for ref in refs:
        if any(str(a.asset_class_path.asset_name)=='World' for a in registry.get_assets_by_package_name(ref)):maps.add(str(ref))
    level=u.get_editor_subsystem(u.LevelEditorSubsystem)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    for path in sorted(maps):
        assert level.load_level(path)
        rows=[];changed=False
        for a in actors.get_all_level_actors():
            if isinstance(a,u.UmbraServiceActor) and a.get_class()==merchant.generated_class():
                old=str(a.get_editor_property('display_name'))
                if old!='行商':a.set_editor_property('display_name','行商');changed=True
                rows.append({'actor':a.get_actor_label(),'before':old,'after':str(a.get_editor_property('display_name'))})
        if changed:assert level.save_current_level()
        report['maps'].append({'map':path,'saved':changed,'merchants':rows})
    report['result']='passed'
except Exception:
    report.update(result='failed',error=traceback.format_exc())
finally:
    (out/'configuration.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    u.SystemLibrary.quit_editor()
