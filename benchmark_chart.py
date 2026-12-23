"""Compare title placement strategies on a public OWID chart, same font and source."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops
from render import render
import json, sys, time

source,font,folder=sys.argv[1:]
root=Path(folder)
root.mkdir(exist_ok=True,parents=True)
im=Image.open(source).convert('RGB')
assert im.size==(850,600)
parts=['Carbon dioxide ','emissions ','per capita ','from fossil fuels ','and industry']
text=''.join(parts)
rows=[]
for bound in (410,480,550,620,680):
    box=[12,1,bound,53]
    erase=[12,14,410,51]
    for mode in ['fixed','shrink','semantic']:
        begin=time.perf_counter()
        out=root/f'{mode}{bound}.png'
        size=22
        if mode=='semantic':
            row=dict(id='title',text=[text],parts=[parts],box=box,erase=erase,font=font,px=size,min=10,ink='#303030',bg='white',align='left')
            log=out.with_suffix('.json')
            render(dict(source=source,labels=[row],output=out,audit=log,protect=[[0,54,850,600],[690,0,850,54]]))
            audit=json.loads(log.read_text())['labels'][0]
            size=audit['px']
            assert ' '.join(audit['lines'])==text
        else:
            while True:
                f=ImageFont.truetype(font,size)
                l,t,r,b=f.getbbox(text)
                if mode=='fixed' or r-l<=bound-16 or size==10: break
                size-=1
            trial=im.copy()
            trial.paste('white',erase)
            ImageDraw.Draw(trial).text((14-l,1+(52-b+t)//2-t),text,font=f,fill='#303030')
            trial.save(out)
        delta=ImageChops.difference(Image.open(out).convert('RGB'),im)
        delta.paste('black',box)
        spill=delta.getbbox() is not None
        rows.append(dict(right_edge=bound,mode=mode,px=size,spill=spill,ms=round((time.perf_counter()-begin)*1000,2)))
        print(bound,mode,size,spill)
(root/'chart-ab.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
