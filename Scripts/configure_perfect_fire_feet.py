"""Use the verified larger particle settings only for the foot review copy."""
import unreal as u
path = '/Game/Combat/Elements/NS_PerfectFire_Feet_Preview'
assert not u.EditorAssetLibrary.does_asset_exist(path), 'Keep existing reviewed copy intact'
asset = u.EditorAssetLibrary.duplicate_asset('/Game/Combat/Elements/NS_PerfectFire_Torso_Preview', path)
assert asset and u.EditorAssetLibrary.save_loaded_asset(asset, False)
