"""R18: useful expedition forces, clear fighter unlocks and convoy protection."""
from catalog import EVENTS,Action,event,active,cmd,cond,flag,clear,owned,control,fire
from r14_peace import guarded_action
REPORT={}
NEW_CLASSES={
 'd_22':dict(index=62,base='interceptor',name='Gekko Night Fighter Wing',short='Night Fighter',art='r18_night',artkey='r18_night',
  year=1943,tech=4090,years=(1943,1944,1947,1950),techpairs=((4090,0),(15000,1),(15010,2),(15020,3)),base_models=(10,11,12,13),
  model_names=('J1N1 Gekko 1943','Night Fighter 1944','Night Fighter 1947','Night Fighter 1950')),
 'd_23':dict(index=63,base='marine',name='SNLF Assault Group',short='SNLF Assault',art='r18_snlf',artkey='r18_snlf',
  year=1937,tech=1590,years=(1937,1940,1943,1946,1949),techpairs=((1590,0),(1600,1),(1610,2),(1620,3),(1630,4)),base_models=(3,4,5,6,7),
  model_names=tuple('SNLF Assault '+str(y) for y in (1937,1940,1943,1946,1949))),
}
TRANSPORTS=((4290,0),(4250,1),(4260,2),(4270,3),(15180,4),(15190,5))

def transport_grant():
 """Use researched transports, with a funded model-zero fallback, never grant research."""
 commands=[cmd('activate_unit_type',which='transport_plane')]
 commands.append(cmd('add_corps',which='"Teishin Air Transport Group"',value='air',where=1552))
 for i,(tech,index) in enumerate(TRANSPORTS):
  later=' '.join('technology = '+str(t) for t,j in TRANSPORTS if j>index)
  g=('technology = '+str(tech)+' ' if index else '')+('NOT = { OR = { '+later+' } }' if later else '')
  if index:commands.append(cond(g,cmd('new_model',which='transport_plane',value=index)))
  commands.append(cond(g,cmd('add_division',which='"Teishin Air Transport Wing"',value='transport_plane',when=index)))
 commands.append(cmd('damage_division',which='"Teishin Air Transport Wing"',value='JAP',where=-100))
 return commands

def issue(unit,key,description,count=1,transport=False):
 import unique_divisions as u
 from build import parse,get
 info=u.CLASSES[unit];done='UNIQUE_INTRO_'+unit.upper()+'_DONE'
 core=active()+f' year = {info["year"]} '+u.research_gate(info,0)+' NOT = { flag = JX_'+done+' }'
 # Assembly uses Tokyo so the infantry and its aircraft cannot be split across bases.
 site=owned(1552)+' '+control(1552)
 if info['base'] in ('interceptor','multi_role','paratrooper'):site+=' building = { province = 1552 type = air_base value = 1 when = now }'
 g=core+' '+site
 name=info['name'];branch='air' if info['base'] in ('multi_role','interceptor') else 'land'
 commands=u.activation_commands(unit)+[cmd('add_corps',which='"1st '+name+'"',value=branch,where=1552)]
 for n in range(count):
  formation='1st '+name if count==1 else str(n+1)+' SNLF Assault Group'
  commands += [cond(mg,cmd('add_division',which='"'+formation+'"',value=unit,when=model)) for model,mg in u.latest_model_conditions(unit)]
  commands.append(cmd('damage_division',which='"'+formation+'"',value='JAP',where=-100))
 if transport:commands+=transport_grant()
 progress='UNIQUE_INTRO_'+unit.upper()+'_IN_PROGRESS'
 commands += [clear(progress),flag(done)]
 new=not any(e.key==key for e in EVENTS)
 if new:
  e=event(key,name+' enters service',description,gate=g,year=info['year'],offset=3,persistent=True,module='unique_unit_introductions',art=info['art'])
 else:e=next(e for e in EVENTS if e.key==key);e.gate=g;e.desc=description;e.year=info['year'];e.title=name+' enters service'
 helper=next((e for e in EVENTS if e.key=='unique_activate_'+unit),None)
 if not helper:
  helper=event('unique_activate_'+unit,name+' arrives','',triggered=True,module='unique_unit_introductions',art=info['art'])
 root_gate=g+' NOT = { flag = JX_'+progress+' }'
 e.gate=root_gate
 e.actions=[Action('Receive the funded formation'+('s' if count>1 else ''),
   [cond(root_gate,flag(progress)),cond(g+' flag = JX_'+progress,fire(helper.key))],gate=root_gate,chance=100)]
 payload=guarded_action('',commands,g)
 payload.gate=g+' flag = JX_'+progress
 helper.actions=[payload,
   Action('',[clear(progress)],gate='flag = JX_'+progress+' NOT = { AND = { '+g+' } }',chance=100),
   Action('',[],gate='NOT = { flag = JX_'+progress+' }',chance=100)]
 helper.engine_hidden=True
 return e

def apply():
 if REPORT:return REPORT
 import build as b,unique_divisions as u,unique_attachments as a
 a.ATTACHMENTS['b_03']['compatible']=tuple(dict.fromkeys((*a.ATTACHMENTS['b_03']['compatible'],'d_23')))
 previous={e.key:e.id for e in EVENTS}
 b.ART_INPUTS.update(r18_snlf='r18_snlf.png',r18_night='r18_night.png',r18_kaibokan='r18_kaibokan.png')
 u.CLASSES.update(NEW_CLASSES);u.PARENT_COLUMNS.update(interceptor='INT F',marine='MAR');u.COUNTER_LABELS.update(d_22='N',d_23='S')
 u.CLASSES['d_15']['name']='Teishin Airborne Group';u.CLASSES['d_15']['short']='Teishin Group'
 u.CLASSES['d_16']['alt_techpairs']={0:4060,1:4090,2:15000,3:15010}
 u.TERRAIN_BONUSES['d_22']={'ATT_NIGHT':40,'DEF_NIGHT':-15}
 u.TERRAIN_BONUSES['d_23']={'ATT_SHORE':10,'ATT_RIVER':5,'MOV_JUNGLE':5}
 # New types were appended after the original mirroring pass.
 for e in list(EVENTS):
  if e.country!='JAP':continue
  for a in e.actions:
   old=[b.parse(c) for c in a.commands];additions=[]
   for node in old:
    for unit,info in NEW_CLASSES.items():
     if b.get(node,'which')==info['base'] and b.get(node,'type') in u.UNIT_EFFECTS:
      clone=u._clone(node,info['base'],unit)
      if clone not in old and clone not in additions:additions.append(clone)
   a.commands += [b.serialise(node) for node in additions]
 issue('d_15','unique_intro_d_15','Teishin raiders and their transport aircraft are ready at Tokyo. Receive one six-manpower airborne group and one fully equipped transport wing, both already paid for. Later groups use normal production. Research Battlefield Interdiction (1938) and recover organisation before a combat drop.',transport=True)
 issue('d_16','unique_intro_d_16','The first land-based A6M wing is ready at Tokyo. Research either Interceptor 1940 or Multirole Fighter 1940 to receive it free. Later equipment follows either fighter branch at its service date. These fighters cover distant islands and bomber approaches; they do not join carrier air groups.')
 issue('d_22','unique_intro_d_22','Gekko night fighters are ready from 1943 after Interceptor 1942 research. Receive one fully equipped wing free at Tokyo. Use it to intercept night bomber raids over ports, industry and airfields. Its slower aircraft and weaker protection make ordinary fighters better daylight choices.')
 issue('d_23','unique_intro_d_23','Two Special Naval Landing Force assault groups are ready at Tokyo after Naval Infantry 1937 research. Each uses six manpower when built normally. They are light forces for island assaults, with lower shipping and supply needs. Full Marine divisions bring more firepower and staying power.',count=2)
 for spec in u.upgrade_event_specs():
  if spec['unit'] not in NEW_CLASSES and spec['unit']!='d_16':continue
  old=next((e for e in EVENTS if e.key==spec['key']),None)
  if old:old.gate=spec['gate'];old.actions=[Action('',spec['commands'],gate=spec['gate'],chance=100)];old.engine_hidden=True;continue
  e=event(spec['key'],u.CLASSES[spec['unit']]['name']+' equipment', '',gate=spec['gate'],year=spec['year'],offset=3,persistent=True,module='unique_unit_upgrades',art=u.CLASSES[spec['unit']]['art'],actions=[Action('',spec['commands'],gate=spec['gate'],chance=100)])
  e.engine_hidden=True
 # Radar/escort organisation produces actual convoy points, not a confusing
 # destroyer-like map unit. Each free issue and permanent improvement is finite.
 for stage,(year,tech,escorts,time,defence) in enumerate(((1939,3070,100,15,.03),(1942,3070,120,10,.03),(1944,12000,160,5,.04)),1):
  key='r18_kaibokan_'+str(stage);g=active()+f' year = {year} technology = {tech} NOT = {{ flag = JX_R18_KAIBOKAN_{stage} }}'
  if stage>1:g+=' flag = JX_R18_KAIBOKAN_'+str(stage-1)
  text=f'Coastal escort yards deliver {escorts} convoy escorts to the national pool. This funded issue costs no money, manpower or supplies. Escort construction becomes {time} percent faster and convoy defence improves by {round(defence*100)} percentage points. These are convoy escorts, not ships on the map. Assign escorts to threatened routes; losses still require replacement.'
  commands=[cmd('allow_convoy_escorts'),cmd('escort_pool',which=-1,value=escorts),cmd('convoy_prod_mod',which='escorts',value=time),cmd('convoy_def_eff',value=defence),flag('R18_KAIBOKAN_'+str(stage))]
  event(key,'Kaibokan escorts enter convoy service',text,gate=g,year=year,offset=3,module='navy',art='r18_kaibokan',actions=[guarded_action('Send the escorts to convoy service',commands,g)])
 # Clear first-year guidance without another permanent decision-panel menu.
 g=active()+' NOT = { flag = JX_R18_RESEARCH_GUIDE }'
 event('r18_research_guide','New equipment for the island war','Naval Infantry 1937 opens two funded SNLF assault groups. Interceptor 1940 or Multirole Fighter 1940 opens the land-based A6M. Airborne Infantry 1941 opens Teishin from 1942, with a transport wing included. Battlefield Interdiction enables combat drops. Interceptor 1942 opens Gekko night fighters from 1943. Their first issues are free. Further units use normal production; researching equipment does not pay their upkeep.',gate=g,year=1933,offset=3,module='preparation',art='r18_snlf',actions=[guarded_action('Prepare the research programme',[flag('R18_RESEARCH_GUIDE')],g)])
 assert all(next(e.id for e in EVENTS if e.key==k)==v for k,v in previous.items())
 REPORT.update(preserved_ids=len(previous),new_classes=list(NEW_CLASSES),free_convoy_escorts=380)
 return REPORT

def install(target,read,write,parse,serialise):
 import build as b
 # Preserve this inherited reward for AI Japan or an inactive overhaul only.
 b.patch_event('db/events/Add_on.txt',1000235,lambda n:b.add_gate(n,'trigger','NOT = { flag = JX_ACTIVE }'))
 # Keep the dormant seed for non-overhaul/AI use. The gate above prevents its
 # release in an active human Japan campaign.
