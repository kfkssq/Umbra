"""Revise existing menus through the associated Unreal Editor, retaining asset identities."""
import unreal as u
import json, hashlib
from pathlib import Path

root=Path(u.Paths.project_dir()).resolve()
out=root/'Saved/CharacterInventory';out.mkdir(parents=True,exist_ok=True)
source=root/'SourceAssets/DrummyfishFantasyRPGIcons2/icon_moneygold_transparent.png'
tasks=[]
# The original pack asset keeps provenance; the existing shared currency texture keeps all references.
for folder,name in [('/Game/Asset/DrummyfishFantasyRPGIcons2','icon_moneygold'),('/Game/Items/Currency','T_GoldPile')]:
    task=u.AssetImportTask()
    task.set_editor_properties(dict(filename=str(source),destination_path=folder,destination_name=name,
        automated=True,replace_existing=True,save=True))
    tasks.append(task)
u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for path in ['/Game/Asset/DrummyfishFantasyRPGIcons2/icon_moneygold','/Game/Items/Currency/T_GoldPile']:
    texture=u.load_asset(path);assert isinstance(texture,u.Texture2D),path
    texture.set_editor_properties(dict(lod_group=u.TextureGroup.TEXTUREGROUP_UI,mip_gen_settings=u.TextureMipGenSettings.TMGS_NO_MIPMAPS,srgb=True))
    assert u.EditorAssetLibrary.save_loaded_asset(texture,False)
assert u.UmbraSkillEditorLibrary.revise_character_inventory_ui()
state=u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState')
u.get_default_object(state.generated_class()).set_editor_property('character_class_name','战士')
u.BlueprintEditorLibrary.compile_blueprint(state)
assert u.EditorAssetLibrary.save_loaded_asset(state,False)
report={}
for path in ['/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo','/Game/UI/CharacterMenu/AttributeMenu/WBP_AttributeMenu',
    '/Game/UI/CharacterMenu/WBP_CharacterMenu','/Game/UI/Shop/WBP_Shop','/Game/UI/Forge/WBP_WeaponUpgrade','/Game/UI/Tooltip/WBP_ItemTooltip']:
    bp=u.load_asset(path);assert bp and bp.generated_class()
    report[path]=u.UmbraSkillEditorLibrary.describe_widget(bp)
(out/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
provenance=dict(author='drummyfish',source='https://opengameart.org/content/fantasy-rpg-icons-2',license='CC0 1.0',
    download='https://opengameart.org/sites/default/files/fantasy_rpg_icons_2.zip',
    source_file=str(source.relative_to(root)),sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    archive_sha256=hashlib.sha256(source.with_name('fantasy_rpg_icons_2.zip').read_bytes()).hexdigest(),
    asset='/Game/Asset/DrummyfishFantasyRPGIcons2/icon_moneygold',shared_currency_asset='/Game/Items/Currency/T_GoldPile',
    original_sha256=hashlib.sha256(source.with_name('icon_moneygold.png').read_bytes()).hexdigest(),
    modifications='Built-in image_gen background extraction, transparent alpha, enlarged painted derivative. Existing shared currency texture reimported through Unreal.',
    prompt='Use case: background-extraction. Edit this CC0 hand-painted fantasy RPG gold currency icon. Remove only the dark square background, making it fully transparent alpha. Preserve the composition, overlapping gold coins, embossed engraving, warm gold color and hand-painted style. Clean crisp silhouette readable at 24-32 px. No new objects, no text, no surrounding shadow, no checkerboard baked into image. Keep coins centered, almost filling square with a narrow safe margin. Output production transparent PNG.',
    references=['https://bg3.wiki/wiki/Gold','https://www.gamepressure.com/originalsinii/interface/z491a9'])
(root/'Docs/CharacterInventoryIconSource.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf8')
u.log('CHARACTER_INVENTORY_REVISION_SAVED')
