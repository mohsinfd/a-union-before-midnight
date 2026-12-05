import copy,unittest
import build as b
import simulate
from settlement_reliability_review import World
BY=simulate.BY_KEY

def poll(w,key,index=0):
 e=BY[key];actor=e.country or 'MAN'
 if e.gate and not w.test(b.parse(b.resolve(e.gate)),actor):return False
 return w.action(key,index)

def recruitment_world():
 w=World();w.wars.clear();w.year=1933;w.flags.pop('JX_ACTIVE',None)
 assert w.action('welcome',0)
 return w

def india_world():
 w=World();w.year=1942;w.countries.discard('IND');w.national_losses['U02']=90;w.addwar('JAP','U02')
 _,ps=b.source_country('IND')
 for p in ps:w.owned[p]='U02';w.controlled[p]='JAP'
 return w

class R16Review(unittest.TestCase):
 def test_recruiting_rates_replace_and_reverse(self):
  w=recruitment_world();slot=('JAP','free_manpower',None,None)
  self.assertAlmostEqual(w.properties[slot],.6)
  mp=w.resources['JAP']['manpower'];w.cached('welcome',0);self.assertEqual(w.resources['JAP']['manpower'],mp)
  w.addwar('JAP','CHI');self.assertTrue(poll(w,'r16_recruit_china'));self.assertAlmostEqual(w.properties[slot],1.5)
  w.addwar('JAP','USA');self.assertTrue(poll(w,'r16_recruit_major'));self.assertAlmostEqual(w.properties[slot],2.6)
  w.cached('r16_recruit_major',0);self.assertAlmostEqual(w.properties[slot],2.6)
  w.wars={frozenset(('JAP','CHI'))}
  self.assertTrue(poll(w,'r16_recruit_china'));self.assertAlmostEqual(w.properties[slot],1.5)
  w.wars.clear();self.assertTrue(poll(w,'r16_recruit_peace'));self.assertAlmostEqual(w.properties[slot],.6)
  w.addwar('JAP','SOV');self.assertTrue(poll(w,'r16_recruit_major'));self.assertAlmostEqual(w.properties[slot],2.6)
 def test_retired_supplements_cannot_stack_on_new_campaign(self):
  w=recruitment_world();slot=('JAP','free_manpower',None,None);w.year=1942;w.addwar('JAP','USA')
  w.cached('national_callup_1941',0);w.cached('r156_war_reserve',0)
  self.assertAlmostEqual(w.properties[slot],.6)
  w.cached('national_mobilization_end',0);w.cached('r156_support_end',0)
  self.assertAlmostEqual(w.properties[slot],.6)
 def test_indian_puppet_native_poll_handoff(self):
  w=india_world();self.assertTrue(w.action('india',0));before=copy.deepcopy(w.queue)
  w.cached('india',0);self.assertEqual(w.queue,before)
  self.assertTrue(poll(w,'r16_ind_raj'));self.assertIn('IND',w.countries);self.assertNotIn('U02',w.countries)
  self.assertTrue(poll(w,'r16_ind_confirm'));self.assertEqual(w.masters.get('IND'),'JAP')
  self.assertTrue(poll(w,'r16_ind_local'));self.assertEqual(w.owned[1517],'JAP')
  self.assertTrue(poll(w,'r16_ind_done'));self.assertIn('JX_india_SETTLED',w.flags);self.assertNotIn('JX_india_PENDING',w.flags)
  self.assertTrue(w.atwar('JAP','USA'));self.assertTrue(w.atwar('JAP','SOV'))
  before=copy.deepcopy((w.masters,w.owned,w.wars));w.cached('r16_ind_confirm',0);self.assertEqual((w.masters,w.owned,w.wars),before)
 def test_indian_neutral_policy_is_separate(self):
  w=india_world();w.action('india',2);poll(w,'r16_ind_raj');poll(w,'r16_ind_confirm');poll(w,'r16_ind_local');poll(w,'r16_ind_done')
  self.assertNotIn('IND',w.masters);self.assertNotEqual(w.owned[1517],'JAP');self.assertIn('JX_india_SETTLED',w.flags)
 def test_stuck_autosave_flags_are_recoverable(self):
  w=india_world();w.flags.update(JX_india_PENDING=1,JX_india_PUPPET=1,JX_india_BASES=1,JX_india_HELD_1517=1,JX_R156_INDIA_HANDOFF=1)
  self.assertTrue(poll(w,'r16_ind_raj'));self.assertTrue(poll(w,'r16_ind_confirm'));self.assertTrue(poll(w,'r16_ind_local'));self.assertTrue(poll(w,'r16_ind_done'))
  self.assertEqual(w.masters.get('IND'),'JAP');self.assertNotIn('JX_india_PENDING',w.flags)
 def test_access_is_ordered_before_war_exit(self):
  w=india_world();w.action('india',0);original=w.command;seen=[]
  def observing(n,actor):
   trigger=b.get(n,'trigger')
   if trigger and not w.test(trigger,actor):return
   if b.get(n,'type') in ('leave_alliance','peace'):
    self.assertIn((actor,'JAP'),w.access);self.assertIn(('JAP',actor),w.access);seen.append(b.get(n,'type'))
   original(n,actor)
  w.command=observing;poll(w,'r16_ind_raj');self.assertEqual(seen,['leave_alliance','peace'])
 def test_cancel_pending_india_is_terminal(self):
  w=india_world();w.action('india',0);self.assertTrue(w.action('india',len(BY['india'].actions)-1))
  self.assertNotIn('JX_india_PENDING',w.flags);self.assertFalse(poll(w,'r16_ind_raj'))
  before=copy.deepcopy((w.masters,w.wars));w.cached('r16_ind_confirm',0);self.assertEqual((w.masters,w.wars),before)
 def test_timeout_cannot_warn_after_completion(self):
  w=india_world();w.action('india',0);poll(w,'r16_ind_raj');poll(w,'r16_ind_confirm');poll(w,'r16_ind_local');poll(w,'r16_ind_done');w.advance(10)
  self.assertFalse(poll(w,'r16_india_late'))
 def test_timeout_warns_once_and_can_stop(self):
  w=india_world();w.action('india',0);w.advance(10);self.assertTrue(poll(w,'r16_india_late'))
  self.assertFalse(poll(w,'r16_india_late'));self.assertTrue(w.action('india',len(BY['india'].actions)-1));self.assertFalse(poll(w,'r16_ind_raj'))
 def test_mobilisation_does_not_close_american_offer(self):
  w=World();w.national_losses['USA']=25;w.armies['USA']=250;w.controlled[1887]='JAP'
  self.assertTrue(w.test(b.parse(b.resolve(BY['us_mainland'].gate)),'JAP'))
  w.national_losses['USA']=24;self.assertFalse(w.test(b.parse(b.resolve(BY['us_mainland'].gate)),'JAP'))
 def test_refusal_retry_is_thirty_days(self):
  w=World();w.flags.update(JX_US_INV_PENDING=1,JX_US_INV_ACCEPTED=0)
  w.action('us_inv_refused',0)
  self.assertTrue(any(q[2]=='us_inv_return' and q[0]==30 for q in w.queue))
  w.advance(29);self.assertIn('JX_US_INV_WAIT',w.flags)
  w.advance(1);self.assertNotIn('JX_US_INV_WAIT',w.flags)
 def test_country_stop_options_and_indian_legacy_retirement(self):
  for e in b.EVENTS:
   if e.decision and e.module=='settlements':self.assertTrue(any('permanently; keep' in a.name for a in e.actions),e.key)
  for suffix in ('prepare','withdraw','commit','local','verify','failed'):
   self.assertFalse(any(a.commands for a in BY['india_'+suffix].actions))


 def test_major_war_recruits_nine_hundred_thirty_six_per_game_year(self):
  w=recruitment_world();w.addwar('JAP','USA');poll(w,'r16_recruit_major')
  before=w.resources['JAP']['manpower'];w.advance(360)
  self.assertAlmostEqual(w.resources['JAP']['manpower']-before,936)
 def test_existing_indian_governments_merge_before_confirmation(self):
  w=india_world();w.countries.add('IND');w.action('india',0)
  self.assertTrue(poll(w,'r16_ind_raj',1));self.assertTrue(poll(w,'r16_ind_merge'))
  self.assertNotIn('U02',w.countries);self.assertTrue(poll(w,'r16_ind_confirm'))
  poll(w,'r16_ind_local');self.assertTrue(poll(w,'r16_ind_done'))
  self.assertEqual(w.masters.get('IND'),'JAP')


class BackgroundUIReview(unittest.TestCase):
 def test_all_country_verifiers_run_outside_human_japan(self):
  for root in b.EVENTS:
   if root.module=='settlements' and root.decision and root.key!='india':
    e=BY[root.key+'_verify'];self.assertEqual(e.country,'',e.key)
    self.assertTrue(getattr(e,'engine_hidden',False),e.key)
    self.assertTrue(all(b.get(b.parse(c),'type') in {'setflag','clrflag'} for a in e.actions for c in a.commands),e.key)
 def test_early_verifier_keeps_agreement_pending(self):
  w=World();w.flags['JX_indonesia_PENDING']=1
  w.action('indonesia_verify',0);self.assertIn('JX_indonesia_PENDING',w.flags)
  self.assertNotIn('JX_indonesia_SETTLED',w.flags)
 def test_background_check_finishes_actual_country_terms(self):
  w=World();w.flags.update(JX_indonesia_PENDING=1,JX_indonesia_PUPPET=1)
  w.masters['INO']='JAP';w.wars.clear()
  self.assertTrue(poll(w,'r161_country_checks'))
  self.assertIn('JX_indonesia_SETTLED',w.flags);self.assertNotIn('JX_indonesia_PENDING',w.flags)
 def test_no_failed_or_confirmed_country_popups(self):
  for root in b.EVENTS:
   if root.module=='settlements' and root.decision and root.key!='india':
    for suffix in ('failed','confirmed'):
     e=BY[root.key+'_'+suffix];self.assertEqual(e.country,'',e.key)
     self.assertFalse(any(a.commands for a in e.actions),e.key)
 def test_actual_japanese_results_keep_their_actor(self):
  for key in ('r16_ind_confirm','merchant_prewar_finish_0','first_industry_finish_0'):
   self.assertEqual(BY[key].country,'JAP',key)
  self.assertEqual(len(BY['r16_ind_confirm'].actions),1)
  for e in b.EVENTS:
   if e.key.startswith('r16_') and e.key.endswith('_late'):self.assertNotEqual(e.country,'JAP',e.key)

if __name__=='__main__':unittest.main(verbosity=2)
