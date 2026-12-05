import unittest
import build as b
from settlement_reliability_review import World
class AccessReview(unittest.TestCase):
 def ready(self):
  w=World();w.national_losses['U02']=90;w.flags.update(JX_india_PENDING=1,JX_india_PUPPET=1)
  w.addwar('JAP','U02');_,ps=b.source_country('IND')
  for p in ps:w.owned[p]='U02';w.controlled[p]='JAP'
  return w
 def test_access_precedes_war_exit(self):
  w=self.ready();ordinary=w.command;seen=[]
  def observe(n,actor):
   trigger=b.get(n,'trigger')
   if trigger and not w.test(trigger,actor):return
   if b.get(n,'type') in ('leave_alliance','peace'):
    self.assertIn((actor,'JAP'),w.access);seen.append(b.get(n,'type'))
   ordinary(n,actor)
  w.command=observe;w.dispatch('india_withdraw')
  self.assertEqual(seen,['leave_alliance','peace']);self.assertIn('IND',w.countries)
 def test_rejected_access_prevents_peace_and_tag_change(self):
  w=self.ready();ordinary=w.command
  def reject(n,actor):
   if b.get(n,'type')=='access':return
   ordinary(n,actor)
  w.command=reject;w.dispatch('india_withdraw')
  self.assertIn('U02',w.countries);self.assertNotIn('IND',w.countries)
  self.assertTrue(w.atwar('JAP','U02'));self.assertNotIn('JX_R14_india_WITHDRAWING',w.flags)
 def test_stale_receiver_does_not_grant_access(self):
  w=self.ready();w.flags.pop('JX_india_PENDING');w.cached('india_withdraw',0)
  self.assertNotIn(('U02','JAP'),w.access);self.assertTrue(w.atwar('JAP','U02'))
