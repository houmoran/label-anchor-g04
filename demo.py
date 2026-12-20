"""Run in a fresh working directory: python demo.py FONT_PATH."""
import sys,json
from PIL import Image,ImageDraw,ImageFont
from render import render
font=sys.argv[1]
im=Image.new('RGB',(420,170),'white')
d=ImageDraw.Draw(im)
d.line([(30,135),(130,106),(220,122),(390,92)],'#148279',4)
d.text((125,30),'Concentraton',font=ImageFont.truetype(font,22),fill='black')
im.save('source.png')
row=dict(id='A',font=font,px=22,min=16,ink='#173659',bg='white',erase=[115,20,310,70],box=[40,4,380,88],text=['颗粒浓度','Particle concentration (5 μM)'],parts=[['颗粒浓度'],['Particle ','concentration ','(5 μM)']])
p=dict(source='source.png',output='new.png',audit='audit.json',protect=[[0,90,420,170]],labels=[row])
open('plan.json','w',encoding='utf8').write(json.dumps(p,ensure_ascii=False,indent=2))
render(p)
for change,reason in [({'box':[0,0,400,100]},'collision'),({'box':[0,0,15,15]},'no fit'),({'parts':[['颗粒'],['Particle']]},'parts mismatch')]:
    try:
        render(dict(p,labels=[dict(row,**change)]))
    except ValueError as e:
        assert reason in str(e),e
        print(e)
    else:
        raise AssertionError(reason)
