"""Read saved production defaults and export icon candidates without changing suppliers."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SurvivalPolish';out.mkdir(exist_ok=True)
base='/Game/Skills/Survival';ps=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class());s=ps.survival_component
d=u.load_asset(base+'/DA_BlinkDash');a=u.load_asset(base+'/Animation/AS_Greystone_Evade');p=u.get_default_object(u.load_asset(base+'/BP_HealthPotionPickup').generated_class())
report={'dash_duration':d.dash_duration,'dash_distance':d.dash_distance,'curve':str(d.dash_progress_curve),'animation':str(s.get_editor_property('dash_montage')),'animation_root_motion':a.get_editor_property('enable_root_motion'),'animation_root_lock':a.get_editor_property('force_root_lock'),'flask_mesh':str(p.mesh.get_editor_property('static_mesh')),'materials':[str(p.mesh.get_material(i)) for i in range(3)],'neck_visible':p.neck.is_visible(),'audio':{n:str(s.get_editor_property(n)) for n in ['drink_sound','pickup_sound','dash_sound','dash_landing_sound']},'fire_scale':s.get_editor_property('fire_effect_scale')}
for n in ['Potion2_eq_icon_nb','Potion_eq_icon_nb']:
 icon=u.load_asset('/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/ClassicUI/BonusIcons/TransparentVersion/'+n)
 task=u.AssetExportTask();task.set_editor_properties(dict(object=icon,filename=str(out/(n+'.png')),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterPNG()));assert u.Exporter.run_asset_export_task(task)
(out/'readback.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.log(str([n for n in dir(u.MaterialEditingLibrary) if 'input' in n or 'property' in n]))
for n in ['M_PotionGlass','M_EvadeDust']:
 m=u.load_asset(base+'/'+n)
 u.log(n+' '+str(u.MaterialEditingLibrary.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)))
for n in ['BP_EvadeDust','BP_DrinkMotes','BP_PickupMotes']:
 obj=u.get_default_object(u.load_asset(base+'/'+n).generated_class())
 u.log(n+' '+str({p:str(obj.get_editor_property(p)) for p in ['material','tint','size','opacity','duration','count']}))
