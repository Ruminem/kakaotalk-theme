"""토끼 소다 상점의 투명 PNG를 iOS 배경과 신축 말풍선으로 조합한다."""
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter

ART = Path(__file__).with_name('bunny_art')
L = Image.Resampling.LANCZOS


def place(base,name,x,y,width,light=False):
    obj=Image.open(ART/(name+'.png'))
    w=round(base.width*width)
    obj=obj.resize((w,round(w*obj.height/obj.width)),L)
    pos=(round(base.width*x-w/2),round(base.height*y-obj.height/2))
    if light:
        copy=Image.new('RGBA',base.size)
        copy.paste(obj,pos)
        glow=copy.filter(ImageFilter.GaussianBlur(w*.09))
        base.paste(glow,(0,0),glow.getchannel('A').point(lambda a:a*.39))
    base.paste(obj,pos,obj)

def background(t,spec,w,h,flat=False):
    base=ImageOps.fit(Image.open(ART/'wall.png').convert('RGB'),(w,h),method=L)
    if spec=='chat':
        place(base,'sign',.224,.346,.403,True)
        place(base,'cherry',.817,.626,.197,True)
    elif spec=='passcode':
        place(base,'sign',.5,.148,.30,True)
    elif spec!='list': raise ValueError(spec)
    return base

def profile(t,i,px):
    img=Image.new('RGB',(px,px),['#21403A','#43112A','#36232E'][i%3])
    name=['rabbit','cherry','soda'][i%3]
    place(img,name,.5,[.58,.50,.51][i%3],[.76,.78,.39][i%3])
    return img

def sheet(t,side,variant,scale):
    if side not in ('recv','send') or variant not in ('01','02') or scale not in (2,3):
        raise ValueError((side,variant,scale))
    src=Image.open(ART/(side+'.png'))
    h=52*scale
    im=src.resize((round(src.width*h/src.height),h),L)
    # Preserve curved ends, compress only the empty straight run into a stretch strip.
    cap=25*scale
    out=Image.new('RGBA',(h,h))
    out.paste(im.crop((0,0,cap,h)))
    out.paste(im.crop((cap,0,im.width-cap,h)).resize((h-2*cap,h),L),(cap,0))
    out.paste(im.crop((im.width-cap,0,im.width,h)),(h-cap,0))
    return out,dict(cap=25,ins=(15,21,15,21),outer=2,inner=2,top=2,bottom=2)
