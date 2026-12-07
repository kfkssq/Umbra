"""Approved elemental bases only. Run after the reflected C++ fields are built."""
import unreal as u
import json
from pathlib import Path

DIRECT = {'BreachSlash': [8,10,12,14,16], 'SwordStorm': [2,3,4,5,6],
          'LeapSlam': [12,15,18,21,24], 'StoneRecovery': [8,10,12,14,16],
          'BattleFocus': [4,5,6,7,8]}
STATUS = {'BreachSlash': [6,8,10,12,14], 'SwordStorm': [2,3,4,5,6],
          'LeapSlam': [8,10,12,14,16], 'StoneRecovery': [6,8,10,12,14],
          'BattleFocus': [4,5,6,7,8]}

def configure():
    root='/Game/Balance/V1'; name='CT_ElementalBases'
    table=u.load_asset(root+'/'+name)
    if not table:
        table=u.AssetToolsHelpers.get_asset_tools().create_asset(name,root,u.CurveTable,u.CurveTableFactory())
    expected={n+'.Direct':v for n,v in DIRECT.items()}
    expected.update({n+'.Status':v for n,v in STATUS.items()})
    expected['StoneRecovery.Lava']=[12,15,18,21,24]
    csv='Name,1,2,3,4,5\n'+'\n'.join(k+','+','.join(map(str,v)) for k,v in expected.items())+'\n'
    assert u.UmbraSkillEditorLibrary.fill_balance_curve_table(table,csv)
    def curve(row):
        handle=u.CurveTableRowHandle()
        handle.set_editor_property('curve_table',table)
        handle.set_editor_property('row_name',row)
        value=u.ScalableFloat(1.)
        value.set_editor_property('curve',handle)
        return value
    for name in DIRECT:
        d=u.load_asset('/Game/Skills/Greystone/DA_'+name); assert d
        d.set_editor_property('status_damage_base',curve(name+'.Status'))
        if name=='BattleFocus':
            d.set_editor_property('focus_enchantment_base',curve(name+'.Direct'))
        else:
            mapping=dict(d.get_editor_property('enchantment_damage'))
            for element,formula in mapping.items():
                formula.set_editor_property('minimum',curve(name+'.Direct'))
                formula.set_editor_property('maximum',curve(name+'.Direct'))
                mapping[element]=formula
            d.set_editor_property('enchantment_damage',mapping)
        if name=='StoneRecovery':d.set_editor_property('lava_total_base',curve(name+'.Lava'))
        assert u.EditorAssetLibrary.save_loaded_asset(d,False)
    assert u.EditorAssetLibrary.save_loaded_asset(table,False)
    actual={k:[u.DataTableFunctionLibrary.evaluate_curve_table_row(table,k,float(i),'ElementalBases')[1]
               for i in range(1,6)] for k in expected}
    assert actual==expected,(actual,expected)
    output=Path(u.Paths.project_saved_dir())/'ElementalBaseProposal'
    output.mkdir(exist_ok=True)
    (output/'configured_bases.json').write_text(json.dumps(actual,indent=2),encoding='utf8')
    u.log('ELEMENTAL_BASE_CONFIGURATION_OK')

if __name__=='__main__':configure()
