"""Derive two sample-aligned PCM segments; source remains the shipped Paragon Greystone recording."""
import wave,array,json
from pathlib import Path
out=Path('Saved/RecoveryRoarSync');src=out/'Greystone_Effort_Ability_Ultimate_Rebirth_010.wav'
with wave.open(str(src),'rb') as w:
 params=w.getparams();raw=array.array('h',w.readframes(w.getnframes()));rate=w.getframerate();ch=w.getnchannels()
rows=[]
for name,start,end in [('SW_Recovery_Roar_Fall',.14,1.63),('SW_Recovery_Roar_Land',1.63,len(raw)/ch/rate)]:
 a=raw[round(start*rate)*ch:round(end*rate)*ch]
 # 3ms fades avoid a splice click; the original pause and voice pitch are retained.
 n=min(round(.003*rate),len(a)//ch//2)
 for i in range(n):
  for c in range(ch):
   a[i*ch+c]=round(a[i*ch+c]*i/n)
   j=len(a)-(i+1)*ch+c;a[j]=round(a[j]*i/n)
 p=out/(name+'.wav')
 with wave.open(str(p),'wb') as w:w.setparams(params);w.writeframes(a.tobytes())
 rows.append(dict(name=name,file=str(p.resolve()),start=start,end=end,duration=len(a)/ch/rate))
(out/'segments.json').write_text(json.dumps(dict(source='/Game/ParagonGreystone/Audio/Wavs/Greystone_Effort_Ability_Ultimate_Rebirth_010',second_onset=1.63,trimmed_start=.14,flight_to_contact=1.49,segments=rows),indent=2))
