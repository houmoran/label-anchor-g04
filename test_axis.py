from axis import axis,turn,Image,ImageChops,sys,Path,json
from PIL import ImageDraw,ImageFont

font,folder=sys.argv[1:]
root=Path(folder)
root.mkdir(exist_ok=True,parents=True)
im=Image.new('RGB',(480,260),'white')
pen=ImageDraw.Draw(im)
pen.text((170,20),'Presure',font=ImageFont.truetype(font,30),fill='black')
pen.line([(5,85),(470,85),(470,245)],fill='black',width=3)
pen.line([(8,130),(350,180),(465,230)],fill='blue',width=4)
for n in (1,3):
    path=root/f'in{n}.png'
    turn(im,-n).save(path)
    row=dict(id='y',font=font,box=[30,5,450,78],erase=[155,9,340,70],text=['Pressure (kPa)'],parts=[['Pressure ','(kPa)']],bg='white',ink='black',px=30,min=24)
    out=root/f'out{n}.png'
    audit=root/f'axis{n}.json'
    axis(dict(source=path,output=out,audit=audit,turn_ccw=n,protect=[[0,80,480,260]],labels=[row]))
    result=Image.open(out).convert('RGB')
    delta=ImageChops.difference(result,Image.open(path))
    x,y,r,b=json.loads(audit.read_text(encoding='utf8'))['labels'][0]['original_frame_box']
    assert result.crop((x,y,r,b)).getextrema()[0][0]==0
    assert turn(delta,n).crop((0,80,480,260)).getbbox() is None
    turn(result,n).crop((0,0,480,80)).save(root/f'crop{n}.png')
    print(n,delta.getbbox())
