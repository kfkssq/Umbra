"""Offline authoring checks; runtime/GAS coverage is Umbra.Equipment.LevelTemplates."""
import unittest
import equipment_progression_data as d
class Templates(unittest.TestCase):
 def test_slot_relative_boundaries(self):
  self.assertEqual(d.classify_armor('Hands',4,'x')[0],'Medium')
  self.assertEqual(d.classify_armor('Hands',4.1,'x')[0],'Heavy')
  self.assertEqual(d.classify_armor('Chest',4.1,'x')[0],'Light')
 def test_source_validation(self):
  for weight in [-1,float('nan'),float('inf')]:
   with self.assertRaises(ValueError):d.classify_armor('Head',weight,'x')
 def test_overrides_precede_inference(self):
  d.OVERRIDES['test']={'template':'Light'}
  try:self.assertEqual(d.classify_armor('Chest',20,'test')[0],'Light')
  finally:del d.OVERRIDES['test']
 def test_rates_and_equal_defense_budgets(self):
  self.assertTrue(all(.25<=r<=3 for r in d.RATES.values()))
  self.assertGreater(d.RATES['Dagger'],d.RATES['TwoHandedMace'])
  for a,m in d.ARMOR_FACTORS.values():self.assertAlmostEqual(a+m,2)
if __name__=='__main__':unittest.main()
