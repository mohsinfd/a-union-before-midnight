"""R16: a sustained human Japan campaign and observable country handoffs."""
import re
from catalog import *
from r14_peace import guarded_action
REPORT={}
def no(g):return 'NOT = { AND = { '+g+' } }'
def apply():
 if REPORT:return REPORT
 from build import parse,get
 by={e.key:e for e in EVENTS};old={e.key:e.id for e in EVENTS}
 base='flag = JX_R16_RECRUIT_BASE'
 welcome=by['welcome'];new='NOT = { '+base+' }'
 welcome.actions[0].commands += [cond(new,cmd('manpowerpool',value=250)),cond(new,cmd('free_manpower',value=.6)),cond(new,flag('R16_RECRUIT_BASE'))]
 welcome.desc += '\n\nExpanded recruiting starts with 250 manpower and 0.6 extra manpower daily. The supplement rises to 1.5 in the Chinese war or 2.6 against Britain, America or the USSR. Rates replace one another; equipment and reinforcement still require industry and supplies.'
 for key in ('national_callup_1941','national_mobilization_end','r156_war_reserve','r156_support_end','r156_peacetime_support_end'):
  e=by[key]
  for a in e.actions:a.commands=[cond('NOT = { flag = JX_R16_RECRUIT_BASE }',c) if get(parse(c),'type')=='free_manpower' else c for c in a.commands]
 by['national_callup_1941'].desc='The wider war releases 160 manpower and raises wartime IC by 12 percent. Daily recruiting is governed by the current war, not a five-year expiry. National mobilisation laws still apply.'
 by['national_mobilization_end'].desc='Recruitment continues at the rate set by the current war. Existing reserves remain available.'
 by['r156_war_reserve'].desc='Release 300 manpower for replacements and new formations. Extra refining adds 60 oil daily for up to three years, ending earlier when both the British and American wars end. Daily recruitment follows the current war.'
 for k in ('r156_support_end','r156_peacetime_support_end'):by[k].desc='The temporary 60 daily oil allocation ends. Recruitment continues at the rate appropriate to the current war. Existing recruits and fuel remain.'
 major='OR = { war = { country = JAP country = USA } war = { country = JAP country = ENG } war = { country = JAP country = SOV } }'
 china='OR = { war = { country = JAP country = CHI } war = { country = JAP country = CHC } }'
 normal=active()+' '+base
 stages=[('major','Recruiting for a wider war',major+' NOT = { flag = JX_R16_RECRUIT_MAJOR }',[cond('flag = JX_R16_RECRUIT_CHINA',cmd('free_manpower',value=-.9)),cmd('free_manpower',value=2),clear('R16_RECRUIT_CHINA'),flag('R16_RECRUIT_MAJOR')],'The recruiting supplement is now 2.6 manpower daily while Japan fights Britain, America or the USSR. This replaces the Chinese-war rate.'),('china','Replacements for the Chinese war',no(major)+' '+china+' NOT = { flag = JX_R16_RECRUIT_CHINA }',[cond('flag = JX_R16_RECRUIT_MAJOR',cmd('free_manpower',value=-2)),cmd('free_manpower',value=.9),clear('R16_RECRUIT_MAJOR'),flag('R16_RECRUIT_CHINA')],'The recruiting supplement is now 1.5 manpower daily. Fighting Britain, America or the USSR will raise it to 2.6 rather than stacking both rates.'),('peace','Return to peacetime recruitment',no(major)+' '+no(china)+' OR = { flag = JX_R16_RECRUIT_MAJOR flag = JX_R16_RECRUIT_CHINA }',[cond('flag = JX_R16_RECRUIT_MAJOR',cmd('free_manpower',value=-2)),cond('flag = JX_R16_RECRUIT_CHINA',cmd('free_manpower',value=-.9)),clear('R16_RECRUIT_MAJOR'),clear('R16_RECRUIT_CHINA')],'The recruiting supplement returns to 0.6 manpower daily. Renewed war will raise recruitment again; no existing manpower is removed.')]
 for suffix,title,g,commands,desc in stages:
  gate=normal+' '+g;event('r16_recruit_'+suffix,title,desc,gate=gate,persistent=True,offset=1,module='wartime_mobilization',actions=[guarded_action('Apply the recruiting rate',commands,gate)])
 # Keep resource and project receipts, remove unrelated global staff locks.
 locks=('JX_R15_MAJOR_PENDING','JX_R15_ARMY_PENDING','JX_R15_NAVY_PENDING')
 for e in EVENTS:
  if e.key.startswith('r15_'):
   for a in e.actions:
    a.gate=re.sub(r'NOT = \{ flag = JX_R15_(?:MAJOR|ARMY|NAVY)_PENDING \}','year = 1933',a.gate)
    a.commands=[c for c in a.commands if not any('which = '+k in c and get(parse(c),'type') in ('setflag','clrflag') for k in locks)]
   e.desc=e.desc.replace('Army and Navy staff can each handle one major programme at a time.','Each programme has its own delivery and payment. Other funded programmes can continue.').replace('Both choices occupy the major investment until delivery.','The selected order remains pending until delivery.')
 # A rebuilding American army must not invalidate territorial negotiations.
 cap='NOT = { army = { country = USA size = 101 type = 0 when = 0 where = 1 which = 1 } }'
 for e in EVENTS:
  e.gate=e.gate.replace(cap,'')
  for a in e.actions:
   a.gate=a.gate.replace(cap,'');a.commands=[c.replace(cap,'') for c in a.commands]
  if e.key.startswith('us_inv_'):
   for a in e.actions:
    a.commands=[re.sub(r'(\bwhen\s*=\s*)90\b',r'\g<1>30',c) if get(parse(c),'type')=='event' and str(get(parse(c),'which','')).strip('\"')=='@us_inv_return' else c for c in a.commands]
   e.desc=e.desc.replace('90 days','30 days')
 by['us_mainland'].desc='From 1942, demand a settlement after America loses 25 percent of its national territory and Japan holds a West Coast port. American mobilisation does not close this option. Choose the territorial terms before America answers. Refusal allows a renewed offer after 30 days; after two refusals another qualifying offer is accepted. Selected transfers are checked before peace. America leaves its inherited alliance wars.'
 by['us_national_terms'].desc=by['us_national_terms'].desc.replace('90 days','30 days')
 # India: plain country-specific native stages, not nested foreign callbacks.
 root=by['india'];opening=root.gate;pending='flag = JX_india_PENDING NOT = { flag = JX_india_SETTLED flag = JX_india_DISMISSED }'
 for i,a in enumerate(root.actions[:3]):
  commands=[clear('india_PUPPET'),clear('india_NEUTRAL'),clear('india_BASES'),clear('india_HELD_1517'),clear('R16_IND_READY'),clear('R16_IND_FINAL'),clear('R16_IND_LOCAL'),clear('R14_india_WITHDRAWING')]
  commands += [flag('india_NEUTRAL' if i==2 else 'india_PUPPET')]
  if i==0:commands += [flag('india_BASES'),cond(control(1517),flag('india_HELD_1517'))]
  commands += [cond('exists = U02',cmd('access',which='U02')),cond('exists = IND',cmd('access',which='IND'))]
  # Retain the already-owned colonial release branch; the new pollers finish it.
  commands += [cond('NOT = { exists = U02 exists = IND }',cmd('independence',which='IND',value=1,when=0)),flag('india_PENDING')]
  a.commands=[cond(opening,c) for c in commands]
 root.desc="Choose a Japanese puppet or a neutral treaty state. A puppet joins Japan's wars; a neutral state grants access. Bombay remains Japanese only if selected and held before the agreement. Entry rights are ordered before the Raj withdraws. The new government is established first, then Japan confirms the relationship. If it stalls, reopen this offer to stop the attempt. Japan's other wars continue."
 # Retain IDs but retire every old India receiver capable of restarting a chain.
 for suffix in ('prepare','create','withdraw','withdraw_existing','commit','local','verify','failed','confirmed','merge'):
  e=by.get('india_'+suffix)
  if e:e.actions=[Action('',[],gate='ai = yes ai = no')];e.gate='' if e.triggered else 'ai = yes ai = no';e.engine_hidden=True
 # Native AI stage: grant rights before ending the old country's wars.
 g=pending+' exists = U02 NOT = { flag = JX_R16_IND_READY } '+control(1459)+' OR = { '+control(1447)+' '+control(1517)+' }'
 actions=[]
 common=[cond('ispuppet = U02',cmd('end_puppet')),cmd('access',which='JAP'),cmd('leave_alliance',when=1),cmd('peace',which='JAP',value=1)]
 actions.append(Action('',common+[cmd('country',which='IND'),cmd('access',which='JAP'),flag('R14_india_WITHDRAWING'),flag('R16_IND_READY')],gate='NOT = { exists = IND }',chance=100))
 actions.append(Action('',common+[flag('R14_india_WITHDRAWING'),flag('R16_IND_READY')],gate='exists = IND',chance=100))
 event('r16_ind_raj','The Raj accepts the settlement','',country='U02',gate=g,offset=1,module='settlements',actions=actions).engine_hidden=True
 g=pending+' exists = IND exists = U02 flag = JX_R16_IND_READY'
 event('r16_ind_merge','The Indian governments unite','',country='IND',gate=g,offset=1,module='settlements',actions=[Action('',[cmd('inherit',which='U02',value=1)],chance=100)]).engine_hidden=True
 g=pending+' exists = IND NOT = { exists = U02 flag = JX_R16_IND_READY } war = { country = JAP country = IND }'
 event('r16_ind_existing','India accepts the settlement','',country='IND',gate=g,offset=1,module='settlements',actions=[Action('',[cond('ispuppet = IND',cmd('end_puppet')),cmd('access',which='JAP'),cmd('leave_alliance',when=1),cmd('peace',which='JAP',value=1),flag('R16_IND_READY')],chance=100)]).engine_hidden=True
 g=pending+' exists = IND NOT = { exists = U02 flag = JX_R16_IND_FINAL war = { country = JAP country = IND } }'
 event('r16_ind_confirm','India accepts the selected agreement','The successor government is ready. Apply the relationship chosen in the original settlement. The local government will then confirm access and any reserved Bombay base. No other Japanese war ends.',gate=g,offset=1,module='settlements',actions=[Action('Establish the Japanese puppet',[cmd('make_puppet',which='IND'),cmd('access',which='IND'),flag('R16_IND_FINAL')],gate='flag = JX_india_PUPPET',chance=100),Action('Recognise the neutral treaty state',[cmd('access',which='IND'),flag('R16_IND_FINAL')],gate='flag = JX_india_NEUTRAL',chance=100)])
 confirm=EVENTS[-1]
 for a in confirm.actions:
  valid=g+' '+a.gate
  a.gate=valid;a.commands=[cond(valid,c) for c in a.commands]
 g=pending+' exists = IND flag = JX_R16_IND_FINAL NOT = { flag = JX_R16_IND_LOCAL }'
 event('r16_ind_local','India applies the agreement','',country='IND',gate=g,offset=1,module='settlements',actions=[Action('',[cmd('access',which='JAP'),cond('flag = JX_india_BASES flag = JX_india_HELD_1517 '+owned(1517,'IND'),cmd('secedeprovince',which='JAP',value=1517,when=1)),cmd('headofstate',which=250069),cmd('headofgovernment',which=250070),cmd('chiefofstaff',which=250045),flag('R16_IND_LOCAL')],chance=100)]).engine_hidden=True
 valid='exists = IND OR = { AND = { flag = JX_india_PUPPET '+puppet('IND')+' } AND = { flag = JX_india_NEUTRAL NOT = { ispuppet = IND alliance = { country = JAP country = IND } } access = { country = IND country = JAP } access = { country = JAP country = IND } } } OR = { NOT = { flag = JX_india_BASES } NOT = { flag = JX_india_HELD_1517 } '+owned(1517)+' }'
 g='ai = yes '+pending+' flag = JX_R16_IND_LOCAL '+valid
 event('r16_ind_done','The Indian agreement is complete','',country='',gate=g,offset=1,module='settlements',actions=[Action('',[flag('india_SETTLED'),flag('india_ANNOUNCED'),clear('india_PENDING')],chance=100)]).engine_hidden=True
 # All country offers stay actionable while pending, including permanent stop.
 for e in list(EVENTS):
  if not(e.module=='settlements' and e.decision):continue
  k=e.key;open_gate=e.gate;live='flag = JX_'+k+'_PENDING NOT = { flag = JX_'+k+'_SETTLED flag = JX_'+k+'_DISMISSED }'
  marker='R16_'+k+'_CLOCK';expired='R16_'+k+'_LATE';told='R16_'+k+'_TOLD'
  for a in e.actions[:3]:
   a.commands=[cond(open_gate,clear(marker)),cond(open_gate,clear(expired)),cond(open_gate,clear(told))]+a.commands
   start=live+' NOT = { flag = JX_'+marker+' }'
   missing=''
   for worker in ('MAN','U87','CHI','ENG','USA','GER','ITA','SOV','INO'):
    a.commands.append(cond(start+' '+missing+' exists = '+worker,later('r16_'+k+'_clock',10,worker)))
    missing+=' NOT = { exists = '+worker+' }'
   a.commands.append(cond(start,flag(marker)))
  e.gate='OR = { AND = { '+open_gate+' } AND = { '+live+' } }'
  e.actions += [Action('Keep the current agreement pending',[],gate=live),Action('End this settlement permanently; keep the present position',[clear(k+'_PENDING'),flag(k+'_DISMISSED')],gate=live)]
  event('r16_'+k+'_clock','The settlement can be reviewed','',country='',triggered=True,module='settlements',actions=[Action('',[flag(expired)],chance=100)]).engine_hidden=True
  warning=live+' flag = JX_'+expired+' NOT = { flag = JX_'+told+' }'
  event('r16_'+k+'_late',e.title+' has not completed',('India must exist under the selected relationship, the Raj must have withdrawn, and any reserved Bombay base must be Japanese-owned. Those terms are not all confirmed. Leave the agreement pending or end it permanently. Current borders and other Japanese wars remain.' if k=='india' else 'The selected government or reserved bases have not all been confirmed. Existing borders and relationships remain. Leave the agreement pending or end it permanently. Negotiations will wait for your instructions.'),gate=warning,offset=1,module='settlements',actions=[Action('Keep it pending; do not repeat this warning',[flag(told)],chance=100),Action('End this settlement permanently',[clear(k+'_PENDING'),flag(k+'_DISMISSED'),flag(told)])])
 assert all(by[k].id==v for k,v in old.items())
 REPORT.update(original_ids=old,recruitment_rates=dict(peace=.6,china=1.5,major=2.6),country_offers=sum(e.decision and e.module=='settlements' for e in EVENTS))
 return REPORT
