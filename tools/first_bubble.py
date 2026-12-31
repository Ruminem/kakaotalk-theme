"""Build iOS 0.39.7 from the ten immutable v0.39.5 packages, offline."""
import argparse, hashlib, io, json, struct, zlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# Receive, Send. Preserve 02 and all CSS, including Clover's selected-state mapping.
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

def build(row, base, out, *, images=None):
    slug = row['slug']
    filename = slug+'.ktheme'
    data = (base/filename).read_bytes()
    if sha(data) != row['sha256']:
        raise ValueError('v0.39.5 hash mismatch: '+slug)
    # The pinned packages are single-disk ZIP32 without descriptors or comments.
    # Copy local records verbatim except the four first-bubble payloads.
    replacements = {'Images/chatroomBubble%s01@%dx.png' % (side, scale): color
                    for side,color in zip(('Receive','Send'),COLORS[slug])
                    for scale in (2,3)}
    if images is not None:
        replacements = dict(images)
    payload, directory = bytearray(), bytearray()
    with ZipFile(io.BytesIO(data)) as z:
        if z.comment or data[-22:-18]!=b'PK\x05\x06' or row['id'].encode() not in z.read(CSS):
            raise ValueError(slug+' metadata')
        pos = z.start_dir
        for item in z.infolist():
            start = item.header_offset
            if item.flag_bits or data[start:start+4]!=b'PK\x03\x04' or data[pos:pos+4]!=b'PK\x01\x02':
                raise ValueError('unsupported ZIP header')
            header_end = start+30+sum(struct.unpack_from('<HH',data,start+26))
            next_pos = pos+46+sum(struct.unpack_from('<HHH',data,pos+28))
            local = bytearray(data[start:header_end])
            central = bytearray(data[pos:next_pos])
            pos = next_pos
            struct.pack_into('<I',central,42,len(payload))
            raw = data[header_end:header_end+item.compress_size]
            if item.filename in replacements:
                if item.compress_type!=ZIP_DEFLATED:
                    raise ValueError('expected deflated PNG')
                image = replacements.pop(item.filename) if images is not None else tinted(z.read(item),replacements.pop(item.filename),row['category']=='네온')
                encoder = zlib.compressobj(wbits=-15)
                raw = encoder.compress(image)+encoder.flush()
                fields = (zlib.crc32(image),len(raw),len(image))
                struct.pack_into('<III',local,14,*fields)
                struct.pack_into('<III',central,16,*fields)
            payload.extend(local)
            payload.extend(raw)
            directory.extend(central)
        if replacements or pos!=len(data)-22:
            raise ValueError('unexpected ZIP layout')
    end = bytearray(data[-22:])
    struct.pack_into('<I',end,16,len(payload))
    result = bytes(payload+directory+end)
    with ZipFile(io.BytesIO(result)) as check:
        if check.testzip() is not None:
            raise ValueError('CRC mismatch')
    with (out/filename).open('xb') as f:
        f.write(result)
    return dict(row,sha256=sha(result),bytes=len(result))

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
