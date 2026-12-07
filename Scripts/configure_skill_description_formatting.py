"""Only restore the approved circle, simplify requested copy and add numeric rich-text presenters."""
import unreal as u,json,hashlib,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SkillDescriptionFormatting';out.mkdir(exist_ok=True)
backup=out/datetime.datetime.now().strftime('before_%Y%m%d_%H%M%S');backup.mkdir()
paths=['UI/Skills/WBP_SkillTree','UI/Skills/WBP_SkillTooltip'];report={'before':{}}
for name in paths:
 p=root/'Content'/(name+'.uasset');shutil.copy2(p,backup/p.name);report['before'][name]=hashlib.sha256(p.read_bytes()).hexdigest()
def widgets(bp):return {w.get_name():w for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(bp)}
def rich(ws,source,name):
 r=ws.get(name)
 if not r:r=u.new_object(u.UmbraSkillDescription,outer=source.get_outer(),name=name);source.get_parent().add_child(r)
 style=u.TextBlockStyle();style.set_editor_property('font',source.font);style.set_editor_property('color_and_opacity',source.color_and_opacity)
 r.set_default_text_style(style);r.set_decorators([u.UmbraSkillDescriptionDecorator]);r.set_auto_wrap_text(True);r.set_visibility(u.SlateVisibility.HIT_TEST_INVISIBLE)
 source.set_visibility(u.SlateVisibility.COLLAPSED)
 return r
bp=u.load_asset('/Game/'+paths[0]);ws=widgets(bp)
ws['AntiqueRuneCircle'].set_color_and_opacity(u.LinearColor(.065,.035,.015,.38))
ws['ResetBranchesLabel'].set_text('重置');ws['BranchInteractionHint'].set_visibility(u.SlateVisibility.COLLAPSED)
source=ws['SelectedNodeType'];r=rich(ws,source,'SkillMetadata')
r.slot.set_position(source.slot.get_position());r.slot.set_size(source.slot.get_size());r.slot.set_z_order(source.slot.get_z_order())
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
bp=u.load_asset('/Game/'+paths[1]);ws=widgets(bp);r=rich(ws,ws['DescriptionText'],'RichDescription');r.set_editor_property('wrap_text_at',330)
assert u.UmbraSkillEditorLibrary.save_authored_widget(bp)
report.update(result='passed',backup=str(backup),circle_opacity=.38,assets=paths)
(out/'assets.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')

