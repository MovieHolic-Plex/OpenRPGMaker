"""OPRN 자체 몬스터 걷기 칩 Monster8 (묶음 m8, 수생·야수·마기·마안 8종) 생성기.

RM2K3 CharSet 288x256: 캐릭터 8명(4열x2행, 72x128), 블록 안 3열 x 4행, 칸 24x32.
슬롯:
  0 giant_rat     거대 시궁쥐 (rat-giant)
  1 rock_crab     바위 대게 (crab-rock)
  2 land_shark    육상 상어·피라냐 (shark-land, fish-piranha)
  3 deep_squid    심해 오징어 (squid-deep)
  4 thunder_eel   전기 뱀장어 (eel-electric)
  5 flying_sword  부유하는 마검 (sword-flying)
  6 sand_worm     모래 지렁이 (worm-sand)
  7 floating_eye  부유하는 눈 (eye-floating)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from monster7 import Cv, line  # noqa: E402

OUT = ROOT / 'public/assets/generated/charsets/Monster8.png'

# 0: 거대 시궁쥐 (Giant Rat)
RAT = dict(
    ol=(34, 24, 28), furL=(178, 158, 146), fur=(132, 112, 102), furD=(86, 70, 66),
    pinkL=(244, 178, 186), pink=(204, 124, 138), eye=(238, 48, 68), tooth=(250, 246, 232),
)


def giant_rat(cv, view, st):
    FR, PK = ('furL', 'fur', 'furD'), ('pinkL', 'pink', 'furD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        # 분홍 꼬리
        cv.put(cv.T([(5, -6 + bob), (9, -9 + bob + st), (8, -14 + bob + st)], [2.2, 1.8, 1.4]), PK)
        for ox, sw in ((-3, st), (3, -st)):
            cv.put(cv.T([(ox, -4 + bob), (ox + sw, -1)], 2.2), PK)
        cv.put(cv.E(1, -8 + bob, 5.4, 4.2) | cv.E(-5, -9 + bob, 3.4, 2.8), FR)
        cv.put(cv.D(-3, -13 + bob, 2.0), PK)
        cv.px([(-6, -10 + bob)], 'eye')
        cv.px([(-8, -9 + bob)], 'pinkL')
        cv.px([(-7, -7 + bob)], 'tooth')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            cv.put(cv.T([(3 * sg, -4 + bob), (3 * sg, -1 + (0 if st * sg >= 0 else -1))], 2.2), PK)
        if not front:
            cv.put(cv.T([(0, -6 + bob), (st * 2, -15 + bob), (-st, -19 + bob)], [2.2, 1.8, 1.4]), PK)
        cv.put(cv.E(0, -9 + bob, 5.2, 5.2), FR)
        for sg in (-1, 1):
            cv.put(cv.D(4 * sg, -14 + bob, 2.2), PK)
        if front:
            cv.put(cv.E(0, -7 + bob, 3.6, 3.2), FR)
            cv.px([(-2, -8 + bob), (2, -8 + bob)], 'eye')
            cv.px([(0, -6 + bob)], 'pinkL')
            cv.px([(-1, -4 + bob), (1, -4 + bob)], 'tooth')


# 1: 바위 대게 (Rock Crab)
CRAB = dict(
    ol=(34, 26, 22), rkL=(198, 134, 96), rk=(154, 90, 58), rkD=(102, 54, 36),
    msL=(146, 198, 92), ms=(94, 146, 54), eye=(252, 232, 92),
)


def rock_crab(cv, view, st):
    RK, MS = ('rkL', 'rk', 'rkD'), ('msL', 'ms', 'rkD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        for ox, sw in ((-2, st), (1, -st), (4, st)):
            line(cv, (ox, -6 + bob), (ox + sw, -1), 'ol')
        cv.put(cv.E(1, -11 + bob, 6.2, 5.2), RK)
        cv.put(cv.E(2, -16 + bob, 4.2, 3.0), RK)
        cv.put(cv.E(2, -18 + bob, 3.4, 2.0), MS)
        cv.put(cv.T([(-3, -9 + bob), (-7, -11 + bob - st)], [2.8, 3.8]) | cv.E(-7, -11 + bob - st, 3.0, 2.6), RK)
        cv.px([(-4, -16 + bob), (-4, -17 + bob)], 'eye')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            for oy, k_i in ((-9, 0), (-7, 1), (-5, 2)):
                sw = st * sg * (1 if k_i % 2 == 0 else -1)
                line(cv, (5 * sg, oy + bob), (8 * sg, oy + 4 + sw + bob), 'ol')
        cv.put(cv.E(0, -11 + bob, 6.4, 5.2), RK)
        cv.put(cv.E(0, -16 + bob, 4.6, 3.0), RK)
        cv.put(cv.E(0, -18 + bob, 3.8, 2.0), MS)
        for sg in (-1, 1):
            cy = -4 + bob + st * sg if front else -13 + bob + st * sg
            cv.put(cv.E(6 * sg, cy, 3.0, 2.6), RK)
        if front:
            cv.px([(-2, -14 + bob), (2, -14 + bob)], 'eye')


# 2: 육상 상어 (Land Shark / Piranha)
SHARK = dict(
    ol=(20, 32, 52), blL=(118, 178, 232), bl=(68, 124, 184), blD=(38, 76, 128),
    bel=(232, 242, 252), belD=(178, 198, 220), eye=(255, 82, 82), mth=(168, 38, 62),
)


def land_shark(cv, view, st):
    BL, BE = ('blL', 'bl', 'blD'), ('bel', 'bel', 'belD')
    bob = [0, -1, 0][st + 1]
    if view == 'left':
        # 등지느러미 + 꼬리지느러미
        cv.put(cv.P([(-1, -14 + bob), (1, -21 + bob), (4, -14 + bob)]), BL)
        cv.put(cv.P([(5, -9 + bob), (9, -14 + bob + st), (8, -5 + bob + st)]), BL)
        for ox, sw in ((-2, st), (3, -st)):
            cv.put(cv.T([(ox, -5 + bob), (ox + sw, -1)], 2.4), BL)
        cv.put(cv.E(0, -9 + bob, 6.4, 4.4), BL)
        cv.put(cv.E(-1, -7 + bob, 4.8, 2.2), BE, ol=False)
        cv.put(cv.R(-6, -9 + bob, -2, -7 + bob), 'mth', ol=False)
        cv.px([(-6, -9 + bob), (-4, -9 + bob), (-5, -7 + bob)], 'bel')
        cv.px([(-4, -12 + bob)], 'eye')
    else:
        front = view == 'down'
        for sg in (-1, 1):
            cv.put(cv.T([(4 * sg, -5 + bob), (5 * sg, -1 + (0 if st * sg >= 0 else -1))], 2.4), BL)
        cv.put(cv.P([(-2, -15 + bob), (0, -22 + bob + st), (2, -15 + bob)]), BL)
        cv.put(cv.E(0, -10 + bob, 5.8, 5.2), BL)
        if front:
            cv.put(cv.E(0, -7 + bob, 4.4, 2.8), BE, ol=False)
            cv.put(cv.R(-3, -9 + bob, 3, -7 + bob), 'mth', ol=False)
            cv.px([(-3, -9 + bob), (-1, -9 + bob), (1, -9 + bob), (3, -9 + bob)], 'bel')
            cv.px([(-3, -12 + bob), (3, -12 + bob)], 'eye')
        else:
            cv.put(cv.P([(0, -8 + bob), (-3 + st, -3 + bob), (3 + st, -3 + bob)]), BL)


# 3: 심해 오징어 (Deep Squid)
SQUID = dict(
    ol=(36, 18, 46), sqL=(228, 108, 164), sq=(176, 64, 122), sqD=(114, 36, 82),
    spot=(252, 188, 218), eye=(255, 234, 84), pupil=(36, 18, 46),
)


def deep_squid(cv, view, st):
    SQ = ('sqL', 'sq', 'sqD')
    bob = [-1, 0, -2][st + 1]
    # 촉수 다발
    for idx, ox in enumerate((-5, -2, 1, 4)):
        sw = st * (1 if idx % 2 == 0 else -1)
        cv.put(cv.T([(ox * 0.7, -8 + bob), (ox + sw, -2 + bob)], [2.2, 1.5]), SQ)
    # 뾰족한 외투막 머리 + 좌우 지느러미
    fins = cv.P([(-7, -16 + bob), (0, -23 + bob), (7, -16 + bob), (0, -14 + bob)])
    cv.put(fins | cv.E(0, -13 + bob, 4.8, 5.6), SQ)
    cv.px([(-2, -18 + bob), (2, -16 + bob)], 'spot')
    if view == 'left':
        cv.px([(-3, -11 + bob), (-2, -11 + bob)], 'eye')
        cv.px([(-3, -10 + bob)], 'pupil')
    elif view == 'down':
        cv.px([(-2, -11 + bob), (2, -11 + bob)], 'eye')
        cv.px([(-2, -10 + bob), (2, -10 + bob)], 'pupil')


# 4: 전기 뱀장어 (Electric Eel)
EEL = dict(
    ol=(18, 28, 58), elL=(92, 206, 255), el=(46, 134, 214), elD=(26, 78, 146),
    spkL=(255, 252, 168), spk=(255, 208, 58), eye=(255, 255, 255),
)


def thunder_eel(cv, view, st):
    EL, SP = ('elL', 'el', 'elD'), ('spkL', 'spk', 'el')
    sw = st * 2
    if view == 'left':
        pts = [(6, -3), (2, -7 - st), (-2, -12 + st), (-5, -17)]
        cv.put(cv.T(pts, [2.4, 3.4, 3.8, 3.6]), EL)
        cv.put(cv.E(-5, -17, 3.2, 2.6), EL)
        cv.px([(-7, -18), (-6, -18)], 'eye')
        for x, y in [(-3, -20), (0, -15 + st), (3, -10 - st)]:
            cv.px([(x, y), (x + 1, y - 1)], 'spkL')
    else:
        front = view == 'down'
        pts = [(-3 + sw, -3), (3 - sw, -8), (-2 + sw, -14), (0, -19)]
        cv.put(cv.T(pts, [2.4, 3.4, 3.8, 3.6]), EL)
        cv.put(cv.E(0, -19, 3.4, 2.8), EL)
        cv.put(cv.P([(-2, -21), (0, -24), (2, -21)]), SP)
        if front:
            cv.px([(-2, -19), (2, -19)], 'eye')
        cv.px([(-5, -12 + st), (5, -9 - st)], 'spkL')


# 5: 부유하는 마검 (Flying Runeblade)
SWORD = dict(
    ol=(24, 22, 48), stL=(236, 248, 255), st=(164, 198, 232), stD=(98, 132, 178),
    gdL=(255, 226, 98), gd=(214, 162, 44), gdD=(148, 98, 24),
    gem=(238, 72, 168), aura=(138, 96, 242),
)


def flying_sword(cv, view, st):
    ST, GD = ('stL', 'st', 'stD'), ('gdL', 'gd', 'gdD')
    bob = [-1, 0, -2][st + 1]
    tilt = st
    # 오라 입자
    cv.px([(-6, -9 + bob - st), (6, -13 + bob + st), (-5, -18 + bob + st)], 'aura')
    if view == 'left':
        pts = [(2 - tilt, -3 + bob), (0, -15 + bob)]
        cv.put(cv.T(pts, [2.2, 3.6]) | cv.P([(-2, -3 + bob), (2 - tilt, -1 + bob), (3 - tilt, -4 + bob)]), ST)
        cv.put(cv.T([(-4, -15 + bob), (4, -16 + bob)], 2.4), GD)
        cv.put(cv.T([(0, -16 + bob), (-1 + tilt, -21 + bob)], 2.2), GD)
        cv.px([(0, -15 + bob)], 'gem')
    else:
        # 칼날
        cv.put(cv.P([(tilt, -2 + bob), (-3, -15 + bob), (3, -15 + bob)]), ST)
        line(cv, (tilt, -4 + bob), (0, -14 + bob), 'stL')
        # 날개 코등이 + 자루
        cv.put(cv.P([(-7, -17 + bob), (0, -15 + bob), (7, -17 + bob), (0, -18 + bob)]), GD)
        cv.put(cv.T([(0, -17 + bob), (0, -22 + bob)], 2.4) | cv.D(0, -23 + bob, 1.8), GD)
        if view == 'down':
            cv.px([(0, -16 + bob), (0, -17 + bob)], 'gem')


# 6: 모래 지렁이 (Sand Worm)
WORM = dict(
    ol=(46, 28, 18), wmL=(238, 178, 118), wm=(192, 128, 74), wmD=(138, 82, 44),
    mth=(118, 28, 42), fang=(252, 244, 224), sand=(224, 194, 134),
)


def sand_worm(cv, view, st):
    WM = ('wmL', 'wm', 'wmD')
    sw = st * 1.5
    # 바닥 모래 둔덕
    cv.put(cv.E(0, -2, 7.2, 2.4), ('sand', 'wm', 'wmD'))
    pts = [(0, -3), (sw, -9), (-sw * 0.6, -15), (-1 if view == 'left' else 0, -20)]
    cv.put(cv.T(pts, [5.6, 5.2, 4.8, 4.6]), WM)
    for ry in (-6, -11, -16):
        cv.px([(x, ry) for x in range(-2, 3)], 'wmD')
    if view == 'left':
        cv.put(cv.E(-3, -20, 2.6, 3.0), 'mth', ol=False)
        cv.px([(-4, -22), (-4, -18), (-2, -21)], 'fang')
    elif view == 'down':
        cv.put(cv.E(0, -20, 3.2, 2.8), 'mth', ol=False)
        cv.px([(-2, -22), (2, -22), (-2, -18), (2, -18), (0, -22)], 'fang')


# 7: 부유하는 눈 (Floating Beholder Eye)
EYE = dict(
    ol=(32, 16, 44), bdL=(196, 88, 152), bd=(144, 52, 112), bdD=(92, 28, 76),
    scl=(252, 248, 238), irL=(255, 218, 72), ir=(224, 118, 36), pup=(28, 12, 36),
    fang=(244, 236, 248),
)


def floating_eye(cv, view, st):
    BD = ('bdL', 'bd', 'bdD')
    bob = [-1, 0, -2][st + 1]
    # 4개 눈자루 촉수
    for sg in (-1, 1):
        for ox, oy in ((3, -19), (6, -15)):
            tx, ty = ox * sg, oy + bob + st * sg
            cv.put(cv.T([(2 * sg, -14 + bob), (tx, ty - 2)], [2.0, 1.5]) | cv.D(tx, ty - 2, 1.6), BD)
            cv.px([(tx, ty - 2)], 'irL')
    cv.put(cv.E(0, -11 + bob, 6.0, 5.8), BD)
    if view == 'left':
        cv.put(cv.E(-3, -12 + bob, 2.8, 3.2), 'scl', ol=False)
        cv.put(cv.E(-4, -12 + bob, 1.6, 2.0), 'ir', ol=False)
        cv.px([(-5, -12 + bob), (-5, -11 + bob)], 'pup')
        cv.px([(-4, -7 + bob), (-2, -7 + bob)], 'fang')
    elif view == 'down':
        cv.put(cv.E(0, -12 + bob, 3.6, 3.2), 'scl', ol=False)
        cv.put(cv.E(0, -12 + bob, 2.0, 2.0), 'ir', ol=False)
        cv.px([(0, -13 + bob), (0, -12 + bob), (0, -11 + bob)], 'pup')
        cv.px([(-1, -13 + bob)], 'irL')
        cv.px([(-3, -7 + bob), (-1, -7 + bob), (1, -7 + bob), (3, -7 + bob)], 'fang')
    else:
        cv.px([(-2, -13 + bob), (2, -11 + bob), (0, -9 + bob)], 'bdD')


CHARS = [
    ('giant_rat', giant_rat, RAT),
    ('rock_crab', rock_crab, CRAB),
    ('land_shark', land_shark, SHARK),
    ('deep_squid', deep_squid, SQUID),
    ('thunder_eel', thunder_eel, EEL),
    ('flying_sword', flying_sword, SWORD),
    ('sand_worm', sand_worm, WORM),
    ('floating_eye', floating_eye, EYE),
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
