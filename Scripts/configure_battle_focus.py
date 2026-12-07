"""Configure slot 6 cosmetics from existing packs; preserve gameplay tuning and vendor assets."""
import unreal as u,json,datetime,shutil
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/BattleFocus';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 src=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert u.EditorAssetLibrary.save_loaded_asset(a,False)
def copy(src,name):
 dst='/Game/Skills/Greystone/FX/'+name
 return load(dst) if u.EditorAssetLibrary.does_asset_exist(dst) else u.EditorAssetLibrary.duplicate_asset(src,dst)
start=copy('/Game/Asset/Barbar/Particles/Buff/PS_BarBar_Buff','NS_BattleFocus_Start')
report=u.UmbraSkillEditorLibrary.filter_wave_emitters(start,['Shockwave_hard']);save(start)
loop=copy('/Game/Skills/Greystone/FX/NS_OrbitSword_RedAura','NS_BattleFocus_Loop');save(loop)
material=copy('/Game/Skills/Greystone/FX/MI_OrbitSword_RedEnchant','MI_BattleFocus_Sword');save(material)
sword=copy('/Game/Skills/Greystone/SM_Greystone_OrbitSword','SM_BattleFocus_SwordGlow')
bp=load('/Game/Blueprints/Player/BP_UmbraPlayerCharacter');mesh=u.get_default_object(bp.generated_class()).get_component_by_class(u.SkeletalMeshComponent)
extracted=u.UmbraSkillEditorLibrary.extract_focus_sword(mesh.get_editor_property('skeletal_mesh_asset'),sword);assert extracted.startswith('OK bone=sword_bottom'),extracted;save(sword)
for bone in ['sword_bottom','shoulder_l','shoulder_r','spine_03']:assert mesh.does_socket_exist(bone),bone
d=load('/Game/Skills/Greystone/DA_BattleFocus');d.set_editor_properties(dict(focus_start_niagara=start,focus_loop_niagara=loop,focus_sword_mesh=sword,focus_sword_material=material,focus_sword_bone='sword_bottom',focus_aura_bones=['shoulder_l','shoulder_r','spine_03'],focus_color=u.LinearColor(5,.025,.01,1),focus_flame_length=18.,focus_flame_size=1.5,focus_start_scale=u.Vector(.35,.35,.35)))
save(d)
(out/'configuration.json').write_text(json.dumps(dict(extraction=extracted,burst=report,duration=d.focus_duration,critical=d.focus_critical_chance),ensure_ascii=False,indent=2),encoding='utf-8')
u.log('BATTLE_FOCUS_CONFIGURED')
