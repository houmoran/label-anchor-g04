import sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from deliver import deliver


def matrix(root,fonts):
    root.mkdir(exist_ok=True,parents=True)
    records=[]
    for font in fonts:
        for scale in (1,2,3):
            im=Image.new('RGB',(320*scale,120*scale),'white')
            d=ImageDraw.Draw(im)
            d.text((20*scale,20*scale),'Presure',font=ImageFont.truetype(font,20*scale),fill='black')
            d.line((0,100*scale,310*scale,100*scale),fill='red',width=scale)
            im.save(root/'source.png')
            for variant,text in [('zh',['压力 (kPa)']),('en',['Pressure (kPa)']),('dual',['压力 (kPa)','Pressure (kPa)'])]:
                name=Path(font).stem+'_'+str(scale)+'_'+variant
                case=dict(case_id=name,targets={'p':text},output_contract={'required':['image','label_checks','evidence']})
                path=root/'case.json'
                path.write_text(json.dumps(case),encoding='utf8')
                row=dict(id='p',text=text,parts=[[t] for t in text],font=font,px=20*scale,min=16*scale,box=[0,0,300*scale,90*scale],erase=[0,0,155*scale,65*scale],bg='white',ink='black')
                plan=dict(source=str(root/'source.png'),labels=[row],protect=[[0,99*scale,320*scale,120*scale]])
                a=deliver(path,plan,root/name)
                b=deliver(path,plan,root/name)
                assert a==b and a['label_checks'][0]['lines']==text
                records.append([name,a['label_checks'][0]['px'],a['evidence']['sha256']])
    (root/'matrix.json').write_text(json.dumps(records,indent=1),encoding='utf8')
    print(len(records),'pairs passed')


if __name__=='__main__':
    matrix(Path(sys.argv[1]),sys.argv[2:])
