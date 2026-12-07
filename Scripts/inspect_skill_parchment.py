import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillPages';out.mkdir(parents=True,exist_ok=True)
result={}
for path in ['/Game/UI/CharacterMenu/WBP_CharacterMenu','/Game/UI/CharacterMenu/AttributeMenu/WBP_AttributeMenu','/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo']:
    bp=u.load_asset(path);rows=[]
    for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
        r={'name':w.get_name(),'type':w.get_class().get_name()}
        if isinstance(w,u.Image):
            b=w.brush;r['texture']=b.resource_object.get_path_name() if b.resource_object else '';r['color']=str(w.color_and_opacity);r['brush']=str(b)
        if isinstance(w.slot,u.CanvasPanelSlot):r['slot']=str(w.slot.get_layout())
        if isinstance(w,u.SizeBox):r['size']=[w.width_override,w.height_override]
        if isinstance(w,u.Image) or w.get_name() in ['SkillTreeView','SkillsPage','MainPageSwitcher','HorizontalBox_0'] or isinstance(w,u.SizeBox):rows.append(r)
    result[path]=rows
(out/'inspection.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
