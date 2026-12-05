"""Build and cold-audit R19 without executing Darkest Hour."""
import json,hashlib,sys,unittest,shutil
import build as b
b.prepare_catalog();digest=b.documentation()
staging='--stage' in sys.argv or '--verify-stage' in sys.argv
import r18_review,r17_review,r16_review,r19_review
suite=unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(m) for m in (r18_review,r17_review,r16_review,r19_review))
result=unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful()
baseline=json.loads((b.HERE/'R18_BASELINE_IDS.json').read_text());by={e.key:e for e in b.EVENTS}
assert all(by[k].id==v for k,v in baseline.items())
import tooltip_safety,player_copy,unique_divisions as u,unique_attachments as a
rows={l.split(';')[0]:l.split(';')[1] for l in b.localisation().splitlines() if ';' in l and not l.startswith('#')}
ids={str(e.id) for e in b.EVENTS};assert len(ids)==len(b.EVENTS)
for e in b.EVENTS:
 for text in (e.title,e.desc,*(a.name for a in e.actions)):assert not player_copy.BANNED.search(text),(e.key,text)
 for action in e.actions:
  if action.name:assert len(action.gate)<3000,(e.key,len(action.gate))
  for c in action.commands:
   n=b.parse(b.resolve(c));typ=b.get(n,'type')
   if typ in ('trigger','event'):
    target=b.get(n,'which');assert str(target).isdigit()
    if str(target).startswith('286'):assert target in ids
   if typ=='add_division':assert int(b.get(n,'where',0))<=0
for unit,info in u.CLASSES.items():
 for i,name in enumerate(info['model_names']):tooltip_safety.check_payload(rows['JX_'+unit+'_DESC'],name+' ('+info['short']+'-'+str(i+1)+')')
for unit,info in a.ATTACHMENTS.items():
 for i,year in enumerate(info['years']):tooltip_safety.check_payload(rows['JX_'+unit+'_DESC'],info['name']+' '+str(year)+' ('+info['short']+'-'+str(i+1)+')')
report=dict(version=b.VERSION,passed=True,tests=result.testsRun,events=len(b.EVENTS),registered_decisions=sum(e.decision for e in b.EVENTS),
 retained_ids=len(baseline),specialist_models=sum(len(u.models(k)) for k in u.CLASSES)+sum(len(a.models(k)) for k in a.ATTACHMENTS),
 game_run=False,installed=False,qualification='Offline command-contract tests; not engine or long-campaign validation.')
(b.HERE/'R19_COLD_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
if '--install' in sys.argv or '--verify-installed' in sys.argv or staging:
 if staging:b.TARGET=b.HERE.parent/'.staging/R19/Mods'/b.MOD_NAME
 if '--install' in sys.argv or '--stage' in sys.argv:b.compile_mod(digest,b.PREPARED_CORES,isolated=staging)
 import validate
 assert validate.run()==0
 import r18_global_review,export_unit_stats
 global_report=r18_global_review.run()
 axis=r19_review.installed_audit()
 report['axis_profiles']=axis['patched_profiles']
 report.update(ordinary_models_reviewed=global_report['ordinary_models_reviewed'],global_changed_models=global_report['changed_model_entries'])
 # Verify registered indices, actual model/terrain/tech data and missing artwork.
 registry=b.parse(b.read(b.TARGET/'db/units/division_types.txt'));order=[k for k,v in registry if isinstance(v,list) and k!='eyr']
 import csv
 table=list(csv.reader(b.read(b.TARGET/'db/units/modifiers.csv').splitlines(),delimiter=';'))
 for unit,info in u.CLASSES.items():
  assert order.index(unit)==info['index']
  for key,value in u.TERRAIN_BONUSES.get(unit,{}).items():
   row=next(row for row in table if row[0]==key)
   assert float(row[table[0].index(unit)])==float(row[table[0].index(u.PARENT_COLUMNS[info['base']])])+value
  parent=b.parse(b.read(b.TARGET/'db/units/divisions'/(info['base']+'.txt')))
  assert any(b.get(c,'type')==unit for c in b.getall(parent,'upgrade'))
 snlf=b.parse(b.read(b.TARGET/'db/units/divisions/d_23.txt'))
 assert 'b_03' in b.getall(snlf,'allowed_brigades')
 # Actual inherited event is gated, and its dormant seed is removed.
 original=next(n for _,_,n in b.event_spans(b.read(b.TARGET/'db/events/Add_on.txt')) if b.get(n,'id')=='1000235')
 assert ('NOT',[('flag','JX_ACTIVE')]) in b.get(original,'trigger')
 country=b.get(b.parse(b.read(b.TARGET/'scenarios/1933/japan.inc')),'country')
 seed=next(n for n in b.getall(country,'landdivision') if b.get(b.get(n,'id',[]),'id')=='2022')
 assert b.get(seed,'dormant')=='yes'
 from PIL import Image
 art=[]
 for key in ('r18_snlf','r18_night','r18_kaibokan'):
  source=b.HERE/'art'/(key+'.png')
  with Image.open(source) as image:assert image.width>1000 and image.height>500
  art.append(dict(key=key,path='art/'+source.name,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),mode='built-in image_gen',prompt=(b.HERE/'R18_ART_PROMPTS.json').read_text() and json.loads((b.HERE/'R18_ART_PROMPTS.json').read_text())[key]))
 (b.HERE/'R18_ART_MANIFEST.json').write_text(json.dumps(art,indent=2)+'\n')
 export_unit_stats.export('R19_UNIT_STATS')
 report['installed']=not staging;report['stage_validated']=staging;report['target']=str(b.TARGET);(b.HERE/'R19_COLD_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
 import R18_CONSTRUCTION_review
 construction=R18_CONSTRUCTION_review.run()
 report['construction_scenarios']=len(construction['rows'])
 (b.HERE/'R19_COLD_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
 import portable_verify
 portable_verify.verify()
 if '--portable' not in sys.argv and not staging:
  import FINAL_INSTALL_review
  FINAL_INSTALL_review.audit(allow_other_mod=True)
 private=b.HERE/'R19_SAVE_HASHES.local.json'
 if private.exists() and not staging:
  saves=json.loads(private.read_text());assert all(hashlib.sha256((b.TARGET/'scenarios/save games'/n).read_bytes()).hexdigest()==h for n,h in saves.items())
 print(json.dumps(report),flush=True)
