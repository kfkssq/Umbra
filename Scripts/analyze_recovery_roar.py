import wave,array,math,json
from pathlib import Path
out=Path('Saved/RecoveryRoarSync');report=[]
for p in sorted(out.glob('*.wav')):
 with wave.open(str(p),'rb') as w:
  rate=w.getframerate();ch=w.getnchannels();bits=w.getsampwidth();a=array.array('h',w.readframes(w.getnframes()));assert bits==2
 hop=int(rate*.01)*ch
 rms=[math.sqrt(sum(x*x for x in a[i:i+hop])/max(1,len(a[i:i+hop])))/32768 for i in range(0,len(a),hop)]
 peak=max(rms);runs=[];start=None
 for i,x in enumerate(rms+[0]):
  active=x>peak*.12
  if active and start is None:start=i
  if not active and start is not None:
   if i-start>=4:runs.append([round(start*.01,2),round(i*.01,2)])
   start=None
 print(p.stem,'peak',round(peak,3),'runs',runs)
 print('100ms RMS:',[(round(i*.1,1),round(max(rms[i*10:i*10+10]),3)) for i in range(len(rms)//10)])
 report.append(dict(name=p.stem,rms_10ms=rms,rate=rate,channels=ch,runs=runs))
(out/'waveform.json').write_text(json.dumps(report,indent=2))
