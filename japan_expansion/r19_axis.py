"""R19 Axis endurance: repair switch conflicts, deployment and domestic logistics."""
from copy import deepcopy
import json,re
from catalog import EVENTS,Action,event,active,cmd,cond,flag,clear,later,control
from r14_peace import guarded_action
REPORT={}
PORTS={
 'GER':{147:80,152:90,163:70,181:75,184:80,259:65,483:90,488:70,493:85,495:95,365:65,377:80,382:65,517:70,525:70,531:70},
 'ITA':{419:90,422:95,430:90,433:85,750:120,761:110,765:110,365:85,377:100,382:80,359:80},
 'FIN':{525:110,531:120,532:100,515:90,517:80,520:85}}
ALLOC={'GER':(.10,.22,.18,12),'ITA':(.10,.28,.15,12),'FIN':(.03,.12,.15,8)}
PRODUCTION={
 'GER':dict(infantry=54,motorized=7,armor=8,bergsjaeger=3,hq=2,garrison=2,interceptor=10,cas=5,tactical_bomber=3,destroyer=2,submarine=2,transports=2),
 'ITA':dict(infantry=56,bergsjaeger=5,motorized=3,hq=2,garrison=4,interceptor=10,tactical_bomber=5,naval_bomber=5,destroyer=4,light_cruiser=2,transports=4),
 'FIN':dict(infantry=82,bergsjaeger=8,hq=3,interceptor=7)}
ALL_UNITS=set('infantry cavalry motorized mechanized light_armor armor paratrooper marine bergsjaeger garrison hq militia multi_role interceptor strategic_bomber tactical_bomber naval_bomber cas transport_plane flying_bomb flying_rocket battleship light_cruiser heavy_cruiser battlecruiser destroyer carrier escort_carrier submarine nuclear_submarine transport transports light_carrier rocket_interceptor'.split())|{'d_'+str(i).zfill(2) for i in range(1,24)}
ALL_UNITS.discard('transport') # Native AI production uses the plural transports.

def put(node,key,value):
 node[:]=[(k,v) for k,v in node if k!=key];node.append((key,str(value) if not isinstance(value,list) else value))
def child(node,key):
 from build import get
 value=get(node,key)
 if value is None:value=[];node.append((key,value))
 return value

def canonical(node):
 for key,value in node:
  if isinstance(value,list):canonical(value)
 if all(key is not None for key,value in node):node.sort(key=lambda pair:str(pair[0]))
 return node

def transform(root,tag,name,complete=False):
 """Mutate only documented AI fields; run on main and partial switch profiles."""
 from build import get
 lo,hi,moving,threshold=ALLOC[tag]
 for key,value in dict(min_garrison_prop=lo,max_garrison_prop=hi,reinforcement=1.0,upgrading=.15 if tag=='GER' else .10,max_redeploying=moving,strat_redeploy_threshold=threshold).items():put(root,key,value)
 put(root,'max_front_ratio',1.4 if tag=='GER' else 1.5)
 ratios=child(root,'max_front_ratios')
 if tag=='GER':put(ratios,'SOV',2.0);put(ratios,'ENG',1.5);put(ratios,'USA',1.5)
 if tag=='ITA':put(ratios,'ENG',1.5);put(ratios,'GRE',1.5)
 if tag=='FIN':put(ratios,'SOV',1.5)
 if tag=='GER':
  put(root,'exp_force_ratio',0 if 'recall' in name.lower() else .10)
  partners=child(root,'exp_force_ratios')
  if 'recall' in name.lower():put(root,'exp_force_ratios',[])
  else:put(partners,'ITA',.6);put(partners,'FIN',.4)
  blocked=get(root,'no_exp_forces_to',[]) or [(None,t) for t in ('JAP','SIA','MAN','VIC')]
  put(root,'no_exp_forces_to',[(k,v) for k,v in blocked if v not in ('FIN','ITA')])
 elif tag=='ITA':put(root,'exp_force_ratio',.03)
 else:put(root,'exp_force_ratio',0)
 gar=child(root,'garrison');put(gar,'defend_overseas_beaches','yes')
 for key,value in dict(home_multiplier=.55 if tag=='GER' else .65,overseas_multiplier=.75 if tag=='GER' else 1.1,war_zone_odds=2.5,key_point_prio_mult=.4,reserves=8,beach=40,capital=70).items():put(gar,key,value)
 priorities=child(gar,'province_priorities')
 for p,w in PORTS[tag].items():put(priorities,str(p),max(w,float(get(priorities,str(p),0))))
 ignored=get(gar,'ignore',[]);put(gar,'ignore',[(k,v) for k,v in ignored if str(v) not in {str(p) for p in PORTS[tag]}])
 countries=child(gar,'country_priorities')
 if tag=='ITA':put(countries,'ENG',100);put(countries,'GRE',80)
 if tag=='FIN':put(countries,'SOV',140)
 if tag=='GER' and ('russia' in name.lower() or 'endurance' in name.lower()):put(countries,'SOV',140)
 areas=child(gar,'area_multiplier')
 for p in ((483,495) if tag=='GER' else (750,761,765,377) if tag=='ITA' else (525,531)):
  put(areas,str(p),1.35)
 front=child(root,'front')
 winter='winter' in name.lower();reckless=0 if winter or tag=='FIN' else min(1,int(float(get(front,'recklessness',1))))
 for key,value in dict(recklessness=reckless,enemy_reinf_days=8,reserve_prop=.06 if tag=='GER' else .04,panic_ratio_vs_ai=2.0,base_attack_odds=1.4 if tag=='GER' else 1.5 if tag=='FIN' else 1.35,min_attack_odds=1.15 if tag=='GER' else 1.25 if tag=='FIN' else 1.1,max_attack_odds=3.0,reinforce_odds=1.15,withdraw_odds=.65,support_defense_prop=.4).items():put(front,key,value)
 put(front,'distrib_vs_ai','op_defensive' if winter or tag=='FIN' else 'reactive')
 # Odds estimates only, not combat-stat changes. Avoid futile winter attacks.
 if tag in ('GER','ITA'):
  for key,value in dict(frozen_attack=.65,snow_attack=.6,blizzard_attack=.35,muddy_attack=.7).items():put(front,key,value)
 if tag=='FIN':
  passive=child(front,'passivity');put(passive,'SOV',60)
 if complete and get(root,'military') is not None:
  military=child(root,'military');put(military,'relative_build_scheme','no')
  # Brigade fitting weights, batch lengths and convoy settings are not unit
  # production percentages. Preserve them rather than zeroing the whole block.
  keys=ALL_UNITS
  for key in sorted(keys):put(military,key,PRODUCTION[tag].get(key,0))
  assert sum(PRODUCTION[tag].values())==100
 if tag in ('GER','ITA'):
  naval=get(root,'admiral')
  if naval is not None:
   for key,value in dict(min_org=75,min_dmg=85,return_org=35,return_dmg=25).items():put(naval,key,value)
 if tag=='ITA' and get(root,'invasion') is not None:
  invasion=get(root,'invasion');put(invasion,'help_allies','yes');put(invasion,'ignore','yes')
  put(invasion,'enemy',2);put(invasion,'adjacentenemy',1.5)
  targets=child(invasion,'target')
  for p,w in {750:2500,761:2200,765:2200,377:1800,365:1400,382:1200}.items():put(targets,str(p),w)
  if get(targets,'429') is not None:put(targets,'429',1200)
 return canonical(root)

def add_hidden(key,country,gate,commands,year=1940,persistent=False):
 e=event(key,'Military preparations','',country=country,gate=gate,year=year,offset=3,persistent=persistent,module='r19_axis',actions=[guarded_action('',commands,gate)])
 e.engine_hidden=True;return e

def apply():
 if REPORT:return REPORT
 import build as b
 by={e.key:e for e in EVENTS};previous={e.key:e.id for e in EVENTS}
 common='ai = yes flag = JX_ACTIVE war = { country = GER country = SOV }'
 # A real domestic burden accompanies the additional fuel. This is not paid by Japan.
 g='ai = yes flag = JX_ACTIVE war = { country = GER country = ENG } control = { province = 163 data = GER } energy = 5000 supplies = 1200 money = 75 NOT = { flag = JX_R19_REFINERY_ORDERED }'
 add_hidden('r19_refinery_order','GER',g,[cmd('energypool',value=-5000),cmd('supplies',value=-1200),cmd('money',value=-75),flag('R19_REFINERY_ORDERED'),later('r19_refinery_finish',180,'GER')])
 finish=event('r19_refinery_finish','Synthetic fuel plants open','',country='GER',triggered=True,module='r19_axis')
 ready='flag = JX_R19_REFINERY_ORDERED NOT = { flag = JX_R19_REFINERY_FINISHED } control = { province = 163 data = GER }'
 finish.actions=[guarded_action('',[cmd('free_oil',value=20),cmd('free_energy',value=-60),flag('R19_REFINERY_READY'),flag('R19_REFINERY_FINISHED')],ready),guarded_action('',[cmd('energypool',value=2500),cmd('supplies',value=600),cmd('money',value=75),flag('R19_REFINERY_FINISHED')],'flag = JX_R19_REFINERY_ORDERED NOT = { flag = JX_R19_REFINERY_FINISHED control = { province = 163 data = GER } }'),Action('',[],gate='flag = JX_R19_REFINERY_FINISHED',chance=100)];finish.engine_hidden=True
 second=common+' year = 1942 flag = JX_R19_REFINERY_READY control = { province = 163 data = GER } energy = 6000 supplies = 1500 money = 100 NOT = { oil = 2000 flag = JX_R19_REFINERY2_ORDERED }'
 add_hidden('r19_refinery2_order','GER',second,[cmd('energypool',value=-6000),cmd('supplies',value=-1500),cmd('money',value=-100),flag('R19_REFINERY2_ORDERED'),later('r19_refinery2_finish',180,'GER')],year=1942)
 second_finish=event('r19_refinery2_finish','Additional synthetic fuel plants open','',country='GER',triggered=True,module='r19_axis')
 second_ready='flag = JX_R19_REFINERY2_ORDERED NOT = { flag = JX_R19_REFINERY2_FINISHED } control = { province = 163 data = GER }'
 second_finish.actions=[guarded_action('',[cmd('free_oil',value=20),cmd('free_energy',value=-60),flag('R19_REFINERY2_FINISHED')],second_ready),guarded_action('',[cmd('energypool',value=3000),cmd('supplies',value=750),cmd('money',value=100),flag('R19_REFINERY2_FINISHED')],'flag = JX_R19_REFINERY2_ORDERED NOT = { flag = JX_R19_REFINERY2_FINISHED control = { province = 163 data = GER } }'),Action('',[],gate='flag = JX_R19_REFINERY2_FINISHED',chance=100)];second_finish.engine_hidden=True
 add_hidden('r19_recruiting','GER',common+' NOT = { flag = JX_R19_RECRUIT_ACTIVE flag = JX_R19_RECRUIT_ENDED } NOT = { year = 1945 }',[cmd('free_manpower',value=.35),flag('R19_RECRUIT_ACTIVE')],year=1941)
 end='ai = yes flag = JX_R19_RECRUIT_ACTIVE OR = { NOT = { war = { country = GER country = SOV } } year = 1945 }'
 add_hidden('r19_recruiting_end','GER',end,[cmd('free_manpower',value=-.35),clear('R19_RECRUIT_ACTIVE'),flag('R19_RECRUIT_ENDED')],year=1941)
 for season,calendar,other in (('summer','month = 3 NOT = { month = 10 }','winter'),('winter','OR = { month = 10 NOT = { month = 3 } }','summer')):
  g=common+' '+calendar+' NOT = { local_flag = R19_'+season.upper()+' }'
  add_hidden('r19_ger_'+season,'GER',g,[cmd('ai',which='"jx/r19_ger_'+season+'.ai"'),cmd('local_setflag',which='R19_'+season.upper()),cmd('local_clrflag',which='R19_'+other.upper())],year=1941,persistent=True)
 # Finland receives its existing finite aid at the Winter War, not only after
 # Germany joins. Correct our earlier vulnerability modifier's wrong sign.
 fin=by['finland_support'];fin.year=1939;fin.gate='ai = yes flag = JX_ACTIVE war = { country = FIN country = SOV }'
 for action in fin.actions:
  action.commands=[c.replace('type = frozen_defense which = land value = 5','type = frozen_defense which = land value = -5') for c in action.commands]
 # Existing Italian recovery was arriving after the African force was lost.
 by['ita_recover_b1'].gate='ai = yes flag = JX_ACTIVE war = { country = ITA country = ENG } NOT = { flag = JX_ITA_RECOVERY_B1 }'
 # Its receiver repeats the old eligibility check; update both atomically.
 for action in by['ita_apply_b1'].actions:action.gate=by['ita_recover_b1'].gate
 # Domestic merchant conversion is finite and only while a Libyan port remains usable.
 g='ai = yes flag = JX_ACTIVE war = { country = ITA country = ENG } supplies = 300 money = 25 NOT = { flag = JX_R19_ITA_SHIPPING } OR = { control = { province = 750 data = ITA } control = { province = 761 data = ITA } control = { province = 765 data = ITA } }'
 add_hidden('r19_ita_shipping','ITA',g,[cmd('supplies',value=-300),cmd('money',value=-25),cmd('transport_pool',which=-1,value=100),cmd('escort_pool',which=-1,value=40),flag('R19_ITA_SHIPPING')])
 assert all(next(e.id for e in EVENTS if e.key==key)==value for key,value in previous.items())
 REPORT.update(preserved_ids=len(previous),recruiting_rate=.35,oil_output=20,energy_input=60)
 return REPORT

def remove_not_war_usa(node):
 if not isinstance(node,list):return
 node[:]=[(k,v) for k,v in node if not(k.lower()=='not' and v==[('war',[('country','USA')])])]
 for k,v in node:
  if isinstance(v,list):remove_not_war_usa(v)

def install(target,read,write,parse,serialise):
 import build as b
 records=[]
 for path in sorted((target/'ai').rglob('*.ai')):
  match=re.match(r'(GER|ITA|FIN)_',path.name,re.I)
  if not match:continue
  tag=match[1].upper();root=parse(read(path));before=serialise(root)
  year=re.search(r'_(\d{4})',path.stem);complete=(bool(year and int(year[1])>=1940) or 'endurance' in path.stem or 'recovery_b1' in path.stem)
  transform(root,tag,path.name,complete)
  write(path,serialise(root)+'\n')
  records.append(dict(path=str(path.relative_to(target)).replace('\\','/'),country=tag,production_rebalanced=complete,changed=before!=serialise(root)))
 # A small recurring seasonal overlay coexists with patched historical switches.
 for season in ('summer','winter'):
  root=parse('switch = no');transform(root,'GER','r19_'+season)
  write(target/'ai/jx'/('r19_ger_'+season+'.ai'),serialise(root)+'\n')
 b.patch_event('db/events/AI/AI_GER.txt',3003022,lambda n:remove_not_war_usa(b.get(n,'trigger')))
 # Existing delays were only 60/90/60 days. Deep Soviet losses can override
 # the longer AI-vs-AI queue; human-Germany stock difficulty is preserved.
 source_add={b.get(n,'id'):n for n in b.getall(parse(read(b.SOURCE/'db/events/Add_on.txt')),'event')}
 for eid,prior,old,new in ((1000419,100,60,120),(1000420,1000419,90,150),(1000424,1000420,60,120)):
  def delay(n,prior=prior,old=old,new=new):
   trigger=deepcopy(b.get(source_add[str(eid)],'trigger'))
   trigger+=parse(f'OR = {{ NOT = {{ ai = GER }} event = {{ id = {prior} days = {new} }} lost_national = {{ country = SOV value = 25 }} }}')
   put(n,'trigger',trigger)
  b.patch_event('db/events/Add_on.txt',eid,delay)
 # Reuse the four original northern formations. Do not add another free corps.
 source_north=next(n for n in b.getall(parse(read(b.SOURCE/'db/events/Mods.txt')),'event') if b.get(n,'id')=='9300458')
 def north(n):
  legacy=deepcopy(b.get(source_north,'trigger'));newgate='ai = yes flag = JX_ACTIVE war = { country = GER country = SOV } war = { country = FIN country = SOV } alliance = { country = GER country = FIN }'
  sites=(517,514,515,525)
  valid=lambda p:'OR = { '+control(p,'FIN')+' '+control(p,'GER')+' }'
  ready='OR = { '+' '.join(valid(p) for p in sites)+' }'
  put(n,'trigger',parse('OR = { AND = { NOT = { flag = JX_ACTIVE } '+serialise(legacy)+' } AND = { '+newgate+' '+ready+' } }'))
  for k,a in n:
   if not k.startswith('action') or not isinstance(a,list):continue
   source_action=next(v for key,v in source_north if key==k)
   old=[deepcopy(c) for c in b.getall(source_action,'command')]
   a[:]=[(k,v) for k,v in a if k!='command']
   for c in old:a.append(('command',[('trigger',parse('NOT = { flag = JX_ACTIVE }'))]+c))
   for label,leader,ids,choices in (('Gebirgs AK Norwegen',49,(2046,2047),(517,514,515,525)),('XXXVI AK',691,(2048,2049),(514,517,515,525))):
    previous=[]
    for p in choices:
     gate=newgate+' '+valid(p)+' '+' '.join('NOT = { '+x+' }' for x in previous)
     commands=[cmd('add_corps',which='"'+label+'"',value='land',when=leader,where=p)]
     commands += [cmd('activate_division',which=14500,value=i,where=p,when=0) for i in ids]
     for c in commands:a.append(('command',parse(cond(gate,c))))
     previous.append(valid(p))
 b.patch_event('db/events/Mods.txt',9300458,north)
 REPORT['profiles']=records
 write(target/'Japan Rising Documentation/R19_AI_INSTALL.json',json.dumps(REPORT,indent=2)+'\n')
