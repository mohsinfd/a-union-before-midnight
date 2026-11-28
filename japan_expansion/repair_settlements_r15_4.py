"""Repair a separate continuation copy. Preserve the original save byte-for-byte."""
import hashlib, json, re, shutil, subprocess
from datetime import datetime
from pathlib import Path
import build as b
from repair_completion_save import block_end

OUTPUT = 'JAPAN_R15_4_CONTINUE_1942_APR17.eug'


def section(text,label):
    m=re.search(r'(?m)^'+label+r' = \{',text)
    assert m,label
    end=block_end(text,m.start())
    return m.start(),end,b.get(b.parse(text[m.start():end]),label)


def repair_text(original):
    gs,ge,g=section(original,'globaldata')
    flags=dict(b.get(g,'flags',[])); countries={}
    for m in re.finditer(r'(?m)^country = \{',original):
        tag=re.search(r'\btag = (\w+)',original[m.start():m.start()+500])[1]
        if tag in {'JAP','BRU','SAR','MLY','INO','PHI','U87','SIA','VIE','BUR','IND','LAO','CMB','AST','NZL','PER','IRQ','EGY'}:
            countries[tag]=b.get(b.parse(original[m.start():block_end(original,m.start())]),'country')
    assert b.get(countries['BRU'],'puppet')=='JAP'
    assert b.get(countries['SAR'],'puppet')=='JAP'
    japan_owned={int(v) for _,v in b.get(countries['JAP'],'ownedprovinces')}
    events=json.loads((b.HERE/'events.json').read_text(encoding='utf-8'));by={e['key']:e for e in events}
    roots=[e for e in events if e['module']=='settlements' and e['decision']]
    updated={};reconciled=[]
    for root in roots:
        k=root['key'];tag=by[k+'_local']['country']
        if tag not in countries or b.get(countries[tag],'puppet')!='JAP':continue
        promised=[int(p) for name,value in flags.items() if name.startswith('JX_'+k+'_HELD_') and str(value)!='0' for p in [name.rsplit('_',1)[1]]]
        if flags.get('JX_'+k+'_BASES')=='1' and any(p not in japan_owned for p in promised):continue
        if flags.get('JX_'+k+'_SETTLED')!='1':reconciled.append(k)
        updated.update({'JX_'+k+'_PUPPET':'1','JX_'+k+'_SETTLED':'1',
                        'JX_'+k+'_ANNOUNCED':'1','JX_'+k+'_PENDING':'0',
                        'JX_'+k+'_WAIT':'0'})
    assert {'brunei','sarawak'}<=set(reconciled)
    updated['JX_R15_4_SAVE_REPAIRED']='1'
    # Re-enable only the undelivered starter army. Existing navy/convoy receipts
    # and all production orders are preserved, not reset or awarded twice.
    sar=countries['SAR'];land=b.getall(sar,'landunit')
    missing=not land and flags.get('JX_AID_SAR_ARMY_DONE')!='1'
    if missing:
        updated['JX_AID_SAR_ARMY_CLOSED']='0'
        updated['JX_AID_SAR_ARMY_TRY1']='0'
        updated['JX_AID_SAR_ARMY_TRY2']='0'
    gtext=original[gs:ge]
    fm=re.search(r'\bflags = \{',gtext);fe=block_end(gtext,fm.start())
    ftext=gtext[fm.start():fe]
    for name,value in updated.items():
        pattern=r'(\b'+re.escape(name)+r'\s*=\s*)\d+'
        if re.search(pattern,ftext):ftext=re.sub(pattern,lambda m:m[1]+value,ftext)
        else:ftext=ftext[:-1]+'\t'+name+' = '+value+'\n\t}'
    gtext=gtext[:fm.start()]+ftext+gtext[fe:]
    # Cancel obsolete stage timers. A settlement dismissed by the player must
    # not even produce an empty compatibility popup later.
    qm=re.search(r'\bqueued_events = \{',gtext);qe=block_end(gtext,qm.start())
    queue=b.get(b.parse(gtext[qm.start():qe]),'queued_events',[])
    cancel={str(by[k+'_'+suffix]['id']) for k in {r['key'] for r in roots}
            if (updated.get('JX_'+k+'_SETTLED',flags.get('JX_'+k+'_SETTLED'))=='1'
                or flags.get('JX_'+k+'_DISMISSED')=='1')
            for suffix in ('prepare','create','commit','local','verify','confirmed','failed')
            if k+'_'+suffix in by}
    army_id=str(by['relief_SAR_army']['id']);removed=[];kept=[]
    for name,node in queue:
        identity=b.get(node,'id')
        if identity in cancel or (missing and identity==army_id):removed.append(identity)
        else:kept.append((name,node))
    if missing:kept.append(('event',[('tag','SAR'),('id',army_id),('hour','1')]))
    replacement='queued_events = {\n'+b.serialise(kept,2)+'\n\t}'
    gtext=gtext[:qm.start()]+replacement+gtext[qe:]
    text=original[:gs]+gtext+original[ge:]
    text=re.sub(r'^name = "[^"]*"','name = "Japan R15.4 - 17 April 1942 - Continue"',text,count=1)
    # All actual country/province/unit/resource/war data must remain identical.
    _,_,newg=section(text,'globaldata')
    before=[x for x in g if x[0] not in {'flags','queued_events'}]
    after=[x for x in newg if x[0] not in {'flags','queued_events'}]
    assert before==after,'Diplomatic state changed'
    assert text[text.index('\nprovince = {'):]==original[original.index('\nprovince = {'):], 'Campaign world data changed'
    return text,dict(reconciled=reconciled,flag_changes=updated,cancelled_timers=removed,
                     sarawak_defence_delivery_in_hours=1 if missing else None,
                     sarawak_defence_units=2 if missing else 0,
                     countries_units_resources_provinces_and_wars_preserved=True)


def run():
    proc=subprocess.run(['tasklist.exe','/FI','IMAGENAME eq Darkest Hour.exe'],capture_output=True,text=True)
    assert 'Darkest Hour.exe' not in proc.stdout,'Close the game before installing'
    folder=b.TARGET/'scenarios/save games'
    source=max((p for p in folder.glob('*.eug') if not p.name.startswith('JAPAN_R15_4_')),key=lambda p:p.stat().st_mtime)
    assert source.name=='ASDASDEmpire of Japan_1942_April_17.eug',source.name
    raw=source.read_bytes();original=raw.decode('latin1').replace('\r\n','\n')
    text,report=repair_text(original)
    warnings=[];b.parse(text,warnings);assert not warnings,warnings
    destination=folder/OUTPUT;assert not destination.exists(),'Continuation already exists'
    backup=b.HERE/'backups'/('R15_4-'+datetime.now().strftime('%Y%m%d-%H%M%S'));backup.mkdir(parents=True)
    shutil.copy2(source,backup/source.name)
    sidecar=source.with_suffix('.eug.cfg')
    if sidecar.exists():shutil.copy2(sidecar,backup/sidecar.name);shutil.copy2(sidecar,destination.with_suffix('.eug.cfg'))
    destination.write_bytes(text.replace('\n','\r\n').encode('latin1'))
    assert source.read_bytes()==raw
    report.update(version=b.VERSION,passed=True,source=str(source),destination=str(destination),backup=str(backup),
                  source_sha256=hashlib.sha256(raw).hexdigest(),destination_sha256=hashlib.sha256(destination.read_bytes()).hexdigest(),
                  original_unchanged=True,game_launched=False)
    (b.HERE/'R15_4_SAVE_REPAIR.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':run()
