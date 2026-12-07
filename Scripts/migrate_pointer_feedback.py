"""Run in the installed UE 5.8 TP_TopDownBP project; migrate only click FX dependencies."""
import unreal as u
from pathlib import Path
u.AssetRegistryHelpers.get_asset_registry().search_all_assets(True)
fx=u.load_asset('/Game/TopDown/Cursor/FX_Cursor_Success')
assert isinstance(fx,u.NiagaraSystem)
destination = Path(__file__).resolve().parents[1] / 'Content'
u.AssetToolsHelpers.get_asset_tools().migrate_packages(['/Game/TopDown/Cursor/FX_Cursor_Success'], str(destination), u.MigrationOptions())
