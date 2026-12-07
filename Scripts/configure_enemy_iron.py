"""Apply approved enemy iron frames and explicitly undo the accidental hero-health restyle."""
import unreal as u
import hashlib, json
from pathlib import Path
def main():
 root=Path(u.Paths.project_content_dir()).resolve()/'UI'
 out=Path(u.Paths.project_saved_dir()).resolve()/'EnemyIronUI';out.mkdir(exist_ok=True)
 def hashes():
  return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*.uasset')}
 before=hashes()
 assert u.UmbraSkillEditorLibrary.restore_hero_health_bar_style(), 'Hero health restore failed'
 hero_hash=hashes()['HUD/WBP_PlayerHealthBar.uasset']
 assert u.UmbraSkillEditorLibrary.configure_static_progress_ui(), 'Enemy style failed'
 assert hashes()['HUD/WBP_PlayerHealthBar.uasset']==hero_hash, 'Enemy authoring changed hero health'
 after=hashes()
 changed=[p for p in after if before.get(p)!=after[p]]
 allowed={'Enemy/WBP_EnemyHealthBar_01.uasset','HUD/WBP_EnemyTargetPanel.uasset','HUD/WBP_PlayerHealthBar.uasset'}
 assert set(changed)<=allowed, changed
 find=u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets
 hero=u.load_asset('/Game/UI/HUD/WBP_PlayerHealthBar')
 bar=next(w for w in find(hero) if w.get_name()=='W_ProgressBar_Red')
 assert bar.get_class().get_path_name()=='/Game/Asset/fantasy_gui_4/widgets/templates/progressbar/red/W_ProgressBar_Red.W_ProgressBar_Red_C'
 assert bar.get_editor_property('ProgressBarMaterial').get_name()=='Mat_GUI_ProgressBar_Yellow'
 pad=bar.get_editor_property('ProgressBar_Padding');assert pad.left==pad.top==pad.right==pad.bottom==0
 for path in ['/Game/UI/Enemy/WBP_EnemyHealthBar_01','/Game/UI/HUD/WBP_EnemyTargetPanel']:
  widgets={w.get_name():w for w in find(u.load_asset(path))}
  frame=widgets['EnemyVitalsFrame'];brush=frame.get_editor_property('background')
  assert brush.draw_as==u.SlateBrushDrawType.ROUNDED_BOX
  assert brush.tint_color.specified_color.a==0
  assert brush.outline_settings.width>0
  for name in ['PhysicalResilienceBar','MagicalToleranceBar']:
   assert isinstance(widgets[name],u.ProgressBar)
   assert widgets[name].get_editor_property('widget_style').background_image.draw_as==u.SlateBrushDrawType.NO_DRAW_TYPE
 (out/'configure.json').write_text(json.dumps({'result':'passed','changed':changed,'hero_restored':bar.get_class().get_path_name()},indent=2),encoding='utf8')
 u.log('ENEMY_IRON_CONFIGURE_PASSED')

main()
# Release borrowed reflected struct wrappers before Unreal tears down Python.
import gc
gc.collect()
