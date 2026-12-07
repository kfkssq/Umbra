"""Decode approved originals and prepare spatial mono sustain/one-shot derivatives."""
from pathlib import Path
import hashlib, json, sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Saved/AudioTools'))
import numpy as np
import soundfile as sf
out=root/'Saved/EnchantmentAudio'
items=[
 ('ColdWind',out/'Source/ColdWind.mp3','Freesound/magnuswaker','https://freesound.org/people/magnuswaker/sounds/555062/','CC0',.15,None),
 ('Sparkly',out/'Source/Sparkly.mp3','Freesound/opticaillusions','https://freesound.org/people/opticaillusions/sounds/554312/','CC0',.8,None),
 ('Underwater',out/'Source/Underwater.mp3','Pixabay/DCSFX','https://pixabay.com/sound-effects/film-special-effects-underwater-loop-amb-6182/','Pixabay Content License',1.5,(30,60)),
 ('Sizzle14',root/'Saved/PoisonEnchantmentAudio/Source/zapsplat_horror_acid_burn_014_14882.mp3','ZapSplat','https://www.zapsplat.com/music/acid-burn-sizzle-14/','ZapSplat Standard License; attribution required',0,None),
 ('Sizzle12',root/'Saved/PoisonEnchantmentAudio/Source/zapsplat_horror_acid_burn_012_14880.mp3','ZapSplat','https://www.zapsplat.com/music/acid-burn-sizzle-12/','ZapSplat Standard License; attribution required',0,None)]
records=[]
for name,source,collection,url,license,fade,selection in items:
    x,sr=sf.read(source,always_2d=True)
    original=out/(name+'_Original.wav');sf.write(original,x,sr,subtype='PCM_24')
    y=x.mean(axis=1)
    if selection:y=y[int(selection[0]*sr):int(selection[1]*sr)]
    if fade:
        n=int(fade*sr);t=np.linspace(0,np.pi/2,n)
        y=np.concatenate((y[n:-n],y[-n:]*np.cos(t)+y[:n]*np.sin(t)))
    else:
        n=int(.005*sr);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
    # Match layers before per-skill volume tuning; retain 3 dB peak headroom.
    rms=np.sqrt(np.mean(y*y));gain=min(10**(-20/20)/max(rms,1e-9),10**(-3/20)/max(np.max(abs(y)),1e-9))
    y*=gain
    assert np.isfinite(y).all() and np.max(abs(y))<1
    derived=out/(name+('_Loop' if fade else '_OneShot')+'.wav')
    sf.write(derived,y,sr,subtype='PCM_24')
    records.append(dict(name=name,author_collection=collection,source_url=url,license=license,
      source_file=str(source.relative_to(root)),sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
      original_wav=str(original.relative_to(root)),derived_wav=str(derived.relative_to(root)),
      original_asset='/Game/Asset/DownloadedAudio/'+collection+'/SW_'+name+'_Original',
      derived_asset='/Game/Skills/Greystone/Audio/SW_Enchantment_'+name,
      looping=bool(fade),source_seconds=len(x)/sr,seconds=len(y)/sr,sample_rate=sr,
      selected_source_seconds=selection,crossfade_seconds=fade,mono_gain=gain,peak_dbfs=float(20*np.log10(max(abs(y)))),
      seam_step=float(abs(y[0]-y[-1])) if fade else None))
(root/'Docs/EnchantmentAudioSources.json').write_text(json.dumps(dict(attribution='Sound effects obtained from https://www.zapsplat.com',sources=records),indent=2),encoding='utf8')
print(json.dumps(records,indent=2))

# Convenience audition at the authored layer gains, without in-game attenuation.
import random
rate=48000;length=rate*30
decoded={}
for r in records:
    a,sr=sf.read(root/r['derived_wav'])
    if sr!=rate:
        a=np.interp(np.arange(round(len(a)*rate/sr))*sr/rate,np.arange(len(a)),a)
    decoded[r['name']]=a
def bed(name):
    a=decoded[name];return np.tile(a,int(np.ceil(length/len(a))))[:length]
frost=.4*bed('ColdWind')+.22*bed('Sparkly')
poison=.4*bed('Underwater');rng=random.Random(27);cursor=0
while cursor<length:
    cursor+=round(rng.uniform(.15,.5)*rate)
    if cursor>=length:break
    a=decoded[rng.choice(['Sizzle14','Sizzle12'])]
    count=min(len(a),length-cursor);poison[cursor:cursor+count]+=.5*a[:count];cursor+=len(a)
for name,a in [('Cold_Audition',frost),('Poison_Audition',poison)]:
    n=int(.15*rate);a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
    assert np.max(abs(a))<1
    sf.write(out/(name+'.wav'),a,rate,subtype='PCM_16')
