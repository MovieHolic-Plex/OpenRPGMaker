#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for micro-batch sky_island-b02 (10 items).

Bespoke per-item geometry with zero generic box templates, strict sky-island.json
palette lock (pv=0), binary alpha (av=0), and zero pure black (#000000).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sky-island.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "sky_island-b02_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()
T = (0, 0, 0, 0)


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), T)


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def paint_grid(img: Image.Image, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
    assert len(rows) == img.height, f"Row count {len(rows)} != {img.height}"
    for y, row in enumerate(rows):
        assert len(row) == img.width, f"Row {y} len {len(row)} != {img.width}: {row!r}"
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), cmap[ch])


# ---------------------------------------------------------------------------
# 1. si-bush-flower (16x16) — 꽃덤불 (Flowering Sky-Island Shrub)
# ---------------------------------------------------------------------------
def make_bush_flower() -> Image.Image:
    img = new_canvas(16, 16)
    cmap = {
        "s": R["ink"][0],       # ground shadow
        "o": R["foliage"][0],   # deep foliage outline
        "d": R["foliage"][1],   # leaf pocket crevice
        "f": R["foliage"][2],   # shaded lower leaf
        "g": R["foliage"][3],   # mid emerald leaf
        "l": R["foliage"][4],   # lit turquoise leaf
        "h": R["foliage"][5],   # sunlit leaf cluster
        "b": R["foliage"][6],   # bright leaf tip
        "w": R["white"][6],     # blossom white petal
        "p": R["pink"][5],      # pale pink petal
        "m": R["pink"][4],      # mid rose petal
        "r": R["pink"][3],      # shaded rose petal
        "y": R["yellow"][5],    # bright golden stamen
        "a": R["orange"][4],    # warm stamen center
        "c": R["glass"][6],     # celestial cyan dew-bud
        "t": R["cha"][3],       # woody stem mid
        "u": R["cha"][4],       # woody stem lit
        "k": R["wood"][1],      # woody stem dark
    }
    rows = [
        "................",
        "....oohbooo.....",
        "..oohbllhhlhoo..",
        ".ohbwplghwplgfo.",
        ".ohlmyrlhmaygfo.",
        "ohblgmrddgmrglfo",
        "obhlggdllhgdcgfo",
        "ohgwplghlwplgffo",
        "oflmaygfdmaygfdo",
        ".ofgmrdfdgmrffo.",
        ".oodfgdffdggfdo.",
        "..oodffddffddo..",
        "....ookutkudo...",
        "...ssskutkudss..",
        "...ssssssssssss.",
        "....ssssssssss..",
    ]
    paint_grid(img, rows, cmap)
    return img


# ---------------------------------------------------------------------------
# 2. si-chain-hang (16x48) — 늘어진 사슬과 닻돌 (Hanging Chain & Anchor-Stone)
# ---------------------------------------------------------------------------
def make_chain_hang() -> Image.Image:
    img = new_canvas(16, 48)
    cmap = {
        "s": R["ink"][0],       # contact shadow / deep recess
        "k": R["kuro"][0],      # forged iron outline
        "i": R["steel"][1],     # dark iron
        "m": R["steel"][3],     # mid steel
        "l": R["steel"][5],     # lit steel
        "h": R["steel"][6],     # bright steel highlight
        "0": R["stone"][1],     # stone dark outline
        "1": R["stone"][2],     # stone shadow
        "2": R["stone"][4],     # stone mid
        "3": R["white"][3],     # alabaster shaded
        "4": R["white"][5],     # alabaster lit
        "5": R["white"][6],     # alabaster highlight
        "b": R["cha"][2],       # dark bronze
        "c": R["cha"][4],       # mid bronze
        "g": R["orange"][4],    # rich brass
        "y": R["yellow"][4],    # bright gold
        "z": R["yellow"][5],    # specular gold
        "e": R["glass"][2],     # deep aether
        "q": R["glass"][4],     # mid cyan crystal
        "a": R["glass"][5],     # bright cyan crystal
        "w": R["glass"][6],     # crystal core spark
    }
    rows = [
        "...0000000000...",
        "..055444443320..",
        "..054444433210..",
        "..044433332210..",
        "..0z55444433y0..",
        "...01bzyggb10...",
        "....0bzkkgb0....",
        ".....bkhlkb.....",
        ".....khlmik.....",
        ".....kl..mk.....",
        ".....kl..mk.....",
        ".....kimlik.....",
        "......khlk......",
        "......klmk......",
        ".....khlmik.....",
        ".....kl..mk.....",
        ".....kl..mk.....",
        ".....kimlik.....",
        "....bbzyggbb....",
        "....bzg..gcb....",
        "....byg..gcb....",
        "....bbccccbb....",
        "......khlk......",
        "......klmk......",
        ".....khlmik.....",
        ".....kl..mk.....",
        ".....kl..mk.....",
        ".....kimlik.....",
        ".....bzyggb.....",
        ".....bygscb.....",
        "...004bzgb300...",
        "..0554cygc3320..",
        "..0544cygc3320..",
        "..0443cygc3210..",
        "..0z55zygg33y0..",
        "..011bssssb110..",
        "..043cyeeec210..",
        ".0y43gyqwaeb2y0.",
        "05z32gyawaeb21g0",
        "04321cyqqqeb1210",
        "01yggzyccccygb10",
        ".00332byyyb2100.",
        "..0132cygc2210..",
        "...012cygc210...",
        "....01bygb10....",
        ".....00bb00.....",
        "....sssssssss...",
        ".....sssssss....",
    ]
    paint_grid(img, rows, cmap)
    return img


# ---------------------------------------------------------------------------
# 3. si-chair (16x16) — 의자 (Celestial Slatted Arm-Chair matching b01 si-bench)
# ---------------------------------------------------------------------------
def make_chair() -> Image.Image:
    img = new_canvas(16, 16)
    cmap = {
        "s": R["ink"][0],        # contact shadow
        "d": R["darkwood"][1],   # dark wood outline / under-rail
        "k": R["darkwood"][2],   # slat recess shadow
        "w": R["cha"][2],        # deep mahogany shade
        "c": R["cha"][4],        # mid warm wood
        "l": R["cha"][5],        # lit wood
        "h": R["cha"][6],        # bright wood lip
        "t": R["cha"][7],        # specular wood highlight
        "g": R["orange"][4],     # gilded brass accent
        "y": R["yellow"][5],     # bright gold crest
        "n": R["navy"][1],       # deep cushion crease
        "b": R["blue"][3],       # royal blue velvet shaded
        "u": R["blue"][4],       # royal blue velvet mid
        "v": R["blue"][5],       # velvet highlight
        "a": R["glass"][5],      # cyan aether gem
        "q": R["glass"][6],      # gem spark
        "m": R["white"][5],      # alabaster foot ferrule lit
        "p": R["white"][3],      # alabaster foot ferrule shaded
    }
    rows = [
        "....ddyyyydd....",
        "...dthgqaGhcd...",
        "...dlcklklkcd...",
        "...dlcklklkcd...",
        "...dlcklklkcd...",
        "..ddclnnnnwcdd..",
        "..dthvuuuubhcd..",
        "..dlcuuuuubccd..",
        "..dlcubbbbbccd..",
        "..dythhhhhhgyd..",
        "..ddwwwwwwwwdd..",
        "...dlcd..dcld...",
        "...dlcd..dcld...",
        "...dmps..smps...",
        "...ddssssssdd...",
        "....sssssssss...",
    ]
    cmap["G"] = R["orange"][4]
    paint_grid(img, rows, cmap)
    return img


# ---------------------------------------------------------------------------
# 4. si-chart-table (32x16) — 해도 탁자 (Airship Sky-Navigation Chart Table)
# ---------------------------------------------------------------------------
def make_chart_table() -> Image.Image:
    img = new_canvas(32, 16)
    d0 = R["darkwood"][1]
    d1 = R["darkwood"][2]
    w2 = R["cha"][2]
    w3 = R["cha"][3]
    w4 = R["cha"][4]
    w5 = R["cha"][5]
    w6 = R["cha"][6]
    w7 = R["cha"][7]
    br = R["orange"][4]
    gd = R["yellow"][4]
    gz = R["yellow"][5]
    sh = R["ink"][0]

    # Top plane frame (y=1..7, x=1..30) — 7px deep 3/4 tabletop
    hspan(img, 2, 29, 1, d1)
    for y in range(2, 8):
        px(img, 1, y, d0)
        px(img, 30, y, d0)
        hspan(img, 2, 29, y, w5 if y <= 4 else w4)
    hspan(img, 2, 29, 2, w6)
    vspan(img, 2, 2, 7, w6)
    vspan(img, 29, 2, 7, w3)

    # Brass corner brackets on tabletop
    for bx in (2, 3, 28, 29):
        px(img, bx, 2, gz if bx < 10 else gd)
    px(img, 2, 3, gd)
    px(img, 29, 3, br)

    # Unfurled celestial parchment sky-chart (x=7..23, y=2..6)
    p0 = R["yellow"][3]
    p1 = R["cream"][4]
    p2 = R["cream"][5]
    p3 = R["cream"][6]
    for y in range(2, 7):
        for x in range(7, 24):
            c = p3 if (x + y < 20) else (p2 if x < 21 else p1)
            # Subtle chart meridian grid lines
            if x in (12, 18) or y == 4:
                c = p1 if c == p3 else R["cream"][3]
            px(img, x, y, c)
    # Parchment shadow & small front-hanging flap
    hspan(img, 7, 23, 7, w3)
    px(img, 11, 7, p2)
    px(img, 12, 7, p2)
    px(img, 13, 7, p1)

    # Rolled scroll cylinder on left of chart (x=4..6, y=2..6)
    px(img, 5, 2, gz)
    vspan(img, 4, 3, 6, gd)
    vspan(img, 5, 3, 6, p3)
    vspan(img, 6, 2, 6, p0)
    px(img, 4, 4, R["red"][4])
    px(img, 5, 4, R["red"][3])

    # Plotted sky islands, trade wind routes & compass cross
    px(img, 9, 3, R["foliage"][4])
    px(img, 10, 3, R["foliage"][5])
    px(img, 10, 4, R["cha"][4])
    for rx, ry in ((12, 4), (14, 5), (16, 4), (18, 3)):
        px(img, rx, ry, R["blue"][3] if rx % 4 == 0 else R["glass"][4])
    px(img, 20, 4, R["foliage"][4])
    px(img, 21, 4, R["foliage"][3])
    px(img, 21, 5, R["glass"][5])
    px(img, 9, 5, R["red"][3])
    px(img, 8, 5, R["blue"][3])

    # Standing brass astrolabe / glowing aether compass on right (x=24..27, y=1..6)
    px(img, 25, 1, gz)
    px(img, 26, 1, br)
    px(img, 24, 2, gd)
    px(img, 25, 2, R["glass"][6])
    px(img, 26, 2, R["glass"][5])
    px(img, 27, 2, br)
    px(img, 24, 3, br)
    px(img, 25, 3, R["glass"][4])
    px(img, 26, 3, R["glass"][3])
    px(img, 27, 3, d0)
    hspan(img, 25, 26, 4, gz)
    hspan(img, 24, 27, 5, br)
    px(img, 25, 5, gd)

    # Front tabletop bevel lip (y=8) + under-lip eave shadow (y=9)
    px(img, 1, 8, d0)
    px(img, 30, 8, d0)
    hspan(img, 2, 29, 8, w6)
    hspan(img, 4, 13, 8, w7)
    for bx in (2, 3, 15, 16, 28, 29):
        px(img, bx, 8, gz if bx < 20 else gd)
    hspan(img, 2, 29, 9, d0)

    # Ground shadow
    hspan(img, 3, 30, 14, sh)
    hspan(img, 4, 29, 15, sh)

    # Outer turned legs (y=10..14)
    for lx in (2, 27):
        vspan(img, lx, 10, 13, d0)
        vspan(img, lx + 1, 10, 13, w5 if lx == 2 else w4)
        vspan(img, lx + 2, 10, 13, w3)
        px(img, lx, 14, d0)
        px(img, lx + 1, 14, gz if lx == 2 else gd)
        px(img, lx + 2, 14, br)

    # Apron & two chart drawers (x=5..26, y=10..12)
    for y in range(10, 13):
        hspan(img, 5, 26, y, w3)
    hspan(img, 5, 26, 12, d0)
    for dx0, dx1 in ((6, 13), (18, 25)):
        hspan(img, dx0, dx1, 10, w4)
        hspan(img, dx0, dx1, 11, w2)
        px(img, dx0, 10, d1)
        px(img, dx1, 10, d1)
        px(img, dx0 + 3, 11, gz)
        px(img, dx0 + 4, 11, gd)

    # Center carved brass/aether compass-rose pilaster (x=14..17, y=10..12)
    vspan(img, 14, 10, 12, br)
    vspan(img, 17, 10, 12, d1)
    px(img, 15, 10, gz)
    px(img, 16, 10, R["glass"][6])
    px(img, 15, 11, R["glass"][5])
    px(img, 16, 11, gd)
    hspan(img, 15, 16, 12, br)

    # Open clearance below drawers (y=13) with central support & rear leg hints
    for gx in range(5, 27):
        px(img, gx, 13, T)
    px(img, 6, 13, d0)
    px(img, 15, 13, d1)
    px(img, 16, 13, d0)
    px(img, 25, 13, d0)
    return img


# ---------------------------------------------------------------------------
# 5. si-chest (16x16) — 선원 궤짝 (Vaulted-Lid Mariner's Brass-Bound Chest)
# ---------------------------------------------------------------------------
def make_chest() -> Image.Image:
    img = new_canvas(16, 16)
    cmap = {
        "s": R["ink"][0],        # contact shadow
        "d": R["darkwood"][1],   # crisp dark outline & lid seam
        "n": R["navy"][1],       # deep navy lacquer
        "b": R["navy"][2],       # mid navy panel
        "u": R["blue"][3],       # lit navy-blue top panel
        "v": R["blue"][4],       # upper-left panel highlight
        "w": R["cha"][3],        # shaded mahogany
        "c": R["cha"][4],        # mid mahogany
        "l": R["cha"][5],        # lit mahogany
        "h": R["cha"][6],        # bright rim wood
        "r": R["orange"][3],     # shaded brass
        "g": R["orange"][4],     # mid brass strap
        "y": R["yellow"][4],     # bright brass strap
        "z": R["yellow"][5],     # specular gold clasp
        "a": R["glass"][5],      # cyan aether lock crystal
        "q": R["glass"][6],      # crystal glint
    }
    rows = [
        "................",
        "..dddddddddddd..",
        ".dlvyvvuuuyubcd.",
        ".dlvyvuuuuyubcd.",
        ".dluyuuuuuybbcd.",
        ".dlbybbbbgybbcd.",
        ".dhyhhhhzzyhhgd.",
        ".ddddddzqagdddd.",
        ".dlcrbbbyabrwcd.",
        ".dlcgbbbgzbrwcd.",
        ".dwcgbnnbnnrwcd.",
        ".dgygnnnnnnrgyd.",
        ".dddddddddddddd.",
        "..dgrdsssdgrds..",
        "..sssssssssssss.",
        "...sssssssssss..",
    ]
    paint_grid(img, rows, cmap)
    return img


# ---------------------------------------------------------------------------
# 6. si-clock (16x32) — 괘종시계 (Celestial Astrolabe Grandfather Clock)
# ---------------------------------------------------------------------------
def make_clock() -> Image.Image:
    img = new_canvas(16, 32)
    cmap = {
        "s": R["ink"][0],        # contact shadow / crisp clock hands
        "d": R["darkwood"][1],   # dark wood outline & eave
        "k": R["darkwood"][2],   # recessed panel border
        "w": R["cha"][2],        # deep mahogany shade
        "c": R["cha"][3],        # shaded mahogany
        "m": R["cha"][4],        # mid mahogany
        "l": R["cha"][5],        # lit mahogany
        "h": R["cha"][6],        # bright cornice edge
        "t": R["cha"][7],        # specular top wood
        "r": R["orange"][3],     # shaded brass
        "g": R["orange"][4],     # mid brass
        "y": R["yellow"][4],     # bright gold
        "z": R["yellow"][5],     # specular gold
        "4": R["cream"][4],      # dial shaded ivory
        "5": R["white"][5],      # dial ivory
        "6": R["white"][6],      # dial bright white
        "n": R["navy"][2],       # moon-phase night sky
        "u": R["blue"][3],       # star sky blue
        "e": R["glass"][0],      # deep cabinet glass
        "f": R["glass"][1],      # dark glass
        "j": R["glass"][3],      # glass sheen
        "a": R["glass"][5],      # cyan crystal
        "q": R["glass"][6],      # bright cyan spark
    }
    rows = [
        "...dddddddddd...",
        "..dtthllllhmcd..",
        "..dthygllgyhcd..",
        "..dlhgllllgmcd..",
        "..dllllqallmcd..",
        "..dzyhhhhhhhyd..",
        "..dddddddddddd..",
        "..dlgnnuznngcd..",
        "..dlgzyyyyzgcd..",
        "..dlgy6665ygcd..",
        "..dm666s6554cd..",
        "..dm665ss544cd..",
        "..dm55555444cd..",
        "..dlgy5444ygcd..",
        "..dzyhhhhhhhyd..",
        "..dddddddddddd..",
        "...dlkkkkkkcd...",
        "...dmfygfygcd...",
        "...dmfyejyfcd...",
        "...dmfezyefcd...",
        "...dmfezyefcd...",
        "...dmfz6zyfcd...",
        "...dmfzyyzfcd...",
        "...dmfeffefcd...",
        "...dlkkkkkkcd...",
        "..dzyhhhhhhhyd..",
        "..dlmkkkkkkmcd..",
        "..dlmkgyqgkmcd..",
        "..dcmkggggkwcd..",
        "..dddddddddddd..",
        "..dgrds..sdgrds.",
        "...ssssssssssss.",
    ]
    paint_grid(img, rows, cmap)
    return img


# ---------------------------------------------------------------------------
# Smooth Billowing Cumulus Cloud Sculptor (Coalesced Domes + 3/4 Front Shelf)
# ---------------------------------------------------------------------------
def _sculpt_cloud_smooth(
    w: int,
    h: int,
    main_domes: list[tuple[float, float, float, float]],
    front_shelf: list[tuple[float, float, float, float]],
    wisps: list[tuple[int, int, str]],
) -> Image.Image:
    """Render coalesced 16-bit JRPG cumulus clouds without noisy fish-scale seams."""
    img = new_canvas(w, h)

    c_out_top = R["coolwhite"][1]   # #7c8a9b airy upper outline
    c_out_mid = R["coolwhite"][0]   # #586778 flank outline
    c_out_bot = R["tile"][2]        # #3e5070 shaded belly outline
    c_belly_dk = R["tile"][3]       # #546a88 deep 3/4 underside
    c_belly = R["tile"][4]          # #7088a0 underside mid
    c_crease = R["coolwhite"][2]    # #a0aebe soft 3/4 overlap crease
    c_shade = R["coolwhite"][3]     # #bfcbda lower-right cloud shade
    c_mid = R["white"][4]           # #dae2ed cloud body
    c_lit = R["white"][5]           # #e8f0f9 sunlit dome
    c_spec = R["white"][6]          # #f6fbff upper-left crest highlight

    def smooth_tier(x: float, y: float, lobes: list[tuple[float, float, float, float]]) -> tuple[float, float]:
        # Hard silhouette union for crisp cumulus bumps, but smooth weighted lighting across lobes!
        max_v = -999.0
        w_sum = 0.0
        l_sum = 0.0
        for cx, cy, rx, ry in lobes:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            v = 1.0 - d2
            if v > max_v:
                max_v = v
            wt = math.exp(-2.6 * d2)
            l_dome = -0.36 * dx - 0.68 * dy
            w_sum += wt
            l_sum += wt * l_dome
        smooth_l = l_sum / max(1e-6, w_sum)
        return max_v, smooth_l

    tier_mask: list[list[int]] = [[-1] * w for _ in range(h)]
    light_map: list[list[float]] = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            v0, l0 = smooth_tier(x + 0.5, y + 0.5, main_domes)
            v1, l1 = smooth_tier(x + 0.5, y + 0.5, front_shelf)
            if v1 >= 0.0:
                tier_mask[y][x] = 1
                light_map[y][x] = l1
            elif v0 >= 0.0:
                tier_mask[y][x] = 0
                light_map[y][x] = l0

    y_min = h
    y_max = 0
    x_min = w
    x_max = 0
    for y in range(h):
        for x in range(w):
            if tier_mask[y][x] >= 0:
                y_min = min(y_min, y)
                y_max = max(y_max, y)
                x_min = min(x_min, x)
                x_max = max(x_max, x)
    span_y = max(1, y_max - y_min)
    span_x = max(1, x_max - x_min)

    for y in range(h):
        gy = (y - y_min) / span_y
        for x in range(w):
            t_idx = tier_mask[y][x]
            if t_idx < 0:
                continue
            gx = (x - x_min) / span_x

            is_ext = False
            ext_up = False
            ext_dn = False
            shelf_crease = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                nt = tier_mask[ny][nx] if (0 <= nx < w and 0 <= ny < h) else -1
                if nt < 0:
                    is_ext = True
                    if ny < y:
                        ext_up = True
                    if ny > y:
                        ext_dn = True
                elif t_idx == 1 and nt == 0 and ny < y:
                    # Single clean 3/4 overlap crease along top rim of foreground puff shelf!
                    shelf_crease = True

            if is_ext:
                if ext_dn or gy > 0.75:
                    px(img, x, y, c_out_bot)
                elif ext_up and gy < 0.54:
                    px(img, x, y, c_out_top)
                else:
                    px(img, x, y, c_out_mid)
                continue

            if shelf_crease:
                px(img, x, y, c_crease)
                continue

            # Broad, luminous 3/4 cumulus shading (upper-left bright, lower-right & underside cool blue-slate)
            lv = light_map[y][x] - 0.34 * gy - 0.14 * gx + (0.08 if t_idx == 1 else 0.0)
            if gy > 0.85:
                c = c_belly_dk if lv < -0.25 else c_belly
            elif gy > 0.72 and lv < -0.14:
                c = c_belly
            elif lv > 0.22:
                c = c_spec
            elif lv > 0.02:
                c = c_lit
            elif lv > -0.16:
                c = c_mid
            elif lv > -0.32:
                c = c_shade
            else:
                c = c_crease
            px(img, x, y, c)

    wmap = {
        "o": c_out_mid,
        "b": c_out_bot,
        "u": c_out_top,
        "s": c_belly,
        "c": c_crease,
        "m": c_mid,
        "l": c_lit,
        "w": c_spec,
    }
    for wx, wy, key in wisps:
        px(img, wx, wy, wmap[key])

    return img


# ---------------------------------------------------------------------------
# 7. si-cloud-puff-s (32x16) — 하늘 구름 덩이(작은)
# ---------------------------------------------------------------------------
def make_cloud_puff_s() -> Image.Image:
    main_domes = [
        (13.5, 7.6, 7.2, 5.8),
        (20.8, 8.5, 6.2, 5.0),
        (8.0, 9.8, 4.8, 3.8),
    ]
    front_shelf = [
        (16.8, 10.6, 7.4, 3.9),
        (24.2, 10.5, 4.8, 3.5),
    ]
    wisps = [
        (2, 10, "u"), (3, 10, "w"), (2, 11, "b"), (3, 11, "s"),
        (29, 11, "u"), (29, 12, "b"),
    ]
    return _sculpt_cloud_smooth(32, 16, main_domes, front_shelf, wisps)


# ---------------------------------------------------------------------------
# 8. si-cloud-puff-m (48x32) — 하늘 구름 덩이(중간)
# ---------------------------------------------------------------------------
def make_cloud_puff_m() -> Image.Image:
    main_domes = [
        (22.5, 12.2, 11.5, 9.6),
        (33.5, 14.8, 8.8, 7.4),
        (12.8, 15.6, 8.2, 6.8),
        (8.8, 19.8, 6.0, 4.8),
        (38.5, 19.8, 6.4, 5.0),
    ]
    front_shelf = [
        (18.5, 21.8, 9.6, 5.8),
        (30.2, 22.0, 9.0, 5.6),
    ]
    wisps = [
        (2, 20, "u"), (3, 20, "w"), (2, 21, "b"), (3, 21, "s"),
        (44, 20, "u"), (45, 20, "o"), (44, 21, "b"), (45, 21, "b"),
    ]
    return _sculpt_cloud_smooth(48, 32, main_domes, front_shelf, wisps)


# ---------------------------------------------------------------------------
# 9. si-cloud-puff-l (64x32) — 하늘 구름 덩이(큰)
# ---------------------------------------------------------------------------
def make_cloud_puff_l() -> Image.Image:
    main_domes = [
        (24.5, 11.8, 12.5, 9.8),
        (39.5, 12.8, 11.5, 9.0),
        (13.5, 16.0, 9.0, 7.2),
        (50.5, 16.6, 8.5, 6.8),
        (8.2, 20.6, 6.2, 4.8),
        (55.8, 20.8, 6.0, 4.8),
    ]
    front_shelf = [
        (17.5, 22.6, 10.2, 5.6),
        (32.0, 22.8, 11.8, 6.0),
        (46.0, 22.6, 9.8, 5.5),
    ]
    wisps = [
        (1, 20, "u"), (2, 20, "w"), (1, 21, "b"), (2, 21, "s"),
        (61, 21, "u"), (62, 21, "o"), (61, 22, "b"), (62, 22, "b"),
    ]
    return _sculpt_cloud_smooth(64, 32, main_domes, front_shelf, wisps)


# ---------------------------------------------------------------------------
# 10. si-counter (48x16) — 접수대 (Sky-Harbor / Guild Reception Counter)
# ---------------------------------------------------------------------------
def make_counter() -> Image.Image:
    img = new_canvas(48, 16)
    d0 = R["darkwood"][1]
    d1 = R["darkwood"][2]
    k1 = R["kuro"][1]
    sh = R["ink"][0]

    w3 = R["cha"][3]
    w4 = R["cha"][4]
    w5 = R["cha"][5]
    w6 = R["cha"][6]

    br = R["orange"][4]
    gd = R["yellow"][4]
    gz = R["yellow"][5]

    m2 = R["white"][2]
    m3 = R["white"][3]
    m4 = R["white"][4]
    m5 = R["cream"][5]
    m6 = R["white"][6]
    mv = R["coolwhite"][3]

    # 1. Warm Ivory-Alabaster & Mahogany 3/4 Countertop (y=2..7, x=1..46 -> 6px deep!)
    hspan(img, 2, 45, 2, d1)
    for y in range(3, 8):
        px(img, 1, y, d0)
        px(img, 46, y, d0)
        px(img, 2, y, w6 if y <= 5 else w5)
        px(img, 45, y, w4)
        for x in range(3, 45):
            # Subtle 3/4 marble slab tone so white ledger & golden props pop cleanly
            c = m5 if (x + y * 2 < 32) else (m4 if x < 39 else R["cream"][4])
            if (x + y * 3) % 11 == 0:
                c = mv
            px(img, x, y, c)

    # Rear wooden gallery rail & brass bay studs along top back edge (y=3)
    hspan(img, 3, 44, 3, w5)
    for bx in (2, 16, 17, 30, 31, 45):
        px(img, bx, 3, gz if bx < 30 else gd)

    # Prop A (Left bay, x=6..14, y=3..7): Open Harbor Flight Ledger + Feather Quill
    for y in range(3, 7):
        hspan(img, 6, 14, y, R["navy"][2])
    for y in range(3, 6):
        hspan(img, 7, 9, y, m6)
        hspan(img, 11, 13, y, R["white"][5])
    vspan(img, 10, 3, 5, R["coolwhite"][2])
    px(img, 8, 4, R["tile"][3])
    px(img, 12, 4, R["tile"][3])
    px(img, 9, 6, R["red"][3])
    px(img, 9, 7, R["red"][4])
    # Brass inkwell & upright white/cyan feather quill (x=16..18, y=1..5)
    px(img, 17, 1, m6)
    px(img, 18, 1, R["glass"][6])
    px(img, 17, 2, m6)
    px(img, 18, 2, R["glass"][5])
    px(img, 16, 3, m6)
    px(img, 17, 3, R["glass"][4])
    px(img, 16, 4, gz)
    px(img, 16, 5, br)

    # Prop B (Center bay, x=20..27, y=4..6): Royal-Navy Velvet Check-in Blotter Pad
    for y in range(4, 7):
        hspan(img, 20, 27, y, R["navy"][2] if y == 6 else R["blue"][3])
    for cx in (20, 27):
        px(img, cx, 4, gd)
        px(img, cx, 6, gz)
    px(img, 23, 5, gz)
    px(img, 24, 5, R["glass"][6])

    # Prop C (Right bay): Brass Service Call-Bell (x=33..35, y=4..6) & Aether Desk Lantern (x=38..41, y=1..5)
    px(img, 34, 4, gz)
    hspan(img, 33, 35, 5, gd)
    px(img, 33, 5, gz)
    hspan(img, 33, 35, 6, w3)
    hspan(img, 39, 40, 1, br)
    px(img, 38, 2, gd)
    px(img, 39, 2, m6)
    px(img, 40, 2, R["glass"][6])
    px(img, 41, 2, br)
    px(img, 38, 3, br)
    px(img, 39, 3, R["glass"][5])
    px(img, 40, 3, R["glass"][4])
    px(img, 41, 3, d0)
    hspan(img, 38, 41, 4, gz)
    hspan(img, 38, 41, 5, br)

    # 2. Crisp Bright Countertop Overhang Lip (y=8) + Eave Shadow (y=9)
    px(img, 1, 8, d0)
    px(img, 46, 8, d0)
    hspan(img, 2, 45, 8, m6)
    for bx in (2, 3, 16, 17, 30, 31, 44, 45):
        px(img, bx, 8, gz if bx < 31 else gd)
    px(img, 9, 8, R["red"][3])
    hspan(img, 2, 45, 9, k1)

    # 3. Architectural 3-Bay Front Facade (y=10..14, x=2..45)
    for y in range(10, 14):
        px(img, 2, y, d0)
        px(img, 45, y, d0)
        hspan(img, 3, 44, y, R["navy"][2])

    for px0 in (3, 16, 30, 43):
        vspan(img, px0, 10, 13, w5)
        vspan(img, px0 + 1, 10, 13, w3)
        px(img, px0, 10, gz)
        px(img, px0 + 1, 10, br)

    for bx0, bx1 in ((6, 14), (33, 41)):
        hspan(img, bx0, bx1, 10, m4)
        hspan(img, bx0, bx1, 13, m2)
        vspan(img, bx0, 10, 13, m4)
        vspan(img, bx1, 10, 13, m2)
        for y in (11, 12):
            hspan(img, bx0 + 1, bx1 - 1, y, R["blue"][2] if y == 12 else R["blue"][3])
        mid_x = (bx0 + bx1) // 2
        px(img, mid_x, 11, gz)
        px(img, mid_x, 12, br)

    # Center Bay (x=18..29, y=10..13): Celestial Winged-Anchor Guild Crest
    hspan(img, 18, 29, 10, m3)
    hspan(img, 18, 29, 13, R["stone"][2])
    px(img, 20, 11, gz)
    px(img, 21, 11, gz)
    px(img, 22, 11, gd)
    px(img, 25, 11, gd)
    px(img, 26, 11, gz)
    px(img, 27, 11, br)
    px(img, 21, 12, gd)
    px(img, 22, 12, br)
    px(img, 25, 12, br)
    px(img, 26, 12, gd)
    px(img, 23, 11, m6)
    px(img, 24, 11, R["glass"][6])
    px(img, 23, 12, R["glass"][5])
    px(img, 24, 12, R["glass"][4])

    # Stone & Brass Kick-Plinth (y=14) + Grounded Contact Shadow (y=15)
    px(img, 2, 14, d0)
    px(img, 45, 14, d0)
    hspan(img, 3, 44, 14, R["stone"][2])
    for px0 in (3, 16, 30, 43):
        px(img, px0, 14, gd)
        px(img, px0 + 1, 14, br)
    px(img, 46, 14, sh)
    hspan(img, 3, 46, 15, sh)

    return img


BUILDERS = {
    "si-bush-flower": make_bush_flower,
    "si-chain-hang": make_chain_hang,
    "si-chair": make_chair,
    "si-chart-table": make_chart_table,
    "si-chest": make_chest,
    "si-clock": make_clock,
    "si-cloud-puff-s": make_cloud_puff_s,
    "si-cloud-puff-m": make_cloud_puff_m,
    "si-cloud-puff-l": make_cloud_puff_l,
    "si-counter": make_counter,
}


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = spec["items"]
    assert len(items) == 10, f"Expected 10 items, got {len(items)}"
    for item in items:
        item_id = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        img = BUILDERS[item_id]()
        assert img.size == (exp_w, exp_h), f"{item_id}: size {img.size} != {(exp_w, exp_h)}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Wrote {out_path.name} ({exp_w}x{exp_h})")


if __name__ == "__main__":
    main()
