"""Integration fixture, never used to generate real submissions."""
import sys,tempfile,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from deliver import deliver,read


def run(case_path,out,font):
    with tempfile.TemporaryDirectory() as temp:
        d=Path(temp)
        src=Image.new('RGB',(540,180),'white')
        pen=ImageDraw.Draw(src)
        f=ImageFont.truetype(font,22)
        pen.text((40,32),'Concentraton',font=f,fill='black')
        pen.text((315,32),'Temperture',font=f,fill='black')
        pen.line([(0,170),(215,106),(360,138),(525,117)],'#136368',4)
        pen.line((20,15,20,156),'#173659',2)
        src.save(d/'original.png')
        lock=Image.new('L',src.size)
        ImageDraw.Draw(lock).rectangle((20,15,21,156),fill=255)
        lock.save(d/'lock.png')
        a=dict(id='A',box=[10,3,250,94],erase=[14,25,228,68],text=['颗粒浓度','Particle concentration (5 μM)'],parts=[['颗粒浓度'],['Particle ','concentration ','(5 μM)']],font=font,px=22,min=16,bg='white',ink='#173659')
        b=dict(a,id='B',box=[275,3,535,94],erase=[300,20,500,70],text=['温度','Temperature (°C)'],parts=[['温度'],['Temperature ','(°C)']])
        blocked=a['box']
        a['box']=[29,3,269,94]
        p=dict(labels=[a,b],source=str(d/'original.png'),lock_mask=str(d/'lock.png'),protect=[[0,100,540,180]])
        deliver(case_path,p,out)
        im=Image.open(Path(out)/'figure.png').convert('RGB')
        for q in [(0,100,540,180),(20,15,22,157)]:
            assert im.crop(q).tobytes()==src.crop(q).tobytes()
        report=read(Path(out)/'labels.json')
        assert report['labels'][0]['lines'][-1]=='(5 μM)'
        for lang in [0,1]:
            rows=[dict(r,text=[r['text'][lang]],parts=[r['parts'][lang]]) for r in (a,b)]
            case=dict(read(case_path),targets={r['id']:r['text'] for r in rows},output_contract={'required':['artifact']})
            path=d/'mono.json'
            path.write_text(json.dumps(case),encoding='utf8')
            single=deliver(path,dict(p,labels=rows,aliases={'artifact':'image'}),d/'single')
            assert single=={'case_id':case['case_id'],'artifact':'figure.png'}
        for change,reason in [({'font':str(d/'missing.ttf')},'A cannot load font'),({'text':['颗粒浓度','Particle concentration (5 µM)']},'mismatch'),({'box':blocked},'protected stroke'),({'ink':'white'},'invisible text')]:
            try:
                deliver(case_path,dict(p,labels=[dict(a,**change),b]),d/'reject')
            except ValueError as e:
                assert reason in str(e),e
            else:
                raise AssertionError(reason)
        print('22px unwrapped width:',f.getbbox(a['text'][1])[2], 'available: 236; fitted:',report['labels'][0]['px'])


if __name__=='__main__':
    run(*sys.argv[1:])
