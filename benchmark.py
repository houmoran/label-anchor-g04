"""Paired ablation on public texture with known background and synthetic labels."""
import sys, json, hashlib
from pathlib import Path
import PIL
from PIL import Image,ImageDraw,ImageFont,ImageChops
from render import render


def run(photo,font,dest):
    root=Path(dest)
    root.mkdir(parents=True,exist_ok=True)
    clean=Image.open(photo).convert('RGB')
    clean.save(root/'clean.png')
    src=clean.copy()
    pen=ImageDraw.Draw(src)
    f=ImageFont.truetype(font,22)
    pen.text((45,85),'Lunar suface',font=f,fill='white')
    src.save(root/'typo.png')
    mask=ImageChops.difference(src,clean).convert('L').point(lambda x:255 if x else 0)
    mask.save(root/'mask.png')
    e=[35,80,215,122]
    assert mask.crop(e).histogram()[255]==mask.histogram()[255]
    text=['月球表面纹理','Lunar surface texture detail']
    base=dict(id='L',box=[30,140,245,245],erase=e,text=text,font=font,px=24,min=10,ink='black')
    report=dict(pillow=PIL.__version__,font=f.getname(),input_sha256=hashlib.sha256(Path(photo).read_bytes()).hexdigest(),runs=[])
    for mode in ['flat','masked']:
        for wrap in [False,True]:
            tag=mode+('_semantic' if wrap else '_shrink')
            row=dict(base,parts=[[text[0]],['Lunar ','surface ','texture detail']] if wrap else [[t] for t in text])
            if mode=='flat':
                row['bg']=clean.getpixel((35,80))
            else:
                row['mask']=str(root/'mask.png')
            output=root/(tag+'.png')
            audit=root/(tag+'.json')
            render(dict(source=root/'typo.png',clean=root/'clean.png',output=output,audit=audit,labels=[row]))
            diff=ImageChops.difference(Image.open(output).convert('RGB').crop(e),clean.crop(e))
            errors=sum(pixel!=(0,0,0) for pixel in diff.getdata())
            rec=json.loads(audit.read_text(encoding='utf8'))
            report['runs'].append(dict(mode=tag,texture_error_pixels=errors,**rec))
    a,b,c,d=report['runs']
    assert a['texture_error_pixels']>c['texture_error_pixels']==d['texture_error_pixels']==0
    assert d['labels'][0]['px']>c['labels'][0]['px']
    (root/'benchmark.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print([(r['mode'],r['texture_error_pixels'],r['labels'][0]['px']) for r in report['runs']])


if __name__=='__main__':
    run(*sys.argv[1:])
