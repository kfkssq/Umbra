import unreal as u
from pathlib import Path
s=u.load_asset('/Game/Asset/StylizedSlashesVol1/Particles/NiagaraSystems/NS_EzrealSlash02')
Path(u.Paths.project_saved_dir(),'SlashWaveVFX','ezreal-audit.txt').write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(s,[]),encoding='utf8')
