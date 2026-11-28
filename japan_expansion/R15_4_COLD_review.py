"""Installed settlement repair: actual rendered files, stable units and focused regressions."""
import hashlib,json,re
import build as b
import settlement_reliability as s


def run():
    b.prepare_catalog()
    baseline=json.loads((b.HERE/'R15_4_BASELINE.json').read_text())
    for rel,expected in baseline['units'].items():
        assert hashlib.sha256((b.TARGET/rel).read_bytes()).hexdigest()==expected,rel
    actual={}
    for module in {e.module for e in b.EVENTS}:
        p=b.TARGET/'db/events/japan_rising'/(module+'.txt')
        for node in b.getall(b.parse(b.read(p)),'event'):
            identity=b.get(node,'id');assert identity not in actual
            actual[identity]=node
    assert len(actual)==len(b.EVENTS)
    for e in b.EVENTS:assert actual[str(e.id)]==b.get(b.parse(b.compiled_event(e)),'event'),e.key
    for key,identity in s.REPORT['original_ids'].items():
        assert next(e for e in b.EVENTS if e.key==key).id==identity
    suites={}
    for name in ('SEQUENCE','PEACE','TOOLTIP','COPY'):
        log=(b.HERE/('R15_4_'+name+'_TESTS.txt')).read_text()
        assert re.search(r'(?m)^OK\s*$',log),name+' suite failed: '+log[-2200:]
        assert 'FAILED' not in log
        suites[name]=dict(passed=True,tests=int(re.search(r'Ran (\d+) tests?',log)[1]))
    for e in b.EVENTS:
        for a in e.actions:
            if a.name:assert len(a.gate)<3000,(e.key,len(a.gate))
    helpers={str(e.id):e for e in b.EVENTS if e.key.startswith('r14_authorise_')}
    immediate_ai_calls=0
    for e in b.EVENTS:
        for a in e.actions:
            for c in a.commands:
                n=b.parse(b.resolve(c))
                if str(b.get(n,'which')) in helpers and b.get(n,'type') in ('event','trigger'):
                    assert b.get(n,'type')=='event' and b.get(n,'when')=='0'
                    assert b.get(n,'where')==e.country and e.country not in ('','JAP')
                    assert helpers[str(b.get(n,'which'))].country==''
                    immediate_ai_calls+=1
    assert immediate_ai_calls==s.REPORT['foreign_ai_authorisations']
    assert (b.HERE/'events.json').stat().st_size<60*1024*1024
    loaded=b.read(b.TARGET/'config/mods.csv')
    assert '\nAI_EVENT;AI_EVENT;' in '\n'+loaded
    assert all('%' not in line.split(';')[1] for line in loaded.splitlines() if line.startswith('JX_'))
    import release_support
    by={e.key:e for e in b.EVENTS}
    for tag,meta in release_support.META.items():
        main=by['relief_'+tag];army=by['relief_'+tag+'_army']
        grants=[b.get(b.parse(c),'value') for a in main.actions for c in a.commands
                if b.get(b.parse(c),'type')=='manpowerpool']
        assert grants==[str(meta['minimum']['manpower']-meta['army_manpower'])],tag
        units=[b.parse(c) for c in army.actions[0].commands if b.get(b.parse(c),'type')=='add_division']
        assert units and all(b.get(n,'where')=='-25' for n in units),tag
    r=dict(version=b.VERSION,passed=True,events=len(b.EVENTS),registered_decisions=sum(e.decision for e in b.EVENTS),modules=len({e.module for e in b.EVENTS}),
           original_ids_preserved=len(s.REPORT['original_ids']),unchanged_unit_files=len(baseline['units']),
           inlined_authorisation_calls=s.REPORT['inlined_authorisation_calls'],
           foreign_ai_authorisations=s.REPORT['foreign_ai_authorisations'],
           country_sequences=s.REPORT['country_sequences'],
           ai_global_watchers=s.REPORT['ai_global_watchers'],starter_reserves=s.REPORT['starter_reserves'],
           suites=suites,game_run=False,
           qualification='File-driven adversarial state tests and installed source parity; no engine launch or long-campaign guarantee.')
    (b.HERE/'R15_4_COLD_AUDIT.json').write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps(r,indent=2))


if __name__=='__main__':run()
