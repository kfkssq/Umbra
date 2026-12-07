import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillColumns';out.mkdir(parents=True,exist_ok=True)
data={}
for path in ['/Game/UI/Skills/WBP_SkillSlot','/Game/UI/CharacterMenu/AttributeMenu/WBP_HeroInfo','/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatInfo','/Game/Asset/fantasy_gui_4/widgets/templates/item/W_Item_Slot','/Game/UI/CharacterMenu/AttributeMenu/WBP_CombatStatEntry']:
    bp=u.load_asset(path);rows=[]
    if not bp:continue
    for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp):
        row={'name':w.get_name(),'type':w.get_class().get_name()}
        if isinstance(w,(u.Image,u.Border)):
            b=w.brush if isinstance(w,u.Image) else w.background;row['brush']=str(b);row['texture']=b.resource_object.get_path_name() if b.resource_object else ''
        elif isinstance(w,u.TextBlock):row['text']=str(w.get_text());row['font']=str(w.font)
        elif isinstance(w,u.UserWidget):row['class']=w.get_class().get_path_name()
        else:continue
        rows.append(row)
    data[path]=rows
(out/'materials.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()
