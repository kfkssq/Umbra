"""Update only the existing player MaxHealth curve through the matching UE editor."""
import unreal as u
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(u.Paths.project_dir()) / 'Scripts'))
import balance_v1_data as balance

table = u.load_asset('/Game/Balance/V1/CT_CharacterGrowth')
assert table
lib = u.DataTableFunctionLibrary
before = json.loads(lib.curve_table_to_json(table))
expected = balance.character_rows()['MaxHealth']
keys = lib.get_curve_table_keys(table, 'MaxHealth')
old_health = next(r for r in before if r['Name'] == 'MaxHealth')
assert len(keys) == len(expected) and {float(k) for k in old_health if k != 'Name'} == set(expected), 'Unexpected health keys; inspect before changing'
# Replace only this simple row; AddKey alone would duplicate existing key times.
assert lib.remove_curve_table_row(table, 'MaxHealth')
assert lib.add_simple_curve_to_table(table, 'MaxHealth')
for level, value in expected.items():
    assert lib.add_curve_table_key(table, 'MaxHealth', float(level), float(value))
after = json.loads(lib.curve_table_to_json(table))
assert [r for r in before if r['Name'] != 'MaxHealth'] == [r for r in after if r['Name'] != 'MaxHealth']
new_health = next(r for r in after if r['Name'] == 'MaxHealth')
assert all(abs(v - expected[int(float(k))]) < .001 for k, v in new_health.items() if k != 'Name')
assert u.EditorAssetLibrary.save_loaded_asset(table, False)
out = Path(u.Paths.project_saved_dir()) / 'PlayerHealthGrowth'
out.mkdir(exist_ok=True)
(out / 'authoring.json').write_text(json.dumps(dict(before=before, after=after, result='passed'), indent=2), encoding='utf8')
u.log('PLAYER_HEALTH_GROWTH_SAVED Garen 690/98, LoL growth extended to 30; other rows preserved')
