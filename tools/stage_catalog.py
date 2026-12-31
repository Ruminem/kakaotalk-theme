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
    if len(active)!=10 or len(keep)!=10 or any(not f.endswith('.ktheme') for f in keep):
        raise ValueError('iOS payload')
    baseline=json.loads((ROOT/'tools/catalog-0395.json').read_text(encoding='utf8'))
    previous={t['file']:t['sha256'] for t in baseline}
    if len(baseline)!=10 or previous.keys()!=keep.keys() or any(keep[f]==previous[f] for f in keep):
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
        raise ValueError('current must contain exactly the 10 iOS files')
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
    print('10 current + 292 legacy iOS + 169 legacy APK in same-origin files/')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ['current','archive','out']:parser.add_argument(key,type=Path)
    stage(**vars(parser.parse_args()))
