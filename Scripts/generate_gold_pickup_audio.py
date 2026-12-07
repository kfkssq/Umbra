"""Original synthesized, short metallic coin handling cue; no external recording."""
import array, math, random, wave
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'SourceAssets/UmbraGoldAudio'
root.mkdir(parents=True,exist_ok=True)
rate=48000;duration=.48;rng=random.Random(7331);samples=[0.] * int(rate*duration)
for delay,volume in [(0,.8),(.045,.65),(.106,.5),(.162,.35)]:
    base=rng.uniform(1900,2400);phase=rng.uniform(0,6.28)
    for i in range(int(.29*rate)):
        t=i/rate;index=int(delay*rate)+i
        if index>=len(samples):break
        ring=sum(math.sin(2*math.pi*base*ratio*t+phase)*amp*math.exp(-t/decay)
                 for ratio,amp,decay in [(1,1,.045),(1.47,.48,.032),(2.19,.23,.022),(3.03,.12,.012)])
        click=rng.uniform(-1,1)*math.exp(-t/.003)*.45
        samples[index]+=volume*(ring+click)*min(1,t/.0004)
peak=max(abs(x) for x in samples)
pcm=array.array('h',(int(x/peak*.48*32767) for x in samples))
with wave.open(str(root/'SW_GoldPickup.wav'),'wb') as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(pcm.tobytes())
print(root/'SW_GoldPickup.wav')
