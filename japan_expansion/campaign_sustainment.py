"""Finite recovery and AI-only technical processing; no game launch."""
import re
from catalog import *
from r14_peace import guarded_action,protected
REPORT={}
def apply():
 if REPORT:return REPORT
 from build import parse,get,serialise
 old={e.key:e.id for e in EVENTS};by={e.key:e for e in EVENTS}
 capacity={}
 for root in list(EVENTS):
  if not(root.decision and root.key.startswith('r15_')):continue
  branch='NAVY' if any(x in root.key for x in ('carrier','anchorage','pacific')) else 'ARMY'
  capacity['JX_'+root.key.upper()+'_OWNS_COMMITMENT']=branch
 for e in EVENTS:
  branch=next((v for k,v in capacity.items() if k in e.gate+str(e.actions)),None)
  if branch:
   token='JX_R15_'+branch+'_PENDING'
   e.gate=e.gate.replace('JX_R15_MAJOR_PENDING',token)
   for a in e.actions:
    a.gate=a.gate.replace('JX_R15_MAJOR_PENDING',token);a.commands=[c.replace('JX_R15_MAJOR_PENDING',token) for c in a.commands]
   e.desc=e.desc.replace('Training and transport staff can handle one major programme at a time.','Army and Navy staff can each handle one major programme at a time.')
 for key in ('r15_carrier_recovery','r15_anchorage_recovery'):
  by[key].desc=by[key].desc.replace('One funded attempt; a refund also ends this plan.','An interrupted delivery returns the investment and allows another attempt.')
  for i in (0,1):
   a=by[key+'_finish_'+str(i)].actions[1]
   a.commands=[c for c in a.commands if not('type = setflag' in c and 'which = JX_'+key.upper()+'_CLOSED' in c)]
 tags=sorted({e.country for e in EVENTS if e.module=='settlements' and e.key.endswith('_local')}-{'JAP',''})
 for tag in tags:
  g='flag = JX_ACTIVE '+puppet(tag)+' NOT = { flag = JX_R155_STABLE_'+tag+' }'
  commands=[cond('dissent = 3',cmd('dissent',value=-3)),cond('dissent = 6',cmd('dissent',value=-3)),cond('dissent = 3',cmd('dissent',value=-2)),cond('NOT = { supplies = 1000 }',cmd('supplies',value=1000)),cond('NOT = { oil = 300 }',cmd('oilpool',value=300)),flag('R155_STABLE_'+tag)]
  event('r155_stable_'+tag,'Local government takes charge','',country=tag,gate=g,offset=2,module='release_support',actions=[guarded_action('',commands,g)]).engine_hidden=True
 for tag,name in [('GER','Germany'),('ITA','Italy')]:
  key='r155_aid_'+tag;g=active()+' year = 1941 exists = '+tag+' NOT = { war = { country = JAP country = '+tag+' } flag = JX_'+key+'_WAIT }'
  event(key,'Sustain '+name+' in the war','Deliver 10,000 oil and 6,000 supplies. Including transit, Japan pays 12,000 oil, 8,000 supplies and 150 money. Another shipment can leave after 90 days. Alliances and wars do not change.',decision=True,persistent=True,year=1941,gate=g,ready='oil = 12000 supplies = 8000 money = 150',module='axis',actions=[guarded_action('Send the shipment',[cmd('oilpool',value=-12000),cmd('supplies',value=-8000),cmd('money',value=-150),flag(key+'_WAIT'),later(key+'_receive',1,tag),later(key+'_return',90,'MAN')],g+' oil = 12000 supplies = 8000 money = 150'),Action('Leave the shipment for later',[],gate=g)])
  event(key+'_receive','Japanese supplies arrive','',country=tag,triggered=True,module='axis',actions=[Action('',[cmd('oilpool',value=10000),cmd('supplies',value=6000)],chance=100)]).engine_hidden=True
  event(key+'_return','Shipping is available again','',country='',triggered=True,module='axis',actions=[Action('',[clear(key+'_WAIT')],chance=100)]).engine_hidden=True
 for key,tag in [('hawaii','USA'),('australia','AST'),('ocean','ENG')]:
  prefix='r15_enemy_'+key;mark='R155_SECOND_'+key.upper();ready='R155_READY_'+key.upper()
  for a in by[prefix+'_arrived'].actions:
   if a.commands:a.commands += [cond('NOT = { flag = JX_'+mark+'_SCHEDULED }',later('r155_ready_'+key,365,tag)),flag(mark+'_SCHEDULED')]
  event('r155_ready_'+key,'The next reserve can be raised','',country=tag,triggered=True,module='r15_enemy',actions=[Action('',[flag(ready)],chance=100)]).engine_hidden=True
  flags=set()
  for e in EVENTS:
   if e.key.startswith(prefix):flags.update(re.findall(r'JX_R15_E_'+key.upper()+r'_[A-Z0-9_]+',e.gate+str(e.actions)))
  g='flag = JX_ACTIVE year = 1943 flag = JX_'+ready+' NOT = { flag = JX_'+mark+' } war = { country = JAP country = '+tag+' }'
  event('r155_second_'+key,'A second reserve is authorised','',country=tag,gate=g,offset=7,persistent=True,module='r15_enemy',actions=[guarded_action('',[clear(f[3:]) for f in sorted(flags)]+[flag(mark)],g)]).engine_hidden=True
 technical=[]
 for e in EVENTS:
  if e.country!='JAP' or e.desc or e.decision:continue
  text=e.gate+str(e.actions)
  if re.search(r'\b(?:money|supplies|oil|manpower|technology|atwar|ic) =',text):continue
  if any(get(parse(c),'type') not in {'setflag','clrflag','event','trigger','sleepevent'} for a in e.actions for c in a.commands):continue
  e.country='';e.gate=e.gate.replace('ai = no','NOT = { ai = JAP }');e.engine_hidden=True
  for a in e.actions:
   a.gate=a.gate.replace('ai = no','NOT = { ai = JAP }');a.commands=[c.replace('ai = no','NOT = { ai = JAP }') for c in a.commands]
  technical.append(e.key)
 generic={e.key for e in EVENTS if not e.country and e.triggered};routed=0
 for e in EVENTS:
  for a in e.actions:
   out=[]
   for c in a.commands:
    n=parse(c);target=str(get(n,'which','')).lstrip('@')
    if get(n,'type') in ('trigger','event') and target in generic:
     worker=e.country if e.country and e.country!='JAP' else 'MAN';delay=int(get(n,'when',0));absent=''
     for t in ([worker] if worker!='MAN' else ['MAN','USA','ENG','GER','ITA','SOV','PHI','INO']):
      out.append(protected(cond(absent+' exists = '+t,cmd('event',which='@'+target,where=t,when=delay)),serialise(get(n,'trigger',[])) or 'year = 1933'));absent+=' NOT = { exists = '+t+' }'
     routed+=1
    else:out.append(c)
   a.commands=out
 for e in EVENTS:
  if not e.country and not e.triggered and not e.gate.startswith('ai = yes'):e.gate='ai = yes '+e.gate
 assert all(by[k].id==v for k,v in old.items())
 REPORT.update(capacity=capacity,technical=technical,routed=routed,puppets=tags,original_ids=old)
 return REPORT
