import json,hashlib,sys,unittest,shutil
import build as b
b.prepare_catalog();digest=b.documentation();b.compile_mod(digest,b.PREPARED_CORES)
import campaign_sustainment as c
baseline_ids=json.loads((b.HERE/'R15_4_BASELINE_IDS.json').read_text());old=[{'key':k,'id':v} for k,v in baseline_ids.items()]
now={e.key:e for e in b.EVENTS}
assert all(now[e['key']].id==e['id'] for e in old)
for key in c.REPORT['technical']:
 e=now[key];assert not e.country
 assert all('ai = no' not in x for a in e.actions for x in a.commands)
for key in ('r15_carrier_recovery','r15_anchorage_recovery'):
 for i in (0,1):assert not any('which = JX_'+key.upper()+'_CLOSED' in x and 'type = setflag' in x for x in now[key+'_finish_'+str(i)].actions[1].commands)
for tag in c.REPORT['puppets']:
 e=now['r155_stable_'+tag];assert e.country==tag and 'NOT = {' in e.gate
baseline=json.loads((b.HERE/'R15_4_BASELINE.json').read_text())
for rel,h in baseline['units'].items():assert hashlib.sha256((b.TARGET/rel).read_bytes()).hexdigest()==h
import settlement_reliability_review as tests
suite=unittest.defaultTestLoader.loadTestsFromModule(tests);r=unittest.TextTestRunner(verbosity=1).run(suite);assert r.wasSuccessful()
import validate
assert validate.run()==0
import repair_sustainment
if not (b.TARGET/'scenarios/save games/JAPAN_R15_5_CONTINUE.eug').exists():repair_sustainment.run()
report=dict(version=b.VERSION,passed=True,events=len(b.EVENTS),registered_decisions=sum(e.decision for e in b.EVENTS),retained_ids=len(old),technical_handlers_moved=len(c.REPORT['technical']),technical_calls_routed=c.REPORT['routed'],unchanged_unit_files=len(baseline['units']),tests=r.testsRun,game_run=False)
(b.HERE/'R15_5_COLD_AUDIT.json').write_text(json.dumps(report,indent=2))
import portable_verify,FINAL_INSTALL_review
portable_verify.verify();FINAL_INSTALL_review.audit()
docs=b.TARGET/'Japan Rising Documentation'
for name in ('R15_5_COLD_AUDIT.json','R15_5_CHANGES.md','R15_5_SAVE_REPAIR.json'):shutil.copy2(b.HERE/name,docs/name)
print(json.dumps(report))
