import copy
import json,re,hashlib,shutil,math
import build as b
from repair_completion_save import block_end

def run():
 folder=b.TARGET/'scenarios/save games';source=max((p for p in folder.glob('*.eug') if not p.name.startswith('JAPAN_R15_5_')),key=lambda p:p.stat().st_mtime)
 raw=source.read_bytes();text=raw.decode('latin1').replace('\r\n','\n');original=text
 def block(label,tag=None):
  for m in re.finditer(r'(?m)^'+label+r' = \{',text):
   end=block_end(text,m.start())
   if not tag or re.search(r'\btag = '+tag+r'\b',text[m.start():m.start()+500]):return m.start(),end,b.get(b.parse(text[m.start():end]),label)
 gs,ge,g=block('globaldata');flags=dict(b.get(g,'flags'));by={e.id:e for e in b.EVENTS};routed=0
 queue=b.get(g,'queued_events',[])
 for _,node in queue:
  e=by.get(int(b.get(node,'id')))
  if e and not e.country:
   for i,(k,v) in enumerate(node):
    if k=='tag':node[i]=(k,'MAN');routed+=1
 f=b.get(g,'flags');capacity=__import__('campaign_sustainment').REPORT['capacity']
 for branch in ('ARMY','NAVY'):
  active=any(flags.get(k)=='1' for k,v in capacity.items() if v==branch)
  f.append(('JX_R15_'+branch+'_PENDING','1' if active else '0'))
 # Previously delivered enemy waves can prepare a second reserve in a year.
 for key,tag in [('hawaii','USA'),('australia','AST'),('ocean','ENG')]:
  if flags.get('JX_R15_E_'+key.upper()+'_FORMED')=='1' and flags.get('JX_R155_SECOND_'+key.upper()+'_SCHEDULED')!='1':
   f.append(('JX_R155_SECOND_'+key.upper()+'_SCHEDULED','1'))
   e=next(e for e in b.EVENTS if e.key=='r155_ready_'+key)
   queue.append(('event',[('tag',tag),('id',str(e.id)),('hour','8760')]))
 text=text[:gs]+'globaldata = {\n'+b.serialise(g,1)+'\n}'+text[ge:]
 cs,ce,c=block('country','JAP');before_country=copy.deepcopy(c);reserve=int(b.get(c,'escorts',0));before=reserve;allocated=[]
 for r in b.getall(c,'convoy'):
  path=b.get(r,'path',[])
  if b.get(r,'supplies')!='yes' or len(path)<5:continue
  old=int(b.get(r,'escorts',0));target=min(12,max(4,math.ceil(int(b.get(r,'transports',0))/3)));add=min(reserve,max(0,target-old))
  if add:
   reserve-=add;r[:]=[(k,v) for k,v in r if k!='escorts']+[('escorts',str(old+add))];allocated.append(add)
 c[:]=[(k,v) for k,v in c if k!='escorts']+[('escorts',str(reserve))]
 text=text[:cs]+'country = {\n'+b.serialise(c,1)+'\n}'+text[ce:]
 text=re.sub(r'^name = "[^"]*"','name = "Japan R15.5 - Continue"',text,count=1)
 # New IDs are in existing registered modules; do not alter campaign diplomacy.
 warnings=[];b.parse(text,warnings);assert not warnings
 assert [(k,v) for k,v in before_country if k not in {'convoy','escorts'}]==[(k,v) for k,v in c if k not in {'convoy','escorts'}]
 for old,new in zip(b.getall(before_country,'convoy'),b.getall(c,'convoy')):assert [(k,v) for k,v in old if k!='escorts']==[(k,v) for k,v in new if k!='escorts']
 assert reserve+sum(allocated)==before
 dest=folder/'JAPAN_R15_5_CONTINUE.eug';assert not dest.exists()
 backup=b.HERE/'backups/R15_5';backup.mkdir(parents=True,exist_ok=True);shutil.copy2(source,backup/source.name)
 dest.write_bytes(text.replace('\n','\r\n').encode('latin1'))
 cfg=source.with_suffix('.eug.cfg')
 if cfg.exists():shutil.copy2(cfg,dest.with_suffix('.eug.cfg'))
 assert source.read_bytes()==raw
 report=dict(source=str(source),destination=str(dest),original_unchanged=True,escorts_assigned=sum(allocated),reserve_before=before,reserve_after=reserve,technical_timers_routed=routed,game_run=False)
 (b.HERE/'R15_5_SAVE_REPAIR.json').write_text(json.dumps(report,indent=2));print(report)
