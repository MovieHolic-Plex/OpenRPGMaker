#!/usr/bin/env python3
"""
1-Pass Carbon Medium generator for Joseon/Baram Coastal Port & Harbor Objects.
Target batch: tiledata/joseon-ogv2/port-harbor/pieces/
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PALETTE_PATH = BATCH_DIR.parents[2] / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for colors in PAL.values() for c in colors
}
TRANSPARENT = (0, 0, 0, 0)


# ---------------------------------------------------------------------------
# Crisp Pixel-Art Primitives (strictly binary alpha & palette-locked)
# ---------------------------------------------------------------------------
def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), TRANSPARENT)


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), c)


def gpx(img: Image.Image, x: int, y: int) -> tuple[int, int, int, int]:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return TRANSPARENT


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def bline(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
) -> None:
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.5)
            ny = (y - cy) / max(ry, 0.5)
            if nx * nx + ny * ny <= 1.0:
                px(img, x, y, c)


def contact_shadow_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    """Grounded 2-step opaque contact shadow matching keyaki/teishoku references."""
    s_core = PAL["kuro"][0]
    s_mid = PAL["kuro"][1]
    s_edge = PAL["pavement"][0]
    x0, x1 = int(math.floor(cx - rx - 2)), int(math.ceil(cx + rx + 2))
    y0, y1 = int(math.floor(cy - ry - 2)), int(math.ceil(cy + ry + 2))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.5)
            ny = (y - cy) / max(ry, 0.5)
            d2 = nx * nx + ny * ny
            if d2 <= 0.72:
                px(img, x, y, s_core)
            elif d2 <= 0.96:
                px(img, x, y, s_mid)
            elif d2 <= 1.12 and ((x + y) % 2 == 0):
                px(img, x, y, s_edge)


def hhash(x: int, y: int, seed: int = 17) -> int:
    v = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (v ^ (v >> 13)) & 0xFFFF


# ---------------------------------------------------------------------------
# 1. js-ogv2-port-sailship.png (5x4 = 80x64px) — 조선 포구 범선·무역선
# ---------------------------------------------------------------------------
def gen_sailship() -> Image.Image:
    img = new_canvas(80, 64)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["straw"]
    cr = PAL["cream"]
    sl = PAL["steel"]
    ch = PAL["cha"]
    rd = PAL["red"]

    # Grounded bottom-right contact shadow under hull & stern rudder
    contact_shadow_ellipse(img, 43, 56, 33, 5.8)
    contact_shadow_ellipse(img, 64, 55, 12, 4.5)

    # Hull geometry: Joseon hanseon (curved flat-prow bow left, wide 3/4 deck, raised stern right)
    def deck_bounds(x: int) -> tuple[int, int] | None:
        if x < 6 or x > 74:
            return None
        # Normalized along hull length
        t = (x - 6) / 68.0
        # Top edge (far gunwale) curves up at bow (left) and stern (right)
        arch = 5.5 * ((t - 0.46) ** 2) / 0.25
        y_top = int(round(34.5 - arch * 1.4 - (2.2 if x > 58 else 0.0) - (1.8 if x < 15 else 0.0)))
        # Half-width of visible 3/4 top deck plane (widest amidships ~12px)
        beam = math.sin(min(1.0, max(0.05, t * 0.94 + 0.04)) * math.pi)
        deck_h = int(round(4.0 + 9.5 * (beam ** 0.75)))
        if x > 62:
            deck_h = max(6, deck_h - 1)
        y_front_gunwale = y_top + deck_h
        return y_top, y_front_gunwale

    # Draw hull broadside (front vertical curved strakes below front gunwale)
    for x in range(6, 75):
        b = deck_bounds(x)
        if not b:
            continue
        y_top, y_fg = b
        t = (x - 6) / 68.0
        # Hull depth tapers up at bow & stern
        hull_depth = int(round(7.0 + 6.5 * math.sin(min(1.0, max(0.08, t * 0.92 + 0.05)) * math.pi)))
        if x < 12:
            hull_depth = max(4, hull_depth - (12 - x) // 2)
        y_keel = min(57, y_fg + hull_depth)

        for y in range(y_fg, y_keel + 1):
            rel = y - y_fg
            if y == y_keel or x in (6, 74):
                c = dw[0]
            elif rel == 0:
                # Sunlit front gunwale cap
                c = cd[5] if x < 48 else cd[4]
            elif rel == 1:
                c = wd[5] if x < 42 else wd[4]
            else:
                # Clinker strakes (3px per heavy pine plank)
                strake = (rel - 2) // 3
                seam = ((rel - 2) % 3 == 0)
                if seam:
                    c = dw[1] if rel < hull_depth - 2 else dw[0]
                else:
                    base_idx = max(1, 4 - strake)
                    if x > 56:
                        base_idx = max(1, base_idx - 1)
                    if x < 18 and strake <= 1:
                        base_idx = min(5, base_idx + 1)
                    # Subtle wood grain
                    if hhash(x // 3, y, 11) % 5 == 0:
                        c = dw[min(5, base_idx + 1)]
                    else:
                        c = wd[base_idx] if base_idx >= 2 else dw[2]
            px(img, x, y, c)

    # Vertical external hull ribs / wales (멍에/가룡목) & wooden peg bolts
    for rx in (17, 27, 38, 49, 60):
        b = deck_bounds(rx)
        if b:
            _, y_fg = b
            for y in range(y_fg + 1, min(56, y_fg + 11)):
                if gpx(img, rx, y)[3] == 255:
                    px(img, rx, y, dw[2] if y > y_fg + 4 else wd[3])
                    px(img, rx + 1, y, dw[1])
            px(img, rx, y_fg + 2, cd[5])

    # Joseon flat bow transom timbers (비우판, x=4..13)
    for idx, bx in enumerate(range(4, 12)):
        by0 = 29 + idx // 2
        by1 = 42 + idx
        vline(img, bx, by0, by1, dw[0] if bx == 4 else (wd[4] if bx % 2 == 0 else dw[3]))
        px(img, bx, by0, cd[5] if bx < 9 else cd[4])
        px(img, bx, by1, dw[0])
    # Heavy bow cross-horn beam (이물 멍에)
    hline(img, 3, 13, 31, dw[1])
    hline(img, 4, 13, 30, cd[5])
    px(img, 3, 30, dw[0])

    # Iron anchor hanging at port bow (x=11..15, y=38..49)
    vline(img, 13, 37, 47, sl[1])
    vline(img, 12, 38, 46, sl[3])
    hline(img, 10, 16, 46, sl[2])
    px(img, 9, 45, sl[4])
    px(img, 10, 45, sl[3])
    px(img, 16, 45, sl[1])
    px(img, 17, 44, sl[0])
    px(img, 13, 37, sl[4])

    # Draw wide 3/4 top plank deck
    for x in range(8, 74):
        b = deck_bounds(x)
        if not b:
            continue
        y_top, y_fg = b
        for y in range(y_top, y_fg):
            if y == y_top:
                px(img, x, y, dw[0])
            elif y == y_top + 1:
                # Far gunwale rail
                px(img, x, y, cd[4] if x < 55 else cd[3])
            elif y == y_top + 2:
                # Inner gunwale shadow on deck
                px(img, x, y, wd[2])
            else:
                # Longitudinal Joseon deck planks (2px per plank)
                plank_row = (y - 30) // 2
                is_seam = ((y - 30) % 2 == 0) and (hhash(x // 6, plank_row, 23) % 4 != 0)
                butt_joint = ((x + plank_row * 7) % 14 == 0)
                if is_seam or butt_joint:
                    c = wd[2] if x < 56 else dw[3]
                else:
                    tone = 4 if (plank_row + (x // 14)) % 2 == 0 else 3
                    if x > 59:
                        # Raised stern poop deck slightly brighter
                        c = cd[min(5, tone + 1)]
                    else:
                        c = cd[tone] if hhash(x, y, 31) % 3 != 0 else wd[tone + 1]
                px(img, x, y, c)

    # Stern poop-deck step & carved lattice rail (x=59..74)
    b_stern = deck_bounds(59)
    if b_stern:
        vline(img, 59, b_stern[0] + 1, b_stern[1] - 1, dw[1])
        vline(img, 60, b_stern[0] + 1, b_stern[1] - 1, cd[5])
    # Stern rail posts & top bar
    for x in range(60, 74):
        b = deck_bounds(x)
        if b:
            yt = b[0]
            px(img, x, yt - 2, cd[5])
            px(img, x, yt - 3, dw[0])
            if x % 3 == 0:
                px(img, x, yt - 1, wd[3])
    # Stern rudder & sweep (키, x=71..78, y=32..57)
    bline(img, 70, 31, 77, 54, dw[1])
    bline(img, 71, 31, 78, 54, wd[4])
    bline(img, 72, 34, 78, 56, dw[0])
    for ry in range(47, 56):
        hline(img, 73, 77, ry, wd[3] if ry < 52 else dw[2])
        px(img, 78, ry, dw[0])
    # Tiller handle on stern deck
    hline(img, 64, 71, 31, cd[5])
    hline(img, 64, 71, 32, wd[2])

    # Deck Cargo 1: Tied straw rice bales (가마니) on foredeck (x=18..30, y=34..43)
    def draw_straw_bale(bx: int, by: int, bw: int, bh: int) -> None:
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                if x in (bx, bx + bw - 1) or y in (by, by + bh - 1):
                    c = st[0]
                elif y == by + 1:
                    c = st[5] if (x + y) % 2 == 0 else st[4]
                elif y < by + bh // 2 + 1:
                    c = st[4] if (x % 3 != 0) else st[3]
                else:
                    c = st[2] if (x + y) % 2 == 0 else st[1]
                # Rope bindings
                if x in (bx + 2, bx + bw - 3) and by < y < by + bh - 1:
                    c = wd[2] if y > by + 2 else cd[4]
                px(img, x, y, c)

    draw_straw_bale(18, 35, 10, 6)
    draw_straw_bale(21, 38, 10, 6)
    draw_straw_bale(20, 32, 9, 5)

    # Deck Cargo 2: Onggi jars & wooden trade chest aft of mast (x=45..58, y=33..44)
    # Wooden trade crate
    for y in range(34, 41):
        for x in range(45, 54):
            if x in (45, 53) or y in (34, 40):
                px(img, x, y, dw[1])
            elif y <= 36:
                px(img, x, y, cd[5] if x < 51 else cd[4])
            else:
                px(img, x, y, wd[4] if y == 37 else wd[3])
    hline(img, 46, 52, 37, dw[2])
    # Two glazed Onggi jars (x=52..58, y=35..43 & x=47..52, y=38..44)
    for jcx, jcy in ((55, 39), (49, 41)):
        fill_ellipse(img, jcx, jcy, 3.2, 3.4, ch[1])
        fill_ellipse(img, jcx - 0.3, jcy - 0.3, 2.4, 2.5, ch[3])
        px(img, jcx - 1, jcy - 1, ch[5])
        px(img, jcx, jcy - 2, cr[4])
        hline(img, jcx - 1, jcx + 1, jcy - 3, dw[1])

    # Coiled mooring rope on foredeck (x=11..16, y=34..38)
    fill_ellipse(img, 14, 36, 2.8, 2.0, st[1])
    fill_ellipse(img, 14, 35.7, 1.9, 1.3, st[4])
    px(img, 14, 36, wd[2])

    # Mast partner block on deck (x=36..43, y=38..43)
    for y in range(38, 43):
        for x in range(36, 43):
            if x in (36, 42) or y in (38, 42):
                px(img, x, y, dw[0])
            elif y == 39:
                px(img, x, y, cd[4])
            else:
                px(img, x, y, wd[2])

    # Lower mast trunk below sail boom (x=38..41, y=30..41)
    for y in range(2, 41):
        px(img, 38, y, dw[0])
        px(img, 39, y, cd[5] if y < 20 else cd[4])
        px(img, 40, y, wd[4])
        px(img, 41, y, dw[1])

    # Ribbed Bamboo-Slat Joseon Sail (한선 활대 돗, x=23..56, y=6..33)
    # Billowing forward-left in 3/4 view with 7 bamboo battens
    batten_ys = [7, 11, 15, 19, 23, 27, 31]
    for y in range(7, 33):
        v = (y - 7) / 25.0
        # Billow curve pushes left edge out in middle
        billow = int(round(3.8 * math.sin(v * math.pi)))
        # Slight perspective slant from top yard to boom
        slant = int(round((1.0 - v) * 2.0))
        x_left = 25 - billow + slant
        x_right = 54 - billow // 2 + slant // 2

        is_batten = y in batten_ys
        for x in range(x_left - (1 if is_batten else 0), x_right + (2 if is_batten else 1)):
            u = (x - x_left) / max(1, (x_right - x_left))
            # Slight downward arch in middle of sail
            dy_arch = int(round(-1.5 * math.sin(max(0.0, min(1.0, u)) * math.pi)))
            yy = y + dy_arch

            if is_batten:
                if x <= x_left or x >= x_right + 1:
                    px(img, x, yy, dw[1])
                else:
                    px(img, x, yy, st[5] if u < 0.55 else st[3])
                    px(img, x, yy + 1, wd[2] if u > 0.5 else st[1])
            else:
                if x == x_left or x == x_right:
                    px(img, x, yy, cr[0] if x == x_right else st[1])
                else:
                    # Cloth panel shading (sunlit upper-left belly, warm mid, shaded right lee)
                    panel_seam = (int(x - x_left) % 7 == 0)
                    if panel_seam:
                        c = cr[2] if u < 0.6 else cr[1]
                    elif u < 0.32 and v < 0.65:
                        c = cr[6] if (x + y) % 3 != 0 else cr[5]
                    elif u < 0.62:
                        c = cr[5] if v < 0.45 else cr[4]
                    elif u < 0.84:
                        c = cr[3]
                    else:
                        c = cr[2] if v < 0.5 else st[2]
                    px(img, x, yy, c)

    # Top heavy yardarm (상활) & bottom boom (하활) reinforcement
    bline(img, 26, 6, 56, 6, dw[1])
    bline(img, 26, 7, 56, 7, cd[5])
    bline(img, 25, 32, 54, 32, wd[2])
    bline(img, 25, 31, 54, 31, cd[4])

    # Rigging: forestay to bow & multiple sheet lines (아디줄) from battens to stern
    bline(img, 38, 4, 8, 30, st[2])
    for by in (11, 19, 27, 31):
        bline(img, 54, by, 66, 33, st[2] if by < 25 else wd[3])

    # Masthead cap & fluttering red/cream Joseon wind pennant (풍기, x=39..52, y=1..5)
    hline(img, 38, 41, 1, dw[0])
    hline(img, 38, 41, 2, cd[5])
    for dx in range(0, 11):
        py = 2 + (1 if dx in (3, 4, 8, 9) else 0)
        px(img, 42 + dx, py, rd[4] if dx < 6 else rd[3])
        if dx < 8:
            px(img, 42 + dx, py + 1, cr[5] if dx in (2, 3) else rd[2])
        px(img, 42 + dx, py - 1, rd[1] if dx < 4 else TRANSPARENT)

    return img


# ---------------------------------------------------------------------------
# 2. js-ogv2-port-pier.png (4x3 = 64x48px) — 목조 나루터 부두·말뚝
# ---------------------------------------------------------------------------
def gen_pier() -> Image.Image:
    img = new_canvas(64, 48)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["straw"]
    cr = PAL["cream"]
    sl = PAL["steel"]
    ms = PAL["moss"]
    sn = PAL["stone"]
    fw = PAL["floorwood"]

    # Grounded under-pier & piling contact shadow
    for x in range(6, 61):
        for y in range(36, 46):
            if y == 45 and (x + y) % 2 == 1:
                continue
            if x in (6, 60) and y > 43:
                continue
            c = PAL["kuro"][0] if 38 <= y <= 43 and 9 <= x <= 57 else PAL["kuro"][1]
            if y >= 44 or x >= 58:
                c = PAL["pavement"][0]
            px(img, x, y, c)

    # Helper to draw cylindrical 3/4 timber piling / mooring bollard
    def draw_piling(x0: int, y_top: int, y_bot: int, rope_y: int | None = None, wet_base: bool = False) -> None:
        w = 7
        # Shaft
        for y in range(y_top + 2, y_bot + 1):
            for dx in range(w):
                x = x0 + dx
                if dx in (0, w - 1) or y == y_bot:
                    c = dw[0]
                elif wet_base and y >= y_bot - 5:
                    # Damp tidal zone with moss & barnacles
                    if y >= y_bot - 2:
                        c = dw[1]
                    elif (x + y) % 3 == 0:
                        c = ms[2] if dx < 4 else ms[1]
                    elif hhash(x, y, 41) % 7 == 0:
                        c = sn[4]
                    else:
                        c = dw[2] if dx < 4 else dw[1]
                else:
                    # Sunlit cylindrical wood shading
                    if dx == 1:
                        c = cd[4] if hhash(x, y, 13) % 4 != 0 else wd[4]
                    elif dx == 2:
                        c = wd[5] if y < y_top + 8 else wd[4]
                    elif dx == 3:
                        c = wd[3]
                    elif dx == 4:
                        c = wd[2]
                    else:
                        c = dw[2]
                    # Vertical bark/check crack
                    if dx == 3 and (y % 5 == 0):
                        c = dw[2]
                px(img, x, y, c)

        # Rounded 3/4 end-grain top cap (3px tall oval)
        hline(img, x0 + 1, x0 + w - 2, y_top, dw[0])
        hline(img, x0, x0 + w - 1, y_top + 1, dw[0])
        hline(img, x0 + 1, x0 + w - 2, y_top + 1, cd[5])
        px(img, x0 + 2, y_top + 1, cd[6])
        hline(img, x0, x0 + w - 1, y_top + 2, dw[1])
        hline(img, x0 + 1, x0 + w - 2, y_top + 2, cd[4])
        px(img, x0 + 3, y_top + 2, wd[3])  # Pith heartwood dot

        # Optional mooring rope wrapped tightly around bollard
        if rope_y is not None:
            for ry in range(rope_y, rope_y + 3):
                px(img, x0 - 1, ry, st[0])
                px(img, x0 + w, ry, st[0])
                for dx in range(w):
                    shade = 5 if dx in (1, 2) else (4 if dx == 3 else (3 if dx == 4 else 1))
                    if (dx + ry) % 2 == 0 and shade > 2:
                        shade -= 1
                    px(img, x0 + dx, ry, st[shade])

    # Rear mooring bollards peeking behind top edge of deck (y=2..12)
    draw_piling(6, 2, 12, rope_y=None, wet_base=False)
    draw_piling(28, 2, 12, rope_y=6, wet_base=False)
    draw_piling(51, 2, 12, rope_y=7, wet_base=False)

    # Under-deck cross-bracing & support beams (y=28..38)
    # Diagonal X timber braces under front apron
    for bx0, bx1 in ((12, 27), (35, 50)):
        bline(img, bx0, 30, bx1, 38, dw[2])
        bline(img, bx0, 31, bx1, 39, dw[1])
        bline(img, bx1, 30, bx0, 38, dw[2])
        bline(img, bx1, 31, bx0, 39, dw[0])

    # Wide 3/4 Weathered Timber Plank Deck (x=4..59, y=7..28 -> 22px top plane!)
    # 14 transverse planks across x=4..59 (4px wide each)
    for p_idx in range(14):
        px0 = 4 + p_idx * 4
        px1 = px0 + 3
        # Slight weathered stagger at top & bottom ends of planks
        y_start = 7 + (1 if p_idx in (2, 6, 11) else 0)
        y_end = 28 - (1 if p_idx in (4, 9) else 0)
        plank_tone = (p_idx * 3 + 1) % 3  # 0: warm cedar, 1: aged wood, 2: driftwood grey-brown

        for y in range(y_start, y_end + 1):
            for x in range(px0, px1 + 1):
                if y == y_start:
                    c = dw[0]
                elif y == y_start + 1:
                    c = cd[5] if plank_tone == 0 else (wd[5] if plank_tone == 1 else sn[5])
                elif x == px1:
                    # 1px gap/seam between planks
                    c = dw[1] if y % 6 != 0 else dw[0]
                elif x == 4:
                    c = dw[0]
                else:
                    grain = hhash(x, y // 3, p_idx + 5) % 6
                    if plank_tone == 0:
                        c = cd[4] if grain < 3 else (cd[3] if grain < 5 else wd[4])
                    elif plank_tone == 1:
                        c = wd[5] if grain < 2 else (wd[4] if grain < 5 else wd[3])
                    else:
                        c = cd[3] if grain < 2 else (sn[4] if grain < 4 else wd[4])
                    if x == px0 and c != dw[0]:
                        # Subtle sunlit left edge on each plank
                        c = cd[5] if plank_tone != 2 else sn[5]
                px(img, x, y, c)

        # Iron spike nails near top & bottom stringer lines
        for ny in (10, 25):
            px(img, px0 + 1, ny, sl[1])
            px(img, px0 + 2, ny, sl[2])

    # Right outer edge contour of deck
    vline(img, 59, 8, 28, dw[0])

    # Front Horizontal Timber Stringer Beam / Apron (x=4..59, y=28..33)
    hline(img, 4, 59, 28, cd[4])
    hline(img, 4, 59, 29, wd[4])
    hline(img, 4, 59, 30, wd[3])
    hline(img, 4, 59, 31, wd[2])
    hline(img, 4, 59, 32, dw[2])
    hline(img, 4, 59, 33, dw[0])
    vline(img, 4, 28, 33, dw[0])
    vline(img, 59, 28, 33, dw[0])
    # Tenon pegs along apron beam
    for tx in range(9, 57, 8):
        px(img, tx, 30, cd[5])
        px(img, tx + 1, 30, dw[1])

    # Front Heavy Pilings & Mooring Bollards (rising above front deck & descending into water/ground)
    draw_piling(5, 19, 44, rope_y=23, wet_base=True)
    draw_piling(28, 20, 45, rope_y=None, wet_base=True)
    draw_piling(51, 19, 44, rope_y=24, wet_base=True)

    # Hanging mooring rope swag between left & center front pilings
    for x in range(12, 28):
        u = (x - 12) / 16.0
        ry = 25 + int(round(4.2 * math.sin(u * math.pi)))
        px(img, x, ry, st[4] if x % 2 == 0 else st[3])
        px(img, x, ry + 1, st[1])

    # Deck Props:
    # 1) Spiral harbor rope coil on right deck (x=38..49, y=13..22)
    fill_ellipse(img, 43.5, 18.0, 5.2, 3.6, st[0])
    for r_ring, col_top, col_sh in ((4.3, st[4], st[2]), (3.0, cr[4], st[3]), (1.7, st[5], st[2])):
        for a_deg in range(0, 360, 12):
            rad = math.radians(a_deg)
            rx = int(round(43.5 + r_ring * math.cos(rad)))
            ry = int(round(17.6 + (r_ring * 0.68) * math.sin(rad)))
            px(img, rx, ry, col_top if math.sin(rad) < 0.2 else col_sh)
    px(img, 43, 17, dw[2])
    px(img, 44, 17, dw[2])
    # Trailing rope tail from bollard to coil
    bline(img, 51, 9, 46, 15, st[3])
    bline(img, 52, 9, 47, 15, st[1])

    # 2) Wooden fisherman bucket & gangplank board on left deck (x=14..24, y=12..21)
    # Short spare gangplank
    for y in range(12, 16):
        for x in range(14, 26):
            if x in (14, 25) or y in (12, 15):
                px(img, x, y, dw[1])
            else:
                px(img, x, y, cd[5] if y == 13 else cd[4])
    # Small stave bucket (x=15..21, y=16..23)
    for y in range(17, 23):
        for x in range(15, 22):
            if x in (15, 21) or y == 22:
                px(img, x, y, dw[1])
            elif y == 19:
                px(img, x, y, sl[2] if x < 19 else sl[1])
            else:
                px(img, x, y, fw[4] if x in (16, 17) else fw[2])
    hline(img, 16, 20, 16, dw[1])
    hline(img, 16, 20, 17, PAL["glass"][3])  # Seawater inside bucket

    return img


# ---------------------------------------------------------------------------
# 3. js-ogv2-port-fish-rack.png (3x2 = 48x32px) — 어촌 생선 덕장·건조대
# ---------------------------------------------------------------------------
def gen_fish_rack() -> Image.Image:
    img = new_canvas(48, 32)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["straw"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cw = PAL["coolwhite"]
    tl = PAL["tile"]
    wh = PAL["white"]

    # Grounded contact shadow under A-frames and salt baskets
    contact_shadow_ellipse(img, 25, 28, 20, 3.2)

    # Rear legs of A-frame (darker wood for 3/4 depth)
    # Left rear leg: apex (9,4) -> base (13,26)
    bline(img, 9, 4, 13, 26, dw[2])
    bline(img, 10, 4, 14, 26, dw[1])
    # Right rear leg: apex (38,4) -> base (43,26)
    bline(img, 38, 4, 43, 26, dw[2])
    bline(img, 39, 4, 44, 26, dw[1])

    # Rear/Upper horizontal drying crossbar (x=4..43, y=5..7)
    hline(img, 4, 43, 5, cd[5])
    hline(img, 4, 43, 6, wd[4])
    hline(img, 4, 43, 7, dw[1])
    px(img, 3, 6, dw[0])
    px(img, 44, 6, dw[0])

    # Helper to draw one hanging dried fish (황태/명태 or 고등어)
    def draw_hanging_fish(fx: int, fy: int, kind: str = "pollock") -> None:
        # Straw tie loop over pole
        px(img, fx, fy - 1, st[4])
        px(img, fx, fy, st[2])
        if kind == "pollock":
            body_hi, body_mid, body_sh, outline = cr[5], yl[3], og[2], dw[1]
            tail_c = st[3]
        else:
            body_hi, body_mid, body_sh, outline = cw[5], tl[4], tl[2], PAL["kuro"][1]
            tail_c = cw[3]

        # Head & body (7px tall, 3px wide tapering to 1px wrist + 2px forked tail)
        # y+1..y+2: head
        px(img, fx - 1, fy + 1, outline)
        px(img, fx, fy + 1, body_hi)
        px(img, fx + 1, fy + 1, outline)
        px(img, fx - 1, fy + 2, body_hi)
        px(img, fx, fy + 2, dw[0])  # Tiny dark eye
        px(img, fx + 1, fy + 2, body_sh)
        # y+3..y+5: plump split-dried torso
        for dy in (3, 4, 5):
            px(img, fx - 1, fy + dy, body_hi if dy < 5 else body_mid)
            px(img, fx, fy + dy, body_mid)
            px(img, fx + 1, fy + dy, body_sh)
            if dy == 3 and kind == "pollock":
                px(img, fx, fy + dy, PAL["brick"][3])  # Reddish gill/belly cut
        # y+6: narrow peduncle
        px(img, fx, fy + 6, body_mid)
        px(img, fx + 1, fy + 6, outline)
        # y+7..y+8: V-forked tail fin
        px(img, fx - 1, fy + 7, tail_c)
        px(img, fx + 1, fy + 7, body_sh)

    # Upper-rear row of 7 hanging dried pollock (x=11..35)
    for idx, fx in enumerate(range(11, 37, 4)):
        draw_hanging_fish(fx, 7, "pollock" if idx % 3 != 2 else "mackerel")

    # Salt Baskets underneath rack (drawn before lower-front fish tips for clean layering)
    def draw_salt_basket(cx: int, cy: int, rx: int) -> None:
        # Mound of coarse white sea salt crystals on top (3/4 visible top!)
        for y in range(cy - 4, cy + 1):
            half = rx - abs(y - (cy - 1)) // 2
            for x in range(cx - half + 1, cx + half):
                if y == cy - 4 and abs(x - cx) > rx - 3:
                    continue
                if x < cx:
                    c = wh[6] if (x + y) % 2 == 0 else wh[5]
                elif x == cx:
                    c = cw[5]
                else:
                    c = cw[4] if y < cy - 1 else cw[3]
                px(img, x, y, c)
        # Woven bamboo basket rim & body (cy..cy+5)
        for y in range(cy, cy + 6):
            shrink = (y - cy) // 3
            x0, x1 = cx - rx + shrink, cx + rx - shrink
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y == cy + 5:
                    c = dw[1]
                elif y == cy:
                    # Braided rim
                    c = st[4] if x % 2 == 0 else wd[4]
                else:
                    weave = (x + y) % 2 == 0
                    if x < cx:
                        c = st[3] if weave else cd[3]
                    else:
                        c = st[1] if weave else wd[2]
                px(img, x, y, c)

    draw_salt_basket(17, 23, 5)
    draw_salt_basket(30, 24, 5)
    # Wooden salt scoop resting in left basket
    px(img, 14, 19, cd[5])
    px(img, 15, 20, cd[4])
    px(img, 13, 18, wd[3])

    # Stepped Lower-Front Horizontal Drying Pole (x=4..42, y=13..15 -> 3/4 forward step!)
    hline(img, 4, 42, 13, cd[5])
    hline(img, 4, 42, 14, wd[4])
    hline(img, 4, 42, 15, dw[1])

    # Lower-front row of 6 dried fish hanging at y=15..23
    for idx, fx in enumerate(range(12, 36, 4)):
        draw_hanging_fish(fx, 15, "mackerel" if idx in (1, 4) else "pollock")

    # Front A-frame legs & diagonal side cross-braces (drawn in front for crisp 3/4 structure)
    # Left front leg: apex (9,3) -> front base (4,28)
    bline(img, 8, 3, 3, 28, dw[0])
    bline(img, 9, 3, 4, 28, cd[4])
    bline(img, 10, 3, 5, 28, wd[3])
    # Right front leg: apex (38,3) -> front base (34,28)
    bline(img, 37, 3, 33, 28, dw[0])
    bline(img, 38, 3, 34, 28, cd[4])
    bline(img, 39, 3, 35, 28, wd[2])
    # Short side tie-bars connecting front & rear A-frame legs in 3/4
    bline(img, 6, 17, 11, 15, wd[3])
    bline(img, 35, 17, 41, 15, wd[2])

    # Straw rope lashings at A-frame apexes & pole joints
    for lx, ly in ((8, 5), (38, 5), (6, 14), (36, 14)):
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) <= 1:
                    px(img, lx + dx, ly + dy, st[4] if dx <= 0 and dy <= 0 else st[2])

    return img


# ---------------------------------------------------------------------------
# 4. js-ogv2-port-net-stand.png (3x2 = 48x32px) — 어망 건조대 & 밧줄 바구니
# ---------------------------------------------------------------------------
def gen_net_stand() -> Image.Image:
    img = new_canvas(48, 32)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["straw"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    ti = PAL["tile"]
    sl = PAL["steel"]
    og = PAL["orange"]
    rd = PAL["red"]
    bl = PAL["blue"]

    # Grounded contact shadow
    contact_shadow_ellipse(img, 24, 28, 20, 3.2)

    # Rear crossbar & rear trestle legs (x=7..38, y=4..5)
    bline(img, 9, 4, 11, 26, dw[2])
    bline(img, 10, 4, 12, 26, dw[1])
    bline(img, 35, 4, 38, 26, dw[2])
    bline(img, 36, 4, 39, 26, dw[1])
    hline(img, 7, 39, 3, cd[4])
    hline(img, 7, 39, 4, wd[3])
    hline(img, 7, 39, 5, dw[1])

    # Draped Woven Fishing Net (x=8..36)
    # 3/4 Top saddle over rear-to-front bars (y=4..9), then catenary front swags (y=9..24)
    for x in range(9, 36):
        # Two catenary swags meeting at a gathered knot at x=22
        if x <= 22:
            u = (x - 9) / 13.0
            y_hem = int(round(19 + 5.0 * math.sin(u * math.pi)))
        else:
            u = (x - 22) / 13.0
            y_hem = int(round(18 + 4.5 * math.sin(u * math.pi)))

        for y in range(4, y_hem + 1):
            # Top 3/4 saddle surface of net (y=4..9): denser sunlit folded mesh
            if y <= 9:
                is_strand = ((x + y) % 2 == 0) or (y in (4, 8))
                if is_strand:
                    c = ti[4] if x < 24 and y <= 6 else tl[3]
                else:
                    c = tl[2] if y <= 6 else tl[1]
                px(img, x, y, c)
            else:
                # Hanging front mesh: open diamond lattice with genuine transparent diamond holes near bottom!
                d1 = (x + y) % 3 == 0
                d2 = (x - y) % 3 == 0
                fold = x in (15, 22, 29)  # Vertical gathered net folds
                if y == y_hem:
                    px(img, x, y, tl[0])
                elif fold:
                    px(img, x, y, ti[3] if y < 16 else tl[2])
                elif d1 and d2:
                    # Mesh knot
                    px(img, x, y, ti[4] if y < 17 else tl[3])
                elif d1 or d2:
                    px(img, x, y, tl[2] if y < 18 else tl[1])
                else:
                    # Upper inner backing of rear net layer vs lower open peek-through
                    if y < 15 and ((x + y) % 2 == 0):
                        px(img, x, y, PAL["kuro"][1])

        # Lead/iron sinker weights along bottom hem every 3px
        if (x - 9) % 3 == 0:
            px(img, x, y_hem, sl[3])
            px(img, x, y_hem + 1, sl[1])

    # Front horizontal crossbar supporting front fold of net (x=5..39, y=8..9)
    hline(img, 5, 8, 8, cd[5])
    hline(img, 5, 8, 9, wd[3])
    hline(img, 36, 39, 8, cd[4])
    hline(img, 36, 39, 9, wd[2])
    # Headline rope & carved wooden/orange floats strung across top (x=9..35, y=3..8)
    for x in range(9, 36):
        ry = 7 + (1 if 13 <= x <= 19 or 25 <= x <= 31 else 0)
        px(img, x, ry, st[4])
        if (x - 10) % 5 == 0:
            # Oval float (부표)
            is_orange = ((x - 10) // 5) % 2 == 1
            fc_hi = og[4] if is_orange else cd[5]
            fc_sh = og[2] if is_orange else wd[4]
            px(img, x, ry - 1, fc_hi)
            px(img, x + 1, ry - 1, fc_sh)
            px(img, x, ry, fc_hi)
            px(img, x + 1, ry, dw[1])

    # Front Y-post timber uprights (left x=6..8, right x=36..38)
    for post_x in (6, 36):
        for y in range(5, 28):
            px(img, post_x, y, dw[0])
            px(img, post_x + 1, y, cd[4] if post_x == 6 else wd[4])
            px(img, post_x + 2, y, wd[3] if post_x == 6 else dw[2])
            px(img, post_x + 3, y, dw[0])
        # Y-fork arms at top
        px(img, post_x - 1, 4, cd[4])
        px(img, post_x, 5, cd[5])
        px(img, post_x + 3, 4, wd[3])
        # Angled foot brace
        bline(img, post_x + 1, 21, post_x - 2, 27, wd[3])
        bline(img, post_x + 2, 22, post_x - 1, 27, dw[1])

    # Foreground Right: Large 3/4 Woven Rope Basket (x=31..45, y=17..29)
    # Coiled golden-cream hemp rope mound on top (y=17..22)
    fill_ellipse(img, 38.0, 20.5, 6.2, 3.2, st[1])
    for ring_r, c_hi, c_lo in ((5.0, st[4], st[2]), (3.5, cr[5], st[3]), (1.8, cr[6], st[4])):
        for deg in range(0, 360, 15):
            rad = math.radians(deg)
            rx = int(round(38.0 + ring_r * math.cos(rad)))
            ry = int(round(20.2 + ring_r * 0.52 * math.sin(rad)))
            px(img, rx, ry, c_hi if math.sin(rad) <= 0.1 else c_lo)
    # Basket body (y=22..29)
    for y in range(22, 30):
        shrink = (y - 22) // 3
        x0, x1 = 32 + shrink, 44 - shrink
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29:
                c = dw[0]
            elif y == 22:
                c = st[4] if x % 2 == 0 else wd[3]
            else:
                w_bit = (x + y) % 2 == 0
                c = (st[3] if w_bit else cd[3]) if x < 38 else (st[1] if w_bit else wd[2])
            px(img, x, y, c)
    # Rope end hanging over front rim of basket
    bline(img, 36, 21, 35, 26, cr[4])
    px(img, 36, 26, st[2])

    # Foreground Left: Buoy & Net-Shuttle Basket (x=2..14, y=20..29)
    # Painted red & blue harbor buoys inside top of basket
    fill_ellipse(img, 6.5, 21.0, 2.2, 1.8, rd[3])
    px(img, 6, 20, rd[5])
    fill_ellipse(img, 10.2, 21.2, 2.2, 1.8, bl[3])
    px(img, 10, 20, bl[5])
    # Wooden net-mending shuttle sticking up
    bline(img, 8, 17, 9, 21, cd[5])
    for y in range(22, 30):
        shrink = (y - 22) // 3
        x0, x1 = 3 + shrink, 13 - shrink
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29:
                c = dw[0]
            elif y == 22:
                c = cd[4] if x % 2 == 0 else wd[3]
            else:
                w_bit = (x + y) % 2 == 0
                c = (PAL["floorwood"][4] if w_bit else wd[4]) if x < 8 else (wd[3] if w_bit else dw[2])
            px(img, x, y, c)

    return img


# ---------------------------------------------------------------------------
# 5. js-ogv2-port-fish-stall.png (3x3 = 48x48px) — 포구 어물전 생선 좌판
# ---------------------------------------------------------------------------
def gen_fish_stall() -> Image.Image:
    img = new_canvas(48, 48)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["straw"]
    cr = PAL["cream"]
    nv = PAL["navy"]
    sl = PAL["steel"]
    cw = PAL["coolwhite"]
    ti = PAL["tile"]
    rd = PAL["red"]
    pk = PAL["pink"]
    ak = PAL["aka"]
    gl = PAL["glass"]
    sn = PAL["stone"]
    wh = PAL["white"]
    fl = PAL["foliage"]

    # Grounded bottom-right contact shadow
    contact_shadow_ellipse(img, 25, 43, 20, 3.8)

    # Rear corner posts & back crossbar in deep shadow (y=15..41)
    vline(img, 9, 15, 39, dw[1])
    vline(img, 10, 15, 39, dw[2])
    vline(img, 36, 15, 39, dw[1])
    vline(img, 37, 15, 39, dw[2])

    # Under-counter storage shelf, earthenware salt jar & clam basket (y=35..43)
    hline(img, 7, 39, 39, wd[2])
    hline(img, 7, 39, 40, dw[1])
    # Onggi jar under left counter
    fill_ellipse(img, 14, 39, 3.0, 3.2, PAL["cha"][2])
    fill_ellipse(img, 13.6, 38.5, 2.0, 2.2, PAL["cha"][4])
    px(img, 13, 37, cr[4])
    # Spare basket under right counter
    for y in range(37, 42):
        for x in range(28, 36):
            px(img, x, y, dw[1] if x in (28, 35) or y == 41 else (st[2] if (x + y) % 2 == 0 else wd[2]))

    # 3/4 Tilted Wooden Market Counter Table (x=5..41, y=26..37)
    for y in range(26, 36):
        indent = max(0, (31 - y) // 2)
        x0, x1 = 5 + indent, 41 - indent
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 26:
                px(img, x, y, dw[0])
            elif y >= 34:
                # Front apron board of table
                px(img, x, y, wd[3] if y == 34 else dw[2])
            else:
                # Planked table surface
                px(img, x, y, cd[4] if (x // 5) % 2 == 0 else wd[4])
    hline(img, 5, 41, 36, dw[0])

    # Front timber table legs (left x=6..8, right x=38..40, y=35..44)
    for lx in (6, 38):
        for y in range(35, 45):
            px(img, lx, y, dw[0])
            px(img, lx + 1, y, cd[4] if lx == 6 else wd[4])
            px(img, lx + 2, y, dw[1])

    # --- Brimming Seafood Tubs & Trays on the 3/4 Counter (y=24..35) ---
    # 1) Left Cedar Water Tub with Silver Hairtail/Mackerel & Kelp (x=6..18, y=24..34)
    fill_ellipse(img, 12.0, 31.2, 6.0, 3.0, dw[0])
    for y in range(28, 34):
        for x in range(7, 18):
            if x in (7, 17) or y == 33:
                px(img, x, y, dw[1])
            elif y == 31:
                px(img, x, y, sl[2] if x < 14 else sl[1])  # Iron hoop
            else:
                px(img, x, y, cd[4] if x < 12 else wd[3])
    # Rim & dark kelp/seawater top
    fill_ellipse(img, 12.0, 27.8, 5.8, 2.8, cd[5])
    fill_ellipse(img, 12.0, 27.8, 4.7, 2.0, fl[1])
    # Glistening diagonal silver fish (갈치·고등어) brimming over rim!
    for off, fy in ((-2, 27), (0, 26), (2, 27)):
        bline(img, 9 + off, fy + 2, 13 + off, fy - 1, cw[5])
        bline(img, 10 + off, fy + 2, 14 + off, fy - 1, ti[4])
        px(img, 12 + off, fy, wh[6])  # Bright wet scale glint
        px(img, 9 + off, fy + 2, ti[2])
    px(img, 8, 28, fl[3])
    px(img, 15, 28, fl[2])

    # 2) Center Woven Bamboo Tray with Red Snapper & Octopus (x=18..29, y=25..34)
    for y in range(25, 34):
        for x in range(18, 30):
            if x in (18, 29) or y in (25, 33):
                px(img, x, y, st[1] if y < 33 else dw[1])
            else:
                px(img, x, y, st[4] if (x + y) % 2 == 0 else st[3])
    # Two plump red sea bream (도미, y=26..29)
    for sy in (26, 29):
        hline(img, 20, 25, sy, rd[4])
        hline(img, 20, 25, sy + 1, pk[4])
        px(img, 21, sy, rd[5])
        px(img, 20, sy + 1, wh[6])  # Eye/belly
        px(img, 26, sy, rd[3])
        px(img, 27, sy + 1, rd[2])  # Tail
    # Coiled reddish octopus at front-right of tray (x=24..28, y=30..32)
    fill_ellipse(img, 26, 31, 2.2, 1.5, ak[3])
    px(img, 26, 30, ak[5])
    px(img, 24, 32, ak[4])
    px(img, 28, 32, ak[2])

    # 3) Right Wooden Seawater Tub with Clams, Abalone & Mussels (x=30..41, y=25..34)
    for y in range(29, 35):
        for x in range(30, 41):
            if x in (30, 40) or y == 34:
                px(img, x, y, dw[1])
            elif y == 32:
                px(img, x, y, sl[2] if x < 36 else sl[1])
            else:
                px(img, x, y, cd[4] if x < 35 else wd[3])
    fill_ellipse(img, 35.0, 28.2, 5.5, 2.6, cd[5])
    fill_ellipse(img, 35.0, 28.2, 4.4, 1.8, gl[3])
    # Clams & dark mussels heaped inside seawater
    for cx_c, cy_c, cc in (
        (33, 27, sn[5]), (35, 27, cr[5]), (37, 28, sn[4]),
        (32, 28, PAL["ibushi"][2]), (34, 29, sn[6]), (36, 29, PAL["ibushi"][1]), (38, 27, cr[4])
    ):
        px(img, cx_c, cy_c, cc)
        px(img, cx_c + 1, cy_c, sn[2] if cc != PAL["ibushi"][1] else gl[5])

    # Front Awning Corner Posts (drawn up from counter to awning eaves, y=16..28)
    for px_post in (5, 40):
        for y in range(16, 28):
            px(img, px_post, y, dw[0])
            px(img, px_post + 1, y, cd[4] if px_post == 5 else wd[3])
            px(img, px_post + 2, y, dw[1])

    # Hanging Dried Squid String under left eave (x=9..19, y=18..23)
    hline(img, 8, 20, 18, st[3])
    for sx in (10, 14, 18):
        px(img, sx, 19, ak[5])
        px(img, sx - 1, 20, ak[4])
        px(img, sx, 20, cr[4])
        px(img, sx + 1, 20, ak[3])
        px(img, sx, 21, ak[3])
        px(img, sx - 1, 22, ak[2])
        px(img, sx + 1, 22, ak[2])

    # Hanging Wooden Signboard on right post (어물전 명패, x=38..46, y=17..29)
    hline(img, 41, 45, 18, dw[1])  # Bracket arm
    for y in range(19, 30):
        for x in range(39, 47):
            if x in (39, 46) or y in (19, 29):
                px(img, x, y, dw[0] if x == 46 or y == 29 else dw[2])
            elif x == 40 or y == 20:
                px(img, x, y, cd[5])
            else:
                px(img, x, y, cd[4] if y < 26 else cd[3])
    # Crisp vertical fish glyph + red market seal on signboard
    vline(img, 43, 21, 26, PAL["ink"][0])
    hline(img, 42, 44, 22, PAL["ink"][0])
    hline(img, 42, 44, 24, PAL["ink"][0])
    px(img, 42, 26, PAL["ink"][0])
    px(img, 44, 26, PAL["ink"][0])
    # Red chop seal at bottom of sign
    px(img, 42, 27, rd[3])
    px(img, 43, 27, rd[4])

    # --- 3/4 Sloped Thatch & Indigo-Trimmed Hemp Awning Roof (x=3..44, y=2..18, 38% top plane!) ---
    # Ridge pole at top (x=6..41, y=2..4)
    hline(img, 6, 41, 2, dw[0])
    hline(img, 6, 41, 3, cd[5])
    hline(img, 6, 41, 4, wd[3])
    px(img, 5, 3, dw[0])
    px(img, 42, 3, dw[0])

    # Pitched 3/4 thatch slope (y=4..16) widening from x=6..41 at ridge to x=3..44 at front eaves
    for y in range(4, 17):
        spread = (y - 4) // 4
        x0, x1 = 5 - spread, 42 + spread
        course = (y - 4) // 4  # Layered straw thatch courses!
        is_course_lip = ((y - 4) % 4 == 3)

        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c = st[0]
            # Oiled hemp & indigo-bordered sun-cloth patch draped over left-center slope (x=9..21, y=5..14)
            elif 9 <= x <= 21 and 5 <= y <= 14:
                if x in (9, 21) or y in (5, 14):
                    c = nv[2] if y < 12 else nv[1]
                elif x in (10, 20) or y == 13:
                    c = nv[4] if x < 17 and y < 11 else nv[3]
                else:
                    c = cr[5] if (x + y) % 3 != 0 and x < 17 else cr[4]
            else:
                # Textured vertical straw reed bundles
                reed = hhash(x, course, 61) % 5
                if is_course_lip:
                    c = st[1] if (x % 2 == 0) else st[2]
                elif y <= 7:
                    c = st[5] if reed < 2 else (st[4] if reed < 4 else st[3])
                elif y <= 12:
                    c = st[4] if reed < 2 else (st[3] if reed < 4 else st[2])
                else:
                    c = st[3] if reed < 2 else (st[2] if reed < 4 else st[1])
                if x > 35 and c in (st[4], st[5]):
                    c = st[3]
            px(img, x, y, c)

    # Ragged scalloped thatch eave fringe & bamboo rafter ends (y=16..18)
    for x in range(3, 45):
        fringe = (x * 5) % 3
        px(img, x, 16, st[3] if x % 2 == 0 else st[1])
        px(img, x, 17, st[0] if fringe == 0 else (cd[4] if x in (7, 15, 24, 32, 40) else st[2]))
        if fringe == 1:
            px(img, x, 18, st[0])

    return img


# ---------------------------------------------------------------------------
# 6. js-ogv2-port-beacon-tower.png (3x4 = 48x64px) — 해안 석조 봉수대·화톳불
# ---------------------------------------------------------------------------
def gen_beacon_tower() -> Image.Image:
    img = new_canvas(48, 64)
    kr = PAL["kuro"]
    sn = PAL["stone"]
    pv = PAL["pavement"]
    ib = PAL["ibushi"]
    cc = PAL["concrete"]
    ms = PAL["moss"]
    sl = PAL["steel"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    rd = PAL["red"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    # Broad grounded 2-step contact shadow under tower plinth, stairs & firewood
    contact_shadow_ellipse(img, 25, 58, 20, 4.8)
    contact_shadow_ellipse(img, 20, 60, 9, 2.5)

    # --- Tiered Battered Masonry Stone Chimney Base (y=24..58) ---
    #Joseon coastal Yeondae/Bongsudae: battered trapezoid with projecting mid string-course (y=40..41)
    for y in range(25, 59):
        # Taper from half-width 13 at y=25 down to 18 at y=58
        t = (y - 25) / 33.0
        hw = int(round(13.0 + 5.0 * t))
        if y in (40, 41):
            hw += 1  # Projecting stone cornice band
        if y >= 55:
            hw += 1  # Heavy stone plinth footing
        x0, x1 = 24 - hw, 24 + hw

        course = (y - 25) // 4
        is_mortar_h = ((y - 25) % 4 == 0) and y not in (25, 40, 41, 55)
        stagger = (course % 2) * 4

        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, (x1 - x0))
            is_mortar_v = ((x + stagger) % 8 == 0) and (x0 + 1 < x < x1 - 1)

            if x in (x0, x1) or y == 58:
                c = kr[0] if x == x1 or y == 58 else sn[0]
            elif y == 40:
                # Sunlit mid-tier stone ledge top
                c = sn[6] if u < 0.45 else (sn[5] if u < 0.75 else sn[3])
            elif y == 41:
                c = sn[1] if u > 0.5 else sn[2]
            elif y == 55:
                c = sn[5] if u < 0.5 else sn[3]
            elif is_mortar_h or is_mortar_v:
                c = sn[1] if u < 0.6 else pv[1]
            else:
                block_id = hhash((x + stagger) // 8, course, 79) % 4
                # Top-edge highlight on individual stone blocks (~left/center courses)
                top_bevel = ((y - 25) % 4 == 1) and u < 0.72
                # Sea-moss patches near lower base
                if y >= 49 and hhash(x, y, 91) % 9 == 0 and 0.12 < u < 0.85:
                    c = ms[3] if u < 0.45 else ms[1]
                elif u < 0.30:
                    # Sunlit left masonry face
                    c = sn[6] if top_bevel else (sn[5] if block_id < 2 else cc[4])
                elif u < 0.68:
                    # Front masonry face (with warm firelight glow near top y<31!)
                    if y < 30 and 18 <= x <= 30:
                        c = cr[4] if top_bevel else sn[4]
                    else:
                        c = sn[5] if top_bevel else (sn[4] if block_id != 0 else ib[4])
                else:
                    # Shaded right seaward face
                    c = sn[3] if top_bevel else (pv[2] if block_id < 2 else ib[2])
            px(img, x, y, c)

    # --- 3/4 Upper Stone Platform & Crenellated Parapet Crown (x=10..38, y=17..29) ---
    # Wide 3/4 octagonal/oval stone platform top!
    fill_ellipse(img, 24.0, 23.5, 14.2, 6.2, sn[0])
    fill_ellipse(img, 24.0, 23.3, 13.2, 5.3, pv[3])
    # Paved stone floor of upper platform with warm orange fire-glow in center
    for y in range(19, 28):
        for x in range(12, 37):
            nx = (x - 24.0) / 12.5
            ny = (y - 23.2) / 4.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 < 0.48:
                    c = og[3] if (x + y) % 2 == 0 else rd[2]  # Radiant firelight on stone hearth floor
                elif (x + y * 2) % 6 == 0:
                    c = pv[2]
                else:
                    c = sn[4] if x < 24 else pv[3]
                px(img, x, y, c)

    # Low stone parapet merlons (여장) around platform rim (rear & sides, leaving front stair opening at x=17..24)
    merlon_spans = [(11, 15, 19), (17, 21, 17), (23, 27, 17), (29, 33, 18), (34, 37, 20), (10, 14, 24), (33, 37, 25)]
    for mx0, mx1, my in merlon_spans:
        for y in range(my, my + 3):
            for x in range(mx0, mx1 + 1):
                if x in (mx0, mx1) or y == my:
                    px(img, x, y, sn[0] if x == mx1 else sn[5])
                else:
                    # Inner side catches warm firelight!
                    near_fire = (16 <= x <= 32) and y == my + 2
                    px(img, x, y, cr[4] if near_fire else (sn[4] if x < 25 else pv[3]))
        hline(img, mx0, mx1, my - 1, sn[0])

    # --- Projecting 3/4 Front Stone Steps (x=14..26, y=28..60) ---
    # Ascends from bottom-front (x=14..25, y=59) up to platform entrance (x=17..25, y=28)
    num_steps = 8
    for s in range(num_steps):
        # s=0 is top step (y=28..31), s=7 is bottom step (y=56..59)
        sy = 28 + s * 4
        sx0 = 17 - s // 3
        sx1 = 25 + (1 if s >= 5 else 0)
        # Side stone cheek-walls (소맷돌)
        for wy in range(sy - 1, sy + 4):
            px(img, sx0 - 1, wy, sn[0])
            px(img, sx0, wy, sn[5] if wy == sy - 1 else sn[3])
            px(img, sx1, wy, pv[2] if wy > sy else sn[4])
            px(img, sx1 + 1, wy, kr[0])
        # Horizontal step tread (bright 3/4 top) & vertical riser (darker front)
        hline(img, sx0 + 1, sx1 - 1, sy, sn[6] if s % 2 == 0 else cc[5])
        hline(img, sx0 + 1, sx1 - 1, sy + 1, sn[4])
        hline(img, sx0 + 1, sx1 - 1, sy + 2, sn[2])
        hline(img, sx0 + 1, sx1 - 1, sy + 3, pv[1])
    hline(img, 14, 26, 60, kr[0])

    # Stacked dry firewood bundle beside right base (x=29..41, y=50..59)
    for ly, lx0, lx1 in ((56, 29, 40), (54, 30, 39), (52, 31, 38)):
        for y in range(ly, ly + 3):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y == ly + 2:
                    px(img, x, y, dw[0])
                elif x in (lx0 + 1, lx0 + 2):
                    # Cut pine log end-grain circles on left
                    px(img, x, y, cd[5] if y == ly else cd[4])
                else:
                    px(img, x, y, wd[4] if y == ly else wd[2])
    # Rope tie around firewood stack
    vline(img, 35, 52, 58, PAL["straw"][3])

    # --- Heavy Cast-Iron Fire Brazier / Beacon Cauldron & Blazing Fire (x=16..32, y=10..25) ---
    # Iron cauldron bowl on platform (x=17..31, y=20..26)
    fill_ellipse(img, 24.0, 23.5, 7.2, 3.0, kr[0])
    for y in range(21, 26):
        for x in range(17, 32):
            if abs(x - 24) <= 7 - (y - 21) // 2:
                if x in (17, 31) or y == 25:
                    px(img, x, y, kr[0])
                else:
                    px(img, x, y, sl[2] if x < 23 else kr[2])
    # Glowing bed of white-hot & red-orange coals + crossed charring pine logs (y=18..22)
    bline(img, 18, 22, 29, 19, dw[1])
    bline(img, 19, 19, 30, 22, dw[2])
    ember_pts = [
        (20, 21, rd[3]), (21, 20, og[4]), (22, 21, yl[4]), (23, 20, wh[6]),
        (24, 21, yl[5]), (25, 20, og[5]), (26, 21, rd[4]), (27, 20, og[3]),
        (22, 22, og[3]), (24, 22, rd[4]), (26, 22, og[4]), (19, 21, rd[2]), (28, 21, rd[3])
    ]
    for ex, ey, ec in ember_pts:
        px(img, ex, ey, ec)

    # Sculpted licking beacon flames rising from hearth (x=19..29, y=11..20)
    flame_rows = [
        (20, 19, 29, [rd[2], rd[3], og[4], yl[4], wh[6], yl[5], wh[6], yl[4], og[4], rd[3], rd[2]]),
        (19, 19, 28, [rd[3], og[3], og[5], yl[5], wh[6], wh[6], yl[5], og[4], rd[3], rd[2]]),
        (18, 20, 28, [rd[3], og[4], yl[4], yl[5], wh[6], yl[5], og[5], og[3], rd[2]]),
        (17, 20, 27, [og[3], og[4], yl[5], wh[6], yl[5], og[4], rd[3], rd[2]]),
        (16, 21, 27, [rd[3], og[4], yl[5], yl[4], og[5], og[3], rd[3]]),
        (15, 21, 26, [og[3], yl[4], yl[5], og[4], og[3], rd[2]]),
        (14, 22, 26, [rd[3], og[4], yl[4], og[4], rd[2]]),
        (13, 22, 25, [og[3], og[5], yl[4], rd[3]]),
        (12, 23, 25, [rd[3], og[4], og[3]]),
        (11, 24, 24, [og[4]]),
    ]
    for fy, fx0, fx1, cols in flame_rows:
        for i, x in enumerate(range(fx0, fx1 + 1)):
            if i < len(cols):
                px(img, x, fy, cols[i])
    # Side flame tongues
    px(img, 19, 16, og[4])
    px(img, 19, 15, rd[3])
    px(img, 28, 16, og[3])
    px(img, 29, 15, rd[3])

    # --- Billowing Clustered Beacon Smoke Puffs Drifting Up-Right (x=21..45, y=1..14) ---
    # Multi-lobed pixel smoke clusters (no smooth circles; warm fire-bounce at base!)
    smoke_lobes = [
        (25.0, 10.5, 3.8, 2.6),
        (28.5, 8.2, 4.6, 3.0),
        (33.0, 6.0, 5.2, 3.2),
        (38.0, 4.2, 5.0, 2.8),
        (42.0, 3.0, 3.5, 2.0),
    ]
    # Pass 1: dark smoke silhouette & mid-body
    for scx, scy, srx, sry in smoke_lobes:
        fill_ellipse(img, scx, scy, srx, sry, ib[2])
    # Pass 2: sculpted sunlit top-left puffs, shaded right/bottom folds & warm ember underglow
    for y in range(1, 14):
        for x in range(20, 47):
            cur = gpx(img, x, y)
            if cur[3] == 0:
                continue
            # Check neighbor emptiness for soft smoke contour
            edge = any(gpx(img, x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            top_left = (gpx(img, x - 1, y)[3] == 0 or gpx(img, x, y - 1)[3] == 0) and y <= 9
            if y >= 10 and 22 <= x <= 28:
                # Warm firelight underglow on lowest smoke puff
                px(img, x, y, og[4] if y == 11 and x in (24, 25) else (cr[4] if not edge else ib[2]))
            elif edge:
                px(img, x, y, ib[4] if top_left else ib[1])
            else:
                lobe_shade = hhash(x // 2, y // 2, 103) % 4
                if y <= 5 and lobe_shade < 2:
                    px(img, x, y, cw[4] if lobe_shade == 0 else ib[6])
                elif lobe_shade == 0:
                    px(img, x, y, ib[5])
                elif lobe_shade <= 2:
                    px(img, x, y, ib[4])
                else:
                    px(img, x, y, ib[3])

    # Tiny rising glowing sparks around smoke & flame
    px(img, 20, 12, yl[4])
    px(img, 29, 12, og[4])
    px(img, 31, 10, yl[5])
    px(img, 22, 9, og[5])

    return img


# ---------------------------------------------------------------------------
# Strict 1-Pass Validation & Save
# ---------------------------------------------------------------------------
def verify_and_save(name: str, img: Image.Image, expected_size: tuple[int, int]) -> dict[str, int]:
    assert img.size == expected_size, f"{name}: expected {expected_size}, got {img.size}"
    w, h = img.size
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0

    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                av += 1
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pv += 1

    assert pv == 0, f"{name}: palette_violations={pv}"
    assert av == 0, f"{name}: alpha_violations={av}"
    assert pure_black == 0, f"{name}: pure_black={pure_black}"

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PIECES_DIR / f"{name}.png"
    img.save(out_path, format="PNG")
    return {"w": w, "h": h, "opaque": opaque, "pv": pv, "av": av, "black": pure_black}


def main() -> None:
    targets = [
        ("js-ogv2-port-sailship", gen_sailship(), (80, 64)),
        ("js-ogv2-port-pier", gen_pier(), (64, 48)),
        ("js-ogv2-port-fish-rack", gen_fish_rack(), (48, 32)),
        ("js-ogv2-port-net-stand", gen_net_stand(), (48, 32)),
        ("js-ogv2-port-fish-stall", gen_fish_stall(), (48, 48)),
        ("js-ogv2-port-beacon-tower", gen_beacon_tower(), (48, 64)),
    ]
    for name, img, expected in targets:
        stats = verify_and_save(name, img, expected)
        print(
            f"[OK] {name}.png ({stats['w']}x{stats['h']}) "
            f"opaque={stats['opaque']} pv={stats['pv']} av={stats['av']} black={stats['black']}"
        )


if __name__ == "__main__":
    main()
