"""Export every installed specialist model and terrain modifier; no game execution."""
import csv,json
import build as b
import unique_divisions as u
import unique_attachments as a
import r17_campaign

LABELS={'defensiveness':'Defensive vulnerability','toughness':'Offensive vulnerability',
        'airdefence':'Air vulnerability','seadefence':'Naval vulnerability',
        'surfacedefence':'Ground vulnerability'}

def export(stem_name='R17_2_UNIT_STATS'):
 u.CLASSES.update(r17_campaign.NEW_CLASSES)
 if b.VERSION.endswith(('R18','R19')):
  import r18_campaign
  u.CLASSES.update(r18_campaign.NEW_CLASSES)
 result=[]
 for attachment,registry in ((False,u.CLASSES),(True,a.ATTACHMENTS)):
  folder='brigades' if attachment else 'divisions'
  table=list(csv.reader(b.read(b.TARGET/'db/units'/('brigade_modifiers.csv' if attachment else 'modifiers.csv')).splitlines(),delimiter=';'))
  for unit,info in registry.items():
   root=b.parse(b.read(b.TARGET/'db/units'/folder/(unit+'.txt')))
   parents=b.getall(b.parse(b.read(b.TARGET/'db/units'/folder/(info['base']+'.txt'))),'model')
   rows=[]
   for index,node in enumerate(b.getall(root,'model')):
    parent=parents[min(index,len(parents)-1) if attachment else info['base_models'][index]]
    rows.append(dict(year=info['years'][index],model=index,fields=dict(node),ordinary_fields=dict(parent)))
   column=table[0].index(unit)
   terrain={r[0]:r[column] for r in table[1:] if r and len(r)>column and r[column] and not r[0].startswith('#')}
   result.append(dict(unit=unit,name=info['name'],base=info['base'],attachment=attachment,
                      techs=info['techpairs'],alternate_techs=info.get('alt_techpairs',{}),models=rows,terrain_modifiers=terrain,
                      attachments=list(info.get('compatible',b.getall(root,'allowed_brigades')))))
 assert sum(len(r['models']) for r in result)==(60 if b.VERSION.endswith(('R18','R19')) else 51)
 stem=b.HERE/stem_name
 stem.with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
 lines=['# '+b.VERSION+' installed specialist statistics','',
 'All specialist models, extracted from the installed unit files. Lower defensive, offensive, air, ground and naval vulnerability is better. Attachment values add to the host unit. These are base templates before national bonuses, research, doctrines, experience or current strength. Speed is a game statistic, not an arrival forecast. Supply and oil consumption depend on activity.','']
 for record in result:
  lines += ['## '+record['name']+' ('+record['unit']+')','',
            'Ordinary counterpart: '+record['base']+'. Research gates: '+', '.join(str(t)+' → model '+str(i) for t,i in record['techs'])+'.','']
  models=record['models'];keys=list(dict.fromkeys(k for m in models for k,v in m['fields'].items() if not isinstance(v,list)))
  for start in range(0,len(keys),8):
   group=keys[start:start+8]
   lines += ['| Year/model | '+' | '.join(LABELS.get(k,k) for k in group)+' |', '| --- | '+' | '.join('---' for _ in group)+' |']
   for m in models:lines.append('| '+str(m['year'])+'/'+str(m['model'])+' | '+' | '.join(str(m['fields'].get(k,'—')) for k in group)+' |')
   lines.append('')
  lines += ['### Terrain and weather modifiers','', '| Condition | Modifier |','| --- | --- |']
  lines += ['| '+k+' | '+str(v)+' |' for k,v in record['terrain_modifiers'].items()]
  lines += ['', 'Attachment compatibility: '+', '.join(record['attachments'])+'.','',
            'The JSON companion includes full equipment requirements and ordinary counterpart statistics for every model.','']
 stem.with_suffix('.md').write_text('\n'.join(lines),encoding='utf-8')
 return str(stem.with_suffix('.md'))

if __name__=='__main__':print(export())
