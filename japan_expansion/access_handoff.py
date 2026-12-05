"""Grant and verify entry rights before any Indian withdrawal/peace."""
from catalog import EVENTS,cmd,flag,clear,cond
from r14_peace import guarded_action,protected
REPORT={}
def apply():
 if REPORT:return REPORT
 from build import parse,get,serialise
 by={e.key:e for e in EVENTS};changed=[]
 for key in ('india_withdraw','india_withdraw_existing'):
  e=by.get(key)
  if not e:continue
  for i,a in enumerate(e.actions):
   if not any(get(parse(c),'type') in ('leave_alliance','peace') for c in a.commands):continue
   receipt='R157_ACCESS_'+str(e.id)+'_'+str(i)
   access='access = { country = '+e.country+' country = JAP }'
   commands=[clear(receipt),cmd('access',which='JAP'),cond(access,flag(receipt))]
   for c in a.commands:
    commands.append(protected(c,'flag = JX_'+receipt))
    if get(parse(c),'type')=='country':
     commands.append(protected(cmd('access',which='JAP'),'flag = JX_'+receipt))
   commands.append(clear(receipt))
   replacement=guarded_action(a.name,commands,a.gate,a.chance)
   a.commands=replacement.commands;a.gate=replacement.gate
  changed.append(key)
 REPORT.update(changed=changed)
 return REPORT
