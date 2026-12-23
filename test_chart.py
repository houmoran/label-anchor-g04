"""Local translation exercise on the OWID per-capita CO2 chart."""
import sys,json,time,hashlib
from pathlib import Path
from PIL import Image,ImageChops
from deliver import deliver

source,font,dest=sys.argv[1:]
root=Path(dest)
root.mkdir(exist_ok=True,parents=True)
original=Image.open(source).convert('RGBA')
assert original.size==(850,600)
case=dict(case_id='owid-title-zh',targets={'title':['人均二氧化碳排放量']},output_contract={'required_fields':['image','label_checks','evidence','sources','rendering']})
path=root/'case.json'
path.write_text(json.dumps(case,ensure_ascii=False),encoding='utf8')
box=[12,14,410,51]
row=dict(id='title',text=['人均二氧化碳排放量'],parts=[['人均','二氧化碳','排放量']],font=font,px=26,min=22,align='left',box=box,erase=box,ink='#303030',bg='white')
start=time.perf_counter()
res=deliver(path,dict(source=source,labels=[row],protect=[[0,52,850,600],[690,0,850,52]]),root)
after=Image.open(root/'figure.png').convert('RGBA')
diff=ImageChops.difference(original,after)
diff.paste((0,0,0,0),box)
assert all(not band.getbbox() for band in diff.split())
after.crop(box).resize((1194,111)).save(root/'title.png')
print(round(1000*(time.perf_counter()-start),2),hashlib.sha256(Path(source).read_bytes()).hexdigest())
