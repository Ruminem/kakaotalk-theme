"""Build iOS 0.39.6 from the ten immutable v0.39.5 packages, offline."""
import argparse, hashlib, io, json, re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# Receive, Send. The 02 and selected-group images retain their original bytes.
COLORS = {
    'cat-stationery': ('ABDFCE', 'DCC2F1'),
    'star-embroidery': ('383568', 'FFF9DF'),
    'snow-train': ('B2DBEE', '09203E'),
    'peach-jelly': ('C6E9B5', 'D8C3EF'),
    'clover-post': ('BADFBE', 'FFDC87'),
    'penguin-gelato': ('005472', '881545'),
    'jelly-aquarium': ('005458', '631B84'),
    'star-arcade': ('285903', '9B094A'),
    'cloud-station': ('801940', '0C4688'),
    'bunny-soda': ('00503C', '850D27'),
}
CSS = 'KakaoTalkTheme.css'
def sha(data):
    return hashlib.sha256(data).hexdigest()

def tinted(data, hexcolor, neon):
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    mid = im.getpixel((im.width//2, im.height//2))
    target = bytes.fromhex(hexcolor)
    pixels = []
    for px in (im.get_flattened_data() if hasattr(im,'get_flattened_data') else im.getdata()):
        # Keep bright neon contours and highlights. Preserve paper texture.
        mask = (115-max(px[:3]))/50 if neon else (min(px[:3])-80)/55
        if not neon and min(mid[:3]) < 100:
            mask = (max(mid[:3])+65-max(px[:3]))/42
        weight = max(0, min(1, mask))
        pixels.append(tuple(round(max(0,min(255,c+weight*(a-m))))
                            for c,a,m in zip(px,target,mid))+(px[3],))
    if hexcolor in ('383568','FFF9DF'):
        # Preserve stitched borders while limiting texture extremes under type.
        k = im.width // 40
        for y in range(4*k,36*k):
            for x in range(8*k,32*k):
                idx = y*im.width+x
                px = pixels[idx]
                floor = (255,254,252)
                rgb = tuple(max(c,a) for c,a in zip(px,floor)) if hexcolor=='FFF9DF' else tuple(min(c,a) for c,a in zip(px,(98,72,124)))
                blend = min(1, (min(x,im.width-1-x)/k-8)/5, (min(y,im.height-1-y)/k-4)/4)
                pixels[idx] = tuple(round(a*blend+b*(1-blend)) for a,b in zip(rgb,px))+(px[3],)
    im.putdata(pixels)
    buf = io.BytesIO()
    im.save(buf, 'PNG')
    return buf.getvalue()

def build(row, base, out):
    slug = row['slug']
    filename = slug+'.ktheme'
    data = (base/filename).read_bytes()
    if sha(data) != row['sha256']:
        raise ValueError('v0.39.5 hash mismatch: '+slug)
    with ZipFile(io.BytesIO(data)) as z:
        src = {n:z.read(n) for n in z.namelist()}
    css, count = re.subn(rb"theme-version: '0\.39\.[23]'", b"theme-version: '0.39.6'", src[CSS])
    if count != 1 or row['id'].encode() not in css:
        raise ValueError(slug+' metadata')
    dest = dict(src)
    for side, color in zip(('Receive','Send'), COLORS[slug]):
        old = 'chatroomBubble'+side+'01'
        new = old
        if slug == 'clover-post':
            # Group-selected also uses 01. Leave that reference unchanged.
            new = old+'Accent'
            key = ("-ios-background-image: '"+old+".png'").encode()
            if css.count(key) != 1:
                raise ValueError(slug+' CSS')
            css = css.replace(key,key.replace(old.encode(),new.encode()))
        for scale in (2,3):
            suffix = '@%dx.png'%scale
            dest['Images/'+new+suffix] = tinted(src['Images/'+old+suffix],color,row['category']=='네온')
    dest[CSS] = css
    file = out/filename
    with ZipFile(file,'x') as z:
        for n, value in dest.items():
            info = ZipInfo(n)
            info.create_system = 3
            z.writestr(info,value,compress_type=ZIP_DEFLATED)
    return dict(row,sha256=sha(file.read_bytes()),bytes=file.stat().st_size,
                png=sum(n.endswith('.png') for n in dest))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('base',type=Path)
    ap.add_argument('out',type=Path)
    args = ap.parse_args()
    rows = json.loads((ROOT/'tools/catalog-0395.json').read_text(encoding='utf8'))
    if len(rows)!=10 or {r['slug'] for r in rows}!=set(COLORS):
        raise ValueError('source catalog')
    args.out.mkdir(exist_ok=False)
    result = [build(row,args.base,args.out) for row in rows]
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
