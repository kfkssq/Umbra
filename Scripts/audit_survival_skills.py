import unreal as u, json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'SurvivalSkills';out.mkdir(exist_ok=True)
ps=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class())
data={'slots':[{'index':i,'definition':str(s.definition),'key':str(s.key_label)} for i,s in enumerate(ps.initial_skill_slots)]}
imc=u.load_asset('/Game/Input/IMC_Default')
data['inputs']=[{'action':str(m.action),'key':str(m.key)} for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings')]
data['niagara']={}
data['hud']=[]
for w in u.UmbraEquipmentNetworkTestLibrary.get_blueprint_widgets(u.load_asset('/Game/UI/Skills/WBP_SkillBar')):
 data['hud'].append({'name':w.get_name(),'class':w.get_class().get_name(),'slot_index':w.get_editor_property('slot_index') if isinstance(w,u.UmbraSkillSlotWidget) else None,'visibility':str(w.get_visibility())})
bp=u.load_asset('/Game/Skills/Survival/BP_HealthPotionPickup');cdo=u.get_default_object(bp.generated_class())
data['pickup']={'mesh':str(cdo.mesh.get_editor_property('static_mesh')),'scale':str(cdo.mesh.get_editor_property('relative_scale3d')),'radius':cdo.pickup_radius}
pcdo=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerCharacter').generated_class())
data['capsule_halfheight']=pcdo.get_editor_property('capsule_component').get_scaled_capsule_half_height()
for name in ['NS_Dash_Fire','NS_Blink_Fire']:
 a=u.load_asset('/Game/Asset/BlinkAndDashVFX/VFX_Niagara/'+name)
 data['niagara'][name]=str(a)
(out/'audit.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
u.log('SURVIVAL_AUDIT_DONE')
