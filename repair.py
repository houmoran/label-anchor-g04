"""Local fallback for thin strokes, not a generative model."""
import sys
from PIL import Image


def restore(source, mask, radius=12):
    if mask.size!=source.size or mask.mode!='L':
        raise ValueError('need aligned L mask')
    image=source.convert('RGB')
    result=image.copy()
    if not mask.getbbox():
        raise ValueError('empty mask')
    left,top,right,bottom=mask.getbbox()
    for y in range(top,bottom):
        for x in range(left,right):
            if not mask.getpixel((x,y)):
                continue
            pairs=[]
            for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
                ends=[]
                for sign in [-1,1]:
                    for step in range(1,radius+1):
                        i,j=x+dx*step*sign,y+dy*step*sign
                        if not (0<=i<image.width and 0<=j<image.height):
                            break
                        if not mask.getpixel((i,j)):
                            ends.append((step,image.getpixel((i,j))))
                            break
                if len(ends)==2:
                    (a,u),(b,v)=ends
                    cost=sum(abs(p-q) for p,q in zip(u,v))+5*(a+b)
                    pairs.append((cost,tuple(round((p*b+q*a)/(a+b)) for p,q in zip(u,v))))
            if not pairs:
                raise ValueError('wide or edge mask; request reviewed clean plate')
            result.putpixel((x,y),min(pairs)[1])
    return result


if __name__=='__main__':
    restore(Image.open(sys.argv[1]),Image.open(sys.argv[2])).save(sys.argv[3])
