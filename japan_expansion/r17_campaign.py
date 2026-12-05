"""R17: useful forces, specialist research, cabinet choices and finite industry.
New classes/events append after R16.1, preserving every released event ID.
"""
from copy import deepcopy
from pathlib import Path
from catalog import EVENTS, Action, event, active, cmd, cond, flag, clear, owned, control
from r14_peace import guarded_action
REPORT={}
NEW_CLASSES={
 'd_20':dict(index=60,base='bergsjaeger',name='Light Mountain Division',short='Light Mountain',art='r17_mountain',artkey='r17_mountain',year=1935,tech=1250,years=(1935,1939,1942,1945,1948),techpairs=((1250,0),(1260,1),(1270,2),(1280,3),(1290,4)),base_models=(9,10,11,12,13),model_names=tuple('Light Mountain '+str(y) for y in (1935,1939,1942,1945,1948))),
 'd_21':dict(index=61,base='motorized',name='Motorised Advance Division',short='Motor Advance',art='r17_mobile',artkey='r17_mobile',year=1937,tech=1396,years=(1937,1939,1942,1945,1948),techpairs=((1396,0),(1400,1),(1410,2),(1420,3),(1430,4)),base_models=(0,1,2,3,4),model_names=tuple('Motor Advance '+str(y) for y in (1937,1939,1942,1945,1948))),
}
# Historical people/institutions; this alternate campaign improves their game
# specialities. It does not claim these were their real administrative skills.
TEAM_PATCHES={
 50047:(6,['centralized_execution','fighter_tactics','training','bomber_tactics','piloting']),
 50049:(7,['centralized_execution','individual_courage','training','carrier_tactics','piloting']),
 50015:(7,['large_unit_tactics','individual_courage','centralized_execution','training','infantry_focus']),
 50019:(7,['bomber_tactics','centralized_execution','piloting','training','general_equipment']),
 50048:(8,['centralized_execution','decentralized_execution','fighter_tactics','training','bomber_tactics','piloting']),
 50050:(9,['centralized_execution','individual_courage','training','carrier_tactics','piloting','bomber_tactics']),
 50052:(8,['decentralized_execution','individual_courage','bomber_tactics','carrier_tactics','piloting','training']),
 50013:(6,['munitions','training','general_equipment','artillery','electronics']),
 50065:(7,['decentralized_execution','submarine_tactics','small_taskforce_tactics','centralized_execution','seamanship','naval_training']),
 286010:(8,['carrier_tactics','large_taskforce_tactics','naval_training','centralized_execution','seamanship','small_taskforce_tactics']),
 286015:(7,['electronics','naval_engineering','aircraft_testing','management','combined_arms_focus','technical_efficiency','mathematics']),
 286012:(8,['marine_training','small_unit_tactics','general_equipment','vehicle_engineering','training','artillery']),
 286018:(7,['mountain_training','small_unit_tactics','artillery','vehicle_engineering','training','general_equipment']),
}
# trait -> commands, availability year for the alternate appointments
CABINET={
 'jx escort priorities':([('unit','destroyer','all',-.12),('unit','transport','all',-.12),('unit','carrier','time',.06)],1937),
 'jx pilot continuity':([('unit','air','organisation',.12),('unit','air','morale',.15),('unit','air','time',.05),('extra','cag','organisation',.12),('extra','cag','morale',.15)],1937),
 'jx joint logistics':([('tc_mod',None,None,.18),('supply_consumption',None,None,-.12),('unit','land','attack',-.03)],1937),
 'jx materials first':([('resource','all',None,.12),('production','production','national',.06),('production','consumer',None,.04)],1933),
 'jx civil construction':([('province','infra','time',-.25),('province','infra','cost',-.20),('province','ic','time',-.20),('province','ic','cost',-.10),('unit','navy','time',.06)],1934),
 'jx army workshops':([('production','supplies',None,.20),('unit','land','cost',-.08),('unit','navy','cost',.06)],1936),
 'jx commercial diplomacy':([('diplomacy_cost','all',None,-.25),('diplomacy_chances','alliance',None,-5)],1933),
 'jx civilian bargain':([('production','consumer',None,-.12),('production','supplies',None,-.05)],1933),
 'jx technical intelligence':([('research','naval','time',-.10),('research','naval_doctrines','time',-.08),('research','aircraft','time',-.06),('research','land_doctrines','time',.03)],1935),
 'jx heavy fleet':([('unit','battleship','attack',.15),('unit','battlecruiser','attack',.15),('unit','battleship','defence',.10),('unit','battleship','time',-.10),('unit','carrier','time',.08)],1937),
 'jx carrier concentration':([('unit','carrier','time',-.12),('unit','carrier','cost',-.10),('unit','carrier','organisation',.08),('extra','cag','attack',.08),('unit','battleship','time',.15)],1937),
 'jx fighter priority':([('unit','interceptor','cost',-.12),('unit','multi_role','cost',-.12),('unit','cas','cost',-.12),('unit','air','organisation',.10),('research','air_doctrines','time',-.12),('unit','naval_bomber','cost',.06)],1936),
 'jx army cohesion':([('unit','land','organisation',.10),('unit','land','morale',.08),('supply_consumption',None,None,.08)],1937),
}

def apply():
 if REPORT:return REPORT
 import unique_divisions as u, unique_unit_events as ue, japan_personnel as jp, minister_integrity as mi
 from build import parse,get,serialise
 old={e.key:e.id for e in EVENTS};by={e.key:e for e in EVENTS}
 import build
 build.ART_INPUTS.update(r17_mountain='r17_mountain.png',r17_mobile='r17_mobile.png')
 u.CLASSES.update(NEW_CLASSES);u.PARENT_COLUMNS.update(bergsjaeger='MTN',motorized='MOT');u.COUNTER_LABELS.update(d_20='L',d_21='R')
 u.TERRAIN_BONUSES['d_19'].update(ATT_JUNGLE=20,ATT_RIVER=20,ATT_URBAN=15)
 u.TERRAIN_BONUSES['d_20']={'MOV_MOUNTAIN':8,'MOV_HILL':3,'ATT_MOUNTAIN':5,'MOV_FOREST':5}
 u.TERRAIN_BONUSES['d_21']={'MOV_DESERT':10,'MOV_MUDDY':5,'ATT_URBAN':-5}
 # Mirror existing Japanese concrete-class programmes to the two appended types.
 mirrors=0
 for e in list(EVENTS):
  if e.country!='JAP':continue
  for a in e.actions:
   nodes=[parse(c) for c in a.commands];additions=[]
   for node in nodes:
    for unit,info in NEW_CLASSES.items():
     if get(node,'which')==info['base'] and get(node,'type') in u.UNIT_EFFECTS:
      clone=u._clone(node,info['base'],unit)
      if clone not in nodes and clone not in additions:additions.append(clone)
   a.commands += [serialise(c) for c in additions];mirrors+=len(additions)
 # First issues have a real home assembly site, latest eligible equipment and
 # explicit full-strength restoration. The same action delivers the formation.
 for unit,info in NEW_CLASSES.items():
  key='r17_intro_'+unit;name='1st '+info['name'];core=active()+f' year = {info["year"]} technology = {info["tech"]} NOT = {{ flag = JX_R17_ISSUED_{unit} }}'
  choices=[];previous=[]
  for p,city in ue.HOME_AIRFIELDS:
   site=owned(p)+' '+control(p);g=core+' '+site+' '+' '.join('NOT = { AND = { '+x+' } }' for x in previous)
   commands=u.activation_commands(unit)+[cmd('add_corps',which='"'+name+'"',value='land',where=p)]
   commands += [cond(model_gate,cmd('add_division',which='"'+name+'"',value=unit,when=model)) for model,model_gate in u.latest_model_conditions(unit)]
   commands += [cmd('damage_division',which='"'+name+'"',value='JAP',where=-100),flag('R17_ISSUED_'+unit)]
   choices.append(guarded_action('Receive the division at '+city,commands,g));previous.append(site)
  event(key,info['name']+' enters service',('The first '+info['name'].lower()+' is ready, fully equipped and recruited. It takes no money, manpower or supplies from the national reserve. Further divisions use normal production and upkeep. Later equipment follows the matching '+('Mountain Infantry' if unit=='d_20' else 'Motorised Infantry')+' research. Allow time for organisation to recover before fighting.'),gate=core+' OR = { '+' '.join('AND = { '+x+' }' for x in previous)+' }',offset=3,persistent=True,year=info['year'],art=info['art'],module='unique_unit_introductions',actions=choices)
 for spec in u.upgrade_event_specs():
  if spec['unit'] not in NEW_CLASSES:continue
  event(spec['key'],u.CLASSES[spec['unit']]['name']+' equipment improves','The researched equipment is now available for these divisions. Existing formations can upgrade through normal production funding.',gate=spec['gate'],year=spec['year'],offset=7,persistent=True,module='unique_unit_upgrades',art=u.CLASSES[spec['unit']]['art'],actions=[Action('Use the new equipment',spec['commands'],gate=spec['gate'],chance=100)])
 ue.CONTEXT.update(d_14='Flying boats search distant sea lanes and patrol shipping routes. Their long endurance, detection equipment and low fuel use come at the cost of weak strikes against surface fleets.',d_17='Naval attack bombers concentrate torpedo and bomb strikes against fleets. They hit much harder than flying boats but have less endurance, weaker search capability and greater fuel demand.',d_19='Assault infantry bring stronger firepower, reduced attacking vulnerability and engineers for jungle, river and urban fighting. They cost more than ordinary infantry and sacrifice some defence.')
 for unit in ('d_14','d_17','d_19'):
  e=by['unique_intro_'+unit];e.desc=ue.CONTEXT[unit]+' The first formation is already funded and recruited. It arrives fully equipped at an operational Japanese home base after the required research. Further formations require normal production, crews and upkeep. Organisation recovers normally.'
 for i,entry in enumerate(jp.PERSONALITIES):
  trait,pid,position,name,desc,commands=entry
  if trait in CABINET:jp.PERSONALITIES[i]=(trait,pid,position,name,desc,CABINET[trait][0])
 import force_delivery_audit
 force_delivery_audit.CIVIL_COMMANDS=CABINET['jx civil construction'][0]
 mi.apply()  # Generate exact effect descriptions after replacing the commands.
 # National subcontracting capacity avoids province construction caps and
 # ownership-transfer failures. These are real, finite off-map IC grants.
 for year in (1934,1936,1939):
  g=active()+f' year = {year} NOT = {{ flag = JX_R17_INDUSTRY_{year} }} '+owned(1552)+' '+control(1552)
  commands=[cmd('free_ic',value=6),cmd('free_energy',value=12),cmd('free_metal',value=6),cmd('free_rare_materials',value=3),flag('R17_INDUSTRY_'+str(year))]
  event('r17_industry_'+str(year),'New factories open', 'Dispersed machine shops and subcontractors add six IC to national industrial capacity. Domestic contracts add 12 energy, 6 metal and 3 rare materials daily. These openings occur once; they grant no oil or military formations.',year=year,gate=g,offset=3,module='industry',art='industry',actions=[guarded_action('Open the factories',commands,g)])
 # Native queue orders: fixed daily IC, one hull per line. when=1 is serial
 # length, NOT model index. Research 3490 makes the SHBB hull available.
 gate=active()+' year = 1937 technology = 3490 NOT = { technology = 12050 flag = JX_R17_YAMATO_ORDERED flag = JX_R17_YAMATO_DECLINED } '+owned(1552)+' '+control(1552)
 funded=gate+' manpower = 20 money = 200 supplies = 1500'
 commands=[cmd('money',value=-200),cmd('supplies',value=-1500),cmd('build_division',which='battleship',when=1,cost=-2,name='"Yamato"'),cmd('build_division',which='battleship',when=1,cost=-2,name='"Musashi"'),flag('R17_YAMATO_ORDERED')]
 event('r17_yamato','Fund Yamato and Musashi','A special naval appropriation supports two heavy battleships. Pay 200 money and 1,500 supplies to place Yamato and Musashi in Production. Each line costs a fixed 2 IC daily and needs its normal construction time and crew. Fund both lines with 4 IC. Keep 20 manpower available when ordering; the ships use only their normal crews, not the full reserve. They are not completed ships. The offer requires the 1937 super-heavy battleship research and closes when the 1944 heavy hull is researched. No other battleship receives this subsidy.',decision=True,ready='manpower = 20 money = 200 supplies = 1500',gate=gate,persistent=True,year=1937,module='navy',art='naval',actions=[guarded_action('Order both subsidised battleships',commands,funded),Action('Keep the offer for later',[],gate=gate),guarded_action('Decline this special appropriation',[flag('R17_YAMATO_DECLINED')],gate)])
 assert all(by[k].id==v for k,v in old.items())
 REPORT.update(preserved_ids=len(old),new_classes=list(NEW_CLASSES),programme_mirrors=mirrors,additional_base_ic=18,subsidised_hulls=2,bb_ic_per_line=2)
 return REPORT


def install_personnel(source,target,read,write,parse,serialise):
 """Complete portrait files and research rows before final roster validation."""
 import japan_personnel as jp
 from runtime_paths import GAME
 from PIL import Image,ImageOps
 import hashlib,json
 path=target/'db/tech/teams/teams_jap.csv';lines=[];changes=[]
 # Existing real Japanese aircraft design and doctrine teams gain the specific
 # gaps seen in the last campaign, not every possible research speciality.
 for line in read(path).splitlines():
  r=line.split(';')
  if r[0].isdigit() and int(r[0]) in TEAM_PATCHES:
   skill,skills=TEAM_PATCHES[int(r[0])];before=r.copy();r[3]=str(skill);r=r[:6]+skills+['']*(32-len(skills))+['x'];changes.append(dict(id=int(r[0]),name=r[1],skill=skill,skills=skills))
  if r[0]=='286015':r[4]='1937'
  if r[0]=='50005' and 'munitions' not in r[6:]:
   skills=[x for x in r[6:] if x and x!='x']+['munitions'];r=r[:6]+skills+['']*(32-len(skills))+['x']
  lines.append(';'.join(r))
 leaders={r[1]:r for l in read(source/'db/leaders/japan.csv').splitlines() if len(r:=l.split(';'))>15 and r[1].isdigit()}
 pics=target/'gfx/interface/pics'
 with Image.open(Path(__file__).parent/'art/r17_air_academy.png') as image:
  ImageOps.fit(image.convert('RGB'),(96,96),method=Image.Resampling.LANCZOS).save(pics/'jx_r17_air_academy.bmp')
 new_teams=[(286020,'Genda Minoru',8,1935,['fighter_tactics','decentralized_execution','piloting','training','carrier_tactics'],leaders['50303'][14]),
            (286021,'Rikugun Koku Shikan Gakko',8,1937,['bomber_tactics','centralized_execution','piloting','training','general_equipment','combined_arms_focus'],'jx_r17_air_academy')]
 for tid,name,skill,start,skills,pic in new_teams:
  assert not any(l.startswith(str(tid)+';') for l in lines)
  lines.append(';'.join([str(tid),name,pic,str(skill),str(start),'1970']+skills+['']*(32-len(skills))+['x']))
 pics=target/'gfx/interface/pics';art=[];out=[]
 def locate(name):
  for folder in (pics,source/'gfx/interface/pics',GAME/'gfx/interface/pics'):
   p=folder/(name+'.bmp')
   if p.is_file():return p
  raise FileNotFoundError('Unresolved Japanese identity portrait: '+name)
 for line in lines:
  r=line.split(';')
  if r[0].isdigit():
   original=r[2];assert original and original.lower()!='unknownminister',(r[0],r[1])
   src=locate(original);dest=pics/('jx_research_'+r[0]+'.bmp')
   with Image.open(src) as image:ImageOps.fit(image.convert('RGB'),(96,96),method=Image.Resampling.LANCZOS,centering=(.5,.38)).save(dest)
   r[2]=dest.stem;art.append(dict(id=int(r[0]),name=r[1],original_portrait=original,installed=dest.name,sha256=hashlib.sha256(dest.read_bytes()).hexdigest()))
  out.append(';'.join(r))
 write(path,'\n'.join(out)+'\n')
 path=target/'db/ministers/ministers_jap.csv';out=[];appointments=[]
 for line in read(path).splitlines():
  r=line.split(';')
  if r[0].isdigit() and r[7] in CABINET:
   if int(r[0])>=286100:r[3]=str(CABINET[r[7]][1])
   src=locate(r[9]);dest=pics/('jx_minister_'+r[0]+'.bmp')
   if src!=dest:dest.write_bytes(src.read_bytes())
   r[9]=dest.stem;appointments.append(dict(id=int(r[0]),name=r[2],start=int(r[3]),trait=r[7],portrait=dest.name))
  out.append(';'.join(r))
 write(path,'\n'.join(out)+'\n')
 REPORT.update(team_changes=changes,tech_team_count=len(art),team_portraits=art,appointments=appointments)
 write(target/'Japan Rising Documentation/R17_PERSONNEL.json',json.dumps(dict(team_changes=changes,team_portraits=art,appointments=appointments),indent=2))
 return REPORT
