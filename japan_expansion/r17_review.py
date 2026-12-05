"""Focused R17 command-contract tests. This is not an engine emulator."""
import unittest,copy
import build as b
import unique_divisions as u
import r17_campaign as r
from r16_review import poll
from settlement_reliability_review import World
BY={e.key:e for e in b.EVENTS}
def num(node,key):return float(b.get(node,key,0))
class R17Review(unittest.TestCase):
 def test_new_land_first_issues_are_free_full_and_nonrepeatable(self):
  for unit in r.NEW_CLASSES:
   w=World();w.year=1937;w.technologies=set(map(str,{r.NEW_CLASSES[unit]['tech']}));before=copy.deepcopy(w.resources['JAP'])
   self.assertTrue(w.action('r17_intro_'+unit,0));self.assertEqual(w.resources['JAP'],before)
   self.assertIn(('JAP',unit),w.activated);self.assertEqual(len(w.deployed_units),1)
   self.assertEqual(w.deployed_units[0]['strength'],100);self.assertEqual(w.deployed_units[0]['type'],unit)
   w.cached('r17_intro_'+unit);self.assertEqual(len(w.deployed_units),1)
 def test_first_issue_waits_for_research_and_real_assembly_site(self):
  w=World();w.year=1935;w.technologies=set();self.assertFalse(w.action('r17_intro_d_20',0))
  w.technologies=set(map(str,{1250}))
  for p in (1552,1554,1557,1549):w.controlled[p]='ENG'
  self.assertFalse(w.action('r17_intro_d_20',0));self.assertFalse(w.deployed_units)
 def test_first_issue_uses_latest_eligible_researched_model(self):
  w=World();w.year=1942;w.technologies=set(map(str,{1250,1270}));self.assertTrue(w.action('r17_intro_d_20',0))
  self.assertEqual(w.deployed_units[0]['model'],2);self.assertIn(2,w.models['JAP','d_20'])
 def test_early_research_cannot_skip_service_year(self):
  w=World();w.year=1935;w.technologies=set(map(str,{1250,1260}));w.action('r17_intro_d_20',0)
  self.assertEqual(w.deployed_units[0]['model'],0)
 def test_later_research_opens_upgrades_without_more_free_divisions(self):
  w=World();w.year=1935;w.technologies=set(map(str,{1250}));w.action('r17_intro_d_20',0)
  w.year=1939;w.technologies.add('1260');self.assertTrue(poll(w,'unique_upgrade_d_20_1'))
  self.assertIn(1,w.models['JAP','d_20']);self.assertEqual(len(w.deployed_units),1)
 def test_land_roles_have_real_cost_and_combat_tradeoffs(self):
  for unit in r.NEW_CLASSES:
   info=r.NEW_CLASSES[unit];base=u._root(info['base']);m=u.models(unit)[0];parent=b.getall(base,'model')[info['base_models'][0]]
   self.assertLess(num(m,'cost')*num(m,'buildtime'),num(parent,'cost')*num(parent,'buildtime'))
   self.assertLess(num(m,'softattack'),num(parent,'softattack'));self.assertLess(num(m,'supplyconsumption'),num(parent,'supplyconsumption'))
  light=u.models('d_21')[0];parent=b.getall(u._root('motorized'),'model')[0]
  self.assertLess(num(light,'fuelconsumption'),num(parent,'fuelconsumption')*.6)
  assault=u.models('d_19')[1];parent=b.getall(u._root('infantry'),'model')[10]
  self.assertGreater(num(assault,'softattack'),num(parent,'softattack'));self.assertGreater(num(assault,'cost')*num(assault,'buildtime'),num(parent,'cost')*num(parent,'buildtime'))
 def test_patrol_and_strike_aircraft_are_materially_different(self):
  for patrol,strike in zip(u.models('d_14'),u.models('d_17')):
   self.assertGreater(num(patrol,'range'),num(strike,'range')*1.3)
   self.assertGreater(num(patrol,'surfacedetectioncapability'),num(strike,'surfacedetectioncapability'))
   self.assertGreater(num(strike,'navalattack'),num(patrol,'navalattack')*3)
   self.assertLess(num(patrol,'fuelconsumption'),num(strike,'fuelconsumption'))
 def test_no_invented_unit_stat_keys(self):
  for unit,info in u.CLASSES.items():
   allowed={k for parent in b.getall(u._root(info['base']),'model') for k,v in parent}
   for model in u.models(unit):self.assertTrue({k for k,v in model}<=allowed,(unit,{k for k,v in model}-allowed))
 def test_industry_is_finite_and_includes_inputs(self):
  w=World();before=w.free_ic['JAP']
  for year in (1934,1936,1939):
   w.year=year;self.assertTrue(w.action('r17_industry_'+str(year),0));w.cached('r17_industry_'+str(year))
  self.assertEqual(w.free_ic['JAP']-before,18)
  for typ,amount in (('free_energy',36),('free_metal',18),('free_rare_materials',9)):
   self.assertEqual(w.properties['JAP',typ,None,None],amount)
 def test_subsidised_battleships_are_two_paid_queue_orders_once(self):
  w=World();w.year=1937;w.technologies=set(map(str,{3490}));before=w.resources['JAP'].copy()
  self.assertTrue(w.action('r17_yamato',0));self.assertEqual(len(w.orders),2);self.assertFalse(w.deployed_units)
  self.assertEqual(w.resources['JAP']['money'],before['money']-200);self.assertEqual(w.resources['JAP']['supplies'],before['supplies']-1500)
  w.cached('r17_yamato');self.assertEqual(len(w.orders),2)
  orders=[b.parse(c) for c in BY['r17_yamato'].actions[0].commands if b.get(b.parse(c),'type')=='build_division']
  self.assertEqual({b.get(c,'name') for c in orders},{'Yamato','Musashi'})
  for c in orders:self.assertEqual(b.get(c,'cost'),'-2');self.assertEqual(b.get(c,'when'),'1');self.assertIsNone(b.get(c,'value'))
 def test_battleship_order_requires_research_money_and_crew_reserve(self):
  w=World();w.year=1937;w.technologies=set();self.assertFalse(w.action('r17_yamato',0))
  w.technologies=set(map(str,{3490}));w.resources['JAP']['manpower']=19;self.assertFalse(w.action('r17_yamato',0));self.assertFalse(w.orders)
  w.resources['JAP']['manpower']=500;w.technologies.add('12050');self.assertFalse(w.action('r17_yamato',0))
 def test_new_models_have_complete_research_and_terrain_rows(self):
  rows={line.split(';')[0] for line in b.read(b.SOURCE/'db/units/modifiers.csv').splitlines()}
  for unit,info in r.NEW_CLASSES.items():
   self.assertEqual(len(u.models(unit)),len(info['techpairs']))
   self.assertTrue(set(u.TERRAIN_BONUSES.get(unit,{}))<=rows)
