"""Render an inspected label plan. Coordinates are half-open pixels."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def fit(row):
    x,y,r,b = row['box']
    w,h = r-x-4,b-y-4
    for size in range(row['px'], row['min']-1, -1):
        try:
            f = ImageFont.truetype(row['font'],size,index=row.get('index',0))
        except OSError as exc:
            raise ValueError(f"{row['id']} cannot load font {row['font']}") from exc
        if size==row['px']:
            def glyph(ch):
                mask=f.getmask(ch,mode='L')
                return mask.size,bytes(mask)
            missing=glyph('\U0010ffff')
            for ch in set(''.join(row['text'])):
                if not ch.isspace():
                    shape=glyph(ch)
                    require(shape!=missing and any(shape[1]),f"{row['id']} suspect glyph U+{ord(ch):04X}")
        lines = []
        for text,parts in zip(row['text'],row['parts'],strict=True):
            require(text and parts and all(parts) and ''.join(parts)==text, 'parts mismatch: '+row['id'])
            line = ''
            for part in parts:
                a,_,c,_ = f.getbbox((line+part).strip())
                if line and c-a>w:
                    lines.append(line.strip())
                    line = ''
                line += part
            lines.append(line.strip())
        bounds = [f.getbbox(t) for t in lines]
        gap = max(2,round(size*.23))
        height = sum(d-u for l,u,v,d in bounds)+gap*(len(lines)-1)
        if height>h or any(v-l>w or d<=u for l,u,v,d in bounds):
            continue
        top = y+(b-y-height)//2
        for t,(l,u,v,d) in zip(lines,bounds):
            left = {'left':x+2,'right':r-2-(v-l),'center':x+(r-x-v+l)//2}[row.get('align','center')]
            yield t,f,(left-l,top-u)
            top += d-u+gap
        return
    raise ValueError('no fit: '+row['id'])


def render(p):
    src = Image.open(p['source']).convert('RGBA')
    out = src.copy()
    used = Image.new('L',src.size)
    allowed = used.copy()
    locked = used.copy()
    if 'lock_mask' in p:
        locked=Image.open(p['lock_mask']).convert('L').point(lambda v:255 if v else 0)
        require(locked.size==src.size,'lock size')
    report = []
    def rect(q):
        x,y,r,b=q
        require(0<=x<r<=src.width and 0<=y<b<=src.height, str(q))
        return x,y,r-1,b-1
    for q in p.get('protect',[]):
        ImageDraw.Draw(used).rectangle(rect(q),255)
    for row in p['labels']:
        ident = row['id']
        require(not any(t['id']==ident for t in report),'duplicate '+ident)
        e = row['erase']
        region = Image.new('L',src.size)
        for q in (e,row['box']):
            ImageDraw.Draw(region).rectangle(rect(q),255)
        require(not ImageChops.multiply(used,region).getbbox(),'collision '+ident)
        used = ImageChops.lighter(used,region)
        mask = Image.new('L',src.size)
        ImageDraw.Draw(mask).rectangle(rect(e),255)
        if 'mask' in row:
            m = Image.open(row['mask']).convert('L')
            require(m.size==src.size,'mask size')
            mask = ImageChops.multiply(mask,m)
        if 'bg' in row:
            patch = Image.new('RGBA',src.size,row['bg'])
        else:
            patch = Image.open(p['clean']).convert('RGBA')
            require(patch.size==src.size,'clean size')
        mask=ImageChops.subtract(mask,locked)
        require(mask.getbbox(),'empty erase '+ident)
        out.paste(patch,(0,0),mask)
        layer = Image.new('RGBA',src.size)
        lines = list(fit(row))
        for text,font,pos in lines:
            ImageDraw.Draw(layer).text(pos,text,font=font,fill=row['ink'])
        alpha = layer.getchannel('A')
        boxmask = Image.new('L',src.size)
        ImageDraw.Draw(boxmask).rectangle(rect(row['box']),255)
        require(alpha.getbbox() and not ImageChops.subtract(alpha,boxmask).getbbox(),'overflow '+ident)
        require(not ImageChops.multiply(alpha,locked).getbbox(),'protected stroke '+ident)
        before=out.crop(row['box'])
        out.alpha_composite(layer)
        require(before.tobytes()!=out.crop(row['box']).tobytes(),'invisible text '+ident)
        allowed = ImageChops.lighter(allowed,ImageChops.lighter(mask,alpha))
        report.append(dict(id=ident,target=row['text'],lines=[t for t,_,_ in lines],px=font.size,ink_box=alpha.getbbox()))
    require(report,'empty plan')
    paths = [p['source'],p['output'],p['audit']]
    require(len(set(map(lambda t:Path(t).resolve(),paths)))==3,'distinct paths required')
    out.save(p['output'],format='PNG')
    diff = ImageChops.difference(Image.open(p['output']).convert('RGBA'),src)
    for band in diff.split():
        require(not ImageChops.multiply(band,allowed.point(lambda x: 0 if x else 255)).getbbox(),'outside change')
    Path(p['audit']).write_text(json.dumps(dict(labels=report,outside_changed=0),ensure_ascii=False,indent=2),encoding='utf8')


if __name__=='__main__':
    render(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')))
