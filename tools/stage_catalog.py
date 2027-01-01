"""Offline assembly for the proposed Pages site. No network or publishing."""
import argparse, hashlib, json, re, shutil, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def plan():
    active=json.loads((ROOT/'docs/catalog.json').read_text(encoding='utf8'))
    old=json.loads((ROOT/'tools/archive-0393.json').read_text())
    mixed=json.loads((ROOT/'docs/themes.json').read_text(encoding='utf8'))['themes']
    keep={t['file']:t['sha256'] for t in active}
    legacy={f:h for f,h in old.items() if f.endswith('.ktheme') and f not in keep}
    apk={t['slug']+'.apk' for t in mixed}|{'custom-template.apk'}
    if len(active)!=13 or len(keep)!=13 or any(not f.endswith('.ktheme') for f in keep):
        raise ValueError('iOS payload')
    frozen=json.loads((ROOT/'tools/catalog-0398.json').read_text(encoding='utf8'))
    if len(frozen)!=10 or active[:10]!=frozen or {r['file']:r['sha256'] for r in active[10:] if r['category']=='수공예'}!={'knit-cloud.ktheme': '1d0a498bbe41cb7d05887db6f3037e43ce42ec76002ee693fb22af4d3a771d9d', 'stitch-garden.ktheme': 'f51f485530cec4f30355e9a437cf9c9e2ef9b52b6f8104449b02d6817145d372', 'felt-bear.ktheme': '4dc2ecccd3fdc389bb34d6226bdb17507c8b99afb6aff644a94aa8052241dfc7'}:
        raise ValueError('unexpected iOS release files')
    baseline=json.loads((ROOT/'tools/catalog-0395.json').read_text(encoding='utf8'))
    previous={t['file']:t['sha256'] for t in baseline}
    if len(baseline)!=10 or previous.keys()!={r['file'] for r in frozen} or any(keep[f]==previous[f] for f in previous):
        raise ValueError('expected ten updated iOS files')
    if set(keep)&set(old)!={'clover-post.ktheme','bunny-soda.ktheme'} or any(previous[f]!=old[f] for f in set(keep)&set(old)):
        raise ValueError('archived iOS pair')
    if len(old)!=587 or len(legacy)!=292 or len(mixed)!=168 or len(apk)!=169:
        raise ValueError('archive inventory')
    if not all(t['slug']+'.ktheme' in legacy for t in mixed):
        raise ValueError('missing custom source')
    legacy.update({f:old[f] for f in apk})
    for f,h in {**legacy,**keep}.items():
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*\.(ktheme|apk)',f) or not re.fullmatch(r'[a-f0-9]{64}',h):
            raise ValueError('invalid manifest entry')
    return keep,legacy

def stage(current,archive,out):
    active,legacy=plan()
    if {x.name for x in current.iterdir()}!=set(active):
        raise ValueError('current must contain exactly the 13 iOS files')
    out.mkdir(parents=True,exist_ok=False)
    for src,listing in ((current,active),(archive,legacy)):
        for name,expected in sorted(listing.items()):
            file=src/name
            with file.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=expected:
                    raise ValueError('checksum mismatch '+name)
            with zipfile.ZipFile(file) as z:
                if z.testzip() is not None:raise ValueError('CRC '+name)
            shutil.copyfile(file,out/name)
    print('13 current + 292 legacy iOS + 169 legacy APK in same-origin files/')
def stage_diorama(source, out):
    rows = json.loads((ROOT / 'docs/diorama-ios.json').read_text(encoding='utf8'))
    expected = {
        f'diorama-{theme}-{mode}.ktheme'
        for theme in ('whale', 'bookshop', 'lemon-train', 'greenhouse')
        for mode in ('light', 'dark')
    }
    if len(rows) != len(expected) or {row['file'] for row in rows} != expected:
        raise ValueError('unexpected diorama manifest')
    if {item.name for item in source.iterdir()} != expected:
        raise ValueError('unexpected diorama release assets')
    for row in rows:
        file = source / row['file']
        target = out / file.name
        if target.exists():
            raise ValueError('diorama path collision: ' + file.name)
        with file.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest != row['sha256'] or file.stat().st_size != row['bytes']:
            raise ValueError('diorama checksum: ' + file.name)
        with zipfile.ZipFile(file) as package:
            if package.testzip() or 'KakaoTalkTheme.css' not in package.namelist():
                raise ValueError('diorama package: ' + file.name)
        shutil.copyfile(file, target)


def stage_texture(source, out):
    rows = json.loads((ROOT / 'docs/texture-ios.json').read_text(encoding='utf8'))
    expected = {row['file'] for row in rows}
    if len(rows) != 9 or len(expected) != 9 or {p.name for p in source.iterdir()} != expected:
        raise ValueError('unexpected texture release inventory')
    for row in rows:
        name = row['file']
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*\.ktheme', name):
            raise ValueError('invalid texture filename ' + name)
        file, target = source / name, out / name
        if target.exists():
            raise ValueError('texture path collision ' + name)
        data = file.read_bytes()
        if hashlib.sha256(data).hexdigest() != row['sha256'] or len(data) != row['bytes']:
            raise ValueError('texture checksum ' + name)
        with zipfile.ZipFile(file) as package:
            entries = package.namelist()
            if package.testzip() or entries[:2] != ['Images/', 'KakaoTalkTheme.css']:
                raise ValueError('invalid texture package ' + name)
            if len(entries) != 71 or not all(re.fullmatch(r'Images/[A-Za-z0-9@]+\.png', n) for n in entries[2:]):
                raise ValueError('unexpected texture resource inventory ' + name)
        shutil.copyfile(file, target)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ['current','archive','out']:parser.add_argument(key,type=Path)
    parser.add_argument('--diorama', type=Path)
    parser.add_argument('--texture', type=Path)
    args = parser.parse_args()
    stage(args.current, args.archive, args.out)
    if args.diorama:
        stage_diorama(args.diorama, args.out)
    if args.texture:
        stage_texture(args.texture, args.out)
