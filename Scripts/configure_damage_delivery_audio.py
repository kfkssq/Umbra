"""UE-only migration: damage delivery profiles; never edit skill presentation properties."""
import datetime
import json
import shutil
from pathlib import Path
import unreal as u

root = Path(u.Paths.project_dir()).resolve()
out = root / 'Saved/DamageAudio'
out.mkdir(parents=True, exist_ok=True)
backup = out / datetime.datetime.now().strftime('backup_%Y%m%d_%H%M%S')
backup.mkdir()
F, S, P = u.UmbraDamageAudioForm, u.UmbraDamageAudioStyle, u.UmbraDamageAudioPhase
library = u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
rows = [e for e in library.events if e.event != u.UmbraAudioEvent.DAMAGE_IMPACT]
attenuation = u.load_asset('/Game/Skills/Greystone/Audio/Damage/ATT_DamageImpact')
assert library and attenuation
report = dict(profiles=[], skills={})

def add(form, style, surface, paths, volume=1.1, cooldown=.04, global_cooldown=.015):
    sounds = [u.load_asset(p) for p in paths]
    assert all(sounds) and all(s.duration > 0 and not s.get_editor_property("looping") for s in sounds)
    context = u.UmbraAudioContext()
    context.set_editor_properties(dict(damage_form=form, damage_style=style, surface=surface))
    entry = u.UmbraAudioEntry()
    entry.set_editor_properties(dict(event=u.UmbraAudioEvent.DAMAGE_IMPACT, category=u.UmbraAudioCategory.COMBAT,
        match=context, sounds=sounds, spatial=True, volume=volume, pitch_min=.98, pitch_max=1.02,
        cooldown=cooldown, global_cooldown=global_cooldown, attenuation=attenuation))
    rows.append(entry)
    report['profiles'].append(dict(form=str(form), style=str(style), surface=str(surface),
        sounds=[dict(path=s.get_path_name(), duration=s.duration) for s in sounds]))

for form, style, family in [(F.SLASH, S.SWORD, 'Sword'), (F.BLUNT, S.ROCK, 'Club')]:
    for material, surface in [('Flesh', u.PhysicalSurface.SURFACE_TYPE_DEFAULT), ('Flesh', u.PhysicalSurface.SURFACE_TYPE1),
                              ('Metal', u.PhysicalSurface.SURFACE_TYPE2), ('Wood', u.PhysicalSurface.SURFACE_TYPE3)]:
        base = f'/Game/Asset/BattleSoundLibrary/Battle/{family}/{family}_On_{material}/{material}/{family}_On_{material}_{material}_'
        paths = [base + str(i) for i in range(1, 6)]
        if form == F.BLUNT and material == 'Metal':
            paths = [f'/Game/Asset/BattleSoundLibrary/Battle/Breaks/Metal_Armour/Metal_Armour_Break_{i}' for i in range(1, 6)]
        add(form, style, surface, paths, volume=.88 if form == F.BLUNT and material == 'Metal' else 1.1)
# Preserve the full original wave impact, including its existing gain/pitch/concurrency settings.
old = next(e for e in rows if e.event == u.UmbraAudioEvent.SKILL_HIT and str(e.match.skill_id) == 'BreachSlash')
context = u.UmbraAudioContext()
context.set_editor_property('damage_form', F.MAGIC_BURST)
magic = u.UmbraAudioEntry()
for key in ('category', 'sounds', 'spatial', 'volume', 'pitch_min', 'pitch_max', 'probability', 'cooldown', 'global_cooldown', 'attenuation', 'concurrency'):
    magic.set_editor_property(key, old.get_editor_property(key))
magic.set_editor_properties(dict(event=u.UmbraAudioEvent.DAMAGE_IMPACT, match=context))
rows.append(magic)
add(F.BURN, S.ANY, u.PhysicalSurface.SURFACE_TYPE_DEFAULT,
    [f'/Game/Asset/BattleSoundLibrary/Magic__Mono/Fire/Hit/Fire_Hit_{i}_M' for i in range(1, 4)], .55, .16, .03)
add(F.POISON, S.ANY, u.PhysicalSurface.SURFACE_TYPE_DEFAULT,
    [f'/Game/Skills/Greystone/Audio/SW_Enchantment_{name}' for name in ('Sizzle14', 'Sizzle12')], .5, 1., .15)

def desc(form, style=S.ANY):
    value = u.UmbraDamageAudioDescriptor()
    value.set_editor_properties(dict(form=form, style=style, fire_layer=True))
    return value

def save(asset):
    source = root / ('Content/' + asset.get_path_name().split('.')[0].removeprefix('/Game/') + '.uasset')
    shutil.copy2(source, backup / source.name)
    assert u.EditorAssetLibrary.save_loaded_asset(asset, False)

for name, form, style in [('BreachSlash', F.MAGIC_BURST, S.ANY), ('SwordStorm', F.SLASH, S.SWORD),
                          ('LeapSlam', F.BLUNT, S.ROCK), ('StoneRecovery', F.BLUNT, S.ROCK)]:
    asset = u.load_asset('/Game/Skills/Greystone/DA_' + name)
    # Retain the complete pre-save asset; restrict skill writes to the two new properties.
    presentation = {key: str(asset.get_editor_property(key)) for key in ('cast_sound', 'strike_sound', 'skill_attenuation', 'skill_sound_concurrency')}
    phases = {}
    if name == 'LeapSlam':
        phases = {P.ROCK_IMPACT: desc(form, style), P.ROCK_CRACK: desc(F.BURN), P.ROCK_BURST: desc(form, style)}
    if name == 'StoneRecovery':
        phases = {P.LANDING: desc(form, style), P.LAVA_PERIODIC: desc(F.BURN)}
    asset.set_editor_properties(dict(damage_audio=desc(form, style), damage_audio_phases=phases))
    assert presentation == {key: str(asset.get_editor_property(key)) for key in presentation}
    save(asset)
    report['skills'][name] = dict(form=str(form), style=str(style), phases=[str(p) for p in phases], presentation=presentation)
library.set_editor_property('events', rows)
save(library)
report['backup'] = str(backup)
report['damage_rows'] = sum(e.event == u.UmbraAudioEvent.DAMAGE_IMPACT for e in rows)
(out / 'configuration.json').write_text(json.dumps(report, indent=2), encoding='utf8')
u.log('DAMAGE_AUDIO_CONFIGURED ' + str(report['damage_rows']))
