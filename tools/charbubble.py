# -*- coding: utf-8 -*-
"""캐릭터 테마의 말풍선과 프로필 — 편지봉투·포스트잇·픽셀·젤리.

카톡은 한쪽 말풍선을 두 장 받는다.
  01  한 사람이 연달아 보낸 말 중 첫 말풍선 — 우표·테이프·꼬리·방울 같은 소품이 붙는다
  02  이어지는 말풍선 — 모양만 남는다
말풍선마다 소품이 붙으면 화면이 소품으로 뒤덮이고 대화가 묶음으로 안 읽힌다.

말풍선 그림은 한 줄을 기준으로 늘어난다(iOS cap inset, 안드로이드 9-patch).
그 줄에 걸린 소품은 말이 길어질 때 같이 늘어나 뭉개진다. 그래서 줄 위치를 손으로 정하지
않고 소품이 놓인 자리를 보고 geometry() 가 계산한다. 지켜야 하는 것이 넷이다.

  - cap 은 가로세로 하나다. `'file' Npx Npx` 의 두 값이 어느 축인지 규격에 없다.
  - 보낸 쪽은 받은 쪽 장을 좌우로 뒤집는다. 같은 cap 이 뒤집힌 장에서도 안전해야 하므로
    바깥쪽 소품은 cap 보다 앞에, 안쪽 소품은 (폭-1-cap) 보다 뒤에 온전히 있어야 한다.
  - 늘어나는 줄이 모서리의 둥근 곳을 지나면 모서리가 부푼다. 곧은 변 위에 있어야 한다.
  - 좌우 글자 여백은 같은 값이다. edgeinsets 의 좌우 순서도 규격에 없다.

맞지 않으면 몸통을 키운다. 키워도 안 되면 멈춘다 — 조용히 뭉갠 장을 내보내지 않는다.

치수는 pt 다. scale 을 곱해 픽셀로 바꾼다.
"""
import colorsys
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glow  # noqa: E402

IV, IH = 11, 16         # 몸통 안에서 글자까지의 여백
LINE = 22               # 글자 한 줄 높이(preview.LINE_H 와 같다). 몸통 44 = 22 + 11 * 2
MIN_TEXT = 16           # 한 글자짜리 말의 폭. 프레임이 이보다 좁아지면 그림이 눌린다
OW = 1.6                # 말풍선 윤곽 굵기
FACE = '#2B2B2B'        # 캐릭터 눈·입. 어두운 테마에서 윤곽이 밝아져도 얼굴은 어둡게 둔다


def _g():
    """gen 을 늦게 불러온다. gen 이 이 모듈을 부르므로 위에서 import 하면 순환한다."""
    import gen
    return gen


def hexc(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def _c(v):
    """팔레트 값에서 색 하나. 말풍선 색은 (위, 아래) 짝으로 적혀 있다."""
    return v[0] if isinstance(v, (tuple, list)) else v


class Pen:
    """pt 좌표로 받아 배율을 곱해 그린다. 윤곽은 도형보다 선 굵기만큼 크게 먼저 칠한다.

    RGBA 판에 반투명을 그리면 PIL 은 섞지 않고 덮어쓴다. 반투명은 따로 만든 판에 그려
    alpha_composite 로 얹는다.
    """

    def __init__(self, img, s, oc):
        self.img = img
        self.d = ImageDraw.Draw(img, 'RGBA')
        self.s = s
        self.oc = hexc(oc) if isinstance(oc, str) else oc

    def _b(self, *v):
        return [x * self.s for x in v]

    def ell(self, cx, cy, rx, ry, fill, ow=3.5, outline=True, oc=None):
        if outline:
            self.d.ellipse(self._b(cx - rx - ow, cy - ry - ow, cx + rx + ow, cy + ry + ow),
                           fill=oc or self.oc)
        self.d.ellipse(self._b(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)

    def rr(self, x0, y0, x1, y1, r, fill, ow=3.5, outline=True, oc=None):
        if outline:
            self.d.rounded_rectangle(self._b(x0 - ow, y0 - ow, x1 + ow, y1 + ow),
                                     radius=(r + ow) * self.s, fill=oc or self.oc)
        self.d.rounded_rectangle(self._b(x0, y0, x1, y1), radius=max(0, r) * self.s, fill=fill)

    def poly(self, pts, fill, ow=3.5, outline=True, oc=None):
        q = [(x * self.s, y * self.s) for x, y in pts]
        if outline:
            o = oc or self.oc
            self.d.polygon(q, fill=o)
            self.d.line(q + [q[0]], fill=o, width=max(1, int(ow * 2 * self.s)), joint='curve')
        self.d.polygon(q, fill=fill)

    def dot(self, cx, cy, r, fill=None):
        self.d.ellipse(self._b(cx - r, cy - r, cx + r, cy + r), fill=fill or self.oc)

    def arc(self, bbox, a0, a1, w=3, fill=None):
        self.d.arc(self._b(*bbox), a0, a1, fill=fill or self.oc, width=max(1, int(w * self.s)))

    def line(self, pts, fill, w):
        self.d.line([(x * self.s, y * self.s) for x, y in pts], fill=fill,
                    width=max(1, int(w * self.s)), joint='curve')

    def rect(self, x0, y0, x1, y1, fill):
        self.d.rectangle(self._b(x0, y0, x1, y1), fill=fill)

    def pie(self, bbox, a0, a1, fill):
        self.d.pieslice(self._b(*bbox), a0, a1, fill=fill)


# --- 말풍선 스타일 ------------------------------------------------------
# draw(p, lp, x, y, w, h, first, ck, t) — 받은 쪽 방향으로 몸통(x, y, w, h)을 그린다.
#   p 는 장, lp 는 반투명을 모았다가 마지막에 얹는 판. ck 는 'send' / 'recv'.
# features(t, bw, bh, first) — 몸통 좌표의 상자와 그 상자가 있어야 할 자리.
#   outer 바깥쪽 모서리 · inner 안쪽 모서리 · top 위 · bottom 아래. 자리가 비어 있으면
#   늘어나는 줄과 상관없고 여백만 잡는다(몸통 윤곽, 폭 전체에 고르게 퍼진 그림자).

def d_envelope(p, lp, x, y, w, h, first, ck, t):
    p.rr(x, y, x + w, y + h, 6, hexc(_c(t[ck])), ow=OW)
    if first:
        p.line([(x + 4, y + 4), (x + 14, y + 11), (x + 24, y + 4)], p.oc, 1.5)
        sx = x + w - 26                       # 우표는 위로 솟게 둔다 — 글자 칸을 안 먹는다
        p.rr(sx, y - 14, sx + 20, y + 4, 2, hexc(t.get('stamp', '#FFC2BE')), ow=1.4)
        hole = (0, 0, 0, 0)    # 구멍은 투명하게 뚫는다. RGBA 판이라 덮어쓰기가 여기선 맞다
        for k in range(5):
            p.dot(sx + 1.5 + k * 4.25, y - 14, 1.1, fill=hole)
            p.dot(sx + 1.5 + k * 4.25, y + 4, 1.1, fill=hole)
        p.ell(sx + 10, y - 5, 4, 4, hexc(t['accent']), outline=False)


def f_envelope(t, bw, bh, first):
    f = [((-OW, -OW, bw + OW, bh + OW), ())]
    if first:
        f += [((3, 3, 25, 12), ('outer', 'top')),
              ((bw - 27.4, -15.4, bw - 4.6, 5.4), ('inner', 'top'))]
    return f


def d_postit(p, lp, x, y, w, h, first, ck, t):
    fill, fold, f = hexc(_c(t[ck])), hexc(t[ck + '_fold']), 11
    p.rect(x + 2, y + 3, x + w + 2, y + h + 3, (0, 0, 0, 24))     # 그림자가 먼저, 몸통이 위
    p.poly([(x, y), (x + w, y), (x + w, y + h - f), (x + w - f, y + h), (x, y + h)], fill,
           outline=False)
    p.poly([(x + w, y + h - f), (x + w - f, y + h - f), (x + w - f, y + h)], fold, outline=False)
    if first:
        # 테이프는 좁게 둔다. 넓으면 뒤집은 장에서 늘어나는 줄에 걸린다
        lp.poly([(x + 3, y - 6), (x + 17, y - 9), (x + 20, y + 5), (x + 6, y + 8)],
                (255, 255, 255, t.get('tape_a', 150)), outline=False)


def f_postit(t, bw, bh, first):
    f = [((0, 0, bw + 2, bh + 3), ()),
         ((bw - 11, bh - 11, bw, bh), ('inner', 'bottom'))]
    if first:
        f.append(((3, -9, 20, 8), ('outer', 'top')))
    return f


def d_pixel(p, lp, x, y, w, h, first, ck, t):
    s = 4
    fill, oc = hexc(_c(t[ck])), p.oc
    pts = [(x + 2 * s, y), (x + w - 2 * s, y), (x + w - 2 * s, y + s), (x + w - s, y + s),
           (x + w - s, y + 2 * s), (x + w, y + 2 * s), (x + w, y + h - 2 * s),
           (x + w - s, y + h - 2 * s), (x + w - s, y + h - s), (x + w - 2 * s, y + h - s),
           (x + w - 2 * s, y + h), (x + 2 * s, y + h), (x + 2 * s, y + h - s), (x + s, y + h - s),
           (x + s, y + h - 2 * s), (x, y + h - 2 * s), (x, y + 2 * s), (x + s, y + 2 * s),
           (x + s, y + s), (x + 2 * s, y + s)]
    q = [(a * p.s, b * p.s) for a, b in pts]
    p.d.polygon(q, fill=fill)
    p.d.line(q + [q[0]], fill=oc, width=max(1, int(3 * p.s)))
    if first:
        # 계단 꼬리는 말풍선 색으로 채우고 테두리를 두른다. 테두리 색으로만 칠하면
        # 어두운 바탕에 묻혀 꼬리가 없는 것처럼 보인다.
        k, tx, e = 5, x + 2 * s, 1.5
        for i in range(3):
            p.rect(tx - e, y + h + i * k - (e if i == 0 else 0), tx + (3 - i) * k + e,
                   y + h + (i + 1) * k + e, oc)
        for i in range(3):
            p.rect(tx + e, y + h + i * k - e * 2, tx + (3 - i) * k - e,
                   y + h + (i + 1) * k - e, fill)


def f_pixel(t, bw, bh, first):
    f = [((-1.5, -1.5, bw + 1.5, bh + 1.5), ())]
    if first:
        f.append(((6.5, bh - 1.5, 24.5, bh + 16.5), ('outer', 'bottom')))
    return f


JELLY_SS = 2          # 두 배로 그려 줄인다. 반사의 둥근 끝과 방울 하이라이트가 계단 없이 나온다
JELLY_R = 19          # 몸통 모서리 반경
JELLY_OW = 1.2       # 젤리 윤곽. 두꺼우면 젤리가 아니라 스티커로 읽힌다


def _hsv(h, dv=1.0, ds=1.0):
    """명도와 채도만 곱한다. 그림자와 짙은 가장자리 색."""
    r, g, b = (v / 255.0 for v in hexc(h)[:3])
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb(hh, min(1.0, s * ds), min(1.0, v * dv))
    return tuple(int(round(c * 255)) for c in (r, g, b))


def _lift(h, f):
    """빛 받은 색. 흰색을 섞지 않고 명도를 올린다 — 흰색을 섞으면 분홍이 탁한 살색이 된다."""
    r, g, b = (v / 255.0 for v in hexc(h)[:3])
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb(hh, s * (1 - 0.6 * f), v + (1 - v) * f)
    return tuple(int(round(c * 255)) for c in (r, g, b))


def _ramp(size, s, stops, axis='y'):
    """세로 가림막. y 만의 함수라 가로로 늘어나도 모든 열이 같다.

    axis='x' 면 가로 가림막이다. 그때는 세기가 바뀌는 곳을 양 끝 모서리 자리에 가둬야 한다 —
    가운데에서 바뀌면 늘어나는 열이 그 값 하나로 복사된다.

    stops 사이는 smoothstep 으로 잇는다. 선형으로 이으면 끝나는 줄에서 꺾인 자국이 보인다.
    """
    W, H = size
    if axis == 'x':
        return _ramp((H, W), s, stops).transpose(Image.TRANSPOSE)
    col = Image.new('L', (1, H), 0)
    px = col.load()
    ys = [(yy * s, vv) for yy, vv in stops]
    for i in range(H):
        yc = i + 0.5
        if yc <= ys[0][0]:
            v = ys[0][1]
        elif yc >= ys[-1][0]:
            v = ys[-1][1]
        else:
            for (a, va), (b, vb) in zip(ys, ys[1:]):
                if a <= yc <= b:
                    tt = (yc - a) / (b - a) if b > a else 1.0
                    tt = tt * tt * (3 - 2 * tt)
                    v = va + (vb - va) * tt
                    break
        px[0, i] = max(0, min(255, int(round(v))))
    return col.resize((W, H), Image.NEAREST)


def _paint(dst, color, alpha):
    lay = Image.new('RGBA', dst.size, tuple(color[:3]) + (255,))
    lay.putalpha(alpha)
    dst.alpha_composite(lay)


def _k(m, f):
    return m.point(lambda v: max(0, min(255, int(v * f))))


def d_jelly(p, lp, x, y, w, h, first, ck, t):
    """젤리 몸통. 방향이 없는 것만 그린다 — 그림자, 윤곽, 명암, 가장자리 두께, 아래에 고인 빛.

    빛이 드는 방향을 타는 것(위를 감싸는 빛, 휜 반사, 아래 맺힌 빛)은 lit_jelly 가 장을 뒤집은
    뒤에 그린다.
    """
    S = p.s * JELLY_SS
    size = (p.img.width * JELLY_SS, p.img.height * JELLY_SS)
    W_, H_ = size

    def B(*v):
        return [q * S for q in v]

    def blur(m, r):
        return m.filter(ImageFilter.GaussianBlur(r * S))

    fill = _c(t[ck])
    edge = t[ck + '_edge']
    drops = _drops(x, y, w, h, first, 'recv')

    def shape_mask(grow):
        m = Image.new('L', size, 0)
        d = ImageDraw.Draw(m)
        d.rounded_rectangle(B(x - grow, y - grow, x + w + grow, y + h + grow),
                            radius=(JELLY_R + grow) * S, fill=255)
        for cx, cy, rx, ry in drops:
            d.ellipse(B(cx - rx - grow, cy - ry - grow, cx + rx + grow, cy + ry + grow), fill=255)
        return m

    shape = shape_mask(0)
    outer = shape_mask(JELLY_OW)
    out = Image.new('RGBA', size, (0, 0, 0, 0))

    # 1. 그림자. 검정이 아니라 몸통 색을 짙게 한 색이다 — 빛이 젤리를 지나 바닥에 색을 남긴다
    off = int(1.6 * S)
    sh = Image.new('L', size, 0)
    sh.paste(blur(outer, 1.4).crop((0, 0, W_, H_ - off)), (0, off))
    _paint(out, _hsv(fill, 0.55, 1.2), _k(sh, 0.38))

    # 2. 윤곽. 몸통보다 조금 크게 칠하고 그 위에 몸통을 얹는다
    _paint(out, hexc(edge), outer)

    body = Image.new('RGBA', size, hexc(fill))
    deep = _hsv(fill, 0.8, 1.15)

    # 3. 몸통 명암. 아래는 짙다. 가운데는 몸통 색 그대로 둔다 — 늘어나는 줄이 지나는 곳
    _paint(body, deep, _ramp(size, S, [(y + h - 20, 0), (y + h - 3, 170), (y + h + 40, 150)]))

    # 4. 가장자리 띠. 모양에서 흐린 모양을 빼면 테두리 안쪽만 남는다. 곧은 변을 따라 고르다
    inner = _k(ImageChops.subtract(shape, blur(shape, 2.4)), 2.0)
    wide = _k(ImageChops.subtract(shape, blur(shape, 4.0)), 1.7)
    top = _ramp(size, S, [(y, 255), (y + 12, 0)])
    bot = _ramp(size, S, [(y + h - 14, 0), (y + h - 1, 255)])
    #    옆과 아래 가장자리는 짙게 — 두께가 생긴다
    _paint(body, deep, _k(ImageChops.multiply(inner, ImageOps.invert(top)), 0.52))
    #    아래 가장자리 안쪽에 모이는 빛 — 젤리 속을 지나온 빛이 반대편 테두리에 고인다
    _paint(body, _lift(fill, 0.85), _k(ImageChops.multiply(wide, bot), 1.3))
    body.putalpha(shape)
    out.alpha_composite(body)

    p.img.alpha_composite(out.resize(p.img.size, Image.LANCZOS))


def _drops(x, y, w, h, first, side):
    """첫 말풍선의 물방울 둘 (가운데x, 가운데y, 반지름x, 반지름y). 받은 쪽은 안쪽(오른쪽) 아래에 달린다.

    보낸 쪽 장은 뒤집히므로 뒤집은 뒤에 그리는 lit_jelly 는 왼쪽에서 찾는다.
    """
    if not first:
        return []
    if side == 'recv':
        return [(x + w - 20, y + h + 2.5, 6, 7.5), (x + w - 19, y + h + 15.5, 3, 3.8)]
    return [(x + 20, y + h + 2.5, 6, 7.5), (x + 19, y + h + 15.5, 3, 3.8)]


def lit_jelly(img, t, geo, scale, side, first):
    """방향이 있는 빛. 늘 왼쪽 위에서 든다.

    보낸 쪽은 받은 쪽 장을 뒤집어 만든다. 빛까지 같이 뒤집으면 보낸 말풍선만 오른쪽 위에서 빛을
    받아, 한 화면에 해가 둘인 것처럼 보였다. 그래서 뒤집은 뒤에 여기서 그린다.

    위쪽 빛은 몸통 안에 띠를 띄우지 않고 가장자리를 따라 감는다. 몸통 안에 떠 있는 납작한 띠는
    둥근 표면이 아니라 뚜껑을 덮은 것처럼 읽혔다. 둥근 몸에 비친 빛은 곡면을 따라 휜다.
    """
    S = scale * JELLY_SS
    size = (img.width * JELLY_SS, img.height * JELLY_SS)
    x = geo['mr'] if side == 'send' else geo['ml']
    y, w, h = geo['mt'], geo['bw'], geo['bh']

    def B(*v):
        return [q * S for q in v]

    def blur(m, r):
        return m.filter(ImageFilter.GaussianBlur(r * S))

    fill = _c(t[side])
    shape = Image.new('L', size, 0)
    ImageDraw.Draw(shape).rounded_rectangle(B(x, y, x + w, y + h), radius=JELLY_R * S, fill=255)
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    white = (255, 255, 255)

    # 1. 위를 감싸는 빛. 가장자리 넓은 띠를 위쪽만 남기고, 왼쪽이 밝고 오른쪽 끝으로 옅어지게 한다.
    #    가로 세기는 양 끝 모서리 안에서만 바뀌고 가운데는 고르다 — 늘어나는 열이 지나는 곳
    band = _k(ImageChops.subtract(shape, blur(shape, 5.0)), 1.9)
    wrap = ImageChops.multiply(band, _ramp(size, S, [(y, 255), (y + 5, 215), (y + 16, 0)]))
    wrap = ImageChops.multiply(wrap, _ramp(size, S, [(x + 2, 255), (x + 28, 170),
                                                      (x + w - 28, 170), (x + w - 2, 105)],
                                           axis='x'))
    _paint(out, _lift(fill, 0.92), wrap)

    # 2. 가장 밝은 반사. 왼쪽 위 모서리의 곡면을 따라 휜 빛줄기가 윗변으로 조금 이어지다 사라진다.
    #    알약이나 네모로 그리면 표면에 붙인 스티커로 읽혔다
    hs = Image.new('L', size, 0)
    hd = ImageDraw.Draw(hs)
    rr = JELLY_R - 2.4
    cx, cy = x + JELLY_R, y + JELLY_R
    hd.arc(B(cx - rr, cy - rr, cx + rr, cy + rr), 194, 272, fill=255, width=int(round(2.5 * S)))
    hd.rounded_rectangle(B(x + JELLY_R - 1, y + 2.4, x + 27, y + 4.9), radius=1.25 * S, fill=255)
    hd.ellipse(B(x + 28.6, y + 2.7, x + 30.6, y + 4.7), fill=235)       # 떨어져 맺힌 작은 점
    #    양 끝으로 가늘고 옅어져야 빛줄기다. 끝까지 같은 세기면 흰 테이프가 된다
    hs = ImageChops.multiply(hs, _ramp(size, S, [(y + 7, 255), (y + 15.5, 30)]))
    hs = ImageChops.multiply(hs, _ramp(size, S, [(x + 18, 255), (x + 27.5, 90), (x + 28.5, 235)],
                                       axis='x'))
    _paint(out, white, _k(blur(hs, 0.4), 0.97))

    # 3. 오른쪽 아래에 맺힌 빛. 왼쪽 위에서 든 빛이 젤리를 지나 반대편에 모인다.
    #    또렷하게 그리면 흰 줄표로 읽혀서 번진 덩어리로 둔다
    cs = Image.new('L', size, 0)
    ImageDraw.Draw(cs).ellipse(B(x + w - 28, y + h - 7.2, x + w - 13, y + h - 3.2), fill=165)
    _paint(out, white, blur(cs, 0.9))

    # 4. 물방울마다 왼쪽 위에 맺힌 점과 아래에 고인 빛
    ds = Image.new('L', size, 0)
    dd = ImageDraw.Draw(ds)
    for dx, dy, rx, ry in _drops(x, y, w, h, first, side):
        dd.ellipse(B(dx - rx * 0.62, dy - ry * 0.64, dx - rx * 0.05, dy - ry * 0.22), fill=240)
        dd.ellipse(B(dx - rx * 0.1, dy + ry * 0.45, dx + rx * 0.55, dy + ry * 0.72), fill=120)
    _paint(out, white, blur(ds, 0.35))

    img.alpha_composite(out.resize(img.size, Image.LANCZOS))


def f_jelly(t, bw, bh, first):
    # 방향이 있는 빛은 뒤집은 뒤에 늘 왼쪽 위(아래 맺힌 빛은 오른쪽 아래)에 그린다. 받은 쪽 좌표로는
    # 바깥쪽에도 안쪽에도 올 수 있어서 양쪽 자리를 다 잡는다
    f = [((-3, -1.5, bw + 3, bh + 4.5), ()),              # 윤곽과 그림자
         ((0, 0, bw, 17), ('top',)),                       # 위를 감싸는 빛
         ((0, bh - 20, bw, bh), ('bottom',))]              # 아래 명암·고인 빛
    for zone, a, b in (('outer', 0, 31.5), ('inner', bw - 31.5, bw)):
        f.append(((a, 0, b, 17), (zone, 'top')))           # 휜 반사·작은 점·가로 세기
    for zone, a, b in (('outer', 12, 29), ('inner', bw - 29, bw - 12)):
        f.append(((a, bh - 8.5, b, bh - 2), (zone, 'bottom')))   # 아래 맺힌 빛
    if first:
        f.append(((bw - 30, bh - 8, bw - 10, bh + 25), ('inner', 'bottom')))
    return f


STYLES = {
    'envelope': dict(bw=40, bh=44, radius=6, draw=d_envelope, features=f_envelope),
    'postit':   dict(bw=40, bh=44, radius=1, draw=d_postit, features=f_postit),
    'pixel':    dict(bw=40, bh=44, radius=9.5, draw=d_pixel, features=f_pixel),
    # 젤리는 모서리 반경에 가장자리 띠의 흐림이 번지는 폭을 더한다. 늘어나는 줄이 그 안을 지나면
    # 모서리 근처의 옅은 명암이 같이 늘어난다
    'jelly':    dict(bw=40, bh=44, radius=JELLY_R + 3, draw=d_jelly, features=f_jelly,
                     lit=lit_jelly),
}


def geometry(t, variant):
    """장 크기·몸통·여백·늘어나는 줄·글자 여백(pt). 받은 쪽 기준이다.

    몸통은 작게 시작해 조건이 맞을 때까지 2pt 씩 키운다. 가로는 cap 줄과 뒤집은 장의 줄
    (폭-1-cap) 사이에 소품도 둥근 모서리도 없게 잡으므로, cap 이 '왼쪽에서 한 줄' 이든
    '양옆 여백' 이든 늘어나는 곳에 걸리는 것이 없다. 세로는 '위에서 한 줄' 로만 맞춘다.
    """
    name = t['char_style']
    st = STYLES[name]
    first = variant == '01'
    gl, gt, gr, gb = glow.margin(t)     # 글로우가 번질 여백. 모양마다 다르다(tools/glow.py)
    grow = glow.grow(t)                 # 글로우가 소품 둘레로 번지는 폭. 이 안도 늘어나면 안 된다
    # 반경이 도트 크기를 따라가는 스타일은 함수로 적는다. 고정값이면 칸이 커질 때 늘어나는 줄이
    # 안쪽 테를 지나 그 선이 옆으로 늘어났다
    r = st['radius'](t) if callable(st['radius']) else st['radius']
    bw, bh = st['bw'], st['bh']
    for _ in range(80):
        feats = st['features'](t, bw, bh, first)
        if t.get('firelight'):
            feats = feats + firelight_features(bw, bh)
        ml = math.ceil(max([2.0] + [-b[0] for b, z in feats])) + gl
        mr = math.ceil(max([2.0] + [b[2] - bw for b, z in feats])) + gr
        mt = math.ceil(max([2.0] + [-b[1] for b, z in feats])) + gt
        mb = math.ceil(max([2.0] + [b[3] - bh for b, z in feats])) + gb
        W, H = ml + bw + mr, mt + bh + mb

        lo = [ml + r + 1, mr + r + 1, mt + r + 1]
        bottoms = []
        for b, z in feats:
            if not z:
                continue
            x0, y0, x1, y1 = b[0] - grow, b[1] - grow, b[2] + grow, b[3] + grow
            if 'outer' in z:
                lo.append(ml + x1 + 1)
            if 'inner' in z:
                lo.append(W - (ml + x0))        # 뒤집은 장의 줄(폭-1-cap) 보다 뒤
            if 'top' in z:
                lo.append(mt + y1 + 1)
            if 'bottom' in z:
                bottoms.append(mt + y0)
        cap = math.ceil(max(lo))

        ok_w = W - 1 - cap >= cap and cap <= ml + bw - r - 1
        ok_h = cap <= mt + bh - r - 1 and all(cap < y for y in bottoms)
        if ok_w and ok_h:
            break
        if not ok_w:
            bw += 2
        if not ok_h:
            bh += 2
    else:
        raise ValueError('%s %s: 늘어나는 줄을 소품과 모서리 밖에 둘 수 없다' % (name, variant))

    # 세로: 한 줄짜리 프레임 높이가 장 높이와 같게 한다. 몸통이 44 보다 커졌으면 남는 만큼을
    # 위아래로 나눈다. 프레임이 장보다 낮으면 그림이 통째로 눌린다.
    extra = bh - (LINE + IV * 2)
    top = mt + IV + extra // 2
    bottom = mb + IV + extra - extra // 2
    # 가로: 좌우가 같은 값이어야 해서 넓은 쪽 여백에 맞춘다. 한 글자짜리 말에서도 프레임이
    # 장보다 좁아지지 않게 한다 — 좁아지면 우표와 꼬리가 찌그러진다.
    side = max(max(ml, mr) + IH, math.ceil((W - MIN_TEXT) / 2.0))
    return dict(cap=cap, w=W, h=H, bw=bw, bh=bh, ml=ml, mr=mr, mt=mt, mb=mb,
                ins=(top, side, bottom, side),
                outer=ml, inner=mr, top=mt, bottom=mb)


# 불빛이 닿는 거리(pt). 안쪽 아래 귀퉁이에서 아래변을 따라 FL_RX, 옆변을 따라 FL_RY 가면 사라진다.
# 둘의 합이 한 줄짜리 말풍선에서 늘어나는 줄이 지날 틈을 남기는 한계(대략 35)를 넘으면 몸통이 커진다.
# 불이 아래에 있으니 아래변 쪽으로 길게 나눴다
FL_RX, FL_RY = 22, 10
FL_FILL, FL_RIM = 0.5, 1.0


def firelight_features(bw, bh):
    """불빛이 차지하는 자리. 세기가 가로세로로 다 바뀌므로 안쪽 아래 모서리 칸 안에 가둔다."""
    return [((bw - FL_RX - 1, bh - FL_RY - 1, bw + OW, bh + OW), ('inner', 'bottom'))]


def _firelight_mask(geo, size, s):
    """안쪽 아래 귀퉁이에서 퍼져 멀어질수록 사라지는 빛. 받은 쪽 장 좌표다.

    거리에 따라 줄인다. 한때 아래변 전체에 고른 띠를 깔았는데 형광펜으로 그은 밑줄처럼
    보였다 — 실제 불빛은 가까운 곳만 밝고 멀어지면 금방 사그라든다. 흐린 원 하나를 쓴 적도 있는데
    가운데가 평평하게 차서 모서리에 묻은 얼룩이 됐다.
    """
    W, H = size
    cx, cy = (geo['ml'] + geo['bw']) * s, (geo['mt'] + geo['bh']) * s
    RX, RY = FL_RX * s, FL_RY * s
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    n = 40
    for i in range(n, 0, -1):
        f = i / n
        d.ellipse([cx - RX * f, cy - RY * f, cx + RX * f, cy + RY * f], fill=int(255 * (1 - f) ** 1.3))
    return m.filter(ImageFilter.GaussianBlur(s))


def _firelit(img, t, mask, s):
    """배경의 모닥불에 비친 말풍선.

    불은 화면 아래 가운데에 있다. 화면 가운데를 향한 안쪽 아래 귀퉁이가 불에 가장 가까워,
    거기서 윤곽선을 따라 아래변과 옆변으로 빛이 번지다 사그라든다. 몸통은 그 귀퉁이 둘레만 옅게 물든다.
    받은 쪽 장의 안쪽은 오른쪽이고 보낸 쪽은 이 장을 뒤집어 쓰므로 양쪽 모두 가운데 쪽이 밝다.
    """
    col = hexc(t['firelight'])[:3]
    k = t.get('firelight_k', 1.0)
    a = img.getchannel('A')
    m = ImageChops.multiply(mask.point(lambda v: int(v * FL_FILL * k)), a)
    rgb = ImageChops.screen(img.convert('RGB'), ImageChops.multiply(
        Image.new('RGB', img.size, col), Image.merge('RGB', [m] * 3)))
    # 윤곽선은 채움보다 빛을 멀리까지 받는다 — 모서리가 빛을 걸어 올리는 자리라서다.
    # 이미 밝은 선이라 screen 으로는 흰 선이 되므로 불빛 색 쪽으로 끌어당긴다
    edge = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(int(2 * s) * 2 + 1)))
    reach = mask.point(lambda v: int(255 * (v / 255.0) ** 0.5))
    em = ImageChops.multiply(edge, reach).point(lambda v: min(255, int(v * FL_RIM * k)))
    rim = Image.new('RGB', img.size, hexc(_g().mix(t['firelight'], '#FFFFFF', 0.3))[:3])
    out = Image.composite(rim, rgb, em).convert('RGBA')
    out.putalpha(a)
    return out


def sheet(t, side, variant, scale):
    """말풍선 한 장과 그 치수. 보낸 쪽은 받은 쪽 장을 뒤집는다.

    글로우는 장을 흐림 반경보다 넉넉히 키운 뒤에 깐다(여백이 geometry 에 들어 있다).
    모양은 tools/glow.py 의 사전에서 고른다.
    """
    if t.get('char_style') == 'bunny':
        import bunny
        return bunny.sheet(t, side, variant, scale)
    geo = geometry(t, variant)
    st = STYLES[t['char_style']]
    size = (int(round(geo['w'] * scale)), int(round(geo['h'] * scale)))
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    lay = Image.new('RGBA', size, (0, 0, 0, 0))
    ck = 'send' if side == 'send' else 'recv'
    oc = t['char_outline']
    st['draw'](Pen(img, scale, oc), Pen(lay, scale, oc), geo['ml'], geo['mt'],
               geo['bw'], geo['bh'], variant == '01', ck, t)
    img.alpha_composite(lay)
    fl = None
    if t.get('firelight'):
        fl = _firelight_mask(geo, size, scale)
        img = _firelit(img, t, fl, scale)

    img = glow.render(t, img, geo, scale, ck, fl)

    if side == 'send':
        img = ImageOps.mirror(img)
    if st.get('lit'):
        st['lit'](img, t, geo, scale, 'send' if side == 'send' else 'recv', variant == '01')
    return img, geo


def ninepatch(img, geo, scale):
    """9-patch 표시. 위·왼쪽은 늘어나는 한 줄, 아래·오른쪽은 글자가 들어갈 범위."""
    w, h = img.size
    out = Image.new('RGBA', (w + 2, h + 2), (0, 0, 0, 0))
    out.paste(img, (1, 1))
    d = ImageDraw.Draw(out)
    black = (0, 0, 0, 255)
    c = geo['cap'] * scale
    d.line([(1 + c, 0), (c + scale, 0)], fill=black)
    d.line([(0, 1 + c), (0, c + scale)], fill=black)
    top, left, bottom, right = (v * scale for v in geo['ins'])
    d.line([(1 + left, h + 1), (w - right, h + 1)], fill=black)
    d.line([(w + 1, 1 + top), (w + 1, h - bottom)], fill=black)
    return out


# --- 캐릭터 (프로필용, 100 칸 네모를 꽉 채운다) ----------------------------
# 프로필은 36~50pt 라 크게 그린 원본을 줄이면 잔선이 뭉개진다. 잔디테일은 빼고 눈과 선을
# 키운 작은 판만 테마에 넣는다.

def c_kongkong(p):
    """콩콩 — 떡잎 달린 노란 콩나물 머리."""
    face = hexc(FACE)
    q = [(46, 80), (44, 90), (41, 100)]
    p.line(q, p.oc, 11)
    p.line(q, hexc('#F3EBC8'), 6)
    p.poly([(52, 22), (62, 5), (82, 8), (67, 25)], hexc('#7BC96F'), ow=4)
    p.ell(50, 52, 37, 31, hexc('#FFD95A'), ow=4.5)
    p.dot(37, 51, 5, fill=face)
    p.dot(61, 51, 5, fill=face)
    p.ell(24, 64, 7.5, 4.5, hexc('#FFA8A8'), outline=False)
    p.ell(75, 64, 7.5, 4.5, hexc('#FFA8A8'), outline=False)
    p.arc((44, 53, 54, 64), 20, 160, w=3.5, fill=face)


def c_sock(p):
    """짝짝이 — 한 짝만 남은 양말.

    처음엔 얼굴을 발끝에 작게 두고 목에 줄무늬를 둘 넣었는데, 36pt 로 줄이자 줄무늬 네모가
    먼저 읽혀 우유갑처럼 보였다. 양말은 목·뒤꿈치·발끝 색으로 읽힌다 — 목과 발끝만 칠하고
    얼굴은 발등 한가운데에 크게 둔다.
    """
    face = hexc(FACE)
    blue = hexc('#6FA8DC')
    parts = ((28, 4, 62, 66, 8), (28, 44, 94, 90, 23))
    for x0, y0, x1, y1, r in parts:
        p.d.rounded_rectangle(p._b(x0 - 4.5, y0 - 4.5, x1 + 4.5, y1 + 4.5),
                              radius=(r + 4.5) * p.s, fill=p.oc)
    for x0, y0, x1, y1, r in parts:
        p.d.rounded_rectangle(p._b(x0, y0, x1, y1), radius=r * p.s, fill=hexc('#FFFFFF'))
    p.d.rounded_rectangle(p._b(28, 4, 62, 20), radius=8 * p.s, fill=blue)
    p.rect(28, 12, 62, 20, blue)
    p.pie((48, 44, 94, 90), -90, 90, blue)                 # 발끝은 발의 오른쪽 반원
    p.ell(40, 72, 5.5, 3.5, hexc('#FFA8A8'), outline=False)
    p.ell(66, 72, 5.5, 3.5, hexc('#FFA8A8'), outline=False)
    p.dot(45, 62, 5.5, fill=face)
    p.dot(61, 62, 5.5, fill=face)
    p.arc((48, 64, 58, 75), 20, 160, w=3.5, fill=face)


def c_bulb(p):
    """꼬마전구 — 눈웃음 치는 전구."""
    face = hexc(FACE)
    for (x0, y0), (x1, y1) in (((50, 2), (50, 11)), ((16, 14), (23, 21)), ((84, 14), (77, 21))):
        p.line([(x0, y0), (x1, y1)], hexc('#FFC93C'), 5.5)
    p.rr(36, 70, 64, 92, 5, hexc('#B8C0CC'), ow=4.5)
    p.ell(50, 45, 33, 33, hexc('#FFF4B8'), ow=4.5)
    p.arc((30, 35, 46, 49), 200, 340, w=4.5, fill=face)
    p.arc((54, 35, 70, 49), 200, 340, w=4.5, fill=face)
    p.arc((41, 46, 59, 62), 20, 160, w=4.5, fill=face)
    p.ell(26, 55, 6.5, 4, hexc('#FFB38A'), outline=False)
    p.ell(74, 55, 6.5, 4, hexc('#FFB38A'), outline=False)


def c_mailbox(p):
    """빨강 — 편지를 문 동네 우체통. 작아져도 편지 귀퉁이는 남긴다 — 빼면 빨간 유령이 된다."""
    face = hexc(FACE)
    red = hexc('#FF5A4E')
    p.pie((12.5, 4.5, 87.5, 79.5), 180, 360, p.oc)
    p.d.rounded_rectangle(p._b(12.5, 38, 87.5, 97.5), radius=12 * p.s, fill=p.oc)
    p.pie((17, 9, 83, 75), 180, 360, red)
    p.d.rounded_rectangle(p._b(17, 38, 83, 93), radius=8 * p.s, fill=red)
    p.rr(29, 62, 71, 73, 5, hexc('#3A2A24'), outline=False)
    p.poly([(38, 67), (40, 57), (62, 58), (60, 67)], hexc('#FFFFFF'), ow=2.5, oc=face)
    for ex in (37, 63):
        p.dot(ex, 46, 7, fill=hexc('#FFFFFF'))
        p.dot(ex + 1, 47, 3.8, fill=hexc('#3A2A24'))


CHARS = {'kongkong': c_kongkong, 'sock': c_sock, 'bulb': c_bulb, 'mailbox': c_mailbox}

# 펜으로 그리지 않고 한 장을 통째로 만드는 프로필. 빛이 번지는 그림처럼 Pen 의 바탕 위 선 그리기로
# 안 되는 것이 여기 온다. 이름 -> fn(t, idx, px)
PROFILES = {}


def profile(t, idx, px):
    """기본 프로필. 캐릭터를 바탕 세 가지 색 위에 그린다 — 세 장이 섞여 배정된다."""
    if t['char'] in PROFILES:
        return PROFILES[t['char']](t, idx, px)
    k = 3
    im = Image.new('RGB', (px * k, px * k), hexc(t['char_backs'][idx % 3])[:3])
    CHARS[t['char']](Pen(im, px * k / 100.0, t['char_outline']))
    return im.resize((px, px), Image.LANCZOS).convert('RGBA')


def check_all(themes):
    """캐릭터 테마의 말풍선 치수를 전부 한 번 계산해 본다. 안 맞으면 geometry 가 멈춘다."""
    for t in themes:
        if t.get('char_style'):
            for v in ('01', '02'):
                geometry(t, v)


# --- 두 번째 묶음: 영화표·식빵·팻말·우주선 판·잎 -----------------------------

def _star_pts(cx, cy, R, r, n=5, rot=-90):
    return [(cx + math.cos(math.radians(rot + i * 180.0 / n)) * (R if i % 2 == 0 else r),
             cy + math.sin(math.radians(rot + i * 180.0 / n)) * (R if i % 2 == 0 else r))
            for i in range(n * 2)]


def d_ticket(p, lp, x, y, w, h, first, ck, t):
    """영화표. 양옆에 반달 홈이 파여 있다.

    홈은 아래에서 잰 자리에 둔다. 늘어나는 줄이 홈 위를 지나므로 말이 길어지면 홈이
    아래쪽을 따라 내려간다. 위에서 잰 자리에 두면 cap 이 홈 아래까지 내려가야 해서
    짧은 말의 말풍선이 쓸데없이 넓어진다.
    """
    nr, ny = 5, y + h - 22
    size = p.img.size

    def mask(e_body, e_hole):
        m = Image.new('L', size, 0)
        md = ImageDraw.Draw(m)
        md.rounded_rectangle(p._b(x - e_body, y - e_body, x + w + e_body, y + h + e_body),
                             radius=(5 + e_body) * p.s, fill=255)
        for cx in (x, x + w):
            md.ellipse(p._b(cx - nr - e_hole, ny - nr - e_hole, cx + nr + e_hole, ny + nr + e_hole),
                       fill=0)
        return m

    p.img.paste(Image.new('RGBA', size, p.oc), (0, 0), mask(OW, 0))
    p.img.paste(Image.new('RGBA', size, hexc(_c(t[ck]))), (0, 0), mask(0, OW))
    if first:
        # 별 도장은 윗변에 걸쳐 붙인다 — 몸통 안에 두면 첫 글자 머리와 겹친다
        p.poly(_star_pts(x + 11, y, 5.2, 2.3), hexc(t.get('star', '#E8B93A')), ow=1.2)


def f_ticket(t, bw, bh, first):
    nr, ny = 5, bh - 22
    f = [((-OW, -OW, bw + OW, bh + OW), ()),
         ((-OW, ny - nr - OW, nr + OW, ny + nr + OW), ('outer', 'bottom')),
         ((bw - nr - OW, ny - nr - OW, bw + OW, ny + nr + OW), ('inner', 'bottom'))]
    if first:
        f.append(((4.5, -6.5, 17.5, 6.5), ('outer', 'top')))
    return f


def d_toast(p, lp, x, y, w, h, first, ck, t):
    """식빵 한 쪽. 위가 어깨처럼 둥글게 넓고 껍질 띠가 두른다. 첫 장엔 흘러내리는 딸기잼."""
    fill, crust = hexc(_c(t[ck])), hexc(t[ck + '_crust'])

    def parts(e, inset=0):
        return [(x - e, y - e, x + w + e, y + 16 + e, 8 + e),
                (x + 2 - e, y + 6, x + w - 2 + e, y + h + e, 5 + e)]

    for e, col in ((OW, p.oc), (0, crust), (-2.6, fill)):
        for a, b, c, d_, r in parts(e):
            p.d.rounded_rectangle(p._b(a, b, c, d_), radius=max(0.5, r) * p.s, fill=col)
    if first:
        _jam(p, lp, x, y, w, t)


def _jam(p, lp, x, y, w, t):
    """식빵 안쪽 위 귀퉁이에 퍼진 딸기잼. 모서리 곡선을 따라 퍼지고 앞면으로 줄기 셋이 흐른다.

    처음엔 한 줄기가 굵기 그대로 옆면 바깥을 타고 내려갔는데 전선처럼 보였고, 말이 길어지면
    그 줄이 말풍선 끝까지 늘어나 파이프가 됐다. 잼 줄기는 위가 굵고 아래로 가늘어지다 방울로
    맺힌다. 줄기는 늘어나는 세로 줄보다 위에서 끝나게 해서 말 길이와 상관없이 같은 모양이다.
    """
    jam = hexc(t.get('jam', '#E8455A'))
    ow = 1.1
    # 퍼진 덩어리. 윗변을 따라 납작하게, 귀퉁이에서는 모서리를 감싸며 조금 흘러넘친다
    blobs = [(x + w - 21.5, y + 0.6, 3.2, 2.6), (x + w - 14, y - 0.4, 6.6, 3.8),
             (x + w - 5.5, y + 0.4, 5.6, 4.0), (x + w - 1.6, y + 4.4, 3.6, 4.4)]
    # (가운데 x, 시작 y, 방울 y, 시작 굵기, 방울 반경)
    drips = [(x + w - 5.2, y + 3.5, y + 18.0, 5.2, 2.9),
             (x + w - 11.5, y + 1.5, y + 7.6, 4.2, 2.2),
             (x + w - 19.0, y + 1.0, y + 4.6, 3.0, 1.7)]

    def drip(cx, y0, yb, top_w, br, e, col):
        pts_l, pts_r = [], []
        for q in range(9):
            f = q / 8
            yy = y0 + (yb - y0) * f
            half = (top_w / 2) * (1 - f) ** 0.9 + br * 0.55 * f + e
            pts_l.append((cx - half, yy))
            pts_r.append((cx + half, yy))
        p.d.polygon([(a * p.s, b * p.s) for a, b in pts_l + pts_r[::-1]], fill=col)
        p.d.ellipse(p._b(cx - br - e, yb - br * 0.95 - e, cx + br + e, yb + br * 1.1 + e), fill=col)

    for e, col in ((ow, p.oc), (0, jam)):
        for cx, cy, rx, ry in blobs:
            p.d.ellipse(p._b(cx - rx - e, cy - ry - e, cx + rx + e, cy + ry + e), fill=col)
        for d_ in drips:
            drip(*d_, e=e, col=col)
    # 윤기. 덩어리 위쪽에 긴 반사 하나, 긴 줄기에 짧은 반사, 방울마다 작은 점.
    # 반사가 없으면 잼이 아니라 붉은 페인트다
    shine = (255, 255, 255, 190)
    lp.ell(x + w - 13, y - 1.8, 3.8, 1.1, shine, outline=False)
    lp.line([(x + w - 6.4, y + 6), (x + w - 6.0, y + 12)], (255, 255, 255, 120), 0.9)
    for cx, _, yb, _, br in drips:
        lp.dot(cx - br * 0.35, yb - br * 0.3, br * 0.3, fill=shine)


def f_toast(t, bw, bh, first):
    f = [((-OW, -OW, bw + OW, bh + OW), ()),
         ((-OW, -OW, bw + OW, 16 + OW), ('top',))]
    if first:
        # 잼은 덩어리와 줄기가 모두 늘어나는 세로 줄보다 위에서 끝난다
        f.append(((bw - 26, -5.6, bw + 3.4, 22.5), ('inner', 'top')))
    return f


def d_sign(p, lp, x, y, w, h, first, ck, t):
    """나무 팻말. 네 귀퉁이에 못, 아래쪽에 판자 두께. 첫 장엔 땅에 박는 말뚝."""
    col = _c(t[ck])
    if first:
        p.rr(x + 12, y + h - 4, x + 20, y + h + 12, 1.5, hexc(t.get('post', '#9C6B3E')), ow=OW)
    p.rr(x, y, x + w, y + h, 3, hexc(_g().mix(col, t['char_outline'], 0.28)), ow=OW)
    p.d.rounded_rectangle(p._b(x, y, x + w, y + h - 3), radius=3 * p.s, fill=hexc(col))
    nail = hexc(t.get('nail', '#8A7A6A'))
    for nx, ny in ((x + 5, y + 5), (x + w - 5, y + 5), (x + 5, y + h - 7), (x + w - 5, y + h - 7)):
        p.dot(nx, ny, 1.7, fill=nail)
        lp.dot(nx - 0.5, ny - 0.5, 0.6, fill=(255, 255, 255, 170))


def f_sign(t, bw, bh, first):
    f = [((-OW, -OW, bw + OW, bh + OW), ()),
         ((0, bh - 6, bw, bh), ('bottom',)),
         ((3, 3, 7, 7), ('outer', 'top')), ((bw - 7, 3, bw - 3, 7), ('inner', 'top')),
         ((3, bh - 9, 7, bh - 5), ('outer', 'bottom')), ((bw - 7, bh - 9, bw - 3, bh - 5), ('inner', 'bottom'))]
    if first:
        f.append(((12 - OW, bh - 4, 20 + OW, bh + 12 + OW), ('outer', 'bottom')))
    return f


def d_panel(p, lp, x, y, w, h, first, ck, t):
    """우주선 판. 둥근 판 안쪽에 한 줄 더 두른다. 첫 장엔 안테나와 반짝이."""
    col = _c(t[ck])
    if first:
        p.line([(x + 14, y + 2), (x + 10, y - 9)], p.oc, 1.8)
        p.ell(x + 10, y - 10.5, 2.8, 2.8, hexc(t['accent']), ow=1.3)
    p.rr(x, y, x + w, y + h, 12, hexc(col), ow=OW)
    p.d.rounded_rectangle(p._b(x + 3.5, y + 3.5, x + w - 3.5, y + h - 3.5), radius=8.5 * p.s,
                          outline=hexc(_g().mix(col, t['char_outline'], 0.3)),
                          width=max(1, int(1.1 * p.s)))
    if first:
        cx, cy = x + w - 12, y - 2
        q = 1.5
        pts = [(cx, cy - 5.5), (cx + q, cy - q), (cx + 5.5, cy), (cx + q, cy + q),
               (cx, cy + 5.5), (cx - q, cy + q), (cx - 5.5, cy), (cx - q, cy - q)]
        p.poly(pts, hexc(t.get('star', '#FFD84D')), ow=1.1)


def f_panel(t, bw, bh, first):
    f = [((-OW, -OW, bw + OW, bh + OW), ())]
    if first:
        f += [((5, -15, 16, 2), ('outer', 'top')),
              ((bw - 19, -9, bw - 5, 5), ('inner', 'top'))]
    return f


def d_leaf(p, lp, x, y, w, h, first, ck, t):
    """잎. 바깥 위와 안쪽 아래 귀퉁이만 크게 둥글다. 첫 장엔 잎자루와 이슬 한 방울.

    잎맥은 넣지 않는다 — 몸통을 가로지르는 선은 취소선으로 읽힌다(젤리에서 겪었다).
    """
    R, r = 16, 4
    if first:
        stem = hexc(t.get('stem', '#5A9A5A'))
        pts = [(x + 8, y + h - 3), (x + 6, y + h + 5), (x + 3, y + h + 10)]
        p.line(pts, p.oc, 3.8)
        p.line(pts, stem, 1.8)
        p.poly([(x + 6.5, y + h + 5), (x + 11, y + h + 3), (x + 15.5, y + h + 6.5), (x + 10, y + h + 8.5)],
               stem, ow=1.1)

    def shape(e, col):
        p.d.rounded_rectangle(p._b(x - e, y - e, x + w + e, y + h + e), radius=(R + e) * p.s, fill=col)
        p.d.rounded_rectangle(p._b(x + w / 2, y - e, x + w + e, y + h / 2), radius=(r + e) * p.s, fill=col)
        p.d.rounded_rectangle(p._b(x - e, y + h / 2, x + w / 2, y + h + e), radius=(r + e) * p.s, fill=col)

    shape(OW, p.oc)
    shape(0, hexc(_c(t[ck])))
    if first:
        p.ell(x + w - 10, y + 5, 2.6, 3.2, hexc(t.get('dew', '#DFF3FF')), ow=1.1)
        lp.dot(x + w - 10.8, y + 3.8, 0.8, fill=(255, 255, 255, 230))


def f_leaf(t, bw, bh, first):
    f = [((-OW, -OW, bw + OW, bh + OW), ())]
    if first:
        f += [((1, bh - 5, 17, bh + 12), ('outer', 'bottom')),
              ((bw - 14, 0.5, bw - 6, 9.5), ('inner', 'top'))]
    return f


STYLES.update({
    'ticket': dict(bw=40, bh=44, radius=5, draw=d_ticket, features=f_ticket),
    'toast':  dict(bw=40, bh=44, radius=8, draw=d_toast, features=f_toast),
    'sign':   dict(bw=40, bh=44, radius=3, draw=d_sign, features=f_sign),
    'panel':  dict(bw=40, bh=44, radius=12, draw=d_panel, features=f_panel),
    'leaf':   dict(bw=40, bh=44, radius=16, draw=d_leaf, features=f_leaf),
})


def c_popcorn(p):
    """톡톡 — 팝콘 통. 줄무늬는 양 가장자리에만 둔다. 가운데까지 칠하면 36pt 에서 줄무늬만 읽힌다."""
    face = hexc(FACE)
    red, white, pop = hexc('#E8413B'), hexc('#FFFFFF'), hexc('#FFF4D6')
    puffs = [(30, 38, 12), (50, 28, 14), (70, 38, 12), (40, 44, 11), (60, 44, 11)]
    for cx, cy, r in puffs:
        p.ell(cx, cy, r, r, pop, ow=4)
    for cx, cy, r in puffs:
        p.ell(cx, cy, r - 0.5, r - 0.5, pop, outline=False)
    p.poly([(16, 50), (84, 50), (74, 97), (26, 97)], white, ow=4.5)
    p.poly([(16, 50), (29, 50), (35, 97), (26, 97)], red, outline=False)
    p.poly([(71, 50), (84, 50), (74, 97), (65, 97)], red, outline=False)
    p.rr(12, 46, 88, 58, 4, red, ow=4)
    p.dot(41, 72, 5, fill=face)
    p.dot(59, 72, 5, fill=face)
    p.ell(33, 81, 5, 3, hexc('#FFA8A8'), outline=False)
    p.ell(67, 81, 5, 3, hexc('#FFA8A8'), outline=False)
    p.arc((45, 73, 55, 84), 20, 160, w=3.5, fill=face)


def c_bread(p):
    """말랑 — 식빵 한 쪽."""
    face = hexc(FACE)
    crust, crumb = hexc('#D08A45'), hexc('#FFF1D2')
    parts = lambda e: [(10 - e, 8 - e, 90 + e, 52 + e, 22 + e), (16 - e, 30, 84 + e, 94 + e, 8 + e)]
    for e, col in ((4.5, p.oc), (0, crust), (-7, crumb)):
        for x0, y0, x1, y1, r in parts(e):
            p.d.rounded_rectangle(p._b(x0, y0, x1, y1), radius=max(1, r) * p.s, fill=col)
    p.dot(38, 56, 5, fill=face)
    p.dot(62, 56, 5, fill=face)
    p.ell(28, 66, 6.5, 4, hexc('#FFB38A'), outline=False)
    p.ell(72, 66, 6.5, 4, hexc('#FFB38A'), outline=False)
    p.arc((44, 57, 56, 69), 20, 160, w=3.5, fill=face)


def c_flame(p):
    """타닥 — 장작 위의 모닥불. 얼굴은 안쪽 노란 불꽃에 둔다."""
    face = hexc(FACE)
    orange, yellow, log = hexc('#FF8A3D'), hexc('#FFD45A'), hexc('#9A6238')
    tri = [(22, 60), (50, 4), (78, 60)]
    p.ell(50, 62, 28, 26, orange, ow=4.5)
    p.poly(tri, orange, ow=4.5)
    p.ell(50, 62, 28, 26, orange, outline=False)
    p.ell(50, 64, 18, 17, yellow, outline=False)
    p.poly([(32, 62), (50, 26), (68, 62)], yellow, outline=False)
    for pts in ([(10, 82), (82, 72), (86, 84), (14, 96)], [(90, 82), (18, 72), (14, 84), (86, 96)]):
        p.poly(pts, log, ow=4)
    p.dot(42, 60, 4.5, fill=face)
    p.dot(58, 60, 4.5, fill=face)
    p.arc((45, 61, 55, 71), 20, 160, w=3.5, fill=face)


def c_saturn(p):
    """링링 — 고리 두른 행성. 고리는 뒤 반쪽을 먼저, 앞 반쪽을 얼굴 아래로 나중에 긋는다."""
    face = hexc(FACE)
    ring, body = hexc('#B9A6FF'), hexc('#FFC98A')
    box = (4, 44, 96, 80)
    p.arc(box, 180, 360, w=11, fill=p.oc)
    p.arc((5.5, 45.5, 94.5, 78.5), 180, 360, w=6, fill=ring)
    p.ell(50, 50, 31, 31, body, ow=4.5)
    p.arc(box, 0, 180, w=11, fill=p.oc)
    p.arc((5.5, 45.5, 94.5, 78.5), 0, 180, w=6, fill=ring)
    p.dot(39, 46, 5, fill=face)
    p.dot(61, 46, 5, fill=face)
    p.ell(30, 56, 5.5, 3.5, hexc('#FF9C7A'), outline=False)
    p.ell(70, 56, 5.5, 3.5, hexc('#FF9C7A'), outline=False)
    p.arc((45, 47, 55, 58), 20, 160, w=3.5, fill=face)


def c_cactus(p):
    """뾰족 — 화분에 심은 선인장. 머리에 꽃 한 송이."""
    face = hexc(FACE)
    green, pot, rim = hexc('#6CC57C'), hexc('#E07A4F'), hexc('#F09062')
    parts = [(30, 18, 70, 76, 18), (10, 32, 26, 56, 8), (18, 46, 36, 57, 5),
             (74, 24, 90, 48, 8), (64, 38, 82, 49, 5)]
    for x0, y0, x1, y1, r in parts:
        p.d.rounded_rectangle(p._b(x0 - 4.5, y0 - 4.5, x1 + 4.5, y1 + 4.5), radius=(r + 4.5) * p.s, fill=p.oc)
    for x0, y0, x1, y1, r in parts:
        p.d.rounded_rectangle(p._b(x0, y0, x1, y1), radius=r * p.s, fill=green)
    for a in range(0, 360, 72):
        p.ell(50 + math.cos(math.radians(a)) * 5, 15 + math.sin(math.radians(a)) * 5, 4, 4,
              hexc('#FF8FB1'), ow=2)
    p.dot(50, 15, 3, fill=hexc('#FFD45A'))
    p.poly([(26, 74), (74, 74), (68, 97), (32, 97)], pot, ow=4.5)
    p.rr(22, 68, 78, 80, 3, rim, ow=4)
    p.dot(41, 44, 4.8, fill=face)
    p.dot(59, 44, 4.8, fill=face)
    p.ell(35, 54, 5, 3, hexc('#FFA8A8'), outline=False)
    p.ell(65, 54, 5, 3, hexc('#FFA8A8'), outline=False)
    p.arc((45, 46, 55, 56), 20, 160, w=3.5, fill=face)


CHARS.update({'popcorn': c_popcorn, 'bread': c_bread, 'flame': c_flame,
              'saturn': c_saturn, 'cactus': c_cactus})


# --- 네온사인: 이중관·간판·전극·말꼬리 ---------------------------------------
# 몸통은 어둡게 두고 테두리가 빛나는 유리관이 된다. 관 한가운데는 하얗게 달아오르고, 관 색이
# 몸통 안쪽으로 번진다. 바깥 글로우는 재질로 고른다(tools/glow.py) — 관은 tube(강한 블룸),
# 간판은 sign(아래로 떨어지는 빛).
#
# 관은 몸통 모양의 가장자리를 가운데에 둔 띠로 만든다. 모양을 그대로 따라 휘므로 꼬리까지
# 이어진 말풍선도 관 하나로 두를 수 있다.

NEON_TW = 2.6                       # 관 굵기(pt)
NEON_BODY = (12, 8, 16, 215)        # 관 안쪽 몸통. 뒤 벽이 살짝 비친다


def _neon_blank(p):
    return Image.new('L', p.img.size, 0)


def _neon_rr(p, x0, y0, x1, y1, r):
    m = _neon_blank(p)
    ImageDraw.Draw(m).rounded_rectangle(p._b(x0, y0, x1, y1), radius=r * p.s, fill=255)
    return m


def _neon_band(m, px):
    """모양의 가장자리를 가운데에 둔 띠."""
    k = max(3, int(round(px)) | 1)
    return ImageChops.subtract(m.filter(ImageFilter.MaxFilter(k)), m.filter(ImageFilter.MinFilter(k)))


def _neon_over(img, rgb, alpha):
    lay = Image.new('RGBA', img.size, tuple(rgb) + (255,))
    lay.putalpha(alpha)
    img.alpha_composite(lay)


def _neon(p, shape, col, tw=NEON_TW, fill=None, cut=None):
    """shape 가장자리에 네온관을 두른다. cut 은 관이 끊긴 자리다."""
    s = p.s
    c = hexc(col)[:3]
    if fill:
        _neon_over(p.img, fill[:3], shape.point(lambda v: v * fill[3] // 255))
    tube = _neon_band(shape, tw * s).filter(ImageFilter.GaussianBlur(0.5))
    if cut is not None:
        tube = ImageChops.subtract(tube, cut)
    # 관에서 번진 빛이 몸통 안쪽을 물들인다
    spill = ImageChops.multiply(tube.filter(ImageFilter.GaussianBlur(3.2 * s)), shape)
    _neon_over(p.img, c, spill.point(lambda v: v * 130 // 255))
    _neon_over(p.img, c, tube)
    core = _neon_band(shape, tw * 0.38 * s).filter(ImageFilter.GaussianBlur(0.4))
    if cut is not None:
        core = ImageChops.subtract(core, cut)
    _neon_over(p.img, hexc(_g().glow_tint(col, 0.72))[:3], core)


def d_neon_double(p, lp, x, y, w, h, first, ck, t):
    """이중관. 바깥 굵은 관 안에 가는 관이 한 줄 더 돈다. 첫 장엔 네온 별."""
    col = _c(t[ck])
    _neon(p, _neon_rr(p, x, y, x + w, y + h, 16), col, fill=NEON_BODY)
    _neon(p, _neon_rr(p, x + 5, y + 5, x + w - 5, y + h - 5, 11), col, tw=1.5)
    if first:
        cx, cy, R, r = x + w - 10, y - 4, 7, 3
        m = _neon_blank(p)
        pts = [(cx + math.cos(math.radians(-90 + i * 36)) * (R if i % 2 == 0 else r),
                cy + math.sin(math.radians(-90 + i * 36)) * (R if i % 2 == 0 else r)) for i in range(10)]
        ImageDraw.Draw(m).polygon([(a * p.s, b * p.s) for a, b in pts], fill=255)
        _neon(p, m, col, tw=1.6, fill=(12, 8, 16, 255))


def f_neon_double(t, bw, bh, first):
    f = [((-NEON_TW, -NEON_TW, bw + NEON_TW, bh + NEON_TW), ())]
    if first:
        f.append(((bw - 18.5, -12.5, bw - 1.5, 4), ('inner', 'top')))
    return f


def d_neon_sign(p, lp, x, y, w, h, first, ck, t):
    """간판. 어두운 금속 판에 네온을 박고 모서리에 볼트. 첫 장은 사슬에 매달린다."""
    col = _c(t[ck])
    if first:
        for cx in (x + 10, x + w - 10):
            for k in range(3):
                yy = y - 13.5 + k * 4.4
                p.d.ellipse(p._b(cx - 1.6, yy, cx + 1.6, yy + 5.4), outline=(110, 104, 118, 255),
                            width=max(1, int(1.0 * p.s)))
    p.rr(x, y, x + w, y + h, 5, hexc('#18141D'), ow=1.4, oc=hexc('#2E2836'))
    p.rect(x + 1, y + 0.6, x + w - 1, y + 1.4, (70, 64, 78, 255))
    _neon(p, _neon_rr(p, x + 5, y + 5, x + w - 5, y + h - 5, 6), col, tw=2.2)
    for bx, by in ((x + 2.5, y + 2.5), (x + w - 2.5, y + 2.5),
                   (x + 2.5, y + h - 2.5), (x + w - 2.5, y + h - 2.5)):
        p.dot(bx, by, 1.1, fill=hexc('#5A5462'))


def f_neon_sign(t, bw, bh, first):
    f = [((-1.4, -1.4, bw + 1.4, bh + 1.4), ()),
         ((1, 1, 4, 4), ('outer', 'top')), ((bw - 4, 1, bw - 1, 4), ('inner', 'top')),
         ((1, bh - 4, 4, bh - 1), ('outer', 'bottom')), ((bw - 4, bh - 4, bw - 1, bh - 1), ('inner', 'bottom'))]
    if first:
        f += [((7.5, -14, 12.5, 1), ('outer', 'top')), ((bw - 12.5, -14, bw - 7.5, 1), ('inner', 'top'))]
    return f


def d_neon_electrode(p, lp, x, y, w, h, first, ck, t):
    """전극. 실제 네온관처럼 바깥 아래 귀퉁이에서 관이 끊기고 양 끝에 전극 캡이 있다.
    첫 장엔 전극에서 전선이 늘어진다."""
    col = _c(t[ck])
    cut = _neon_blank(p)
    ImageDraw.Draw(cut).rectangle(p._b(x + 8, y + h - 6, x + 16, y + h + 6), fill=255)
    _neon(p, _neon_rr(p, x, y, x + w, y + h, 12), col, fill=NEON_BODY, cut=cut)
    if first:
        p.line([(x + 16, y + h + 1.5), (x + 17.5, y + h + 8), (x + 23, y + h + 13)], (14, 14, 16, 255), 1.6)
    for ex in (x + 8, x + 16):
        p.rr(ex - 1.9, y + h - 2.5, ex + 1.9, y + h + 2.5, 1, hexc('#26262B'), ow=0.8, oc=hexc('#08080A'))
        p.rect(ex - 1.2, y + h - 2.0, ex - 0.6, y + h + 2.0, (110, 110, 118, 255))


def f_neon_electrode(t, bw, bh, first):
    f = [((-NEON_TW, -NEON_TW, bw + NEON_TW, bh + NEON_TW), ()),
         ((5, bh - 4, 19, bh + 4), ('outer', 'bottom'))]
    if first:
        f.append(((14, bh, 24.5, bh + 14), ('outer', 'bottom')))
    return f


def d_neon_speech(p, lp, x, y, w, h, first, ck, t):
    """말꼬리. 첫 장은 꼬리까지 관 하나로 이어진다."""
    shape = _neon_rr(p, x, y, x + w, y + h, 18)
    if first:
        pts = [(x + 12, y + h - 6), (x + 27, y + h - 2), (x + 1, y + h + 12)]
        ImageDraw.Draw(shape).polygon([(a * p.s, b * p.s) for a, b in pts], fill=255)
    _neon(p, shape, _c(t[ck]), fill=NEON_BODY)


def f_neon_speech(t, bw, bh, first):
    f = [((-NEON_TW, -NEON_TW, bw + NEON_TW, bh + NEON_TW), ())]
    if first:
        f.append(((-1.5, bh - 8, 28.5, bh + 13.5), ('outer', 'bottom')))
    return f


STYLES.update({
    'neon_double':    dict(bw=40, bh=44, radius=16, draw=d_neon_double, features=f_neon_double),
    'neon_sign':      dict(bw=40, bh=44, radius=6, draw=d_neon_sign, features=f_neon_sign),
    'neon_electrode': dict(bw=40, bh=44, radius=12, draw=d_neon_electrode, features=f_neon_electrode),
    'neon_speech':    dict(bw=40, bh=44, radius=18, draw=d_neon_speech, features=f_neon_speech),
})


# --- 네온사인 v4: 팔각·꺾쇠·밑줄·두 가닥 --------------------------------------
# 위 넷이 전부 둥근 네모를 관으로 두른 모양이라, 여기는 관이 도는 길 자체를 바꿨다.
# 관이 끊기거나 꺾이는 자리는 전부 모서리 가까이에 두고 소품으로 알린다 — 곧은 변 한가운데서
# 끊기면 늘어나는 줄이 그 틈을 지나 틈이 말 길이만큼 벌어진다.

NEON_FAINT = 70                     # 불 꺼진 관. 몸통 경계만 알려 준다
NEON_ARM = 12                       # 꺾쇠 한 팔 길이


def _neon_poly(p, pts):
    m = _neon_blank(p)
    ImageDraw.Draw(m).polygon([(a * p.s, b * p.s) for a, b in pts], fill=255)
    return m


def _neon_faint(p, shape, col):
    _neon_over(p.img, hexc(col)[:3], _neon_band(shape, 1.0 * p.s).point(lambda v: v * NEON_FAINT // 255))


def _neon_keep(p, boxes):
    """boxes 밖을 전부 덮는 cut. 관을 이 칸들 안에만 남긴다."""
    m = Image.new('L', p.img.size, 255)
    dm = ImageDraw.Draw(m)
    for b in boxes:
        dm.rectangle(p._b(*b), fill=0)
    return m


def d_neon_octagon(p, lp, x, y, w, h, first, ck, t):
    """팔각. 모서리를 비스듬히 깎은 관. 첫 장엔 바깥 위에 번개."""
    col, c = _c(t[ck]), 9
    _neon(p, _neon_poly(p, [(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c),
                            (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)]),
          col, fill=NEON_BODY)
    if first:
        z = [(0.15, -1.0), (-0.35, 0.05), (0.05, 0.05), (-0.2, 1.0), (0.45, -0.15), (0.05, -0.15)]
        _neon(p, _neon_poly(p, [(x + 6 + a * 6, y - 4 + b * 6) for a, b in z]), col, tw=1.4,
              fill=(12, 8, 16, 255))


def f_neon_octagon(t, bw, bh, first):
    f = [((-NEON_TW, -NEON_TW, bw + NEON_TW, bh + NEON_TW), ())]
    if first:
        f.append(((-1.5, -11.5, 12.5, 3.5), ('outer', 'top')))
    return f


def d_neon_bracket(p, lp, x, y, w, h, first, ck, t):
    """꺾쇠. 몸통은 불 꺼진 관이고 네 모서리만 불이 들어온다. 첫 장엔 위에 점 셋."""
    col, a, g = _c(t[ck]), NEON_ARM, 4
    shape = _neon_rr(p, x, y, x + w, y + h, 8)
    _neon_faint(p, shape, col)
    keep = _neon_keep(p, [(x - g, y - g, x + a, y + a), (x + w - a, y - g, x + w + g, y + a),
                          (x - g, y + h - a, x + a, y + h + g), (x + w - a, y + h - a, x + w + g, y + h + g)])
    _neon(p, shape, col, fill=NEON_BODY, cut=keep)
    if first:
        for i in range(3):
            m = _neon_blank(p)
            cx = x + 5 + i * 6
            ImageDraw.Draw(m).ellipse(p._b(cx - 1.8, y - 8.5, cx + 1.8, y - 4.9), fill=255)
            _neon_over(p.img, hexc(col)[:3], m.filter(ImageFilter.GaussianBlur(0.4 * p.s)))


def f_neon_bracket(t, bw, bh, first):
    a, g = NEON_ARM, NEON_TW
    f = [((-g, -g, bw + g, bh + g), ()),
         ((-g, -g, a, a), ('outer', 'top')), ((bw - a, -g, bw + g, a), ('inner', 'top')),
         ((-g, bh - a, a, bh + g), ('outer', 'bottom')), ((bw - a, bh - a, bw + g, bh + g), ('inner', 'bottom'))]
    if first:
        f.append(((2.5, -9.5, 19.5, -4), ('outer', 'top')))
    return f


def d_neon_underline(p, lp, x, y, w, h, first, ck, t):
    """밑줄. 아래변만 불이 들어오고 양끝이 모서리를 따라 위로 말린다. 첫 장엔 바깥 위에 하트."""
    col = _c(t[ck])
    shape = _neon_rr(p, x, y, x + w, y + h, 14)
    _neon_faint(p, shape, col)
    _neon(p, shape, col, fill=NEON_BODY, cut=_neon_keep(p, [(x - 5, y + h - 10, x + w + 5, y + h + 5)]))
    if first:
        pts = []
        for i in range(40):
            k = 2 * math.pi * i / 40
            pts.append((x + 7 + 16 * math.sin(k) ** 3 * 0.33,
                        y - 3 - (13 * math.cos(k) - 5 * math.cos(2 * k) - 2 * math.cos(3 * k)
                                 - math.cos(4 * k)) * 0.33))
        _neon(p, _neon_poly(p, pts), col, tw=1.4, fill=(12, 8, 16, 255))


def f_neon_underline(t, bw, bh, first):
    g = NEON_TW
    f = [((-g, -g, bw + g, bh + g), ()),
         ((-g, bh - 12, 14, bh + g), ('outer', 'bottom')), ((bw - 14, bh - 12, bw + g, bh + g), ('inner', 'bottom'))]
    if first:
        f.append(((0, -10, 14, 4), ('outer', 'top')))
    return f


def d_neon_split(p, lp, x, y, w, h, first, ck, t):
    """두 가닥. 위·바깥은 말풍선 색, 아래·안쪽은 셋째 색 관이다. 안쪽 위와 바깥 아래 모서리 곁의
    두 틈을 잇는 선으로 가른다 — 늘어나는 줄에서 위변은 늘 한쪽, 아래변은 늘 다른 쪽에 걸리므로
    말이 길어져도 반반이 유지된다. 첫 장엔 안쪽 위 틈에서 불꽃이 튄다."""
    col, third = _c(t[ck]), t.get('neon_third', '#B45CFF')
    shape = _neon_rr(p, x, y, x + w, y + h, 14)
    ga, gb, gap, far = (x + w - 14, y), (x + 14, y + h), 2.5, 1000
    dx, dy = gb[0] - ga[0], gb[1] - ga[1]
    a1, a2 = (ga[0] - dx * 3, ga[1] - dy * 3), (gb[0] + dx * 3, gb[1] + dy * 3)   # 가르는 선을 늘인 두 끝
    upper = _neon_poly(p, [(a1[0] - gap, a1[1]), (a2[0] - gap, a2[1]), (x - far, y + far), (x - far, y - far)])
    lower = _neon_poly(p, [(a1[0] + gap, a1[1]), (x + far, y - far), (x + far, y + far), (a2[0] + gap, a2[1])])
    _neon_over(p.img, NEON_BODY[:3], shape.point(lambda v: v * NEON_BODY[3] // 255))
    _neon(p, shape, col, cut=ImageChops.invert(upper))
    _neon(p, shape, third, cut=ImageChops.invert(lower))
    if first:
        spark = hexc(_g().glow_tint(third, 0.6))
        for ang, ln in ((-60, 5), (-105, 4), (-20, 4)):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            p.line([(ga[0] + ca * 2.5, ga[1] + sa * 2.5), (ga[0] + ca * (2.5 + ln), ga[1] + sa * (2.5 + ln))],
                   spark, 1.0)


def f_neon_split(t, bw, bh, first):
    g = NEON_TW
    f = [((-g, -g, bw + g, bh + g), ()),
         ((bw - 19, -g, bw + g, 8), ('inner', 'top')), ((-g, bh - 8, 19, bh + g), ('outer', 'bottom'))]
    if first:
        f.append(((bw - 22, -10, bw - 6, 2), ('inner', 'top')))
    return f


STYLES.update({
    'neon_octagon':   dict(bw=40, bh=44, radius=10, draw=d_neon_octagon, features=f_neon_octagon),
    'neon_bracket':   dict(bw=40, bh=44, radius=8, draw=d_neon_bracket, features=f_neon_bracket),
    'neon_underline': dict(bw=40, bh=44, radius=14, draw=d_neon_underline, features=f_neon_underline),
    'neon_split':     dict(bw=40, bh=44, radius=14, draw=d_neon_split, features=f_neon_split),
})


def p_neon(t, idx, px):
    """네온사인 기본 프로필. 어두운 벽돌 조각 위에 하트·별·초승달 네온관 하나.

    세 장이 하트는 보낸 색, 별은 받은 색, 초승달은 벽 낙서의 셋째 색이다. 목록 화면에서 가장 많이
    반복되는 그림이라, 색만 바꾼 기본 사람 모양일 때는 목록이 테마와 따로 놀았다.
    36pt 에서 읽혀야 해서 관을 굵게(폭의 7.5%) 두고 모양은 윤곽이 단순한 것만 쓴다.
    """
    import scenes
    g = _g()
    k = 3
    S = px * k
    img = Image.new('RGB', (S, S), (22, 14, 18))
    d = ImageDraw.Draw(img)
    bh = S / 6
    mortar = (34, 22, 26)
    for j in range(7):                                   # 벽돌 줄눈. 아주 옅게
        y = j * bh
        d.line([(0, y), (S, y)], fill=mortar, width=max(1, S // 90))
        off = S / 6 if j % 2 else 0
        for i in range(4):
            x = off + i * S / 3
            d.line([(x, y), (x, y + bh)], fill=mortar, width=max(1, S // 90))
    kind = ('heart', 'star', 'moon')[idx % 3]
    col = (_c(t['send']), _c(t['recv']), t.get('neon_third', '#B45CFF'))[idx % 3]
    lay = Image.new('RGB', (S, S))
    core = Image.new('RGB', (S, S))
    ld, cd = ImageDraw.Draw(lay), ImageDraw.Draw(core)
    cx = S / 2 + (S * 0.04 if kind == 'moon' else 0)
    for line in scenes._neon_doodle(kind, cx, S / 2 + S * 0.02, S * 0.3):
        ld.line(line, fill=g.rgb(col), width=int(S * 0.075), joint='curve')
        cd.line(line, fill=g.rgb(g.glow_tint(col, 0.75)), width=int(S * 0.028), joint='curve')
    halo = lay.filter(ImageFilter.GaussianBlur(S * 0.07)).point(lambda v: min(255, int(v * 1.7)))
    img = ImageChops.screen(img, halo)
    img = ImageChops.screen(img, lay)
    img = ImageChops.screen(img, core)
    return img.resize((px, px), Image.LANCZOS).convert('RGBA')


PROFILES['neon'] = p_neon


def p_neonzoo(t, idx, px):
    """네온 동물 계열의 기본 프로필. 그 계열 식구 세 마리를 네온관으로 하나씩.

    배경(scenes.neonbg)과 같은 좌표를 쓴다(tools/zoo.py) — 채팅방 벽에 걸린 동물이 목록에서도
    같은 동물이라야 한 테마로 읽힌다. 벽돌 대신 빈 어둠을 깔아 v6~ 의 배경과 결을 맞춘다.

    36pt 에서 읽혀야 해서 관을 p_neon 과 비슷한 굵기로 둔다. 동물은 세로로 긴 것(해마·펭귄)과
    옆으로 넓은 것(고래·나비)이 섞여 있어 한 크기로 박으면 넓은 것이 칸 밖으로 나간다.
    그래서 선이 차지하는 범위를 재서 칸에 맞춘다.
    """
    import zoo
    g = _g()
    k = 3
    S = px * k
    img = Image.new('RGB', (S, S), (10, 9, 18))
    names = t.get('zoo') or ('jelly', 'owl', 'butterfly')
    col = (_c(t['send']), _c(t['recv']), t.get('neon_third', '#FFD23F'))[idx % 3]
    lines, dots = zoo.paths(names[idx % 3])

    xs = [p[0] for ln in lines for p in ln] + [x for x, _, _ in dots]
    ys = [p[1] for ln in lines for p in ln] + [y for _, y, _ in dots]
    span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
    cx0, cy0 = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    R = S * 0.36 / (span / 2)

    lay = Image.new('RGB', (S, S))
    core = Image.new('RGB', (S, S))
    ld, cd = ImageDraw.Draw(lay), ImageDraw.Draw(core)

    def P(x, y):
        return (S / 2 + (x - cx0) * R, S / 2 + (y - cy0) * R)

    for line in lines:
        pts = [P(x, y) for x, y in line]
        ld.line(pts, fill=g.rgb(col), width=max(2, int(S * 0.055)), joint='curve')
        cd.line(pts, fill=g.rgb(g.glow_tint(col, 0.75)), width=max(1, int(S * 0.020)), joint='curve')
    for x, y, r in dots:
        ex, ey = P(x, y)
        rr = r * R
        ld.ellipse([ex - rr, ey - rr, ex + rr, ey + rr], fill=g.rgb(col))
        cd.ellipse([ex - rr * .55, ey - rr * .55, ex + rr * .55, ey + rr * .55],
                   fill=g.rgb(g.glow_tint(col, 0.75)))
    img = ImageChops.screen(img, lay.filter(ImageFilter.GaussianBlur(S * 0.07)).point(
        lambda v: min(255, int(v * 1.7))))
    img = ImageChops.screen(img, lay)
    img = ImageChops.screen(img, core)
    return img.resize((px, px), Image.LANCZOS).convert('RGBA')


PROFILES['neonzoo'] = p_neonzoo


# --- 도트 모험: RPG 대화창 ---------------------------------------------------
# 모서리를 한 칸씩 계단으로 깎은 네모 창. 바깥 테두리 한 칸, 안쪽에 가는 테 한 줄. 좌표는 전부
# 정수 pt 로 두고 끝 픽셀을 빼서 칠한다 — 반 픽셀이 걸리면 계단 경계가 번져 도트로 안 읽힌다.

RPG_B = 2           # 도트 한 칸(pt)


def _px_rect(p, x0, y0, x1, y1, col):
    p.d.rectangle([round(x0 * p.s), round(y0 * p.s), round(x1 * p.s) - 1, round(y1 * p.s) - 1], fill=col)


def _unit(t):
    """도트 한 칸(pt). pixel_unit 을 안 적으면 예전 2pt."""
    return t.get('pixel_unit', RPG_B)


def d_rpg(p, lp, x, y, w, h, first, ck, t):
    """대화창. 첫 장엔 안쪽 아래에 ▼ 커서 — 말이 더 남았다는 RPG 의 표시다.

    전부 도트 한 칸(B) 단위로 그린다. 테두리 한 칸, 모서리 한 칸 계단, 안쪽 테 반 칸.
    pixel_shadow 면 아래에만 한 칸 그림자를 깐다 — 오른쪽까지 깔면 보낸 쪽 장을 뒤집을 때
    그림자도 뒤집혀 한 화면에 빛이 둘이 된다.
    """
    B = _unit(t)
    col = _c(t[ck])
    fill, oc = hexc(col), p.oc
    rim = hexc(t.get('win_rim') or _g().mix(col, t['char_outline'], 0.5))
    if t.get('pixel_shadow'):
        _px_rect(lp, x + B, y + h, x + w - B, y + h + B, (0, 0, 0, 90))
    _px_rect(p, x + B, y, x + w - B, y + h, oc)
    _px_rect(p, x, y + B, x + w, y + h - B, oc)
    if B >= 4:
        _px_rect(p, x + B, y + B, x + w - B, y + h - B, fill)
    else:
        _px_rect(p, x + 2 * B, y + B, x + w - 2 * B, y + h - B, fill)
        _px_rect(p, x + B, y + 2 * B, x + w - B, y + h - 2 * B, fill)
    k, rw = B + B // 2, max(1, B // 2)                 # 안쪽 테는 테두리 안으로 반 칸 떨어져 반 칸 굵기
    for bx in ((x + k, y + k, x + w - k, y + k + rw), (x + k, y + h - k - rw, x + w - k, y + h - k),
               (x + k, y + k, x + k + rw, y + h - k), (x + w - k - rw, y + k, x + w - k, y + h - k)):
        _px_rect(p, *bx, rim)
    if first:
        cx, top, e = x + w - 3 * B - 6, y + h - B, max(1, B // 2)
        acc = hexc(t['accent'])
        rows = ((-2, 3), (-1, 2), (0, 1))              # 도트 칸 단위
        for i, (a, b) in enumerate(rows):              # 테두리 먼저 반 칸 크게
            _px_rect(p, cx + a * B - e, top + i * B - e, cx + b * B + e, top + (i + 1) * B + e, oc)
        for i, (a, b) in enumerate(rows):
            _px_rect(p, cx + a * B, top + i * B, cx + b * B, top + (i + 1) * B, acc)


def f_rpg(t, bw, bh, first):
    B = _unit(t)
    e = max(1, B // 2)
    f = [((0, 0, bw, bh + (B if t.get('pixel_shadow') else 0)), ())]
    if first:
        f.append(((bw - 5 * B - 6 - e, bh - B - e, bw - 6 + e, bh + 2 * B + e), ('inner', 'bottom')))
    return f


# 테두리 한 칸 + 틈 반 칸 + 안쪽 테 반 칸 = 두 칸. 그 바깥에서 늘어나야 테가 옆으로 안 번진다
STYLES['rpg'] = dict(bw=40, bh=44, radius=lambda t: 2 * _unit(t) + 1, draw=d_rpg, features=f_rpg)

# 16 칸 도트 보물상자. 한 글자가 한 칸이다. 가장자리 한 줄은 비워 둔다 — 프로필 칸이 둥글게 잘린다
CHEST = (
    '................',
    '................',
    '...oooooooooo...',
    '..oWWWWWWWWWWo..',
    '.oWwwwwwwwwwwwo.',
    '.owwwwwwwwwwwwo.',
    '.oggggggggggggo.',
    '.ooooooyyoooooo.',
    '.owwwwoyyowwwwo.',
    '.owwwwwoowwwwwo.',
    '.owKKwwwwwwKKwo.',
    '.owKKwwwwwwKKwo.',
    '.owwwwwmmwwwwwo.',
    '.oggggggggggggo.',
    '.oooooooooooooo.',
    '................',
)


FROG = (
    '................',
    '..ooo......ooo..',
    '.oWWWo....oWWWo.',
    '.oWKWooooooWKWo.',
    '.oWWWoGGGGoWWWo.',
    '.oGGGGGGGGGGGGo.',
    '.oGGGGGGGGGGGGo.',
    '.oGGoGGGGGGoGGo.',
    '.oGGGooooooGGGo.',
    '.oGGGGGGGGGGGGo.',
    '..oGGggggggGGo..',
    '.oGggggggggggGo.',
    '.ooGGggggggGGoo.',
    '..oooooooooooo..',
    '................',
    '................',
)

FLOPPY = (
    '................',
    '.oooooooooooooo.',
    '.obbSSSSSSSbbbo.',
    '.obbSSSSkSSbbbo.',
    '.obbSSSSkSSbbbo.',
    '.obbSSSSSSSbbbo.',
    '.obbbbbbbbbbbbo.',
    '.obLLLLLLLLLLbo.',
    '.obLKKLLLLKKLbo.',
    '.obLKKLLLLKKLbo.',
    '.obLLLLLLLLLLbo.',
    '.obLLLLmmLLLLbo.',
    '.obLLLLLLLLLLbo.',
    '.obbbbbbbbbbbbo.',
    '.oooooooooooooo.',
    '................',
)

TURNIP = (
    '................',
    '......l..l......',
    '.....lLl.lLl....',
    '......lLlLl.....',
    '.......lLl......',
    '.....oooooo.....',
    '...ooWWWWWWoo...',
    '..oWWWWWWWWWWo..',
    '.oWWKKWWWWKKWWo.',
    '.oWWKKWWWWKKWWo.',
    '.oPWWWWmmWWWWPo.',
    '.oppWWWWWWWWppo.',
    '..oppppppppppo..',
    '....oppppppo....',
    '......oppo......',
    '................',
)

# 스프라이트 이름 -> (16 칸 그림, 글자 -> 색). '@키' 는 테마 값을 쓴다 — 액정처럼 캐릭터도 테마 색으로 칠할 때
SPRITES = {
    'chest': (CHEST, {'o': '@char_outline', 'w': '#B7742F', 'W': '#D9924A', 'g': '#FFD24A',
                      'y': '#FFF1A8', 'K': FACE, 'm': '#6B3A12'}),
    'frog': (FROG, {'o': '@char_outline', 'K': '@char_outline', 'G': '@sprite_mid',
                    'g': '@sprite_light', 'W': '@sprite_hi'}),
    'floppy': (FLOPPY, {'o': '@char_outline', 'b': '@accent', 'S': '#C9CED6', 'k': '#3A3F4A',
                        'L': '#FFFFFF', 'K': FACE, 'm': '#E0707A'}),
    'turnip': (TURNIP, {'o': '@char_outline', 'l': '#3E8E3E', 'L': '#6CC46C', 'W': '#F7F2EA',
                        'p': '#B45CC8', 'P': '#FF9FB0', 'K': FACE, 'm': '#C2566A'}),
}


def p_sprite(t, idx, px):
    """도트 캐릭터 프로필. 16 칸을 정수 배로 키워 가운데에 둔다 — 소수 배로 키우면 칸 크기가 들쭉날쭉하다."""
    grid, colors = SPRITES[t['char']]
    if len(grid) != 16 or any(len(r) != 16 for r in grid):
        raise ValueError('%s: 스프라이트는 16 x 16 이어야 한다' % t['char'])
    pal = {k: hexc(t[v[1:]] if v.startswith('@') else v) for k, v in colors.items()}
    small = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for yy, row in enumerate(grid):
        for xx, ch in enumerate(row):
            if ch in pal:
                small.putpixel((xx, yy), pal[ch])
    n = max(1, px // 16)
    big = small.resize((16 * n, 16 * n), Image.NEAREST)
    img = Image.new('RGBA', (px, px), hexc(t['char_backs'][idx % 3]))
    img.alpha_composite(big, ((px - 16 * n) // 2, (px - 16 * n) // 2))
    return img


for _name in SPRITES:
    PROFILES[_name] = p_sprite


# --- 편안함: 수채화 · 수묵화 · 비 오는 창가 · 페이퍼컷 ----------------------------------------------
# 윤곽선 대신 재질로 모양을 낸다. 물감 테두리, 먹선과 낙관, 뿌연 유리, 그림자 진 종이. 전부 몸통 가장자리를
# 따라 고르게 두어 늘어나는 줄에서 뭉개지지 않게 하고, 소품은 첫 장의 모서리 칸에만 둔다.

def _shape_mask(p, x, y, w, h, r):
    m = Image.new('L', p.img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([x * p.s, y * p.s, (x + w) * p.s, (y + h) * p.s], radius=r * p.s, fill=255)
    return m


def _lay(p, m, color, alpha=255):
    lay = Image.new('RGBA', p.img.size, hexc(color)[:3] + (255,))
    lay.putalpha(m.point(lambda v: v * alpha // 255))
    p.img.alpha_composite(lay)


def d_wash(p, lp, x, y, w, h, first, ck, t):
    """물감으로 칠한 말풍선. 가장자리에 안료가 고여 진해진다. 첫 장엔 바깥 아래로 물감 방울 둘."""
    col = _c(t[ck])
    shapes = [(x, y, w, h, 12)]
    if first:
        shapes += [(x + 3, y + h + 2.5, 7, 7, 3.5), (x - 1.5, y + h + 10, 4, 4, 2)]
    for sx, sy, sw, sh, r in shapes:
        m = _shape_mask(p, sx, sy, sw, sh, r).filter(ImageFilter.GaussianBlur(0.5 * p.s))
        _lay(p, m, col)
        band = ImageChops.subtract(m, m.filter(ImageFilter.GaussianBlur(2.6 * p.s)))
        _lay(p, band, _g().mix(col, t['char_outline'], 0.65), 235)


def f_wash(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((-3, bh - 1, 12, bh + 16), ('outer', 'bottom')))
    return f


def d_hanji(p, lp, x, y, w, h, first, ck, t):
    """한지 조각에 가는 먹선. 첫 장엔 바깥 아래 모서리에 붉은 낙관.

    처음엔 붓이 들어간 획을 모서리에 그었는데 작은 갈고리로 보였다. 낙관은 작아도 무엇인지 읽힌다.
    """
    col = _c(t[ck])
    m = _shape_mask(p, x, y, w, h, 5)
    _lay(p, m, col)
    ring = ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(3 if p.s < 3 else 5)))
    _lay(p, ring, t['char_outline'], 190)
    if first:
        seal = t.get('seal', '#A85A4E')
        sx, sy = x - 3, y + h - 8
        sm = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(sm).rectangle([sx * p.s, sy * p.s, (sx + 8) * p.s, (sy + 9) * p.s], fill=255)
        _lay(p, sm, seal, 225)
        marks = Image.new('L', p.img.size, 0)
        md = ImageDraw.Draw(marks)
        for bx0, by0, bx1, by1 in ((1.8, 1.8, 3.6, 7.2), (4.6, 1.8, 6.2, 4.4), (4.6, 5.4, 6.2, 7.2)):
            md.rectangle([(sx + bx0) * p.s, (sy + by0) * p.s, (sx + bx1) * p.s, (sy + by1) * p.s], fill=255)
        _lay(p, marks, col, 150)


def f_hanji(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((-4, bh - 9, 6, bh + 2), ('outer', 'bottom')))
    return f


def d_frost(p, lp, x, y, w, h, first, ck, t):
    """김 서린 유리. 몸통이 살짝 비치고 위 가장자리에 빛이 걸린다. 첫 장엔 맺힌 물방울."""
    col = _c(t[ck])
    m = _shape_mask(p, x, y, w, h, 14)
    _lay(p, m, col, 222)
    _lay(p, ImageChops.subtract(m, _shape_mask(p, x, y + 1.2, w, h, 14)), '#FFFFFF', 70)
    if first:
        s = p.s
        cx, cy, r = x + 7, y + 1, 3.2
        dm = Image.new('L', p.img.size, 0)
        dd = ImageDraw.Draw(dm)
        dd.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=255)
        dd.polygon([((cx - r * 0.85) * s, (cy - r * 0.4) * s), ((cx + r * 0.85) * s, (cy - r * 0.4) * s),
                    (cx * s, (cy - r * 2.3) * s)], fill=255)
        _lay(p, dm.filter(ImageFilter.GaussianBlur(0.3 * s)), t['subtext'], 170)
        hl = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(hl).ellipse([(cx - 1.6) * s, (cy - 1.5) * s, (cx - 0.4) * s, (cy - 0.3) * s], fill=255)
        _lay(p, hl, '#FFFFFF', 220)


def f_frost(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((2, -7, 12, 5), ('outer', 'top')))
    return f


def d_cutpaper(p, lp, x, y, w, h, first, ck, t):
    """오린 종이 한 장. 아래로만 부드러운 그림자, 위 가장자리에 빛. 첫 장엔 안쪽 위 귀퉁이가 접힌다.

    그림자를 아래로만 두는 까닭은 보낸 쪽 장을 뒤집어도 빛 방향이 안 바뀌어서다.
    """
    col = _c(t[ck])
    s = p.s
    _lay(p, _shape_mask(p, x, y + 2.2, w, h, 9).filter(ImageFilter.GaussianBlur(1.6 * s)), t.get('paper_shadow', '#5C544B'), 75)
    m = _shape_mask(p, x, y, w, h, 9)
    cx, cy = x + w, y
    if first:
        ImageDraw.Draw(m).polygon([((cx - 11) * s, cy * s), (cx * s, cy * s), (cx * s, (cy + 11) * s)], fill=0)
    _lay(p, m, col)
    _lay(p, ImageChops.subtract(m, _shape_mask(p, x, y + 1, w, h, 9)), '#FFFFFF', 90)
    if first:
        fl = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(fl).polygon([((cx - 11) * s, cy * s), ((cx - 11) * s, (cy + 11) * s), (cx * s, (cy + 11) * s)], fill=255)
        fsh = Image.new('L', p.img.size, 0)
        fsh.paste(fl.filter(ImageFilter.GaussianBlur(1.2 * s)), (int(-0.8 * s), int(1.2 * s)))
        _lay(p, fsh, t.get('paper_shadow', '#5C544B'), 60)
        _lay(p, fl, _g().mix(col, t['char_outline'], 0.3))


def f_cutpaper(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 5), ())]
    if first:
        f.append(((bw - 13, -1, bw + 1, 14), ('inner', 'top')))
    return f


STYLES.update({
    'wash': dict(bw=40, bh=44, radius=16, draw=d_wash, features=f_wash),
    'hanji': dict(bw=40, bh=44, radius=7, draw=d_hanji, features=f_hanji),
    'frost': dict(bw=40, bh=44, radius=16, draw=d_frost, features=f_frost),
    'cutpaper': dict(bw=40, bh=44, radius=12, draw=d_cutpaper, features=f_cutpaper),
})


# --- 도트 액정 · 레트로 PC · 도트 농장 ----------------------------------------

def _notched(p, x, y, w, h, col, n, B):
    """모서리를 도트 n 칸 계단으로 깎은 네모. 한 칸은 B pt."""
    for i in range(n + 1):
        _px_rect(p, x + (n - i) * B, y + i * B, x + w - (n - i) * B, y + h - i * B, col)


def _frame(p, x, y, w, h, k, rw, col):
    """바깥에서 k 만큼 들어온 굵기 rw 의 네모 테."""
    for bx in ((x + k, y + k, x + w - k, y + k + rw), (x + k, y + h - k - rw, x + w - k, y + h - k),
               (x + k, y + k, x + k + rw, y + h - k), (x + w - k - rw, y + k, x + w - k, y + h - k)):
        _px_rect(p, *bx, col)


def _drop_shadow(lp, x, y, w, h, t):
    """아래로만 한 칸 그림자. 오른쪽까지 깔면 보낸 쪽 장을 뒤집을 때 그림자도 뒤집혀 빛이 둘이 된다."""
    if t.get('pixel_shadow'):
        B = _unit(t)
        _px_rect(lp, x + B, y + h, x + w - B, y + h + B, (0, 0, 0, 90))


def _body_box(t, bw, bh):
    return ((0, 0, bw, bh + (_unit(t) if t.get('pixel_shadow') else 0)), ())


def _dot_radius(t):
    """테두리 한 칸 + 틈 반 칸 + 안쪽 테 반 칸 = 두 칸. 그 바깥에서 늘어나야 테가 옆으로 안 번진다."""
    return 2 * _unit(t) + 1


HEART = ('.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...')


def d_lcd(p, lp, x, y, w, h, first, ck, t):
    """액정 칸. 바깥 테두리 한 칸, 반 칸 틈, 안쪽에 반 칸 테. 첫 장엔 바깥 위 모서리에 도트 하트."""
    B = _unit(t)
    c = max(1, B // 2)
    fill, oc = hexc(_c(t[ck])), p.oc
    _drop_shadow(lp, x, y, w, h, t)
    _notched(p, x, y, w, h, oc, 1, B)
    _px_rect(p, x + B, y + B, x + w - B, y + h - B, fill)
    _frame(p, x, y, w, h, B + c, c, oc)
    if first:
        hx, hy, e = x + c, y - 3 * c, 1
        cells = [(i, j) for j, row in enumerate(HEART) for i, ch in enumerate(row) if ch == 'X']
        for i, j in cells:
            _px_rect(p, hx + i * c - e, hy + j * c - e, hx + (i + 1) * c + e, hy + (j + 1) * c + e, oc)
        for i, j in cells:
            _px_rect(p, hx + i * c, hy + j * c, hx + (i + 1) * c, hy + (j + 1) * c, hexc(t['accent']))


def f_lcd(t, bw, bh, first):
    c = max(1, _unit(t) // 2)
    f = [_body_box(t, bw, bh)]
    if first:
        f.append(((c - 1, -3 * c - 1, 8 * c + 1, 3 * c + 1), ('outer', 'top')))
    return f


def d_window(p, lp, x, y, w, h, first, ck, t):
    """옛 컴퓨터 창. 첫 장엔 위에 제목 표시줄 — 바깥 끝에 점 둘, 안쪽 끝에 닫기 단추.

    가장자리 밝은 선은 사방에 같게 둔다. 왼쪽 위만 밝히면 보낸 쪽 장을 뒤집을 때 빛도 뒤집힌다.
    """
    B = _unit(t)
    c = max(1, B // 2)
    col = _c(t[ck])
    oc = p.oc
    _drop_shadow(lp, x, y, w, h, t)
    if first:
        _px_rect(p, x, y - 3 * B, x + w, y + B, oc)
        _px_rect(p, x + B, y - 2 * B, x + w - B, y, hexc(t['accent']))
        for k in (0, 1):
            dx = x + 2 * B + k * B
            _px_rect(p, dx, y - B - 1, dx + c, y - B + 1, hexc('#FFFFFF'))
        bx0, by0 = x + w - 4 * B, y - 2 * B
        bx1, by1 = bx0 + 2 * B, y
        _px_rect(p, bx0, by0, bx1, by1, oc)
        _px_rect(p, bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, hexc('#E8E8E8'))
        q = max(1, (2 * B - 2) // 3)
        for i, j in ((0, 0), (2, 0), (1, 1), (0, 2), (2, 2)):
            _px_rect(p, bx0 + 1 + i * q, by0 + 1 + j * q, bx0 + 1 + (i + 1) * q, by0 + 1 + (j + 1) * q, oc)
    _px_rect(p, x, y, x + w, y + h, oc)
    _px_rect(p, x + B, y + B, x + w - B, y + h - B, hexc(col))
    _frame(p, x, y, w, h, B + c, c, hexc(_g().mix(col, '#FFFFFF', 0.6)))


def f_window(t, bw, bh, first):
    B = _unit(t)
    c = max(1, B // 2)
    f = [_body_box(t, bw, bh)]
    if first:
        f += [((0, -3 * B, bw, 0), ()),
              ((bw - 4 * B - 1, -2 * B - 1, bw - 2 * B + 1, 1), ('inner', 'top')),
              ((2 * B - 1, -B - 2, 3 * B + c + 1, -B + 2), ('outer', 'top'))]
    return f


def d_board(p, lp, x, y, w, h, first, ck, t):
    """못 박힌 나무 팻말. 네 귀퉁이에 못, 첫 장엔 바깥 위에서 새싹이 돋는다."""
    B = _unit(t)
    c = max(1, B // 2)
    col = _c(t[ck])
    oc = p.oc
    _drop_shadow(lp, x, y, w, h, t)
    if first:
        stem, leaf = hexc(t.get('stem', '#4E9A3A')), hexc('#6CC46C')
        parts = (((x + 5 * c, y - 4 * c, x + 6 * c, y + c), stem),
                 ((x + 2 * c, y - 6 * c, x + 5 * c, y - 4 * c), leaf),
                 ((x + 6 * c, y - 8 * c, x + 9 * c, y - 6 * c), leaf))
        for bx, _col in parts:
            _px_rect(p, bx[0] - 1, bx[1] - 1, bx[2] + 1, bx[3] + 1, oc)
        for bx, _col in parts:
            _px_rect(p, *bx, _col)
    _notched(p, x, y, w, h, oc, 1, B)
    _px_rect(p, x + B, y + B, x + w - B, y + h - B, hexc(col))
    nail = hexc(_g().mix(col, t['char_outline'], 0.55))
    k = B + c
    for nx, ny in ((x + k, y + k), (x + w - k - c, y + k), (x + k, y + h - k - c), (x + w - k - c, y + h - k - c)):
        _px_rect(p, nx, ny, nx + c, ny + c, nail)


def f_board(t, bw, bh, first):
    c = max(1, _unit(t) // 2)
    f = [_body_box(t, bw, bh)]
    if first:
        f.append(((2 * c - 1, -8 * c - 1, 9 * c + 1, c + 1), ('outer', 'top')))
    return f


STYLES.update({
    'lcd': dict(bw=40, bh=44, radius=_dot_radius, draw=d_lcd, features=f_lcd),
    'window': dict(bw=40, bh=44, radius=_dot_radius, draw=d_window, features=f_window),
    'board': dict(bw=40, bh=44, radius=_dot_radius, draw=d_board, features=f_board),
})


# --- 무늬: 깅엄 · 폴카 · 테라조 · 마린 · 체커보드 ------------------------------------
# 바탕 무늬가 이미 요란해서 말풍선은 단색 몸통에 첫 말 소품 하나만 둔다.

def _plain(p, x, y, w, h, r, col):
    p.rr(x, y, x + w, y + h, r, hexc(col), ow=1.0)


def d_bow(p, lp, x, y, w, h, first, ck, t):
    """첫 말엔 안쪽 위 귀퉁이에 리본."""
    col = _c(t[ck])
    _plain(p, x, y, w, h, 14, col)
    if first:
        bx, by = x + w - 12, y + 1
        c1, c2 = hexc(t['accent']), hexc(_g().mix(t['accent'], '#FFFFFF', 0.45))
        p.poly([(bx, by), (bx - 9, by - 6), (bx - 9, by + 6)], c1, ow=1)
        p.poly([(bx, by), (bx + 9, by - 6), (bx + 9, by + 6)], c1, ow=1)
        p.ell(bx, by, 2.6, 2.6, c2, ow=1)
        p.poly([(bx - 1, by + 2), (bx - 5, by + 11), (bx - 2, by + 10)], c1, ow=0.8)
        p.poly([(bx + 1, by + 2), (bx + 5, by + 11), (bx + 2, by + 10)], c1, ow=0.8)


def f_bow(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((bw - 23, -8, bw - 1, 13), ('inner', 'top')))
    return f


def d_pill(p, lp, x, y, w, h, first, ck, t):
    """알약 모양. 첫 말엔 바깥쪽 아래로 물방울 셋이 떨어진다."""
    col = _c(t[ck])
    _plain(p, x, y, w, h, h / 2, col)
    if first:
        for ox, oy, r in ((3, h + 4, 3.2), (-3, h + 10, 2.2), (6, h + 13, 1.6)):
            p.ell(x + ox, y + oy, r, r, hexc(t['accent']), ow=0.8)


def f_pill(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((-7, bh, 10, bh + 16), ('outer', 'bottom')))
    return f


def d_band(p, lp, x, y, w, h, first, ck, t):
    """위에 굵은 띠와 가는 띠를 두른다. 가로로 고른 띠라 늘어나도 뭉개지지 않는다."""
    g = _g()
    col = _c(t[ck])
    band = t.get('band', t['accent'])
    _plain(p, x, y, w, h, 10, col)
    p.d.rounded_rectangle(p._b(x, y, x + w, y + 9), radius=10 * p.s, fill=hexc(g.mix(col, band, 0.85)))
    p.rect(x, y + 5, x + w, y + 9, hexc(g.mix(col, band, 0.85)))
    p.rect(x, y + 10.5, x + w, y + 11.5, hexc(g.mix(col, band, 0.4)))


def f_band(t, bw, bh, first):
    return [((-1, -1, bw + 1, bh + 1), ()), ((0, 0, bw, 12), ('top',))]


def d_chips(p, lp, x, y, w, h, first, ck, t):
    """첫 말엔 안쪽 아래 귀퉁이에 돌 조각 셋이 박힌다."""
    col = _c(t[ck])
    _plain(p, x, y, w, h, 8, col)
    if first:
        rnd = random.Random(7)
        for (cx, cy, r), c in zip(((w - 8, h - 7, 2.6), (w - 15, h - 5, 1.6), (w - 7, h - 14, 1.3)), t['chips3']):
            pts = [(x + cx + math.cos(i * 1.4 + rnd.uniform(0, 0.4)) * r, y + cy + math.sin(i * 1.4) * r)
                   for i in range(5)]
            p.poly(pts, hexc(c), ow=0.5)


def f_chips(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((bw - 19, bh - 17, bw - 3, bh - 2), ('inner', 'bottom')))
    return f


def d_flag(p, lp, x, y, w, h, first, ck, t):
    """첫 말엔 바깥쪽 위에 체크 깃발을 꽂는다. 칸이 3pt 면 폰에서 점으로 뭉개졌다."""
    g = _g()
    col = _c(t[ck])
    _plain(p, x, y, w, h, 13, col)
    if first:
        fx, top, q = x + 7, y - 19, 4
        p.line([(fx, y + 5), (fx, top)], hexc(t['char_outline']), 1.5)
        dark, lite = hexc(t['accent_dim']), hexc(g.mix(col, '#FFFFFF', 0.7))
        for j in range(3):
            for i in range(4):
                p.rect(fx + 0.8 + i * q, top + j * q, fx + 0.8 + (i + 1) * q, top + (j + 1) * q,
                       dark if (i + j) % 2 == 0 else lite)


def f_flag(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((4, -21, 26, 7), ('outer', 'top')))
    return f


STYLES.update({
    'bow': dict(bw=40, bh=44, radius=15, draw=d_bow, features=f_bow),
    'pill': dict(bw=40, bh=44, radius=23, draw=d_pill, features=f_pill),
    'band': dict(bw=40, bh=44, radius=11, draw=d_band, features=f_band),
    'chips': dict(bw=40, bh=44, radius=9, draw=d_chips, features=f_chips),
    'flag': dict(bw=40, bh=44, radius=14, draw=d_flag, features=f_flag),
})


# --- 유리: 씨글래스 · 글래스 블록 · 얼음 · 골판 유리 · 아크릴 · 레진 -------------------------
# 기존 유리(bubble_box 의 glass)는 모양이 전부 둥근 네모에 테두리 색만 달랐다. 여기는 재질을 말풍선
# 표면으로 드러낸다 — 닳은 무광 테, 두께 띠, 서리, 세로 골, 형광 모서리, 꿀빛. 몸통은 반투명이라 배경이 비친다.
# 둘레를 따라가는 무늬는 둘레 전체에 고르게 둔다. 늘어나는 줄에 걸려도 같은 모양이다.

def _rim_in(p, m, pt):
    """모양 안쪽 가장자리 pt 폭의 띠."""
    k = max(3, int(pt * p.s) * 2 + 1)
    return ImageChops.subtract(m, m.filter(ImageFilter.MinFilter(k)))


def d_seaglass(p, lp, x, y, w, h, first, ck, t):
    """파도에 닳은 유리. 반사 없이 둘레만 뿌옇게 밝다. 첫 말엔 바깥 아래에 작은 유리 조각."""
    col = _c(t[ck])
    s = p.s
    m = _shape_mask(p, x, y, w, h, 16)
    _lay(p, m, col, 205)
    _lay(p, _rim_in(p, m, 2.5).filter(ImageFilter.GaussianBlur(1.4 * s)), '#FFFFFF', 130)
    if first:
        pm = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(pm).ellipse([(x - 6) * s, (y + h + 0.5) * s, (x + 3) * s, (y + h + 6.5) * s], fill=255)
        pm = pm.filter(ImageFilter.GaussianBlur(0.5 * s))
        _lay(p, pm, t['accent'], 190)
        _lay(p, _rim_in(p, pm, 1.2).filter(ImageFilter.GaussianBlur(0.5 * s)), '#FFFFFF', 140)


def f_seaglass(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((-7, bh - 1, 4, bh + 8), ('outer', 'bottom')))
    return f


def d_gblock(p, lp, x, y, w, h, first, ck, t):
    """유리 벽돌. 둘레에 넓은 두께 띠, 바깥에 짙은 선, 아래 띠는 살짝 어둡다."""
    col = _c(t[ck])
    s = p.s
    m = _shape_mask(p, x, y, w, h, 6)
    _lay(p, m, col, 195)
    band = _rim_in(p, m, 3.2)
    _lay(p, ImageChops.subtract(band, _rim_in(p, m, 1.0)), '#FFFFFF', 75)
    _lay(p, _rim_in(p, m, 0.9), _g().mix(col, t['text'], 0.45), 150)
    low = Image.new('L', p.img.size, 0)
    ImageDraw.Draw(low).rectangle([x * s, (y + h - 3.2) * s, (x + w) * s, (y + h) * s], fill=255)
    _lay(p, ImageChops.multiply(band, low), '#000000', 40)


def f_gblock(t, bw, bh, first):
    return [((-1, -1, bw + 1, bh + 1), ())]


def d_ice(p, lp, x, y, w, h, first, ck, t):
    """서리 낀 얼음. 둘레가 하얗게 번진다. 첫 말엔 안쪽 아래에 기포 셋, 바깥 위에 금."""
    col = _c(t[ck])
    s = p.s
    m = _shape_mask(p, x, y, w, h, 12)
    _lay(p, m, col, 185)
    _lay(p, _rim_in(p, m, 2.2).filter(ImageFilter.GaussianBlur(1.6 * s)), '#FFFFFF', 170)
    if first:
        b = Image.new('L', p.img.size, 0)
        bd = ImageDraw.Draw(b)
        for cx, cy, r in ((w - 7, h - 7, 2.2), (w - 12, h - 5, 1.4), (w - 6, h - 12, 1.1)):
            bd.ellipse([(x + cx - r) * s, (y + cy - r) * s, (x + cx + r) * s, (y + cy + r) * s],
                       outline=255, width=max(1, int(0.5 * s)))
        _lay(p, b, '#FFFFFF', 220)
        cr = Image.new('L', p.img.size, 0)
        cd = ImageDraw.Draw(cr)
        cd.line([((x + 3) * s, (y + 4) * s), ((x + 7) * s, (y + 7) * s), ((x + 6) * s, (y + 11) * s),
                 ((x + 10) * s, (y + 13) * s)], fill=255, width=max(1, int(0.55 * s)))
        cd.line([((x + 7) * s, (y + 7) * s), ((x + 12) * s, (y + 5) * s)], fill=255, width=max(1, int(0.45 * s)))
        _lay(p, cr, '#FFFFFF', 200)


def f_ice(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((bw - 15, bh - 15, bw - 3, bh - 3), ('inner', 'bottom')))
        f.append(((2, 3, 13, 14), ('outer', 'top')))
    return f


def d_reed(p, lp, x, y, w, h, first, ck, t):
    """골판 유리. 위 가장자리에 빛, 바깥쪽에 세로 골 셋. 세로 줄이라 위아래로 늘어나도 같다."""
    col = _c(t[ck])
    s = p.s
    m = _shape_mask(p, x, y, w, h, 14)
    _lay(p, m, col, 185)
    _lay(p, ImageChops.subtract(m, _shape_mask(p, x, y + 1.1, w, h, 14)), '#FFFFFF', 170)
    r = Image.new('L', p.img.size, 0)
    rd = ImageDraw.Draw(r)
    for i in range(3):
        xx = x + 4 + i * 3.4
        rd.line([(xx * s, (y + 3) * s), (xx * s, (y + h - 3) * s)], fill=255, width=max(1, int(0.9 * s)))
    _lay(p, ImageChops.multiply(r.filter(ImageFilter.GaussianBlur(0.4 * s)), m), '#FFFFFF', 95)


def f_reed(t, bw, bh, first):
    return [((-1, -1, bw + 1, bh + 1), ()), ((2, 0, 14, bh), ('outer',))]


def d_acrylic(p, lp, x, y, w, h, first, ck, t):
    """투명 아크릴판. 잘린 모서리가 진한 색으로 빛나고 안쪽에 흰 선. 첫 말엔 위 양쪽에 나사."""
    g = _g()
    col = _c(t[ck])
    s = p.s
    m = _shape_mask(p, x, y, w, h, 10)
    _lay(p, m, col, 150)
    _lay(p, _rim_in(p, m, 2.0), t['edge'], 235)
    _lay(p, ImageChops.subtract(_rim_in(p, m, 3.0), _rim_in(p, m, 2.4)), '#FFFFFF', 160)
    if first:
        for cx in (x + 6, x + w - 6):
            head = Image.new('L', p.img.size, 0)
            ImageDraw.Draw(head).ellipse([(cx - 1.8) * s, (y + 4.2) * s, (cx + 1.8) * s, (y + 7.8) * s], fill=255)
            _lay(p, head, g.mix(t['edge'], '#FFFFFF', 0.55))
            slot = Image.new('L', p.img.size, 0)
            ImageDraw.Draw(slot).line([((cx - 1.1) * s, (y + 7.1) * s), ((cx + 1.1) * s, (y + 4.9) * s)],
                                      fill=255, width=max(1, int(0.5 * s)))
            _lay(p, slot, g.mix(t['edge'], '#000000', 0.3), 220)


def f_acrylic(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((3, 3, 9, 9), ('outer', 'top')))
        f.append(((bw - 9, 3, bw - 3, 9), ('inner', 'top')))
    return f


def d_resin(p, lp, x, y, w, h, first, ck, t):
    """꿀빛 레진. 위 가장자리에 빛, 둘레에 금빛이 고인다. 첫 말엔 안쪽 아래에 갇힌 잎과 기포."""
    g = _g()
    col = _c(t[ck])
    s = p.s
    m = _shape_mask(p, x, y, w, h, 16)
    _lay(p, m, col, 205)
    _lay(p, ImageChops.subtract(m, _shape_mask(p, x, y + 1.2, w, h, 16)), '#FFF3D6', 150)
    _lay(p, _rim_in(p, m, 2.5).filter(ImageFilter.GaussianBlur(1.5 * s)), '#FFD27A', 90)
    if first:
        cx, cy = x + w - 9, y + h - 8
        lf = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(lf).polygon([((cx - 5) * s, (cy + 3) * s), ((cx - 1) * s, (cy - 1.5) * s),
                                    ((cx + 5) * s, (cy - 3) * s), ((cx + 1) * s, (cy + 1.8) * s)], fill=255)
        _lay(p, lf.filter(ImageFilter.GaussianBlur(0.35 * s)), t['leaf'], 200)
        vein = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(vein).line([((cx - 5) * s, (cy + 3) * s), ((cx + 4.5) * s, (cy - 2.7) * s)],
                                  fill=255, width=max(1, int(0.35 * s)))
        _lay(p, vein, g.mix(t['leaf'], '#000000', 0.4), 160)
        bub = Image.new('L', p.img.size, 0)
        ImageDraw.Draw(bub).ellipse([(x + w - 16) * s, (y + h - 13) * s, (x + w - 13.6) * s, (y + h - 10.6) * s],
                                    outline=255, width=max(1, int(0.4 * s)))
        _lay(p, bub, '#FFF3D6', 200)


def f_resin(t, bw, bh, first):
    f = [((-1, -1, bw + 1, bh + 1), ())]
    if first:
        f.append(((bw - 18, bh - 14, bw - 3, bh - 3), ('inner', 'bottom')))
    return f


STYLES.update({
    'seaglass': dict(bw=40, bh=44, radius=17, draw=d_seaglass, features=f_seaglass),
    'gblock': dict(bw=40, bh=44, radius=8, draw=d_gblock, features=f_gblock),
    'ice': dict(bw=40, bh=44, radius=13, draw=d_ice, features=f_ice),
    'reed': dict(bw=40, bh=44, radius=15, draw=d_reed, features=f_reed),
    'acrylic': dict(bw=40, bh=44, radius=11, draw=d_acrylic, features=f_acrylic),
    'resin': dict(bw=40, bh=44, radius=17, draw=d_resin, features=f_resin),
})


# --- 말풍선 모양의 한국어 이름 ---------------------------------------------
# 커스텀 테마 제작(docs/make.html)이 테마 이름을 지을 때 쓴다. `빵집 밝음` 이 아니라
# `식빵` 이라고 해야 무엇을 섞은 것인지 이름에서 읽힌다 — 말풍선 쪽에서 가져오는 것은
# 계열이 아니라 모양이다.
#
# 새 모양을 더하면 여기 한 줄 쓴다. 안 쓰면 목록을 낼 때 멈춘다(preview.write_mix_manifest).
STYLE_WORD = {
    'envelope': '봉투', 'postit': '포스트잇', 'pixel': '도트', 'jelly': '젤리',
    'ticket': '티켓', 'toast': '식빵', 'sign': '팻말', 'panel': '창',
    'leaf': '잎', 'rpg': '대화창', 'lcd': '액정', 'window': '창틀',
    'board': '나무판', 'wash': '물감', 'hanji': '한지', 'frost': '서린 유리',
    'cutpaper': '오린 종이', 'bow': '리본', 'pill': '알약', 'chips': '돌 조각',
    'band': '띠', 'flag': '깃발', 'seaglass': '바다 유리', 'gblock': '유리 벽돌',
    'ice': '얼음', 'reed': '골판', 'acrylic': '아크릴', 'resin': '레진',
    'neon_double': '이중관', 'neon_sign': '간판', 'neon_electrode': '전극',
    'neon_speech': '말꼬리', 'neon_octagon': '팔각', 'neon_bracket': '꺾쇠',
    'neon_underline': '밑줄', 'neon_split': '두 가닥',
}
