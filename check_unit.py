"""Compare an isolated line on a uniform background with rival readings."""
from PIL import Image,ImageChops,ImageDraw,ImageFont
import sys,json


def compare(image,rect,font,size,ink,bg,strings):
    area=Image.open(image).convert('RGB').crop(rect)
    f=ImageFont.truetype(font,size)
    result={}
    for t in strings:
        tile=Image.new('RGB',area.size,bg)
        l,u,r,b=f.getbbox(t)
        if r-l>tile.width or b-u>tile.height:
            raise ValueError('crop too small')
        ImageDraw.Draw(tile).text(((tile.width-r+l)//2-l,(tile.height-b+u)//2-u),t,font=f,fill=ink)
        delta=ImageChops.difference(area,tile)
        result[t]=sum(sum(i*n for i,n in enumerate(band.histogram())) for band in delta.split())
    return result


if __name__=='__main__':
    img,box,font,px,ink,bg,*texts=sys.argv[1:]
    print(json.dumps(compare(img,json.loads(box),font,int(px),ink,bg,texts),ensure_ascii=False))
