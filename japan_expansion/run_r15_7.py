import json,hashlib,unittest,shutil
import build as b
b.prepare_catalog();digest=b.documentation();b.compile_mod(digest,b.PREPARED_CORES)
old=json.loads((b.HERE/'R15_6_BASELINE_IDS.json').read_text());now={e.key:e for e in b.EVENTS};assert all(now[k].id==v for k,v in old.items())
import endgame_repair_review as tests,settlement_reliability_review as regression,access_handoff_review as access_tests
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(tests),unittest.defaultTestLoader.loadTestsFromModule(regression),unittest.defaultTestLoader.loadTestsFromModule(access_tests)])
r=unittest.TextTestRunner(verbosity=2).run(suite);assert r.wasSuccessful()
import validate
assert validate.run()==0
baseline=json.loads((b.HERE/'R15_4_BASELINE.json').read_text())
for rel,h in baseline['units'].items():assert hashlib.sha256((b.TARGET/rel).read_bytes()).hexdigest()==h
import repair_autosave_r15_7
if not (b.TARGET/'scenarios/save games/JAPAN_R15_7_AUTOSAVE_CONTINUE.eug').exists():repair_autosave_r15_7.run()
report=dict(version=b.VERSION,passed=True,events=len(b.EVENTS),registered_decisions=sum(e.decision for e in b.EVENTS),retained_ids=len(old),tests=r.testsRun,unchanged_unit_files=len(baseline['units']),game_run=False,qualification='Offline documented-command tests and installed checks; no engine execution.')
(b.HERE/'R15_7_COLD_AUDIT.json').write_text(json.dumps(report,indent=2))
import portable_verify,FINAL_INSTALL_review
portable_verify.verify();FINAL_INSTALL_review.audit(allow_other_mod=True)
for name in ('R15_7_COLD_AUDIT.json','R15_7_CHANGES.md','R15_7_SAVE_REPAIR.json'):shutil.copy2(b.HERE/name,b.TARGET/'Japan Rising Documentation'/name)
print(json.dumps(report))
