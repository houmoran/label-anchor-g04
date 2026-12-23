"""Quarter-turn axis editor. All plan coordinates are in the upright view."""
import json,sys,tempfile
from pathlib import Path
from PIL import Image,ImageChops
from render import render,require


def turn(im,n):
    for _ in range(n%4):
        im=im.transpose(Image.Transpose.ROTATE_90)
    return im


def axis(plan):
    n=plan['turn_ccw']
    require(n in (1,3),'specify quarter turns to make text upright')
    require(Path(plan['source']).resolve()!=Path(plan['output']).resolve(),'use distinct output')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        p=dict(plan,labels=[r.copy() for r in plan['labels']],output=d/'upright.png',audit=d/'audit.json')
        for i,obj in enumerate([p]+p['labels']):
            for key in ('source','clean','mask','lock_mask'):
                if key in obj:
                    path=d/f'{i}-{key}.png'
                    turn(Image.open(obj[key]),n).save(path)
                    obj[key]=path
        render(p)
        result=turn(Image.open(p['output']),-n)
        result.save(plan['output'],format='PNG')
        assert turn(Image.open(plan['output']),n).tobytes()==Image.open(p['output']).tobytes()
        audit=json.loads(p['audit'].read_text(encoding='utf8'))
        w,h=result.size
        for row in audit['labels']:
            x,y,r,b=row['ink_box']
            row['original_frame_box']=[w-b,x,w-y,r] if n==1 else [y,h-r,b,h-x]
        Path(plan['audit']).write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')


if __name__=='__main__':
    axis(json.loads(Path(sys.argv[1]).read_text(encoding='utf8')))
