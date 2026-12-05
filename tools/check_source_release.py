"""Check repository source and retained art without a game installation."""
import ast,hashlib,json,re
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parent.parent
project=ROOT/'japan_expansion'
for path in [*project.glob('*.py'),* (ROOT/'tools').glob('*.py')]:
    ast.parse(path.read_text(encoding='utf-8'),filename=str(path))
expected=set(json.loads((project/'art_inputs.json').read_text()))
for node in ast.parse((project/'build.py').read_text(encoding='utf-8')).body:
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ART_INPUTS' for t in node.targets):
        expected.update(ast.literal_eval(node.value))
for row in json.loads((project/'UNIQUE_ART_MANIFEST.json').read_text()):
    path=project/'art'/(row['key']+'.png');expected.add(row['key'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],row['key']
for key in expected:
    path=project/'art'/(key+'.png');assert path.is_file(),path
    with Image.open(path) as image:image.verify()
events=json.loads((project/'events.json').read_text())
native_dispatches=0
for event in events:
    for action in event['actions']:
        for command in action['commands']:
            kind=re.search(r'\btype\s*=\s*(event|trigger)\b',command)
            if not kind:continue
            target=re.search(r'\bwhich\s*=\s*(\S+)',command[kind.end():])
            assert target and re.fullmatch(r'[1-9][0-9]*',target[1]),(event['key'],command)
            assert int(target[1])<=2147483647
            native_dispatches+=1
assert hashlib.sha256((project/'events.json').read_text(encoding='utf-8').encode()).hexdigest()==(project/'SPEC_SHA256.txt').read_text().strip()
audit=json.loads((project/'R14_COLD_AUDIT.json').read_text(encoding='utf-8'))
catalogue=ast.parse((project/'catalog.py').read_text(encoding='utf-8'))
version=next(ast.literal_eval(n.value) for n in catalogue.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='VERSION' for t in n.targets))
assert audit['passed']
if version.endswith('R19'):
    audit=json.loads((project/'R19_COLD_AUDIT.json').read_text())
elif version.endswith('R18'):
    audit=json.loads((project/'R18_COLD_AUDIT.json').read_text())
elif version.endswith(('R17','R17.1','R17.2','R18','R19')):
    audit=json.loads((project/'R17_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith(('R16','R16.1')):
    audit=json.loads((project/'R16_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.7'):
    audit=json.loads((project/'R15_7_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.6'):
    audit=json.loads((project/'R15_6_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.5'):
    audit=json.loads((project/'R15_5_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.4'):
    audit=json.loads((project/'R15_4_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.3'):
    audit=json.loads((project/'R15_3_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.2'):
    audit=json.loads((project/'R15_2_COLD_AUDIT.json').read_text(encoding='utf-8'))
elif version.endswith('R15.1'):
    audit=json.loads((project/'R15_1_COLD_AUDIT.json').read_text(encoding='utf-8'))
assert audit['version']==version
r15_audit=json.loads((project/'R15_COLD_AUDIT.json').read_text(encoding='utf-8'))
assert r15_audit['passed']
if not version.endswith(('R15.1','R15.2','R15.3','R15.4','R15.5','R15.6','R15.7','R16','R16.1','R17','R17.1','R17.2','R18','R19')):assert r15_audit['version']==version and r15_audit['events']==audit['events']
if version.endswith(('R15.3','R15.4','R15.5','R15.6','R15.7','R16','R16.1','R17','R17.1','R17.2','R18','R19')):
    tooltip_rows=json.loads((project/'R15_3_TOOLTIPS.json').read_text(encoding='utf-8'))
    for entry in tooltip_rows:
        payload=(entry['description']+'\n'+entry['label']+'\0').encode('latin1')
        assert len(payload)==entry['bytes'] and len(payload)<=224
        assert '%' not in entry['description']+entry['label']
if version.endswith(('R17','R17.1','R17.2','R18','R19')):
    for row in json.loads((project/'R17_ART_MANIFEST.json').read_text()):
        assert hashlib.sha256((project/row['path']).read_bytes()).hexdigest()==row['sha256']
    base=json.loads((project/'R16_1_BASELINE_IDS.json').read_text())
    current_ids={e['key']:e['id'] for e in events}
    assert all(current_ids.get(k)==v for k,v in base.items())
if version.endswith('R19'):
    axis=json.loads((project/'R19_AI_AUDIT.json').read_text())
    assert axis['passed'] and axis['version']==version and axis['patched_profiles']>25
    assert audit['specialist_models']==60 and audit['retained_ids']==3213
    baseline19=json.loads((project/'R18_BASELINE_IDS.json').read_text())
    actual19={e['key']:e['id'] for e in events}
    assert all(actual19[k]==v for k,v in baseline19.items())
if version.endswith('R18'):
    assert audit['specialist_models']==60 and audit['retained_ids']==3198
    for row in json.loads((project/'R18_ART_MANIFEST.json').read_text()):
        assert hashlib.sha256((project/row['path']).read_bytes()).hexdigest()==row['sha256']
    assert json.loads((project/'R18_GLOBAL_BALANCE_AUDIT.json').read_text())['passed']
if version.endswith('R17.2'):
    vulnerability=json.loads((project/'R17_2_VULNERABILITY_AUDIT.json').read_text())
    assert vulnerability['version']==version and vulnerability['passed']
    assert vulnerability['model_entries']==51 and vulnerability['prices_and_other_model_fields_unchanged']
    stats=json.loads((project/'R17_2_UNIT_STATS.json').read_text())
    assert sum(len(r['models']) for r in stats)==51
assert len(events)==audit['events'] and len({e['id'] for e in events})==len(events)
assert sum(e['decision'] for e in events)==audit['registered_decisions']
baseline=json.loads((project/'R14_BASELINE_IDS.json').read_text(encoding='utf-8'))
current={e['key']:e['id'] for e in events}
assert all(current.get(k)==v for k,v in baseline.items())
r14_baseline=json.loads((project/'R14_PRESTART_BASELINE_IDS.json').read_text(encoding='utf-8'))
assert all(current.get(k)==v for k,v in r14_baseline.items())
r15_baseline=json.loads((project/'R15_BASELINE_IDS.json').read_text(encoding='utf-8'))
assert all(current.get(k)==v for k,v in r15_baseline.items())
assert not list(ROOT.rglob('*.eug')) and not list(ROOT.rglob('*.dmp'))
assert not (project/'local_paths.json').exists()
manifest=json.loads((ROOT/'SOURCE_RELEASE_MANIFEST.json').read_text(encoding='utf-8'))
assert manifest['version']==audit['version']
for record in manifest['files']:
    path=ROOT/record['path'];raw=path.read_bytes()
    if path.suffix.lower() not in ('.png','.bmp','.jpg','.jpeg','.gz'):
        raw=raw.replace(b'\r\r\n',b'\n').replace(b'\r\n',b'\n')
    assert len(raw)==record['bytes'],record['path']
    assert hashlib.sha256(raw).hexdigest()==record['sha256_git_blob_bytes'],record['path']
    assert len(raw)<100*1024*1024,record['path']

print(json.dumps({'python_syntax':'PASS','retained_original_art':len(expected),'events':len(events),'native_integer_dispatches':native_dispatches,'game_run':False}))
