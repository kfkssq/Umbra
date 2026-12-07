"""Build bounded, faded mono skill clips from the imported library's original PCM. No vendor edits."""
import json,wave,struct,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Saved/BattleSkillAudio';(OUT/'Wav').mkdir(parents=True,exist_ok=True)
manifest=json.loads((ROOT/'Saved/BattleSoundImport/import-manifest.json').read_text(encoding='utf8'))
index={r['package'].split('/')[-1]:r for r in manifest if '/Magic__Mono/' in r['package'] or '/Battle/' in r['package']}
# Output seconds, layers (source name, relative gain). Short accents avoid long stock warmups masking combat.
RECIPES={
 'WaveCharge':(.65,[('Air_Warmup_Short_1_M',1)]),
 'WaveRelease':(.55,[('Sword_On_Flesh_Sword_1',.8),('Air_Hit_1_M',.55)]),
 'WaveFlight':(.8,[('Air_Warmup_Short_2_M',1)]),
 'OrbitSummon':(.65,[('Generic_Buff_2_M',.65),('Sword_On_Flesh_Sword_2',.5)]),
 'OrbitPass':(.32,[('Sword_On_Flesh_Sword_3',1)]),
 'LeapRise':(.55,[('Air_Warmup_Short_3_M',1)]),
 'LeapLand':(1.2,[('Earth_Hit_1_M',1),('Earth_Explosion_2_M',.5)]),
 'ShieldRaise':(.65,[('Generic_Buff_3_M',.6),('Shield_On_Flesh_Shield_1',.6)]),
 'ShieldHit':(.4,[('Shield_On_Flesh_Shield_2',1),('HolyLight_Hit_1_M',.35)]),
 'ShieldBreak':(.8,[('HolyLight_Hit_3_M',.75),('Shield_On_Flesh_Shield_3',.8)]),
 'RecoveryCharge':(2.05,[('EvilDark_Warmup_Long_1_M',1)]),
 'RecoveryVanish':(.4,[('Spell_Fizzle_2_M',1)]),
 'RecoveryFall':(.85,[('Air_Warmup_Short_2_M',1)]),
 'RecoveryLand':(2.4,[('Earth_Explosion_1_M',1),('Earth_Hit_3_M',.6),('Generic_Buff_1_M',.18)]),
 'FocusStart':(.9,[('Generic_Buff_5_M',1)]),
 'SoftEnd':(.45,[('Spell_Fizzle_1_M',1)]),
}
def read(name):
 r=index[name]
 with wave.open(r['file'],'rb') as w:
  ch,sw,sr=w.getnchannels(),w.getsampwidth(),w.getframerate();raw=w.readframes(w.getnframes())
 vals=[int.from_bytes(raw[i:i+sw],'little',signed=True)/(2**(sw*8-1)) for i in range(0,len(raw)-sw+1,sw)]
 vals=[sum(vals[i:i+ch])/ch for i in range(0,len(vals)-ch+1,ch)]
 peak=max(map(abs,vals));assert peak>0
 onset=next((i for i,v in enumerate(vals) if abs(v)>peak*.025),0);vals=vals[max(0,onset-int(sr*.01)):]
 return vals,sr,r
report=[];sr=48000
for name,(duration,layers) in RECIPES.items():
 n=round(duration*sr);mix=[0.]*n;sources=[]
 for source,gain in layers:
  data,rate,row=read(source);sources.append(dict(package=row['package'],file=row['file'],gain=gain))
  for i in range(n):
   pos=i*rate/sr;j=int(pos)
   if j+1>=len(data):break
   mix[i]+=(data[j]*(1-pos+j)+data[j+1]*(pos-j))*gain
 # Fade both edges; preserve the initial impact and taper cut source tails.
 for i in range(n):mix[i]*=min(1.,i/(sr*.008),(n-1-i)/(sr*min(.18,duration*.3)))
 peak=max(map(abs,mix));assert peak>0
 pcm=struct.pack('<'+'h'*n,*[round(v/peak*.78*32767) for v in mix])
 path=OUT/'Wav'/('SW_'+name+'.wav')
 with wave.open(str(path),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm)
 report.append(dict(name=name,file=str(path),duration=duration,sources=sources,peak=.78))
(OUT/'recipes.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('Prepared',len(report),'clips')
