"""Rebuild the five neon iOS packages, copying the five regular files verbatim."""
import argparse, io, json, struct
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
from first_bubble import ROOT, build, sha
BASE = json.loads((ROOT/'tools/catalog-0397.json').read_text(encoding='utf8'))
NEON = {'star-arcade','penguin-gelato','jelly-aquarium','cloud-station','bunny-soda'}
NAMES = {f'Images/chatroomBubble{s}0{v}@{k}x.png':k for s in ('Send','Receive') for v in (1,2) for k in (2,3)}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def images(slug):
    folder = ROOT/'tools/neon398'/slug
    require(slug in NEON and {f.name for f in folder.iterdir()}=={Path(n).name for n in NAMES},'resource set')
    data={}
    for n,k in NAMES.items():
        data[n]=(folder/Path(n).name).read_bytes()
        with Image.open(io.BytesIO(data[n])) as im:
            require(im.format=='PNG' and im.mode=='RGBA' and im.size==(52*k,52*k),'invalid PNG')
            im.verify()
    return data

def records(data):
    with ZipFile(io.BytesIO(data)) as z:
        require(z.testzip() is None and len(set(z.namelist()))==len(z.namelist()),'bad zip')
        pos=z.start_dir
        for i in z.infolist():
            start=i.header_offset
            h=start+30+sum(struct.unpack_from('<HH',data,start+26))
            end=pos+46+sum(struct.unpack_from('<HHH',data,pos+28))
            yield i.filename,data[start:h],data[h:h+i.compress_size],data[pos:end],z.read(i)
            pos=end
        require(pos==len(data)-22,'unexpected ZIP trailer')

def verify(old,new,expected):
    require(old[-22:-6]+old[-2:]==new[-22:-6]+new[-2:],'ZIP end')
    changed=set()
    for a,b in zip(records(old),records(new),strict=True):
        name,h,raw,c,content=a
        n,j,packed,d,actual=b
        require(name==n and c[:16]+c[28:42]+c[46:]==d[:16]+d[28:42]+d[46:],'directory metadata')
        require(h[:14]+h[26:]==j[:14]+j[26:],'local metadata')
        if name in expected:
            require(actual==expected[name] and content!=actual,'wrong replacement')
            require(Image.open(io.BytesIO(content)).size==Image.open(io.BytesIO(actual)).size,'dimensions')
            changed.add(name)
        else:
            require(h==j and raw==packed and c[16:28]==d[16:28] and actual==content,'modified '+name)
    require(changed==set(expected),'missing PNG')

def make(base,out):
    require(len(BASE)==10 and {r['slug'] for r in BASE if r['category']=='네온'}==NEON,'catalog')
    out.mkdir(exist_ok=False)
    result=[]
    for row in BASE:
        slug=row['slug']
        require(row['file']==slug+'.ktheme' and Path(slug).name==slug,'name')
        old=(base/row['file']).read_bytes()
        require(sha(old)==row['sha256'] and len(old)==row['bytes'],'source checksum')
        f=out/row['file']
        if slug in NEON:
            expected=images(slug)
            item=build(row,base,out,images=expected)
            verify(old,f.read_bytes(),expected)
            if slug=='star-arcade':
                item['description']='픽셀 별과 라임빛 네온 밑줄'
        else:
            with f.open('xb') as stream:stream.write(old)
            require(f.read_bytes()==old,'normal mismatch')
            item=row
        result.append(item)
    return result

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('base',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    print(json.dumps(make(args.base,args.out),ensure_ascii=False,indent=2))
