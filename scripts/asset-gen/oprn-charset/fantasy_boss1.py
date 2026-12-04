"""OPRN 3x3 거대 판타지 보스 걷기 칩 FantasyBoss1 (48x48 네이티브 1:1 도트, 576x384 RGBA) 생성기.

슬롯 (상단 4칸 0..3, 각 144x192 = 3패턴 x 4방향(0 위·1 오른쪽·2 아래·3 왼쪽), 셀 48x48):
  0 ancient_red_dragon      고대 화염 드래곤 (거대 적룡·화룡왕)
  1 colossal_rune_titan     태고의 룬 거신병 (룬 타이탄·마도 거신)
  2 abyssal_demon_archfiend 심연의 대마왕 (아크데몬·마왕)
  3 hydra_behemoth          삼두 마수 히드라 (킹 히드라·베히모스)
"""
import hashlib
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "public/assets/generated/boss-charsets/FantasyBoss1.png"


def _nb(m):
    up = np.zeros_like(m); up[1:] = m[:-1]
    dn = np.zeros_like(m); dn[:-1] = m[1:]
    lf = np.zeros_like(m); lf[:, 1:] = m[:, :-1]
    rt = np.zeros_like(m); rt[:, :-1] = m[:, 1:]
    return up, dn, lf, rt


def _dil(m):
    up, dn, lf, rt = _nb(m)
    return m | up | dn | lf | rt


class BossCv:
    """48x48 셀 전용 클러스터 셰이딩 캔버스 (원점 ax=24, ay=45 발밑 기준)."""

    def __init__(s, pal, ax=24, ay=45):
        s.w, s.h, s.ax, s.ay = 48, 48, ax, ay
        s.names = list(pal.keys())
        s.rgb = [None] + [tuple(pal[c]) for c in s.names]
        s.ix = {c: i + 1 for i, c in enumerate(s.names)}
        s.a = np.zeros((48, 48), np.int16)
        s.ol = s.ix["ol"]
        yy, xx = np.mgrid[0:48, 0:48]
        s.xx = xx - ax
        s.yy = yy - ay

    def c(s, n):
        return n if isinstance(n, (int, np.integer)) else s.ix[n]

    def E(s, cx, cy, rx, ry):
        return ((s.xx - cx) / (rx + 0.35)) ** 2 + ((s.yy - cy) / (ry + 0.35)) ** 2 <= 1.0

    def R(s, x0, y0, x1, y1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
        return (s.xx >= x0) & (s.xx <= x1) & (s.yy >= y0) & (s.yy <= y1)

    def P(s, pts):
        im = Image.new("L", (s.w, s.h), 0)
        ImageDraw.Draw(im).polygon([(s.ax + x, s.ay + y) for x, y in pts], fill=255)
        return np.array(im) > 0

    def D(s, x, y, r):
        return (s.xx - x) ** 2 + (s.yy - y) ** 2 <= r * r + 0.25

    def T(s, pts, widths):
        if not isinstance(widths, (list, tuple)):
            widths = [widths] * len(pts)
        m = np.zeros((s.h, s.w), bool)
        for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
            n = max(3, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
            for idx in range(n + 1):
                t = idx / n
                m |= s.D(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (w0 + (w1 - w0) * t) / 2)
        return m

    def put(s, m, ramp, ol=True):
        m = m & (np.arange(48)[:, None] >= 1) & (np.arange(48)[:, None] <= 46) & (np.arange(48)[None, :] >= 1) & (np.arange(48)[None, :] <= 46)
        if not np.any(m):
            return m
        if ol:
            ring = _dil(m) & ~m
            ring[0, :] = False; ring[-1, :] = False; ring[:, 0] = False; ring[:, -1] = False
            s.a[ring] = s.ol
        if isinstance(ramp, (tuple, list)):
            ids = [s.c(r) for r in ramp]
            if len(ids) == 2:
                ids = [ids[0], ids[0], ids[1]]
            hi, mid, sh = ids[0], ids[1], ids[2]
            ao = ids[3] if len(ids) >= 4 else sh
            up, dn, lf, rt = _nb(m)
            ys_m, xs_m = np.nonzero(m)
            cy_m = float(ys_m.mean())
            cx_m = float(xs_m.mean())
            ry_m = max(2.0, (ys_m.max() - ys_m.min()) * 0.5)
            rx_m = max(2.0, (xs_m.max() - xs_m.min()) * 0.5)
            yy_g, xx_g = np.mgrid[0:48, 0:48]
            # 좌상단 구면 조명(EasyRPG 3D 클러스터 음영) + 체커 디더링 경계 + 우하단 AO
            lit_val = -0.58 * ((xx_g - cx_m) / rx_m) - 0.72 * ((yy_g - cy_m) / ry_m)
            dither = (((xx_g + yy_g) & 1) - 0.5) * 0.16
            score = lit_val + dither
            edge_dark = m & ((~dn | ~rt) | (score < -0.24))
            deep_ao = m & (((~dn & ~rt)) | (score < -0.58))
            edge_light = m & ~edge_dark & ((~up & ~lf) | (score > 0.28))
            s.a[m] = mid
            s.a[edge_light] = hi
            s.a[edge_dark] = sh
            s.a[deep_ao] = ao
            # 비늘·갑주 내부 결 텍스처 (가장자리 안쪽에만 미세 클러스터)
            inner = m & up & dn & lf & rt
            tex_hi = inner & (score > 0.12) & (((xx_g * 3 + yy_g * 5) % 7) == 0)
            tex_sh = inner & (score < -0.05) & (((xx_g * 5 + yy_g * 3) % 6) == 0)
            s.a[tex_hi] = hi
            s.a[tex_sh] = sh
        else:
            s.a[m] = s.c(ramp)
        return m

    def px(s, pts, col):
        ci = s.c(col)
        for x, y in pts:
            X, Y = int(round(s.ax + x)), int(round(s.ay + y))
            if 1 <= X <= 46 and 1 <= Y <= 46:
                s.a[Y, X] = ci

    def line(s, p0, p1, col):
        (x0, y0), (x1, y1) = p0, p1
        n = max(2, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
        s.px([(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)], col)

    def base_shadow(s, rx=16):
        sh = s.E(0, 0, rx, 1.8) & (s.yy >= -1) & (s.yy <= 1)
        s.put(sh, "base", ol=False)

    def finish_outline(s):
        m = (s.a > 0) & (s.a != s.c("base"))
        ring = _dil(m) & ~(s.a > 0)
        ring[0, :] = False; ring[-1, :] = False; ring[:, 0] = False; ring[:, -1] = False
        s.a[ring] = s.ol

    def rgba(s, flip=False):
        out = np.zeros((48, 48, 4), np.uint8)
        for i, col in enumerate(s.rgb):
            if col is None:
                continue
            out[s.a == i] = (*col, 255)
        if flip:
            out = out[:, ::-1]
        return Image.fromarray(out, "RGBA")


# ---------------------------------------------------------------------------
# 0: 고대 화염 드래곤 (Ancient Red Dragon)
# ---------------------------------------------------------------------------
DRAGON_PAL = dict(
    ol=(24, 12, 16),
    base=(36, 18, 22),
    scH=(246, 108, 76), scM=(198, 52, 44), scS=(136, 26, 32), scA=(88, 16, 24),
    wgH=(252, 158, 84), wgM=(214, 92, 52), wgS=(148, 44, 36),
    gdH=(255, 232, 132), gdM=(218, 168, 64), gdS=(148, 102, 34),
    flH=(255, 248, 178), flM=(255, 184, 68),
    eye=(255, 244, 118),
)


def draw_dragon(cv: BossCv, view: str, st: int):
    SC = ("scH", "scM", "scS", "scA")
    WG = ("wgH", "wgM", "wgS")
    GD = ("gdH", "gdM", "gdS")
    bob = [0, -1, 0][st + 1]
    flap = [-2, 0, 2][st + 1]
    cv.base_shadow(17)

    if view == "left":
        # 뒷날개
        cv.put(cv.P([(2, -24 + bob), (14, -40 + flap), (20, -28 + flap), (10, -18 + bob)]), WG)
        # 가시 꼬리
        cv.put(cv.T([(8, -9 + bob), (16, -6 + bob + st), (20, -12 + bob - st)], [6.0, 4.4, 2.6]), SC)
        cv.put(cv.P([(19, -12 + bob - st), (21, -16 + bob - st), (17, -14 + bob - st)]), GD)
        # 뒷다리·앞다리 보행
        cv.put(cv.T([(5, -12 + bob), (6 + st * 2, -2)], [6.0, 4.6]) | cv.E(5 + st * 2, -1, 3.8, 1.8), SC)
        cv.put(cv.T([(-5, -12 + bob), (-6 - st * 2, -2)], [5.6, 4.4]) | cv.E(-7 - st * 2, -1, 3.6, 1.8), SC)
        # 몸통 + 황금 화염 흉곽
        cv.put(cv.E(1, -16 + bob, 10.5, 8.2), SC)
        cv.put(cv.E(-4, -15 + bob, 5.2, 6.2), GD)
        cv.put(cv.E(-5, -16 + bob, 2.6, 3.4), ("flH", "flM"), ol=False)
        # 앞날개 (박쥐형 뼈대 + 화염 막)
        cv.put(cv.P([(-1, -22 + bob), (7, -41 - flap), (18, -33 - flap), (15, -21 - flap), (5, -18 + bob)]), WG)
        cv.put(cv.T([(-1, -22 + bob), (7, -41 - flap), (18, -33 - flap)], [3.0, 2.4, 2.0]), SC)
        # 목 + 용 머리 + 황금 쌍뿔
        cv.put(cv.T([(-5, -20 + bob), (-11, -29 + bob)], [7.0, 5.6]), SC)
        cv.put(cv.E(-14, -30 + bob, 6.4, 4.4) | cv.E(-18, -28 + bob, 3.8, 2.8), SC)
        cv.put(cv.P([(-11, -33 + bob), (-3, -41 + bob), (-8, -31 + bob)]), GD)
        cv.put(cv.P([(-13, -32 + bob), (-7, -38 + bob), (-10, -30 + bob)]), GD)
        cv.px([(-15, -31 + bob), (-14, -31 + bob)], "eye")
        cv.px([(-20, -27 + bob), (-18, -26 + bob), (-16, -26 + bob)], "gdH")
        if st != 0:
            cv.put(cv.D(-21, -28 + bob + st, 1.8), ("flH", "flM"), ol=False)
    else:
        front = view == "down"
        # 거대 양 날개 펼침
        for sg in (-1, 1):
            wy = flap * sg if st != 0 else -1
            cv.put(
                cv.P([
                    (6 * sg, -24 + bob),
                    (19 * sg, -41 + wy),
                    (21 * sg, -27 + wy),
                    (15 * sg, -17 + bob),
                    (8 * sg, -16 + bob),
                ]),
                WG,
            )
            cv.put(cv.T([(6 * sg, -24 + bob), (19 * sg, -41 + wy)], [3.2, 2.2]), SC)
            cv.px([(19 * sg, -41 + wy)], "gdH")
        if not front:
            # 뒷모습: 굵은 등줄기 가시 + 꼬리 스윙
            cv.put(cv.E(0, -16 + bob, 10.5, 9.2), SC)
            for sg in (-1, 1):
                ly = -1 if st * sg > 0 else 0
                cv.put(cv.T([(7 * sg, -10 + bob), (8 * sg, -2 + ly)], [5.6, 4.4]), SC)
            cv.put(cv.T([(0, -12 + bob), (st * 4, -3), (st * 7, -1)], [6.8, 4.8, 3.0]), SC)
            cv.put(cv.E(0, -30 + bob, 6.2, 5.4), SC)
            for sg in (-1, 1):
                cv.put(cv.P([(3 * sg, -33 + bob), (9 * sg, -42 + bob), (6 * sg, -31 + bob)]), GD)
            for y_sp in (-32, -26, -20, -14, -8):
                cv.put(cv.D(0, y_sp + bob, 1.8), GD)
        else:
            # 앞모습: 흉곽 용암 코어 + 황금 배갑 + 발톱 보행 + 정면 포효 두상
            for sg in (-1, 1):
                ly = -2 if st * sg > 0 else 0
                cv.put(cv.T([(7 * sg, -11 + bob), (9 * sg, -2 + ly)], [5.8, 4.8]) | cv.E(9 * sg, -1 + ly, 3.6, 1.8), SC)
                cv.px([(8 * sg, -1 + ly), (10 * sg, -1 + ly)], "gdH")
            cv.put(cv.E(0, -16 + bob, 10.6, 9.0), SC)
            cv.put(cv.E(0, -15 + bob, 6.2, 7.2), GD)
            cv.put(cv.E(0, -17 + bob, 3.2, 3.8), ("flH", "flM"), ol=False)
            for ry in (-20, -14, -10):
                cv.line((-4, ry + bob), (4, ry + bob), "gdS")
            # 팔 발톱
            for sg in (-1, 1):
                ay = -18 + bob - st * sg
                cv.put(cv.T([(8 * sg, -21 + bob), (12 * sg, ay)], [4.2, 3.4]), SC)
                cv.px([(12 * sg, ay + 2), (13 * sg, ay + 1)], "gdH")
            # 목 + 머리 + 쌍뿔 + 불꽃 눈
            cv.put(cv.E(0, -29 + bob, 6.6, 5.6) | cv.E(0, -25 + bob, 4.8, 3.4), SC)
            for sg in (-1, 1):
                cv.put(cv.P([(4 * sg, -33 + bob), (10 * sg, -42 + bob), (7 * sg, -30 + bob)]), GD)
                cv.px([(3 * sg, -30 + bob), (2 * sg, -30 + bob)], "eye")
                cv.px([(2 * sg, -23 + bob)], "gdH")
            cv.put(cv.R(-2, -25 + bob, 2, -24 + bob), "flM", ol=False)


# ---------------------------------------------------------------------------
# 1: 태고의 룬 거신병 (Colossal Rune Titan)
# ---------------------------------------------------------------------------
TITAN_PAL = dict(
    ol=(18, 22, 32),
    base=(28, 32, 44),
    stH=(186, 198, 214), stM=(128, 142, 162), stS=(78, 90, 112), stA=(48, 56, 74),
    brH=(246, 202, 112), brM=(192, 138, 58), brS=(124, 82, 32),
    rnH=(164, 252, 255), rnM=(56, 208, 242), rnS=(24, 126, 178),
)


def draw_titan(cv: BossCv, view: str, st: int):
    ST = ("stH", "stM", "stS", "stA")
    BR = ("brH", "brM", "brS")
    RN = ("rnH", "rnM", "rnS")
    bob = [0, -1, 0][st + 1]
    cv.base_shadow(17)

    if view == "left":
        # 뒷팔
        cv.put(cv.T([(4, -24 + bob), (8 - st * 3, -12 + bob)], [6.8, 7.6]), ST)
        # 기둥 다리 보행
        cv.put(cv.T([(3, -13 + bob), (5 + st * 3, -2)], [7.4, 6.8]), ST)
        cv.put(cv.T([(-3, -13 + bob), (-5 - st * 3, -2)], [7.4, 6.8]), ST)
        cv.put(cv.R(-9 - st * 3, -5, -1 - st * 3, -2), BR)
        # 거대 흉갑 + 룬 코어
        cv.put(cv.E(0, -22 + bob, 10.8, 9.6), ST)
        cv.put(cv.R(-9, -25 + bob, 6, -21 + bob), BR)
        cv.put(cv.E(-6, -22 + bob, 3.0, 3.6), RN)
        # 투구 머리 + 청동 볏
        cv.put(cv.E(-2, -35 + bob, 6.2, 5.2), ST)
        cv.put(cv.P([(-4, -40 + bob), (2, -43 + bob), (5, -36 + bob), (-1, -38 + bob)]), BR)
        cv.px([(-7, -35 + bob), (-6, -35 + bob), (-5, -35 + bob)], "rnH")
        # 앞쪽 중장갑 어깨 + 거대 건틀릿 주먹
        cv.put(cv.E(1, -26 + bob, 6.8, 5.6), BR)
        fx, fy = -8 + st * 3, -11 + bob - abs(st)
        cv.put(cv.T([(1, -24 + bob), (fx, fy)], [7.4, 8.8]) | cv.E(fx, fy, 5.4, 4.8), ST)
        cv.put(cv.R(fx - 3, fy - 2, fx + 3, fy + 1), BR)
        cv.px([(fx - 1, fy - 1), (fx, fy)], "rnH")
    else:
        front = view == "down"
        # 다리
        for sg in (-1, 1):
            ly = -2 if st * sg > 0 else 0
            cv.put(cv.T([(6 * sg, -13 + bob), (7 * sg, -2 + ly)], [7.2, 6.8]), ST)
            cv.put(cv.R(7 * sg - 3, -6 + ly, 7 * sg + 3, -3 + ly), BR)
        # 몸통 + 양 어깨 거대 견갑
        cv.put(cv.E(0, -23 + bob, 11.8, 9.8), ST)
        for sg in (-1, 1):
            cv.put(cv.E(12 * sg, -28 + bob, 6.4, 5.4), BR)
            cv.put(cv.P([(12 * sg, -33 + bob), (18 * sg, -39 + bob), (16 * sg, -29 + bob)]), ST)
        # 양팔 거대 건틀릿 스윙
        for sg in (-1, 1):
            ay = -11 + bob + st * 2 * sg
            cv.put(cv.T([(13 * sg, -25 + bob), (16 * sg, ay)], [6.8, 8.2]) | cv.E(16 * sg, ay, 5.0, 4.8), ST)
            cv.put(cv.R(16 * sg - 3, ay - 2, 16 * sg + 3, ay), BR)
            cv.px([(16 * sg, ay - 1)], "rnH")
        # 투구 머리 + 쌍뿔 왕관
        cv.put(cv.E(0, -35 + bob, 6.6, 5.4), ST)
        cv.put(cv.R(-5, -40 + bob, 5, -38 + bob), BR)
        for sg in (-1, 1):
            cv.put(cv.P([(5 * sg, -38 + bob), (10 * sg, -43 + bob), (7 * sg, -35 + bob)]), BR)
        if front:
            # 흉부 마력 원자로 + 바이저 빛눈 + 룬 회로
            cv.put(cv.E(0, -23 + bob, 5.2, 5.2), BR)
            cv.put(cv.E(0, -23 + bob, 3.2, 3.2), RN)
            cv.px([(0, -24 + bob), (-1, -23 + bob)], "rnH")
            cv.line((-4, -35 + bob), (4, -35 + bob), "rnM")
            cv.px([(-2, -35 + bob), (2, -35 + bob)], "rnH")
            cv.put(cv.R(-5, -15 + bob, 5, -12 + bob), BR)
        else:
            # 뒷모습: 등 마력 기둥 코어
            cv.put(cv.R(-4, -30 + bob, 4, -17 + bob), BR)
            cv.put(cv.R(-2, -28 + bob, 2, -19 + bob), RN)


# ---------------------------------------------------------------------------
# 2: 심연의 대마왕 (Abyssal Demon Archfiend)
# ---------------------------------------------------------------------------
DEMON_PAL = dict(
    ol=(20, 10, 26),
    base=(34, 16, 40),
    arH=(126, 98, 164), arM=(78, 56, 114), arS=(46, 30, 74), arA=(28, 18, 48),
    cpH=(238, 72, 96), cpM=(178, 34, 62), cpS=(112, 18, 40),
    gdH=(255, 226, 124), gdM=(208, 156, 54), gdS=(138, 92, 28),
    flH=(255, 244, 156), flM=(255, 134, 62),
)


def draw_archfiend(cv: BossCv, view: str, st: int):
    AR = ("arH", "arM", "arS", "arA")
    CP = ("cpH", "cpM", "cpS")
    GD = ("gdH", "gdM", "gdS")
    FL = ("flH", "flM", "cpM")
    bob = [0, -1, 0][st + 1]
    flap = [-1, 0, 1][st + 1]
    cv.base_shadow(17)

    if view == "left":
        # 마익 + 진홍 망토
        cv.put(cv.P([(2, -26 + bob), (17, -41 + flap), (20, -25 + flap), (9, -17 + bob)]), AR)
        cv.put(cv.P([(0, -26 + bob), (13, -4 + bob - st), (4, -3 + bob)]), CP)
        # 다리 보행
        cv.put(cv.T([(2, -13 + bob), (4 + st * 3, -2)], [6.0, 4.8]), AR)
        cv.put(cv.T([(-3, -13 + bob), (-5 - st * 3, -2)], [6.0, 4.8]), AR)
        # 흑철 마갑 몸통 + 황금 견갑
        cv.put(cv.E(-1, -22 + bob, 8.8, 8.6), AR)
        cv.put(cv.E(0, -26 + bob, 5.6, 4.6), GD)
        # 마왕 머리 + 거대 흑요석 대뿔
        cv.put(cv.E(-3, -34 + bob, 5.6, 5.0), AR)
        cv.put(cv.P([(-2, -37 + bob), (7, -43 + bob), (3, -34 + bob)]), GD)
        cv.put(cv.P([(-6, -37 + bob), (-12, -42 + bob), (-7, -34 + bob)]), GD)
        cv.px([(-6, -34 + bob), (-5, -34 + bob)], "flH")
        # 지옥불 대검 (전방 대각선)
        sx, sy = -11, -16 + bob + st
        cv.put(cv.T([(-1, -23 + bob), (sx, sy)], [5.2, 4.4]), AR)
        cv.put(cv.T([(sx, sy), (-19, -35 + bob + st)], [4.2, 2.2]), FL)
        cv.line((sx - 3, sy + 2), (sx + 3, sy - 2), "gdH")
    else:
        front = view == "down"
        # 4장의 박쥐형 마익 (상단 한 쌍 + 하단 한 쌍)
        for sg in (-1, 1):
            wy = flap * sg
            cv.put(cv.P([(5 * sg, -27 + bob), (20 * sg, -41 + wy), (21 * sg, -28 + wy), (10 * sg, -21 + bob)]), AR)
            cv.put(cv.P([(6 * sg, -20 + bob), (18 * sg, -24 - wy), (16 * sg, -14 - wy), (8 * sg, -15 + bob)]), CP)
        if not front:
            # 뒷모습: 거대 진홍 왕실 망토 + 등 룬 문장 + 대검 끝
            cv.put(cv.P([(-12, -28 + bob), (12, -28 + bob), (15 + st, -3), (-15 + st, -3)]), CP)
            cv.put(cv.E(0, -20 + bob, 5.2, 6.8), GD)
            cv.put(cv.E(0, -34 + bob, 5.8, 5.0), AR)
            for sg in (-1, 1):
                cv.put(cv.P([(4 * sg, -37 + bob), (12 * sg, -43 + bob), (8 * sg, -33 + bob)]), GD)
            cv.put(cv.T([(-10, -24 + bob), (-19, -38 + bob + st)], [4.0, 2.2]), FL)
        else:
            # 앞모습: 망토 내피 + 흑철 갑주 + 황금 흉갑 + 지옥불 대검 + 마력구
            cv.put(cv.P([(-12, -26 + bob), (12, -26 + bob), (14, -4), (-14, -4)]), CP)
            for sg in (-1, 1):
                ly = -2 if st * sg > 0 else 0
                cv.put(cv.T([(5 * sg, -13 + bob), (6 * sg, -2 + ly)], [5.6, 4.8]), AR)
                cv.px([(6 * sg, -5 + ly)], "gdH")
            cv.put(cv.E(0, -22 + bob, 9.0, 8.4), AR)
            cv.put(cv.E(0, -23 + bob, 5.2, 5.4), GD)
            cv.put(cv.D(0, -23 + bob, 2.2), FL)
            for sg in (-1, 1):
                cv.put(cv.E(10 * sg, -27 + bob, 5.0, 4.2), GD)
            # 오른손(화면 왼쪽) 지옥불 대검, 왼손(화면 오른쪽) 마염 오브
            cv.put(cv.T([(-10, -24 + bob), (-14, -16 + bob + st)], [4.8, 4.2]), AR)
            cv.put(cv.T([(-14, -16 + bob + st), (-20, -36 + bob + st)], [4.2, 2.2]), FL)
            cv.line((-17, -15 + bob + st), (-11, -17 + bob + st), "gdH")
            cv.put(cv.T([(10, -24 + bob), (14, -18 + bob - st)], [4.8, 4.0]), AR)
            cv.put(cv.D(15, -22 + bob - st, 3.2), FL)
            # 머리 + 거대 쌍뿔 + 금관 + 불타는 눈
            cv.put(cv.E(0, -34 + bob, 5.8, 5.0), AR)
            for sg in (-1, 1):
                cv.put(cv.P([(4 * sg, -37 + bob), (13 * sg, -43 + bob), (8 * sg, -33 + bob)]), GD)
                cv.px([(2 * sg, -34 + bob), (3 * sg, -34 + bob)], "flH")
            cv.put(cv.R(-4, -39 + bob, 4, -37 + bob), GD)


# ---------------------------------------------------------------------------
# 3: 삼두 마수 히드라 (Three-Headed Hydra Behemoth)
# ---------------------------------------------------------------------------
HYDRA_PAL = dict(
    ol=(14, 24, 22),
    base=(22, 36, 32),
    scH=(116, 228, 152), scM=(54, 168, 104), scS=(28, 108, 68), scA=(16, 66, 44),
    blH=(232, 224, 152), blM=(178, 162, 92), blS=(118, 102, 54),
    vnH=(228, 128, 255), vnM=(168, 64, 212), vnS=(104, 34, 142),
    eye=(255, 232, 88), fang=(248, 248, 240),
)


def draw_hydra(cv: BossCv, view: str, st: int):
    SC = ("scH", "scM", "scS", "scA")
    BL = ("blH", "blM", "blS")
    VN = ("vnH", "vnM", "vnS")
    bob = [0, -1, 0][st + 1]
    cv.base_shadow(18)

    if view == "left":
        # 꼬리 2갈래 가시
        cv.put(cv.T([(8, -10 + bob), (17, -7 + bob + st), (20, -14 + bob - st)], [6.8, 4.8, 2.8]), SC)
        cv.put(cv.D(20, -15 + bob - st, 2.2), VN)
        # 네 다리 보행
        cv.put(cv.T([(5, -11 + bob), (7 + st * 2, -2)], [6.4, 5.2]), SC)
        cv.put(cv.T([(-4, -11 + bob), (-6 - st * 2, -2)], [6.4, 5.2]), SC)
        # 거대 갑피 몸통
        cv.put(cv.E(2, -15 + bob, 11.4, 8.4), SC)
        cv.put(cv.E(-2, -13 + bob, 7.6, 5.4), BL)
        # 세 개의 긴 뱀목과 독룡 머리 (위·중간·아래 위상차 스윙)
        heads = [
            ((-4, -20 + bob), (-8, -33 + bob), (-14, -38 + bob + st), 4.6),
            ((-6, -18 + bob), (-12, -27 + bob), (-17, -29 + bob - st), 4.8),
            ((-2, -21 + bob), (-3, -34 + bob), (-8, -41 + bob - st), 4.2),
        ]
        for p0, p1, p2, hr in heads:
            cv.put(cv.T([p0, p1, p2], [5.4, 4.4, 4.0]) | cv.E(p2[0], p2[1], hr, 3.4), SC)
            cv.put(cv.P([(p2[0] + 1, p2[1] - 3), (p2[0] + 5, p2[1] - 6), (p2[0] + 4, p2[1] - 1)]), VN)
            cv.px([(p2[0] - 2, p2[1] - 1)], "eye")
            cv.px([(p2[0] - 4, p2[1] + 2), (p2[0] - 2, p2[1] + 2)], "fang")
    else:
        front = view == "down"
        # 네 발 거대 괴수 하체
        for sg in (-1, 1):
            ly = -2 if st * sg > 0 else 0
            cv.put(cv.T([(8 * sg, -11 + bob), (10 * sg, -2 + ly)], [6.4, 5.2]) | cv.E(10 * sg, -1 + ly, 3.8, 1.8), SC)
        cv.put(cv.E(0, -14 + bob, 12.2, 8.6), SC)
        if front:
            cv.put(cv.E(0, -12 + bob, 7.4, 6.2), BL)
            for ry in (-15, -11, -8):
                cv.line((-5, ry + bob), (5, ry + bob), "blS")
        else:
            cv.put(cv.T([(0, -10 + bob), (st * 4, -2)], [6.8, 4.2]), SC)
        # 좌·중앙·우 3개의 히드라 목 + 머리 + 보라 독 지느러미
        specs = [
            (-1, (-6, -20 + bob), (-14, -29 + bob + st), (-15, -34 + bob + st)),
            (1, (6, -20 + bob), (14, -29 + bob - st), (15, -34 + bob - st)),
            (0, (0, -21 + bob), (st, -32 + bob), (st, -39 + bob)),
        ]
        for kind, p0, p1, p2 in specs:
            cv.put(cv.T([p0, p1, p2], [5.8, 4.6, 4.2]), SC)
            hx, hy = p2
            for sg in (-1, 1):
                cv.put(cv.P([(hx + 3 * sg, hy - 2), (hx + 7 * sg, hy - 5), (hx + 5 * sg, hy + 2)]), VN)
            cv.put(cv.E(hx, hy, 4.8, 4.2), SC)
            if front:
                cv.px([(hx - 2, hy - 1), (hx + 2, hy - 1)], "eye")
                cv.px([(hx - 2, hy + 3), (hx + 2, hy + 3)], "fang")
                cv.put(cv.R(hx - 1, hy + 2, hx + 1, hy + 3), "vnM", ol=False)


BOSSES = [
    ("ancient_red_dragon", draw_dragon, DRAGON_PAL),
    ("colossal_rune_titan", draw_titan, TITAN_PAL),
    ("abyssal_demon_archfiend", draw_archfiend, DEMON_PAL),
    ("hydra_behemoth", draw_hydra, HYDRA_PAL),
]


def render_boss(fn, pal, view: str, st: int) -> Image.Image:
    cv = BossCv(pal)
    fn(cv, "left" if view == "right" else view, st)
    cv.finish_outline()
    return cv.rgba(flip=(view == "right"))


def verify_and_save(sheet: Image.Image) -> str:
    a = np.array(sheet)
    bad = []
    if a.shape != (384, 576, 4):
        bad.append(f"shape {a.shape}")
    if not set(np.unique(a[:, :, 3])) <= {0, 255}:
        bad.append("non-binary alpha")
    if np.any(a[192:, :, 3] > 0):
        bad.append("bottom half must be empty for 4-slot sheet")
    for i, (name, _, _) in enumerate(BOSSES):
        bx, by = i * 144, 0
        blk = a[by:by + 192, bx:bx + 144]
        cols = {tuple(c) for c in blk[blk[:, :, 3] > 0][:, :3]}
        if len(cols) > 24:
            bad.append(f"{name} colors {len(cols)} > 24")
        for r in range(4):
            cells = [blk[r * 48:r * 48 + 48, c * 48:c * 48 + 48] for c in range(3)]
            for c, cell in enumerate(cells):
                ys, xs = np.nonzero(cell[:, :, 3])
                if len(ys) == 0:
                    bad.append(f"{name} r{r}c{c} empty"); continue
                hgt = ys.max() - ys.min() + 1
                wdt = xs.max() - xs.min() + 1
                if not (34 <= hgt <= 46 and 28 <= wdt <= 46):
                    bad.append(f"{name} r{r}c{c} bbox {wdt}x{hgt}")
                if xs.min() == 0 or xs.max() == 47 or ys.min() == 0 or ys.max() == 47:
                    bad.append(f"{name} r{r}c{c} touches border")
            for p0, q0 in ((0, 1), (1, 2), (0, 2)):
                if np.array_equal(cells[p0], cells[q0]):
                    bad.append(f"{name} r{r} c{p0}==c{q0}")
        print(f"{name}: {len(cols)} colors")
    if bad:
        raise RuntimeError("FantasyBoss1 QA failed:\n  " + "\n  ".join(bad))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(OUT)
    sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"wrote {OUT} (sha256={sha})")
    return sha


def build() -> Image.Image:
    sheet = Image.new("RGBA", (576, 384), (0, 0, 0, 0))
    for i, (_, fn, pal) in enumerate(BOSSES):
        bx, by = i * 144, 0
        for r, view in enumerate(["up", "right", "down", "left"]):
            for p in range(3):
                im = render_boss(fn, pal, view, p - 1)
                sheet.alpha_composite(im, (bx + p * 48, by + r * 48))
    return sheet


if __name__ == "__main__":
    verify_and_save(build())
