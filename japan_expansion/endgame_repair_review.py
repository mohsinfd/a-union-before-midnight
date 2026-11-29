import copy,unittest,heapq
import build as b
import simulate
from settlement_reliability_review import World
BY=simulate.BY_KEY
class EndgameReview(unittest.TestCase):
 def test_delayed_indian_successor_becomes_puppet(self):
  class Delayed(World):
   def command(self,n,actor):
    condition=b.get(n,'trigger')
    if condition and not self.test(condition,actor):return
    if b.get(n,'type')=='trigger' and b.get(n,'which')==str(BY['india_withdraw'].id):
     self.sequence+=1;heapq.heappush(self.queue,(self.day+1,self.sequence,'india_withdraw'));return
    super().command(n,actor)
  w=Delayed();w.countries.discard('IND');w.national_losses['U02']=90
  w.addwar('JAP','U02')
  _,ps=b.source_country('IND')
  for p in ps:w.owned[p]='U02';w.controlled[p]='JAP'
  self.assertTrue(w.action('india',0));queued=copy.deepcopy(w.queue);w.cached('india',0);self.assertEqual(w.queue,queued);w.advance(1)
  self.assertIn('IND',w.countries);self.assertNotIn('IND',w.masters)
  w.advance(5);self.assertEqual(w.masters.get('IND'),'JAP');self.assertIn('JX_india_SETTLED',w.flags)
  self.assertTrue(w.atwar('JAP','USA'));self.assertTrue(w.atwar('JAP','SOV'))
 def test_reserve_and_expiry_are_once_only(self):
  w=World();before=w.resources['JAP']['manpower'];w.dispatch('r156_war_reserve')
  self.assertEqual(w.resources['JAP']['manpower'],before+300)
  props=copy.deepcopy(w.properties);w.cached('r156_war_reserve',0);self.assertEqual(w.properties,props)
  w.advance(1080);self.assertNotIn('JX_R156_SUPPORT',w.flags)
  self.assertEqual(w.properties['JAP','free_manpower',None,None],0)
  self.assertEqual(w.properties['JAP','free_oil',None,None],0)
  before=copy.deepcopy(w.properties);w.cached('r156_support_end',0);self.assertEqual(w.properties,before)
 def test_peace_stops_only_own_supplement(self):
  w=World();w.properties['JAP','free_manpower',None,None]=.65
  w.dispatch('r156_war_reserve');w.wars={x for x in w.wars if not ('JAP' in x and ('USA' in x or 'ENG' in x))}
  w.dispatch('r156_peacetime_support_end');self.assertAlmostEqual(w.properties['JAP','free_manpower',None,None],.65)
 def test_mainland_threshold_and_intact_army(self):
  w=World();w.national_losses['USA']=25;w.controlled[1887]='JAP';w.armies['USA']=74
  self.assertTrue(w.test(b.parse(b.resolve(BY['us_mainland'].gate)),'JAP'))
  w.national_losses['USA']=24;self.assertFalse(w.test(b.parse(b.resolve(BY['us_mainland'].gate)),'JAP'))
  w.national_losses['USA']=25;w.armies['USA']=101;self.assertFalse(w.test(b.parse(b.resolve(BY['us_mainland'].gate)),'JAP'))

 def test_fuel_can_be_ordered_before_reserves_are_almost_empty(self):
  w=World();w.flags.update(JX_strategic_storage_DONE=1,JX_war_fuel_DONE=1)
  w.resources['JAP']['oil']=35000;w.resources['JAP']['energy']=100000
  before=w.resources['JAP']['energy']
  self.assertTrue(w.action('wartime_fuel_batch',2))
  self.assertEqual(w.resources['JAP']['energy'],before-24000)
  w.advance(45)
  self.assertEqual(w.resources['JAP']['oil'],47000)
