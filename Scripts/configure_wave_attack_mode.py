import unreal as u,json,shutil,time
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'WaveAttackMode';out.mkdir(exist_ok=True)
w=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash')
shutil.copy2(Path(u.Paths.project_content_dir())/'Skills/Greystone/DA_BreachSlash.uasset',out/('DA-before-'+str(int(time.time()))+'.uasset'))
w.set_editor_property('toggle_primary_attack_mode',True)
w.set_editor_property('description',u.Text('按1切换斩切波普攻模式，再按1恢复近战。开启后左键点击敌人发射远程剑气，Shift+左键向鼠标方向发波；指示器仅在挥剑前摇出现。每波沿用技能冷却，可移动施放。'))
assert u.EditorAssetLibrary.save_loaded_asset(w,False)
(out/'config.json').write_text(json.dumps(dict(mode=w.toggle_primary_attack_mode,range=w.target_line_length,speed=w.projectile_initial_speed,cooldown=w.cooldown_seconds,release=w.get_release_delay()),indent=2))
