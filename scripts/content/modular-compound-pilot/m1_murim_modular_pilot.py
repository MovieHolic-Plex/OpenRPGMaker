#!/usr/bin/env python3
"""Murim Wuxia Modular Exterior Building Kit + 3 Radically Diverse L/XL Compound Pilot.

Strictly locked 100% to `harness/object-gen-v2/palettes/murim-wuxia.json`.
Every modular part PNG passes `verify_sprite(..., forbid_pure_black=True)` with
`ok=True, pv=0, av=0, pb=0`, zero internal `kuro[0]`/`ink[0]` grid lines,
and 0px seam gaps when stamped by the pure 16px Tile-Grid Stamping Assembler.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
CHIPSET_PATH = ROOT / "public" / "assets" / "murim-wuxia" / "murim-wuxia-chipset.png"
TILESET_JSON_PATH = ROOT / "src" / "assets" / "murimWuxiaTileset.json"
CHARSET_PATH = ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

OUT_DIR = ROOT / "tiledata" / "modular-compound-pilot" / "murim"
PARTS_DIR = OUT_DIR / "parts"

TILE = 16


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


def new_canvas(tw: int, th: int) -> Image.Image:
    return Image.new("RGBA", (tw * TILE, th * TILE), CLEAR)


def put(px: Any, w: int, h: int, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = c


def rect(
    px: Any,
    w: int,
    h: int,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c: tuple[int, int, int, int],
) -> None:
    for y in range(max(0, y0), min(h, y1 + 1)):
        for x in range(max(0, x0), min(w, x1 + 1)):
            px[x, y] = c


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


# ---------------------------------------------------------------------------
# Shared Material Shaders (Zero black grid lines; material-own ramps only!)
# ---------------------------------------------------------------------------

def giwa_pixel(
    x: int,
    y: int,
    *,
    course_h: int = 6,
    lit_bias: int = 0,
    seed: int = 1,
    phase_x: int = 0,
) -> tuple[int, int, int, int]:
    """Blue-grey Jianghu giwa roof tile pixel with 4px horizontal flute period (16px-seamless)."""
    kaw = R["kawara"]
    rt = R["rooftile"]
    fx = (x + phase_x) % 4  # 0,1 = convex roll (수키와); 2,3 = concave pan (암키와)
    cy = y % course_h
    hval = _hash2(x // 4, y // course_h, seed)

    # Base index in kawara[1..6] (NEVER kawara[0] inside roof slopes!)
    if fx == 0:
        idx = 4 + lit_bias
    elif fx == 1:
        idx = 3 + lit_bias
    elif fx == 2:
        idx = 2 + max(-1, lit_bias - 1)
    else:
        idx = 3 + max(-1, lit_bias - 1)

    # Course overlap lip at bottom of each course
    if cy == course_h - 1:
        if fx in (0, 1):
            idx += 1  # Rounded convex end-cap catches light
        else:
            idx -= 1  # Subtle 1px overlap shadow in pan trough
    elif cy == 0 and fx in (2, 3):
        idx -= 1

    # Hand-varied glaze variation & sparse dew specular glints
    if cy in (1, 2) and fx == 0 and (hval % 7 == 0):
        idx += 1
    elif cy == 2 and fx == 2 and (hval % 11 == 0):
        idx -= 1

    idx = max(1, min(6, idx))
    if (hval % 5 == 0) and 2 <= idx <= 5:
        return rt[min(5, idx)]
    return kaw[idx]


def draw_eave_trim(
    px: Any,
    w: int,
    h: int,
    x0: int,
    x1: int,
    y_eave: int,
    *,
    phase_x: int = 0,
) -> None:
    """4-row eave assembly at y_eave..y_eave+3 (maksae lotus end-tiles + rafters + deep soffit)."""
    kaw = R["kawara"]
    org = R["orange"]
    aka = R["aka"]
    ced = R["cedar"]
    crm = R["cream"]
    teal = R["teal"]

    for x in range(x0, x1 + 1):
        fx = (x + phase_x) % 4
        # Row 0: upper maksae rim
        if fx in (0, 1):
            put(px, w, h, x, y_eave, kaw[5] if fx == 0 else kaw[4])
        else:
            put(px, w, h, x, y_eave, kaw[3])
        # Row 1: round lotus maksae center pearl & lip
        if fx == 0:
            put(px, w, h, x, y_eave + 1, org[4])
        elif fx == 1:
            put(px, w, h, x, y_eave + 1, kaw[5])
        else:
            put(px, w, h, x, y_eave + 1, kaw[2])
        # Row 2: painted flying rafter tips (서까래 마구리) on crimson fascia
        if fx == 0:
            put(px, w, h, x, y_eave + 2, crm[5])
        elif fx == 1:
            put(px, w, h, x, y_eave + 2, ced[4])
        elif fx == 2:
            put(px, w, h, x, y_eave + 2, aka[2])
        else:
            put(px, w, h, x, y_eave + 2, teal[2])
        # Row 3: 100% opaque deep eave soffit recess (sparse ramp[0] allowed here!)
        put(px, w, h, x, y_eave + 3, kaw[0] if fx in (2, 3) else aka[1])


def draw_dancheong_frieze(
    px: Any,
    w: int,
    h: int,
    x0: int,
    x1: int,
    y0: int,
    *,
    phase_x: int = 0,
) -> None:
    """6-row green/teal/crimson/gold dancheong bracket frieze (공포대) at y0..y0+5."""
    aka = R["aka"]
    teal = R["teal"]
    mid = R["midori"]
    org = R["orange"]
    ced = R["cedar"]

    for x in range(x0, x1 + 1):
        bx = (x + phase_x) % 8
        # y0: upper shadow under eave
        put(px, w, h, x, y0, ced[1] if bx not in (2, 3) else aka[2])
        # y0+1..y0+2: upper bracket arms (첨차/두공)
        if bx in (1, 2, 3, 4):
            put(px, w, h, x, y0 + 1, org[4] if bx in (2, 3) else aka[4])
            put(px, w, h, x, y0 + 2, aka[3] if bx in (2, 3) else teal[3])
        else:
            put(px, w, h, x, y0 + 1, teal[2])
            put(px, w, h, x, y0 + 2, mid[2])
        # y0+3..y0+4: green lotus & gold geometric beam (평방/창방 단청)
        if bx in (2, 3):
            put(px, w, h, x, y0 + 3, org[4])
            put(px, w, h, x, y0 + 4, aka[3])
        elif bx in (0, 5):
            put(px, w, h, x, y0 + 3, teal[4])
            put(px, w, h, x, y0 + 4, teal[3])
        else:
            put(px, w, h, x, y0 + 3, mid[3])
            put(px, w, h, x, y0 + 4, aka[2])
        # y0+5: crimson architrave sill
        put(px, w, h, x, y0 + 5, ced[2] if bx == 7 else aka[2])


def draw_ashlar_stone(
    px: Any,
    w: int,
    h: int,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    seed: int = 7,
) -> None:
    """Staggered irregular white/blue-grey granite ashlar blocks (widths 6,10,8,8,12,4 -> 16px period)."""
    st = R["stone"]
    fl = R["flagstone"]
    # Each pattern sums to 16px so horizontal m-tiling is 100% seamless with varied block widths!
    patterns = [
        [(0, 6), (6, 16)],          # widths 6, 10
        [(3, 11), (11, 19)],        # widths 8, 8 (shifted by +3 across seam!)
        [(1, 13), (13, 17)],        # widths 12, 4 (shifted by +1 across seam!)
        [(5, 15), (15, 21)],        # widths 10, 6 (shifted by +5 across seam!)
    ]
    course_heights = [5, 6, 5, 6, 5, 5]
    cy_top = y0
    c_idx = 0
    while cy_top <= y1:
        ch = course_heights[c_idx % len(course_heights)]
        cy_bot = min(y1, cy_top + ch - 1)
        pat = patterns[c_idx % len(patterns)]

        for y in range(cy_top, cy_bot + 1):
            for x in range(x0, x1 + 1):
                xm = x % 16
                # Determine which block inside the 16px wrap we belong to
                b_id = 0
                is_left_joint = False
                is_right_joint = False
                for bi, (bs, be) in enumerate(pat):
                    # Check xm and xm+16 against [bs, be)
                    for x_test in (xm, xm + 16):
                        if bs <= x_test < be:
                            b_id = bi
                            is_left_joint = (x_test == bs)
                            is_right_joint = (x_test == be - 1)
                            break

                hv = _hash2((x - (xm if xm >= pat[0][0] else xm - 16)) // 4 + b_id * 13, c_idx, seed)
                base_tone = 4 if (hv % 3 != 0) else (5 if hv % 2 == 0 else 3)

                if y == cy_bot:
                    # Warm mid-tone horizontal mortar joint (NEVER black!)
                    col = fl[2] if (x + c_idx) % 3 == 0 else st[2]
                elif is_right_joint:
                    # Vertical mortar joint in mid-tone stone[2]
                    col = st[2]
                elif y == cy_top and not is_left_joint:
                    # Upper lit bevel
                    col = st[min(6, base_tone + 1)]
                elif is_left_joint:
                    # Left lit bevel of block
                    col = st[min(6, base_tone + 1)]
                else:
                    # Subtle internal chisel grain
                    g = _hash2(x, y, seed + 31) % 9
                    if g == 0:
                        col = st[min(6, base_tone + 1)]
                    elif g == 1:
                        col = fl[max(2, min(5, base_tone))]
                    else:
                        col = st[base_tone]
                put(px, w, h, x, y, col)

        cy_top += ch
        c_idx += 1


def draw_silk_lantern(px: Any, w: int, h: int, cx: int, ty: int, small: bool = False) -> None:
    """Glowing crimson & amber silk Jianghu palace lantern centered at cx, top at ty."""
    org = R["orange"]
    aka = R["aka"]
    mpl = R["maple"]
    ced = R["cedar"]
    if small:
        put(px, w, h, cx, ty, ced[2])
        rect(px, w, h, cx - 1, ty + 1, cx + 1, ty + 1, ced[1])
        for dy, cols in enumerate([
            [mpl[3], org[4], org[5], org[4], mpl[3]],
            [aka[3], org[5], org[5], org[4], aka[3]],
            [mpl[2], aka[4], org[4], aka[4], mpl[2]],
        ]):
            for i, c in enumerate(cols):
                put(px, w, h, cx - 2 + i, ty + 2 + dy, c)
        rect(px, w, h, cx - 1, ty + 5, cx + 1, ty + 5, org[3])
        put(px, w, h, cx, ty + 6, aka[3])
        return

    # Full palace silk lantern (7px wide x 11px tall)
    put(px, w, h, cx, ty, ced[2])
    rect(px, w, h, cx - 2, ty + 1, cx + 2, ty + 1, org[3])
    rows = [
        [mpl[2], aka[4], org[4], org[5], org[4], aka[4], mpl[2]],
        [aka[3], org[4], org[5], org[5], org[5], org[4], aka[3]],
        [aka[3], org[4], org[5], R["white"][5], org[5], org[4], aka[3]],
        [mpl[3], aka[4], org[4], org[5], org[4], aka[4], mpl[3]],
        [mpl[2], aka[3], aka[4], org[4], aka[4], aka[3], mpl[2]],
    ]
    for dy, rcols in enumerate(rows):
        for i, c in enumerate(rcols):
            put(px, w, h, cx - 3 + i, ty + 2 + dy, c)
    rect(px, w, h, cx - 2, ty + 7, cx + 2, ty + 7, org[3])
    put(px, w, h, cx, ty + 8, org[4])
    put(px, w, h, cx, ty + 9, aka[4])
    put(px, w, h, cx, ty + 10, aka[3])


# ---------------------------------------------------------------------------
# 1. Main Swept Hip/Irimoya Kawara Roof (`roof_ridge_l`, `mA`, `mB`, `r`)
# ---------------------------------------------------------------------------

def build_roof_ridge_m(variant: str) -> Image.Image:
    im = new_canvas(1, 3)  # 16x48
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    org = R["orange"]
    cha = R["cha"]
    seed = 11 if variant == "A" else 29

    # y = 6..11: Horizontal stacked clay ridge (용마루)
    for x in range(w):
        put(px, w, h, x, 6, kaw[5] if x % 2 == 0 else kaw[4])
        put(px, w, h, x, 7, org[4] if (x + (0 if variant == "A" else 2)) % 4 in (0, 1) else cha[5])
        put(px, w, h, x, 8, kaw[3])
        put(px, w, h, x, 9, kaw[5] if (x % 4 < 2) else kaw[4])
        put(px, w, h, x, 10, kaw[2])
        put(px, w, h, x, 11, kaw[1])

    # Subtle ridge lotus finial variation on mB so mA/mB never look copy-pasted
    if variant == "B":
        rect(px, w, h, 6, 4, 9, 5, kaw[4])
        put(px, w, h, 7, 3, org[4])
        put(px, w, h, 8, 3, org[5])
        put(px, w, h, 7, 4, org[5])
        put(px, w, h, 8, 4, org[3])

    # y = 12..43: Concave 3/4 swept giwa courses (gradually brighter toward flaring lower eave)
    for y in range(12, 44):
        lit = 0 if y < 24 else (1 if y < 36 else 1)
        ch = 5 if y < 22 else 6
        c = None
        for x in range(w):
            c = giwa_pixel(x, y - 12, course_h=ch, lit_bias=lit, seed=seed)
            put(px, w, h, x, y, c)

    # y = 44..47: Lotus maksae eave + rafters + 100% opaque bottom 2px soffit
    draw_eave_trim(px, w, h, 0, w - 1, 44)
    return im


def build_roof_ridge_end(side: str) -> Image.Image:
    """32x48 True 3/4 Oblique Hip/Irimoya Kawara Roof (`hip_34`, >=24px vertical outer side eave!)."""
    im = new_canvas(2, 3)  # 32x48
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    rt = R["rooftile"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    ced = R["cedar"]
    is_left = side == "l"

    def mx(x: int) -> int:
        return x if is_left else (w - 1 - x)

    # 1. True 3/4 Hip Geometry:
    #    - Upper back-hip rake (`y=6..20`) flares from `xl=22` out to `xl=0`
    #    - Long straight vertical outer side eave (`xl=0`, `y=20..47` -> `28px` vertical side eave >= 20px!)
    #    - Diagonal hip spine (`추녀마루`, `x_hip` from `xl=23` at `y=8` down to `xl=2` at `y=43`)
    #      exposing a broad 3/4 West/East side roof plane with HORIZONTAL foreshortened tile bands!
    for y in range(6, 44):
        if y < 20:
            t_out = (y - 6) / 14.0
            x_out = int(round(22 * ((1.0 - t_out) ** 1.15)))
        else:
            x_out = 0  # Straight vertical side eave y=20..47 (28px)!

        t_hip = max(0.0, min(1.0, (y - 8) / 35.0))
        x_hip = int(round(23 * (1.0 - t_hip) + 2 * t_hip))

        for xl in range(x_out, w):
            rx = mx(xl)
            if y <= 11 and xl >= 22:
                # Main horizontal ridge seamlessly matching mA/mB
                if y == 6:
                    c = kaw[5] if rx % 2 == 0 else kaw[4]
                elif y == 7:
                    c = org[4] if rx % 4 in (0, 1) else cha[5]
                elif y == 8:
                    c = kaw[3]
                elif y == 9:
                    c = kaw[5] if rx % 4 < 2 else kaw[4]
                elif y == 10:
                    c = kaw[2]
                else:
                    c = kaw[1]
                put(px, w, h, rx, y, c)
                continue

            if xl in (x_hip - 1, x_hip):
                # Raised ornamental diagonal hip spine (`추녀마루` + golden japsang guardian figurines!)
                if xl == x_hip and y in (16, 23, 30, 37):
                    c = org[5] if is_left else org[4]
                elif xl == x_hip - 1:
                    c = kaw[6] if is_left else kaw[4]
                else:
                    c = org[4] if (y % 5 == 0) else (kaw[4] if is_left else kaw[2])
                put(px, w, h, rx, y, c)
            elif xl < x_hip - 1:
                # Visible 3/4 West (sunlit) or East (shaded) side giwa plane — HORIZONTAL foreshortened courses!
                h_band = (y - 6) % 3
                v_step = ((xl + (y // 3) * 2) % 5) == 0
                if xl == x_out:
                    c = (kaw[6] if h_band != 2 else org[4]) if is_left else kaw[1]
                elif is_left:
                    if h_band == 2:
                        c = kaw[3] if not v_step else rt[2]
                    elif h_band == 0:
                        c = kaw[6] if not v_step else kaw[5]
                    else:
                        c = kaw[5] if not v_step else rt[4]
                else:
                    if h_band == 2:
                        c = kaw[1]
                    elif h_band == 0:
                        c = kaw[3] if not v_step else kaw[2]
                    else:
                        c = kaw[2] if not v_step else rt[1]
                put(px, w, h, rx, y, c)
            else:
                # Front main slope matching mA/mB vertical barrel-tile flutes
                lit = 0 if y < 24 else 1
                ch = 5 if y < 22 else 6
                c = giwa_pixel(rx, y - 12, course_h=ch, lit_bias=lit, seed=17)
                put(px, w, h, rx, y, c)

    # 2. Golden/ceramic upturned ridge owl-tail finial (`취두`) anchored at ridge end (`xl = 20..25, y = 1..7`)
    finial_coords = [
        (21, 1, org[5]), (22, 1, org[4]),
        (20, 2, org[5]), (21, 2, org[4]), (22, 2, cha[6]),
        (20, 3, org[4]), (21, 3, org[5]), (22, 3, org[3]), (23, 3, kaw[5]),
        (21, 4, org[3]), (22, 4, org[4]), (23, 4, kaw[4]), (24, 4, kaw[3]),
        (21, 5, cha[5]), (22, 5, org[4]), (23, 5, org[3]), (24, 5, kaw[4]),
        (22, 6, org[4]), (23, 6, org[5]), (24, 6, cha[5]),
    ]
    for xl, y, c in finial_coords:
        put(px, w, h, mx(xl), y, c)

    # 3. Side eave fascia trim along vertical outer edge (`xl=0..1, y=20..43`) + corner horn
    for y in range(20, 44):
        put(px, w, h, mx(0), y, (org[4] if y in (20, 43) else kaw[5]) if is_left else kaw[1])
        put(px, w, h, mx(1), y, ced[3] if (y % 4 == 0 and is_left) else (kaw[4] if is_left else aka[1]))

    # 4. Bottom eave assembly y = 44..47 (bottom 2 rows 46..47 are 100% opaque across 0..31!)
    draw_eave_trim(px, w, h, 0, w - 1, 44)
    for xl in range(3):
        put(px, w, h, mx(xl), 44, org[4] if xl == 0 else kaw[5])
    return im


# ---------------------------------------------------------------------------
# 2. Receding `gable_front` Wing Roof Trio (`4w` = 64px)
# ---------------------------------------------------------------------------

def _gable_slope_pixel(x: int, y_global: int) -> tuple[int, int, int, int]:
    """Compute 1 pixel of receding 4-tile gable_front roof: center ridge x=31,32; lit x<31; shaded x>32."""
    kaw = R["kawara"]
    rt = R["rooftile"]
    org = R["orange"]
    cha = R["cha"]
    ced = R["cedar"]

    cy = y_global % 4
    if x == 31:
        # Continuous sunlit left spine of receding vertical ridge
        return org[5] if y_global % 6 == 0 else (kaw[6] if cy != 3 else org[4])
    if x == 32:
        # Continuous shaded right spine of receding vertical ridge
        return org[3] if y_global % 6 == 0 else (cha[4] if cy == 3 else kaw[3])
    if x < 31:
        # Sunlit upper-left slope (kawara[4..6], crisp horizontal tile courses, zero dark grid!)
        if x == 0:
            return kaw[6] if cy != 3 else kaw[4]
        if x == 1:
            return ced[3] if cy == 3 else kaw[5]
        fx = (x + (y_global // 4) * 2) % 4
        hv = _hash2(x, y_global // 4, 53)
        if cy == 3:
            return kaw[3] if fx in (2, 3) else kaw[5]
        if fx == 0:
            return kaw[6] if (hv % 3 == 0 and cy == 1) else kaw[5]
        if fx == 1:
            return kaw[5] if cy == 0 else kaw[4]
        return rt[4] if hv % 3 == 0 else kaw[4]

    # Shaded right slope (kawara[1..3], unmistakable 3D plane break across central ridge!)
    if x == 63:
        return kaw[0] if cy == 3 else kaw[1]
    if x == 62:
        return kaw[3] if cy < 2 else kaw[2]
    fx = (x + (y_global // 4) * 2) % 4
    hv = _hash2(x, y_global // 4, 71)
    if cy == 3:
        return kaw[1] if fx in (2, 3) else kaw[2]
    if fx == 0:
        return kaw[3] if (hv % 4 != 0) else kaw[4]
    if fx == 1:
        return kaw[2]
    return rt[1] if hv % 3 == 0 else kaw[1]


def build_roof_gable_slope_4w() -> Image.Image:
    im = new_canvas(4, 1)  # 64x16, 100% opaque vertically repeatable slope
    w, h = im.size
    px = im.load()
    for y in range(h):
        for x in range(w):
            put(px, w, h, x, y, _gable_slope_pixel(x, y))
    return im


def build_roof_valley_4w() -> Image.Image:
    """64x32 `^` diagonal valley join: transparent above `^` so main roof shows seamlessly behind."""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    rt = R["rooftile"]
    cha = R["cha"]
    org = R["orange"]

    for x in range(w):
        # e(31)=0, e(32)=0, e(0)=30, e(63)=30 -> rows 30..31 are 100% opaque across 0..63!
        # Strictly y < e stays 100% TRANSPARENT so roof_ridge_* shows right through!
        d = abs(x + 0.5 - 32.0) / 32.0
        e = int(round(d * 30))

        for y in range(e, h):
            put(px, w, h, x, y, _gable_slope_pixel(x, y))

        # Crisp diagonal valley flashing & shadow trough (`회첨골`) along y = e..e+2
        if x in (31, 32):
            put(px, w, h, x, 0, org[5] if x == 31 else org[4])
            put(px, w, h, x, 1, org[4] if x == 31 else cha[5])
        elif x < 31:
            put(px, w, h, x, e, cha[5] if x % 3 != 0 else org[4])
            if e + 1 < h:
                put(px, w, h, x, e + 1, kaw[2])
            if e + 2 < h:
                put(px, w, h, x, e + 2, kaw[3])
        else:
            put(px, w, h, x, e, cha[3] if x % 3 != 0 else kaw[2])
            if e + 1 < h:
                put(px, w, h, x, e + 1, rt[0])
            if e + 2 < h:
                put(px, w, h, x, e + 2, kaw[1])
    return im


def cha_col() -> tuple[int, int, int, int]:
    return R["cha"][5]


def build_roof_gable_front_4w() -> Image.Image:
    """64x32 front gable roof + carved crimson/gold bargeboard + bright plaster gable pediment."""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    aka = R["aka"]
    ced = R["cedar"]
    crm = R["cream"]
    wh = R["white"]
    org = R["orange"]
    teal = R["teal"]
    mid = R["midori"]

    for x in range(w):
        d = abs(x + 0.5 - 32.0) / 32.0
        # Swept East Asian inverted-V front gable bargeboard: apex y=2, outer eaves y=25
        e_front = 2 + int(round((d ** 0.90) * 23))

        # 1. Above e_front: receding giwa roof slopes meeting the front bargeboard
        for y in range(0, min(h, e_front)):
            put(px, w, h, x, y, _gable_slope_pixel(x, y))

        # 2. Bold 4px carved gold & crimson bargeboard (`박공 풍판`) + crisp under-rafter shadow!
        if e_front < h:
            put(px, w, h, x, e_front, org[5] if x < 32 else org[4])
        if e_front + 1 < h:
            put(px, w, h, x, e_front + 1, aka[4] if x < 32 else aka[3])
        if e_front + 2 < h:
            put(px, w, h, x, e_front + 2, aka[2] if x < 32 else aka[1])
        if e_front + 3 < h and 2 <= x <= 61:
            put(px, w, h, x, e_front + 3, ced[1])

        # 3. Below bargeboard: bright Jiangnan white-lime plaster gable triangle (inset=2!)
        for y in range(e_front + 4, h):
            if x < 2 or x > 61:
                continue
            if y >= 29:
                bx = x % 8
                if y == 29:
                    c = teal[3] if bx not in (3, 4) else org[4]
                elif y == 30:
                    c = aka[3] if bx % 2 == 0 else mid[3]
                else:
                    c = aka[1] if x > 58 else ced[2]
            else:
                if x in (2, 3):
                    c = aka[4] if x == 2 else aka[3]
                elif x in (60, 61):
                    c = aka[2] if x == 60 else aka[1]
                elif y in (21, 22) and 10 <= x <= 53:
                    # Authentic East Asian horizontal collar tie-beam (`종량`) across gable pediment
                    c = aka[4] if y == 21 else ced[2]
                elif y < 21 and x in (30, 31, 32, 33):
                    # Carved central king-post (`대공`) resting ON the tie-beam (authentic ⊥ truss, never +!)
                    c = org[4] if (y in (12, 13) and x in (31, 32)) else (aka[4] if x < 32 else aka[2])
                elif y < 21 and x in (19, 20, 43, 44):
                    # Flanking queen-struts (`동자주`) above the tie-beam
                    c = aka[3] if x in (19, 43) else ced[2]
                else:
                    hv = _hash2(x, y, 89) % 9
                    if x < 32:
                        c = wh[5] if hv != 0 else crm[5]
                    else:
                        c = crm[5] if hv != 0 else crm[4]
            put(px, w, h, x, y, c)

    # 4. Crisp golden cloud-pendant (`현어`) at gable apex (x=29..34, y=4..8)
    for dy, row_c in enumerate([
        [None, org[4], org[5], org[5], org[4], None],
        [org[4], org[5], wh[6], org[5], org[4], org[3]],
        [None, aka[4], org[5], org[4], aka[3], None],
        [None, None, org[5], org[4], None, None],
    ]):
        for i, c in enumerate(row_c):
            if c is not None:
                put(px, w, h, 29 + i, 4 + dy, c)

    # Upturned outer flying eave horns at x=0..2, 61..63 around y=23..26
    put(px, w, h, 0, 23, org[5])
    put(px, w, h, 1, 24, kaw[6])
    put(px, w, h, 63, 23, org[4])
    put(px, w, h, 62, 24, kaw[3])
    return im


# ---------------------------------------------------------------------------
# 3. Staggered Granite Base Wall Trio (`wall_stone_1f_l`, `m`, `r` — 16x32)
# ---------------------------------------------------------------------------

def build_wall_stone_1f(role: str) -> Image.Image:
    im = new_canvas(1, 2)  # 16x32
    w, h = im.size
    px = im.load()
    st = R["stone"]
    fl = R["flagstone"]

    x0 = 2 if role == "l" else 0
    x1 = 13 if role == "r" else 15

    # Top cornice under eave/skirt (y=0..2)
    rect(px, w, h, x0, 0, x1, 0, st[1])
    rect(px, w, h, x0, 1, x1, 1, st[3])
    rect(px, w, h, x0, 2, x1, 2, st[2])

    # Staggered irregular granite ashlar body (y=3..27)
    draw_ashlar_stone(px, w, h, x0, x1, 3, 27, seed=19)

    # Raised corner quoin blocks on l and r (like manor.png!)
    if role == "l":
        for qy in range(3, 28, 6):
            qw = 5 if ((qy - 3) // 6) % 2 == 0 else 3
            rect(px, w, h, 2, qy, 2 + qw - 1, min(27, qy + 4), st[5])
            rect(px, w, h, 2, qy, 2 + qw - 1, qy, st[6])
            rect(px, w, h, 2 + qw, qy, 2 + qw, min(27, qy + 4), st[2])
    elif role == "r":
        for qy in range(3, 28, 6):
            qw = 5 if ((qy - 3) // 6) % 2 == 0 else 3
            rect(px, w, h, 13 - qw + 1, qy, 13, min(27, qy + 4), st[3])
            rect(px, w, h, 13, qy, 13, min(27, qy + 4), st[1])  # Sparse right silhouette shadow

    # Grounded dark-granite plinth base (y=28..31 -> botLum <= 58.0!)
    rect(px, w, h, x0, 28, x1, 28, st[4])
    rect(px, w, h, x0, 29, x1, 29, st[2])
    rect(px, w, h, x0, 30, x1, 30, st[1] if role != "l" else fl[1])
    for x in range(x0, x1 + 1):
        if x % 8 == 0 and x not in (x0, x1):
            put(px, w, h, x, 29, st[1])
            put(px, w, h, x, 30, fl[0])
    rect(px, w, h, x0, 31, x1, 31, st[0])  # Heavy ground contact line
    return im


# ---------------------------------------------------------------------------
# 4. Crimson Columns & Plaster Upper Wall Quartet (`wall_crimson_2f_*` — 16x32)
# ---------------------------------------------------------------------------

def _draw_crimson_pillar(px: Any, w: int, h: int, x0: int, x1: int, y0: int, y1: int) -> None:
    aka = R["aka"]
    st = R["stone"]
    org = R["orange"]
    span = max(1, x1 - x0 + 1)
    for y in range(y0, y1 + 1):
        for i, x in enumerate(range(x0, x1 + 1)):
            if y == y1:
                c = st[4] if i < span - 1 else st[2]  # Stone column base drum
            elif y == y1 - 1:
                c = org[4] if i == 1 else st[3]
            else:
                if i == 0:
                    c = aka[3]
                elif i == 1:
                    c = aka[5] if y % 7 != 0 else aka[6]
                elif i < span - 1:
                    c = aka[3] if i == 2 else aka[2]
                else:
                    c = aka[1]
            put(px, w, h, x, y, c)


def build_wall_crimson_2f(role: str) -> Image.Image:
    im = new_canvas(1, 2)  # 16x32
    w, h = im.size
    px = im.load()
    crm = R["cream"]
    kin = R["kinari"]
    aka = R["aka"]
    ced = R["cedar"]
    org = R["orange"]

    x0 = 2 if role == "l" else 0
    x1 = 13 if role == "r" else 15

    # 1. Green/gold dancheong bracket frieze under eaves (y=0..5)
    draw_dancheong_frieze(px, w, h, x0, x1, 0, phase_x=(4 if role == "mB" else 0))

    # 2. Warm cream lime-plaster upper wall (y=6..23)
    for y in range(6, 24):
        for x in range(x0, x1 + 1):
            hv = _hash2(x, y, 37 if role != "mB" else 61) % 11
            if y == 6:
                c = crm[2]  # Soft shadow under bracket frieze
            elif hv == 0:
                c = crm[5]
            elif hv == 1:
                c = kin[3]
            else:
                c = crm[4]
            put(px, w, h, x, y, c)

    # 3. Carved cedar & crimson wainscot dado (`머름`, y=24..28) + floor tie-beam (y=29..31)
    for x in range(x0, x1 + 1):
        put(px, w, h, x, 24, aka[3])
        for y in range(25, 29):
            bx = x % 8
            if bx in (0, 7) or y == 28:
                c = ced[2]
            elif bx in (2, 5) and y in (26, 27):
                c = org[3]
            else:
                c = ced[4] if y == 25 else ced[3]
            put(px, w, h, x, y, c)
        put(px, w, h, x, 29, aka[4])
        put(px, w, h, x, 30, aka[2])
        put(px, w, h, x, 31, ced[1])

    # 4. Crimson lacquer structural columns + mA/mB natural variation
    if role == "l":
        _draw_crimson_pillar(px, w, h, 2, 6, 6, 30)
    elif role == "r":
        _draw_crimson_pillar(px, w, h, 9, 13, 6, 30)
    elif role == "mA":
        _draw_crimson_pillar(px, w, h, 0, 2, 6, 30)
        # Subtle carved wooden lattice frieze plaque at upper bay center
        rect(px, w, h, 7, 8, 11, 10, ced[3])
        rect(px, w, h, 8, 9, 10, 9, org[4])
    elif role == "mB":
        _draw_crimson_pillar(px, w, h, 13, 15, 6, 30)
        # Hanging warm silk lantern under bracket so mA/mB bays alternate organically!
        draw_silk_lantern(px, w, h, 6, 6, small=True)

    return im


# ---------------------------------------------------------------------------
# 5. Intermediate Tiled Pent-Roof Skirt (`band_eave_skirt_l`, `m`, `r` — 16x16)
# ---------------------------------------------------------------------------

def build_band_eave_skirt(role: str) -> Image.Image:
    im = new_canvas(1, 1)  # 16x16
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    aka = R["aka"]
    ced = R["cedar"]
    org = R["orange"]

    # Top tie-beam & wooden balcony rail base (y=0..2), matching wall inset=2 on l/r
    tx0 = 2 if role == "l" else 0
    tx1 = 13 if role == "r" else 15
    for x in range(tx0, tx1 + 1):
        put(px, w, h, x, 0, aka[3] if x % 4 != 0 else org[4])
        put(px, w, h, x, 1, ced[3] if x % 2 == 0 else aka[2])
        put(px, w, h, x, 2, kaw[2])

    # Flaring tiled pent-roof skirt (y=3..11) — flares out to full 16px width!
    for y in range(3, 12):
        sx0 = 1 if (role == "l" and y < 5) else 0
        sx1 = 14 if (role == "r" and y < 5) else 15
        for x in range(sx0, sx1 + 1):
            lit = 1 if y >= 8 else 0
            c = giwa_pixel(x, y - 3, course_h=5, lit_bias=lit, seed=97)
            if role == "l" and x <= 1:
                c = org[4] if (x == 0 and y in (5, 6)) else kaw[5]
            elif role == "r" and x >= 14:
                c = org[3] if (x == 15 and y in (5, 6)) else kaw[2]
            put(px, w, h, x, y, c)

    # Lotus maksae eave rim (y=12..13) across full width
    for x in range(w):
        fx = x % 4
        put(px, w, h, x, 12, org[4] if fx == 0 else (kaw[5] if fx == 1 else kaw[3]))
        if (role == "l" and x == 0) or (role == "r" and x == 15):
            continue
        put(px, w, h, x, 13, R["cream"][5] if fx == 0 else aka[2])

    # Bottom soffit shadow (y=14..15) returning cleanly to wall inset=2 on l/r!
    for x in range(tx0, tx1 + 1):
        put(px, w, h, x, 14, aka[1] if x % 2 == 0 else ced[1])
        put(px, w, h, x, 15, kaw[0] if x % 4 in (2, 3) else aka[1])
    return im


# ---------------------------------------------------------------------------
# 6. Overlay Windows (`win_moon_lattice` 32x32 & `win_tall_shutter` 16x32)
# ---------------------------------------------------------------------------

def build_win_moon_lattice() -> Image.Image:
    """32x32 Circular Moon Lattice Window (`월창`) + projecting crimson balustrade."""
    im = new_canvas(2, 2)  # 32x32
    w, h = im.size
    px = im.load()
    aka = R["aka"]
    ced = R["cedar"]
    org = R["orange"]
    cha = R["cha"]
    wd = R["wood"]
    teal = R["teal"]

    cx, cy = 15.5, 13.0
    for y in range(2, 25):
        for x in range(4, 28):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 10.6:
                if dist >= 8.7:
                    # Carved crimson & cedar circular frame
                    if dist >= 9.8:
                        c = ced[2] if x > cx else ced[4]
                    else:
                        c = aka[4] if (x < cx and y < cy) else aka[2]
                else:
                    # Warm candle-lit rice paper + geometric Wuxia lattice mullions
                    glow = org[5] if dist < 3.6 else (org[4] if dist < 6.4 else cha[6])
                    if x in (15, 16) or y in (13,) or (abs(x - 15.5) in (4.5,) and abs(y - 13) < 6):
                        c = wd[2]
                    elif abs(x - 15.5) <= 2.6 and abs(y - 13.0) <= 2.6 and (
                        abs(abs(x - 15.5) - 2.5) < 0.6 or abs(abs(y - 13.0) - 2.5) < 0.6
                    ):
                        c = aka[3]
                    else:
                        c = glow
                put(px, w, h, x, y, c)

    # Projecting crimson wooden balcony railing (`미인고 난간`, x=3..28, y=22..30)
    rect(px, w, h, 3, 22, 28, 22, org[4])
    rect(px, w, h, 3, 23, 28, 23, aka[4])
    for x in range(4, 28):
        if x in (4, 5, 11, 15, 16, 20, 26, 27):
            for y in range(24, 28):
                put(px, w, h, x, y, aka[3] if x % 2 == 0 else aka[2])
        elif y_bal := 26:
            put(px, w, h, x, y_bal, teal[3])
    rect(px, w, h, 3, 28, 28, 28, aka[3])
    rect(px, w, h, 4, 29, 27, 29, ced[2])
    for bx in (6, 15, 25):
        rect(px, w, h, bx, 30, bx + 1, 30, ced[1])
    return im


def build_win_tall_shutter() -> Image.Image:
    """16x32 Tall Carved Casement Window with warm amber candle glow."""
    im = new_canvas(1, 2)  # 16x32
    w, h = im.size
    px = im.load()
    aka = R["aka"]
    ced = R["cedar"]
    org = R["orange"]
    cha = R["cha"]
    st = R["stone"]
    wd = R["wood"]

    # Top wooden lintel (x=2..13, y=5..6)
    rect(px, w, h, 2, 5, 13, 5, ced[4])
    rect(px, w, h, 2, 6, 13, 6, aka[3])

    # Louvered side shutters (x=2..3 and x=12..13, y=7..25)
    for y in range(7, 26):
        sh_l = ced[3] if y % 2 == 0 else ced[2]
        sh_r = ced[2] if y % 2 == 0 else wd[2]
        rect(px, w, h, 2, y, 3, y, sh_l)
        rect(px, w, h, 12, y, 13, y, sh_r)

    # Inner crimson frame & glowing amber lattice (x=4..11, y=7..25)
    for y in range(7, 26):
        for x in range(4, 12):
            if x in (4, 11) or y in (7, 25):
                c = aka[3] if x == 4 or y == 7 else aka[1]
            elif x in (7, 8) or y in (12, 17, 21):
                c = wd[2]
            else:
                dist = math.hypot(x - 7.5, y - 16.0)
                c = R["white"][5] if dist < 1.8 else (org[5] if dist < 4.5 else (org[4] if dist < 7.0 else cha[5]))
            put(px, w, h, x, y, c)

    # Carved granite sill (x=2..13, y=26..28)
    rect(px, w, h, 2, 26, 13, 26, st[6])
    rect(px, w, h, 2, 27, 13, 27, st[4])
    rect(px, w, h, 3, 28, 12, 28, st[2])
    return im


# ---------------------------------------------------------------------------
# 7. Monumental Grand Portals & Special Connectors
# ---------------------------------------------------------------------------

def _draw_arch_door(
    px: Any,
    w: int,
    h: int,
    x0: int,
    y0: int,
    dw: int,
    dh: int,
    *,
    stud_rows: int = 4,
    grand: bool = False,
) -> None:
    """Carved stone arch ring + brass-studded vermilion double palace doors."""
    st = R["stone"]
    aka = R["aka"]
    brk = R["brick"]
    org = R["orange"]
    cha = R["cha"]
    wd = R["wood"]

    cx = x0 + (dw - 1) / 2.0
    arch_r = dw / 2.0
    arch_cy = y0 + int(round(arch_r))
    y_bot = y0 + dh - 1

    # Outer stone archivolt ring (3px thick around top arch + 2px jambs)
    for y in range(max(0, y0 - 3), y_bot + 1):
        for x in range(max(0, x0 - 3), min(w, x0 + dw + 3)):
            in_outer = False
            in_inner = False
            if y <= arch_cy:
                d = math.hypot(x - cx, (y - arch_cy) * 1.05)
                in_outer = d <= arch_r + 2.8
                in_inner = d <= arch_r - 0.3
            else:
                in_outer = (x0 - 3) <= x <= (x0 + dw + 2)
                in_inner = x0 <= x <= (x0 + dw - 1)

            if in_outer and not in_inner:
                angle_step = int((x + y) // 4) % 2
                if x < cx:
                    c = st[6] if angle_step == 0 else st[5]
                else:
                    c = st[4] if angle_step == 0 else st[3]
                if y == y0 - 3 and abs(x - cx) <= 1.6:
                    c = org[4]  # Keystone accent
                put(px, w, h, x, y, c)
            elif in_inner:
                # Inside double vermilion palace doors!
                mid_l = int(math.floor(cx))
                mid_r = int(math.ceil(cx))
                if y <= arch_cy - arch_r + 2:
                    c = aka[0]  # Deep upper arch shadow recess
                elif x == mid_l and mid_l != mid_r:
                    c = aka[1]
                elif x == mid_r:
                    c = aka[0]  # 1px center door split recess
                elif x in (x0, x0 + dw - 1):
                    c = wd[1]
                elif y >= y_bot - 1:
                    c = st[5] if y == y_bot - 1 else st[3]  # Stone threshold
                else:
                    # Rich vermilion lacquer planks with subtle vertical sheen
                    dist_c = abs(x - cx)
                    plank = int(dist_c) % 4
                    if x < cx:
                        c = aka[4] if plank in (1, 2) else brk[3]
                    else:
                        c = aka[3] if plank in (1, 2) else aka[2]
                put(px, w, h, x, y, c)

    # Gleaming golden brass door-studs (`문정`) in neat horizontal rows
    stud_y_start = arch_cy - 2
    stud_y_end = y_bot - 6
    for sr in range(stud_rows):
        sy = stud_y_start + int(round(sr * max(3, (stud_y_end - stud_y_start)) / max(1, stud_rows - 1)))
        step_x = 4 if grand else 3
        for sx in range(x0 + 3, x0 + dw - 2, step_x):
            if abs(sx - cx) < 2.0:
                continue
            if sy <= arch_cy and math.hypot(sx - cx, (sy - arch_cy) * 1.05) > arch_r - 2.0:
                continue
            put(px, w, h, sx, sy, org[5] if sx < cx else org[4])
            put(px, w, h, sx, sy + 1, aka[1])

    # Twin golden beast-head door knockers (`포수 문고리`)
    ky = arch_cy + (y_bot - arch_cy) // 2 - 2
    offsets = [-5, 5] if grand else [-3, 3]
    for dx in offsets:
        kx = int(round(cx + dx))
        rect(px, w, h, kx - 1, ky - 1, kx + 1, ky + 1, org[4])
        put(px, w, h, kx, ky - 1, org[5])
        # Ring below beast mask
        put(px, w, h, kx - 1, ky + 2, cha[6])
        put(px, w, h, kx + 1, ky + 2, org[3])
        put(px, w, h, kx, ky + 3, org[5])


def _draw_drum_stone(px: Any, w: int, h: int, cx: int, y_bot: int) -> None:
    """Carved stone drum-stone (`문배석 / 포고석`) flanking imperial/sect portals."""
    st = R["stone"]
    wh = R["white"]
    org = R["orange"]
    # Pedestal (y_bot-2..y_bot)
    rect(px, w, h, cx - 2, y_bot - 2, cx + 2, y_bot, st[3])
    rect(px, w, h, cx - 2, y_bot - 2, cx + 1, y_bot - 2, st[5])
    # Round carved spiral drum (y_bot-8..y_bot-3)
    for y in range(y_bot - 8, y_bot - 2):
        for x in range(cx - 2, cx + 3):
            d = math.hypot(x - cx, y - (y_bot - 5.5))
            if d <= 2.6:
                if d < 1.1:
                    c = org[4]
                elif x <= cx and y <= y_bot - 5:
                    c = wh[5]
                else:
                    c = st[4] if x <= cx else st[2]
                put(px, w, h, x, y, c)


def build_portal_imperial_triple_gate() -> Image.Image:
    """96x48 (`6x3` tiles) Towering 2-storey Palace Triple Arch Gate (`주칠 삼문`).
    Central 36x42px arch door + flanking 18x34px side arch doors + drum-stones + lanterns + sword-cloud plaque.
    """
    im = new_canvas(6, 3)  # 96x48
    w, h = im.size
    px = im.load()
    st = R["stone"]
    kaw = R["kawara"]
    aka = R["aka"]
    org = R["orange"]
    nav = R["navy"]
    teal = R["teal"]
    wh = R["white"]

    # 1. Full monumental granite triple-gate bastion wall (y=6..47 across x=0..95)
    draw_ashlar_stone(px, w, h, 0, w - 1, 10, 47, seed=103)
    # Carved crimson & dancheong gallery cornice along top of gate wall (y=6..11)
    draw_dancheong_frieze(px, w, h, 0, w - 1, 5)
    # Swept imperial gate canopy eave across x=0..95 at y=1..5
    for y in range(1, 5):
        x_in = max(0, 4 - y * 2)
        for x in range(x_in, w - x_in):
            put(px, w, h, x, y, giwa_pixel(x, y, course_h=4, lit_bias=1, seed=61))
    rect(px, w, h, 4, 0, w - 5, 0, org[4])

    # Crimson pilasters framing the 3 archways
    for px0, px1 in [(0, 2), (25, 27), (68, 70), (93, 95)]:
        _draw_crimson_pillar(px, w, h, px0, px1, 10, 46)

    # 2. Massive Central 36x42px Vermilion Palace Arch Door (x=30..65, y=6..47 -> 36x42px!)
    _draw_arch_door(px, w, h, 30, 6, 36, 42, stud_rows=5, grand=True)

    # 3. Flanking 18x34px Side Arch Doors (Left x=5..22, y=14..47; Right x=73..90, y=14..47)
    _draw_arch_door(px, w, h, 5, 14, 18, 34, stud_rows=4, grand=False)
    _draw_arch_door(px, w, h, 73, 14, 18, 34, stud_rows=4, grand=False)

    # 4. Carved Stone Drum-Stones (`문배석`) flanking the arches
    for dcx in (26, 69, 3, 92):
        _draw_drum_stone(px, w, h, dcx, 47)

    # 5. Hanging Glowing Red Silk Palace Lanterns on the inner piers
    draw_silk_lantern(px, w, h, 26, 15, small=False)
    draw_silk_lantern(px, w, h, 69, 15, small=False)

    # 6. Zero-Text Golden Sword-Cloud Imperial Plaque (`무문자 금장 운검 편액`, x=34..61, y=0..8)
    rect(px, w, h, 34, 0, 61, 8, org[3])
    rect(px, w, h, 35, 1, 60, 7, org[5])
    rect(px, w, h, 36, 2, 59, 6, nav[1])
    # Horizontal golden Jian sword + jade guard + auspicious cloud curls (ZERO text!)
    rect(px, w, h, 40, 4, 54, 4, wh[6])
    rect(px, w, h, 41, 5, 52, 5, teal[4])
    rect(px, w, h, 43, 3, 44, 5, org[5])  # Hilt guard
    rect(px, w, h, 39, 4, 42, 4, org[4])  # Grip
    for cx_c in (37, 38, 56, 57):
        put(px, w, h, cx_c, 3, org[5])
        put(px, w, h, cx_c, 5, teal[5])

    # Dark grounded granite plinth across piers & thresholds at y=45..47 (botLum <= 62!)
    for x in range(w):
        if x < 5 or (23 <= x <= 29) or (66 <= x <= 72) or x > 90:
            put(px, w, h, x, 45, st[2])
            put(px, w, h, x, 46, st[1])
            put(px, w, h, x, 47, st[0])
        else:
            put(px, w, h, x, 46, st[2])
            put(px, w, h, x, 47, st[0])
    return im


def build_portal_inn_open_arcade() -> Image.Image:
    """64x32 (`4x2` tiles) Open Ground-Floor Jianghu Tavern Loggia/Arcade (`개방형 주막 1층 회랑`)."""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    aka = R["aka"]
    ced = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    org = R["orange"]
    cha = R["cha"]
    teal = R["teal"]
    st = R["stone"]
    fl = R["flagstone"]
    mpl = R["maple"]
    wh = R["white"]

    # 1. Warm recessed tavern interior backdrop (y=0..27) + flagstone threshold floor (y=28..31)
    for y in range(0, 28):
        for x in range(w):
            # Warm candle-lit depth gradient inside loggia
            if y < 7:
                c = wd[0]
            elif y < 14:
                c = wd[1] if (x + y) % 5 != 0 else wd[2]
            else:
                c = wd[2] if y % 4 != 0 else wd[1]
            put(px, w, h, x, y, c)

    # Interior warm amber wall-lantern glow pools in both bays
    for gx, gy in [(17, 11), (46, 10)]:
        for y in range(5, 22):
            for x in range(max(0, gx - 9), min(w, gx + 10)):
                d = math.hypot(x - gx, y - gy)
                if d < 2.2:
                    put(px, w, h, x, y, org[5])
                elif d < 4.5:
                    put(px, w, h, x, y, org[3])
                elif d < 7.2 and px[x, y] in (wd[1], wd[2]):
                    put(px, w, h, x, y, cha[2])

    # Flagstone arcade floor & grounded dark stone threshold (y=28..31 -> botLum <= 58!)
    for y in range(28, 32):
        for x in range(w):
            if y == 28:
                c = st[4] if x % 8 != 0 else st[2]
            elif y == 29:
                c = fl[3] if (x // 6 + y) % 2 == 0 else fl[2]
            elif y == 30:
                c = fl[1]
            else:
                c = st[0]
            put(px, w, h, x, y, c)

    # 2. Left Bay (x=5..28): Polished wooden tavern counter + celadon wine pot/bowls + hanging banners
    # Back shelf with wine bottles (y=9..15)
    rect(px, w, h, 7, 13, 25, 13, ced[3])
    for bx in (9, 13, 21, 24):
        rect(px, w, h, bx, 10, bx + 1, 12, teal[4] if bx % 2 == 1 else wh[5])
        put(px, w, h, bx, 9, aka[4])

    # Polished counter (`주막 술상 카운터`, x=5..28, y=19..28)
    rect(px, w, h, 5, 19, 28, 20, fw[5])
    rect(px, w, h, 5, 21, 28, 21, ced[2])
    for y in range(22, 29):
        for x in range(6, 28):
            put(px, w, h, x, y, fw[3] if x % 4 != 0 else fw[2])
    # Celadon酒 pot & cups on counter top
    rect(px, w, h, 10, 16, 12, 18, teal[4])
    put(px, w, h, 10, 16, wh[6])
    put(px, w, h, 15, 18, wh[5])
    put(px, w, h, 18, 18, wh[5])

    # Non-text crimson & gold tavern pennant banner hanging at upper left (x=7..11, y=5..13)
    rect(px, w, h, 7, 5, 11, 11, aka[4])
    rect(px, w, h, 8, 6, 10, 10, org[4])
    put(px, w, h, 9, 8, aka[3])
    put(px, w, h, 7, 12, aka[3])
    put(px, w, h, 11, 12, aka[3])

    # 3. Right Bay (x=35..58): Open tavern doorway + stacked brown ceramic wine jars with red cloth seals!
    # Open lit back doorway (x=37..46, y=8..27)
    rect(px, w, h, 37, 8, 46, 27, ced[2])
    rect(px, w, h, 38, 9, 45, 27, org[3])
    rect(px, w, h, 39, 10, 44, 25, org[4])
    rect(px, w, h, 40, 12, 43, 22, org[5])

    # Stacked Jianghu ceramic wine jars (`붉은 천 봉인 술독`, x=47..58, y=15..28)
    def draw_wine_jar(jx: int, jy: int) -> None:
        # jy is top of red cloth lid (width 6, height 8)
        rect(px, w, h, jx + 1, jy, jx + 4, jy, aka[5])
        rect(px, w, h, jx, jy + 1, jx + 5, jy + 1, mpl[3])
        put(px, w, h, jx + 2, jy + 2, aka[4])
        put(px, w, h, jx + 3, jy + 2, org[4])  # Gold rope tie
        for dy, row_j in enumerate([
            [cha[3], cha[5], cha[6], cha[4], cha[3], cha[2]],
            [cha[4], cha[6], wh[5], cha[5], cha[3], cha[2]],
            [cha[3], cha[5], cha[4], cha[3], cha[2], cha[1]],
            [cha[2], cha[4], cha[3], cha[2], cha[1], cha[1]],
        ]):
            for i, c in enumerate(row_j):
                put(px, w, h, jx + i, jy + 3 + dy, c)
        rect(px, w, h, jx + 1, jy + 7, jx + 4, jy + 7, cha[1])

    draw_wine_jar(47, 21)
    draw_wine_jar(53, 21)
    draw_wine_jar(50, 14)  # Top stacked jar!

    # 4. Foreground Timber Colonnade Pillars + Openwork Spandrel Brackets (`낙양각`)
    draw_dancheong_frieze(px, w, h, 0, w - 1, 0)
    for px0, px1 in [(0, 4), (29, 34), (59, 63)]:
        _draw_crimson_pillar(px, w, h, px0, px1, 5, 29)
    # Carved cedar & gold corner spandrels under lintel
    for sx, dir_s in [(5, 1), (28, -1), (35, 1), (58, -1)]:
        for dy in range(5):
            span = 5 - dy
            for dx in range(span):
                put(px, w, h, sx + dx * dir_s, 6 + dy, org[4] if (dx + dy) == 2 else ced[3])

    # Hanging silk lantern in right arcade bay
    draw_silk_lantern(px, w, h, 42, 5, small=True)
    return im


def build_skybridge_covered_2f() -> Image.Image:
    """64x48 (`4x3` tiles) 2-Storey Covered Timber & Kawara Skybridge (`운교 구름다리`).
    Bottom `32x22`px center (`x=16..47, y=26..47`) is 100% transparent walkable ground arch breezeway!
    Top `y=0..25` is a roofed crimson-railing wooden skybridge with hanging red lanterns.
    """
    im = new_canvas(4, 3)  # 64x48
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    aka = R["aka"]
    ced = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    org = R["orange"]
    teal = R["teal"]
    st = R["stone"]

    # 1. Swept Kawara Bridge Roof (y=1..12, flush across x=0..63 to join both buildings seamlessly!)
    for x in range(w):
        put(px, w, h, x, 1, kaw[5] if x % 2 == 0 else kaw[4])
        put(px, w, h, x, 2, org[4] if x % 4 in (0, 1) else kaw[3])
        for y in range(3, 10):
            put(px, w, h, x, y, giwa_pixel(x, y - 3, course_h=4, lit_bias=1, seed=131))
    draw_eave_trim(px, w, h, 0, w - 1, 9)

    # 2. Open Covered Gallery (`운교 누마루`, y=13..25, flush across x=0..63!)
    # Recessed gallery passage + structural crimson posts
    for y in range(13, 20):
        for x in range(w):
            put(px, w, h, x, y, wd[1] if y < 15 else (fw[2] if (x + y) % 6 == 0 else wd[2]))
    # Bridge crimson support columns along gallery
    for cx in (1, 15, 31, 48, 62):
        _draw_crimson_pillar(px, w, h, max(0, cx - 1), min(w - 1, cx + 1), 13, 21)

    # Ornate crimson & gold lattice balustrade (`주칠 만자 난간`, y=18..22)
    rect(px, w, h, 0, 18, w - 1, 18, org[4])
    rect(px, w, h, 0, 19, w - 1, 19, aka[4])
    for x in range(w):
        if x % 4 == 0:
            put(px, w, h, x, 20, aka[4])
            put(px, w, h, x, 21, aka[3])
        elif x % 2 == 0:
            put(px, w, h, x, 20, teal[3])
            put(px, w, h, x, 21, org[3])
        else:
            put(px, w, h, x, 20, wd[1])
            put(px, w, h, x, 21, aka[2])

    # Heavy cantilevered timber bridge deck beam (`교량 대들보`, y=22..25)
    rect(px, w, h, 0, 22, w - 1, 22, aka[3])
    for x in range(w):
        put(px, w, h, x, 23, ced[4] if x % 6 != 0 else org[4])
        put(px, w, h, x, 24, ced[2])
        put(px, w, h, x, 25, wd[1])

    # 3. Left (`x=0..15`) & Right (`x=48..63`) Bridge Timber/Stone Arch Piers (`y=26..47`)
    # GUARANTEE: `x=16..47, y=26..47` (`32x22` px!) stays 100% TRANSPARENT (`CLEAR`)!
    for side_l, px0, px1 in [(True, 2, 13), (False, 50, 61)]:
        # Curved timber arch bracket hugging the upper corner (`x=11..15` and `x=48..52`, y=26..34)
        for dy in range(9):
            span = max(0, 4 - dy // 2)
            for dx in range(span):
                ax = (12 + dx) if side_l else (51 - dx)
                if 0 <= ax < 16 or 48 <= ax < 64:
                    put(px, w, h, ax, 26 + dy, org[3] if dx == span - 1 else ced[2])

        # Solid recessed timber/granite pier wall (`px0..px1, y=26..42`) -> ZERO internal transparent pinholes!
        for py_b in range(26, 43):
            for px_b in range(px0, px1 + 1):
                put(px, w, h, px_b, py_b, st[2] if py_b >= 38 else (wd[1] if (px_b + py_b) % 4 != 0 else wd[2]))

        # Twin crimson pier columns (`y=26..42`) + carved dark-granite plinth (`y=43..47`, botLum <= 55!)
        _draw_crimson_pillar(px, w, h, px0, px0 + 3, 26, 42)
        _draw_crimson_pillar(px, w, h, px1 - 3, px1, 26, 42)
        # Cross-bracing beam between twin pier columns
        rect(px, w, h, px0 + 4, 30, px1 - 4, 32, ced[3])
        rect(px, w, h, px0 + 4, 37, px1 - 4, 38, aka[2])
        # Grounded dark-granite pier pedestal on alley cobbles (y=43..47)
        rect(px, w, h, px0 - 1, 43, px1 + 1, 43, st[4])
        rect(px, w, h, px0 - 1, 44, px1 + 1, 45, st[2])
        rect(px, w, h, px0 - 1, 46, px1 + 1, 46, st[1])
        rect(px, w, h, px0 - 1, 47, px1 + 1, 47, st[0])

    # 4. Hanging Red Silk Lanterns:
    # Two lanterns inside upper gallery + two flanking pier lanterns at x=12, 51 (outside x=16..47!)
    draw_silk_lantern(px, w, h, 23, 13, small=True)
    draw_silk_lantern(px, w, h, 40, 13, small=True)
    draw_silk_lantern(px, w, h, 8, 26, small=True)
    draw_silk_lantern(px, w, h, 55, 26, small=True)

    # Double-check 100% transparency inside the 32x22 walkable ground arch breezeway!
    for y in range(26, 48):
        for x in range(16, 48):
            px[x, y] = CLEAR
    return im


def build_terrace_jade_grand_stair() -> Image.Image:
    """96x32 (`6x2` tiles) White-Marble Imperial Balustrade Terrace & Dragon-Relief Steps + Stone Lions."""
    im = new_canvas(6, 2)  # 96x32
    w, h = im.size
    px = im.load()
    wh = R["white"]
    cw = R["coolwhite"]
    teal = R["teal"]
    st = R["stone"]
    org = R["orange"]

    # 1. Left (`x=0..25`) & Right (`x=70..95`) White-Jade Terrace Podium + Solid-Backed Balustrade + Dark Granite Plinth!
    for bx0, bx1 in [(0, 25), (70, 95)]:
        # Solid recessed palace stone terrace floor behind balustrade (`y=3..10`) -> ZERO transparent holes!
        rect(px, w, h, bx0, 3, bx1, 10, st[2])
        rect(px, w, h, bx0, 8, bx1, 10, cw[3])
        # Carved lotus balustrade rails & posts (`망주석`, y=0..9)
        rect(px, w, h, bx0, 3, bx1, 4, wh[6])
        rect(px, w, h, bx0, 8, bx1, 9, cw[3])
        for x in range(bx0, bx1 + 1):
            if (x - bx0) % 8 in (0, 1):
                rect(px, w, h, x, 1, x, 9, wh[6] if (x - bx0) % 8 == 0 else cw[4])
                put(px, w, h, x, 0, teal[5])
            elif (x - bx0) % 4 == 2:
                put(px, w, h, x, 5, teal[4])
                put(px, w, h, x, 6, cw[4])
                put(px, w, h, x, 7, teal[3])

        # Moulded white-marble podium wall (`월대 기단석`, y=11..24) + heavy dark-granite foundation (`y=25..31`, botLum <= 62!)
        rect(px, w, h, bx0, 11, bx1, 12, wh[6])
        rect(px, w, h, bx0, 13, bx1, 13, cw[3])
        for y in range(14, 24):
            for x in range(bx0, bx1 + 1):
                xm = (x - bx0) % 12
                if xm in (0, 11) or y in (14, 23):
                    c = cw[3]
                elif xm in (4, 5, 6, 7) and y in (17, 18, 19, 20):
                    c = teal[4] if (x + y) % 2 == 0 else wh[5]
                else:
                    c = wh[5] if bx0 == 0 else wh[4]
                put(px, w, h, x, y, c)
        rect(px, w, h, bx0, 24, bx1, 25, cw[3])
        rect(px, w, h, bx0, 26, bx1, 27, st[3])
        rect(px, w, h, bx0, 28, bx1, 29, st[2])
        rect(px, w, h, bx0, 30, bx1, 30, st[1])
        rect(px, w, h, bx0, 31, bx1, 31, st[0])

    # 2. Central Grand Imperial Stairs (`x=26..69`, `y=4..31`) + Carved Cloud-Dragon Royal Ramp (`답도`)
    rect(px, w, h, 26, 0, 69, 4, wh[5])  # Top landing flush with Triple Gate threshold!
    for step in range(7):
        sy = 5 + step * 4
        for sx0, sx1 in [(28, 40), (55, 67)]:
            rect(px, w, h, sx0, sy, sx1, min(29, sy + 1), wh[6] if step < 6 else cw[4])
            rect(px, w, h, sx0, min(29, sy + 2), sx1, min(29, sy + 2), cw[4] if step < 6 else st[2])
            if sy + 3 <= 29:
                rect(px, w, h, sx0, sy + 3, sx1, sy + 3, cw[2])
    # Grounded bottom stair riser & dark contact shadow (`y=30..31`)
    rect(px, w, h, 26, 30, 69, 30, st[2])
    rect(px, w, h, 26, 31, 69, 31, st[0])

    # Sloped carved white-jade Dragon-Cloud Royal Ramp (`운룡 답도`, x=41..54, y=5..29)
    for y in range(5, 30):
        for x in range(41, 55):
            if x in (41, 54):
                c = wh[6] if x == 41 else cw[3]
            else:
                wave = int(round(math.sin((y - 5) * 0.55) * 2.6))
                dx = x - (47.5 + wave)
                if abs(dx) < 1.3 and 8 <= y <= 27:
                    c = org[4] if y in (10, 11) else wh[6]
                elif abs(dx) < 2.8:
                    c = teal[4] if (x + y) % 2 == 0 else cw[5]
                else:
                    c = cw[3] if (x + y) % 3 == 0 else cw[4]
            put(px, w, h, x, y, c)
    rect(px, w, h, 41, 30, 54, 30, st[2])
    rect(px, w, h, 41, 31, 54, 31, st[0])

    # Sloped white-marble stair cheek balustrades (`소맷돌`, x=26..27 and x=68..69, y=4..29)
    for y in range(4, 30):
        rect(px, w, h, 26, y, 27, y, wh[6] if y % 5 != 0 else teal[4])
        rect(px, w, h, 68, y, 69, y, cw[4] if y % 5 != 0 else teal[3])

    # 3. Twin Carved Stone Guardian Lions (`석사자`) flanking the foot of the stairs on dark plinths!
    def draw_stone_lion(lx: int, face_right: bool) -> None:
        rect(px, w, h, lx, 25, lx + 7, 26, wh[6])
        rect(px, w, h, lx, 27, lx + 7, 29, cw[3])
        rect(px, w, h, lx, 30, lx + 7, 30, st[2])
        rect(px, w, h, lx, 31, lx + 7, 31, st[0])
        # Seated lion body & curly mane (y=14..24)
        rows_l = [
            [None, None, wh[6], wh[5], cw[4], wh[5], None, None],
            [None, wh[6], wh[5], teal[4], wh[6], teal[4], cw[4], None],
            [None, wh[5], cw[5], wh[4], org[5], wh[4], cw[3], None],
            [None, cw[4], wh[5], org[4], org[5], cw[4], cw[2], None],
            [None, None, wh[6], wh[5], wh[4], cw[3], None, None],
            [None, wh[5], wh[6], wh[5], wh[4], cw[4], cw[3], None],
            [None, wh[5], wh[4], cw[4], wh[4], cw[3], cw[2], None],
            [None, cw[4], wh[5], cw[3], wh[5], cw[3], st[3], None],
            [wh[6], wh[5], cw[4], st[3], cw[4], wh[5], cw[3], st[3]],
        ]
        for dy, rcols in enumerate(rows_l):
            cols_use = rcols if face_right else list(reversed(rcols))
            for i, c in enumerate(cols_use):
                if c is not None:
                    put(px, w, h, lx + i, 16 + dy, c)

    draw_stone_lion(18, True)
    draw_stone_lion(70, False)
    return im


def build_crown_golden_chimi() -> Image.Image:
    """64x32 (`4x2`, `pavilion_34`) 3/4 Imperial Ridge Turret + Integrated Golden Dragon-Tail Chimi & Flaming Pearl!"""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    ced = R["cedar"]
    teal = R["teal"]
    kaw = R["kawara"]
    rt = R["rooftile"]
    wh = R["white"]

    # 1. Narrower Recessed Crimson & Dancheong Turret Body (`x=14..49` = `36px` wide, `y=18..31` -> +18px roof overhang!)
    rect(px, w, h, 14, 18, 49, 29, aka[3])
    rect(px, w, h, 14, 18, 49, 19, ced[1])  # Deep eave overhang shadow!
    # Shaded East return wall (`x=46..49`) for crisp 3/4 box volume
    rect(px, w, h, 46, 18, 49, 29, aka[1])
    for px_c in (14, 15, 23, 39, 46):
        rect(px, w, h, px_c, 19, px_c + 1, 29, aka[4] if px_c < 42 else aka[2])
    # Central jade-and-gold Wuxia medallion panel (`x=26..37, y=20..27`)
    rect(px, w, h, 26, 20, 37, 27, org[4])
    rect(px, w, h, 27, 21, 36, 26, teal[3])
    rect(px, w, h, 30, 23, 33, 24, wh[6])
    # Solid roof-saddle collar sitting onto main ridge (`x=12..51, y=28..31`)
    rect(px, w, h, 13, 28, 50, 29, org[4])
    rect(px, w, h, 12, 30, 51, 31, kaw[3])

    # 2. True 3/4 Oblique 4-Slope Pavilion Roof (`x=5..58` = `54px` wide, `y=4..18`, vertical side eaves `y=9..18` = 10px!)
    for y in range(4, 19):
        hw = (2.0 + ((y - 4) / 5.0) * 24.5) if y < 9 else 26.5
        xa, xb = int(round(31.5 - hw)), int(round(31.5 + hw))
        fh_hw = 1.5 + ((y - 4) / 14.0) * 25.0
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        for x in range(xa, xb + 1):
            if y == 18:
                c = org[4] if x % 4 == 0 else (kaw[5] if x < 42 else kaw[2])
            elif abs(x - f_lx) < 0.9:
                c = org[5] if y % 2 == 0 else kaw[6]
            elif abs(x - f_rx) < 0.9:
                c = org[4] if y % 3 == 0 else kaw[3]
            elif x < f_lx:
                c = kaw[6] if (y % 3 == 0) else (kaw[5] if x > xa else org[4])
            elif x > f_rx:
                c = kaw[1] if (y % 3 == 2 or x == xb) else rt[2]
            else:
                c = giwa_pixel(x, y - 4, course_h=4, lit_bias=1 if x < 34 else 0, seed=141)
            put(px, w, h, x, y, c)

    # 3. Integrated Golden Dragon-Tail Chimi (`황금 치미`) anchored onto ridge corners + Central Flaming Pearl!
    for dy, (dx_l, w_c) in enumerate([(8, 3), (7, 4), (7, 4), (8, 4), (9, 4), (10, 4)]):
        for i in range(w_c):
            col_c = org[5] if i == 0 else (org[4] if i < w_c - 1 else cha[5])
            put(px, w, h, dx_l + i, 1 + dy, col_c)
            put(px, w, h, w - 1 - (dx_l + i), 1 + dy, col_c)
    for y in range(0, 7):
        for x in range(28, 36):
            if abs(x - 31.5) <= (1.2 if y < 2 else 2.6):
                put(px, w, h, x, y, wh[6] if (y in (2, 3) and x in (31, 32)) else (teal[4] if y in (4, 5) else org[5]))
    return im


def build_tower_pagoda_top_4w() -> Image.Image:
    """64x48 (`4x3`, `pavilion_34`) True 3/4 Overhanging Pagoda Belfry Roof + Stepped Crimson Bell Chamber!"""
    im = new_canvas(4, 3)  # 64x48
    w, h = im.size
    px = im.load()
    kaw = R["kawara"]
    rt = R["rooftile"]
    org = R["orange"]
    cha = R["cha"]
    aka = R["aka"]
    ced = R["cedar"]
    wd = R["wood"]
    mid = R["midori"]
    teal = R["teal"]
    wh = R["white"]

    # 1. Open 4th-Storey Stepped-In Crimson Belfry Chamber (`x=7..56` = `50px` wide -> `62px` roof overhangs by +12px!)
    rect(px, w, h, 7, 29, 56, 47, wd[0])
    # Shaded East side return wall (`x=52..56`) for unmistakable 3/4 depth!
    rect(px, w, h, 52, 29, 56, 47, aka[1])
    for y in range(31, 42):
        for x in range(11, 51):
            if (x + y) % 7 == 0:
                put(px, w, h, x, y, wd[1])

    # Massive Hanging Antique-Bronze Bell (`황동 대범종`, x=24..37, y=30..41) + Wooden Striker Log (`당목`)
    rect(px, w, h, 29, 30, 32, 31, org[4])
    bell_widths = [4, 5, 6, 6, 6, 7, 7, 7, 8, 8]
    for dy, bw in enumerate(bell_widths):
        by = 32 + dy
        for x in range(31 - bw, 31 + bw):
            rel = x - (31 - bw)
            if dy in (2, 6):
                c = mid[4] if rel < bw else mid[2]
            elif rel in (1, 2):
                c = cha[7] if dy < 5 else org[5]
            elif rel < bw:
                c = cha[5]
            elif rel < bw + 4:
                c = cha[4]
            else:
                c = cha[2]
            put(px, w, h, x, by, c)
    for ry_s in range(31, 35):
        put(px, w, h, 42, ry_s, ced[3])
        put(px, w, h, 47, ry_s, ced[3])
    rect(px, w, h, 39, 35, 50, 36, ced[5])
    rect(px, w, h, 39, 37, 50, 37, ced[2])
    put(px, w, h, 39, 35, org[5])

    # Four stout crimson belfry columns (`x=7..10`, `19..21`, `41..43`, `53..56`) + diagonal eave knee-braces
    for px0, px1 in [(7, 10), (19, 21), (41, 43), (53, 56)]:
        _draw_crimson_pillar(px, w, h, px0, px1, 29, 46)
    for d_kb in range(5):
        put(px, w, h, 3 + d_kb, 29 + d_kb, ced[3])
        put(px, w, h, 60 - d_kb, 29 + d_kb, ced[2])

    # Carved crimson & teal balustrade (`x=6..57` = `52px` wide, `y=42..47`) -> roof `62px` overhangs by `+10px`!
    rect(px, w, h, 6, 42, 57, 42, org[4])
    rect(px, w, h, 6, 43, 57, 43, aka[4])
    for x in range(6, 58):
        put(px, w, h, x, 44, aka[3] if x % 3 == 0 else teal[3])
        put(px, w, h, x, 45, ced[3] if x % 2 == 0 else aka[2])
        put(px, w, h, x, 46, aka[3])
        put(px, w, h, x, 47, ced[1])

    # 2. Golden Pagoda Spire Finial (`상륜부 보륜·보주`, x=28..35, y=0..7)
    put(px, w, h, 31, 0, wh[6])
    put(px, w, h, 32, 0, org[5])
    for y, hw in [(1, 1), (2, 2), (3, 1), (4, 3), (5, 2), (6, 4), (7, 5)]:
        for x in range(32 - hw, 32 + hw):
            put(px, w, h, x, y, teal[4] if y in (2, 5) else (org[5] if x < 32 else cha[5]))

    # 3. True 3/4 Oblique 4-Slope/Octagonal Pagoda Roof (`x=1..62` = `62px` wide, `y=7..28`)
    #    - Upper `︿` back-hip envelope (`y=7..15`) flares out to `x=1..62`
    #    - Straight vertical outer side eaves (`x=1..62`, `y=15..28` -> `14px` vertical side-eave span >= 10px!)
    #    - Diagonal front hip ribs (`ㅅ`: `(31.5, 7) -> (2, 27)` & `(61, 27)`) + upturned golden corner wind-chimes!
    for y in range(7, 29):
        hw = (3.5 + ((y - 7) / 8.0) * 27.0) if y < 15 else 30.5
        xa, xb = max(1, int(round(31.5 - hw))), min(62, int(round(31.5 + hw)))
        fh_hw = 2.5 + ((y - 7) / 20.0) * 27.5
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        for x in range(xa, xb + 1):
            if y >= 27:
                c = (org[4] if x % 4 == 0 else kaw[5]) if y == 27 else (aka[2] if x < 44 else kaw[0])
            elif abs(x - f_lx) <= 1.0:
                c = org[5] if y % 3 == 0 else kaw[6]
            elif abs(x - f_rx) <= 1.0:
                c = org[4] if y % 3 == 0 else kaw[3]
            elif x < f_lx:
                # Sunlit West 3/4 roof facet (horizontal tile bands!)
                c = (org[4] if y >= 23 else kaw[6]) if x == xa else (kaw[6] if (y % 3 == 0) else kaw[4])
            elif x > f_rx:
                # Shaded East 3/4 roof facet!
                c = (org[3] if y >= 23 else kaw[1]) if x == xb else (kaw[3] if (y % 3 == 0) else rt[1])
            else:
                c = giwa_pixel(x, y - 7, course_h=5, lit_bias=1 if x < 32 else 0, seed=157)
            put(px, w, h, x, y, c)
    # Golden corner wind-chimes (`풍경`) hanging below wide roof eaves (`x=2, 61`, `y=29..31`)
    for wx in (2, 61):
        put(px, w, h, wx, 29, org[5])
        put(px, w, h, wx, 30, teal[4])
        put(px, w, h, wx, 31, org[3])
    return im


def build_portal_sect_double_gate() -> Image.Image:
    """64x32 (`4x2` tiles) Grand Wuxia Double Entrance (`문파 대청 쌍문`) with Dark Grounded Plinth!"""
    im = new_canvas(4, 2)  # 64x32
    w, h = im.size
    px = im.load()
    st = R["stone"]
    aka = R["aka"]
    org = R["orange"]
    teal = R["teal"]
    wh = R["white"]

    draw_ashlar_stone(px, w, h, 0, w - 1, 5, 31, seed=211)
    draw_dancheong_frieze(px, w, h, 0, w - 1, 0)
    for px0, px1 in [(0, 3), (13, 16), (47, 50), (60, 63)]:
        _draw_crimson_pillar(px, w, h, px0, px1, 5, 29)

    # Central 26x26px vermilion double doors (x=19..44, y=6..31)
    _draw_arch_door(px, w, h, 19, 6, 26, 26, stud_rows=4, grand=True)
    _draw_drum_stone(px, w, h, 15, 29)
    _draw_drum_stone(px, w, h, 48, 29)
    draw_silk_lantern(px, w, h, 9, 8, small=False)
    draw_silk_lantern(px, w, h, 54, 8, small=False)

    # Zero-text jade & gold cloud medallion above arch
    rect(px, w, h, 26, 1, 37, 5, org[4])
    rect(px, w, h, 27, 2, 36, 4, teal[3])
    rect(px, w, h, 30, 3, 33, 3, wh[6])
    # Heavy grounded dark-granite plinth & threshold across bottom 2 rows (`y=30..31` -> botLum <= 55!)
    rect(px, w, h, 0, 29, w - 1, 29, st[3])
    rect(px, w, h, 0, 30, w - 1, 30, st[1])
    rect(px, w, h, 0, 31, w - 1, 31, st[0])
    return im


# ---------------------------------------------------------------------------
# Part 2 — Pure 16px Tile-Grid Stamping Assembler on Real Bundled Map Tiles
# ---------------------------------------------------------------------------

def load_terrain_4x4(kit_id: str) -> list[list[Image.Image]]:
    chipset = Image.open(CHIPSET_PATH).convert("RGBA")
    meta = json.load(open(TILESET_JSON_PATH, encoding="utf-8"))
    tpr = int(meta["tilesPerRow"])
    for kit in meta["structureKits"]:
        if kit.get("id") == kit_id:
            grid: list[list[Image.Image]] = []
            for row in kit["rows"]:
                r_imgs: list[Image.Image] = []
                for tid in row["tiles"]:
                    tx, ty = tid % tpr, tid // tpr
                    r_imgs.append(chipset.crop((tx * TILE, ty * TILE, (tx + 1) * TILE, (ty + 1) * TILE)))
                grid.append(r_imgs)
            return grid
    raise KeyError(f"Terrain kit {kit_id!r} not found in {TILESET_JSON_PATH}")


def crop_character_24x32(slot_index: int = 5, facing: str = "north") -> Image.Image:
    """Crop 24x32 standing frame from `FantasyPeople1.png` (default slot 5 = 철권 무도가 사부)."""
    sheet = Image.open(CHARSET_PATH).convert("RGBA")
    bx = (slot_index % 4) * 72
    by = (slot_index // 4) * 128
    dir_row = {"north": 0, "east": 1, "south": 2, "west": 3}[facing]
    x0 = bx + 24  # Middle idle standing column
    y0 = by + dir_row * 32
    return sheet.crop((x0, y0, x0 + 24, y0 + 32))


class TileGridStamper:
    """Strict 16px-grid modular stamping assembler — ONLY stamps modular parts onto real map tiles."""

    def __init__(
        self,
        tw: int,
        th: int,
        parts: dict[str, Image.Image],
        pave_4x4: list[list[Image.Image]],
        loam_4x4: list[list[Image.Image]],
    ) -> None:
        self.tw = tw
        self.th = th
        self.parts = parts
        self.pave_4x4 = pave_4x4
        self.loam_4x4 = loam_4x4
        self.canvas = Image.new("RGBA", (tw * TILE, th * TILE), (0, 0, 0, 255))
        self.stamps: list[dict[str, Any]] = []

    def fill_ground(self, is_loam_fn: Any) -> None:
        for ty in range(self.th):
            for tx in range(self.tw):
                src = self.loam_4x4 if is_loam_fn(tx, ty) else self.pave_4x4
                tile_im = src[ty % 4][tx % 4]
                self.canvas.paste(tile_im, (tx * TILE, ty * TILE))

    def stamp(self, part_name: str, tx: int, ty: int) -> None:
        if part_name not in self.parts:
            raise KeyError(f"Unknown modular part: {part_name}")
        im = self.parts[part_name]
        self.canvas.alpha_composite(im, (tx * TILE, ty * TILE))
        self.stamps.append({"part": part_name, "tx": tx, "ty": ty})

    def stamp_ridge_span(self, tx0: int, width_tiles: int, ty: int) -> None:
        assert width_tiles >= 4
        self.stamp("roof_ridge_l", tx0, ty)
        for i in range(width_tiles - 4):
            variant = "roof_ridge_mA" if i % 2 == 0 else "roof_ridge_mB"
            self.stamp(variant, tx0 + 2 + i, ty)
        self.stamp("roof_ridge_r", tx0 + width_tiles - 2, ty)

    def stamp_crimson_wall_span(
        self,
        tx0: int,
        width_tiles: int,
        ty: int,
        *,
        left_flush: bool = False,
        right_flush: bool = False,
        phase: int = 0,
    ) -> None:
        for i in range(width_tiles):
            tx = tx0 + i
            if i == 0 and not left_flush:
                self.stamp("wall_crimson_2f_l", tx, ty)
            elif i == width_tiles - 1 and not right_flush:
                self.stamp("wall_crimson_2f_r", tx, ty)
            else:
                p = "wall_crimson_2f_mA" if (i + phase) % 2 == 0 else "wall_crimson_2f_mB"
                self.stamp(p, tx, ty)

    def stamp_stone_wall_span(
        self,
        tx0: int,
        width_tiles: int,
        ty: int,
        *,
        left_flush: bool = False,
        right_flush: bool = False,
    ) -> None:
        for i in range(width_tiles):
            tx = tx0 + i
            if i == 0 and not left_flush:
                self.stamp("wall_stone_1f_l", tx, ty)
            elif i == width_tiles - 1 and not right_flush:
                self.stamp("wall_stone_1f_r", tx, ty)
            else:
                self.stamp("wall_stone_1f_m", tx, ty)

    def stamp_skirt_span(
        self,
        tx0: int,
        width_tiles: int,
        ty: int,
        *,
        left_flush: bool = False,
        right_flush: bool = False,
    ) -> None:
        for i in range(width_tiles):
            tx = tx0 + i
            if i == 0 and not left_flush:
                self.stamp("band_eave_skirt_l", tx, ty)
            elif i == width_tiles - 1 and not right_flush:
                self.stamp("band_eave_skirt_r", tx, ty)
            else:
                self.stamp("band_eave_skirt_m", tx, ty)

    def stamp_character(self, char_im: Image.Image, px_x: int, px_y: int, label: str) -> None:
        self.canvas.alpha_composite(char_im, (px_x, px_y))
        self.stamps.append({"character": label, "px": [px_x, px_y], "size": [24, 32]})


def assemble_compound_1(
    parts: dict[str, Image.Image],
    pave: list[list[Image.Image]],
    loam: list[list[Image.Image]],
) -> tuple[Image.Image, list[dict[str, Any]]]:
    """Compound 1 (`20x15` = 320x240):
    시공법 ① 백옥 월대 대계단 + `6×3` 주칠 삼문 `ㄷ`자 중정 대궁궐 (`XL`).
    North 3-storey Main Hall (14 tiles wide, tx=3..16, base ty=10) + Left & Right 4-tile
    gable_front wings (tx=3..6 & tx=13..16) stepping 3 tiles further SOUTH (base ty=13)
    and fusing into the main roof via `roof_valley_4w`!
    """
    st = TileGridStamper(20, 15, parts, pave, loam)
    # Lush bamboo-grove loam behind/beside upper roofs so swept kawara silhouettes pop cleanly;
    # wide walkable bluestone arena courtyard across the central & foreground palace plaza!
    st.fill_ground(lambda tx, ty: tx <= 2 or tx >= 17 or ty <= 9)

    # --- North 3-Storey Main Hall (tx=3..16, 14 tiles wide, base at ty=10) ---
    st.stamp_ridge_span(3, 14, 0)                      # ty=0..2: Main swept kawara roof
    st.stamp("crown_golden_chimi", 8, 0)               # ty=0..1: Golden dragon-tail chimi & emblem

    # 3F (ty=3..4) + 3F/2F intermediate pent-roof skirt (ty=5)
    st.stamp_crimson_wall_span(3, 14, 3, phase=0)
    st.stamp("win_moon_lattice", 9, 3)
    st.stamp("win_tall_shutter", 7, 3)
    st.stamp("win_tall_shutter", 12, 3)
    st.stamp_skirt_span(3, 14, 5)

    # 2F (ty=6..7) + 2F/1F intermediate pent-roof skirt (ty=8)
    st.stamp_crimson_wall_span(3, 14, 6, phase=0)
    st.stamp("win_moon_lattice", 7, 6)
    st.stamp("win_moon_lattice", 11, 6)
    st.stamp("win_tall_shutter", 9, 6)
    st.stamp("win_tall_shutter", 10, 6)
    st.stamp_skirt_span(3, 14, 8)

    # 1F (ty=9..10) + Monumental 6x3 Imperial Triple Arch Gate (tx=7..12, ty=8..10)
    st.stamp_stone_wall_span(3, 14, 9)
    st.stamp("portal_imperial_triple_gate", 7, 8)

    # White-marble Jade Balustrade Terrace & Dragon-Relief Grand Stair (tx=7..12, ty=11..12)
    st.stamp("terrace_jade_grand_stair", 7, 11)

    # --- Flanking Left (`tx=3..6`) & Right (`tx=13..16`) 3-Storey `gable_front` Wings (step 3 tiles SOUTH -> ty=13!) ---
    # Flush inner edges (`right_flush` on left wing, `left_flush` on right wing) -> ZERO 2px seam crack against terrace/hall!
    for w_tx, is_left_w in ((3, True), (13, False)):
        l_fl = not is_left_w
        r_fl = is_left_w
        st.stamp("roof_valley_4w", w_tx, 1)
        st.stamp("roof_gable_slope_4w", w_tx, 3)
        st.stamp("roof_gable_front_4w", w_tx, 4)
        st.stamp_crimson_wall_span(w_tx, 4, 6, left_flush=l_fl, right_flush=r_fl, phase=1)
        st.stamp("win_moon_lattice", w_tx + 1, 6)
        st.stamp_skirt_span(w_tx, 4, 8, left_flush=l_fl, right_flush=r_fl)
        st.stamp_crimson_wall_span(w_tx, 4, 9, left_flush=l_fl, right_flush=r_fl, phase=0)
        st.stamp("win_tall_shutter", w_tx + 1, 9)
        st.stamp("win_tall_shutter", w_tx + 2, 9)
        st.stamp_skirt_span(w_tx, 4, 11, left_flush=l_fl, right_flush=r_fl)
        st.stamp_stone_wall_span(w_tx, 4, 12, left_flush=l_fl, right_flush=r_fl)
        st.stamp("win_tall_shutter", w_tx + 1, 12)
        st.stamp("win_tall_shutter", w_tx + 2, 12)

    # 24x32 Martial Master character standing in the open courtyard before the 96x48 Triple Gate!
    char_im = crop_character_24x32(slot_index=5, facing="north")
    st.stamp_character(char_im, 10 * TILE - 12, 12 * TILE + 2, "FantasyPeople1#5_north_at_triple_gate")
    return st.canvas, st.stamps


def assemble_compound_2(
    parts: dict[str, Image.Image],
    pave: list[list[Image.Image]],
    loam: list[list[Image.Image]],
) -> tuple[Image.Image, list[dict[str, Any]]]:
    """Compound 2 (`19x13` = 304x208):
    시공법 ② 1층 관통 아치 골목 + 2층 홍등 구름다리(`운교`) 쌍둥이 주루·객잔 (`XL`).
    Left 3-storey Grand Tavern (`tx=1..7`, 7w, base `ty=10`) + Right 2-storey Guest Annex
    (`tx=12..17`, 6w, stepped 1 tile south -> base `ty=11`) connected across a 4-tile
    walkable paved alley (`tx=8..11`) by `skybridge_covered_2f` (`ty=7..9`)!
    """
    st = TileGridStamper(19, 13, parts, pave, loam)
    # Loam garden behind upper roofs; paved street across foreground & all the way through the 4-tile alley!
    st.fill_ground(lambda tx, ty: (tx == 0 or tx == 18) or (ty <= 6 and not (8 <= tx <= 11)))

    # --- Left 3-Storey Grand Tavern (`tx=1..7`, 7 tiles wide, base at `ty=10`) ---
    st.stamp_ridge_span(1, 7, 0)                       # ty=0..2
    st.stamp_crimson_wall_span(1, 7, 3, phase=0)       # ty=3..4 (3F)
    st.stamp("win_moon_lattice", 3, 3)
    st.stamp("win_tall_shutter", 2, 3)
    st.stamp("win_tall_shutter", 5, 3)
    st.stamp_skirt_span(1, 7, 5)                       # ty=5 (3F/2F skirt)

    # 2F (`ty=6..7`): right_flush=True on tx=7 so the skybridge docks with 0px gap!
    st.stamp_crimson_wall_span(1, 7, 6, right_flush=True, phase=0)
    st.stamp("win_moon_lattice", 2, 6)
    st.stamp("win_moon_lattice", 5, 6)
    st.stamp_skirt_span(1, 7, 8, right_flush=True)     # ty=8 (2F/1F skirt)

    # 1F (`ty=9..10`): Open 4x2 Jianghu Tavern Loggia/Arcade (`tx=2..5, ty=9..10`)
    st.stamp_stone_wall_span(1, 7, 9)
    st.stamp("portal_inn_open_arcade", 2, 9)
    st.stamp("win_tall_shutter", 6, 9)

    # --- Right 2-Storey Guest Annex (`tx=12..17`, 6 tiles wide, stepped 1 tile SOUTH -> base `ty=11`) ---
    st.stamp_ridge_span(12, 6, 4)                      # ty=4..6
    # 2F (`ty=7..8`): left_flush=True on tx=12 so the skybridge docks with 0px gap!
    st.stamp_crimson_wall_span(12, 6, 7, left_flush=True, phase=0)
    st.stamp("win_moon_lattice", 14, 7)
    st.stamp("win_tall_shutter", 13, 7)
    st.stamp("win_tall_shutter", 16, 7)
    st.stamp_skirt_span(12, 6, 9, left_flush=True)     # ty=9 (2F/1F skirt)
    st.stamp_stone_wall_span(12, 6, 10)                # ty=10..11 (1F stepped 1 tile south!)
    st.stamp("portal_sect_double_gate", 13, 10)

    # --- 2-Storey Covered Timber Skybridge (`tx=8..11, ty=7..9`) spanning the 4-tile alley! ---
    st.stamp("skybridge_covered_2f", 8, 7)

    # Characters showing BOTH the open tavern arcade scale AND walking through the skybridge arch!
    char_south = crop_character_24x32(slot_index=5, facing="south")
    char_north = crop_character_24x32(slot_index=2, facing="north")
    # Walking right through the 100% transparent 32x22 ground arch breezeway (x=144..176, y=138..160)!
    st.stamp_character(char_south, 10 * TILE - 12, 9 * TILE - 2, "FantasyPeople1#5_walking_under_skybridge")
    # Standing before the open tavern loggia entrance
    st.stamp_character(char_north, 4 * TILE - 4, 10 * TILE + 8, "FantasyPeople1#2_at_tavern_loggia")
    return st.canvas, st.stamps


def assemble_compound_3(
    parts: dict[str, Image.Image],
    pave: list[list[Image.Image]],
    loam: list[list[Image.Image]],
) -> tuple[Image.Image, list[dict[str, Any]]]:
    """Compound 3 (`16x14` = 256x224):
    시공법 ③ 우측 4층 고층 장경각 종루탑(+1칸 최전방 돌출!) + 좌측 돌출 박공 서고 비대칭 `ㄱ`자 복합관 (`L/XL`).
    3-tier Z/Y spatial hierarchy: Center Hall (`ty=8`) -> Left Wing (`ty=11`) -> Right 4F Pagoda Bell Tower (`ty=12`)!
    """
    st = TileGridStamper(16, 14, parts, pave, loam)
    st.fill_ground(lambda tx, ty: tx == 0 or tx == 15 or ty <= 7)

    # --- Center Hall + Main Horizontal Roof (`tx=1..11` flush behind tower -> 0px seam!, base `ty=8`) ---
    st.stamp_ridge_span(1, 11, 1)
    st.stamp("crown_golden_chimi", 6, 0)
    st.stamp_crimson_wall_span(1, 11, 4, right_flush=True, phase=0)
    st.stamp("win_moon_lattice", 7, 4)
    st.stamp("win_tall_shutter", 5, 4)
    st.stamp("win_tall_shutter", 9, 4)
    st.stamp_skirt_span(1, 11, 6, right_flush=True)
    st.stamp_stone_wall_span(1, 11, 7, right_flush=True)
    st.stamp("portal_sect_double_gate", 6, 7)

    # --- Left Forward 2-Storey `gable_front` Scripture Hall (`tx=1..4`, steps south to `ty=11`, flush right edge!) ---
    st.stamp("roof_valley_4w", 1, 2)
    st.stamp("roof_gable_slope_4w", 1, 4)
    st.stamp("roof_gable_front_4w", 1, 5)
    st.stamp_crimson_wall_span(1, 4, 7, right_flush=True, phase=1)
    st.stamp("win_moon_lattice", 2, 7)
    st.stamp_skirt_span(1, 4, 9)
    st.stamp_stone_wall_span(1, 4, 10)
    st.stamp("win_tall_shutter", 2, 10)
    st.stamp("win_tall_shutter", 3, 10)

    # --- Right Forward-Protruding 4-Storey Pagoda Bell Tower (`tx=11..14`, `ty=1..12` -> +1 tile SOUTH of left wing, +4 SOUTH of hall!) ---
    st.stamp_stone_wall_span(11, 4, 11, left_flush=True)   # 1F (`ty=11..12`)
    st.stamp("win_tall_shutter", 12, 11)
    st.stamp("win_tall_shutter", 13, 11)
    st.stamp_skirt_span(11, 4, 10, left_flush=True)        # 1F/2F skirt (`ty=10`)
    st.stamp_crimson_wall_span(11, 4, 8, left_flush=True, phase=0)  # 2F (`ty=8..9`)
    st.stamp("win_tall_shutter", 12, 8)
    st.stamp("win_tall_shutter", 13, 8)
    st.stamp_skirt_span(11, 4, 7, left_flush=True)         # 2F/3F skirt (`ty=7`)
    st.stamp_crimson_wall_span(11, 4, 5, left_flush=True, phase=1)  # 3F (`ty=5..6`)
    st.stamp("win_moon_lattice", 12, 5)
    st.stamp_skirt_span(11, 4, 4, left_flush=True)         # 3F/4F skirt (`ty=4`)
    st.stamp("tower_pagoda_top_4w", 11, 1)                 # 4F Overhanging Pavilion Belfry + Bronze Bell (`ty=1..3`)!

    char_im = crop_character_24x32(slot_index=5, facing="north")
    st.stamp_character(char_im, 8 * TILE - 12, 8 * TILE + 8, "FantasyPeople1#5_north_at_scripture_hall")
    return st.canvas, st.stamps


# ---------------------------------------------------------------------------
# Parts Atlas Showcase (`mu_parts_atlas.png`)
# ---------------------------------------------------------------------------

def render_parts_atlas(parts_ordered: list[tuple[str, Image.Image]]) -> Image.Image:
    scale = 2
    cols = 4
    cell_w = 236
    cell_h = 152
    pad = 20
    header_h = 46
    rows = math.ceil(len(parts_ordered) / cols)
    aw = pad * 2 + cols * cell_w
    ah = header_h + pad + rows * cell_h

    atlas = Image.new("RGBA", (aw, ah), (20, 26, 36, 255))
    dr = ImageDraw.Draw(atlas)
    dr.text(
        (pad, 14),
        f"MURIM WUXIA MODULAR BUILDING KIT - {len(parts_ordered)} LOCKED-PALETTE PARTS (2x PIXEL SHOWCASE)",
        fill=(232, 200, 144, 255),
    )

    for idx, (name, im) in enumerate(parts_ordered):
        r, c = divmod(idx, cols)
        cx0 = pad + c * cell_w
        cy0 = header_h + r * cell_h
        dr.rounded_rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            radius=6,
            fill=(30, 38, 52, 255),
            outline=(68, 84, 108, 255),
        )
        # Subtle 16px*scale checker inside sprite preview box
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        bx = cx0 + (cell_w - big.width) // 2
        by = cy0 + 16 + (cell_h - 46 - big.height) // 2
        for gy in range(0, big.height, 8):
            for gx in range(0, big.width, 8):
                chk = (38, 48, 64, 255) if ((gx // 8 + gy // 8) % 2 == 0) else (33, 42, 57, 255)
                dr.rectangle([bx + gx, by + gy, min(bx + big.width - 1, bx + gx + 7), min(by + big.height - 1, by + gy + 7)], fill=chk)
        atlas.alpha_composite(big, (bx, by))
        tw, th = im.width // TILE, im.height // TILE
        dr.text((cx0 + 12, cy0 + cell_h - 26), f"{name} ({tw}x{th}t = {im.width}x{im.height}px)", fill=(208, 220, 232, 255))

    return atlas


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    builders: list[tuple[str, Image.Image, str]] = [
        ("roof_ridge_l", build_roof_ridge_end("l"), "roof_main"),
        ("roof_ridge_mA", build_roof_ridge_m("A"), "roof_main"),
        ("roof_ridge_mB", build_roof_ridge_m("B"), "roof_main"),
        ("roof_ridge_r", build_roof_ridge_end("r"), "roof_main"),
        ("roof_gable_front_4w", build_roof_gable_front_4w(), "roof_gable_wing"),
        ("roof_gable_slope_4w", build_roof_gable_slope_4w(), "roof_gable_wing"),
        ("roof_valley_4w", build_roof_valley_4w(), "roof_gable_wing"),
        ("wall_stone_1f_l", build_wall_stone_1f("l"), "wall_1f_granite"),
        ("wall_stone_1f_m", build_wall_stone_1f("m"), "wall_1f_granite"),
        ("wall_stone_1f_r", build_wall_stone_1f("r"), "wall_1f_granite"),
        ("wall_crimson_2f_l", build_wall_crimson_2f("l"), "wall_2f_crimson"),
        ("wall_crimson_2f_mA", build_wall_crimson_2f("mA"), "wall_2f_crimson"),
        ("wall_crimson_2f_mB", build_wall_crimson_2f("mB"), "wall_2f_crimson"),
        ("wall_crimson_2f_r", build_wall_crimson_2f("r"), "wall_2f_crimson"),
        ("band_eave_skirt_l", build_band_eave_skirt("l"), "band_skirt"),
        ("band_eave_skirt_m", build_band_eave_skirt("m"), "band_skirt"),
        ("band_eave_skirt_r", build_band_eave_skirt("r"), "band_skirt"),
        ("win_moon_lattice", build_win_moon_lattice(), "window_overlay"),
        ("win_tall_shutter", build_win_tall_shutter(), "window_overlay"),
        ("portal_imperial_triple_gate", build_portal_imperial_triple_gate(), "monumental_portal"),
        ("portal_inn_open_arcade", build_portal_inn_open_arcade(), "monumental_portal"),
        ("portal_sect_double_gate", build_portal_sect_double_gate(), "monumental_portal"),
        ("skybridge_covered_2f", build_skybridge_covered_2f(), "special_connector"),
        ("terrace_jade_grand_stair", build_terrace_jade_grand_stair(), "special_connector"),
        ("crown_golden_chimi", build_crown_golden_chimi(), "rooftop_crown"),
        ("tower_pagoda_top_4w", build_tower_pagoda_top_4w(), "tower_belfry"),
    ]

    allowed_rgb = load_palette(PALETTE_PATH)
    parts_dict: dict[str, Image.Image] = {}
    parts_meta: list[dict[str, Any]] = []
    failures: list[str] = []

    for name, im, category in builders:
        out_p = PARTS_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        parts_dict[name] = im
        parts_meta.append({
            "id": name,
            "file": f"parts/{name}.png",
            "category": category,
            "tiles": [im.width // TILE, im.height // TILE],
            "pixels": [im.width, im.height],
            "opaque_pixels": rep.opaque_pixels,
            "unique_colors": rep.unique_colors,
            "pv": rep.palette_violations,
            "av": rep.alpha_violations,
            "pb": rep.pure_black_pixels,
            "ok": rep.ok,
            "pixel_sha256": rep.pixel_sha256,
        })
        status = "PASS" if (rep.ok and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0) else "FAIL"
        print(
            f"[{status}] {name:30s} {im.width:3d}x{im.height:<3d} "
            f"colors={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels}"
        )
        if status != "PASS":
            failures.append(f"{name}: {rep.errors}")

    if failures:
        raise SystemExit("verify_sprite failed:\n" + "\n".join(failures))

    # Verify skybridge 32x22 center ground arch breezeway is 100% transparent
    sb_px = parts_dict["skybridge_covered_2f"].load()
    non_clear = sum(1 for y in range(26, 48) for x in range(16, 48) if sb_px[x, y][3] != 0)
    assert non_clear == 0, f"skybridge arch breezeway must be 100% transparent, got {non_clear}"

    # Verify roof_ridge_* bottom 2 rows are 100% opaque
    for rname in ("roof_ridge_l", "roof_ridge_mA", "roof_ridge_mB", "roof_ridge_r"):
        rim = parts_dict[rname]
        rpx = rim.load()
        trans_bot = sum(1 for y in (46, 47) for x in range(rim.width) if rpx[x, y][3] != 255)
        assert trans_bot == 0, f"{rname} bottom 2 rows must be 100% opaque, got {trans_bot} transparent px"

    # Load real 4x4 seamless ground kits from murim-wuxia-chipset.png
    pave_4x4 = load_terrain_4x4("mu-f18-ter-bluestone-arena-pave")
    loam_4x4 = load_terrain_4x4("mu-f18-ter-bamboo-grove-loam")

    c1_im, c1_stamps = assemble_compound_1(parts_dict, pave_4x4, loam_4x4)
    c2_im, c2_stamps = assemble_compound_2(parts_dict, pave_4x4, loam_4x4)
    c3_im, c3_stamps = assemble_compound_3(parts_dict, pave_4x4, loam_4x4)

    c1_path = OUT_DIR / "mu_comp_1_imperial_courtyard.png"
    c2_path = OUT_DIR / "mu_comp_2_skybridge_twin_inn.png"
    c3_path = OUT_DIR / "mu_comp_3_asymmetric_pagoda_hall.png"
    c1_im.save(c1_path)
    c2_im.save(c2_path)
    c3_im.save(c3_path)

    atlas_im = render_parts_atlas([(n, im) for n, im, _ in builders])
    atlas_path = OUT_DIR / "mu_parts_atlas.png"
    atlas_im.save(atlas_path)

    meta_out = {
        "theme": "murim_wuxia",
        "palette": "harness/object-gen-v2/palettes/murim-wuxia.json",
        "tile_size": TILE,
        "ground_terrains": [
            "mu-f18-ter-bluestone-arena-pave",
            "mu-f18-ter-bamboo-grove-loam",
        ],
        "scale_reference_character": {
            "sheet": "public/assets/generated/charsets/FantasyPeople1.png",
            "size_px": [24, 32],
            "slots_used": [5, 2],
        },
        "parts_count": len(parts_meta),
        "parts": parts_meta,
        "compounds": [
            {
                "id": "mu_comp_1_imperial_courtyard",
                "file": "mu_comp_1_imperial_courtyard.png",
                "title": "시공법 ① 백옥 월대 대계단 + 6×3 주칠 삼문 ㄷ자 중정 대궁궐 (XL)",
                "tiles": [20, 15],
                "pixels": [320, 240],
                "highlights": [
                    "14-tile 3-storey Main Hall with crown_golden_chimi + 6x3 portal_imperial_triple_gate + 6x2 terrace_jade_grand_stair",
                    "Twin 4-tile gable_front wings stepping 3 tiles south onto bluestone courtyard and fusing via roof_valley_4w",
                ],
                "stamp_count": len(c1_stamps),
                "stamps": c1_stamps,
            },
            {
                "id": "mu_comp_2_skybridge_twin_inn",
                "file": "mu_comp_2_skybridge_twin_inn.png",
                "title": "시공법 ② 1층 관통 아치 골목 + 2층 홍등 구름다리(운교) 쌍둥이 주루·객잔 (XL)",
                "tiles": [19, 13],
                "pixels": [304, 208],
                "highlights": [
                    "Left 7-tile 3-storey Grand Tavern with 4x2 portal_inn_open_arcade open loggia + upper moon-lattice balconies",
                    "Right 6-tile 2-storey Guest Annex stepped 1 tile south across a 4-tile walkable paved alley",
                    "Connected at 2F by 4x3 skybridge_covered_2f with 32x22 transparent ground arch breezeway & character walking underneath",
                ],
                "stamp_count": len(c2_stamps),
                "stamps": c2_stamps,
            },
            {
                "id": "mu_comp_3_asymmetric_pagoda_hall",
                "file": "mu_comp_3_asymmetric_pagoda_hall.png",
                "title": "시공법 ③ 우측 4층 고층 장경각 종루탑 + 좌측 돌출 박공 서고 비대칭 ㄱ자 복합관 (L)",
                "tiles": [16, 13],
                "pixels": [256, 208],
                "highlights": [
                    "Left forward depth-0 gable_front Scripture Wing fusing via roof_valley_4w into depth-1 Center Hall",
                    "Center Hall with 4x2 grand double portal + Right soaring 4-storey Pagoda Bell Tower with hanging bronze bell",
                ],
                "stamp_count": len(c3_stamps),
                "stamps": c3_stamps,
            },
        ],
    }
    meta_path = OUT_DIR / "meta_murim_pilot.json"
    meta_path.write_text(json.dumps(meta_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved compounds: {c1_path.name}, {c2_path.name}, {c3_path.name}, {atlas_path.name}, {meta_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
