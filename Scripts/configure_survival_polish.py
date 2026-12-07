"""UE 5.8 authoring: project-owned flask, restrained feedback and retargeted evade.
No supplier asset is modified. Re-running intentionally reapplies this feature's defaults.
"""
import unreal as u,json,math,random,wave,struct,hashlib,shutil,datetime
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/SurvivalPolish';out.mkdir(exist_ok=True)
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();ME=u.MaterialEditingLibrary
base='/Game/Skills/Survival';created=[];report={}
def load(p):
 a=u.load_asset(p);assert a,p;return a
def save(a):
 src=root/'Content'/(a.get_path_name().split('.')[0].removeprefix('/Game/')+'.uasset')
 if src.exists():
  dst=backup/src.relative_to(root/'Content');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 assert E.save_loaded_asset(a,False),a.get_path_name()
def create(name,cls,factory):
 p=base+'/'+name
 if E.does_asset_exist(p):return load(p)
 a=T.create_asset(name.rsplit('/',1)[-1],p.rsplit('/',1)[0],cls,factory);assert a;created.append(a);return a
def expr(m,cls,**kw):
 n=ME.create_material_expression(m,cls);n.set_editor_properties(kw);return n
def link(a,out,b,pin):assert ME.connect_material_expressions(a,out,b,'' if pin=='Input' else pin),(a.get_class().get_name(),b.get_class().get_name(),pin)
def prop(a,out,p):assert ME.connect_material_property(a,out,p)
def scalar(m,v):return expr(m,u.MaterialExpressionConstant,r=v)
def color(m,v):return expr(m,u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
def material(name,basecolor,rough,metal=0.,glow=None):
 m=create(name,u.Material,u.MaterialFactoryNew());ME.delete_all_material_expressions(m)
 prop(color(m,basecolor),'',u.MaterialProperty.MP_BASE_COLOR);prop(scalar(m,rough),'',u.MaterialProperty.MP_ROUGHNESS);prop(scalar(m,metal),'',u.MaterialProperty.MP_METALLIC)
 if glow:prop(color(m,glow),'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 return m
body=material('M_PotionGlass',(.24,.004,.012),.16,.08)
# Fresnel darkens the rim instead of blooming the whole object into an orange sphere.
f=expr(body,u.MaterialExpressionFresnel,exponent=3.,base_reflect_fraction=.04)
lerp=expr(body,u.MaterialExpressionLinearInterpolate);link(color(body,(.28,.006,.017)),'',lerp,'A');link(color(body,(.018,.002,.004)),'',lerp,'B');link(f,'',lerp,'Alpha');prop(lerp,'',u.MaterialProperty.MP_BASE_COLOR)
inv=expr(body,u.MaterialExpressionOneMinus);link(f,'',inv,'Input');mul=expr(body,u.MaterialExpressionMultiply);link(inv,'',mul,'A');link(color(body,(.20,.002,.006)),'',mul,'B');prop(mul,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
metal=material('M_PotionMetal',(.12,.095,.06),.34,.85);cork=material('M_PotionCork',(.11,.045,.015),.86)
for m in [body,metal,cork]:ME.recompile_material(m);save(m)
flask=load(base+'/SM_HealingFlask') if E.does_asset_exist(base+'/SM_HealingFlask') else E.duplicate_asset('/Engine/BasicShapes/Sphere',base+'/SM_HealingFlask')
assert u.UmbraSurvivalTestLibrary.build_survival_flask(flask,body,metal,cork);save(flask)
bp=load(base+'/BP_HealthPotionPickup');c=u.get_default_object(bp.generated_class())
c.mesh.set_static_mesh(flask);c.mesh.set_relative_scale3d(u.Vector(1,1,1))
for i,m in enumerate([body,metal,cork]):c.mesh.set_material(i,m)
c.neck.set_visibility(False);c.glow.set_intensity(12.);c.glow.set_attenuation_radius(65.)
u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)

# Small procedural billboards; all colour and envelope tuning belongs to feature Blueprints.
for name,dust in [('M_EvadeDust',True),('M_RecoveryMote',False)]:
 m=create(name,u.Material,u.MaterialFactoryNew());ME.delete_all_material_expressions(m)
 m.set_editor_properties(dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT,shading_model=u.MaterialShadingModel.MSM_UNLIT,two_sided=True))
 uv=expr(m,u.MaterialExpressionTextureCoordinate);sub=expr(m,u.MaterialExpressionSubtract,const_b=.5);link(uv,'',sub,'A')
 dot=expr(m,u.MaterialExpressionDotProduct);link(sub,'',dot,'A');link(sub,'',dot,'B')
 mult=expr(m,u.MaterialExpressionMultiply,const_b=4.);link(dot,'',mult,'A');one=expr(m,u.MaterialExpressionOneMinus);link(mult,'',one,'Input')
 sat=expr(m,u.MaterialExpressionSaturate);link(one,'',sat,'Input');power=expr(m,u.MaterialExpressionPower,const_exponent=3. if dust else 8.);link(sat,'',power,'Base')
 opacity=expr(m,u.MaterialExpressionScalarParameter,parameter_name='Opacity',default_value=.3)
 alpha=expr(m,u.MaterialExpressionMultiply);link(power,'',alpha,'A');link(opacity,'',alpha,'B')
 if dust:
  noise=expr(m,u.MaterialExpressionNoise,scale=.18);rough=expr(m,u.MaterialExpressionMultiply);link(alpha,'',rough,'A');link(noise,'',rough,'B');alpha=rough
 prop(alpha,'',u.MaterialProperty.MP_OPACITY)
 tint=expr(m,u.MaterialExpressionVectorParameter,parameter_name='Tint',default_value=u.LinearColor(.3,.25,.2,1));prop(tint,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
 ME.recompile_material(m);save(m)
for name,mat,values in [
 ('BP_EvadeDust','M_EvadeDust',dict(tint=u.LinearColor(.22,.19,.15,1),count=5,duration=.34,size=15.,spread=20.,rise=10.,opacity=.48,expand=True)),
 ('BP_DrinkMotes','M_RecoveryMote',dict(tint=u.LinearColor(.9,.10,.07,1),count=9,duration=.5,size=3.,spread=24.,rise=55.,opacity=.8,expand=False)),
 ('BP_PickupMotes','M_RecoveryMote',dict(tint=u.LinearColor(.7,.035,.02,1),count=5,duration=.22,size=2.8,spread=18.,rise=22.,opacity=.8,expand=False))]:
 factory=u.BlueprintFactory();factory.set_editor_property('parent_class',u.UmbraSurvivalVisual)
 a=create(name,u.Blueprint,factory);obj=u.get_default_object(a.generated_class());values['material']=load(base+'/'+mat);obj.set_editor_properties(values);u.BlueprintEditorLibrary.compile_blueprint(a);save(a)

# Greystone and Manny have different spine lengths; explicitly map common chains.
source=load('/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple');target=load('/Game/ParagonGreystone/Characters/Heroes/Greystone/Meshes/Greystone')
src=create('Animation/IK_EvadeManny',u.IKRigDefinition,u.IKRigDefinitionFactory());dst=create('Animation/IK_EvadeGreystone',u.IKRigDefinition,u.IKRigDefinitionFactory())
for rig,mesh,end in [(src,source,'spine_05'),(dst,target,'spine_03')]:
 if rig not in created:continue
 ctl=u.IKRigController.get_controller(rig);assert ctl.set_skeletal_mesh(mesh);assert ctl.set_retarget_root('pelvis')
 chains=[('Root','root','root'),('Spine','spine_01',end),('Head','neck_01','head')]
 for side in ['l','r']:
  chains.extend([('Clavicle_'+side,'clavicle_'+side,'clavicle_'+side),('Arm_'+side,'upperarm_'+side,'hand_'+side),('Leg_'+side,'thigh_'+side,'foot_'+side),('Toe_'+side,'ball_'+side,'ball_'+side)])
  chains.extend([(f+'_'+side,f+'_01_'+side,f+'_03_'+side) for f in ['thumb','index','middle','ring','pinky']])
 for name,start,end in chains:assert str(ctl.add_retarget_chain(name,start,end,'None'))==name
 save(rig)
rt=create('Animation/RTG_EvadeGreystone',u.IKRetargeter,u.IKRetargetFactory());ctl=u.IKRetargeterController.get_controller(rt)
if rt in created:
 ctl.set_ik_rig(u.RetargetSourceOrTarget.SOURCE,src);ctl.set_ik_rig(u.RetargetSourceOrTarget.TARGET,dst)
 ctl.set_preview_mesh(u.RetargetSourceOrTarget.SOURCE,source);ctl.set_preview_mesh(u.RetargetSourceOrTarget.TARGET,target)
 ctl.add_default_ops();ctl.auto_map_chains(u.AutoMapChainType.EXACT,True);ctl.auto_align_all_bones(u.RetargetSourceOrTarget.TARGET,u.RetargetAutoAlignMethod.CHAIN_TO_CHAIN);save(rt)
path=base+'/Animation/AS_Greystone_Evade'
if not E.does_asset_exist(path):
 inputs=u.IKRetargetBatchOperationInputs();inputs.set_editor_properties(dict(assets_to_retarget=[E.find_asset_data('/Game/Characters/Mannequins/Anims/Unarmed/Jump/MM_Dash')],source_mesh=source,target_mesh=target,ik_retarget_asset=rt,search='MM_Dash',replace='AS_Greystone_Evade',target_path=base+'/Animation',use_source_path=False,include_referenced_assets=False,overwrite_existing_files=False))
 assert len(u.IKRetargetBatchOperation.run_batch_retarget(inputs))==1
anim=load(path);assert anim.get_editor_property('skeleton')==target.skeleton
anim.set_editor_properties(dict(enable_root_motion=False,force_root_lock=True));save(anim)
factory=u.AnimMontageFactory();factory.set_editor_properties(dict(source_animation=anim,target_skeleton=anim.get_editor_property('skeleton')))
montage=create('Animation/AM_Evade',u.AnimMontage,factory)
assert u.UmbraSkillEditorLibrary.set_skill_montage_sequence(montage,anim,1)
abp=load('/Game/Blueprints/Player/Greystone_AnimBlueprint')
assert u.UmbraSkillEditorLibrary.configure_sword_storm_anim_blueprint(abp,montage)
assert u.UmbraSurvivalTestLibrary.configure_survival_montage(montage)
save(montage);save(abp)
curve=create('C_EvadeProgress',u.CurveFloat,u.CurveFloatFactory());u.UmbraSurvivalTestLibrary.configure_survival_curve(curve);save(curve)
d=load(base+'/DA_BlinkDash');d.set_editor_properties(dict(dash_duration=.32,dash_progress_curve=curve));save(d)

# Deterministic project-authored Foley sources, not recordings extracted from another game.
audio=root/'Content/Skills/Survival/SourceAudio';audio.mkdir(exist_ok=True)
manifest=[]
for name,seconds in [('Drink',.52),('Pickup',.16),('EvadeBrush',.25)]:
 rng=random.Random(492+len(name));samples=[];low=0.;rate=22050
 for i in range(int(seconds*rate)):
  t=i/rate;low=.86*low+.14*rng.uniform(-1,1);v=0.
  if name=='Drink':
   for start,freq in [(.025,460),(.13,380),(.26,510),(.37,330)]:
    x=t-start
    if x>=0:v+=.32*math.sin(2*math.pi*(freq*x-900*x*x))*math.exp(-x*38)*min(1,x*300)
   v+=low*.22*math.sin(math.pi*t/seconds)**2
  elif name=='Pickup':v=.28*math.sin(2*math.pi*1250*t)*math.exp(-t*55)+low*.3*math.exp(-t*35)
  else:v=low*.8*math.sin(math.pi*t/seconds)**2+.04*math.sin(2*math.pi*150*t)*math.exp(-t*30)
  samples.append(v)
 peak=max(abs(v) for v in samples);filename=audio/('SW_'+name+'.wav')
 with wave.open(str(filename),'wb') as w:w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(b''.join(struct.pack('<h',int(v/peak*21000)) for v in samples))
 task=u.AssetImportTask();task.set_editor_properties(dict(filename=str(filename),destination_path=base+'/Audio',automated=True,replace_existing=True,save=True));T.import_asset_tasks([task]);assert task.imported_object_paths
 manifest.append(dict(name=name,source=str(filename.relative_to(root)),sha256=hashlib.sha256(filename.read_bytes()).hexdigest(),asset=task.imported_object_paths[0],author='Umbra procedural Foley',license='Project-authored; no external samples'))
(out/'audio-provenance.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
psbp=load('/Game/Blueprints/Player/BP_UmbraPlayerState');s=u.get_default_object(psbp.generated_class()).survival_component
if s.get_editor_property('use_authored_dash_timing'):
 montage=s.get_editor_property('dash_montage')  # Preserve the later Greystone-specific authored timing/asset.
s.set_editor_properties(dict(dash_montage=montage,fire_effect_scale=.42,dust_visual_class=load(base+'/BP_EvadeDust').generated_class(),drink_visual_class=load(base+'/BP_DrinkMotes').generated_class(),pickup_visual_class=load(base+'/BP_PickupMotes').generated_class(),drink_sound=load(base+'/Audio/SW_Drink'),pickup_sound=load(base+'/Audio/SW_Pickup'),dash_sound=load(base+'/Audio/SW_EvadeBrush'),dash_landing_sound=load('/Game/Asset/Audio/Asset/character/footstep_02')))
u.BlueprintEditorLibrary.compile_blueprint(psbp);save(psbp)
icons={'potion':'/Game/Asset/fantasy_gui_4/textures/icons/gold/fg4_iconsGold_potion','evade':'/Game/Asset/classic-rpg-ui/Assets/ClassicRPGUI/IconsAttribute/AttributeIcons_Hq/Classic_hq/movement_b'}
for name,p in icons.items():
 icon=load(p);task=u.AssetExportTask();task.set_editor_properties(dict(object=icon,filename=str(out/(name+'-icon.png')),automated=True,prompt=False,replace_identical=True,exporter=u.TextureExporterPNG()));assert u.Exporter.run_asset_export_task(task)
 definition=load(base+('/DA_HealingPotion' if name=='potion' else '/DA_BlinkDash'));definition.set_editor_property('icon',icon);save(definition)
report.update(result='configured',animation=anim.get_path_name(),duration=anim.get_play_length(),backup=str(backup),assets=[a.get_path_name() for a in created],icons=icons)
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8');u.log('SURVIVAL_POLISH_CONFIGURED')
# New materials must explicitly feed Substrate Front Material in this project's UE 5.8 renderer.
exec(compile((root/'Scripts/finalize_survival_polish.py').read_text(encoding='utf8'),'finalize_survival_polish.py','exec'))

