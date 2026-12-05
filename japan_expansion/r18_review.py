"""R18 timing, duplicate reward, funded equipment and role contracts."""
import copy,unittest
import build as b
from UNIQUE_UNIT_EVENTS_review import DeferredWorld,eligible,snapshot
import unique_divisions as u

class World(DeferredWorld):
 def command(self,node,actor):
  gate=b.get(node,'trigger')
  if gate and not self.test(gate,actor):return
  typ=b.get(node,'type')
  if typ in ('allow_convoy_escorts','convoy_prod_mod','convoy_def_eff'):
   self.properties[actor,typ,b.get(node,'which'),None]+=float(b.get(node,'value',0));return
  return super().command(node,actor)

class Review(unittest.TestCase):
 def test_global_transport_discount_does_not_compound_on_reinstall(self):
  import tempfile,shutil,hashlib
  from pathlib import Path
  import global_unit_balance as g
  with tempfile.TemporaryDirectory() as temporary:
   target=Path(temporary);folder=target/'db/units/divisions';folder.mkdir(parents=True)
   for unit in ('transport_plane','naval_bomber'):shutil.copy2(b.SOURCE/'db/units/divisions'/(unit+'.txt'),folder/(unit+'.txt'))
   g.install(target,b.read,b.write,b.parse,b.serialise)
   before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob('*.txt')}
   g.install(target,b.read,b.write,b.parse,b.serialise)
   self.assertEqual(before,{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.glob('*.txt')})
 def award(self,unit,year,known):
  w=World(year,known);before=copy.deepcopy(w.resources['JAP']);self.assertTrue(eligible(w,'unique_intro_'+unit))
  w.dispatch('unique_intro_'+unit);self.assertEqual(len(w.human_waiting),1);w.acknowledge()
  self.assertEqual(w.resources['JAP'],before)
  self.assertTrue(w.flags['JX_UNIQUE_INTRO_'+unit.upper()+'_DONE'])
  self.assertFalse(w.flags.get('JX_UNIQUE_INTRO_'+unit.upper()+'_IN_PROGRESS'))
  after=snapshot(w);w.dispatch('unique_activate_'+unit);self.assertEqual(snapshot(w),after)
  for division in w.deployed_units:self.assertEqual(division['strength'],100)
  return w
 def test_teishin_has_one_transport_and_costs_no_resources(self):
  for research,model in (({1680},0),({1680,4250},1),({1680,4260,4270},3),({1680,15190},5)):
   w=self.award('d_15',1942,research)
   self.assertEqual([d['type'] for d in w.deployed_units],['d_15','transport_plane'])
   self.assertEqual(w.deployed_units[-1]['model'],model)
 def test_teishin_waits_for_year_research_and_airfield(self):
  for year,known in ((1941,{1680}),(1942,set())):self.assertFalse(eligible(World(year,known),'unique_intro_d_15'))
  w=World(1942,{1680});w.buildings[1552,'air_base']=0;self.assertFalse(eligible(w,'unique_intro_d_15'))
 def test_zero_unlocks_from_either_fighter_branch(self):
  for tech in (4060,4070):self.assertEqual(self.award('d_16',1940,{tech}).deployed_units[0]['model'],0)
 def test_zero_upgrades_from_either_branch_without_another_gift(self):
  for tech,model,year in ((4090,1,1943),(15000,2,1945),(15010,3,1948)):
   w=self.award('d_16',year,{4060,tech});self.assertEqual(w.deployed_units[0]['model'],model)
   self.assertEqual(len(w.deployed_units),1)
 def test_lost_base_resets_request_without_sacrificing_reward(self):
  w=World(1943,{4090});w.dispatch('unique_intro_d_22');w.controlled[1552]='USA';w.acknowledge()
  self.assertFalse(w.deployed_units);self.assertFalse(w.flags.get('JX_UNIQUE_INTRO_D_22_IN_PROGRESS'))
  w.controlled[1552]='JAP';w.dispatch('unique_intro_d_22');w.acknowledge();self.assertEqual(len(w.deployed_units),1)
 def test_snlf_two_complete_groups_and_night_fighter_one_wing(self):
  self.assertEqual(len(self.award('d_23',1937,{1590}).deployed_units),2)
  self.assertEqual(len(self.award('d_22',1943,{4090}).deployed_units),1)
 def test_all_new_upgrades_respect_date_and_research(self):
  for unit in ('d_22','d_23'):
   info=u.CLASSES[unit]
   for tech,index in info['techpairs']:
    w=self.award(unit,info['years'][index],{info['tech'],tech})
    self.assertEqual(w.deployed_units[0]['model'],index)
 def test_kaibokan_rewards_once_and_progression_is_ordered(self):
  w=World(1944,{3070,12000});before=copy.deepcopy(w.resources['JAP'])
  self.assertFalse(eligible(w,'r18_kaibokan_2'))
  for stage in (1,2,3):
   key='r18_kaibokan_'+str(stage);self.assertTrue(eligible(w,key));w.dispatch(key)
   after=copy.deepcopy(w.properties)
   e=next(e for e in b.EVENTS if e.key==key)
   for c in e.actions[0].commands:w.command(b.parse(b.resolve(c)),'JAP')
   self.assertEqual(after,w.properties)
  self.assertEqual(w.properties['JAP','escort_pool','-1',None],380)
  self.assertEqual(w.properties['JAP','convoy_prod_mod','escorts',None],30)
  self.assertAlmostEqual(w.properties['JAP','convoy_def_eff',None,None],.1)
  self.assertEqual(w.resources['JAP'],before)
 def test_aircraft_role_survives_saved_additive_modifiers(self):
  # The previous campaign accumulated +5 naval attack across these families.
  for i in range(5):
   patrol=u.models('d_14')[i];strike=u.models('d_17')[i]
   p=float(b.get(patrol,'navalattack'))+1.25;s=float(b.get(strike,'navalattack'))+5.5
   self.assertGreater(s,p*2.5)
   self.assertGreater(float(b.get(patrol,'range')),float(b.get(strike,'range')))
  for unit,factor in (('d_14',.25),('d_17',1.1)):
   clone=u._clone(b.parse('type = naval_attack which = naval_bomber value = 5'),'naval_bomber',unit)
   self.assertAlmostEqual(float(b.get(clone,'value')),5*factor)
 def test_new_roles_have_real_drawbacks_and_affordable_production(self):
  for unit in ('d_15','d_22','d_23'):
   info=u.CLASSES[unit];parents=b.getall(u._root(info['base']),'model')
   for m,index in zip(u.models(unit),info['base_models']):
    parent=parents[index];self.assertLess(float(b.get(m,'cost'))*float(b.get(m,'buildtime')),float(b.get(parent,'cost'))*float(b.get(parent,'buildtime')))
    vulnerability='airdefence' if unit=='d_22' else 'defensiveness'
    self.assertGreater(float(b.get(m,vulnerability)),float(b.get(parent,vulnerability)))
 def test_snlf_accepts_ka_mi_tank_support(self):
  import unique_attachments as a
  self.assertIn('d_23',a.ATTACHMENTS['b_03']['compatible'])
 def test_raw_vulnerability_corrections_remain(self):
  for m,p in zip(u.models('d_19'),[b.getall(u._root('infantry'),'model')[i] for i in u.CLASSES['d_19']['base_models']]):
   self.assertLess(float(b.get(m,'toughness')),float(b.get(p,'toughness')))
   self.assertGreater(float(b.get(m,'defensiveness')),float(b.get(p,'defensiveness')))
  import unique_attachments as a
  for unit in ('b_02','b_03'):
   for model in a.models(unit):self.assertLess(float(b.get(model,'defensiveness')),0);self.assertLess(float(b.get(model,'toughness')),0)
