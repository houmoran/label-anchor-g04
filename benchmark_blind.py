import sys,time,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
from repair import restore


def trial(photo,font,out):
    out=Path(out)
    out.mkdir(exist_ok=True,parents=True)
    ref=Image.open(photo).convert('RGB')
    records=[]
    for i,(x,y) in enumerate([(30,80),(175,245),(300,390)]):
        m=Image.new('L',ref.size)
        ImageDraw.Draw(m).text((x,y),'Lunar suface',font=ImageFont.truetype(font,22),fill=255)
        corrupt=ref.copy()
        corrupt.paste('white',(0,0,*ref.size),m)
        mask=m.point(lambda p:255 if p else 0)
        mask.save(out/f'mask{i}.png')
        corrupt.save(out/f'input{i}.png')
        for method in ['sample','directional']:
            start=time.perf_counter()
            if method=='sample':
                image=corrupt.copy()
                image.paste(corrupt.getpixel((x,y)),(0,0,*ref.size),mask)
            else:
                image=restore(corrupt,mask)
            elapsed=time.perf_counter()-start
            image.save(out/f'{method}{i}.png')
            diff=ImageChops.difference(image,ref)
            diff.paste('black',(0,0,*ref.size),ImageChops.invert(mask))
            outside=ImageChops.difference(image,corrupt)
            outside.paste('black',(0,0,*ref.size),mask)
            assert outside.getbbox() is None
            records.append(dict(position=[x,y],method=method,ms=round(elapsed*1000,2),pixels=mask.histogram()[255],mae=round(ImageStat.Stat(diff,mask).mean[0],3)))
    print([r['mae'] for r in records])
    (out/'blind.json').write_text(json.dumps(records,indent=2),encoding='utf8')


if __name__=='__main__':
    trial(*sys.argv[1:])
