"""Real normal/critical attacks using the shared PIE harness."""
import unreal as u
from pathlib import Path
p=Path(u.Paths.project_dir()).resolve()
sound=u.load_asset('/Game/Skills/Greystone/Audio/Damage/SW_MagicalCritical')
assert sound and abs(sound.duration-.8)<.001
lib=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
critical=[e for e in lib.events if e.event==u.UmbraAudioEvent.CRITICAL]
assert critical and all(abs(e.volume-.45)<.001 and list(e.sounds)==[sound] for e in critical)
source=(p/'Scripts/smoke_damage_audio.py').read_text(encoding='utf8').replace("/'DamageAudio';L=", "/'MagicalCritical';L=")
exec(compile(source,str(p/'Scripts/smoke_damage_audio.py'),'exec'))
