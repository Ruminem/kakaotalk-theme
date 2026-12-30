"""ImageGen 분리 PNG를 비율 유지해 iOS 테마 슬롯에 배치한다."""
from pathlib import Path
from PIL import Image, ImageOps

ART = Path(__file__).with_name('clover_art')
L = Image.Resampling.LANCZOS


def place(base, name, x, y, fraction):
    obj = Image.open(ART/(name+'.png'))
    w = round(base.width*fraction)
    obj = obj.resize((w, round(w*obj.height/obj.width)),L)
    base.paste(obj,(round(x*base.width-w/2),round(y*base.height-obj.height/2)),obj)

def background(spec, w, h):
    base = ImageOps.fit(Image.open(ART/'paper.png').convert('RGB'),(w,h),method=L)
    if spec == 'chat':
        place(base,'courier',.825,.211,.25)
        place(base,'mailbox',.105,.904,.30)
    elif spec == 'passcode':
        place(base,'courier',.50,.16,.265)
        place(base,'mailbox',.107,.95,.27)
    elif spec != 'list':
        raise ValueError(spec)
    return base

def profile(t,idx,px):
    im=Image.new('RGB',(px,px),t['surface'])
    place(im,['smile','laugh','wink'][idx%3],.5,.52,.94)
    return im

def icon(t,size=128):
    im=Image.new('RGB',(size,size),t['bg'])
    place(im,'courier',.5,.5,.88)
    return im
