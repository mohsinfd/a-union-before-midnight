"""R16.1: global technical work runs in AI countries; choices stay with Japan.
Never redirect country-scoped payments, units, diplomacy or modifiers to proxies.
"""
import re
from catalog import EVENTS, Action, event, flag, clear, cmd, cond
from r14_peace import guarded_action, protected
REPORT={}
GLOBAL_TYPES={'setflag','clrflag','event','trigger','sleepevent'}

def context(text):
 return re.sub(r'\bai\s*=\s*no\b','NOT = { ai = JAP }',text).replace('country = JAP','country = JAP')

def apply():
 if REPORT:return REPORT
 from build import parse,get,serialise
 by={e.key:e for e in EVENTS};old={e.key:e.id for e in EVENTS};moved=[];retired=[];validations=[];batches=[]
 roots=[e for e in EVENTS if e.module=='settlements' and e.decision]
 for root in roots:
  key=root.key
  if key!='india':
   verify=by[key+'_verify'];valid=verify.actions[0].gate
   commands=[flag(key+'_SETTLED'),clear(key+'_PENDING'),flag(key+'_ANNOUNCED')]
   verify.actions=[guarded_action('',commands,valid),Action('',[],gate='NOT = { AND = { '+valid+' } }',chance=100)]
   batches+=guarded_action('',commands,valid).commands;validations.append(valid)
   for suffix in ('confirmed','failed'):
    e=by[key+'_'+suffix];e.actions=[Action('',[],chance=100)];e.gate='' if e.triggered else 'ai = yes ai = no';retired.append(e.key)
  late=by['r16_'+key+'_late'];late.actions=[Action('',[flag('R16_'+key+'_TOLD')],chance=100)]
  root.desc+=' All checks run in the background. An unfinished agreement remains available here; you may end it permanently. There is no separate verification choice.'
 # A late transfer can finish after the original callback. Keep checking actual
 # terms without clearing pending or announcing an imaginary success.
 watcher=event('r161_country_checks','Country agreements','',country='',persistent=True,offset=1,module='settlements',
  gate='ai = yes flag = JX_ACTIVE OR = { '+' '.join('AND = { '+g+' }' for g in validations)+' }',
  actions=[Action('',batches,chance=100)])
 watcher.engine_hidden=True
 # Technical flag-only receivers have no decisions to make. Reject relative
 # national predicates, which must never accidentally inspect the AI worker.
 relative=re.compile(r'\b(?:money|supplies|oil|manpower|technology|atwar|ic|dissent|local_flag|local_setflag|local_clrflag)\s*=',re.I)
 for e in list(EVENTS):
  if e.country!='JAP' or e.decision:continue
  chosen=(not e.desc or re.search(r'_(verify|confirmed|failed|return|reconsider|clock)(?:_|$)',e.key) or
          e.key.startswith('r16_') and e.key.endswith('_late') or
          e.key.startswith('r15_enemy_') and e.key.endswith(('_ordered','_arrived','_cancelled')))
  if not chosen:continue
  if any(get(parse(c),'type') not in GLOBAL_TYPES for a in e.actions for c in a.commands):continue
  text=e.gate+' '+str([(a.gate,a.commands) for a in e.actions])
  if relative.search(text):continue
  e.country='';e.engine_hidden=True;e.desc='';e.gate=context(e.gate)
  if not e.triggered:e.gate='ai = yes '+e.gate
  for a in e.actions:
   a.name='';a.gate=context(a.gate);a.commands=[context(c) for c in a.commands]
  moved.append(e.key)
 # Explicit AI recipients for every caller of a newly generic receiver. A
 # country-scoped result remains in Japan; it must not inherit a proxy actor.
 generic={e.key for e in EVENTS if not e.country and e.triggered}
 routed=0
 for e in EVENTS:
  for a in e.actions:
   out=[]
   for c in a.commands:
    node=parse(c);kind=get(node,'type');target=str(get(node,'which','')).lstrip('@')
    if kind not in ('event','trigger') or target not in generic:out.append(c);continue
    destination=get(node,'where');delay=int(get(node,'when',0))
    if destination and destination not in ('JAP','-1'):out.append(c);continue
    guard=serialise(get(node,'trigger',[])) or 'year = 1933';absent=''
    for worker in ('MAN','USA','ENG','GER','ITA','SOV','PHI','INO'):
     out.append(protected(cond(absent+' exists = '+worker,cmd('event',which='@'+target,where=worker,when=delay)),guard))
     absent+=' NOT = { exists = '+worker+' }'
    routed+=1
   a.commands=out
 # This is a country-scoped outcome, not a second selection of terms. Native
 # make_puppet executes as Japan; no foreign proxy may acquire India's mastery.
 india=by['r16_ind_confirm'];india.title="India's new government"
 india.desc="The Indian government takes office under the terms already selected. Any reserved Bombay base follows under the same agreement. Japan's other wars continue."
 india.actions=[Action('Continue',[c for a in india.actions for c in a.commands],chance=100)]
 by['india'].desc=by['india'].desc.replace('then Japan confirms the relationship','then the selected relationship takes effect')
 assert all(by[k].id==v for k,v in old.items())
 REPORT.update(moved=moved,retired=retired,background_country_checks=len(validations),routed=routed,
  remaining_native_outcomes='Japanese country-scoped deliveries and India establishment retain one outcome notice; no technical verification choice is attached.')
 return REPORT
