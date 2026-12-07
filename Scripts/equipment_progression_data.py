"""Versioned authoring inputs for equipment progression; source numbers are provenance, not damage budgets."""
import math
VERSION = 1
RATES = {
 'Dagger':1.6, 'Rapier':1.25, 'OneHandedSword':1., 'OneHandedAxe':1., 'OneHandedMace':.9,
 'TwoHandedSword':.75, 'TwoHandedAxe':.75, 'TwoHandedMace':.75, 'ColossalWeapon':.65,
 'Spear':1., 'Halberd':.8, 'Katana':1.1, 'Twinblade':1.2, 'HeavyThrustingSword':.85,
 'Flail':.9, 'Scythe':.85, 'Fist':1.5, 'Claw':1.5, 'Whip':1.2, 'Torch':1.,
}
# Slot-relative boundaries in source weight units; explicit overrides win.
ARMOR_BOUNDS = {'Head':(3.,5.), 'Chest':(7.,12.), 'Hands':(2.,4.), 'Legs':(4.,7.)}
ARMOR_BASE = {'Head':20., 'Chest':45., 'Hands':12., 'Legs':23.}
ARMOR_FACTORS = {'Light':(.65,1.35), 'Medium':(1.,1.), 'Heavy':(1.35,.65)}
# Keys are ER_<table>_<row>. Add reviewed exceptions here, never edit generated reports.
OVERRIDES = {}

def classify_armor(slot, weight, source_id):
 override = OVERRIDES.get(source_id, {}).get('template')
 if override:
  if override not in ARMOR_FACTORS: raise ValueError('Unknown armor override: '+override)
  return override, 'explicit override'
 if slot not in ARMOR_BOUNDS or not math.isfinite(weight) or weight < 0: raise ValueError('Invalid armor source')
 light, heavy = ARMOR_BOUNDS[slot]
 return ('Light' if weight <= light else 'Medium' if weight <= heavy else 'Heavy'), 'slot-relative source weight'
