"""Summarize only the three CSV files explicitly passed after a successful run."""
import csv,json,statistics,sys
from pathlib import Path
result=[]
for label,path in zip(['none','original9','baked9'],sys.argv[1:]):
    with open(path,encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    def values(key):
        out=[]
        for row in rows:
            try:v=float(row[key])
            except (KeyError,TypeError,ValueError):continue
            if v>=0:out.append(v)
        # Exclude capture command boundaries, including screenshot warm-up tail.
        return out[10:-10] if len(out)>30 else out[2:-5] if len(out)>10 else out
    stats={'mode':label,'file':path}
    for key in ['FrameTime','GPUTime','GPU/FXSystemPreRender','GPU/FXSystemPostRenderOpaque','GPU/Translucency','GPUMem/LocalUsedMB','GPUMem/SystemUsedMB']:
        v=values(key)
        if v:stats[key]={'median':statistics.median(v),'p95':sorted(v)[int(.95*(len(v)-1))],'samples':len(v)}
    result.append(stats)
assert len(result)==3,'Pass exact CSV files for none, original9, baked9'
text=json.dumps(result,indent=2)
Path('Saved/PoisonBakeReview/gpu_summary.json').write_text(text,encoding='utf-8')
print(text)
