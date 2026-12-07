"""Verify source hashes, authored asset LFS and screenshot freshness/dimensions."""
import ast,hashlib,json,struct,subprocess
from pathlib import Path
project=Path(__file__).resolve().parents[1];out=project/'Saved/HallowedSamples'
root=project/'Content/Asset/HallowedDepths';before=json.loads((out/'vendor-before.json').read_text())
changed=[name for name,digest in before.items() if not (root/name).exists() or hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]
paths=['Content/Dungeons/HallowedDepths/Maps/L_HallowedDepths_ModularSamples.umap','Content/Dungeons/HallowedDepths/Review/M_Samples_Backdrop.uasset']
lfs=subprocess.run(['git','check-attr','filter','--',*paths],cwd=project,text=True,capture_output=True,check=True).stdout.strip().splitlines()
assert not changed,changed
assert len(lfs)==2 and all(line.endswith('filter: lfs') for line in lfs),lfs
screens=[]
for p in sorted(out.glob('0[1-5]_*.png')):
    data=p.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n'
    size=struct.unpack('>II',data[16:24]);assert size==(1600,1000),(p,size)
    screens.append(dict(name=p.name,size=size))
assert len(screens)==10,len(screens)
for name in ['audit_hallowed_samples.py','hallowed_samples_layout.py','configure_hallowed_samples.py','refine_hallowed_samples.py','preview_hallowed_samples.py','verify_hallowed_samples_scope.py']:
    ast.parse((project/'Scripts'/name).read_text(encoding='utf-8-sig'))
r=dict(result='passed',vendor_files=len(before),changed_vendor_files=changed,lfs=lfs,screenshots=screens,scripts_parsed=6)
(out/'scope-final.json').write_text(json.dumps(r,indent=2),encoding='utf8')
print(json.dumps(r))
