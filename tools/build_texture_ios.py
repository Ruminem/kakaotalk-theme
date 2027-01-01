"""Build the nine approved texture themes from the matching asset folders."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import html
import io
import json
import re
import zipfile
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[1]
ROWS = [
    ("ceramic", "A1", "morning-milk", "아침 우유 도자기"),
    ("ceramic", "A2", "peach-teacup", "복숭아 찻잔"),
    ("ceramic", "A3", "night-kiln", "밤하늘 유약 공방"),
    ("bakery", "B1", "cookie-shop", "사르르 쿠키 상점"),
    ("bakery", "B2", "strawberry-cake", "딸기 생크림 케이크"),
    ("bakery", "B3", "cloud-marshmallow", "구름 마시멜로"),
    ("paper", "C1", "paper-airmail", "종이비행기 우체국"),
    ("paper", "C2", "pressed-flower-garden", "압화 토끼 정원"),
    ("paper", "C3", "paper-starpieces", "색종이 별 조각"),
]
GROUPS = {"ceramic": "도자기", "bakery": "베이커리", "paper": "종이 공예"}
BASE_SHA = "7d8096c0f97abef3091c8d2498993cad7cde9cb3abcdb5de0629d4233c582412"
BUBBLES = ["receive01", "receive02", "send01", "send02"]

def digest(data):
    return hashlib.sha256(data).hexdigest()

def png(image):
    stream = io.BytesIO()
    image.save(stream, format="PNG", optimize=True)
    return stream.getvalue()

def open_png(data):
    with Image.open(io.BytesIO(data)) as image:
        return image.copy()

def color(image):
    image = image.convert("RGBA")
    w, h = image.size
    middle = image.crop((w*3//8, h*3//8, w*5//8, h*5//8))
    rgb = ImageStat.Stat(middle, middle.getchannel("A")).mean[:3]
    return tuple(round(v) for v in rgb)

def hex_color(rgb):
    return "#%02x%02x%02x" % rgb

def mix(a, b, amount):
    return tuple(round(x*(1-amount) + y*amount) for x, y in zip(a, b))

def css_for(base, slug, title, tones):
    base = re.sub(r"^/\*.*?\*/", "/* Approved texture theme */", base, count=1, flags=re.S)
    base = re.sub(r"(-kakaotalk-theme-name: ')[^']+", lambda m:m[1]+title, base)
    base = re.sub(r"(-kakaotalk-theme-id: ')[^']+", lambda m:m[1]+"com.kakao.talk.theme."+slug.replace("-","_"), base)
    base = re.sub(r"(-kakaotalk-theme-version: ')[^']+", lambda m:m[1]+"0.40.1", base)
    table = dict(zip(("#fffdfd","#f9fbfc","#bee6fe","#15243b","#40536a","#202838","#39c1ed","#e9eff4","#d7e2eb","#297a9d","#3c95b9","#2b6d89"),map(hex_color,tones)))
    base = re.sub(r"#[a-fA-F0-9]{6}\b",lambda m:table.get(m[0].lower(),m[0]),base)
    # The documented input style accepts colors. Its material image supplies the palette.
    return base.replace("22px 22px", "24px 12px").replace("-ios-normal-background-alpha: 1.00","-ios-normal-background-alpha: 0.86")

def stretch(image, size):
    # A 24pt horizontal cap preserves each end motif at both densities.
    sw, sh = image.size
    dw, dh = size
    source_x, source_y = (0,72,sw-72,sw),(0,36,sh-36,sh)
    dest_x, dest_y = (0,36,dw-36,dw),(0,18,dh-18,dh)
    stretched = Image.new("RGBA",size)
    for x in range(3):
        for y in range(3):
            tile=image.crop((source_x[x],source_y[y],source_x[x+1],source_y[y+1]))
            stretched.paste(tile.resize((dest_x[x+1]-dest_x[x],dest_y[y+1]-dest_y[y]),Image.Resampling.BILINEAR),(dest_x[x],dest_y[y]))
    return stretched

def preview(package, tones, panel, path, long=False):
    surface, bar, _, ink, muted, bubble_text, accent = tones[:7]
    keyed = {"chat":"chatroom","list":"main","passcode":"passcode"}
    with zipfile.ZipFile(package) as z:
        def asset(stem):
            return open_png(z.read("Images/"+stem+"@3x.png")).convert("RGBA")
        canvas = ImageOps.fit(asset(keyed[panel]+"BgImage"),(603,1311))
        draw = ImageDraw.Draw(canvas)
        def text(x,y,value,size=23,fill=None,anchor=None):
            font=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",size,index=1)
            draw.text((x,y),value,font=font,fill=fill or ink,anchor=anchor)
        draw.rectangle((0,0,603,135),fill=surface)
        text(30,20,"9:41",20)
        text(302,96,{"chat":"박서연","list":"채팅","passcode":"잠금 화면"}[panel],30,anchor="mm")
        if panel=="chat":
            draw.rounded_rectangle((18,150,585,207),radius=13,fill="#f7f7f8")
            text(36,165,"공지  ·  오늘 오후에 만나요",19,fill="#28313e")
            messages=[(False,0,"오늘도 좋은 하루 보내요!"),(False,1,"따뜻한 차 한 잔 할까요?"),(True,2,"좋아요! 같이 마셔요."),(True,3,"제가 먼저 도착할게요.")]
            if long:
                messages += [(False,0,"오늘은 시간이 괜찮아요.\n천천히 오셔도 돼요."),(False,1,"도착하면 알려 주세요!"),(True,2,"네, 곧 만나요."),(True,3,"기다리고 있을게요!")]
            y=226
            for mine, i, line in messages:
                ww, hh=(410 if "\n" in line else 355),(104 if "\n" in line else 75)
                x=603-32-ww if mine else 32
                bubble=asset("chatroomBubble"+BUBBLES[i].capitalize())
                canvas.alpha_composite(stretch(bubble,(ww,hh)),(x,y))
                text(x+45,y+15,line,22,bubble_text)
                y+=hh+12
            draw.rectangle((0,1223,603,1311),fill=bar)
            draw.rounded_rectangle((52,1241,554,1287),radius=20,fill=surface)
            text(80,1248,"메시지 입력",20,muted)
            text(518,1248,"↑",22,accent)
        elif panel=="list":
            for i,name in enumerate(("박서연","김다은","이하늘","친구들","우리 가족")):
                y=153+i*103
                draw.rounded_rectangle((18,y,585,y+94),radius=17,fill=surface)
                draw.ellipse((38,y+14,101,y+77),fill=accent)
                text(120,y+15,name,24)
                text(120,y+49,"오늘도 좋은 하루 보내요",18,muted)
        else:
            text(302,358,"비밀번호 입력",30,anchor="mm")
            for i in range(4):
                canvas.alpha_composite(asset(f"passcodeImgCode0{i+1}").resize((33,33)), (226+i*43,401))
            draw.rectangle((0,727,603,1311),fill=bar)
            for i,key in enumerate("123456789 0⌫"):
                text(102+(i%3)*199,800+(i//3)*119,key,36,anchor="mm")
        canvas.convert("RGB").save(path,format="WEBP",quality=88,method=5)

def build(template, folder, output, group, code, slug, title):
    images = {key:Image.open(folder/(key+".png")).convert("RGBA") for key in ["background","input",*BUBBLES]}
    background = images["background"].convert("RGB")
    bg = color(background)
    bar_color = color(images["input"])
    accent = color(images["send01"])
    night = code == "A3"
    ink, muted = ((252,246,240),(227,222,234)) if night else ((44,36,45),(77,65,76))
    surface = mix(bg, (34,30,50) if night else (255,253,248), .82)
    bar = mix(bar_color,surface,.68)
    center = [color(images[k]) for k in BUBBLES]
    text_colors = [(29,22,30),(255,253,249)]
    def contrast(foreground, background):
        def l(rgb):
            return sum(weight * (c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for weight,c in zip((.2126,.7152,.0722),rgb))
        x,y=sorted((l(foreground),l(background)))
        return (y+.05)/(x+.05)
    bubble_text = max(text_colors,key=lambda t:min(contrast(t,c) for c in center))
    if min(contrast(bubble_text,c) for c in center)<4.5:
        # The platform uses one foreground per message direction. Lift only
        # a swatch that cannot carry the shared foreground at 4.5:1.
        bubble_text=(29,22,30)
        for key in BUBBLES:
            im=images[key]
            if contrast(bubble_text,color(im))>=4.5:
                continue
            overlay=Image.new("RGBA",im.size,"white")
            for step in range(1,21):
                lighter=Image.blend(im,overlay,step*.025)
                lighter.putalpha(im.getchannel("A"))
                if contrast(bubble_text,color(lighter))>=4.5:
                    images[key]=lighter
                    break
            else:
                raise ValueError(f"Bubble text contrast: {code} {key}")
        center=[color(images[k]) for k in BUBBLES]
    # Guarantee a visible 01/02 difference after the cap crop. Preserve the
    # first tile; lift only a follow-up swatch whose center is too similar.
    for first, follow in (("send01","send02"),("receive01","receive02")):
        left, right = color(images[first]), color(images[follow])
        if sum((a-b)**2 for a,b in zip(left,right)) >= 625:
            continue
        im=images[follow]
        wash=Image.new("RGBA",im.size,"white" if bubble_text[0]<100 else "black")
        for step in range(1,15):
            adjusted=Image.blend(im,wash,step*.045)
            adjusted.putalpha(im.getchannel("A"))
            after=color(adjusted)
            if sum((a-b)**2 for a,b in zip(left,after))>=625:
                images[follow]=adjusted
                break
    tones = (surface,bar,bg,ink,muted,bubble_text,accent,mix(surface,accent,.16),mix(surface,muted,.22),muted,muted,bubble_text)
    target = output/(slug+".ktheme")
    with zipfile.ZipFile(template) as base, zipfile.ZipFile(target,"w") as archive:
        for entry in base.infolist():
            name=entry.filename
            data=base.read(entry)
            if name=="KakaoTalkTheme.css":
                data=css_for(data.decode("utf-8-sig"),slug,title,tones).encode()
            elif name=="Images/commonIcoTheme.png":
                data=png(ImageOps.fit(background,(120,120),centering=(.5,.72)))
            elif name.endswith(".png"):
                stem=Path(name).stem.split("@")[0]
                original=open_png(data)
                bubble=stem.removeprefix("chatroomBubble").lower()
                if stem in {"mainBgImage","chatroomBgImage","passcodeBgImage"}:
                    data=png(ImageOps.fit(background,original.size,method=Image.Resampling.LANCZOS))
                elif bubble in BUBBLES:
                    img=images[bubble]
                    bbox=img.getchannel("A").getbbox()
                    if not bbox: raise ValueError(f"Empty bubble {code} {bubble}")
                    artwork=img.crop(bbox)
                    width = max(180, round(artwork.width * 108 / artwork.height))
                    artwork = artwork.resize((width, 108), Image.Resampling.LANCZOS)
                    # Keep the original end details and compress the entire interior
                    # into a 68pt stretchable span. A 2pt center turns grain into stripes.
                    cap = 72
                    center_width = 204
                    tile = Image.new("RGBA", (2 * cap + center_width, 108))
                    tile.paste(artwork.crop((0, 0, cap, 108)), (0, 0))
                    interior = artwork.crop((cap, 0, width - cap, 108))
                    tile.paste(interior.resize((center_width, 108), Image.Resampling.LANCZOS), (cap, 0))
                    tile.paste(artwork.crop((width - cap, 0, width, 108)), (cap + center_width, 0))
                    if "@2x" in name:
                        tile=tile.resize((232,72),Image.Resampling.LANCZOS)
                    data=png(tile)
                elif stem.startswith(("maintab","findBtn","profileImg","passcode")):
                    rgba=original.convert("RGBA")
                    tint=ImageOps.colorize(ImageOps.grayscale(rgba),black=hex_color(accent),white=hex_color(mix(accent,ink,.6)))
                    tint.putalpha(rgba.getchannel("A"))
                    data=png(tint)
            archive.writestr(entry,data)
    with zipfile.ZipFile(template) as base, zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None and archive.namelist()==base.namelist()
        assert all(archive.getinfo(n).compress_type==base.getinfo(n).compress_type for n in base.namelist())
        assert len([n for n in archive.namelist() if n.endswith(".png")])==69
        for direction in ("Send","Receive"):
            for scale in (2,3):
                key=f"Images/chatroomBubble{direction}"
                first=open_png(archive.read(f"{key}01@{scale}x.png"))
                rest=open_png(archive.read(f"{key}02@{scale}x.png"))
                assert first.size==rest.size and first.width>48*scale and first.height>24*scale
                c1,c2=color(first),color(rest)
                assert sum((a-b)**2 for a,b in zip(c1,c2))>=100,(code,direction,c1,c2)
    for panel in ("chat","list","passcode"):
        preview(target,tones,panel,ROOT/"assets"/f"preview-{slug}-{panel}.webp")
    preview(target,tones,"chat",output/f"{slug}-long.webp",long=True)
    return dict(group=group,slug=slug,name=title,file=target.name,sha256=digest(target.read_bytes()),bytes=target.stat().st_size,png=69,preview_contrast=round(min(contrast(bubble_text,c) for c in center),2))

def gallery(rows):
    sections=[]
    for group,title in GROUPS.items():
        cards=[]
        for row in (r for r in rows if r["group"]==group):
            name=html.escape(row["name"]);slug=row["slug"]
            prefix=f"../assets/preview-{slug}-"
            cards.append(f'<article><h3>{name}</h3><button class="shot" aria-label="{name} 확대"><img loading="lazy" src="{prefix}chat.webp" data-img="{prefix}" alt="{name} 대화방"></button><a class="dl" href="share.html?f={slug}.ktheme" aria-label="{name} iOS 받기">iOS 받기 <span>{row["bytes"]/1e6:.1f} MB</span></a></article>')
        sections.append(f'<section><div class="row"><h2>{title} <span>03</span></h2></div><div class="grid">'+''.join(cards)+'</div></section>')
    path=ROOT/"docs/index.html"
    source=path.read_text()
    marker="<!-- texture-themes -->"
    start,end=marker+"\n","<!-- /texture-themes -->"
    original = re.sub(re.escape(start)+r".*?"+re.escape(end), "", source, flags=re.S)
    original = re.sub(r'<!-- texture-tabs -->.*?<!-- /texture-tabs -->', '', original, flags=re.S)
    tabs = "<!-- texture-tabs -->" + "".join(f'<button aria-pressed="false">{title} 3</button>' for title in GROUPS.values()) + "<!-- /texture-tabs -->"
    original = re.sub(r"전체 (17|26)", "전체 26", original, count=1)
    original = original.replace('</div>\n<select', tabs+'</div>\n<select', 1)
    assert '<!-- texture-tabs -->' in original
    original = original.replace('.tabs{width:100%;justify-content:space-between}', '.tabs{width:100%;flex-wrap:wrap;justify-content:flex-start;gap:4px 8px}')
    path.write_text(original.replace("</main><footer>",start+"".join(sections)+end+"</main><footer>",1))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("template",type=Path)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--only",nargs="+")
    args=parser.parse_args()
    assert digest(args.template.read_bytes())==BASE_SHA
    args.output.mkdir(exist_ok=True,parents=True)
    def build_row(entry):
        group,code,slug,title=entry
        result=build(args.template,args.source/group/code,args.output,group,code,slug,title)
        print(code,title,flush=True)
        return result
    selected=[row for row in ROWS if not args.only or row[1] in args.only]
    with ThreadPoolExecutor(max_workers=3) as executor:
        rows=list(executor.map(build_row,selected))
    if not args.only:
        (ROOT/"docs/texture-ios.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
        gallery(rows)
