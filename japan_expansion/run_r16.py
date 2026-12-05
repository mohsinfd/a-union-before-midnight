"""Prepare/audit sources without touching the live game; --install requires exit."""
import json,hashlib,unittest,sys,shutil,re
from pathlib import Path
import build as b
b.prepare_catalog();b.documentation()
import r16_review as tests
r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(tests));assert r.wasSuccessful()
old=json.loads((b.HERE/'R15_7_BASELINE_IDS.json').read_text());now={e.key:e for e in b.EVENTS};assert all(now[k].id==v for k,v in old.items())
stage=b.HERE/'staged_r16';stage.mkdir(exist_ok=True)
ids=[];modules={e.module for e in b.EVENTS}
for module in modules:
 text='\n\n'.join(b.compiled_event(e) for e in b.EVENTS if e.module==module)
 p=stage/(module+'.txt');b.write(p,text);warnings=[];nodes=b.getall(b.parse(b.read(p),warnings),'event');assert not warnings
 ids.extend(b.get(n,'id') for n in nodes)
 for e in (e for e in b.EVENTS if e.module==module):
  assert next(n for n in nodes if b.get(n,'id')==str(e.id))==b.get(b.parse(b.compiled_event(e)),'event')
assert len(ids)==len(set(ids))==len(b.EVENTS)
import player_copy,tooltip_safety
for e in b.EVENTS:
 for value in (e.title,e.desc,*(a.name for a in e.actions)):assert not player_copy.BANNED.search(value),(e.key,value)
 for a in e.actions:
  if a.name:assert len(a.gate)<3000,(e.key,len(a.gate))
  for c in a.commands:
   n=b.parse(b.resolve(c));typ=b.get(n,'type')
   if typ in ('trigger','event'):
    target=b.get(n,'which');assert str(target).isdigit() and int(target)>0
    if str(target).startswith('286'):assert target in ids,(e.key,target)
   if typ=='add_division' and e.country=='JAP':assert int(b.get(n,'where',0))<=0,(e.key,'Unexpected brigade argument')
# Existing templates/art remain the reviewed specialist implementation.
import unique_divisions as d,unique_attachments as a
rows={line.split(';')[0]:line.split(';')[1] for line in b.localisation().splitlines() if ';' in line and not line.startswith('#')}
for unit,info in a.ATTACHMENTS.items():
 for i,year in enumerate(info['years']):tooltip_safety.check_payload(rows['JX_'+unit+'_DESC'],info['name']+' '+str(year)+' ('+info['short']+'-'+str(i+1)+')')
for unit,info in d.CLASSES.items():
 for i,name in enumerate(info['model_names']):tooltip_safety.check_payload(rows['JX_'+unit+'_DESC'],name+' ('+info['short']+'-'+str(i+1)+')')
import background_events
report=dict(background_ui=background_events.REPORT,version=b.VERSION,passed=True,events=len(b.EVENTS),registered_decisions=sum(e.decision for e in b.EVENTS),retained_ids=len(old),tests=r.testsRun,rendered_modules=len(modules),installed=False,game_run=False,qualification='Source and rendered-script checks. No engine execution. Live installation waits for the game to close.')
(b.HERE/'R16_COLD_AUDIT.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
if '--install' in sys.argv:
 b.compile_mod((b.HERE/'SPEC_SHA256.txt').read_text().strip(),b.PREPARED_CORES)
 import validate
 assert validate.run()==0
 baseline=json.loads((b.HERE/'R15_4_BASELINE.json').read_text())
 unchanged=0
 for rel,h in baseline['units'].items():
  if rel.replace('\\','/')=='db/units/divisions/destroyer.txt':continue
  assert hashlib.sha256((b.TARGET/rel).read_bytes()).hexdigest()==h,rel
  unchanged+=1
 dd=b.getall(b.parse(b.read(b.TARGET/'db/units/divisions/destroyer.txt')),'model')
 assert json.loads(json.dumps(dd))==json.loads((b.HERE/'R15_7_DESTROYER_MODELS.json').read_text())
 assert 'naval_torpedoes_s' in b.getall(b.parse(b.read(b.TARGET/'db/units/divisions/destroyer.txt')),'allowed_brigades')
 assert not re.search(r'\bday\s*=\s*30\b',b.read(b.TARGET/'db/events/AI/AI_mobi.txt'))
 assert (b.TARGET/'ai/switch/ENG_Home_Defense.ai').exists()
 report['unchanged_unit_files']=unchanged;report['destroyer_model_stats_unchanged']=True
 report['installed']=True;report['qualification']='Offline source, rendered and installed checks; no engine execution.'
 (b.HERE/'R16_COLD_AUDIT.json').write_text(json.dumps(report,indent=2))
 import portable_verify,FINAL_INSTALL_review
 portable_verify.verify();FINAL_INSTALL_review.audit(allow_other_mod=True)
 docs=b.TARGET/'Japan Rising Documentation'
 for name in ('R16_COLD_AUDIT.json','R16_SPEC.md','R16_CHANGES.md','R16_ISSUE_REGISTER.json'):shutil.copy2(b.HERE/name,docs/name)
