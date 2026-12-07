"""A continuous sample for review, with short overlap blends at the kneel seams."""
import unreal as u,json,math
from pathlib import Path
P=Path(u.Paths.project_dir()).resolve();scope={};s=(P/'Scripts/author_cave_troll_contact_study.py').read_text()
exec(compile(s[:s.index('\ntry:\n')],'helpers','exec'),scope);globals().update({k:v for k,v in scope.items() if k not in ['P','scope','s','report','out']})
manifest=json.loads((P/'Saved/TrollGolemImport/MotionStudy/study.json').read_text());assert manifest['result']=='authored_pending_review'
clips=[u.load_asset(folder+'/A_Study_CriticalHitKneel'+s) for s in ['Start','Loop','End']]
overlap=.2;starts=[0.,clips[0].get_play_length()-overlap];starts.append(starts[1]+clips[1].get_play_length()-overlap)
duration=starts[2]+clips[2].get_play_length();frames=round(duration*60);tracks={b:[[],[],[]] for b in bones};minz=1e9
for i in range(frames+1):
 t=min(i/60,duration);index=max(j for j,start in enumerate(starts) if t>=start);local=original(clips[index],min(t-starts[index],clips[index].get_play_length()))
 if index>0 and t<starts[index]+overlap:
  old=original(clips[index-1],t-starts[index-1]);w=(t-starts[index])/overlap;w=w*w*(3-2*w)
  for b in bones:
   local[b].translation=old[b].translation*(1-w)+local[b].translation*w
   local[b].rotation=fraction(normal(local[b].rotation*inv(old[b].rotation)),w)*old[b].rotation
 minz=min(minz,bottom(*compose(local)['hand_r']))
 for b,v in local.items():tracks[b][0].append(v.translation);tracks[b][1].append(v.rotation);tracks[b][2].append(v.scale3d)
assert minz>-.5,('cycle blend floor',minz)
path=folder+'/A_Study_KneelCycle';a=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(clips[0].get_path_name(),path)
c=a.controller;c.open_bracket('Kneel review cycle');c.set_frame_rate(u.FrameRate(numerator=60,denominator=1));c.set_number_of_frames(u.FrameNumber(value=frames))
for b,track in tracks.items():assert c.set_bone_track_keys(b,*track)
c.close_bracket();assert E.save_loaded_asset(a,False)
(P/'Saved/TrollGolemImport/MotionStudy/cycle.json').write_text(json.dumps(dict(result='passed',path=path,duration=duration,overlap=overlap,weapon_min_cm=minz),indent=2),encoding='utf8')
p=P/'Scripts/create_cave_troll_anatomy_review.py';exec(compile(p.read_text(),str(p),'exec'),{})
