import json,re
from pathlib import Path
out=Path('Saved/AudioRefinement');r=json.loads((out/'pie.json').read_text());log=(out/'pie-final.log').read_text(encoding='utf8')
steps=[]
for m in re.finditer(r'AudioDispatch event=EUmbraAudioEvent::Footstep .*?sound=(\S+).*?time=([\d.]+)',log):steps.append((float(m[2]),m[1]))
contacts=[(float(m[4]),m[1],float(m[2]),float(m[3])) for m in re.finditer(r'FootContact foot=(\S+) height=([-\d.]+) speed=([\d.]+) time=([\d.]+)',log)]
result=[]
for c in r['cases']:
 if not c['name'].startswith('feet'):continue
 a,b=c['start'],c['end'];ss=[s for s in steps if a<=s[0]<=b];cc=[s for s in contacts if a<=s[0]<=b];unique=set(s[1] for s in ss)
 assert len(ss)>=4,(c['name'],len(ss));assert all(x[1]!=y[1] for x,y in zip(ss,ss[1:]));assert not any(s[0]>a+5.2 for s in ss),'idle step'
 assert len(cc)==len(ss),'suppressed footsteps'
 assert all(x[2]<=5.01 for x in cc)
 result.append(dict(case=c['name'],steps=len(ss),variants=len(unique),max_contact_height=max(x[2] for x in cc),feet=sorted(set(x[1] for x in cc)),idle_silent=True,consecutive_repeat=False))
(out/'feet-validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
# Skill and primary routing evidence from the separate combat run.
combat=json.loads((out/'combat-pie.json').read_text());assert combat['result']=='passed'
log=(out/'combat-pie.log').read_text(encoding='utf8')
events=[dict(event=m[1],sound=m[2],emitter=m[3],skill=m[4],time=float(m[5])) for m in re.finditer(r'AudioDispatch event=EUmbraAudioEvent::(\w+) .*?sound=(\S+) emitter=(\S+) skill=(\S+) time=([\d.]+)',log)]
profiles={'BreachSlash':'/Air/Hit/','SwordStorm':'/Sword/OnFlesh/','LeapSlam':'/Earth/Hit/','StoneRecovery':'/Club/OnFlesh/'}
checks={}
for skill,folder in profiles.items():
 hits=[e for e in events if e['event']=='SkillHit' and e['skill']==skill]
 assert hits and all(folder in e['sound'] for e in hits),skill
 checks[skill]=dict(hits=len(hits),sounds=sorted(set(e['sound'] for e in hits)))
for event in ['AttackSwing','Hit']:
 rows=[e for e in events if e['event']==event]
 assert len(rows)>=5,event
 assert all(a['sound']!=b['sound'] for a,b in zip(rows,rows[1:])),'repeated '+event
 checks[event]=dict(count=len(rows),variants=len(set(e['sound'] for e in rows)))
assert next(c for c in combat['cases'] if c['name']=='Guard')['heard_voice']
assert next(c for c in combat['cases'] if c['name']=='BattleFocus')['heard_voice']
(out/'combat-validation.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
