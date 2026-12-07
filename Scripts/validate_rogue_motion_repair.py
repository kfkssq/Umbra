"""Offline evidence checks; these do not replace continuous visual review."""
import json,math
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'Saved/RogueMotionRepair_2026-12-03'
file=root/'Combined/evidence.json';r={'status':'not_run','ready_for_visual_review':False,'checks':{},'limitations':['No visual acceptance inferred from numeric checks.','No audio audition.']}
if file.exists():
 d=json.loads(file.read_text(encoding='utf8'));s=d.get('samples',[]);frames=d.get('frames',[]);c=r['checks']
 c['capture_finished']=d.get('status')=='recorded_pending_visual_review' and not d.get('error')
 c['all_frames_captured']=len(frames)>60 and all(x['ok'] for x in frames)
 c['real_movement']=any(x['speed']>450 for x in s)
 c['all_ground_states']={'Idle','JogStart','Run','JogStop'}<={x['state'] for x in s}
 c['candidate_anim_class']='ABP_SparrowMotionRepair' in d.get('anim_class','')
 c['candidate_cloth_mesh']='SK_SparrowRogueMotion_R2' in d.get('mesh','')
 c['cloth_remains_simulated']=d.get('cloth_component',{}).get('disable_cloth_simulation')=='False' and float(d.get('cloth_component',{}).get('cloth_blend_weight','0'))==1
 c['movement_profile_applied']=d.get('movement',{}).get('use_separate_braking_friction')=='True' and float(d.get('movement',{}).get('max_acceleration','0'))==1800
 stops=[x for i,x in enumerate(s) if i and x['state']=='JogStop' and s[i-1]['state']!='JogStop']
 r['stop_entries']=[{k:x.get(k) for k in ['t','speed','playback_time']} for x in stops]
 c['stop_reentry_restarts']=len(stops)>=3 and all(.60<=x.get('playback_time',99)<=1.0 for x in stops)
 c['braking_overlaps_stop_pose']=any(x['speed']>30 for x in stops)
 r['arrival_errors_cm']=[]
 moves=d.get('moves',[])
 for i,m in enumerate(moves):
  end=moves[i+1]['t'] if i+1<len(moves) else float('inf')
  segment=[x for x in s if m['t']<x['t']<end]
  if segment:
   last=segment[-1];r['arrival_errors_cm'].append(math.dist(last['position'][:2],m['target'][:2]))
 c['navigation_arrival']=len(r['arrival_errors_cm'])==3 and all(v<75 for v in r['arrival_errors_cm'])
 r['ready_for_visual_review']=all(c.values());r['status']='behavior_checks_passed' if all(c.values()) else 'needs_investigation'
(root/'candidate_validation.json').write_text(json.dumps(r,indent=2),encoding='utf8')
print(json.dumps(r,indent=2))
