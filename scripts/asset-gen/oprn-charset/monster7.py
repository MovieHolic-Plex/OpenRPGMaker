"""OPRN 자체 몬스터 걷기 칩 Monster7 (묶음 m7, 절지·독충 8종) 생성기.

RM2K3 CharSet 288x256: 캐릭터 8명(4열x2행, 72x128), 블록 안 3열(걷기 0·1·2, 1 이 서 있는 발) x 4행(0 위·1 오른쪽·2 아래·3 왼쪽), 칸 24x32.
슬롯:
  0 cave_bat       동굴 박쥐 (bat-cave, bat-vampire)
  1 giant_hornet   거대 말벌 (bee-giant)
  2 widow_spider   과부 거미 (spider-cave, spider-widow)
  3 sand_scorpion  모래 전갈 (scorpion-sand)
  4 horn_beetle    뿔 딱정벌레 (beetle-horn)
  5 blade_mantis   칼날 사마귀 (mantis-blade)
  6 fire_centipede 화염 지네 (centipede-fire)
  7 soldier_ant    병정 개미 (ant-soldier)
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'public/assets/generated/charsets/Monster7.png'


class Cv:
    def __init__(s, w, h, ax, ay, pal, k=1.0):
        s.w, s.h, s.ax, s.ay, s.k = w, h, ax, ay, k
        s.names = list(pal.keys())
        s.rgb = [None] + [tuple(pal[c]) for c in s.names]
        s.ix = {c: i + 1 for i, c in enumerate(s.names)}
        s.a = np.zeros((h, w), np.int16)
        s.ol = s.ix['ol']
        yy, xx = np.mgrid[0:h, 0:w]
        s.xx, s.yy = (xx - ax + 0.5) / k - 0.5, (yy - ay + 0.5) / k - 0.5

    def c(s, n):
        return n if isinstance(n, (int, np.integer)) else s.ix[n]

    def E(s, cx, cy, rx, ry):
        return ((s.xx - cx) / (rx + 0.5)) ** 2 + ((s.yy - cy) / (ry + 0.5)) ** 2 <= 1.0

    def R(s, x0, y0, x1, y1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1))
        return (s.xx >= x0) & (s.xx <= x1) & (s.yy >= y0) & (s.yy <= y1)

    def P(s, pts):
        im = Image.new('L', (s.w, s.h), 0)
        ImageDraw.Draw(im).polygon([(s.ax + x * s.k, s.ay + y * s.k) for x, y in pts], fill=255)
        return np.array(im) > 0

    def D(s, x, y, r):
        return (s.xx - x) ** 2 + (s.yy - y) ** 2 <= r * r + 0.35

    def T(s, pts, widths):
        if not isinstance(widths, (list, tuple)):
            widths = [widths] * len(pts)
        m = np.zeros((s.h, s.w), bool)
        for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], widths, widths[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 3))
            for idx in range(n + 1):
                t = idx / n
                m |= s.D(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (w0 + (w1 - w0) * t) / 2)
        return m

    def put(s, m, ramp, ol=True):
        if ol:
            s.a[_dil(m) & ~m] = s.ol
        if isinstance(ramp, (tuple, list)):
            ids = [s.c(r) for r in ramp]
            if len(ids) == 2:
                ids = [ids[0], ids[0], ids[1]]
            l, mid, d = ids
            up, dn, lf, rt = _nb(m)
            dark = m & (~dn | ~rt)
            light = m & ~dark & (~up | ~lf)
            s.a[m] = mid
            s.a[light] = l
            s.a[dark] = d
        else:
            s.a[m] = s.c(ramp)
        return m

    def px(s, pts, col):
        col = s.c(col)
        for x, y in pts:
            X, Y = int(round(s.ax + x * s.k)), int(round(s.ay + y * s.k))
            if 0 <= X < s.w and 0 <= Y < s.h:
                s.a[Y, X] = col

    def outline(s):
        m = s.a > 0
        s.a[_dil(m) & ~m] = s.ol

    def rgba(s, flip=False):
        out = np.zeros((s.h, s.w, 4), np.uint8)
        for i, col in enumerate(s.rgb):
            if col is None:
                continue
            out[s.a == i] = (*col, 255)
        if flip:
            out = out[:, ::-1]
        return Image.fromarray(out, 'RGBA')


def _nb(m):
    up = np.zeros_like(m); up[1:] = m[:-1]
    dn = np.zeros_like(m); dn[:-1] = m[1:]
    lf = np.zeros_like(m); lf[:, 1:] = m[:, :-1]
    rt = np.zeros_like(m); rt[:, :-1] = m[:, 1:]
    return up, dn, lf, rt


def _dil(m):
    up, dn, lf, rt = _nb(m)
    return m | up | dn | lf | rt


def line(cv, p0, p1, col):
    (x0, y0), (x1, y1) = p0, p1
    n = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
    cv.px([(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n + 1)], col)


# 0: 동굴 박쥐 (Cave Bat)
BAT = dict(
    ol=(28, 20, 40), bodyL=(132, 98, 168), body=(94, 66, 130), bodyD=(62, 42, 92),
    wingL=(164, 112, 184), wing=(116, 74, 142), wingD=(74, 46, 98),
    ear=(182, 96, 132), eye=(255, 72, 92), fang=(248, 244, 252), claw=(196, 174, 142),
)


def cave_bat(cv, view, st):
    bob = [-1, 0, -2][st + 1]
    wy = [-4, 0, 4][st + 1]
    BD, WG = ('bodyL', 'body', 'bodyD'), ('wingL', 'wing', 'wingD')
    if view == 'left':
        # 먼 날개
        cv.put(cv.P([(1, -13 + bob), (8, -20 + bob + wy), (9, -12 + bob + wy // 2), (4, -9 + bob)]), WG)
        # 발톱
        cv.put(cv.T([(1, -6 + bob), (3 + st, -2 + bob)], 2), ('claw', 'bodyD'))
        # 몸통 + 귀
        body = cv.E(-1, -12 + bob, 4.2, 4.8) | cv.P([(-3, -16 + bob), (-1, -22 + bob), (1, -16 + bob)])
        body |= cv.P([(0, -16 + bob), (2, -21 + bob), (3, -15 + bob)])
        cv.put(body, BD)
        # 가까운 날개
        wpts = [(0, -13 + bob), (-8, -19 + bob - wy), (-9, -11 + bob - wy // 2), (-5, -8 + bob - wy // 3), (-2, -10 + bob)]
        cv.put(cv.P(wpts), WG)
        cv.px([(-4, -13 + bob), (-3, -13 + bob)], 'eye')
        cv.px([(-5, -10 + bob)], 'fang')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            wpts = [(2 * sg, -13 + bob), (9 * sg, -19 + bob + wy), (9 * sg, -11 + bob + wy // 2),
                    (6 * sg, -8 + bob), (3 * sg, -10 + bob)]
            cv.put(cv.P(wpts), WG)
            cv.px([(5 * sg, -15 + bob + wy // 2)], 'wingL')
            cv.px([(2 * sg, -5 + bob + (st if sg > 0 else -st)), (2 * sg, -4 + bob)], 'claw')
        ears = cv.P([(-4, -16 + bob), (-3, -22 + bob), (-1, -16 + bob)]) | cv.P([(4, -16 + bob), (3, -22 + bob), (1, -16 + bob)])
        cv.put(cv.E(0, -12 + bob, 4.2, 5.0) | ears, BD)
        if front:
            cv.px([(-3, -19 + bob), (3, -19 + bob)], 'ear')
            cv.px([(-2, -13 + bob), (2, -13 + bob)], 'eye')
            cv.px([(-1, -10 + bob), (1, -10 + bob)], 'fang')
        else:
            cv.px([(-2, -14 + bob), (0, -12 + bob), (2, -14 + bob)], 'bodyD')


# 1: 거대 말벌 (Giant Hornet)
HORNET = dict(
    ol=(34, 24, 18), yelL=(255, 228, 92), yel=(236, 182, 38), yelD=(178, 122, 20),
    blkL=(88, 76, 92), blk=(54, 44, 60), wingL=(236, 250, 255), wing=(174, 218, 242),
    eye=(224, 52, 68), sting=(214, 220, 232),
)


def giant_hornet(cv, view, st):
    bob = [0, -1, 1][st + 1]
    wy = [-3, 1, -2][st + 1]
    YL, BK, WG = ('yelL', 'yel', 'yelD'), ('blkL', 'blk', 'ol'), ('wingL', 'wing', 'wing')
    if view == 'left':
        # 날개 뒤편
        cv.put(cv.E(2, -19 + bob + wy, 4.5, 2.2), WG)
        # 복부(뒤쪽 아래로 휜 줄무늬 + 독침)
        abd = cv.E(4, -9 + bob, 4.5, 3.6)
        cv.put(abd, YL)
        cv.px([(x, y) for x in range(1, 8) for y in (-11 + bob, -8 + bob) if (x + y) % 1 == 0], 'blk')
        cv.put(cv.P([(7, -8 + bob), (10, -5 + bob + st), (6, -6 + bob)]), ('sting', 'blk'))
        # 흉부 + 머리
        cv.put(cv.E(-1, -13 + bob, 3.2, 3.0), YL)
        cv.put(cv.E(-5, -14 + bob, 2.6, 2.8), BK)
        cv.px([(-6, -15 + bob), (-5, -15 + bob)], 'eye')
        line(cv, (-6, -17 + bob), (-8, -20 + bob + st), 'ol')
        # 다리
        for lx, d in ((-2, st), (1, -st)):
            line(cv, (lx, -10 + bob), (lx - 1 + d, -4 + bob), 'ol')
        # 앞 날개
        cv.put(cv.E(0, -18 + bob - wy, 4.2, 2.0), WG)
    else:
        front = view == 'down'
        for sg in (-1, 1):
            cv.put(cv.E(6 * sg, -16 + bob + wy * sg, 3.8, 2.2), WG)
            line(cv, (3 * sg, -10 + bob), (5 * sg, -5 + bob + st * sg), 'ol')
        if front:
            cv.put(cv.E(0, -8 + bob, 4.4, 4.2), YL)
            for ry in (-10 + bob, -7 + bob):
                cv.px([(x, ry) for x in range(-3, 4)], 'blk')
            cv.px([(0, -3 + bob)], 'sting')
            cv.put(cv.E(0, -14 + bob, 3.5, 3.0), YL)
            cv.put(cv.E(0, -18 + bob, 3.0, 2.6), BK)
            cv.px([(-2, -18 + bob), (2, -18 + bob)], 'eye')
            line(cv, (-2, -20 + bob), (-4, -23 + bob), 'ol')
            line(cv, (2, -20 + bob), (4, -23 + bob), 'ol')
        else:
            cv.put(cv.E(0, -17 + bob, 3.2, 2.8), BK)
            cv.put(cv.E(0, -13 + bob, 3.6, 3.0), YL)
            cv.put(cv.E(0, -8 + bob, 4.6, 4.4), YL)
            for ry in (-10 + bob, -7 + bob):
                cv.px([(x, ry) for x in range(-3, 4)], 'blk')
            cv.px([(0, -3 + bob)], 'sting')


# 2: 과부 거미 (Widow Spider)
SPIDER = dict(
    ol=(22, 18, 32), chL=(96, 82, 124), ch=(62, 50, 88), chD=(38, 30, 58),
    redL=(255, 98, 112), red=(216, 42, 64), redD=(142, 22, 42),
    legL=(124, 102, 148), leg=(82, 64, 108), fang=(240, 232, 248),
)


def widow_spider(cv, view, st):
    CH, LG = ('chL', 'ch', 'chD'), ('legL', 'leg', 'chD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        for idx, (ox, lift) in enumerate([(-3, st), (-1, -st), (2, st), (4, -st)]):
            ly = -1 if lift > 0 else 0
            cv.put(cv.T([(ox, -9 + bob), (ox - 2, -16 + bob + ly), (ox - 4 + lift, -1 + ly)], [2.2, 2.0, 1.6]), LG)
        cv.put(cv.E(3, -12 + bob, 5.4, 5.4), CH)
        cv.px([(2, -14 + bob), (3, -13 + bob), (4, -14 + bob), (3, -12 + bob), (2, -11 + bob), (4, -11 + bob)], 'red')
        cv.px([(3, -14 + bob)], 'redL')
        cv.put(cv.E(-3, -9 + bob, 3.4, 3.0), CH)
        cv.px([(-5, -10 + bob), (-4, -10 + bob)], 'redL')
        cv.px([(-6, -7 + bob), (-5, -6 + bob)], 'fang')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            for k_i, (oy, dx) in enumerate([(-12, 8), (-10, 9), (-8, 9), (-6, 7)]):
                sw = st * sg * (1 if k_i % 2 == 0 else -1)
                cv.put(cv.T([(3 * sg, oy + bob), (6 * sg, oy - 3 + bob), (dx * sg, oy + 4 + sw + bob)], [2.2, 1.9, 1.5]), LG)
        if front:
            cv.put(cv.E(0, -13 + bob, 5.0, 4.4), CH)
            cv.px([(-1, -15 + bob), (1, -15 + bob), (0, -14 + bob), (-1, -13 + bob), (1, -13 + bob)], 'red')
            cv.put(cv.E(0, -7 + bob, 3.6, 3.0), CH)
            cv.px([(-2, -7 + bob), (-1, -8 + bob), (1, -8 + bob), (2, -7 + bob)], 'redL')
            cv.px([(-2, -4 + bob), (2, -4 + bob)], 'fang')
        else:
            cv.put(cv.E(0, -14 + bob, 3.4, 2.8), CH)
            cv.put(cv.E(0, -8 + bob, 5.2, 4.6), CH)
            cv.px([(-1, -10 + bob), (1, -10 + bob), (0, -9 + bob), (-1, -8 + bob), (1, -8 + bob)], 'red')
            cv.px([(0, -10 + bob)], 'redL')


# 3: 모래 전갈 (Sand Scorpion)
SCORPION = dict(
    ol=(44, 28, 18), shL=(238, 188, 114), sh=(198, 142, 74), shD=(144, 94, 44),
    clawL=(248, 206, 132), claw=(212, 154, 82), stg=(196, 48, 78), stgL=(252, 112, 136),
    eye=(42, 24, 28),
)


def sand_scorpion(cv, view, st):
    SH, CL = ('shL', 'sh', 'shD'), ('clawL', 'claw', 'shD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        for ox, sw in ((-2, st), (1, -st), (4, st)):
            line(cv, (ox, -5 + bob), (ox + sw, -1), 'ol')
        # 꼬리 아치 (머리 위로 말림)
        tpts = [(5, -7 + bob), (8, -12 + bob), (6, -18 + bob + st), (1, -20 + bob + st)]
        cv.put(cv.T(tpts, [3.4, 3.0, 2.6, 2.2]), SH)
        cv.put(cv.D(-1, -19 + bob + st, 2.0), ('stgL', 'stg', 'shD'))
        # 몸통
        cv.put(cv.E(1, -7 + bob, 5.2, 3.4), SH)
        cv.px([(-1, -8 + bob), (2, -8 + bob), (4, -8 + bob)], 'shD')
        # 집게발
        cv.put(cv.T([(-3, -7 + bob), (-7, -9 + bob - st)], [2.6, 3.2]) | cv.E(-7, -9 + bob - st, 2.6, 2.0), CL)
        cv.px([(-4, -8 + bob)], 'eye')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            for oy, k_i in ((-9, 0), (-7, 1), (-5, 2)):
                sw = st * sg * (1 if k_i % 2 == 0 else -1)
                line(cv, (4 * sg, oy + bob), (8 * sg, oy + 3 + sw + bob), 'ol')
        # 꼬리
        tx = st
        cv.put(cv.T([(0, -12 + bob), (tx, -18 + bob), (tx, -21 + bob)], [3.6, 3.0, 2.4]), SH)
        cv.put(cv.D(tx, -21 + bob, 2.1), ('stgL', 'stg', 'shD'))
        cv.put(cv.E(0, -8 + bob, 4.6, 4.0), SH)
        for sg in (-1, 1):
            cy = -4 + bob + st * sg if front else -13 + bob + st * sg
            cv.put(cv.T([(3 * sg, -7 + bob if front else -10 + bob), (6 * sg, cy)], [2.4, 3.0]) | cv.E(6 * sg, cy, 2.4, 2.0), CL)
        if front:
            cv.px([(-2, -6 + bob), (2, -6 + bob)], 'eye')


# 4: 뿔 딱정벌레 (Horned Beetle)
BEETLE = dict(
    ol=(20, 26, 48), arL=(112, 162, 232), ar=(68, 112, 184), arD=(40, 68, 126),
    hnL=(228, 238, 255), hn=(168, 188, 224), eye=(255, 198, 72), leg=(46, 58, 96),
)


def horn_beetle(cv, view, st):
    AR, HN = ('arL', 'ar', 'arD'), ('hnL', 'hn', 'arD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        for ox, sw in ((-2, st), (1, -st), (4, st)):
            cv.put(cv.T([(ox, -5 + bob), (ox + sw, -1)], 2.0), ('leg', 'ol'))
        cv.put(cv.E(2, -10 + bob, 5.8, 5.2), AR)
        cv.px([(1, -13 + bob), (3, -13 + bob)], 'arL')
        cv.put(cv.E(-4, -9 + bob, 3.0, 3.2), AR)
        # 거대 장수풍뎅이 뿔
        cv.put(cv.T([(-5, -11 + bob), (-9, -16 + bob - st), (-7, -20 + bob - st)], [3.0, 2.4, 1.8]), HN)
        cv.px([(-5, -9 + bob)], 'eye')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            for oy, k_i in ((-11, 0), (-8, 1), (-5, 2)):
                sw = st * sg * (1 if k_i % 2 == 0 else -1)
                cv.put(cv.T([(5 * sg, oy + bob), (8 * sg, oy + 2 + sw + bob)], 1.8), ('leg', 'ol'))
        cv.put(cv.E(0, -10 + bob, 5.6, 5.8), AR)
        line(cv, (0, -15 + bob), (0, -5 + bob), 'arD')
        if front:
            cv.put(cv.E(0, -6 + bob, 3.6, 2.8), AR)
            cv.put(cv.T([(0, -7 + bob), (st, -15 + bob), (st, -19 + bob)], [3.0, 2.4, 2.8]), HN)
            cv.px([(-2, -6 + bob), (2, -6 + bob)], 'eye')
        else:
            cv.put(cv.T([(0, -15 + bob), (st, -21 + bob)], [3.0, 2.4]), HN)


# 5: 칼날 사마귀 (Blade Mantis)
MANTIS = dict(
    ol=(22, 42, 24), grL=(156, 238, 104), gr=(98, 188, 58), grD=(56, 126, 34),
    blL=(238, 255, 214), bl=(186, 232, 144), eye=(255, 218, 68), wing=(134, 208, 92),
)


def blade_mantis(cv, view, st):
    GR, BL = ('grL', 'gr', 'grD'), ('blL', 'bl', 'grD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        # 뒷다리
        cv.put(cv.T([(1, -7 + bob), (4 - st, -1)], 2.0), GR)
        cv.put(cv.T([(-1, -7 + bob), (-2 + st, -1)], 2.0), GR)
        # 복부 + 흉부 + 삼각 머리
        cv.put(cv.E(4, -9 + bob, 4.4, 3.2), GR)
        cv.put(cv.T([(1, -10 + bob), (-2, -17 + bob)], [3.4, 2.8]), GR)
        cv.put(cv.E(-3, -20 + bob, 2.8, 2.4), GR)
        cv.px([(-5, -20 + bob), (-4, -21 + bob)], 'eye')
        # 쌍낫 앞팔
        sy = -15 + bob - st * 2
        cv.put(cv.T([(-2, -16 + bob), (-6, sy), (-8, sy + 5)], [2.2, 2.6, 1.8]), BL)
    else:
        front = view == 'down'
        for sg in (-1, 1):
            sw = st * sg
            cv.put(cv.T([(3 * sg, -7 + bob), (6 * sg, -1 + (0 if sw >= 0 else -1))], 2.0), GR)
        cv.put(cv.E(0, -9 + bob, 4.2, 4.6), GR)
        cv.put(cv.T([(0, -12 + bob), (0, -18 + bob)], [3.6, 3.0]), GR)
        cv.put(cv.P([(-4, -21 + bob), (4, -21 + bob), (0, -17 + bob)]), GR)
        for sg in (-1, 1):
            sy = -14 + bob + st * sg * 2
            cv.put(cv.T([(3 * sg, -16 + bob), (7 * sg, sy), (6 * sg, sy + 5)], [2.2, 2.6, 1.8]), BL)
        if front:
            cv.px([(-3, -20 + bob), (3, -20 + bob)], 'eye')


# 6: 화염 지네 (Flame Centipede)
CENTIPEDE = dict(
    ol=(42, 16, 18), rdL=(252, 118, 76), rd=(208, 56, 44), rdD=(138, 28, 32),
    flL=(255, 238, 112), fl=(255, 168, 52), leg=(244, 184, 72), eye=(255, 250, 180),
)


def fire_centipede(cv, view, st):
    RD, FL = ('rdL', 'rd', 'rdD'), ('flL', 'fl', 'rd')
    sw = st * 1.5
    if view == 'left':
        pts = [(4, -3), (1 - sw * 0.5, -8), (-2 + sw * 0.5, -14), (-4, -19)]
        for x, y in pts[:-1]:
            line(cv, (x - 3, y + 1), (x - 5, y + 3), 'leg')
            line(cv, (x + 3, y + 1), (x + 5, y + 2), 'leg')
        cv.put(cv.T(pts, [4.4, 4.2, 4.0, 3.6]), RD)
        cv.put(cv.D(-4, -20, 2.8), RD)
        cv.px([(-6, -20), (-5, -20)], 'eye')
        cv.px([(-2, -14), (0, -9), (2, -5)], 'flL')
        line(cv, (-6, -22), (-8, -24 + st), 'fl')
    else:
        front = view == 'down'
        pts = [(-2 + sw, -3), (2 - sw, -8), (-1 + sw * 0.6, -14), (0, -20)]
        for i_s, (x, y) in enumerate(pts):
            d = 1 if (i_s + st) % 2 == 0 else -1
            line(cv, (x - 4, y), (x - 7, y + 1 + d), 'leg')
            line(cv, (x + 4, y), (x + 7, y + 1 - d), 'leg')
        cv.put(cv.T(pts, [4.6, 4.4, 4.2, 3.8]), RD)
        cv.put(cv.E(0, -20, 3.6, 2.8), RD)
        if front:
            cv.px([(-2, -20), (2, -20)], 'eye')
            cv.put(cv.P([(-3, -18), (-4, -15), (-1, -18)]) | cv.P([(3, -18), (4, -15), (1, -18)]), FL)
            cv.px([(0, -14), (0, -9)], 'flL')
        else:
            cv.px([(0, -15), (0, -10), (0, -5)], 'rdD')


# 7: 병정 개미 (Soldier Ant)
ANT = dict(
    ol=(38, 20, 16), brL=(214, 118, 76), br=(164, 76, 44), brD=(108, 44, 26),
    jawL=(244, 214, 162), jaw=(198, 152, 96), eye=(68, 224, 198),
)


def soldier_ant(cv, view, st):
    BR, JW = ('brL', 'br', 'brD'), ('jawL', 'jaw', 'brD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        for ox, sw in ((-2, st), (1, -st), (4, st)):
            line(cv, (ox, -6 + bob), (ox + sw, -1), 'ol')
        cv.put(cv.E(5, -11 + bob, 4.4, 4.2), BR)
        cv.put(cv.E(0, -11 + bob, 3.0, 2.8), BR)
        cv.put(cv.E(-4, -13 + bob, 3.4, 3.2), BR)
        cv.put(cv.T([(-6, -12 + bob), (-9, -11 + bob + st)], [2.2, 1.4]), JW)
        cv.px([(-5, -14 + bob)], 'eye')
        line(cv, (-5, -16 + bob), (-7, -20 + bob - abs(st)), 'ol')
        line(cv, (-3, -16 + bob), (-4, -19 + bob), 'ol')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            for oy, k_i in ((-13, 0), (-10, 1), (-7, 2)):
                sw = st * sg * (1 if k_i % 2 == 0 else -1)
                line(cv, (3 * sg, oy + bob), (7 * sg, oy + 2 + sw + bob), 'ol')
        if front:
            cv.put(cv.E(0, -15 + bob, 4.2, 3.6), BR)
            cv.put(cv.E(0, -11 + bob, 2.8, 2.4), BR)
            cv.put(cv.E(0, -7 + bob, 3.6, 3.0), BR)
            for sg in (-1, 1):
                cv.put(cv.T([(2 * sg, -5 + bob), ((3 - abs(st)) * sg, -2 + bob)], [2.0, 1.4]), JW)
            cv.px([(-2, -7 + bob), (2, -7 + bob)], 'eye')
        else:
            cv.put(cv.E(0, -16 + bob, 3.6, 3.0), BR)
            cv.put(cv.E(0, -12 + bob, 2.8, 2.4), BR)
            cv.put(cv.E(0, -7 + bob, 4.4, 3.8), BR)


CHARS = [
    ('cave_bat', cave_bat, BAT),
    ('giant_hornet', giant_hornet, HORNET),
    ('widow_spider', widow_spider, SPIDER),
    ('sand_scorpion', sand_scorpion, SCORPION),
    ('horn_beetle', horn_beetle, BEETLE),
    ('blade_mantis', blade_mantis, MANTIS),
    ('fire_centipede', fire_centipede, CENTIPEDE),
    ('soldier_ant', soldier_ant, ANT),
]

FIT = {}


def fit(fn, pal):
    key = fn.__name__
    if key in FIT:
        return FIT[key]
    k = 1.0
    for _ in range(8):
        ys0, ys1, xs0, xs1 = [], [], [], []
        for view in ('up', 'left', 'down'):
            for st in (-1, 0, 1):
                cv = Cv(64, 64, 32, 48, pal, k)
                fn(cv, view, st); cv.outline()
                ys, xs = np.nonzero(cv.a)
                ys0.append(ys.min()); ys1.append(ys.max()); xs0.append(xs.min()); xs1.append(xs.max())
        h = max(ys1) - min(ys0) + 1
        wdt = max(xs1) - min(xs0) + 1
        if 19 <= h <= 28 and wdt <= 21:
            break
        if h < 19:
            k *= min(1.35, 22.0 / max(1, h), 21.0 / max(1, wdt))
        else:
            k *= min(1.0, 27.5 / h, 20.5 / wdt) * 0.99
    ay = 48 - (max(ys1) - 29)
    ax = 32 - (min(xs0) - 1) + (22 - wdt) // 2
    FIT[key] = (k, ax, ay)
    return FIT[key]


def render(fn, pal, view, st):
    fk, fax, fay = fit(fn, pal)
    cv = Cv(24, 32, fax, fay, pal, fk)
    fn(cv, 'left' if view == 'right' else view, st)
    cv.outline()
    return cv.rgba(flip=(view == 'right'))


def build():
    sheet = Image.new('RGBA', (288, 256), (0, 0, 0, 0))
    for i, (name, fn, pal) in enumerate(CHARS):
        bx, by = i % 4 * 72, i // 4 * 128
        for r, view in enumerate(['up', 'right', 'down', 'left']):
            for p in range(3):
                im = render(fn, pal, view, p - 1)
                sheet.alpha_composite(im, (bx + p * 24, by + r * 32))
        print(name, 'k=%.3f ax=%d ay=%d' % FIT[fn.__name__])
    return sheet


if __name__ == '__main__':
    sh = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sh.save(OUT)
    print('wrote', OUT)
