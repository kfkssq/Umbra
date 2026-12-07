"""Run inside UE 5.8.2 after full build. Project materials/classes only; no source asset changes.
Re-running retains existing material graphs and visual BP tuning; only bindings are reapplied.
"""
import unreal as u
import json, hashlib, shutil, datetime
from pathlib import Path

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/NightRun_2026-11-30/C_Elements/IntegrationEvidence'
out.mkdir(parents=True, exist_ok=True)
backup = out / ('Before_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
E, ME, T = u.EditorAssetLibrary, u.MaterialEditingLibrary, u.AssetToolsHelpers.get_asset_tools()
base = '/Game/Combat/Elements'
report = {'created': [], 'saved': [], 'bindings': [], 'sources': []}

def load(path):
    asset = u.load_asset(path)
    assert asset, 'Missing resource: ' + path
    return asset

def disk(asset):
    package = asset.get_path_name().split('.')[0]
    return root/'Content'/(package.removeprefix('/Game/')+'.uasset')

def save(asset):
    p = disk(asset)
    if p.exists():
        dest = backup/p.relative_to(root/'Content'); dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists(): shutil.copy2(p, dest)
    assert E.save_loaded_asset(asset, False), asset.get_path_name()
    report['saved'].append({'path': asset.get_path_name(), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})

def create(name, cls, factory):
    path = base+'/'+name
    if E.does_asset_exist(path): return load(path), False
    asset = T.create_asset(name, base, cls, factory)
    assert asset, path
    report['created'].append(path)
    return asset, True

def ex(m, cls, **values):
    node = ME.create_material_expression(m, cls)
    node.set_editor_properties(values)
    return node

def link(a, b, pin, output=''):
    assert ME.connect_material_expressions(a, output, b, '' if pin=='Input' else pin)

def prop(a, p, output=''):
    assert ME.connect_material_property(a, output, p)

def scalar(m, value): return ex(m, u.MaterialExpressionConstant, r=value)

def mul(m, a, b):
    n = ex(m, u.MaterialExpressionMultiply); link(a,n,'A'); link(b,n,'B'); return n

def add(m, a, b):
    n = ex(m, u.MaterialExpressionAdd); link(a,n,'A'); link(b,n,'B'); return n

def saturated(m, a):
    n = ex(m,u.MaterialExpressionSaturate); link(a,n,'Input'); return n

def make_material(name, kind):
    mat, new = create(name, u.Material, u.MaterialFactoryNew())
    if not new and not globals().get('REBUILD_NIGHT_ELEMENT_MATERIALS', False): return mat
    if not new: ME.delete_all_material_expressions(mat)
    mat.set_editor_properties(dict(blend_mode=u.BlendMode.BLEND_TRANSLUCENT_COLORED_TRANSMITTANCE,
        shading_model=u.MaterialShadingModel.MSM_UNLIT, two_sided=True))
    opacity = ex(mat,u.MaterialExpressionScalarParameter,parameter_name='Opacity',default_value=.4)
    tint = ex(mat,u.MaterialExpressionVectorParameter,parameter_name='Tint',
              default_value=u.LinearColor(*({'frost':(.48,.72,.85),'crystal':(.30,.62,.82),
                  'mist':(.32,.45,.51),'burst':(1.5,.2,.015),'ring':(1.4,.32,.025)}[kind]),1))
    substrate=ex(mat,u.MaterialExpressionSubstrateUnlitBSDF)
    def shade(alpha):
        # This project's renderer requires Front Material. Legacy Emissive/Opacity pins
        # alone do not retain the dynamic parameters in the compiled Substrate shader.
        def wire(source,pin):
            target=next(str(p) for p in ME.get_material_expression_input_names(substrate)
                        if str(p).replace(' ','').lower()==pin.lower())
            link(source,substrate,target)
        gain=ex(mat,u.MaterialExpressionScalarParameter,parameter_name='EmissiveGain',
                default_value={'burst':40.,'ring':12.}.get(kind,1.))
        wire(mul(mat,mul(mat,tint,alpha),gain),'EmissiveColor')
        inverse=ex(mat,u.MaterialExpressionOneMinus);link(alpha,inverse,'Input')
        wire(inverse,'TransmittanceColor')
        prop(substrate,u.MaterialProperty.MP_FRONT_MATERIAL)
    if kind in ('frost','crystal'):
        ME.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
        ME.set_material_usage(mat,u.MaterialUsage.MATUSAGE_CLOTHING)
        ME.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS)
        # Crisp irregular frost follows the original silhouette; a narrow rim provides ice sheen.
        noise = ex(mat,u.MaterialExpressionNoise,scale=.32 if kind=='frost' else .08,levels=2)
        frost = ex(mat,u.MaterialExpressionPower,const_exponent=3.); link(saturated(mat,noise),frost,'Base')
        rim = ex(mat,u.MaterialExpressionFresnel,exponent=4.,base_reflect_fraction=.025)
        coverage = saturated(mat,add(mat,mul(mat,frost,scalar(mat,.8)),mul(mat,rim,scalar(mat,.65))))
        if kind=='crystal': coverage=add(mat,scalar(mat,.2),coverage)
        shade(mul(mat,coverage,opacity))
        # 0.45 cm extrusion avoids depth fighting without inflating the body into a block.
        normal = ex(mat,u.MaterialExpressionVertexNormalWS)
        prop(mul(mat,normal,scalar(mat,.45)),u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    else:
        uv = ex(mat,u.MaterialExpressionTextureCoordinate)
        centered = ex(mat,u.MaterialExpressionSubtract,const_b=.5); link(uv,centered,'A')
        dot = ex(mat,u.MaterialExpressionDotProduct); link(centered,dot,'A'); link(centered,dot,'B')
        if kind=='ring':
            # Radius .49 of a 100cm plane => <2% conservative visual inset.
            delta=ex(mat,u.MaterialExpressionSubtract,const_b=.2401);link(dot,delta,'A')
            absolute=ex(mat,u.MaterialExpressionAbs);link(delta,absolute,'Input')
            edge=ex(mat,u.MaterialExpressionOneMinus);link(mul(mat,absolute,scalar(mat,150.)),edge,'Input')
            alpha=saturated(mat,edge)
        else:
            fade=ex(mat,u.MaterialExpressionOneMinus);link(mul(mat,dot,scalar(mat,4.)),fade,'Input')
            soft=ex(mat,u.MaterialExpressionPower,const_exponent=2.5);link(saturated(mat,fade),soft,'Base')
            noise=ex(mat,u.MaterialExpressionNoise,scale=.085,levels=2)
            alpha=mul(mat,soft,saturated(mat,noise))
            depth=ex(mat,u.MaterialExpressionDepthFade,fade_distance_default=24.)
            link(alpha,depth,'Opacity');alpha=depth
        shade(mul(mat,alpha,opacity))
    ME.recompile_material(mat); save(mat)
    return mat

mats = {key: make_material(name,key) for key,name in [('frost','M_FrozenFrost'),
    ('crystal','M_FrozenCrystal'),('mist','M_FrozenMist'),('burst','M_PoisonFireBurst'),('ring','M_PoisonFireRing')]}
crystal = load('/Game/Asset/__AoeVFX/_GenericSource/FBX/SM_IceShard_06')
plane = load('/Engine/BasicShapes/Plane')
source_file = disk(crystal)
report['sources'].append({'asset':crystal.get_path_name(),'sha256':hashlib.sha256(source_file.read_bytes()).hexdigest(),
    'provenance':'Docs/AoeBarbarianSources.json; existing user resource, no new import or source edits'})

visuals = {}
for name in ['BP_FrozenPresentation','BP_PoisonFirePresentation']:
    factory = u.BlueprintFactory();factory.set_editor_property('parent_class',u.UmbraElementalVisual)
    bp,new = create(name,u.Blueprint,factory)
    if new:
        cdo = u.get_default_object(bp.generated_class())
        cdo.set_editor_properties(dict(frost_material=mats['frost'],crystal_material=mats['crystal'],
            mist_material=mats['mist'],burst_material=mats['burst'],ring_material=mats['ring'],
            crystal_mesh=crystal,card_mesh=plane))
        u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
    visuals[name] = bp.generated_class()

for path in ['/Game/Blueprints/Enemies/BP_Enemy_Melee_01',
             '/Game/Enemies/DarkKnight/BP_Enemy_DarkKnight','/Game/Enemies/DarkKnight/BP_Enemy_ARPGDarkKnight']:
    bp=load(path); cdo=u.get_default_object(bp.generated_class()); statuses=cdo.get_editor_property('statuses')
    # Capture before writing. Poison reference/offset and all manually tuned character cameras are untouched.
    statuses.set_editor_property('frozen_presentation_class',visuals['BP_FrozenPresentation'])
    statuses.set_editor_property('poison_fire_presentation_class',visuals['BP_PoisonFirePresentation'])
    u.BlueprintEditorLibrary.compile_blueprint(bp);save(bp)
    verify=u.get_default_object(bp.generated_class()).get_editor_property('statuses')
    assert verify.get_editor_property('frozen_presentation_class')==visuals['BP_FrozenPresentation']
    assert verify.get_editor_property('poison_fire_presentation_class')==visuals['BP_PoisonFirePresentation']
    report['bindings'].append(path)
report['status']='configured_not_visually_validated'
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
u.log('ELEMENTAL_PRESENTATION_CONFIGURED: inspect continuous rendered sequences before acceptance')
