import wave,array,cmath,math,json
from pathlib import Path
out=Path('Saved/RecoveryDescentAudio')
with wave.open(str(out/'original.wav'),'rb') as w:
 rate=w.getframerate();ch=w.getnchannels();raw=array.array('h',w.readframes(w.getnframes()));assert w.getsampwidth()==2
mono=[sum(raw[i:i+ch])/ch for i in range(0,len(raw),ch)]
def fft(a):
 n=len(a)
 if n==1:return a
 e=fft(a[::2]);o=fft(a[1::2]);h=n//2
 t=[cmath.exp(-2j*math.pi*k/n)*o[k] for k in range(h)]
 return [e[k]+t[k] for k in range(h)]+[e[k]-t[k] for k in range(h)]
n=1024;hop=round(rate*.01);rows=[]
for start in range(0,len(mono)-n,hop):
 chunk=mono[start:start+n];rms=math.sqrt(sum(x*x for x in chunk)/n)
 spec=fft([x*(.5-.5*math.cos(2*math.pi*i/(n-1))) for i,x in enumerate(chunk)])[:n//2]
 power=[abs(x)**2 for x in spec];total=sum(power)
 centroid=sum(k*rate/n*p for k,p in enumerate(power))/max(total,1)
 rows.append(dict(time=start/rate,rms=rms,centroid=centroid))
maximum=max(x['rms'] for x in rows);eligible=[x for x in rows if x['rms']>maximum*.25]
peak=max(eligible,key=lambda x:x['centroid'])
report=dict(rate=rate,channels=ch,duration=len(mono)/rate,peak=peak,top=sorted(eligible,key=lambda x:x['centroid'],reverse=True)[:12])
(out/'spectrum.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
