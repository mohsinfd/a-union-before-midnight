import json,re,shutil,hashlib
import build as b
from repair_completion_save import block_end

def run():
 folder=b.TARGET/'scenarios/save games';source=folder/'autosave.eug';raw=source.read_bytes();text=raw.decode('latin1').replace('\r\n','\n');original=text
 m=re.search(r'(?m)^eyr = \{',text);eyr=b.get(b.parse(text[m.start():block_end(text,m.start())]),'eyr');history=b.getall(b.get(eyr,'history'),'name')
 paid=sum('We went with Send the shipment in Sustain '+name+' in the war.' in h for name in ('Germany','Italy') for h in history)
 assert paid>=0
 m=next(m for m in re.finditer(r'(?m)^country = \{',text) if re.search(r'\btag = JAP\b',text[m.start():m.start()+500]));end=block_end(text,m.start());c=b.get(b.parse(text[m.start():end]),'country')
 gm0=re.search(r'(?m)^globaldata = \{',text);g0=b.get(b.parse(text[gm0.start():block_end(text,gm0.start())]),'globaldata');already=dict(b.get(g0,'flags')).get('JX_R156_AID_CREDIT')=='1'
 credits={'oil':0 if already else paid*6000,'supplies':0 if already else paid*4000,'money':0 if already else paid*75}
 for key,value in credits.items():
  old=float(b.get(c,key));c[:]=[(k,str(old+value) if k==key else v) for k,v in c]
 text=text[:m.start()]+'country = {\n'+b.serialise(c,1)+'\n}'+text[end:]
 gm=re.search(r'(?m)^globaldata = \{',text);ge=block_end(text,gm.start());g=b.get(b.parse(text[gm.start():ge]),'globaldata')
 flags=b.get(g,'flags')
 if not already:flags.append(('JX_R156_AID_CREDIT','1'))
 reserve=next(e for e in b.EVENTS if e.key=='r156_war_reserve');queue=b.get(g,'queued_events');
 if dict(flags).get('JX_R156_RESERVE')!='1' and not any(b.get(n,'id')==str(reserve.id) for _,n in queue):queue.append(('event',[('tag','JAP'),('id',str(reserve.id)),('hour','1')]))
 text=text[:gm.start()]+'globaldata = {\n'+b.serialise(g,1)+'\n}'+text[ge:]
 text=re.sub(r'^name = "[^"]*"','name = "Japan R15.7 - Autosave Continue"',text,count=1)
 warnings=[];b.parse(text,warnings);assert not warnings
 # Prove world state preservation apart from the explicit resource credit,
 # migration marker and one support timer. No province, army or peace edit.
 def sections(t,label):return [b.get(b.parse(t[m.start():block_end(t,m.start())]),label) for m in re.finditer(r'(?m)^'+label+r' = \{',t)]
 before=sections(original,'country');after=sections(text,'country');assert len(before)==len(after)
 for a,z in zip(before,after):
  if b.get(a,'tag')=='JAP':assert [(k,v) for k,v in a if k not in credits]==[(k,v) for k,v in z if k not in credits]
  else:assert a==z
 assert sections(original,'province')==sections(text,'province')
 og=sections(original,'globaldata')[0];assert [(k,v) for k,v in og if k not in {'flags','queued_events'}]==[(k,v) for k,v in g if k not in {'flags','queued_events'}]
 dest=folder/'JAPAN_R15_7_AUTOSAVE_CONTINUE.eug';assert not dest.exists()
 backup=b.HERE/'backups/R15_7_AUTOSAVE';backup.mkdir(parents=True,exist_ok=True);shutil.copy2(source,backup/source.name)
 dest.write_bytes(text.replace('\n','\r\n').encode('latin1'));cfg=source.with_suffix('.eug.cfg')
 if cfg.exists():shutil.copy2(cfg,dest.with_suffix('.eug.cfg'))
 assert source.read_bytes()==raw
 report=dict(source=str(source),destination=str(dest),source_sha256=hashlib.sha256(raw).hexdigest(),original_unchanged=True,aid_shipments=paid,price_credit=credits,reserve_delivery_hours=1,world_units_and_wars_preserved=True,game_run=False)
 (b.HERE/'R15_7_SAVE_REPAIR.json').write_text(json.dumps(report,indent=2));print(report)
