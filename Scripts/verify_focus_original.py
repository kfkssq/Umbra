"""Read back production visual/audio assets in a fresh matching editor."""
import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'FocusOriginal'
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus');orbit=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
report={'visuals':{},'audio':{},'radiant':'No verified matching source composition; neutral base retained'}
expected=[u.UmbraWeaponDamageType.FIRE,u.UmbraWeaponDamageType.COLD,u.UmbraWeaponDamageType.POISON,u.UmbraWeaponDamageType.LIGHTNING,u.UmbraWeaponDamageType.SHADOW]
assert len(d.focus_school_visuals)==5
for school in expected:
    style=d.focus_school_visuals[school];assert style.source_visual and style.trail
    text=u.UmbraSkillEditorLibrary.filter_wave_emitters(style.trail,[])
    assert 'SIM local=0' not in text and 'NiagaraRibbonRendererProperties' in text
    assert 'USER User.OrbitBladePosition' in text and 'USER User.OrbitRibbonSpawnRate' in text
    report['visuals'][str(school)]={'source':style.source_visual.get_path_name(),'trail':style.trail.get_path_name(),'transform':str(style.source_transform)}
for skill in [d,orbit]:
    cold=skill.enchantment_audio[u.UmbraWeaponDamageType.COLD];poison=skill.enchantment_audio[u.UmbraWeaponDamageType.POISON]
    assert cold.loop.get_name()=='SW_Enchantment_ColdWind' and cold.detail_loop.get_name()=='SW_Enchantment_Sparkly'
    assert abs(cold.loop_volume-.4)<.001 and abs(cold.detail_volume-.22)<.001
    assert poison.loop.get_name()=='SW_Enchantment_Underwater' and not poison.detail_loop
    assert [x.get_name() for x in poison.accents]==['SW_Enchantment_Sizzle14','SW_Enchantment_Sizzle12']
    assert abs(poison.loop_volume-.4)<.001 and abs(poison.accent_volume-.5)<.001
    assert abs(poison.interval_min-.15)<.001 and abs(poison.interval_max-.5)<.001
    assert cold.loop.get_editor_property('looping') and cold.detail_loop.get_editor_property('looping') and poison.loop.get_editor_property('looping')
    assert not any(x.get_editor_property('looping') for x in poison.accents)
    report['audio'][skill.get_name()]={'Cold':str(cold),'Poison':str(poison),'attenuation':str(skill.skill_attenuation),'volume':skill.skill_sound_volume}
report['result']='passed'
(out/'readback.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()


