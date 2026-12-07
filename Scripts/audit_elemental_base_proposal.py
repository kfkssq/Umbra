"""Read-only asset audit for the elemental base damage proposal. Never saves assets."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'ElementalBaseProposal';out.mkdir(exist_ok=True)
def sf(f):
    c=f.get_editor_property('curve');t=c.get_editor_property('curve_table');row=c.get_editor_property('row_name')
    r={'value':f.get_editor_property('value'),'table':t.get_path_name() if t else None,'row':str(row)}
    if t:
        try:r['levels']=[str(u.DataTableFunctionLibrary.evaluate_curve_table_row(t,row,float(i),'ElementalAudit')) for i in range(1,6)]
        except Exception as e:r['evaluation_error']=str(e)
    return r
report={'slots':[],'skills':[]}
ps=u.get_default_object(u.load_asset('/Game/Blueprints/Player/BP_UmbraPlayerState').generated_class())
for i,s in enumerate(ps.get_editor_property('initial_skill_slots')):
    d=s.get_editor_property('definition')
    report['slots'].append({'slot':i+1,'key':str(s.get_editor_property('key_label')),'definition':d.get_path_name() if d else None})
for name in ['BreachSlash','SwordStorm','LeapSlam','Guard','BattleFocus','StoneRecovery']:
    d=u.load_asset('/Game/Skills/Greystone/DA_'+name);assert d
    r={'name':name,'path':d.get_path_name(),'execution':str(d.get_editor_property('execution')),'elements':{}}
    for p in ['use_level_damage','school_gated_fire','use_school_buff_growth','enchantment_conversion_share','recovery_lava_duration','orbit_period']:
        r[p]=d.get_editor_property(p)
    for p in ['focus_enchantment_ap','lava_total_base','lava_total_ap_coefficient']:
        r[p]=sf(d.get_editor_property(p))
    for e,f in d.get_editor_property('enchantment_damage').items():
        r['elements'][str(e)]={p:sf(f.get_editor_property(p)) for p in ['minimum','maximum','power_coefficient','duration','interval']}
        r['elements'][str(e)]['delivery']=str(f.get_editor_property('delivery'))
    report['skills'].append(r)
(out/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
u.log('ELEMENTAL_BASE_READONLY_AUDIT_OK')
