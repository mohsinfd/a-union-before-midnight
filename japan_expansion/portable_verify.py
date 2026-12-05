"""Verify and publish a local install without historical snapshots or game execution."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image
import build as b
import unique_divisions as d
import unique_attachments as a


def verify():
    b.prepare_catalog();target=b.TARGET
    manifest_path=target/'JAPAN_RISING_BUILD.json'
    manifest=json.loads(manifest_path.read_text())
    assert manifest['version']==b.VERSION and Path(manifest['target']).resolve()==target.resolve()
    assert manifest['spec_sha256']==(b.HERE/'SPEC_SHA256.txt').read_text().strip()
    assert target.resolve()!=b.SOURCE.resolve()
    groups={e.module for e in b.EVENTS};index=b.read(target/'db/events.txt')
    actual={}
    for group in groups:
        assert index.count('event = "db\\events\\japan_rising\\'+group+'.txt"')==1
        for event in b.getall(b.parse(b.read(target/'db/events/japan_rising'/(group+'.txt'))),'event'):
            identity=b.get(event,'id');assert identity not in actual;actual[identity]=event
    assert len(actual)==len(b.EVENTS)
    for event in b.EVENTS:assert actual[str(event.id)]==b.get(b.parse(b.compiled_event(event)),'event'),event.key
    expected={r.split(';')[0]:r.split(';')[1] for r in b.localisation().splitlines() if ';' in r and not r.startswith('#')}
    loaded={r.split(';')[0]:r.split(';')[1] for r in b.read(target/'config/mods.csv').splitlines() if ';' in r and not r.startswith('#')}
    assert all(loaded.get(key)==value for key,value in expected.items())
    hashes={}
    for module,entries,folder in ((d,d.CLASSES,'divisions'),(a,a.ATTACHMENTS,'brigades')):
        for unit,info in entries.items():
            path=target/'db/units'/folder/(unit+'.txt')
            assert b.getall(b.parse(b.read(path)),'model')==module.models(unit),unit
            hashes[str(path.relative_to(target))]=hashlib.sha256(path.read_bytes()).hexdigest()
            for model in range(len(info['years'])):
                prefix='div' if folder=='divisions' else 'bri'
                path=target/'gfx/interface/models'/f'ill_{prefix}_JAP_{info["index"]}_{model}.bmp'
                with Image.open(path) as picture:assert picture.size==(192,104)
    with Image.open(target/'gfx/map/hoi_counter_strip.bmp') as image:assert image.size==((53+len(d.CLASSES))*32,34)
    reports={}
    audit_names=(('R19_COLD_AUDIT.json',) if b.VERSION.endswith('R19') else ('R18_COLD_AUDIT.json',) if b.VERSION.endswith('R18') else ('R17_COLD_AUDIT.json',) if b.VERSION.endswith(('R17','R17.1','R17.2')) else ('R16_COLD_AUDIT.json',) if b.VERSION.endswith(('R16','R16.1')) else ('R15_7_COLD_AUDIT.json',) if b.VERSION.endswith('R15.7') else ('R15_6_COLD_AUDIT.json',) if b.VERSION.endswith('R15.6') else ('R15_5_COLD_AUDIT.json',) if b.VERSION.endswith('R15.5') else ('R15_4_COLD_AUDIT.json',) if b.VERSION.endswith('R15.4') else ('R15_3_COLD_AUDIT.json',) if b.VERSION.endswith('R15.3') else ('R15_2_COLD_AUDIT.json',) if b.VERSION.endswith('R15.2') else ('R15_1_COLD_AUDIT.json',) if b.VERSION.endswith('R15.1') else
                 ('UNIQUE_UNIT_COLD_AUDIT.json','ENEMY_TRANSPORT_AI_AUDIT.json','R14_COLD_AUDIT.json','R15_COLD_AUDIT.json'))
    for filename in audit_names:
        report=json.loads((b.HERE/filename).read_text());assert report['passed'],filename
        assert report['version']==b.VERSION,filename
        reports[filename]=report
    docs=target/'Japan Rising Documentation';docs.mkdir(exist_ok=True)
    for filename in ('README.md','R13_UNITS.md','R13_1_CHANGES.md','ENEMY_TRANSPORT_AI_REPORT.json',
                     'ENEMY_TRANSPORT_AI_AUDIT.json','UNIQUE_UNIT_COLD_AUDIT.json','PLAYER_COPY_REVIEW.json',
                     'PROGRESS.md','R14_CHANGES.md','R14_CHINA.md','R14_PEACE.md','R14_AFTERWAR.md',
                     'R14_CONSTRUCTION_AUDIT.md','R14_CONSTRUCTION_AUDIT.json','R14_BALANCE_AUDIT.json',
                     'R14_COLD_AUDIT.json','R14_REGRESSION_RESULTS.json','R14_1_PRESTART_REVIEW.md',
                     'R15_README.md','R15_ENEMY.md','R15_RECOVERY.md','R15_STRATEGY.md',
                     'R15_COLD_AUDIT.json','R15_COST_AUDIT.json','R15_COST_AUDIT.md'):
        shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R19'):
        for filename in ('R19_COLD_AUDIT.json','R19_AI_AUDIT.json','R19_CHANGES.md','R19_UNIT_STATS.md','R19_UNIT_STATS.json','R19_SPEC.md'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R18'):
        for filename in ('R18_COLD_AUDIT.json','R18_CHANGES.md','R18_UNIT_STATS.md','R18_UNIT_STATS.json','R18_GLOBAL_BALANCE_AUDIT.json','R18_ART_MANIFEST.json','R18_SPEC.md','R18_CONSTRUCTION_AUDIT.json','R18_CONSTRUCTION_AUDIT.md'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith(('R17','R17.1','R17.2')):
        for filename in ('R17_COLD_AUDIT.json','R17_README.md','R17_CHANGES.md','R17_ART_MANIFEST.json','R17_CONSTRUCTION_AUDIT.json','R17_CONSTRUCTION_AUDIT.md','R17_RESEARCH_COVERAGE.json'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R17.2'):
        for filename in ('R17_2_CHANGES.md','R17_2_VULNERABILITY_AUDIT.json','R17_2_UNIT_STATS.md','R17_2_UNIT_STATS.json'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith(('R17.1','R17.2')):
        for filename in ('R17_1_ASSET_AUDIT.json','R17_1_CHANGES.md'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith(('R16','R16.1')):
        for filename in ('R16_COLD_AUDIT.json','R16_SPEC.md','R16_CHANGES.md','R16_ISSUE_REGISTER.json','R16_ISSUE_REGISTER.md','R16_NEW_GAME.md','R16_1_CHANGES.md'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R15.4'):
        for filename in ('R15_4_COLD_AUDIT.json','R15_4_CHANGES.md','R15_4_SAVE_REPAIR.json'):
            if (b.HERE/filename).exists():shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R15.3'):
        for filename in ('R15_3_COLD_AUDIT.json','R15_3_CHANGES.md','R15_3_REGRESSION_RESULTS.json'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R15.2'):
        for filename in ('R15_2_COLD_AUDIT.json','R15_2_CHANGES.md','R15_2_REGRESSION_RESULTS.json'):
            shutil.copy2(b.HERE/filename,docs/filename)
    if b.VERSION.endswith('R15.1'):
        for filename in ('R15_1_COLD_AUDIT.json','R15_1_CHANGES.md','R15_1_REGRESSION_RESULTS.json'):
            shutil.copy2(b.HERE/filename,docs/filename)
    receipt=dict(version=b.VERSION,target=str(target),state='installed-offline-validated',
                 events=len(b.EVENTS),modules=len(groups),loaded_english_matches=len(expected),
                 game_launched=False,save_edits=False,source_path=str(b.SOURCE),
                 installed_model_hashes=hashes,fresh_offline_checks=reports,
                 qualification='Source/event/model/localisation/art parity and fresh documented-command tests; no running-engine or long-campaign guarantee.')
    (b.HERE/'R15_INSTALL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    shutil.copy2(b.HERE/'R15_INSTALL_RECEIPT.json',docs/'R15_INSTALL_RECEIPT.json')
    manifest.update(state=receipt['state'],validation_receipt='Japan Rising Documentation/R15_INSTALL_RECEIPT.json')
    manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:receipt[k] for k in ('version','target','state','events','modules','loaded_english_matches')},indent=2))


if __name__=='__main__':verify()
