"""Prepare/audit sources without touching the live game; --install requires exit."""
import json,hashlib,unittest,sys,shutil,re
from pathlib import Path
import build as b
b.prepare_catalog();b.documentation()
import r16_review as tests
import r17_review
import vulnerability_review
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(vulnerability_review),unittest.defaultTestLoader.loadTestsFromModule(tests),unittest.defaultTestLoader.loadTestsFromModule(r17_review)])
r=unittest.TextTestRunner(verbosity=2).run(suite);assert r.wasSuccessful()
old=json.loads((b.HERE/'R16_1_BASELINE_IDS.json').read_text());now={e.key:e for e in b.EVENTS};assert all(now[k].id==v for k,v in old.items())
stage=b.HERE/'staged_r17';stage.mkdir(exist_ok=True)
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
import r17_campaign
report=dict(r17=r17_campaign.REPORT,background_ui=background_events.REPORT,version=b.VERSION,passed=True,events=len(b.EVENTS),registered_decisions=sum(e.decision for e in b.EVENTS),retained_ids=len(old),tests=r.testsRun,rendered_modules=len(modules),installed=False,game_run=False,qualification='Source and rendered-script checks. No engine execution. Live installation waits for the game to close.')
(b.HERE/'R17_COLD_AUDIT.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report),flush=True)
if '--install' in sys.argv or '--verify-installed' in sys.argv:
 if '--install' in sys.argv:b.compile_mod((b.HERE/'SPEC_SHA256.txt').read_text().strip(),b.PREPARED_CORES)
 else:
  manifest=json.loads((b.TARGET/'JAPAN_RISING_BUILD.json').read_text())
  assert manifest['version']==b.VERSION and manifest['spec_sha256']==(b.HERE/'SPEC_SHA256.txt').read_text().strip()
 import validate
 assert validate.run()==0
 baseline=json.loads((b.HERE/'R15_4_BASELINE.json').read_text())
 unchanged=0
 for rel,h in baseline['units'].items():
  if rel.replace('\\','/').split('/')[-1] in {'division_types.txt','destroyer.txt','bergsjaeger.txt','motorized.txt','d_14.txt','d_17.txt','d_19.txt','b_02.txt','b_03.txt'}:continue
  assert hashlib.sha256((b.TARGET/rel).read_bytes()).hexdigest()==h,rel
  unchanged+=1
 dd=b.getall(b.parse(b.read(b.TARGET/'db/units/divisions/destroyer.txt')),'model')
 assert json.loads(json.dumps(dd))==json.loads((b.HERE/'R15_7_DESTROYER_MODELS.json').read_text())
 assert 'naval_torpedoes_s' in b.getall(b.parse(b.read(b.TARGET/'db/units/divisions/destroyer.txt')),'allowed_brigades')
 assert not re.search(r'\bday\s*=\s*30\b',b.read(b.TARGET/'db/events/AI/AI_mobi.txt'))
 assert (b.TARGET/'ai/switch/ENG_Home_Defense.ai').exists()
 report['unchanged_unit_files']=unchanged;report['destroyer_model_stats_unchanged']=True
 for unit in ('bergsjaeger','motorized'):
  assert b.getall(b.parse(b.read(b.TARGET/'db/units/divisions'/(unit+'.txt'))),'model')==b.getall(b.parse(b.read(b.SOURCE/'db/units/divisions'/(unit+'.txt'))),'model')
 # Validate the actual roster, identity pictures, conversion routes and tech
 # unlocks after every installation writer has run.
 import minister_integrity,r17_campaign
 mr=minister_integrity.validate(b.read(b.TARGET/'db/ministers/ministers_jap.csv'),b.read(b.TARGET/'db/ministers/minister_personalities.txt'))
 from PIL import Image
 teams=[line.split(';') for line in b.read(b.TARGET/'db/tech/teams/teams_jap.csv').splitlines() if line.split(';')[0].isdigit()]
 assert len({row[0] for row in teams})==len(teams)==66
 for row in teams:
  assert row[2] and row[2].lower()!='unknownminister'
  with Image.open(b.TARGET/'gfx/interface/pics'/(row[2]+'.bmp')) as picture:assert picture.size==(96,96)
 for row in [line.split(';') for line in b.read(b.TARGET/'db/ministers/ministers_jap.csv').splitlines() if line.split(';')[0].isdigit()]:
  if row[7] in r17_campaign.CABINET:
   assert (b.TARGET/'gfx/interface/pics'/(row[9]+'.bmp')).is_file()
   if int(row[0])>=286100:assert int(row[3])==r17_campaign.CABINET[row[7]][1]
 registry=b.parse(b.read(b.TARGET/'db/units/division_types.txt'));order=[k for k,v in registry if isinstance(v,list) and k!='eyr']
 for unit,info in r17_campaign.NEW_CLASSES.items():
  assert order.index(unit)==info['index']
  parent=b.parse(b.read(b.TARGET/'db/units/divisions'/(info['base']+'.txt')))
  child=b.parse(b.read(b.TARGET/'db/units/divisions'/(unit+'.txt')))
  assert any(b.get(v,'type')==unit for v in b.getall(parent,'upgrade'))
  assert any(b.get(v,'type')==info['base'] for v in b.getall(child,'upgrade'))
 rows=[line.split(';') for line in b.read(b.TARGET/'db/units/modifiers.csv').splitlines()]
 header=rows[0]
 for unit in r17_campaign.NEW_CLASSES:
  for name,delta in d.TERRAIN_BONUSES.get(unit,{}).items():
   row=next(row for row in rows if row[0]==name)
   assert float(row[header.index(unit)])==float(row[header.index(d.PARENT_COLUMNS[d.CLASSES[unit]['base']])])+delta
 techapps={}
 for path in (b.TARGET/'db/tech').glob('*.txt'):
  for tree in b.getall(b.parse(b.read(path)),'technology'):
   for app in b.getall(tree,'application'):techapps[int(b.get(app,'id'))]=app
 for unit,info in r17_campaign.NEW_CLASSES.items():
  for tech,index in info['techpairs'][1:]:
   assert any(b.get(c,'type')=='new_model' and b.get(c,'which')==unit and b.get(c,'value')==str(index) for c in b.getall(b.get(techapps[tech],'effects',[]),'command'))
 report['team_portraits_checked']=len(teams);report['minister_traits_checked']=mr['traits']
 report['new_class_conversions_and_research_hooks']='PASS'
 report['vulnerability_audit']=vulnerability_review.write_report(b.TARGET)
 report['installed']=True;report['qualification']='Offline source, rendered and installed checks; no engine execution.'
 (b.HERE/'R17_COLD_AUDIT.json').write_text(json.dumps(report,indent=2))
 import portable_verify,FINAL_INSTALL_review,export_unit_stats
 export_unit_stats.export()
 portable_verify.verify()
 if '--portable' not in sys.argv:FINAL_INSTALL_review.audit(allow_other_mod=True)
 docs=b.TARGET/'Japan Rising Documentation'
 for name in ('R17_COLD_AUDIT.json','R17_README.md','R17_CHANGES.md','R17_ART_MANIFEST.json'):shutil.copy2(b.HERE/name,docs/name)
