"""Offline file/LFS checks; does not edit Unreal packages."""
import hashlib,json,subprocess
from pathlib import Path
project=Path(__file__).resolve().parents[1]
out=project/'Saved/HallowedGameplay'
root=project/'Content/Asset/HallowedDepths'
before=json.loads((out/'vendor-before.json').read_text())
after={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
changed=sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k))
path='Content/Dungeons/HallowedDepths/Maps/L_HallowedDepths_CombatLab.umap'
lfs=subprocess.run(['git','check-attr','filter','--',path],cwd=project,text=True,capture_output=True,check=True).stdout.strip()
result={'vendor_files':len(before),'changed_vendor_files':changed,'map_lfs':lfs,'map_bytes':(project/path).stat().st_size}
assert not changed,result
assert lfs.endswith('filter: lfs'),lfs
result['result']='passed'
(out/'scope-final.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps(result))
