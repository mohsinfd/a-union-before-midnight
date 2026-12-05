"""Small all-country template corrections inside Japan Rising; never edit the donor."""
import json
CHANGES={}
def patch(unit,models,get,set_value):
 if unit=='transport_plane':
  for i,m in enumerate(models):
   set_value(m,'cost',str(round(float(get(m,'cost'))*.75,3)))
   set_value(m,'buildtime','180')
   set_value(m,'range',str((400,600,800,1000,1200,1500)[i]))
 elif unit=='naval_bomber':
  # Early jet equipment keeps a real range disadvantage and a higher price,
  # but must not lose the entire previous model's principal striking power.
  set_value(models[5],'navalattack','7')
  set_value(models[5],'range','1750')

def install(target,read,write,parse,serialise):
 from build import get,getall,set_value,SOURCE
 for unit in ('transport_plane','naval_bomber'):
  path=target/'db/units/divisions'/(unit+'.txt');root=parse(read(path))
  # Always derive template deltas from the donor, never from a previously
  # retuned destination. A reinstall must not compound the transport discount.
  models=getall(parse(read(SOURCE/'db/units/divisions'/(unit+'.txt'))),'model')
  before=[dict(m) for m in models];patch(unit,models,get,set_value)
  CHANGES[unit]=[dict(model=i,before=old,after=dict(new)) for i,(old,new) in enumerate(zip(before,models)) if old!=dict(new)]
  root[:]=[(k,v) for k,v in root if k!='model']+[('model',m) for m in models]
  write(path,serialise(root)+'\n')
 return CHANGES
