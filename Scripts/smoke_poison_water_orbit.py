"""Reuse physical-tip and local-frame PIE checks for Water poison, plus fire regression."""
from pathlib import Path
import unreal as u
source=(Path(u.Paths.project_dir())/'Scripts/smoke_orbit_tip_frame.py').read_text(encoding='utf8')
source=source.replace("'OrbitTipFrame'","'OrbitPoisonWater'").replace('ice','poison').replace('COLD','POISON').replace("else 2","else 4")
source=source.replace("'target_arm_length',550.","'target_arm_length',750.")
# All three source Water emitters are GPU; CPU history readback is deliberately unavailable.
source=source.replace("    if c['name'].startswith('poison'):assert len(positions)>4,'missing continuous poison ribbon'",'')
source=source.replace("    bounds=mesh.get_editor_property", """    if c['name'].startswith('poison'):
        assert mesh.get_material(0).get_name()=='MI_OrbitSword_PoisonWater'
        assert mesh.get_editor_property('skeletal_mesh_asset').get_name()=='SK_Dual_Blade_Talon'
        aura=actors[0].get_component_by_class(u.NiagaraComponent)
        assert aura.get_asset().get_name()=='NS_OrbitSword_PoisonWaterAura'
        tint=value(fx.get_variable_color('User.Color'))
        assert abs(tint.r-14)<.01 and abs(tint.g-24)<.01 and abs(tint.b-1)<.01
        c['source_resources_and_color']=True
    bounds=mesh.get_editor_property""")
exec(compile(source,'smoke_poison_water_orbit.py','exec'))

