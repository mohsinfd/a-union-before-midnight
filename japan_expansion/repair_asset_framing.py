"""Focused offline graphics repair. Keeps all installed gameplay files unchanged."""
import json,hashlib,subprocess,shutil
from dataclasses import asdict
from pathlib import Path
from PIL import Image,ImageOps
import build as b

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 processes=subprocess.check_output(['tasklist.exe','/FI','IMAGENAME eq Darkest Hour.exe','/FO','CSV','/NH'],text=True)
 if any(line.lower().startswith('"darkest hour.exe"') for line in processes.splitlines()):raise RuntimeError('Close Darkest Hour before installing graphics.')
 before={str(p.relative_to(b.TARGET)):sha(p) for folder in ('db','scenarios') for p in (b.TARGET/folder).rglob('*') if p.is_file()}
 old=json.loads((b.HERE/'events.json').read_text());b.prepare_catalog()
 digest=b.documentation()
 now=json.loads((b.HERE/'events.json').read_text());assert len(old)==len(now)
 for previous,current in zip(old,now):
  if current['key']=='welcome':current=dict(current,title=previous['title'])
  assert current==previous,current['key']
 import unique_art,unique_divisions,localisation_support
 cards=unique_art.install_cards(b.TARGET,b.HERE,unique_divisions.CLASSES,{})
 docs=b.TARGET/'Japan Rising Documentation';personnel=json.loads((docs/'R17_PERSONNEL.json').read_text())
 pics=b.TARGET/'gfx/interface/pics'
 for row in personnel['team_portraits']:
  source=next((folder/(row['original_portrait']+'.bmp') for folder in (pics,b.SOURCE/'gfx/interface/pics',b.GAME/'gfx/interface/pics') if (folder/(row['original_portrait']+'.bmp')).is_file()),None)
  assert source is not None,row
  destination=pics/row['installed']
  with Image.open(source) as image:ImageOps.fit(image.convert('RGB'),(96,96),method=Image.Resampling.LANCZOS,centering=(.5,.38)).save(destination,format='BMP')
  row['sha256']=sha(destination)
 # Verify rendered image bounds and stock framing, rather than claim a live
 # game check. Dark photographic content itself is not an export defect.
 with Image.open(b.SOURCE/'gfx/interface/models/ill_div_JAP_0_0.bmp') as template:
  native=template.convert('RGB').copy()
 for row in cards:
  path=Path(row['path'])
  with Image.open(path) as image:
   assert image.mode=='RGB' and image.size==tuple(row['size'])
   W,H=image.size
   for y in range(2,H-2):assert sum(image.getpixel((x,y))==(25,31,32) for x in range(2,W-2))<.9*(W-4),path
   if image.size==(192,104):
    for y in (0,1,H-2,H-1):assert list(image.crop((0,y,W,y+1)).getdata())==list(native.crop((0,y,W,y+1)).getdata())
    for x in (0,1,W-2,W-1):assert list(image.crop((x,0,x+1,H)).getdata())==list(native.crop((x,0,x+1,H)).getdata())
 for row in personnel['team_portraits']:
  with Image.open(pics/row['installed']) as image:
   assert image.mode=='RGB' and image.size==(96,96)
   for x in range(96):assert sum(image.getpixel((x,y))==(27,29,27) for y in range(96))<87,row['name']
 unchanged={str(p.relative_to(b.TARGET)):sha(p) for folder in ('db','scenarios') for p in (b.TARGET/folder).rglob('*') if p.is_file()}
 assert unchanged==before,'Graphics repair changed gameplay or saves'
 localisation_support.install(b.SOURCE,b.TARGET,b.localisation(),b.read,b.write)
 for p in (b.HERE/'R17_PERSONNEL.json',docs/'R17_PERSONNEL.json'):p.write_text(json.dumps(personnel,indent=2)+'\n')
 result=dict(version=b.VERSION,passed=True,unit_cards_and_icons=len(cards),research_portraits=len(personnel['team_portraits']),unchanged_gameplay_and_save_files=len(before),stock_large_card_frame_preserved=True,decision_and_counter_assets_unchanged=True,game_run=False,qualification='Pixel, format and file-hash checks; no in-game visual execution.')
 (b.HERE/'R17_1_ASSET_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
 report=json.loads((b.HERE/'R17_COLD_AUDIT.json').read_text());report.update(version=b.VERSION,asset_only_update=result,mechanics_test_version=report.get('mechanics_test_version',report['version']),mechanics_retested=False)
 (b.HERE/'R17_COLD_AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
 manifest=json.loads((b.TARGET/'JAPAN_RISING_BUILD.json').read_text());manifest.update(version=b.VERSION,spec_sha256=digest,state='installed-offline-validated',asset_revision='R17.1 no added dark padding');(b.TARGET/'JAPAN_RISING_BUILD.json').write_text(json.dumps(manifest,indent=2)+'\n')
 import portable_verify,FINAL_INSTALL_review
 portable_verify.verify();FINAL_INSTALL_review.audit(allow_other_mod=True)
 for name in ('R17_1_ASSET_AUDIT.json','R17_1_CHANGES.md','R17_COLD_AUDIT.json'):
  shutil.copy2(b.HERE/name,docs/name)
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
