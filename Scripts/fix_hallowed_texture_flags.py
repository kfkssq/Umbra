"""Repair two imported texture flags only after confirming the three virtual-sampler consumers."""
import unreal as u,json,traceback
from pathlib import Path
project=Path(u.Paths.project_dir()).resolve()
assert (project/'Umbra.uproject').exists()
root='/Game/Asset/HallowedDepths'
out=project/'Saved/HallowedDepthsImport'
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
allowed={root+'/Materials/Master/VertexNanite/Materials/Instances/MI_Displace_StoneWallCrypt'+suffix for suffix in ['', '1', '2']}
# The source Material's Param2D also explicitly requires VT (verified in SM6 compiler output).
# These three children inherit that same virtual sampler.
allowed.update(root+'/GroundMaterial/Materials/NaniteTessellation+VertexPaint/Materials/'+name
               for name in ['Material','Material_Inst','Material_Inst2','MI_Stone_02'])
result={'result':'running','textures':[]}
try:
    textures=[]
    for name in ['StoneWall_Crypt_ORD','T_StoneWall_CryptDamage_ORD']:
        path=root+'/Textures/T_Stones/'+name
        refs={str(p) for p in r.get_referencers(path,opts)}
        result['textures'].append({'path':path,'referencers':sorted(refs)})
        assert refs and refs<=allowed,'Unexpected texture consumers: '+str(refs-allowed)
        tex=u.load_asset(path)
        assert tex
        textures.append(tex)
    for tex in textures:
        tex.set_editor_property('virtual_texture_streaming',True)
        assert u.EditorAssetLibrary.save_loaded_asset(tex,False)
    result['result']='passed'
except Exception:
    result.update(result='failed',error=traceback.format_exc())
    u.log_error(result['error'])
(out/'texture-flags.json').write_text(json.dumps(result,indent=2),encoding='utf8')
