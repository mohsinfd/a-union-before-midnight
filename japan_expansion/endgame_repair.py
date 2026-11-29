"""R15.6 country handoff and finite long-war sustainment."""
import re
from catalog import *
from r14_peace import guarded_action,protected
REPORT={}
def apply():
 if REPORT:return REPORT
 from build import parse,get
 by={e.key:e for e in EVENTS};old={e.key:e.id for e in EVENTS}
 # The successor can appear after its foreign withdrawal handler returns.
 # Always perform the puppet handoff later; do not rely on synchronous tag changes.
 root=by['india']
 for a in root.actions[:3]:
  clean=[]
  for c in a.commands:
   n=parse(c);typ=get(n,'type');target=str(get(n,'which','')).lstrip('@')
   if typ in ('make_puppet','access') or typ=='event' and target in ('india_local','india_verify'):continue
   clean.append(c)
  gate='flag = JX_india_PENDING NOT = { flag = JX_india_SETTLED flag = JX_india_DISMISSED flag = JX_R156_INDIA_HANDOFF }'
  a.commands=guarded_action('',[clear('R156_INDIA_HANDOFF')],root.gate).commands+clean+guarded_action('',[flag('R156_INDIA_HANDOFF'),later('india_commit',2)],gate).commands
 commit=by['india_commit']
 commit.title='India accepts the selected agreement'
 commit.desc="The successor government is now in place. Apply the relationship selected in the settlement. A puppet joins Japan's wars; a neutral government grants access. The final confirmation checks the promised bases. Japan's other wars continue."
 commit.engine_hidden=False
 commit.actions[0].name='Put the selected agreement into force'
 for a in commit.actions:
  a.commands=[protected(c,'NOT = { puppet = { country = IND country = JAP } }') if 'type = make_puppet' in c else c for c in a.commands]
 # An interrupted handoff gives one actual result rather than hanging pending.
 fallback='flag = JX_india_PENDING NOT = { flag = JX_india_SETTLED flag = JX_india_DISMISSED exists = IND }'
 commit.actions.append(guarded_action('Continue the occupation',[later('india_verify',1)],fallback))
 # Lower the geographic entry threshold consistently throughout the inherited
 # demand chain, while retaining budgets, transfers, refusals and safe peace.
 pattern=r'lost_national\s*=\s*\{\s*country = USA\s+value = 40\s*\}'
 replacement='lost_national = { country = USA value = 25 } NOT = { army = { country = USA size = 101 type = 0 when = 0 where = 1 which = 1 } }'
 changed=[]
 for e in EVENTS:
  texts=e.gate+str(e.actions)
  if re.search(pattern,texts):
   e.gate=re.sub(pattern,replacement,e.gate)
   for a in e.actions:
    a.gate=re.sub(pattern,replacement,a.gate);a.commands=[re.sub(pattern,replacement,c) for c in a.commands]
   changed.append(e.key)
 by['us_mainland'].year=1942
 by['us_mainland'].desc='From 1942, demand a settlement after America loses 25 percent of its national territory, Japan holds a West Coast port, and America has no more than 100 deployed land formations. Choose the territorial terms before America answers. Refusal permits another offer after 90 days; the existing surrender chain still checks every transfer before peace. American withdrawal also ends its inherited alliance wars.'
 by['us_national_terms'].desc=by['us_national_terms'].desc.replace('40 percent','25 percent')
 # Supply/refining reserves are finite. No instant units or permanent global discounts.
 gate=active()+' year = 1941 OR = { war = { country = JAP country = USA } war = { country = JAP country = ENG } } NOT = { flag = JX_R156_RESERVE }'
 event('r156_war_reserve','The national replacement reserve','Release 300 manpower for replacements and new formations. Expanded recruitment adds 0.8 manpower daily and wartime refining adds 60 oil daily for three years. The temporary support ends sooner if Japan leaves both the British and American wars. Existing mobilisation, production and supply costs still apply.',gate=gate,offset=1,module='wartime_mobilization',actions=[guarded_action('Sustain the armed forces',[cmd('manpowerpool',value=300),cmd('free_manpower',value=0.8),cmd('free_oil',value=60),flag('R156_RESERVE'),flag('R156_SUPPORT'),later('r156_support_end',1080)],gate)])
 live='flag = JX_R156_SUPPORT'
 event('r156_support_end','The temporary war reserve ends','The temporary 0.8 daily manpower and 60 daily oil end. Recruits and fuel already received remain available.',triggered=True,module='wartime_mobilization',actions=[guarded_action('Return to ordinary recruitment',[cmd('free_manpower',value=-0.8),cmd('free_oil',value=-60),clear('R156_SUPPORT')],live),Action('',[],gate='NOT = { '+live+' }')])
 event('r156_peacetime_support_end','The temporary war reserve ends','The British and American wars have ended. Temporary recruitment and refining support end; stocks already received remain.',gate=live+' NOT = { war = { country = JAP country = USA } war = { country = JAP country = ENG } }',offset=1,module='wartime_mobilization',actions=[guarded_action('Return to ordinary recruitment',[cmd('free_manpower',value=-0.8),cmd('free_oil',value=-60),clear('R156_SUPPORT')],live)])
 # Do not wait until only days of fuel remain before accepting a paid order.
 for e in EVENTS:
  if e.key=='wartime_fuel_batch' or e.key.startswith('fuel_batch_delivery_'):
   def limits(s):return re.sub(r'NOT = \{ oil = (1500|6000|12000) \}',lambda m:'NOT = { oil = '+{'1500':'6000','6000':'20000','12000':'40000'}[m[1]]+' }',s)
   e.gate=limits(e.gate)
   for a in e.actions:a.gate=limits(a.gate);a.commands=[limits(c) for c in a.commands]
 by['wartime_fuel_batch'].desc=by['wartime_fuel_batch'].desc.replace('Current oil must be below the chosen delivery size.','Order small batches below 6,000 oil, standard batches below 20,000 and large batches below 40,000.').replace('Current oil must be below the selected batch size.','Order small batches below 6,000 oil, standard batches below 20,000 and large batches below 40,000.')
 for tag,name in [('GER','Germany'),('ITA','Italy')]:
  e=by['r155_aid_'+tag];e.desc='Deliver 5,000 oil and 3,000 supplies. Japan pays 6,000 oil, 4,000 supplies and 75 money including transit. Another shipment can leave after 90 days. Alliances and wars do not change.'
  e.ready='oil = 6000 supplies = 4000 money = 75'
  for a in e.actions:
   a.gate=a.gate.replace('oil = 12000','oil = 6000').replace('supplies = 8000','supplies = 4000').replace('money = 150','money = 75')
   a.commands=[c.replace('value = -12000','value = -6000').replace('value = -8000','value = -4000').replace('value = -150','value = -75') for c in a.commands]
  receiver=by['r155_aid_'+tag+'_receive']
  for a in receiver.actions:a.commands=[c.replace('value = 10000','value = 5000').replace('value = 6000','value = 3000') for c in a.commands]
 assert all(by[k].id==v for k,v in old.items())
 REPORT.update(original_ids=old,us_chain_changed=changed)
 return REPORT
