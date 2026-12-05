"""Adversarial deployment, seasonal and resource tests. No game execution."""
import copy,json,unittest
from collections import defaultdict
import build as b
import r19_axis as r
from r18_review import World as BaseWorld
from simulate import BY_KEY

class World(BaseWorld):
 def __init__(self):
  super().__init__(1942);self.month=3;self.locals=defaultdict(set);self.countries.add('FIN')
  self.resources['GER'].update(energy=15000,supplies=8000,money=500,oil=300)
  self.controlled[163]=self.owned[163]='GER'
 def test(self,node,actor):
  out=[]
  for k,v in node:
   if k=='month':out.append(self.month>=int(v))
   elif k=='local_flag':out.append(v in self.locals[actor])
   else:out.append(super().test([(k,v)],actor))
  return all(out)
 def command(self,node,actor):
  gate=b.get(node,'trigger')
  if gate and not self.test(gate,actor):return
  kind=b.get(node,'type');which=b.get(node,'which')
  if kind=='local_setflag':self.locals[actor].add(which);return
  if kind=='local_clrflag':self.locals[actor].discard(which);return
  return super().command(node,actor)
 def poll(self,key):
  e=BY_KEY[key]
  if self.year<e.year or not self.test(b.parse(b.resolve(e.gate)),e.country):return False
  return self.action(key,0)

class Review(unittest.TestCase):
 def test_event_patch_inventory_does_not_treat_history_references_as_definitions(self):
  text='event = {\n id = 1\n trigger = {\n event = { id = 2 days = 90 }\n }\n action = { command = { type = setflag which = test } }\n}\nevent = { id = 2 action = { command = { } } }'
  self.assertEqual([b.get(n,'id') for _,_,n in b.event_spans(text)],['1','2'])
 def profile(self,name,tag,complete=False):
  return r.transform(b.parse(b.read(b.SOURCE/'ai'/name)),tag,name,complete)
 def test_balkan_switch_cannot_restore_half_army_garrison(self):
  n=self.profile('switch/GER_Baklans.ai','GER')
  self.assertEqual(float(b.get(n,'min_garrison_prop')),.1);self.assertEqual(float(b.get(n,'max_garrison_prop')),.22)
 def test_production_metadata_and_brigade_fittings_survive(self):
  source=b.get(b.parse(b.read(b.SOURCE/'ai/ger_1941.ai')),'military')
  new=b.get(self.profile('ger_1941.ai','GER',True),'military')
  for key in ('max_batch_peace','max_batch_war','max_batch_home_front','artillery','engineer','escort','naval_asw'):self.assertEqual(b.get(source,key),b.get(new,key),key)
  self.assertEqual(sum(float(v) for k,v in new if k in r.ALL_UNITS),100)
 def test_all_country_production_budgets_total_one_hundred(self):
  for tag,values in r.PRODUCTION.items():self.assertEqual(sum(values.values()),100,tag)
 def test_ai_profile_transform_does_not_compound_on_reinstall(self):
  n=self.profile('ger_1941.ai','GER',True);old=copy.deepcopy(n);r.transform(n,'GER','ger_1941.ai',True);self.assertEqual(n,old)
 def test_northern_and_baltic_ports_are_not_ignored(self):
  n=self.profile('switch/GER_Baltic_Russia.ai','GER');g=b.get(n,'garrison');ignored={v for _,v in b.get(g,'ignore',[])}
  self.assertFalse(ignored & {'525','531','517','181','184','259'})
 def test_greece_does_not_exclude_british_fronts(self):
  n=self.profile('switch/ITA_Greece_Attack.ai','ITA')
  self.assertEqual(b.get(b.get(b.get(n,'garrison'),'country_priorities'),'ENG'),'100')
 def test_finnish_reinforcements_and_retreat_policy(self):
  n=self.profile('FIN_1941.ai','FIN',True)
  self.assertEqual(float(b.get(n,'reinforcement')),1);self.assertEqual(b.get(b.get(n,'front'),'distrib_vs_ai'),'op_defensive')
 def test_german_recall_profile_can_recall_its_expeditionaries(self):
  n=self.profile('switch/GER_ITA_Recall_Defense.ai','GER');self.assertEqual(float(b.get(n,'exp_force_ratio')),0)
 def test_seasonal_profile_does_not_redirect_german_armies_to_japan(self):
  n=r.transform(b.parse('switch = no'),'GER','summer')
  self.assertIn('JAP',{v for k,v in b.get(n,'no_exp_forces_to')})
  self.assertIsNone(b.get(n,'military'))
 def test_summer_policy_still_fires_during_us_war(self):
  w=World();w.addwar('GER','SOV');w.addwar('GER','USA');self.assertTrue(w.poll('r19_ger_summer'))
  self.assertIn('R19_SUMMER',w.locals['GER']);self.assertFalse(w.poll('r19_ger_summer'))
  w.month=10;self.assertTrue(w.poll('r19_ger_winter'));self.assertNotIn('R19_SUMMER',w.locals['GER'])
  w.year=1943;w.month=3;self.assertTrue(w.poll('r19_ger_summer'))
 def test_refineries_spend_german_resources_without_charging_japan(self):
  w=World();w.addwar('GER','ENG');japan=copy.deepcopy(w.resources['JAP'])
  self.assertTrue(w.poll('r19_refinery_order'));self.assertEqual(w.resources['GER']['energy'],10000)
  w.dispatch('r19_refinery_finish');self.assertEqual(w.properties['GER','free_oil',None,None],20)
  self.assertEqual(w.properties['GER','free_energy',None,None],-60)
  after=copy.deepcopy(w.properties);w.dispatch('r19_refinery_finish');self.assertEqual(w.properties,after)
  self.assertEqual(w.resources['JAP'],japan);self.assertFalse(w.poll('r19_refinery_order'))
 def test_second_refinery_is_bounded_and_requires_an_actual_fuel_shortage(self):
  w=World();w.addwar('GER','ENG');w.addwar('GER','SOV');w.poll('r19_refinery_order');w.dispatch('r19_refinery_finish')
  w.resources['GER']['oil']=2000;self.assertFalse(w.poll('r19_refinery2_order'))
  w.resources['GER']['oil']=100;self.assertTrue(w.poll('r19_refinery2_order'));w.dispatch('r19_refinery2_finish')
  self.assertEqual(w.properties['GER','free_oil',None,None],40);self.assertEqual(w.properties['GER','free_energy',None,None],-120)
  self.assertFalse(w.poll('r19_refinery2_order'))
 def test_lost_refinery_site_refunds_and_does_not_create_fuel(self):
  w=World();w.addwar('GER','ENG');w.poll('r19_refinery_order');w.controlled[163]='SOV';w.dispatch('r19_refinery_finish')
  self.assertEqual(w.properties['GER','free_oil',None,None],0);self.assertFalse(w.flags.get('JX_R19_REFINERY_READY'))
 def test_german_recruitment_ends_once_and_is_not_permanent(self):
  w=World();w.addwar('GER','SOV');self.assertTrue(w.poll('r19_recruiting'));self.assertFalse(w.poll('r19_recruiting'))
  self.assertAlmostEqual(w.properties['GER','free_manpower',None,None],.35)
  w.year=1945;self.assertTrue(w.poll('r19_recruiting_end'));self.assertEqual(w.properties['GER','free_manpower',None,None],0)
 def test_finland_support_is_available_before_barbarossa_and_reduces_vulnerability(self):
  e=BY_KEY['finland_support'];self.assertEqual(e.year,1939);self.assertNotIn('country = GER',e.gate)
  for a in e.actions:
   for command in a.commands:
    c=b.parse(command)
    if b.get(c,'type')=='frozen_defense':self.assertLess(float(b.get(c,'value')),0)
 def test_italian_shipping_is_paid_once_with_a_friendly_port(self):
  w=World();w.addwar('ITA','ENG');w.controlled[750]='ITA';w.resources['ITA'].update(supplies=1000,money=100)
  self.assertTrue(w.poll('r19_ita_shipping'));self.assertEqual(w.properties['ITA','transport_pool','-1',None],100)
  self.assertEqual(w.properties['ITA','escort_pool','-1',None],40);self.assertFalse(w.poll('r19_ita_shipping'))

def installed_audit():
 from pathlib import Path
 rows=[]
 for path in (b.TARGET/'ai').rglob('*.ai'):
  import re
  match=re.match(r'(GER|ITA|FIN)_',path.name,re.I)
  if not match:continue
  tag=match[1].upper();n=b.parse(b.read(path));lo,hi,_,_=r.ALLOC[tag]
  assert float(b.get(n,'min_garrison_prop'))==lo and float(b.get(n,'max_garrison_prop'))==hi,path
  assert float(b.get(n,'reinforcement'))==1,path
  g=b.get(n,'garrison');ignored={v for _,v in b.get(g,'ignore',[])}
  assert not ignored & {str(p) for p in r.PORTS[tag]},path
  rows.append(str(path.relative_to(b.TARGET)).replace('\\','/'))
 assert len(rows)>25
 for season,distribution in (('summer','reactive'),('winter','op_defensive')):
  path=b.TARGET/'ai/jx'/('r19_ger_'+season+'.ai');node=b.parse(b.read(path))
  assert b.get(b.get(node,'front'),'distrib_vs_ai')==distribution
  assert float(b.get(node,'min_garrison_prop'))==.10
  assert b.get(node,'military') is None # Partial switch must retain production.
  rows.append(str(path.relative_to(b.TARGET)).replace('\\','/'))
 receipt=json.loads((b.TARGET/'Japan Rising Documentation/R19_AI_INSTALL.json').read_text())
 for row in receipt['profiles']:
  if row['production_rebalanced']:
   military=b.get(b.parse(b.read(b.TARGET/row['path'])),'military')
   assert sum(float(v) for k,v in military if k in r.ALL_UNITS)==100,row['path']
 # Native spring trigger cannot retain the US-war exclusion.
 spring=next(n for _,_,n in b.event_spans(b.read(b.TARGET/'db/events/AI/AI_GER.txt')) if b.get(n,'id')=='3003022')
 assert 'USA' not in b.serialise(b.get(spring,'trigger'))
 sov=[]
 for eid,days in ((1000419,120),(1000420,150),(1000424,120)):
  e=next(n for _,_,n in b.event_spans(b.read(b.TARGET/'db/events/Add_on.txt')) if b.get(n,'id')==str(eid));t=b.serialise(b.get(e,'trigger'))
  assert 'days = '+str(days) in t and 'value = 25' in t;sov.append(dict(event=eid,delay=days))
 north=next(n for _,_,n in b.event_spans(b.read(b.TARGET/'db/events/Mods.txt')) if b.get(n,'id')=='9300458')
 # A partial loss of northern Finland still permits exactly four original
 # units to arrive at one friendly fallback, never at an enemy-held base.
 for safe in (517,514,515,525,None):
  w=World();w.groups['FIN']='Axis';w.addwar('GER','SOV');w.addwar('FIN','SOV');activated=[];corps=[]
  for p in (517,514,515,525):w.controlled[p]='SOV'
  if safe:w.controlled[safe]='FIN'
  for k,action in north:
   if not k.startswith('action'):continue
   for c in b.getall(action,'command'):
    if b.get(c,'trigger') and not w.test(b.get(c,'trigger'),'GER'):continue
    if b.get(c,'type')=='activate_division':activated.append((b.get(c,'which'),b.get(c,'value'),b.get(c,'where')))
    if b.get(c,'type')=='add_corps':corps.append(b.get(c,'where'))
  assert len(activated)==(4 if safe else 0),(safe,activated)
  if safe:assert {p for _,_,p in activated}=={str(safe)} and len(corps)==2
 source=next((b.SOURCE/'scenarios/1933').glob('german*.inc'));country=b.get(b.parse(b.read(source)),'country')
 seeds={b.get(b.get(n,'id',[]),'id'):n for n in b.getall(country,'landdivision') if b.get(b.get(n,'id',[]),'type')=='14500'}
 assert all(i in seeds and b.get(seeds[i],'dormant')=='yes' and b.get(seeds[i],'locked')!='yes' for i in ('2046','2047','2048','2049'))
 report=dict(version=b.VERSION,passed=True,patched_profiles=len(rows),profiles=sorted(rows),soviet_reserve_delays=sov,northern_original_units=4,northern_safe_site_cases=5,
              spring_switch_works_during_us_war=True,game_run=False,
              limits='Cold checks validate profiles, gates, costs and delivery invariants. They cannot prove AI pathfinding, actual front allocation, convoy delivery or German survival until any date.')
 (b.HERE/'R19_AI_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
