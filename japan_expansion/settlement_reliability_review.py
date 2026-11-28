"""Adversarial, file-driven country settlement checks; never runs the game."""
import copy, re, unittest
import build as b
import simulate

BY = simulate.BY_KEY


class World(simulate.World):
    def __init__(self):
        super().__init__()
        self.year = 1942
        self.human_helpers = []

    def test(self,node,actor):
        results=[]
        for k,v in node:
            if k=='ai':results.append((actor=='JAP') if v=='no' else (actor!='JAP') if v=='yes' else v!='JAP')
            else:results.append(super().test([(k,v)],actor))
        return all(results)

    def dispatch(self,key):
        if BY[key].country=='JAP' and not BY[key].desc:
            self.human_helpers.append(key)
        return super().dispatch(key)

    def cached(self,key,index=0):
        for c in BY[key].actions[index].commands:
            self.command(b.parse(b.resolve(c)),BY[key].country)


def colonial(key='brunei',owner='ENG'):
    w=World();tag=BY[key+'_local'].country
    _,provinces=b.source_country(tag)
    w.countries.discard(tag)
    for p in provinces:w.owned[p]=owner;w.controlled[p]='JAP'
    return w,tag,provinces


class SettlementReview(unittest.TestCase):
    def test_brunei_and_sarawak_one_choice_one_result(self):
        for key in ('brunei','sarawak'):
            with self.subTest(country=key):
                w,tag,_=colonial(key)
                self.assertTrue(w.action(key,0))
                self.assertEqual(w.masters.get(tag),'JAP')
                self.assertEqual([q[2] for q in w.queue if BY[q[2]].country=='JAP'],[key+'_verify'])
                w.advance(4)
                self.assertIn('JX_'+key+'_SETTLED',w.flags)
                self.assertNotIn('JX_'+key+'_PENDING',w.flags)
                self.assertEqual(w.human_helpers,[])
                self.assertTrue(w.atwar('JAP','USA'))
                self.assertTrue(w.atwar('JAP','SOV'))

    def test_failed_creation_has_one_result_and_no_retry(self):
        w,tag,ps=colonial();w.blocked_transfers.update(ps)
        w.action('brunei',0)
        self.assertNotIn(tag,w.countries)
        self.assertEqual([q[2] for q in w.queue],['brunei_verify'])
        w.advance(100)
        self.assertNotIn('JX_brunei_PENDING',w.flags)
        self.assertNotIn('JX_brunei_SETTLED',w.flags)
        self.assertFalse(w.queue)
        self.assertEqual(w.received.count('brunei_verify'),1)

    def test_missing_redundant_access_does_not_fail_a_puppet(self):
        w=World();w.countries.add('BRU');w.masters['BRU']='JAP'
        w.flags.update(JX_brunei_PENDING=1,JX_brunei_PUPPET=1)
        self.assertFalse(w.access)
        w.dispatch('brunei_verify')
        self.assertIn('JX_brunei_SETTLED',w.flags)

    def test_neutral_still_needs_reciprocal_access(self):
        w=World();w.countries.add('BRU')
        w.flags.update(JX_brunei_PENDING=1,JX_brunei_NEUTRAL=1)
        w.dispatch('brunei_verify')
        self.assertNotIn('JX_brunei_SETTLED',w.flags)
        x=World();x.countries.add('BRU');x.flags.update(JX_brunei_PENDING=1,JX_brunei_NEUTRAL=1)
        x.access.update({('JAP','BRU'),('BRU','JAP')})
        x.dispatch('brunei_verify')
        self.assertIn('JX_brunei_SETTLED',x.flags)

    def test_cancelled_or_completed_cached_choices_do_nothing(self):
        for terminal in ('DISMISSED','SETTLED'):
            w,_,_=colonial();w.flags['JX_brunei_'+terminal]=1
            before=copy.deepcopy((w.owned,w.controlled,w.masters,w.wars,w.resources))
            w.cached('brunei',0)
            self.assertEqual((w.owned,w.controlled,w.masters,w.wars,w.resources),before)
            self.assertFalse(w.queue)

    def test_double_click_does_not_queue_or_pay_twice(self):
        w,_,_=colonial();w.action('brunei',0)
        before=copy.deepcopy((w.queue,w.masters,w.flags,w.resources))
        w.cached('brunei',0)
        self.assertEqual((w.queue,w.masters,w.flags,w.resources),before)

    def test_occupation_authority_is_refreshed_in_same_stream(self):
        w,_,ps=colonial();w.flags['JX_brunei_PENDING']=1
        w.flags['JX_R14_AUTH_1625']=1;w.controlled[1625]='ENG'
        w.cached('brunei_land_ENG',0)
        self.assertEqual(w.owned[1625],'ENG')
        self.assertNotIn('JX_R14_AUTH_1625',w.flags)
        self.assertEqual(w.human_helpers,[])

    def test_stale_capture_cannot_force_existing_country_out_of_war(self):
        w=World();w.countries.add('BRU');w.groups['BRU']='Allies';w.addwar('JAP','BRU')
        w.owned[1625]=w.controlled[1625]='BRU'
        w.flags['JX_R14_CAPTURE_1625']=1
        self.assertTrue(w.action('brunei',0))
        w.advance(4)
        self.assertTrue(w.atwar('JAP','BRU'))
        self.assertNotIn('BRU',w.masters)
        self.assertNotIn('JX_brunei_SETTLED',w.flags)

    def test_sarawak_earmarked_defence_survives_empty_pool_once(self):
        w=World();w.countries.add('SAR');w.masters['SAR']='JAP'
        w.owned[1624]=w.controlled[1624]='SAR';w.resources['SAR']['manpower']=0
        w.dispatch('relief_SAR_army')
        self.assertEqual(w.armies['SAR'],2)
        self.assertIn('JX_AID_SAR_ARMY_DONE',w.flags)
        self.assertEqual(w.resources['SAR']['manpower'],0)
        w.cached('relief_SAR_army',0)
        self.assertEqual(w.armies['SAR'],2)

    def test_global_maintenance_is_never_addressed_to_japan(self):
        for e in b.EVENTS:
            if e.key.startswith('r14_capture_') or e.key in ('r14_allied_available','settlement_reconcile'):
                self.assertEqual(e.country,'')
                self.assertTrue(e.gate.startswith('ai = yes '))
                self.assertNotIn('country = \n',b.compiled_event(e))
        for e in b.EVENTS:
            for a in e.actions:
                for c in a.commands:
                    n=b.parse(b.resolve(c))
                    self.assertFalse(b.get(n,'type')=='trigger' and str(b.get(n,'which')) in {
                        str(x.id) for x in b.EVENTS if x.key.startswith('r14_authorise_')},e.key)



class SustainmentReview(unittest.TestCase):
    def test_puppet_stabilisation_is_finite(self):
        class LocalWorld(World):
            def test(self,node,actor):
                return all(self.properties[actor,'dissent',None,None]>=float(v) if k=='dissent' else super(LocalWorld,self).test([(k,v)],actor) for k,v in node)
        w=LocalWorld();w.countries.add('SAR');w.masters['SAR']='JAP'
        w.resources['SAR']['supplies']=50;w.resources['SAR']['oil']=50
        w.properties['SAR','dissent',None,None]=10
        w.dispatch('r155_stable_SAR')
        self.assertEqual(w.properties['SAR','dissent',None,None],2)
        self.assertEqual(w.resources['SAR']['supplies'],1050)
        before=copy.deepcopy(w.resources)
        w.cached('r155_stable_SAR',0)
        self.assertEqual(w.resources,before)
    def test_axis_shipment_charges_japan_and_delivers_once(self):
        w=World();before=copy.deepcopy(w.resources['GER']);oil=w.resources['JAP']['oil']=20000
        self.assertTrue(w.action('r155_aid_GER',0))
        self.assertEqual(w.resources['JAP']['oil'],oil-12000)
        queue=copy.deepcopy(w.queue);w.cached('r155_aid_GER',0);self.assertEqual(w.queue,queue)
        w.advance(1)
        self.assertEqual(w.resources['GER']['oil'],before['oil']+10000)
    def test_second_enemy_wave_has_a_finite_receipt(self):
        w=World();w.year=1943;w.flags['JX_R155_READY_HAWAII']=1
        w.flags['JX_R15_E_HAWAII_CLOSED']=1
        w.dispatch('r155_second_hawaii')
        self.assertIn('JX_R155_SECOND_HAWAII',w.flags)
        self.assertNotIn('JX_R15_E_HAWAII_CLOSED',w.flags)
        before=copy.deepcopy(w.flags);w.cached('r155_second_hawaii',0)
        self.assertEqual(w.flags,before)

if __name__=='__main__':unittest.main(verbosity=2)
