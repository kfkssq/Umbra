import unreal as u,json,traceback
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();ns={}
exec((P/'Scripts/author_cave_troll_repair.py').read_text(encoding='utf-8-sig').split('\ntry:\n')[0],ns)
rows=[]
for suffix in ['AttackSwingLow01','AttackSwingSmashDown01','AttackSwingDoubleLow01','AttackSwingTurnAroundSmash','CriticalHitKneelStart','CriticalHitKneelLoop','CriticalHitKneelEnd']:
 try:
  a=u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_'+suffix)
  values=ns['contact_preserving_smooth'](a,[],suffix=='CriticalHitKneelLoop')
  rows.append(dict(clip=suffix,peak={b:max(ns['angle'](frame[b]) for frame in values) for b in ns['joints']}))
 except Exception:rows.append(dict(clip=suffix,error=traceback.format_exc()))
(P/'Saved/TrollGolemImport/AuthorComparison/plane-measure.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
