"""Conservative repairs for confirmed inherited B&I validation errors."""
import re,json
REPORT={}
def install(target,read,write,source):
 p=target/'db/events/AI/AI_mobi.txt';s=read(p);s,count=re.subn(r'\bday\s*=\s*30\b','day = 29',s);write(p,s)
 p=target/'db/events/Generalplan_Ost.txt';s=read(p)
 s,n=re.subn(r'type\s*=\s*secederegion(\s+which\s*=\s*JAP\s+value\s*=\s*Zabaikalye)',r'type = secedearea\1',s);write(p,s)
 # Use an actual shipped Channel-protection profile for the missing reference.
 write(target/'ai/switch/ENG_Home_Defense.ai',read(source/'ai/switch/ENG_Naval_Channel_Protect.ai'))
 p=target/'db/units/divisions/destroyer.txt';s=read(p)
 if not re.search(r'(?m)^\s*allowed_brigades\s*=\s*naval_torpedoes_s\s*$',s):s='allowed_brigades = naval_torpedoes_s\n'+s
 write(p,s)
 REPORT.update(invalid_mobilisation_dates=count,soviet_partition_region_references=n,missing_ai_profile_repaired=True,starting_destroyer_attachment_repaired=True)
 (target/'Japan Rising Documentation').mkdir(exist_ok=True)
 write(target/'Japan Rising Documentation/R16_FOUNDATION_REPAIRS.json',json.dumps(REPORT,indent=2))
 return REPORT
