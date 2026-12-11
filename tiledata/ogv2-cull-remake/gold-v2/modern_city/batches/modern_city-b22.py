#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b22 (10 interior props, hunter-gate palette).

Strict rules:
- Zero shared box34 / framed_rect templates; each sprite has bespoke 3/4 geometry & non-boxy silhouette.
- Palette locked 100% to harness/object-gen-v2/palettes/hunter-gate.json (pv=0).
- Binary alpha {0, 255} only (av=0), zero pure black #000000 (pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b22_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), CLEAR)


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def fill_area(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. mc-in-r11-hotel-capsule-pods (3x3 = 48x48)
#    롤 블라인드가 반쯤 열린 흰 캡슐 두 단과 번호 등
# ---------------------------------------------------------------------------
def gen_hotel_capsule_pods() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    rd = R["red"]
    ch = R["cha"]
    gr = R["green"]

    # Grounded contact shadow (shifted right 1px for upper-left light)
    hspan(img, 5, 45, 46, kr[0])
    hspan(img, 4, 44, 45, kr[1])

    # Stepped top HVAC ventilation manifold (non-boxy crown: x=9..38, y=1..3)
    hspan(img, 10, 37, 1, st[2])
    hspan(img, 9, 38, 2, st[5])
    hspan(img, 9, 38, 3, st[3])
    px(img, 9, 2, st[1])
    px(img, 38, 2, st[1])
    for vx in (13, 15, 17, 23, 25, 31, 33, 35):
        px(img, vx, 3, kr[1])

    # 3/4 Top fiberglass/steel roof plane of the capsule bank (y=3..9, 7px deep)
    hspan(img, 4, 9, 3, cw[1])
    hspan(img, 38, 43, 3, cw[1])
    fill_area(img, 3, 4, 44, 8, cw[4])
    hspan(img, 4, 43, 4, wh[5])  # upper-left light catch
    hspan(img, 4, 43, 8, cw[3])
    hspan(img, 3, 44, 9, wh[6])  # crisp front roof lip highlight
    # Roof bay seams & recessed inspection panels
    for sx in (17, 30):
        vspan(img, sx, 4, 8, cw[2])
    for hx in (7, 21, 35):
        hspan(img, hx, hx + 5, 6, cw[2])
        hspan(img, hx, hx + 5, 7, cw[5])
    # Roof side outlines
    vspan(img, 3, 4, 9, cw[1])
    vspan(img, 44, 4, 9, cw[0])

    # Eave overhang shadow under roof lip
    hspan(img, 3, 44, 10, kr[1])

    # Main molded white fiberglass facade body (x=3..44, y=11..42)
    fill_area(img, 3, 11, 44, 42, wh[4])
    # Directional shading across facade (brighter left, slightly cooler right)
    fill_area(img, 4, 11, 16, 42, wh[5])
    fill_area(img, 31, 11, 43, 42, wh[3])
    vspan(img, 3, 10, 42, cw[0])
    vspan(img, 44, 10, 42, kr[2])
    # Horizontal mid-deck divider between upper & lower capsule tiers (y=26..27)
    hspan(img, 4, 43, 26, cw[2])
    hspan(img, 4, 43, 27, wh[6])

    # Recessed dark kickplate plinth (x=5..42, y=43..44)
    fill_area(img, 5, 43, 42, 44, kr[1])
    hspan(img, 5, 42, 43, kr[0])

    # Helper for rounded capsule pod bezel & sleek 1px horizontal number pill badge
    pod_cols = [(5, 15), (19, 29), (33, 42)]
    pod_rows = [(13, 24, 11), (29, 40, 28)]  # (y0, y1, badge_y)

    for ci, (x0, x1) in enumerate(pod_cols):
        for ri, (y0, y1, by) in enumerate(pod_rows):
            # Sleek horizontal capsule number plate + status LED dot above pod
            bx = (x0 + x1) // 2 - 3
            hspan(img, bx, bx + 5, by, kr[0])
            led_col = gr[4] if (ci == 1 and ri == 0) else og[5]
            num_col = tl[5] if (ci + ri) % 2 == 1 else og[4]
            px(img, bx + 1, by, led_col)
            px(img, bx + 3, by, num_col)
            px(img, bx + 4, by, wh[6])

            # Rounded molded fiberglass pod bezel
            fill_area(img, x0, y0, x1, y1, cw[1])
            # Cut corners for capsule curvature
            px(img, x0, y0, wh[5] if ci == 0 else wh[4])
            px(img, x1, y0, wh[4] if ci < 2 else wh[3])
            px(img, x0, y1, wh[4])
            px(img, x1, y1, wh[3])
            # Inner bright fiberglass rim
            hspan(img, x0 + 1, x1 - 1, y1, wh[6])
            vspan(img, x1, y0 + 1, y1 - 1, cw[2])
            # Deep interior cavity base
            fill_area(img, x0 + 1, y0 + 1, x1 - 1, y1 - 1, nv[0])

    # Bespoke interior storytelling for each of the 6 pods:
    # Pod (0,0) top-left (x=6..14, y=14..23): Half-open cream blind + warm lamp + pillow & navy duvet
    fill_area(img, 6, 19, 14, 21, nv[1])
    px(img, 7, 19, og[5])  # warm reading sconce
    px(img, 7, 20, og[4])
    px(img, 8, 19, ch[7])
    # 3/4 mattress & bedding at y=21..23
    hspan(img, 6, 14, 22, wh[5])
    hspan(img, 6, 14, 23, wh[3])
    fill_area(img, 7, 21, 9, 22, wh[6])  # plump white pillow
    fill_area(img, 10, 21, 14, 23, bl[2])  # folded blue blanket
    hspan(img, 10, 13, 21, bl[4])
    # Roll blind pulled halfway down (y=14..18)
    fill_area(img, 6, 14, 14, 18, ch[7])
    hspan(img, 6, 14, 15, ch[6])
    hspan(img, 6, 14, 17, ch[6])
    hspan(img, 6, 14, 18, ch[5])
    px(img, 10, 19, wh[6])  # pull ring

    # Pod (1,0) top-mid (x=20..28, y=14..23): Closed slate-cream blind with slats
    fill_area(img, 20, 14, 28, 22, cw[4])
    for sy in (15, 17, 19, 21):
        hspan(img, 20, 28, sy, cw[2])
    hspan(img, 20, 28, 22, cw[1])
    hspan(img, 23, 25, 21, st[6])  # blind handle bar
    hspan(img, 20, 28, 23, kr[0])  # 1px bottom shadow gap

    # Pod (2,0) top-right (x=34..41, y=14..23): Open pod with glowing cyan wall TV + teal bedding
    fill_area(img, 34, 15, 41, 20, nv[1])
    fill_area(img, 35, 16, 38, 18, gl[5])  # mini wall TV glow
    px(img, 36, 16, wh[6])
    px(img, 38, 18, gl[3])
    hspan(img, 34, 41, 14, ch[6])  # rolled-up blind top
    hspan(img, 34, 41, 21, wh[5])
    fill_area(img, 39, 20, 41, 22, wh[6])  # pillow on right
    fill_area(img, 34, 21, 38, 23, tl[3])  # teal duvet
    hspan(img, 34, 38, 21, tl[4])

    # Pod (0,1) bot-left (x=6..14, y=30..39): Wide open cozy pod with deep 3/4 sheet, warm sconce & shelf
    fill_area(img, 6, 31, 14, 36, nv[1])
    hspan(img, 6, 14, 30, ch[6])  # rolled blind header
    px(img, 7, 33, og[5])  # bedside light
    px(img, 8, 33, og[3])
    hspan(img, 10, 13, 34, cw[2])  # tiny wall niche
    fill_area(img, 6, 37, 14, 39, wh[5])
    hspan(img, 6, 14, 39, cw[3])
    fill_area(img, 6, 36, 9, 37, wh[6])  # pillow
    fill_area(img, 10, 37, 14, 39, bl[3])
    hspan(img, 10, 14, 37, bl[5])

    # Pod (1,1) bot-mid (x=20..28, y=30..39): Blind 2/3 down, golden light spilling out below
    fill_area(img, 20, 30, 28, 36, ch[6])
    for sy in (31, 33, 35):
        hspan(img, 20, 28, sy, ch[5])
    hspan(img, 20, 28, 36, ch[4])
    px(img, 24, 37, wh[6])  # pull cord tab
    hspan(img, 20, 28, 37, og[5])  # warm golden light slit
    hspan(img, 20, 28, 38, og[4])
    hspan(img, 20, 28, 39, wh[5])  # illuminated white mattress edge

    # Pod (2,1) bot-right (x=34..41, y=30..39): Half-open blind + coral throw blanket
    fill_area(img, 34, 30, 41, 33, cw[4])
    hspan(img, 34, 41, 31, cw[2])
    hspan(img, 34, 41, 33, cw[1])
    fill_area(img, 34, 34, 41, 36, nv[0])
    fill_area(img, 34, 37, 41, 39, wh[4])
    fill_area(img, 34, 36, 36, 37, wh[6])  # pillow
    fill_area(img, 37, 37, 41, 39, rd[3])  # coral throw
    hspan(img, 37, 41, 37, rd[4])

    # Two sleek vertical chrome access ladders between columns (x=16..18 and x=30..32)
    for lx in (16, 30):
        vspan(img, lx, 12, 45, st[5])
        vspan(img, lx + 1, 12, 42, cw[2])  # recessed wall channel behind ladder rungs
        vspan(img, lx + 2, 12, 45, st[3])
        # Horizontal ladder rungs + dark rung shadow
        for ry in (16, 21, 26, 31, 36, 41):
            hspan(img, lx, lx + 2, ry, wh[6])
            px(img, lx + 1, ry + 1, kr[2])
        # Rubber ladder foot pads resting on floor at y=45 (breaks bottom silhouette!)
        px(img, lx, 45, kr[0])
        px(img, lx + 2, 45, kr[0])

    return img


# ---------------------------------------------------------------------------
# 2. mc-in-r11-jp-buddha-altar (3x3 = 48x48)
#    연꽃대 위 금빛 부처, 붉은 칠 단, 향로와 꽃병·초
# ---------------------------------------------------------------------------
def gen_jp_buddha_altar() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    kr = R["kuro"]
    rd = R["red"]
    mp = R["maple"]
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    tl = R["teal"]
    fl = R["foliage"]
    pk = R["pink"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Grounded shadow under bracket feet
    hspan(img, 4, 44, 46, kr[0])
    hspan(img, 3, 44, 45, kr[1])

    # --- 1)Vermilion-Lacquer Shumidan Altar Dais (x=3..44, y=24..45) ---
    # 7px deep 3/4 polished red-lacquer tabletop (y=24..30)
    fill_area(img, 4, 24, 43, 30, rd[2])
    hspan(img, 4, 43, 24, mp[1])  # back rim outline
    hspan(img, 4, 43, 25, rd[3])
    hspan(img, 5, 28, 25, rd[4])  # upper-left lacquer sheen
    hspan(img, 4, 43, 29, rd[3])
    hspan(img, 3, 44, 30, rd[4])  # front lip highlight
    vspan(img, 3, 25, 30, mp[1])
    vspan(img, 44, 25, 30, rd[0])
    # Gold corner kanagu fittings on tabletop
    for gx in (4, 5, 42, 43):
        px(img, gx, 24, ch[6])
        px(img, gx, 30, ch[7])

    # Upper cornice & overhang shadow (y=31..33)
    hspan(img, 3, 44, 31, rd[0])
    hspan(img, 4, 43, 32, ch[6])  # gilt molding band
    hspan(img, 4, 43, 33, dw[1])

    # Recessed waisted middle section of Shumidan (くびれ: x=6..41, y=34..39)
    fill_area(img, 6, 34, 41, 39, dw[1])
    vspan(img, 6, 34, 39, dw[0])
    vspan(img, 41, 34, 39, dw[0])
    for px0, px1 in ((8, 15), (17, 30), (32, 39)):
        fill_area(img, px0, 35, px1, 38, rd[1])
        hspan(img, px0, px1, 35, rd[2])
        # Gold floral medallion inside side panels
        mx = (px0 + px1) // 2
        px(img, mx, 36, ch[6])
        px(img, mx - 1, 37, ch[5])
        px(img, mx + 1, 37, ch[5])

    # Lower stepped base plinth & carved bracket feet (x=3..44, y=40..45)
    hspan(img, 4, 43, 40, ch[6])  # lower gilt molding
    fill_area(img, 3, 41, 44, 42, rd[2])
    hspan(img, 3, 44, 41, rd[3])
    vspan(img, 3, 41, 44, rd[0])
    vspan(img, 44, 41, 44, rd[0])
    # Carved bracket feet with open space beneath middle
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        fill_area(img, fx0, 43, fx1, 44, rd[1])
        hspan(img, fx0, fx1, 44, dw[1])
        px(img, fx0 + 1, 43, ch[5])
    hspan(img, 9, 20, 43, dw[0])
    hspan(img, 27, 38, 43, dw[0])

    # Embroidered triangular/rectangular Uchishiki brocade altar cloth hanging down center (x=17..30, y=27..38)
    fill_area(img, 17, 27, 30, 30, tl[2])
    for ty in range(31, 39):
        inset = (ty - 31) // 2
        hspan(img, 17 + inset, 30 - inset, ty, tl[3] if ty % 2 == 1 else tl[2])
        px(img, 17 + inset, ty, ch[6])
        px(img, 30 - inset, ty, ch[5])
    px(img, 23, 34, ch[7])
    px(img, 24, 34, og[4])
    px(img, 23, 38, ch[7])
    px(img, 24, 38, ch[7])

    # --- 2) Pointed Flame Mandorla Halo (舟形光背: x=15..32, y=2..22) ---
    halo_spans = [
        (2, 23, 24),
        (3, 22, 25),
        (4, 21, 26),
        (5, 19, 28),
        (6, 18, 29),
        (7, 17, 30),
        (8, 16, 31),
        (9, 16, 31),
        (10, 15, 32),
        (11, 15, 32),
        (12, 15, 32),
        (13, 15, 32),
        (14, 15, 32),
        (15, 16, 31),
        (16, 16, 31),
        (17, 17, 30),
        (18, 17, 30),
        (19, 18, 29),
    ]
    for hy, hx0, hx1 in halo_spans:
        hspan(img, hx0, hx1, hy, ch[5])
        # Darker antique-bronze inner field so the bright golden Buddha pops cleanly!
        if hx1 - hx0 >= 6:
            hspan(img, hx0 + 2, hx1 - 2, hy, ch[3])
        px(img, hx0 + 1, hy, ch[6])
        px(img, hx1 - 1, hy, ch[4])
        px(img, hx0, hy, ch[3])
        px(img, hx1, hy, ch[2])
    # Flame filigree tips along outer mandorla
    for fy in (5, 8, 11, 14):
        px(img, 14 if fy >= 10 else 16, fy, og[4])
        px(img, 33 if fy >= 10 else 31, fy, og[3])
    # Radiant inner head nimbus ring (bright gold ring, darker bronze interior behind head)
    for nx in range(19, 29):
        for ny in range(5, 13):
            d2 = (nx - 23.5) ** 2 + (ny - 9.0) ** 2
            if 10.5 <= d2 <= 18.5:
                px(img, nx, ny, ch[7] if nx < 24 else ch[5])
            elif d2 < 10.5:
                px(img, nx, ny, ch[2])

    # --- 3) Sculpted Lotus Pedestal (蓮華座: x=15..32, y=19..26) ---
    # Octagonal dark-bronze throne base on tabletop
    fill_area(img, 17, 24, 30, 26, ch[3])
    hspan(img, 18, 29, 25, ch[5])
    hspan(img, 16, 31, 26, dw[1])
    # Multi-petal lotus bowl (y=20..23)
    hspan(img, 16, 31, 21, ch[6])
    hspan(img, 15, 32, 22, ch[5])
    hspan(img, 17, 30, 23, ch[4])
    for lx in (16, 19, 22, 25, 28, 31):
        px(img, lx, 21, ch[7])
        px(img, lx, 22, pk[4] if lx in (19, 25, 28) else og[4])

    # --- 4) Seated Golden Buddha Statue (x=18..29, y=6..20) ---
    # Ushnisha topknot & dark snail-curl hair
    hspan(img, 23, 24, 6, kr[1])
    hspan(img, 21, 26, 7, kr[1])
    hspan(img, 21, 26, 8, kr[2])
    px(img, 22, 7, kr[3])
    # Serene golden face & elongated earlobes (y=9..12)
    fill_area(img, 22, 9, 25, 12, ch[7])
    vspan(img, 21, 10, 11, og[4])  # left earlobe
    vspan(img, 26, 10, 11, ch[5])  # right earlobe
    px(img, 22, 10, ch[4])         # closed meditative eyes
    px(img, 25, 10, ch[4])
    hspan(img, 22, 25, 12, og[4])  # chin/neck shadow separation
    # Golden monastic robes & shoulders (y=13..18)
    fill_area(img, 19, 13, 28, 17, og[4])
    fill_area(img, 19, 13, 23, 16, og[5])  # left-lit shoulder highlight
    hspan(img, 20, 27, 13, ch[7])
    px(img, 23, 14, ch[7])         # diagonal kasaya robe fold
    px(img, 24, 15, ch[6])
    px(img, 25, 16, ch[4])
    vspan(img, 18, 14, 17, ch[2])  # crisp dark bronze silhouette separation
    vspan(img, 29, 14, 17, ch[2])
    # Crossed lotus-posture knees & meditative hands in lap (y=18..20)
    hspan(img, 17, 30, 18, og[4])
    hspan(img, 18, 23, 18, ch[7])
    hspan(img, 17, 30, 19, og[3])
    hspan(img, 18, 29, 20, ch[3])
    hspan(img, 22, 25, 17, ch[7])  # dhyana mudra hands in lap

    # --- 5) Flanking Flower Vases, Candlesticks & Front Incense Burner ---
    # Outer celadon flower vases with lush lotus/sakaki arrangements (x=5..9 and x=38..42)
    for vx in (7, 40):
        # Vase body resting on tabletop (y=21..27)
        fill_area(img, vx - 1, 22, vx + 1, 26, tl[3])
        hspan(img, vx - 2, vx + 2, 24, tl[3])
        hspan(img, vx - 2, vx - 1, 24, tl[4])
        px(img, vx - 1, 21, tl[5])
        px(img, vx + 1, 21, tl[2])
        hspan(img, vx - 1, vx + 1, 27, kr[1])
        # Foliage & lotus buds (y=13..20)
        fill_area(img, vx - 2, 16, vx + 2, 20, fl[3])
        px(img, vx - 3, 17, fl[4])
        px(img, vx + 3, 17, fl[2])
        px(img, vx - 1, 14, fl[5])
        px(img, vx + 1, 15, fl[4])
        # Pink lotus blossoms
        px(img, vx, 13, pk[5])
        px(img, vx, 14, pk[4])
        px(img, vx - 2, 15, pk[4])
        px(img, vx + 2, 16, wh[6])

    # Inner tall brass candlesticks with lit flames (x=12 and x=35)
    for cx in (12, 35):
        hspan(img, cx - 1, cx + 1, 26, ch[5])  # brass base on altar
        px(img, cx - 1, 26, ch[7])
        vspan(img, cx, 21, 25, ch[6])          # brass stem
        hspan(img, cx - 1, cx + 1, 21, ch[7])  # drip pan
        vspan(img, cx, 17, 20, wh[6])          # white candle
        px(img, cx, 15, og[5])                 # flame tip
        px(img, cx, 16, wh[6])                 # flame core
        px(img, cx - 1, 16, og[4])

    # Small brass offering stands with mochi/fruit on 3/4 tabletop (x=15 and x=32)
    for ox in (15, 32):
        hspan(img, ox - 1, ox + 1, 28, ch[6])
        px(img, ox, 29, ch[4])
        px(img, ox, 27, og[5] if ox == 32 else wh[6])
        px(img, ox - 1, 27, wh[5])

    # Central 3-legged dark-bronze Koro incense burner forward on 3/4 tabletop (x=21..26, y=24..29)
    fill_area(img, 22, 25, 25, 27, kr[3])
    hspan(img, 21, 26, 26, kr[4])
    px(img, 21, 26, kr[5])
    hspan(img, 22, 25, 24, ch[6])  # gold rim & glowing ash
    px(img, 23, 24, rd[4])          # burning incense tip
    px(img, 22, 28, kr[2])          # tripod legs
    px(img, 25, 28, kr[1])
    # Delicate opaque incense smoke curl
    px(img, 23, 22, cw[5])
    px(img, 24, 21, cw[4])

    return img


# ---------------------------------------------------------------------------
# 3. mc-in-r11-jp-shoji-screen (3x3 = 48x48)
#    나무 격자에 흰 종이를 바른 쇼지, 빛이 비친다
# ---------------------------------------------------------------------------
def gen_jp_shoji_screen() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    wh = R["white"]
    cr = R["cream"]
    kn = R["kinari"]
    kr = R["kuro"]
    fl = R["foliage"]
    og = R["orange"]

    # Grounded contact shadow
    hspan(img, 2, 46, 46, kr[0])
    hspan(img, 1, 46, 45, kr[1])

    # --- 1) Overhanging Kamoi (鴨居) Hinoki Upper Lintel Beam (x=1..46, y=4..10) ---
    # 5px 3/4 top wood surface (y=4..8)
    fill_area(img, 1, 4, 46, 8, cd[4])
    hspan(img, 2, 45, 4, fw[2])  # back top edge
    hspan(img, 2, 45, 5, cd[5])  # wood grain highlight
    for gx in (7, 16, 27, 36):
        hspan(img, gx, gx + 4, 6, fw[3])
    hspan(img, 1, 46, 8, cd[6])  # crisp front top edge
    vspan(img, 1, 4, 10, fw[1])
    vspan(img, 46, 4, 10, fw[1])
    # Front face of kamoi beam & eave shadow (y=9..10)
    hspan(img, 2, 45, 9, fw[3])
    hspan(img, 2, 45, 10, dw[2])

    # Protruding top end-caps of side structural posts (x=2..4 and x=43..45 at y=2..3)
    for px0 in (2, 43):
        fill_area(img, px0, 2, px0 + 2, 3, cd[5])
        hspan(img, px0, px0 + 2, 2, fw[2])

    # Left & Right Structural Hinoki Posts (x=2..4 and x=43..45, y=10..44)
    for px0, shade in ((2, 0), (43, 1)):
        vspan(img, px0, 10, 44, fw[2 - shade])
        vspan(img, px0 + 1, 10, 44, cd[5 - shade])
        vspan(img, px0 + 2, 10, 44, fw[3 - shade])

    # --- 2) Bottom Shikii (敷居) Double-Track Sliding Threshold Sill (x=1..46, y=40..45) ---
    # 4px 3/4 top surface showing twin sliding grooves!
    fill_area(img, 1, 40, 46, 43, cd[4])
    hspan(img, 5, 42, 40, dw[2])  # rear sliding groove
    hspan(img, 5, 42, 41, cd[5])  # wooden ridge between tracks
    hspan(img, 5, 42, 42, dw[2])  # front sliding groove
    hspan(img, 1, 46, 43, cd[6])  # front sill lip highlight
    hspan(img, 1, 46, 44, fw[2])  # front vertical face of sill
    vspan(img, 1, 40, 44, fw[1])
    vspan(img, 46, 40, 44, fw[1])

    # --- 3) Open sunlit gap on far right (x=40..42, y=11..39) where right door slid slightly ajar! ---
    fill_area(img, 40, 11, 42, 34, cr[6])  # bright outdoor daylight
    # Angled green bamboo culm & natural leaf sprays glimpsed outside
    vspan(img, 42, 13, 22, fl[3])
    vspan(img, 41, 22, 33, fl[3])
    for lx, ly, lc in ((40, 15, fl[5]), (41, 16, fl[4]), (40, 20, fl[4]),
                       (42, 25, fl[5]), (40, 27, fl[4])):
        px(img, lx, ly, lc)
    # Warm sunlit engawa floor strip visible at bottom of gap
    fill_area(img, 40, 35, 42, 39, og[5])
    hspan(img, 40, 42, 35, og[3])

    # Helper to draw one Shoji sliding door panel with sunlit backlight & kumiko lattice
    def draw_shoji_panel(x0: int, x1: int, y_top: int, y_bot: int, pull_left: bool, sun_shift: int) -> None:
        # Outer cedar frame stiles & rails
        fill_area(img, x0, y_top, x1, y_bot, fw[3])
        vspan(img, x0, y_top, y_bot, fw[2])
        vspan(img, x1, y_top, y_bot, dw[2])
        hspan(img, x0 + 1, x1 - 1, y_top, cd[4])

        # Lower wooden kickboard (腰板: last 6px above bottom rail)
        kb_top = y_bot - 6
        hspan(img, x0 + 1, x1 - 1, kb_top, fw[2])
        fill_area(img, x0 + 1, kb_top + 1, x1 - 1, y_bot - 1, cd[3])
        for vx in range(x0 + 2, x1 - 1, 2):
            vspan(img, vx, kb_top + 1, y_bot - 1, cd[4])
        hspan(img, x0 + 1, x1 - 1, y_bot, dw[2])

        # Translucent washi paper area (x0+1..x1-1, y_top+1..kb_top-1)
        py0, py1 = y_top + 1, kb_top - 1
        for yy in range(py0, py1 + 1):
            for xx in range(x0 + 1, x1):
                # Diagonal warm sunbeam glow across paper
                diag = (xx - 5) + (yy - 11) * 0.7 + sun_shift
                if 8 <= diag <= 23:
                    col = wh[6]
                elif 4 <= diag <= 28:
                    col = cr[6]
                else:
                    col = cr[4]
                px(img, xx, yy, col)

        # Soft dappled bamboo-leaf shadow cast gently through translucent paper
        if sun_shift == 0:
            for lx, ly in ((x0 + 4, py0 + 3), (x0 + 5, py0 + 4), (x0 + 6, py0 + 4),
                           (x0 + 3, py0 + 6), (x0 + 4, py0 + 7)):
                if x0 + 1 <= lx < x1 and py0 <= ly <= py1:
                    px(img, lx, ly, cr[4])

        # Fine 1px Kumiko wooden lattice bars (2 vertical, 4 horizontal)
        w_in = (x1 - 1) - (x0 + 1)
        c1 = x0 + 1 + w_in // 3
        c2 = x0 + 1 + (2 * w_in) // 3
        for cx in (c1, c2):
            vspan(img, cx, py0, py1, cd[3])
        for r_idx in range(1, 5):
            ry = py0 + (r_idx * (py1 - py0 + 1)) // 5
            hspan(img, x0 + 1, x1 - 1, ry, cd[3])

        # Dark oval Hikite (引手) recessed finger pull
        hx = x0 + 1 if pull_left else x1 - 1
        hy = (py0 + kb_top) // 2 + 2
        px(img, hx, hy, dw[1])
        px(img, hx, hy + 1, dw[0])

    # Panel 1 (left, rear track: x=5..17, y=11..40)
    draw_shoji_panel(5, 17, 11, 40, pull_left=False, sun_shift=0)
    # Panel 3 (right, rear track slid 3px left to reveal garden gap: x=28..39, y=11..40)
    draw_shoji_panel(28, 39, 11, 40, pull_left=False, sun_shift=-4)
    # Panel 2 (center, front track overlapping 1px & stepped 2px down onto front groove: x=16..29, y=11..42)
    draw_shoji_panel(16, 29, 11, 42, pull_left=True, sun_shift=2)
    # Subtle 1px overlap shadow cast by front-track center panel onto rear panels
    vspan(img, 15, 11, 40, kn[2])
    vspan(img, 30, 11, 40, kn[2])

    return img


# ---------------------------------------------------------------------------
# 4. mc-in-r11-jp-tokonoma (3x3 = 48x48)
#    이케바나 꽃병, 붓글씨 족자와 향 접시
# ---------------------------------------------------------------------------
def gen_jp_tokonoma() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    ms = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]
    tl = R["teal"]
    ti = R["tile"]
    fl = R["foliage"]
    rd = R["red"]
    pk = R["pink"]
    ch = R["cha"]
    kr = R["kuro"]

    # Grounded contact shadow
    hspan(img, 3, 45, 46, kr[0])
    hspan(img, 2, 45, 45, kr[1])

    # --- 1) Top Alcove Ceiling Cap & Otoshigake Lintel (x=2..45, y=3..10) ---
    # 6px 3/4 top timber cap (y=3..8)
    fill_area(img, 2, 3, 45, 8, fw[3])
    hspan(img, 3, 44, 3, dw[2])
    hspan(img, 3, 44, 4, cd[5])
    for gx in (6, 18, 36):
        hspan(img, gx, gx + 5, 6, fw[4])
    hspan(img, 2, 45, 8, cd[5])  # front edge highlight
    vspan(img, 2, 3, 10, dw[2])
    vspan(img, 45, 3, 10, dw[1])
    # Otoshigake lintel front face & recessed eave shadow
    hspan(img, 3, 44, 9, fw[2])
    hspan(img, 3, 44, 10, dw[1])

    # --- 2) Recessed Juraku Earthen Plaster Back Walls (y=11..32) ---
    # Left main tokonoma alcove back wall (x=5..30)
    fill_area(img, 5, 11, 30, 32, ms[2])
    # Subtle plaster mottling & inner corner depth shadows
    vspan(img, 5, 11, 32, ms[0])
    vspan(img, 6, 11, 32, ms[1])
    hspan(img, 5, 30, 11, ms[0])
    for mx, my in ((8, 15), (25, 14), (27, 19), (8, 26)):
        px(img, mx, my, ms[3])

    # Right bay Chigaidana (staggered shelf nook) back wall (x=34..42, y=11..32)
    fill_area(img, 34, 11, 42, 32, st[2])
    vspan(img, 34, 11, 32, st[1])
    hspan(img, 34, 42, 11, st[0])

    # Left & Right Outer Hinoki Posts (x=3..4 and x=43..44)
    for px0 in (3, 43):
        vspan(img, px0, 9, 39, fw[3])
        vspan(img, px0 + 1, 9, 39, fw[2])

    # --- 3) Raised 3/4 Keyaki-Wood Tokoita Platform & Lacquered Tokogamachi Beam (x=2..45, y=33..44) ---
    # 7px deep 3/4 polished wood platform top (y=33..39)
    fill_area(img, 3, 33, 44, 39, wd[4])
    hspan(img, 5, 42, 33, dw[2])  # inner wall seam
    hspan(img, 4, 43, 34, wd[5])
    for wx in (7, 16, 26, 36):
        hspan(img, wx, wx + 5, 36, wd[5])
        hspan(img, wx + 2, wx + 6, 38, wd[3])
    hspan(img, 2, 45, 39, cd[5])  # front platform edge catchlight

    # 5px Lacquered Darkwood Tokogamachi (床框) Front Beam (y=40..44)
    fill_area(img, 2, 40, 45, 44, dw[2])
    hspan(img, 2, 45, 40, dw[1])  # crisp break below platform lip
    hspan(img, 3, 44, 41, wd[3])  # glossy lacquer sheen band
    hspan(img, 3, 44, 44, dw[0])
    vspan(img, 2, 39, 44, dw[0])
    vspan(img, 45, 39, 44, dw[0])

    # --- 4) Gnarled Natural-Trunk Tokobashira (床柱) Divider Pillar (x=31..33, y=1..39) ---
    # Rises 2px proud at top for iconic asymmetric Japanese joinery silhouette!
    fill_area(img, 31, 1, 33, 2, dw[3])
    px(img, 31, 1, wd[5])
    for ty in range(3, 40):
        # Slight organic gnarled bark contour modulation
        c_l = wd[4] if ty % 7 != 3 else wd[3]
        c_m = dw[3] if ty % 5 != 0 else wd[4]
        c_r = dw[1]
        px(img, 31, ty, c_l)
        px(img, 32, ty, c_m)
        px(img, 33, ty, c_r)
    hspan(img, 31, 33, 39, dw[0])  # base seated on platform

    # --- 5) Hanging Sumi-e Calligraphy Scroll (掛け軸: x=9..20, y=12..30) ---
    # Hanging cord & nail
    px(img, 14, 12, ch[6])
    px(img, 13, 13, ch[4])
    px(img, 15, 13, ch[4])
    # Top wooden rod & brocade silk mounting
    hspan(img, 9, 20, 14, dw[2])
    fill_area(img, 10, 15, 19, 29, ti[3])
    vspan(img, 10, 15, 29, ti[4])
    vspan(img, 19, 15, 29, ti[1])
    # Gold Ichimonji horizontal brocade strips
    hspan(img, 11, 18, 16, ch[6])
    hspan(img, 11, 18, 28, ch[6])
    # Crisp white washi scroll paper (x=11..18, y=17..27)
    fill_area(img, 11, 17, 18, 27, wh[5])
    vspan(img, 11, 17, 27, wh[6])
    # Bold vertical calligraphy brush strokes + red hanko seal
    for cx, cy in ((14, 18), (15, 18), (14, 19), (13, 20), (15, 20),
                   (14, 22), (13, 23), (15, 23), (14, 24),
                   (14, 26), (15, 26)):
        px(img, cx, cy, ik[0])
    px(img, 16, 19, ik[2])
    px(img, 13, 25, ik[2])
    px(img, 17, 26, rd[3])  # vermilion hanko stamp!
    # Bottom roller rod & protruding ivory jikusaki knobs
    hspan(img, 10, 19, 30, dw[1])
    px(img, 9, 30, cd[6])
    px(img, 20, 30, cd[5])

    # --- 6) Ikebana Flower Arrangement on 3/4 Platform (x=21..29, y=21..37) ---
    # Shadow on platform
    hspan(img, 23, 28, 37, dw[1])
    # Dark glazed ceramic tall vase / suiban (x=23..27, y=31..36)
    fill_area(img, 23, 32, 27, 36, ti[1])
    vspan(img, 23, 32, 35, ti[3])
    px(img, 24, 32, ti[4])  # ceramic highlight
    hspan(img, 23, 27, 31, ti[2])
    # Sweeping asymmetric plum branch & pine needles
    for bx, by in ((25, 30), (25, 29), (24, 28), (23, 27), (22, 26), (21, 24),
                   (26, 28), (27, 26), (28, 24), (29, 23)):
        px(img, bx, by, dw[2])
    # Pine foliage cluster
    for fx, fy in ((23, 29), (24, 30), (26, 29), (27, 30), (22, 27), (28, 26)):
        px(img, fx, fy, fl[3])
    px(img, 23, 28, fl[5])
    px(img, 27, 29, fl[4])
    # Crimson & pink plum blossoms
    for rx, ry, rc in ((21, 23, rd[4]), (22, 24, pk[5]), (24, 26, rd[3]),
                       (27, 25, pk[4]), (28, 23, rd[4]), (29, 22, pk[5])):
        px(img, rx, ry, rc)

    # --- 7) Celadon Incense Dish (香皿) forward on 3/4 Platform (x=11..16, y=35..38) ---
    hspan(img, 12, 16, 38, dw[1])  # shadow
    hspan(img, 11, 15, 37, tl[3])
    hspan(img, 12, 14, 36, tl[5])
    px(img, 14, 36, rd[4])  # glowing ember tip
    # Wisp of incense smoke rising cleanly over dark plaster/scroll margin
    px(img, 14, 34, cw[4])
    px(img, 15, 33, cw[5])
    px(img, 14, 32, cw[4])

    # --- 8) Right Bay Chigaidana Staggered Shelves & Mini Tea Caddy (x=34..42) ---
    # Upper shelf (x=34..39, y=18..19)
    hspan(img, 34, 39, 18, cd[5])
    hspan(img, 34, 39, 19, fw[2])
    vspan(img, 39, 18, 22, fw[2])  # bent drop post (海老束)
    # Ceramic chaire tea caddy on upper shelf
    fill_area(img, 35, 15, 37, 17, ch[5])
    px(img, 35, 15, ch[7])
    px(img, 36, 14, wh[5])  # ivory lid
    # Lower staggered shelf (x=37..42, y=23..24)
    hspan(img, 37, 42, 23, cd[5])
    hspan(img, 37, 42, 24, fw[2])
    # Tiny celadon pot on lower shelf
    fill_area(img, 39, 20, 41, 22, tl[4])
    px(img, 40, 19, fl[5])
    # Small sliding Jibukuro floor cupboard at base of right bay (x=34..42, y=28..33)
    fill_area(img, 34, 29, 42, 33, cd[3])
    hspan(img, 34, 42, 28, cd[5])
    vspan(img, 38, 29, 33, fw[1])
    px(img, 37, 31, dw[1])
    px(img, 39, 31, dw[1])

    return img


# ---------------------------------------------------------------------------
# 5. mc-in-r11-svc-arcade-shopfront (3x3 = 48x48)
#    줄무늬 어닝과 마네킹 쇼윈도, 간판
# ---------------------------------------------------------------------------
def gen_svc_arcade_shopfront() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    cn = R["concrete"]
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    pk = R["pink"]
    wh = R["white"]
    cw = R["coolwhite"]
    og = R["orange"]
    ch = R["cha"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    gl = R["glass"]
    fl = R["foliage"]
    kr = R["kuro"]

    # Grounded contact shadow (with irregular extensions for potted plant & A-frame board)
    hspan(img, 2, 46, 46, kr[0])
    hspan(img, 1, 46, 45, kr[1])

    # --- 1) 5px 3/4 Top Soffit Header Slab (x=4..43, y=2..7) ---
    fill_area(img, 4, 2, 43, 6, cn[3])
    hspan(img, 5, 42, 2, cn[1])
    hspan(img, 5, 42, 3, cn[5])
    hspan(img, 4, 43, 7, cn[6])  # front lip highlight
    vspan(img, 4, 3, 14, cn[1])
    vspan(img, 43, 3, 14, cn[0])
    # Two gooseneck sign spotlights mounted on top soffit
    for sx in (13, 34):
        px(img, sx, 1, st[3])
        px(img, sx, 2, st[5])
        px(img, sx, 7, og[5])

    # --- 2) Illuminated Boutique Signboard Fascia (x=5..42, y=8..14) ---
    fill_area(img, 5, 8, 42, 14, nv[1])
    hspan(img, 5, 42, 8, ch[5])   # brass upper sign trim
    hspan(img, 5, 42, 14, ch[4])  # brass lower sign trim
    # Chic dress/hanger emblem badge on left of sign (x=7..11, y=9..13)
    fill_area(img, 7, 9, 11, 13, rd[3])
    px(img, 9, 10, og[5])
    hspan(img, 8, 10, 11, wh[6])
    hspan(img, 8, 10, 12, pk[5])
    # Clean readable pixel word "MODE" + gold star accent (x=15..38, y=10..12)
    # M (x=15..19)
    vspan(img, 15, 10, 12, wh[6])
    px(img, 16, 10, wh[6])
    px(img, 17, 11, cw[5])
    px(img, 18, 10, wh[6])
    vspan(img, 19, 10, 12, wh[6])
    # O (x=21..24)
    vspan(img, 21, 10, 12, wh[6])
    vspan(img, 24, 10, 12, wh[6])
    hspan(img, 22, 23, 10, wh[6])
    hspan(img, 22, 23, 12, cw[5])
    # D (x=26..29)
    vspan(img, 26, 10, 12, wh[6])
    hspan(img, 27, 28, 10, wh[6])
    px(img, 29, 11, wh[6])
    hspan(img, 27, 28, 12, cw[5])
    # E (x=31..34)
    vspan(img, 31, 10, 12, wh[6])
    hspan(img, 32, 34, 10, wh[6])
    hspan(img, 32, 33, 11, cw[5])
    hspan(img, 32, 34, 12, cw[5])
    # Gold sparkle accent (x=37..39)
    px(img, 38, 10, og[5])
    hspan(img, 37, 39, 11, og[5])
    px(img, 38, 11, wh[6])
    px(img, 38, 12, og[4])

    # --- 3) Projecting 3/4 Sloped Striped Fabric Awning (x=1..46, y=15..23) ---
    # Steps outward left/right as the awning projects toward the viewer!
    for ay in range(15, 22):
        flare = (ay - 15) // 2  # tapers slightly from wall (x=3..44) out to front (x=1..46)
        ax0, ax1 = 3 - flare, 44 + flare
        for ax in range(ax0, ax1 + 1):
            stripe = ((ax - 1) // 4) % 2
            if stripe == 0:
                # Coral-crimson stripe shaded along 3/4 slope
                if ay == 15:
                    c = rd[2]
                elif ay <= 18:
                    c = rd[4]
                elif ay == 20:
                    c = rd[5]  # front awning bend highlight
                else:
                    c = rd[3]
            else:
                # Cream-white stripe shaded along 3/4 slope
                if ay == 15:
                    c = cw[3]
                elif ay <= 18:
                    c = wh[5]
                elif ay == 20:
                    c = wh[6]
                else:
                    c = cw[4]
            px(img, ax, ay, c)
        px(img, ax0, ay, rd[1])
        px(img, ax1, ay, rd[0])

    # Scalloped hanging valance fringe (y=22..23)
    for ax in range(1, 47):
        stripe = ((ax - 1) // 4) % 2
        in_scallop = (ax - 1) % 4 in (1, 2)
        px(img, ax, 22, rd[3] if stripe == 0 else cw[4])
        if in_scallop:
            px(img, ax, 23, rd[2] if stripe == 0 else cw[3])
        else:
            px(img, ax, 23, kr[1])  # notch shadow

    # --- 4) Shopfront Wall, Display Window & Boutique Doorway (x=3..44, y=24..44) ---
    fill_area(img, 3, 24, 44, 44, fw[3])
    vspan(img, 3, 24, 44, dw[1])
    vspan(img, 44, 24, 44, dw[0])
    hspan(img, 3, 44, 24, dw[0])  # deep awning cast shadow

    # Left/Center Illuminated Mannequin Display Window (x=5..29, y=25..38)
    fill_area(img, 5, 25, 29, 38, nv[0])      # deep boutique interior
    fill_area(img, 6, 26, 28, 37, nv[1])      # warm-lit display stage backdrop
    hspan(img, 6, 28, 36, fw[4])              # 3/4 display stage wood floor inside window
    hspan(img, 6, 28, 37, fw[3])

    # Mannequin 1 (left, x=8..14): Tailored coral blazer (nipped waist!) + white pleated skirt on brass stand
    px(img, 11, 27, cw[5])                    # mannequin neck/form knob
    hspan(img, 9, 13, 28, rd[5])              # shoulders
    hspan(img, 9, 13, 29, rd[4])
    hspan(img, 10, 12, 30, rd[4])             # tailored nipped waist!
    hspan(img, 9, 13, 31, rd[3])              # blazer peplum
    px(img, 11, 28, wh[6])                    # white blouse V-neck
    px(img, 11, 29, wh[5])
    hspan(img, 10, 12, 32, wh[6])             # flared white skirt
    hspan(img, 9, 13, 33, wh[6])
    hspan(img, 9, 13, 34, cw[4])
    px(img, 10, 34, wh[6])
    vspan(img, 11, 35, 36, ch[6])             # brass stand pole
    hspan(img, 10, 12, 37, ch[5])

    # Mannequin 2 (center, x=17..23): Tailored sky-blue trench dress + golden scarf
    px(img, 20, 27, cw[5])
    hspan(img, 18, 22, 28, bl[5])             # shoulders
    hspan(img, 18, 22, 29, bl[4])
    hspan(img, 19, 21, 30, bl[4])             # tailored waist!
    fill_area(img, 18, 31, 22, 33, bl[4])     # A-line coat hem
    vspan(img, 18, 31, 33, bl[5])
    vspan(img, 22, 31, 33, bl[2])
    hspan(img, 19, 21, 28, og[5])             # gold scarf
    px(img, 21, 29, og[4])
    vspan(img, 20, 34, 36, ch[6])
    hspan(img, 19, 21, 37, ch[5])

    # Small handbag display cube on right of window (x=25..27, y=33..37)
    fill_area(img, 25, 35, 27, 37, wh[5])
    fill_area(img, 25, 33, 27, 34, pk[4])     # pink handbag
    px(img, 26, 32, ch[6])                    # bag handle

    # Crisp diagonal glass window highlights & brass window frame
    for d in range(5):
        px(img, 7 + d, 26 + d, gl[6])
        px(img, 23 + (d % 3), 26 + d, gl[5])
    hspan(img, 5, 29, 38, wh[6])              # 3/4 window sill top edge
    hspan(img, 5, 29, 39, cd_or_fw := ch[5])  # brass sill lip
    # Wood wainscot bulkhead under show window (x=5..29, y=40..44)
    fill_area(img, 5, 40, 29, 44, fw[2])
    for wx in (7, 15, 23):
        fill_area(img, wx, 41, wx + 4, 43, fw[3])
        hspan(img, wx, wx + 4, 41, fw[4])

    # Right Recessed Glass Boutique Doorway (x=32..42, y=25..44)
    fill_area(img, 32, 25, 42, 44, dw[2])
    fill_area(img, 33, 26, 41, 42, gl[2])
    fill_area(img, 34, 27, 40, 39, gl[3])
    # Warm boutique interior glow through door glass + hanging OPEN plaque
    fill_area(img, 35, 29, 39, 32, og[5])
    hspan(img, 36, 38, 30, rd[3])
    px(img, 37, 28, ch[6])                    # hanging chain
    vspan(img, 34, 33, 37, ch[6])             # brass door pull bar
    # Doorstep welcome mat (3/4 floor depth)
    fill_area(img, 33, 43, 41, 44, rd[2])
    hspan(img, 34, 40, 43, rd[4])

    # --- 5) Foreground Sidewalk Props Breaking Left & Right Silhouette ---
    # Left: Lush potted boutique plant (x=1..6, y=35..45)
    fill_area(img, 2, 41, 5, 45, ch[4])       # terracotta pot
    vspan(img, 2, 41, 44, ch[6])
    hspan(img, 1, 6, 40, ch[6])               # pot rim
    for fx, fy, fc in ((3, 35, fl[5]), (4, 35, fl[4]), (2, 36, fl[5]), (5, 36, fl[3]),
                       (1, 37, fl[4]), (3, 37, fl[4]), (6, 37, fl[2]),
                       (2, 38, fl[3]), (4, 38, fl[5]), (5, 39, fl[2]), (3, 39, fl[3])):
        px(img, fx, fy, fc)

    # Right: Wooden A-frame sidewalk menu/sale chalkboard (x=41..46, y=36..45)
    vspan(img, 41, 36, 45, ch[5])             # front A-frame leg
    vspan(img, 46, 37, 45, dw[2])             # rear A-frame leg (3/4 depth!)
    fill_area(img, 42, 37, 45, 43, wh[6])     # white promo board
    hspan(img, 41, 45, 36, ch[6])             # wooden top cap
    hspan(img, 42, 44, 38, rd[4])             # "SALE" red banner
    hspan(img, 42, 44, 40, nv[2])
    hspan(img, 42, 43, 42, bl[4])
    vspan(img, 42, 44, 45, ch[4])
    vspan(img, 45, 44, 45, ch[3])

    return img


# ---------------------------------------------------------------------------
# 6. mc-in-r11-svc-washer-row (3x3 = 48x48)
#    파랑 패널 드럼 세탁기 셋과 위 세제 자판 선반
# ---------------------------------------------------------------------------
def gen_svc_washer_row() -> Image.Image:
    img = new_canvas(3, 3)  # 48x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    bl = R["blue"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    ch = R["cha"]
    kr = R["kuro"]

    # Grounded shadow
    hspan(img, 3, 45, 46, kr[0])
    hspan(img, 2, 45, 45, kr[1])

    # --- 1) Upper Wall-Frame Detergent Shelf & Coin Soap Dispenser (x=4..43, y=3..18) ---
    # Rear steel mounting stanchions connecting shelf & dispenser solidly down to washers
    for sx in (6, 29, 34, 41):
        vspan(img, sx, 13, 19, st[2])
        vspan(img, sx + 1, 13, 19, st[4])

    # Left/Center Brushed-Steel 3/4 Shelf Deck (x=4..31, y=11..14)
    fill_area(img, 4, 11, 31, 13, st[4])
    hspan(img, 5, 30, 11, st[2])
    hspan(img, 4, 31, 13, st[6])  # bright front lip
    hspan(img, 4, 31, 14, st[1])  # underside shadow

    # Wicker laundry basket piled with folded towels on left of shelf (x=6..14, y=4..12)
    fill_area(img, 6, 8, 14, 12, ch[5])
    hspan(img, 6, 14, 9, ch[4])
    hspan(img, 6, 14, 11, ch[3])
    vspan(img, 6, 8, 12, ch[6])
    # Folded pink & white towels heaped in basket
    fill_area(img, 7, 6, 13, 7, pk[4])
    hspan(img, 7, 12, 6, pk[5])
    fill_area(img, 8, 4, 13, 5, wh[6])
    hspan(img, 8, 13, 5, cw[4])

    # Colorful detergent & fabric-softener jugs on center of shelf (x=16..29, y=4..12)
    # Cobalt detergent jug with handle & orange cap (x=16..20)
    fill_area(img, 16, 6, 20, 12, bl[4])
    vspan(img, 16, 6, 12, bl[5])
    px(img, 20, 8, st[4])         # cutout handle hole
    fill_area(img, 17, 9, 19, 11, wh[6])  # label
    px(img, 18, 10, og[4])
    hspan(img, 17, 19, 4, og[5])  # orange measuring cap
    hspan(img, 17, 19, 5, og[4])
    # Mint-teal softener bottle (x=22..25)
    fill_area(img, 22, 7, 25, 12, tl[4])
    vspan(img, 22, 7, 12, tl[5])
    hspan(img, 23, 24, 5, wh[6])
    hspan(img, 23, 24, 6, cw[4])
    fill_area(img, 23, 9, 24, 10, wh[6])
    # Coral bleach/pods box (x=26..29)
    fill_area(img, 26, 7, 29, 12, rd[4])
    hspan(img, 26, 29, 7, rd[5])
    hspan(img, 27, 28, 9, wh[6])

    # Right Compact Coin Detergent Vending Machine (x=33..43, y=3..17)
    # 4px 3/4 top plane (y=3..6)
    fill_area(img, 33, 3, 43, 6, cw[4])
    hspan(img, 34, 42, 3, cw[1])
    hspan(img, 33, 43, 6, wh[6])  # front lip
    # Front cabinet of soap vendor (y=7..17)
    fill_area(img, 33, 7, 43, 17, bl[3])
    vspan(img, 33, 4, 17, nv[1])
    vspan(img, 43, 4, 17, nv[0])
    # 2 mini packet display windows + coin mechanism + dispense slot
    fill_area(img, 35, 8, 37, 11, wh[6])
    px(img, 36, 9, og[5])
    px(img, 36, 10, bl[4])
    fill_area(img, 39, 8, 41, 11, wh[6])
    px(img, 40, 9, pk[4])
    px(img, 40, 10, tl[4])
    vspan(img, 41, 13, 15, st[5])  # coin slot plate
    fill_area(img, 35, 14, 39, 15, kr[1])  # packet dispense slot
    hspan(img, 33, 43, 17, nv[0])

    # --- 2) Three Heavy Commercial Drum Washing Machines (x=2..15, 17..30, 32..45) ---
    washer_x = [(2, 15), (17, 30), (32, 45)]
    for wi, (x0, x1) in enumerate(washer_x):
        # 6px deep 3/4 enameled steel washer top (y=19..24)
        fill_area(img, x0, 19, x1, 24, cw[4])
        hspan(img, x0 + 1, x1 - 1, 19, cw[1])  # back top edge
        hspan(img, x0 + 1, x1 - 1, 20, wh[5])  # upper-left sheen
        # Soap drawer seam on left of top plane
        hspan(img, x0 + 2, x0 + 5, 22, cw[2])
        hspan(img, x0, x1, 24, wh[6])          # crisp front top edge

        # Blue Control Fascia Panel (파랑 패널: y=25..29)
        fill_area(img, x0, 25, x1, 28, bl[3])
        hspan(img, x0 + 1, x1 - 1, 25, bl[4])
        hspan(img, x0, x1, 29, nv[1])
        # Digital LED display, rotary knob & silver coin acceptor
        fill_area(img, x0 + 2, 26, x0 + 5, 27, kr[0])
        px(img, x0 + 3, 26, tl[5] if wi != 1 else og[5])
        px(img, x0 + 4, 27, tl[4] if wi != 1 else og[4])
        fill_area(img, x0 + 7, 26, x0 + 8, 27, wh[6])  # dial knob
        fill_area(img, x1 - 3, 26, x1 - 2, 28, st[5])  # coin slot
        px(img, x1 - 2, 27, kr[1])

        # White Front Cabinet (y=30..42)
        fill_area(img, x0, 30, x1, 42, wh[4])
        vspan(img, x0 + 1, 30, 42, wh[5])  # left highlight
        vspan(img, x1 - 1, 30, 42, cw[3])  # right shade
        vspan(img, x0, 20, 43, cw[0])
        vspan(img, x1, 20, 43, kr[2])
        hspan(img, x0, x1, 43, kr[1])      # recessed kick base
        # Rubber leveling feet at y=44..45
        fill_area(img, x0 + 1, 44, x0 + 2, 45, kr[0])
        fill_area(img, x1 - 2, 44, x1 - 1, 45, kr[0])

        # Circular Chrome Porthole Drum Door (center cx, cy=36, radius ~4.5)
        cx = (x0 + x1) // 2
        cy = 36
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if 13 <= d2 <= 24:
                    # Metallic chrome outer bezel shaded upper-left to lower-right
                    if dx + dy < -2:
                        bc = wh[6]
                    elif dx + dy < 2:
                        bc = st[5]
                    else:
                        bc = st[2]
                    px(img, cx + dx, cy + dy, bc)
                elif d2 < 13:
                    # Drum interior!
                    if wi == 0:
                        # Washer 1: Active blue wash water & foamy white suds wave
                        if dy >= 1 or (dy == 0 and dx < 1):
                            wc = bl[4] if dy == 1 else bl[3]
                        elif dy == 0 or (dy == -1 and dx < 0):
                            wc = wh[6]  # soap foam crest
                        else:
                            wc = gl[1]
                    elif wi == 1:
                        # Washer 2: Tumbling colorful clothes
                        if dx <= 0 and dy >= 0:
                            wc = rd[4]
                        elif dx > 0 and dy >= -1:
                            wc = og[5]
                        elif dy == -2 and dx >= 0:
                            wc = tl[4]
                        else:
                            wc = gl[2]
                    else:
                        # Washer 3: Ready/idle dark perforated stainless drum
                        wc = st[3] if (dx + dy) % 2 == 0 and dy > 0 else st[1]
                    px(img, cx + dx, cy + dy, wc)
        # Specular glass highlight & dark door latch handle on right of porthole
        px(img, cx - 2, cy - 2, gl[6])
        px(img, cx - 1, cy - 3, wh[6])
        vspan(img, cx + 4, cy - 1, cy + 1, kr[1])

    # Small folded blue towel resting casually on top of Washer #2 (breaks flat top line!)
    fill_area(img, 21, 18, 26, 21, bl[4])
    hspan(img, 21, 26, 18, bl[5])
    hspan(img, 21, 26, 21, bl[2])

    # Dark 1px shadow gaps between the 3 individual machines
    for gx in (16, 31):
        vspan(img, gx, 21, 44, kr[0])

    return img


# ---------------------------------------------------------------------------
# 7. mc-in-r11-amuse-pachinko-island (4x2 = 64x32)
#    번쩍이는 기계 넷과 은색 구슬 받침, 앞 푹신한 스툴
# ---------------------------------------------------------------------------
def gen_amuse_pachinko_island() -> Image.Image:
    img = new_canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    st = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    pk = R["pink"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    ch = R["cha"]
    wh = R["white"]
    gr = R["green"]

    wd = R["wood"]

    # --- 1) 5px 3/4 Island Roof Deck & 4 Top Call-Lamp Towers (x=3..60, y=0..6) ---
    fill_area(img, 3, 2, 60, 6, wd[4])
    hspan(img, 4, 59, 2, dw[1])  # back roof outline
    hspan(img, 4, 59, 3, wd[5])  # upper-left lit roof plane
    for rx in (16, 31, 46):
        vspan(img, rx, 3, 5, wd[3])
    hspan(img, 3, 60, 6, ch[6])  # bright brass/wood front crown lip
    vspan(img, 3, 3, 6, dw[2])
    vspan(img, 60, 3, 6, dw[1])

    # 4 Illuminated Data-Counter Call Lamps breaking the top roofline (y=0..3)
    lamp_centers = [10, 23, 40, 53]
    for li, lcx in enumerate(lamp_centers):
        fill_area(img, lcx - 2, 1, lcx + 2, 3, kr[1])
        hspan(img, lcx - 1, lcx + 1, 0, rd[4] if li % 2 == 0 else og[5])
        px(img, lcx - 1, 1, og[5] if li % 2 == 0 else wh[6])
        px(img, lcx, 1, wh[6])
        px(img, lcx + 1, 1, pk[4] if li % 2 == 0 else tl[5])
        hspan(img, lcx - 1, lcx + 1, 2, tl[5] if li == 2 else og[4])

    # Decorative curved neon end-pillars on left & right of island (x=2..3 and x=60..61, y=7..22)
    for ex, hi in ((2, True), (60, False)):
        fill_area(img, ex, 7, ex + 1, 22, pk[2])
        vspan(img, ex if hi else ex + 1, 8, 21, pk[4])
        for ny in (9, 13, 17):
            px(img, ex + (1 if hi else 0), ny, og[5])

    # --- 2) Main Island Body & Central Medal/Bill Dispenser Column (y=7..19) ---
    fill_area(img, 4, 7, 59, 19, dw[1])
    # Central chrome inter-machine bill/card dispenser unit (x=30..33, y=7..19)
    fill_area(img, 30, 7, 33, 19, st[3])
    vspan(img, 30, 7, 19, st[5])
    px(img, 31, 9, bl[5])   # IC card reader glow
    px(img, 32, 9, tl[5])
    hspan(img, 31, 32, 12, gr[4])  # bill slot
    fill_area(img, 31, 15, 32, 17, kr[1])

    # 4 Flashy Pachinko Cabinets (x=5..15, 18..28, 35..45, 48..58; y=7..18)
    cab_spans = [(5, 15, rd), (18, 28, bl), (35, 45, pk), (48, 58, tl)]
    for ci, (x0, x1, neon_ramp) in enumerate(cab_spans):
        # Outer neon cabinet frame
        fill_area(img, x0, 7, x1, 18, neon_ramp[2])
        vspan(img, x0, 7, 18, neon_ramp[4])
        vspan(img, x1, 7, 18, neon_ramp[1])
        hspan(img, x0 + 1, x1 - 1, 7, wh[6])  # top marquee flash

        # Circular brass-pin playfield glass dial (x0+1..x1-1, y=8..16)
        cx = (x0 + x1) // 2
        for py in range(8, 17):
            for px_i in range(x0 + 1, x1):
                d2 = (px_i - cx) ** 2 + (py - 12) ** 2
                if d2 <= 18:
                    # Golden brass nail-board shimmer
                    px(img, px_i, py, ch[7] if (px_i + py) % 2 == 0 else og[4])
                else:
                    px(img, px_i, py, nv[1])
        # Center mini LCD jackpot screen inside playfield
        fill_area(img, cx - 2, 10, cx + 2, 13, nv[0])
        px(img, cx - 1, 11, rd[4] if ci != 2 else og[5])
        px(img, cx, 11, wh[6])
        px(img, cx + 1, 11, tl[5])
        hspan(img, cx - 1, cx + 1, 12, og[5] if ci % 2 == 0 else pk[5])
        # Lower chrome tray bezel & round shooter knob on lower-right
        hspan(img, x0 + 1, x1 - 1, 17, st[4])
        px(img, x1 - 1, 17, ch[7])  # rotary shooter handle
        px(img, x1 - 1, 18, ch[5])

    # --- 3) Projecting 3/4 Silver Ball Counter Ledge & Overflowing Silver Ball Tubs (y=19..23) ---
    fill_area(img, 2, 19, 61, 21, st[5])
    hspan(img, 2, 61, 21, wh[6])  # bright chrome front lip
    hspan(img, 2, 61, 22, st[2])  # counter front thickness
    hspan(img, 3, 60, 23, kr[1])  # under-counter shadow
    # Overflowing silver pachinko ball tubs (ドル箱) placed BESIDE the stools so seats read cleanly!
    for bx in (14, 33, 56):
        fill_area(img, bx, 18, bx + 4, 20, st[3])
        vspan(img, bx, 18, 20, st[5])
        hspan(img, bx + 1, bx + 3, 17, wh[6])  # heaped gleaming silver balls!
        hspan(img, bx + 1, bx + 3, 18, st[6])

    # Recessed dark lower island kickboard behind stools (x=4..59, y=24..27)
    fill_area(img, 4, 24, 59, 26, kr[1])
    hspan(img, 4, 59, 27, kr[0])

    # --- 4) Four Foreground Plush Cushioned Parlor Stools (cx=10, 23, 40, 53; y=21..31) ---
    for sx in lamp_centers:
        # Individual stool floor shadow (y=30..31)
        hspan(img, sx - 3, sx + 4, 31, kr[0])
        hspan(img, sx - 4, sx + 4, 30, kr[1])
        # Flared round chrome disc base (y=29..30)
        hspan(img, sx - 3, sx + 3, 29, st[4])
        px(img, sx - 2, 29, wh[6])
        px(img, sx + 3, 29, st[2])
        # Central chrome hydraulic pedestal post (y=26..28)
        vspan(img, sx - 1, 26, 28, st[5])
        vspan(img, sx, 26, 28, wh[6])
        vspan(img, sx + 1, 26, 28, st[2])
        # Plump 5px 3/4 elliptical crimson-velvet cushioned seat (y=21..25)
        hspan(img, sx - 3, sx + 3, 21, rd[1])
        hspan(img, sx - 4, sx + 4, 22, rd[4])
        hspan(img, sx - 3, sx + 1, 22, rd[5])  # upper-left plush highlight
        hspan(img, sx - 4, sx + 4, 23, rd[3])
        px(img, sx - 4, 23, rd[1])
        px(img, sx + 4, 23, rd[0])
        hspan(img, sx - 4, sx + 4, 24, rd[2])
        hspan(img, sx - 3, sx + 3, 25, rd[0])  # cushion front rim thickness

    return img


# ---------------------------------------------------------------------------
# 8. mc-in-r11-ind-conveyor (4x2 = 64x32)
#    롤러 벨트 위 골판지 상자, 노란 가드 레일과 모터
# ---------------------------------------------------------------------------
def gen_ind_conveyor() -> Image.Image:
    img = new_canvas(4, 2)  # 64x32
    st = R["steel"]
    ap = R["asphalt"]
    kr = R["kuro"]
    og = R["orange"]  # industrial safety yellow/amber (#d07a2c..#f6cc7c)
    ch = R["cha"]     # kraft cardboard (#77423a..#e8c890)
    tl = R["teal"]    # industrial motor housing teal-green
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    gr = R["green"]
    bl = R["blue"]

    # --- 1) Open Steel Trestle Support Legs (Class C depth: rear leg higher/darker, front leg lower/brighter) ---
    for lx in (15, 35, 54):
        # Floor contact shadows around bolted footpads (open floor visible between legs!)
        hspan(img, lx - 1, lx + 5, 30, kr[0])
        hspan(img, lx - 1, lx + 4, 29, kr[1])
        # Rear leg (shifted 2px right & ending higher at y=27, shaded darker)
        vspan(img, lx + 2, 21, 27, st[1])
        vspan(img, lx + 3, 21, 27, st[2])
        hspan(img, lx + 2, lx + 4, 27, kr[2])
        # Diagonal cross-brace strut connecting front & rear legs
        px(img, lx + 1, 24, st[2])
        px(img, lx + 2, 23, st[2])
        # Front leg (x=lx..lx+1, y=22..29, brighter steel + bolted footplate)
        vspan(img, lx, 22, 28, st[5])
        vspan(img, lx + 1, 22, 28, st[3])
        hspan(img, lx - 1, lx + 2, 29, st[4])
        px(img, lx - 1, 29, st[5])

    # Motor base pedestal & shadow on far left (x=2..11, y=24..30)
    hspan(img, 3, 12, 30, kr[0])
    fill_area(img, 3, 25, 10, 29, st[2])
    vspan(img, 3, 25, 29, st[4])
    hspan(img, 2, 11, 29, st[4])

    # --- 2) Far-Side Safety-Amber Guard Rail (x=12..59, y=9..11) ---
    for px_post in (14, 28, 44, 58):
        vspan(img, px_post, 9, 11, st[3])
    hspan(img, 12, 59, 9, og[5])
    hspan(img, 12, 59, 10, og[3])

    # --- 3) 3/4 Top Roller Belt Track (x=11..61, y=11..18, 8px deep!) ---
    fill_area(img, 11, 11, 60, 18, ap[1])
    hspan(img, 11, 60, 11, st[2])  # rear channel frame
    # Transverse cylindrical steel rollers every 3px
    for rx in range(13, 60, 3):
        vspan(img, rx, 12, 17, st[5])
        px(img, rx, 12, wh[6])     # upper roller glint
        vspan(img, rx + 1, 12, 17, st[3])
    # Rounded tail drum roller at right discharge end (x=60..62, y=12..21)
    vspan(img, 60, 12, 21, st[4])
    vspan(img, 61, 13, 20, st[5])
    px(img, 61, 13, wh[6])
    vspan(img, 62, 14, 19, st[2])

    # --- 4) Left Industrial Electric Drive Motor & Operator Switch Box (x=1..12, y=10..25) ---
    # Cylindrical ribbed teal motor barrel with 4px 3/4 rounded top (x=2..9, y=11..22)
    hspan(img, 3, 8, 11, tl[2])
    hspan(img, 2, 9, 12, tl[4])
    hspan(img, 2, 9, 13, tl[5])   # 3/4 cylinder top highlight
    fill_area(img, 2, 14, 9, 22, tl[2])
    for fy in (15, 17, 19, 21):
        hspan(img, 2, 8, fy, tl[4] if fy < 18 else tl[1])  # cooling fins
    vspan(img, 1, 13, 21, kr[2])  # fan cowl endcap
    # Vertical chain-drive gearbox housing with 4px 3/4 flat top plane (x=9..12, y=10..24)
    fill_area(img, 9, 10, 12, 13, st[5])
    hspan(img, 9, 12, 10, st[2])
    hspan(img, 9, 12, 13, wh[6])  # gearbox 3/4 front lip!
    fill_area(img, 9, 14, 12, 24, st[3])
    vspan(img, 9, 14, 23, st[5])
    px(img, 10, 15, kr[1])        # upper sprocket bolt
    px(img, 10, 22, kr[1])        # lower sprocket bolt
    # Small operator pushbutton box (x=5..8, y=18..23)
    fill_area(img, 5, 18, 8, 23, st[5])
    hspan(img, 5, 8, 18, wh[6])
    px(img, 6, 19, rd[4])         # red E-stop mushroom button
    px(img, 6, 21, gr[4])         # green run indicator

    # --- 5) Three Corrugated Kraft Cardboard Boxes Riding on the 3/4 Belt ---
    # Box 1 (left-mid: x=15..24, y=5..16)
    hspan(img, 16, 25, 16, kr[0])         # box contact shadow on rollers
    # 5px 3/4 top flaps (y=5..9)
    fill_area(img, 15, 5, 24, 9, ch[6])
    hspan(img, 15, 24, 5, ch[3])
    hspan(img, 16, 23, 7, ch[7])          # center packing tape across top!
    hspan(img, 15, 24, 9, ch[7])          # crisp front top edge highlight
    # Front carton face (y=10..15)
    fill_area(img, 15, 10, 24, 15, ch[4])
    fill_area(img, 16, 10, 19, 15, ch[5])
    vspan(img, 15, 6, 15, ch[3])
    vspan(img, 24, 6, 15, ch[2])
    vspan(img, 19, 10, 11, ch[7])         # tape tab hanging over front seam
    fill_area(img, 17, 12, 22, 14, wh[6])  # white shipping barcode sticker
    hspan(img, 18, 21, 13, kr[2])

    # Box 2 (center-right, taller parcel with strapping bands: x=30..41, y=3..16)
    hspan(img, 31, 42, 16, kr[0])
    # 5px 3/4 top face (y=3..7)
    fill_area(img, 30, 3, 41, 7, ch[6])
    hspan(img, 30, 41, 3, ch[3])
    hspan(img, 31, 40, 5, ch[5])          # flap seam
    hspan(img, 30, 41, 7, ch[7])          # crisp 3/4 front edge highlight
    # Front face (y=8..15) — distinct darker tone than sunlit top!
    fill_area(img, 30, 8, 41, 15, ch[4])
    vspan(img, 31, 8, 15, ch[5])
    vspan(img, 30, 4, 15, ch[3])
    vspan(img, 41, 4, 15, ch[2])
    # Two polypropylene strapping bands (brighter on top plane, shaded on front face!)
    for sx in (33, 38):
        vspan(img, sx, 3, 7, wh[6])
        px(img, sx, 8, cw[2])             # crease shadow at 3/4 bend!
        vspan(img, sx, 9, 15, cw[4])
    # Red "fragile" label between straps
    fill_area(img, 35, 10, 36, 12, rd[4])
    px(img, 35, 11, wh[6])

    # Box 3 (right smaller flat parcel near roller end: x=47..56, y=7..16)
    hspan(img, 48, 57, 16, kr[0])
    # 4px 3/4 top face (y=7..10)
    fill_area(img, 47, 7, 56, 10, ch[6])
    hspan(img, 47, 56, 7, ch[3])
    hspan(img, 47, 56, 10, ch[7])
    # Front face (y=11..15)
    fill_area(img, 47, 11, 56, 15, ch[4])
    vspan(img, 48, 11, 15, ch[5])
    vspan(img, 47, 8, 15, ch[3])
    vspan(img, 56, 8, 15, ch[2])
    fill_area(img, 49, 12, 53, 14, wh[6])
    hspan(img, 50, 52, 13, bl[4])

    # --- 6) Near-Side Safety-Yellow/Amber Guard Rail & Structural Steel Side Channel (y=18..22) ---
    # Draws IN FRONT of lower box bottoms so boxes genuinely sit inside the guarded belt!
    hspan(img, 12, 59, 18, og[5])         # bright yellow-amber top rail highlight (#f6cc7c)
    hspan(img, 12, 59, 19, og[4])         # safety amber body (#e8a448)
    # Black & yellow diagonal hazard stripes at both rail ends
    for hx in (13, 15, 17, 54, 56, 58):
        px(img, hx, 18, kr[1])
        px(img, hx + 1, 19, kr[1])
    # Steel C-channel conveyor bed frame (y=20..22)
    hspan(img, 12, 59, 20, st[2])
    hspan(img, 12, 59, 21, st[4])
    hspan(img, 12, 59, 22, st[1])
    for bx in (16, 24, 32, 40, 48, 56):
        px(img, bx, 21, st[6])            # roller axle bearing bolts!

    return img


# ---------------------------------------------------------------------------
# 9. mc-in-r11-jp-rock-bath (4x3 = 64x48)
#    바위로 둘린 김 오르는 청록 물, 나무 통과 수건
# ---------------------------------------------------------------------------
def gen_jp_rock_bath() -> Image.Image:
    img = new_canvas(4, 3)  # 64x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    ms = R["moss"]
    md = R["midori"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    bl = R["blue"]
    dw = R["darkwood"]

    # Helper to sculpt an individual multi-faceted 3/4 boulder (never a flat oval!)
    def sculpt_boulder(cx: int, cy: int, rx: int, ry: int, front_drop: int, mossy: bool = False) -> None:
        for y in range(cy - ry, cy + ry + front_drop + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                # Jagged craggy rock boundary modulation
                jag = ((x * 7 + y * 13) % 5 - 2) * 0.12
                nx = (x - cx) / max(1.0, rx)
                if y <= cy + ry // 2:
                    # Upper/top 3/4 planar rock crown
                    ny = (y - cy) / max(1.0, ry)
                    d = nx * nx + ny * ny + jag
                    if d <= 1.05:
                        if d > 0.82 and y < cy:
                            c = st[1]  # back rock outline
                        elif nx + ny < -0.35:
                            c = ms[4] if (mossy and ny < -0.2) else st[5]
                        elif nx + ny < 0.25:
                            c = ms[3] if (mossy and ny < -0.35) else st[4]
                        else:
                            c = st[3]
                        px(img, x, y, c)
                else:
                    # Shaded vertical 3/4 front cliff face dropping down!
                    bot_curve = cy + ry // 2 + front_drop - int(abs(nx) * (front_drop * 0.45))
                    if abs(nx) <= 0.98 + jag * 0.4 and y <= bot_curve:
                        if y == bot_curve:
                            c = kr[0]  # grounded shadow crease
                        elif abs(nx) > 0.82:
                            c = st[0]
                        elif y == cy + ry // 2 + 1 and nx < 0.3:
                            c = st[5]  # crisp ridge bevel between top plane & front face!
                        elif nx < -0.2:
                            c = st[2]
                        else:
                            c = st[1]
                        px(img, x, y, c)

    # --- 1) Grounded Outer Contact Shadow Ring ---
    for y in range(20, 47):
        for x in range(4, 61):
            dx = (x - 32.5) / 28.5
            dy = (y - 31.0) / 15.5
            if dx * dx + dy * dy <= 1.0 and y >= 32:
                px(img, x, y, kr[0] if y >= 44 else kr[1])

    # --- 2) Back & Side Boulder Ring (drawn back-to-front so rocks overlap naturally!) ---
    back_boulders = [
        (24, 9, 6, 4, 6, True),
        (35, 8, 7, 4, 6, False),
        (46, 10, 6, 4, 6, True),
        (13, 9, 7, 5, 7, True),   # tall upper-left hero crag behind bamboo spout
        (54, 15, 6, 4, 6, False),
        (8, 17, 5, 4, 6, True),
        (57, 23, 5, 4, 6, True),
        (7, 25, 5, 4, 6, False),
    ]
    for b in back_boulders:
        sculpt_boulder(*b)

    # --- 3) Steaming Turquoise Hot-Spring Water Basin (x=10..54, y=14..35) ---
    for y in range(14, 36):
        for x in range(10, 55):
            nx = (x - 32.0) / 22.5
            ny = (y - 24.5) / 10.5
            wobble = ((x * 5 + y * 3) % 4 - 1.5) * 0.05
            if nx * nx + ny * ny + wobble <= 0.96:
                # Wet dark vertical inner rock wall at northern shoreline (y=14..16)
                if y <= 15 or (y == 16 and abs(nx) > 0.45):
                    px(img, x, y, st[0] if y == 14 else kr[2])
                elif y == 16 or (y == 17 and abs(nx) > 0.5):
                    # Submerged deep shadow along back rock edge
                    px(img, x, y, tl[1])
                elif ny < -0.25:
                    px(img, x, y, tl[2])
                elif ny < 0.35:
                    px(img, x, y, tl[3])
                else:
                    px(img, x, y, tl[4])  # shallow luminous mineral turquoise near front!

    # Shimmering horizontal mineral-water ripples & submerged stepping stone
    for rx, ry, rl in ((22, 20, 5), (36, 19, 6), (28, 24, 7), (41, 26, 5), (18, 27, 6), (31, 29, 6)):
        hspan(img, rx, rx + rl, ry, tl[5])
        px(img, rx + 1, ry, gl[6])

    # --- 4) Upper-Left Bamboo Kakei Water Spout & Splash Foam (x=9..21, y=5..22) ---
    # Crossed dark-wood bamboo support stake
    vspan(img, 12, 8, 15, dw[2])
    px(img, 11, 10, kr[1])
    px(img, 13, 10, kr[1])
    # Angled green bamboo culm pipe (x=9..18, y=6..14)
    for step in range(10):
        bx = 9 + step
        by = 6 + (step * 7) // 9
        px(img, bx, by, md[6])      # upper bamboo highlight
        px(img, bx, by + 1, fl[4])  # bamboo body
        px(img, bx, by + 2, md[2])  # bamboo underside
        if step in (3, 7):
            vspan(img, bx, by, by + 2, md[4])  # bamboo node rings!
    # Gushing hot-spring water stream & concentric splash foam at (19, 14..21)
    vspan(img, 19, 14, 19, wh[6])
    vspan(img, 18, 15, 19, cw[5])
    px(img, 20, 17, tl[5])
    hspan(img, 16, 22, 20, wh[6])
    hspan(img, 15, 23, 21, tl[5])
    px(img, 17, 21, wh[6])
    px(img, 21, 21, wh[6])

    # --- 5) Foreground 3/4 Boulder Rim (broad flat top facets y=31..37 + rugged front faces y=38..45) ---
    front_boulders = [
        (10, 32, 6, 4, 7, True),
        (54, 31, 6, 4, 7, False),
        (20, 36, 7, 4, 7, False),
        (44, 35, 7, 4, 7, False),
        (32, 37, 7, 4, 7, True),
    ]
    for b in front_boulders:
        sculpt_boulder(*b)

    # Extra crisp rock cleft lines between foreground boulders so individual rocks pop
    for cx, cy0, cy1 in ((15, 34, 42), (26, 36, 44), (38, 36, 44), (49, 33, 41)):
        vspan(img, cx, cy0, cy1, st[0])
        px(img, cx + 1, cy0 + 1, st[5])

    # --- 6) Hinoki Wooden Bath Bucket (나무 통) & Draped White Onsen Towel (수건) ---
    # Draped white cotton towel hanging slightly over front boulder edge (x=36..42, y=32..38)
    hspan(img, 36, 42, 36, st[1])             # contact shadow on rock
    fill_area(img, 36, 33, 42, 35, wh[5])
    hspan(img, 37, 41, 32, wh[6])             # 3/4 top of folded towel
    hspan(img, 36, 42, 33, wh[6])
    hspan(img, 37, 41, 34, bl[4])             # classic blue onsen stripe
    fill_area(img, 38, 36, 41, 37, cw[4])     # draped front tail over rock edge!
    hspan(img, 38, 41, 38, kr[1])

    # Round Hinoki Cedar Onsen Bucket (湯桶) on right flat boulder (x=47..54, y=26..35)
    hspan(img, 47, 54, 35, kr[0])             # bucket shadow on rock
    # Cylindrical cedar staves with vertical wood stave seam (y=28..34)
    for by in range(28, 35):
        for bx in range(47, 54):
            if bx == 47:
                c = ch[4]
            elif bx <= 49:
                c = ch[7]
            elif bx == 50:
                c = ch[5]                     # wood stave vertical seam
            elif bx == 51:
                c = ch[6]
            elif bx == 52:
                c = ch[4]
            else:
                c = ch[3]
            px(img, bx, by, c)
    # Two dark copper/iron hoops wrapping the wooden bucket
    for hy in (30, 33):
        hspan(img, 47, 53, hy, kr[2])
        px(img, 48, hy, kr[4])
    # 4px 3/4 elliptical bucket rim filled with clear hot water (y=26..29)
    hspan(img, 48, 52, 26, ch[6])
    hspan(img, 47, 53, 27, ch[7])
    hspan(img, 48, 52, 27, tl[4])             # water inside bucket!
    hspan(img, 48, 52, 28, tl[5])
    hspan(img, 48, 52, 29, ch[7])             # front wooden lip

    # --- 7) Crisp Opaque Pixel Steam Wisps Rising from the Hot Spring (binary alpha=255!) ---
    steam_wisps = [
        [(25, 25, cw[5]), (24, 24, wh[6]), (24, 23, wh[6]), (25, 22, cw[5]), (26, 20, cw[4]), (25, 19, wh[5])],
        [(35, 27, cw[5]), (36, 26, wh[6]), (36, 25, wh[6]), (35, 24, cw[5]), (34, 22, wh[6]), (35, 21, cw[4])],
        [(44, 23, cw[5]), (43, 22, wh[6]), (44, 21, wh[5]), (45, 19, cw[4])],
    ]
    for wisp in steam_wisps:
        for sx, sy, sc in wisp:
            px(img, sx, sy, sc)

    return img


# ---------------------------------------------------------------------------
# 10. mc-in-r11-pub-service-window (4x3 = 64x48)
#     유리 칸막이와 번호 창구판, 직원마다 호출 표시등
# ---------------------------------------------------------------------------
def gen_pub_service_window() -> Image.Image:
    img = new_canvas(4, 3)  # 64x48
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["steel"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    cd = R["cedar"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    fl = R["foliage"]
    kr = R["kuro"]

    # Grounded contact shadow
    hspan(img, 3, 61, 46, kr[0])
    hspan(img, 2, 61, 45, kr[1])

    # --- 1) Upper Booth Soffit & Civic Window-Number Header (x=4..59, y=3..14) ---
    # 5px 3/4 top soffit plane (y=3..7)
    fill_area(img, 4, 3, 59, 7, cw[4])
    hspan(img, 5, 58, 3, st[2])
    hspan(img, 5, 58, 4, wh[5])
    for sx in (22, 41):
        vspan(img, sx, 4, 6, cw[2])
    hspan(img, 4, 59, 7, wh[6])  # crisp front soffit lip
    vspan(img, 4, 4, 28, st[2])
    vspan(img, 59, 4, 28, st[1])

    # Civic-blue header fascia (x=5..58, y=8..14)
    fill_area(img, 5, 8, 58, 14, nv[2])
    hspan(img, 5, 58, 8, nv[0])   # soffit overhang shadow
    hspan(img, 5, 58, 14, st[4])  # aluminum bottom transom bar

    # 3 Service Window Bays: Window #1 (x=6..21), Window #2 (x=24..39), Window #3 (x=42..57)
    bays = [(6, 21, 1), (24, 39, 2), (42, 57, 3)]
    for bx0, bx1, num in bays:
        # Bright blue Window Number Plaque (번호 창구판: left side of header)
        fill_area(img, bx0 + 1, 9, bx0 + 6, 13, bl[4])
        vspan(img, bx0 + 1, 9, 13, bl[5])
        # Crisp 3x5 pixel numerals 1, 2, 3 in pure white[6]
        nx = bx0 + 3
        if num == 1:
            px(img, nx, 10, wh[6])
            vspan(img, nx + 1, 9, 13, wh[6])
            hspan(img, nx, nx + 2, 13, wh[6])
        elif num == 2:
            hspan(img, nx, nx + 2, 9, wh[6])
            px(img, nx + 2, 10, wh[6])
            hspan(img, nx, nx + 2, 11, wh[6])
            px(img, nx, 12, wh[6])
            hspan(img, nx, nx + 2, 13, wh[6])
        else:
            hspan(img, nx, nx + 2, 9, wh[6])
            px(img, nx + 2, 10, wh[6])
            hspan(img, nx + 1, nx + 2, 11, wh[6])
            px(img, nx + 2, 12, wh[6])
            hspan(img, nx, nx + 2, 13, wh[6])

        # Digital LED Queue Call Display (호출 표시등: right side of each bay header!)
        fill_area(img, bx0 + 8, 9, bx1 - 1, 13, kr[0])
        hspan(img, bx0 + 8, bx1 - 1, 13, st[3])
        # Active green status dot + glowing amber/red 3-digit ticket callout
        px(img, bx0 + 9, 10, gr[4] if num != 2 else og[5])
        c_led = og[5] if num != 2 else rd[4]
        for dx_off in (11, 13):
            vspan(img, bx0 + dx_off, 10, 12, c_led)
        px(img, bx0 + 12, 10, og[4])
        px(img, bx0 + 14, 12, c_led)

    # --- 2) Middle Glass Teller Partitions (유리 칸막이: y=15..28) ---
    # Aluminum mullions dividing the 3 glass teller windows
    for mx in (4, 22, 40, 58):
        vspan(img, mx, 14, 28, st[5])
        vspan(img, mx + 1, 14, 28, st[3])

    for bi, (bx0, bx1, num) in enumerate(bays):
        # Transparent glass pane with varied interior office details behind glass (zero stamp feel!)
        fill_area(img, bx0, 15, bx1, 28, gl[3])
        hspan(img, bx0, bx1, 15, gl[1])
        cx = (bx0 + bx1) // 2
        if bi == 0:
            # Bay 1: Blue binder shelf & desktop monitor behind glass
            fill_area(img, bx0 + 2, 18, bx0 + 5, 23, bl[2])
            vspan(img, bx0 + 3, 19, 22, tl[3])
            fill_area(img, bx1 - 5, 20, bx1 - 2, 24, kr[2])
        elif bi == 1:
            # Bay 2: Active clerk silhouette & dual monitor behind glass
            fill_area(img, cx - 2, 17, cx, 19, gl[2])
            fill_area(img, cx - 3, 20, cx + 1, 24, nv[2])
            fill_area(img, bx1 - 4, 19, bx1 - 1, 24, kr[2])
        else:
            # Bay 3: Document tray stack & clerk terminal on left
            fill_area(img, bx0 + 2, 19, bx0 + 5, 24, kr[2])
            fill_area(img, bx1 - 5, 21, bx1 - 2, 24, gl[2])
            hspan(img, bx1 - 5, bx1 - 2, 21, cw[4])

        # Varied diagonal specular glass reflection streaks per pane
        r_off = 2 + bi
        for d in range(4 + (bi % 2)):
            px(img, bx0 + r_off + d, 16 + d, gl[6])
            if d < 3:
                px(img, bx0 + r_off + 1 + d, 16 + d, gl[5])

        # Circular stainless voice-grille rosette in center of glass (y=19..21)
        fill_area(img, cx, 19, cx + 2, 21, st[5])
        px(img, cx + 1, 20, kr[2])
        px(img, cx, 19, wh[6])

        # Arched document pass-through cutout opening at bottom of glass (y=25..28)
        fill_area(img, cx - 3, 26, cx + 4, 28, nv[0])
        hspan(img, cx - 2, cx + 3, 25, st[5])
        vspan(img, cx - 3, 26, 28, st[4])
        vspan(img, cx + 4, 26, 28, st[3])

    # --- 3) Projecting 7px-Deep 3/4 Civil Service Writing Counter Desk (x=1..62, y=28..45) ---
    # Notice x=1..62 steps 3px wider on each side than the upper booth (non-boxy stepped silhouette!)
    fill_area(img, 1, 28, 62, 34, cw[5])
    hspan(img, 2, 61, 28, cw[2])  # rear counter seam along glass
    hspan(img, 2, 61, 29, wh[5])
    hspan(img, 1, 62, 34, wh[6])  # crisp front counter edge highlight
    vspan(img, 1, 28, 35, cw[1])
    vspan(img, 62, 28, 35, st[2])
    # Counter overhang shadow (y=35)
    hspan(img, 2, 61, 35, dw[1])

    # Countertop props at each of the 3 windows: navy writing mat, white form, pen stand & call mic
    for bx0, bx1, num in bays:
        cx = (bx0 + bx1) // 2
        fill_area(img, cx - 4, 30, cx + 3, 32, nv[2])  # signature blotter pad
        fill_area(img, cx - 2, 30, cx + 1, 31, wh[6])  # white civil form paper
        px(img, cx + 4, 30, bl[4])                     # tethered ballpoint pen stand
        px(img, cx + 4, 29, st[6])
        px(img, bx0 + 2, 29, tl[4] if num == 1 else rd[4])  # small stamp pad / brochure holder

    # Left counter end: Lush potted office plant breaking the left profile (x=2..6, y=22..31)
    fill_area(img, 3, 28, 5, 31, wh[5])
    vspan(img, 5, 28, 31, cw[3])
    hspan(img, 2, 6, 27, wh[6])
    for fx, fy, fc in ((4, 22, fl[5]), (3, 23, fl[5]), (5, 23, fl[4]),
                       (2, 24, fl[4]), (4, 24, fl[4]), (6, 24, fl[3]),
                       (3, 25, fl[3]), (5, 25, fl[5]), (4, 26, fl[2])):
        px(img, fx, fy, fc)

    # Right counter end: Compact Queue-Ticket Dispenser Kiosk (번호표 발급기: x=57..61, y=22..32)
    fill_area(img, 57, 22, 61, 24, bl[4])  # 3px 3/4 top of dispenser
    hspan(img, 57, 61, 24, bl[5])
    fill_area(img, 57, 25, 61, 31, wh[5])
    vspan(img, 61, 23, 31, cw[2])
    fill_area(img, 58, 26, 60, 27, tl[5])  # touch button screen
    px(img, 59, 29, kr[1])                 # ticket mouth
    px(img, 59, 30, wh[6])                 # white paper ticket tongue sticking out!
    hspan(img, 57, 61, 32, st[2])

    # --- 4) Front Counter Modesty Panel with Warm Wood Slats & Recessed Toe-Kick (y=36..45) ---
    fill_area(img, 2, 36, 61, 43, st[3])
    vspan(img, 2, 36, 43, st[2])
    vspan(img, 61, 36, 43, st[1])
    # 3 Warm oak/cedar vertical-slat modesty bays aligned under the 3 service windows
    for wx0, wx1 in ((5, 20), (24, 39), (43, 58)):
        fill_area(img, wx0, 37, wx1, 42, fw[3])
        hspan(img, wx0, wx1, 37, cd[5])
        for sx in range(wx0 + 1, wx1, 2):
            vspan(img, sx, 38, 42, cd[4])
            vspan(img, sx + 1, 38, 42, fw[2])

    # Recessed dark steel toe-kick plinth (x=4..59, y=44..45)
    fill_area(img, 4, 44, 59, 45, kr[1])
    hspan(img, 4, 59, 44, kr[0])

    return img


GENERATORS = {
    "mc-in-r11-hotel-capsule-pods": gen_hotel_capsule_pods,
    "mc-in-r11-jp-buddha-altar": gen_jp_buddha_altar,
    "mc-in-r11-jp-shoji-screen": gen_jp_shoji_screen,
    "mc-in-r11-jp-tokonoma": gen_jp_tokonoma,
    "mc-in-r11-svc-arcade-shopfront": gen_svc_arcade_shopfront,
    "mc-in-r11-svc-washer-row": gen_svc_washer_row,
    "mc-in-r11-amuse-pachinko-island": gen_amuse_pachinko_island,
    "mc-in-r11-ind-conveyor": gen_ind_conveyor,
    "mc-in-r11-jp-rock-bath": gen_jp_rock_bath,
    "mc-in-r11-pub-service-window": gen_pub_service_window,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    spec_path = Path(__file__).resolve().with_suffix(".json")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    expected = {it["id"]: (it["w"] * 16, it["h"] * 16) for it in spec["items"]}

    for item_id, fn in GENERATORS.items():
        img = fn()
        exp_w, exp_h = expected[item_id]
        assert img.size == (exp_w, exp_h), f"{item_id}: got {img.size}, expected {(exp_w, exp_h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
