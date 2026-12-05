"""Audit all ordinary models and dated role comparisons, with a strict change list."""
import hashlib,json
import build as b
import global_unit_balance as g

def run():
 checked=[];changes=[];roles=[];apps={};model_years={}
 for path in (b.TARGET/'db/tech').glob('*.txt'):
  for tree in b.getall(b.parse(b.read(path)),'technology'):
   for app in b.getall(tree,'application'):
    apps[b.get(app,'id')]=app
    for c in b.getall(b.get(app,'effects',[]),'command'):
     if b.get(c,'type')=='new_model' and not b.get(c,'trigger'):
      model_years[b.get(c,'which'),int(b.get(c,'value',0))]=int(b.get(app,'year',0))
 for folder in ('divisions','brigades'):
  for path in sorted((b.SOURCE/'db/units'/folder).glob('*.txt')):
   original=b.getall(b.parse(b.read(path)),'model');actual=b.getall(b.parse(b.read(b.TARGET/'db/units'/folder/path.name)),'model')
   expected=b.getall(b.parse(b.read(path)),'model')
   if folder=='divisions':
    g.patch(path.stem,expected,b.get,b.set_value)
    if path.stem=='d_01':b.set_value(expected[1],'morale','50')
   assert actual==expected,('Unlisted ordinary model change',folder,path.name)
   for i,(old,new) in enumerate(zip(original,actual)):
    # Reserved slots and empty model-zero equipment have no build time.
    # Preserve those placeholders rather than treating them as free units.
    if b.get(new,'buildtime') is not None:assert float(b.get(new,'cost',1))>0 and float(b.get(new,'buildtime'))>0
    checked.append(dict(unit=path.stem,folder=folder,model=i,placeholder=b.get(new,'buildtime') is None))
    fields={k for k in dict(old).keys()|dict(new).keys() if b.get(old,k)!=b.get(new,k)}
    if fields:changes.append(dict(unit=path.stem,model=i,fields={k:dict(before=b.get(old,k),after=b.get(new,k)) for k in sorted(fields)}))
   if folder=='divisions' and actual:
    for year in (1933,1937,1941,1944,1948):
     available=[i for i in range(len(actual)) if model_years.get((path.stem,i),9999)<=year]
     if not available:continue
     i=max(available);m=actual[i]
     roles.append(dict(year=year,unit=path.stem,model=i,fields={k:b.get(m,k) for k in ('cost','buildtime','manpower','maxspeed','range','softattack','hardattack','airattack','navalattack','seaattack','subattack','defensiveness','toughness','airdefence','seadefence','supplyconsumption','fuelconsumption')}))
 baseline=json.loads((b.HERE/'R18_NATIVE_BASELINE.json').read_text());unchanged=0
 for rel,h in baseline.items():
  if rel.split('/')[-1] in ('interceptor.txt','marine.txt','naval_bomber.txt','transport_plane.txt'):continue
  assert hashlib.sha256((b.TARGET/rel).read_bytes()).hexdigest()==h,rel
  unchanged+=1
 report=dict(version=b.VERSION,passed=True,ordinary_models_reviewed=len(checked),placeholder_models=sum(row['placeholder'] for row in checked),ordinary_files_unchanged=unchanged,
             changed_model_entries=sum(row['unit']!='d_01' for row in changes),retained_earlier_repairs=sum(row['unit']=='d_01' for row in changes),changes=changes,dated_role_comparisons=roles,
             findings=['The earlier correction of inherited SS infantry morale 540 to 50 is preserved; it is not a new R18 change.',
              'Transport cost/range was the clearest ordinary-unit usability problem; six models retuned for all countries.',
              'Early jet NAV lost both range and naval attack. Retained a range drawback but restored prior striking power.',
              'Marine/paratrooper manpower and construction premiums buy specialist missions; no evidence supports globally cheapening every elite division.',
              'Motorised/armour speed cannot be assessed as road km/h: terrain, infrastructure, fuel and doctrines matter. Values retained.',
              'CAS/TAC/INT upgrades have role tradeoffs; isolated stat reductions are not automatically broken upgrades. Values retained.',
              'Fleet combat depends on screens, positioning, CAGs and doctrines. No unsupported global battleship/carrier buff applied.'],
             limitations='Dated rows select equipment by published research year; they are not achievable research schedules or effective combat forecasts. Existing national modifiers and AI production may change outcomes.',game_run=False)
 (b.HERE/'R18_GLOBAL_BALANCE_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
