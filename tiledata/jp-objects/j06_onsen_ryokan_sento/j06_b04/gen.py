#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J06 Onsen, Ryokan & Sento — Batch j06_b04
(온천거리 温泉街·족욕탕 足湯·온천계란·유바타케·긴잔 가스등·눈 원숭이 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - No baked-in people
  - Form-Class 3/4 top-down orthographic RPG perspective (zero trapezoid / isometric side faces)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW_PAL = json.load(_f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW_PAL.items()
}
ALLOWED_RGBA = {col for cols in PAL.values() for col in cols} | {(0, 0, 0, 0)}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def rect_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, col)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                p = self.px[x, y]
                assert p in ALLOWED_RGBA, f"Illegal pixel {p} at ({x},{y}) in {piece_id}"
                assert p[:3] != (0, 0, 0) or p[3] == 0, f"Pure black at ({x},{y}) in {piece_id}"
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Pixel-Art Helpers (Steam Wisps, Volcanic Boulders, Bamboo Weave)
# ---------------------------------------------------------------------------
def draw_steam_wisp(c: Canvas, base_x: int, base_y: int, height: int = 8, phase: int = 0) -> None:
    """Crisp binary-alpha curling hot-spring steam wisp."""
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    for i in range(height):
        y = base_y - i
        sway = int(round(math.sin((i + phase) * 0.95) * 1.25))
        x = base_x + sway
        if i == 0:
            c.set(x, y, cw[4])
        elif i < height - 2:
            c.set(x, y, wh[6] if i % 2 == 1 else wh[5])
            if i in (2, 4, 5) and i < height - 2:
                c.set(x + (1 if sway >= 0 else -1), y, cw[4])
        elif i == height - 2:
            c.set(x, y, cw[5])
        else:
            if i % 2 == 0:
                c.set(x, y, cw[4])


def draw_volcanic_rock(
    c: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry_top: int,
    front_h: int,
    ramp_name: str = "ibushi",
    seed: int = 1,
    snow_cap: bool = False,
    moss_speck: bool = False,
) -> None:
    """3/4 volcanic hot-spring boulder with distinct top plane & chiseled vertical front."""
    rp = PAL[ramp_name]
    kr = PAL["kuro"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    ms = PAL["moss"]

    # Bottom-right rock silhouette & front face
    for y in range(cy - ry_top, cy + ry_top + front_h + 1):
        if y <= cy + ry_top:
            dy = (y - cy) / max(1.0, float(ry_top))
        else:
            dy = (y - (cy + front_h)) / max(1.0, float(ry_top))
            dy = max(0.0, min(1.0, dy))
        span = math.sqrt(max(0.0, 1.0 - dy * dy))
        wobble = ((y * 7 + seed * 13) % 3 - 1) * 0.35
        hw = max(1, int(round(rx * span + wobble)))
        lx, rx_e = cx - hw, cx + hw
        for x in range(lx, rx_e + 1):
            is_border = x == lx or x == rx_e or y == cy - ry_top or y == cy + ry_top + front_h
            if is_border:
                c.set(x, y, kr[1] if y < cy + ry_top else kr[0])
                continue
            if y <= cy + ry_top - 1:
                # 3/4 Top facet
                if snow_cap:
                    if y <= cy + ry_top - 2:
                        col = wh[6] if (x <= cx + 1 and y < cy + 1) else wh[5]
                        if x > cx + hw // 2 or y == cy + ry_top - 2:
                            col = cw[4]
                    else:
                        col = cw[3]
                else:
                    n = (x * 5 + y * 11 + seed) % 7
                    if x < cx and y < cy:
                        col = rp[5] if n != 0 else rp[6]
                    elif x > cx + 1:
                        col = rp[3] if n != 0 else rp[4]
                    else:
                        col = rp[4]
                    if moss_speck and n == 2 and y > cy - 1:
                        col = ms[3]
                c.set(x, y, col)
            elif y == cy + ry_top:
                # 1px front ridge highlight / snow overhang lip
                c.set(x, y, cw[3] if snow_cap else rp[3])
            else:
                # Vertical shaded rock face
                n = (x * 3 + y * 5 + seed) % 5
                if x < cx - 1:
                    col = rp[2] if n != 0 else rp[3]
                elif x > cx + 1:
                    col = rp[1]
                else:
                    col = rp[2] if y < cy + ry_top + front_h - 1 else rp[1]
                c.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. jp-j06-ashiyu-footbath (64x48, 4x3, Class A)
#    Welcoming Japanese hot-spring town street-side wooden roofed public
#    footbath pavilion (ashiyu) with steaming turquoise mineral trench
#    and cedar sitting ledges (NO baked-in people)
# ---------------------------------------------------------------------------
def gen_ashiyu_footbath() -> None:
    c = Canvas(64, 48)
    kr = PAL["kuro"]
    kw = PAL["kawara"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    sn = PAL["stone"]
    fg = PAL["flagstone"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    rd = PAL["red"]
    fl = PAL["foliage"]

    # Ground cast shadow (down-right)
    c.rect(6, 45, 61, 47, kr[0])
    c.rect(59, 27, 61, 46, kr[0])

    # --- Back Timber Support Posts (visible between roof eave and back bench: y 16..24) ---
    for px in (9, 51):
        c.rect(px, 16, px + 3, 24, dw[1])
        c.vline(px + 1, 16, 24, wd[3])
        c.vline(px + 2, 16, 24, wd[2])
    # Open air back cross-beam & subtle bamboo/lattice windbreak rail along back (x: 13..50, y: 18..22)
    c.hline(12, 51, 18, dw[2])
    c.hline(12, 51, 19, wd[4])
    for lx in range(15, 50, 4):
        c.vline(lx, 20, 23, wd[2])
        c.vline(lx + 1, 20, 23, cd[3])

    # --- Class A Ashiyu Footbath Base & Dual Cedar Sitting Ledges (x: 4..59, y: 23..45) ---
    c.rect(4, 23, 59, 45, dw[1])

    # 1) Back 3/4 Cedar Sitting Bench Ledge (x: 5..58, y: 24..28 -> 5px deep horizontal plank seat!)
    for y in range(24, 29):
        for x in range(5, 59):
            if y == 24:
                col = cd[6] if x < 48 else cd[5]
            elif y == 26:
                col = wd[3]  # plank seam between twin bench boards
            elif y == 28:
                col = cd[5]  # crisp 1px front seat edge
            else:
                col = cd[5] if (x + y * 3) % 7 != 0 else cd[4]
            c.set(x, y, col)
    # Two neatly folded guest white foot-towels resting on back bench (left & right)
    for tx in (15, 43):
        c.rect(tx, 25, tx + 5, 27, wh[6])
        c.hline(tx, tx + 5, 27, cw[4])
        c.set(tx + 2, 26, rd[3])  # tiny crimson '♨' crest dot on folded towel
        c.set(tx + 3, 26, rd[4])

    # 2) Side Stone/Cedar Curbs flanking the mineral trench (x: 5..10 and x: 53..58, y: 28..37)
    for sx0, sx1 in ((5, 10), (53, 58)):
        c.rect(sx0, 28, sx1, 37, sn[4])
        c.vline(sx0, 28, 37, sn[5])
        c.vline(sx1, 28, 37, sn[2])
        c.hline(sx0, sx1, 32, sn[2])

    # 3) Sunken Steaming Turquoise Mineral Foot-Soaking Trench (x: 11..52, y: 29..36)
    c.hline(11, 52, 29, dw[1])  # bench overhang shadow onto inner basin wall
    c.hline(11, 52, 30, sn[2])  # wet inner stone curb wall
    # Pale sulfur/mineral crust flecks along waterline
    for mx in range(13, 51, 5):
        c.set(mx, 30, cr[4])
    # Luminous milky-turquoise hot spring water (y: 31..36)
    for y in range(31, 37):
        for x in range(11, 53):
            if y == 31:
                col = tl[3]
            elif (x + y * 3) % 9 == 0:
                col = gl[6]
            elif (x * 2 + y) % 7 == 0:
                col = tl[5]
            else:
                col = tl[4] if (x + y) % 2 == 0 else gl[5]
            c.set(x, y, col)
    # Horizontal shimmer ripples
    c.hline(16, 23, 33, cw[5])
    c.hline(39, 47, 34, cw[5])
    c.hline(25, 37, 35, gl[6])

    # Central Bamboo & Volcanic-Stone Hot-Water Spout (Yuguchi) at back-center of trench (x: 29..34, y: 26..33)
    c.rect(29, 26, 34, 30, sn[2])
    c.rect(30, 26, 33, 28, sn[4])
    # Green bamboo spout pipe jutting forward
    c.rect(31, 28, 32, 30, fl[4])
    c.set(31, 28, fl[5])
    # Gushing white-foam hot spring stream & splash ring
    c.vline(31, 30, 33, wh[6])
    c.vline(32, 30, 33, cw[5])
    c.hline(29, 34, 33, wh[6])
    c.hline(28, 35, 32, gl[6])

    # 4) Front 3/4 Cedar Sitting Ledge (x: 5..58, y: 37..40 -> 4px top seat + crisp front edge)
    c.hline(11, 52, 36, dw[2])  # inner trench lip
    for y in range(37, 41):
        for x in range(5, 59):
            if y == 37:
                col = cd[6]
            elif y == 39:
                col = wd[4]  # plank groove
            elif y == 40:
                col = cr[4] if x < 48 else cd[5]  # crisp 1px front edge highlight
            else:
                col = cd[5] if (x + y) % 5 != 0 else fw[4]
            c.set(x, y, col)

    # 5) Front Stone Masonry Apron & Slatted Sunoko Step-Board (y: 41..45)
    c.hline(5, 58, 41, dw[0])  # 1px deep overhang shadow under front bench ledge
    for y in range(42, 46):
        for x in range(5, 59):
            if y == 45:
                col = sn[1]
            elif (x + (y % 2) * 4) % 8 == 0:
                col = sn[1]  # mortar joint
            else:
                col = sn[3] if x < 45 else sn[2]
            c.set(x, y, col)
    # Slatted hinoki wooden footwear duckboard (sunoko) resting at front center (x: 16..47, y: 43..46)
    c.rect(16, 43, 47, 46, dw[1])
    for sy in (43, 45):
        c.hline(17, 46, sy, cd[5])
    c.hline(17, 46, 44, wd[3])
    for bx in (20, 31, 42):
        c.vline(bx, 43, 46, wd[2])

    # --- Front Sturdy Cedar Pavilion Corner Pillars (strictly vertical! x: 5..8 & 55..58, y: 15..44) ---
    for px in (5, 55):
        c.rect(px, 15, px + 3, 42, dw[1])
        c.vline(px + 1, 15, 41, cd[4])
        c.vline(px + 2, 15, 41, wd[4])
        # Stone column plinth block at base (y: 41..44)
        c.rect(px, 41, px + 3, 44, sn[2])
        c.hline(px, px + 3, 41, sn[4])
    # Subtle steam wisps rising from the turquoise trench (offset cleanly away from white bench towels)
    draw_steam_wisp(c, 23, 33, height=8, phase=0)
    draw_steam_wisp(c, 32, 30, height=7, phase=2)
    draw_steam_wisp(c, 40, 33, height=8, phase=4)

    # --- Hanging Warm Lanterns & '足湯' Wooden Plaque under Front Eave (y: 15..22) ---
    for lx in (13, 47):
        # Small glowing paper lantern
        c.hline(lx + 1, lx + 2, 16, kr[1])
        c.rect(lx, 17, lx + 3, 20, og[4])
        c.rect(lx + 1, 17, lx + 2, 19, yl[5])
        c.hline(lx + 1, lx + 2, 21, rd[2])
    # Center cedar signboard plaque '足湯' (x: 25..38, y: 15..21)
    c.rect(25, 15, 38, 21, dw[1])
    c.rect(26, 16, 37, 20, cd[6])
    c.hline(26, 37, 16, cr[5])
    # Delicate pixel calligraphy strokes for '足' (left) and '湯' (right)
    c.rect(28, 17, 30, 17, dw[1])
    c.set(29, 18, dw[1])
    c.set(28, 19, dw[1])
    c.set(30, 19, dw[1])
    c.set(33, 17, rd[2])
    c.set(33, 19, rd[2])
    c.hline(34, 35, 17, dw[1])
    c.hline(34, 35, 19, dw[1])
    c.set(35, 18, dw[2])

    # --- Traditional 3/4 Pitched Kawara-Slate & Cedar Gable-Hip Pavilion Roof (x: 2..61, y: 2..16) ---
    # Deep 3/4 rectangular pitched roof plane (strictly rectangular orthographic footprint, slight hipped gable ends)
    # Main ridge crest beam (x: 6..57, y: 2..4)
    c.rect(6, 2, 57, 4, kw[1])
    c.hline(7, 56, 2, kw[6])  # bright top ridge tile highlight
    c.hline(7, 56, 3, kw[4])
    # Brass/gold ornamental ridge end-caps (oni-gawara finials)
    for rx_cap in (5, 57):
        c.rect(rx_cap, 1, rx_cap + 1, 4, kw[2])
        c.set(rx_cap, 1, yl[4])
        c.set(rx_cap + 1, 2, yl[3])

    # 3/4 Front Roof Slope (y: 5..14 -> 10px deep visible roof top plane!)
    for y in range(5, 15):
        inset = max(0, (12 - y) // 2)  # gentle hipped eave flare from x:6..57 at ridge to x:2..61 at eave
        lx, rx_e = 2 + inset, 61 - inset
        c.set(lx, y, kw[0])
        c.set(rx_e, y, kw[0])
        for x in range(lx + 1, rx_e):
            # Vertical kawara tile ribs every 4px + horizontal tile course overlap every 3px
            is_rib = (x % 4 == 0)
            is_course = (y % 3 == 0)
            if is_rib:
                col = kw[5] if y < 10 else kw[4]
            elif is_course:
                col = kw[1]
            else:
                col = kw[3] if x < 46 else kw[2]
            if y == 5 and is_rib:
                col = kw[6]
            c.set(x, y, col)

    # Crisp 1px Cedar Front Eave Fascia Trim (y: 15) + 1px Dark Eave Soffit Shadow (y: 16)
    c.hline(2, 61, 14, kw[5])  # roof tile drip-tip row
    for x in range(2, 62):
        if x % 4 == 0:
            c.set(x, 14, kw[6])
    c.hline(2, 61, 15, cd[5])
    c.hline(3, 60, 16, dw[0])

    c.save("jp-j06-ashiyu-footbath")


# ---------------------------------------------------------------------------
# 2. jp-j06-onsen-tamago-pot (32x32, 2x2, Class C)
#    Authentic Japanese hot-spring street steaming stone mineral well
#    dipping woven bamboo baskets filled with pale boiled onsen eggs
# ---------------------------------------------------------------------------
def gen_onsen_tamago_pot() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    sn = PAL["stone"]
    ib = PAL["ibushi"]
    sw = PAL["straw"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    cr = PAL["cream"]
    kn = PAL["kinari"]
    rd = PAL["red"]

    # Ground shadow
    c.ellipse_fill(16.5, 25.5, 13.5, 5.2, kr[0])

    # --- Volcanic Stone Mineral Boiling Well (x: 3..28, y: 9..29) ---
    for y in range(9, 30):
        if y <= 17:
            dy = (y - 14.0) / 5.5
            hw = int(round(12.6 * math.sqrt(max(0.12, 1.0 - dy * dy * 0.72))))
        else:
            dy = max(0.0, (y - 23.5) / 6.2)
            hw = int(round(12.6 * math.sqrt(max(0.35, 1.0 - dy * dy * 0.48))))
        lx, rx_e = 16 - hw, 15 + hw
        for x in range(lx, rx_e + 1):
            is_edge = x == lx or x == rx_e or y == 9 or y == 29
            if is_edge:
                c.set(x, y, kr[0] if y >= 18 else sn[0])
                continue
            if y <= 17:
                # 3/4 Top stone well collar rim with sulfur mineral crust
                seam = ((x + y * 2) % 7 == 0)
                if seam:
                    col = sn[2]
                elif (x * 3 + y) % 11 == 0:
                    col = cr[4]  # sulfur deposit
                else:
                    col = sn[5] if x < 16 else sn[4]
            elif y == 18:
                # 1px front stone rim highlight
                col = sn[6] if x < 18 else sn[4]
            else:
                # Vertical rough-dressed stone masonry well front
                row = (y - 19) // 3
                mortar_h = ((y - 19) % 3 == 0)
                mortar_v = ((x + row * 4) % 7 == 0)
                if mortar_h or mortar_v:
                    col = ib[1]
                elif (x + y) % 13 == 0 and y < 23:
                    col = sw[4]  # yellow mineral streak
                else:
                    col = sn[4] if x < 11 else (sn[3] if x < 20 else ib[2])
            c.set(x, y, col)

    # Rustic wooden '温泉玉子' plaque hung on front stone wall (x: 11..20, y: 21..26)
    c.rect(11, 21, 20, 26, dw[1])
    c.rect(12, 22, 19, 25, cd[5])
    # Tiny red crest + dark vertical calligraphy ticks
    c.set(13, 23, rd[3])
    c.set(13, 24, rd[2])
    c.vline(15, 23, 24, dw[1])
    c.vline(17, 23, 24, dw[1])
    c.set(18, 24, dw[1])

    # --- Boiling Geothermal Spring Cavity (x: 7..24, y: 11..16) ---
    c.ellipse_fill(15.5, 13.6, 9.2, 3.6, kr[1])
    c.ellipse_fill(15.5, 14.0, 8.6, 3.1, tl[3])
    c.ellipse_fill(15.5, 14.2, 7.6, 2.5, gl[5])
    # Boiling white mineral bubbles
    for bx, by in ((9, 14), (15, 16), (16, 12), (22, 14)):
        c.set(bx, by, wh[6])

    # --- Two Woven Bamboo Dipping Baskets Packed with Boiled Onsen Eggs! ---
    def draw_egg_basket(bcx: int, bcy: int, handle_dir: int) -> None:
        # Round woven bamboo basket rim with dark interior contrast
        c.ellipse_fill(bcx, bcy, 4.5, 2.8, wd[1])
        c.ellipse_fill(bcx, bcy, 3.8, 2.2, sw[4])
        c.ellipse_fill(bcx, bcy + 0.2, 3.0, 1.5, wd[2])
        c.hline(bcx - 3, bcx + 3, bcy + 2, sw[3])
        # 3 Distinct Plump Pale Boiled Onsen Eggs nestled inside basket
        egg_offsets = [(-2, -1), (1, -1), (0, 0)]
        for ex_o, ey_o in egg_offsets:
            ex, ey = bcx + ex_o, bcy + ey_o
            c.rect(ex, ey, ex + 1, ey + 1, cr[5])
            c.set(ex, ey, wh[6])          # glossy white egg highlight
            c.set(ex + 1, ey + 1, kn[3])  # rounded warm egg shadow
        # Long bamboo dipping pole handle extending over the well rim + twine loop
        for step in range(1, 6):
            hx = bcx + handle_dir * (3 + step)
            hy = bcy - 1 + (step // 3)
            c.set(hx, hy, sw[5])
            c.set(hx, hy + 1, wd[2])
        # Red string tag at handle tip
        tip_x = bcx + handle_dir * 8
        c.set(tip_x, bcy + 1, rd[3])
        c.set(tip_x, bcy + 2, rd[4])

    draw_egg_basket(11, 13, -1)
    draw_egg_basket(20, 14, 1)

    # Extra little wicker basket of finished eggs + salt jar sitting on front-right rim (x: 22..27, y: 16..19)
    c.rect(23, 16, 27, 18, wd[2])
    c.hline(24, 26, 17, sw[4])
    c.set(24, 16, wh[6])
    c.set(25, 16, cr[6])
    c.set(26, 16, wh[6])

    # Rich rising hot sulfur steam wisps
    draw_steam_wisp(c, 10, 10, height=9, phase=0)
    draw_steam_wisp(c, 16, 9, height=9, phase=2)
    draw_steam_wisp(c, 21, 10, height=9, phase=4)

    c.save("jp-j06-onsen-tamago-pot")


# ---------------------------------------------------------------------------
# 3. jp-j06-onsen-manju-steam (48x32, 3x2, Class A)
#    Appetizing Japanese hot-spring souvenir stall counter stacked with
#    round bamboo steamers billowing white steam over brown sweet-bean
#    onsen manju buns (NO baked-in people)
# ---------------------------------------------------------------------------
def gen_onsen_manju_steam() -> None:
    c = Canvas(48, 32)
    kr = PAL["kuro"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    sw = PAL["straw"]
    ch = PAL["cha"]
    cr = PAL["cream"]
    kn = PAL["kinari"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    rd = PAL["red"]
    ak = PAL["aka"]
    ib = PAL["ibushi"]
    gl = PAL["glass"]
    yl = PAL["yellow"]

    # Ground shadow
    c.rect(4, 29, 46, 31, kr[0])
    c.vline(46, 15, 30, kr[0])

    # --- Strict Class A Wooden Stall Counter Body (x: 2..45, y: 12..29) ---
    c.rect(2, 12, 45, 29, dw[1])

    # 1) 3/4 Parallel Rectangular Cedar Countertop (x: 3..44, y: 13..18 -> 6px deep top plane + 1px front edge!)
    for y in range(13, 19):
        for x in range(3, 45):
            if y == 13:
                col = cd[6]
            elif y == 15:
                col = wd[4]  # horizontal plank seam
            elif y == 18:
                col = cr[5] if x < 36 else cd[6]  # crisp 1px front counter lip
            else:
                col = cd[5] if (x + y * 2) % 6 != 0 else cd[4]
            c.set(x, y, col)

    # 2) 1px Under-Counter Overhang Shadow (y: 19)
    c.hline(3, 44, 19, dw[0])

    # 3) Vertical Front Counter Facade (y: 20..28)
    # Cedar slatted frame + crimson '♨ まんじゅう' shop apron banner + open gift-box shelf on right
    for y in range(20, 29):
        for x in range(3, 45):
            if x % 3 == 0:
                c.set(x, y, dw[2])
            else:
                c.set(x, y, wd[4] if x < 34 else wd[3])

    # Festive Crimson Cloth Stall Banner (x: 5..30, y: 20..27)
    c.rect(5, 20, 30, 27, rd[1])
    c.rect(6, 20, 29, 26, rd[2])
    c.hline(6, 29, 20, ak[3])
    # Bottom split noren notches
    for nx in (13, 21):
        c.vline(nx, 25, 27, dw[2])
    # Crisp white '♨' mark on left panel (x: 8..11, y: 21..25)
    c.hline(8, 11, 24, wh[6])
    c.set(8, 23, wh[6])
    c.set(11, 23, wh[6])
    c.vline(9, 21, 23, cr[5])
    c.vline(10, 21, 22, wh[6])
    # Stylized white calligraphy strokes on center & right panels
    for sx, sy in ((16, 22), (17, 22), (17, 23), (16, 24), (18, 24), (24, 22), (25, 23), (24, 24), (26, 22), (26, 24)):
        c.set(sx, sy, cr[6])

    # Right-side open recessed souvenir box cubby (x: 33..43, y: 21..27)
    c.rect(33, 21, 43, 27, dw[0])
    # Two wrapped gift boxes of Onsen Manju stacked inside shelf
    c.rect(34, 23, 38, 26, kn[5])
    c.vline(36, 23, 26, rd[3])  # red noshi belly-band
    c.rect(39, 22, 42, 26, cr[5])
    c.hline(39, 42, 24, ak[4])

    # --- Helper for Plump Brown Sweet-Bean Onsen Manju Bun (3x2 px) ---
    def draw_manju(mx: int, my: int, white_bun: bool = False) -> None:
        if white_bun:
            c.rect(mx, my, mx + 2, my + 1, wh[5])
            c.set(mx, my, wh[6])
            c.set(mx + 1, my, rd[3])  # red dot stamp
            c.set(mx + 2, my + 1, cw[3])
        else:
            c.rect(mx, my, mx + 2, my + 1, ch[5])
            c.set(mx, my, ch[6])      # glossy steamed brown bun highlight
            c.set(mx + 1, my, dw[1])  # tiny hot-iron branding stamp
            c.set(mx + 2, my + 1, ch[3])

    # --- Left & Center: Twin Towers of Round Woven Bamboo Steamers (Seiro) ---
    # Iron kettle steam ring under Tower 1 (x: 5..16, y: 14..16)
    c.ellipse_fill(10.5, 15.0, 5.8, 2.0, ib[1])
    c.ellipse_fill(10.5, 14.5, 5.3, 1.7, ib[3])

    # Tower 1 (x: 5..16, 3 stacked bamboo seiro tiers from y=14 up to y=4!)
    for tier_idx, ty in enumerate((12, 9, 6)):
        # Cylindrical bamboo tier wall (3px tall + elliptical rim)
        c.rect(5, ty, 16, ty + 2, wd[2])
        c.rect(6, ty, 15, ty + 2, sw[4])
        c.vline(7, ty, ty + 2, sw[5])
        c.vline(14, ty, ty + 2, sw[3])
        # Dark woven bamboo hoop band
        c.hline(5, 16, ty + 2, wd[2])
        c.hline(6, 15, ty + 2, cd[3])

    # Top open mouth of Tower 1 (x: 5..16, y: 4..7) brimming with brown Onsen Manju on white steamer cloth!
    c.ellipse_fill(10.5, 5.8, 5.6, 2.3, wd[2])
    c.ellipse_fill(10.5, 5.8, 4.8, 1.8, sw[5])
    c.ellipse_fill(10.5, 6.0, 4.2, 1.4, wh[5])  # white cotton steaming cloth
    draw_manju(7, 5)
    draw_manju(11, 5)
    draw_manju(9, 6)

    # Tower 2 (Center x: 17..28, 2 stacked wide open bamboo steamer trays y: 8..16)
    c.ellipse_fill(22.5, 15.5, 5.8, 2.1, dw[1])
    for ty in (13, 10):
        c.rect(17, ty, 28, ty + 2, wd[2])
        c.rect(18, ty, 27, ty + 2, cd[5])
        c.vline(19, ty, ty + 2, cd[6])
        c.hline(17, 28, ty + 2, wd[2])
    # Open top basket of Tower 2 (y: 7..11) showing 5 plump brown & white manju buns!
    c.ellipse_fill(22.5, 9.2, 5.8, 2.5, wd[2])
    c.ellipse_fill(22.5, 9.2, 5.0, 2.0, sw[5])
    c.ellipse_fill(22.5, 9.4, 4.3, 1.6, wh[6])
    draw_manju(19, 8)
    draw_manju(23, 8)
    draw_manju(18, 9, white_bun=True)
    draw_manju(21, 9)
    draw_manju(24, 9)

    # Woven round bamboo steamer lid leaning against Tower 2 (x: 27..31, y: 10..16)
    c.ellipse_fill(29.0, 13.2, 2.2, 3.2, wd[2])
    c.ellipse_fill(29.0, 13.2, 1.5, 2.5, sw[4])
    c.set(29, 13, wd[3])

    # --- Right Side of Countertop: Warm Glass Manju Showcase & Wrapped Gift Box (x: 32..43, y: 8..16) ---
    # Wooden showcase tray base (y: 14..16)
    c.rect(32, 14, 43, 16, wd[2])
    c.hline(33, 42, 15, cd[4])
    # Clear glass case (x: 32..43, y: 8..14)
    c.rect_outline(32, 8, 43, 14, ib[4])
    c.hline(33, 42, 8, gl[6])  # bright top glass bevel
    c.rect(33, 9, 42, 13, gl[2])
    # Diagonal specular glass reflection + neatly arranged brown & white manju inside!
    draw_manju(34, 10)
    draw_manju(38, 10, white_bun=True)
    draw_manju(34, 12, white_bun=True)
    draw_manju(38, 12)
    c.set(33, 9, gl[6])
    c.set(34, 9, gl[5])
    c.set(33, 10, gl[5])
    # Tiny yellow price card atop showcase ('100円')
    c.rect(40, 6, 43, 8, dw[1])
    c.rect(41, 7, 42, 7, yl[5])

    # --- Billowing Appetizing White Steam Plumes above the Bamboo Steamers ---
    draw_steam_wisp(c, 8, 4, height=5, phase=0)
    draw_steam_wisp(c, 12, 4, height=5, phase=2)
    draw_steam_wisp(c, 20, 7, height=8, phase=1)
    draw_steam_wisp(c, 24, 7, height=7, phase=3)
    # Extra soft steam puff clusters right over steamer mouths
    for px, py in ((10, 3), (11, 2), (22, 5), (21, 6), (23, 4)):
        c.set(px, py, wh[6] if (px + py) % 2 == 0 else cw[5])

    c.save("jp-j06-onsen-manju-steam")


# ---------------------------------------------------------------------------
# 4. jp-j06-yubatake-trough (64x32, 4x2, Class A)
#    Spectacular Kusatsu-Onsen inspired weathered timber mineral-cooling
#    sluice troughs channeling luminous emerald-turquoise steaming sulfur
#    spring water
# ---------------------------------------------------------------------------
def gen_yubatake_trough() -> None:
    c = Canvas(64, 32)
    kr = PAL["kuro"]
    sn = PAL["stone"]
    ib = PAL["ibushi"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    sw = PAL["straw"]
    ms = PAL["moss"]
    cr = PAL["cream"]
    tl = PAL["teal"]
    gn = PAL["green"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]

    # Ground & stone mineral bed foundation (x: 2..62, y: 19..30)
    c.rect(3, 28, 62, 30, kr[0])
    for y in range(20, 29):
        for x in range(2, 62):
            if x == 2 or x == 61 or y == 28:
                c.set(x, y, kr[1])
            elif (x + y * 3) % 8 == 0:
                c.set(x, y, ib[1])
            elif (x * 5 + y) % 11 == 0:
                c.set(x, y, sw[3])  # sulfur stain on stone basin bed
            else:
                c.set(x, y, sn[2] if y > 24 else sn[3])

    # Weathered Dark Timber Trestle Support Bents under the sluices (x: 7, 21, 35, 47)
    for tx in (7, 21, 35, 47):
        c.rect(tx, 21, tx + 3, 28, dw[0])
        c.vline(tx + 1, 21, 27, dw[3])
        c.vline(tx + 2, 21, 27, dw[2])
        # Sulfur mineral crust around wet post feet
        c.hline(tx, tx + 3, 27, sw[4])

    # --- Right-End Lower Catch Pool & Stepped Waterfall Spill Basin (x: 49..61, y: 10..28) ---
    c.rect(49, 10, 61, 28, dw[1])
    # Timber frame around catch pool
    c.rect_outline(49, 10, 61, 27, dw[2])
    c.hline(50, 60, 10, cd[4])
    c.hline(50, 60, 26, cd[4])
    # churning emerald-turquoise waterfall basin water (x: 51..59, y: 12..25)
    for y in range(12, 26):
        for x in range(51, 60):
            if x <= 54:
                # Vertical cascading waterfall chute from upper troughs!
                col = wh[6] if (x + y) % 2 == 0 else gl[6]
            elif (x + y) % 3 == 0:
                col = tl[5]
            else:
                col = tl[4] if y < 22 else tl[3]
            c.set(x, y, col)
    # Foaming white splash line at bottom of cascade
    c.hline(51, 58, 24, wh[6])
    c.hline(52, 59, 18, cw[5])
    # Pale yellow-green yunohana sulfur crust on catch-basin rims
    c.vline(59, 13, 23, sw[4])

    # --- Helper to Draw One 3/4 Weathered Timber Kusatsu Sluice Channel ---
    def draw_sluice_channel(y_top: int) -> None:
        # Each channel spans x: 2..51, height 9px (3/4 top rim + sulfur-lined water channel + front timber beam)
        # Back timber wall top edge (2px)
        c.hline(2, 51, y_top, dw[1])
        c.hline(3, 50, y_top + 1, cd[4])
        # Inner wet sulfur-encrusted north wall (1px: yunohana yellow-lime mineral deposit!)
        for x in range(3, 51):
            c.set(x, y_top + 2, sw[5] if x % 3 != 0 else ms[4])

        # Luminous Emerald-Turquoise Flowing Mineral Spring Water (4px deep: y_top+3 .. y_top+6)
        for wy in range(y_top + 3, y_top + 7):
            row_idx = wy - (y_top + 3)
            for x in range(3, 52):
                # Transverse wooden yunohana sediment baffle dams every 12px!
                if x in (13, 25, 37):
                    if row_idx == 0:
                        col = sw[4]  # sulfur-coated baffle top
                    elif row_idx == 1:
                        col = wh[6]  # white water spilling over baffle!
                    else:
                        col = gl[6]
                elif x in (14, 26, 38):
                    # Foaming turbulence right downstream of each baffle
                    col = wh[6] if (row_idx + (x // 12)) % 2 == 0 else tl[5]
                elif x >= 49:
                    # Acceleration foam spilling over right waterfall lip!
                    col = wh[6] if (x + wy) % 2 == 0 else gl[6]
                else:
                    # Organic horizontal flowing emerald-turquoise currents (no diagonal checkerboard!)
                    if row_idx == 0:
                        col = tl[3] if (x % 7 not in (2, 3)) else gn[3]
                    elif row_idx == 1:
                        col = gl[6] if (x % 9 in (3, 4, 5)) else (tl[5] if x % 4 != 0 else gn[4])
                    elif row_idx == 2:
                        col = tl[4] if (x % 8 not in (6, 7)) else gl[5]
                    else:
                        col = tl[3] if (x % 6 != 1) else tl[4]
                c.set(x, wy, col)

        # Front timber trough wall: 2px 3/4 top edge + front vertical weathered timber face
        c.hline(3, 50, y_top + 7, sw[4])  # sulfur crust along inner front waterline
        c.hline(2, 50, y_top + 8, cd[5])  # crisp 1px front timber top edge
        c.vline(2, y_top, y_top + 9, dw[1])
        c.vline(3, y_top + 1, y_top + 8, wd[3])

    # Back Sluice Trough (y: 4..12)
    draw_sluice_channel(4)
    # Shadow gap / divider beam between back and front sluices (y: 13)
    c.hline(2, 50, 13, dw[1])

    # Front Sluice Trough (y: 13..21)
    draw_sluice_channel(13)

    # Front vertical weathered timber side plank of the front trough (y: 22..25, strict Class A front face!)
    c.hline(2, 50, 22, dw[0])  # overhang shadow
    for y in range(23, 26):
        for x in range(2, 51):
            if x in (2, 50):
                col = dw[1]
            elif x in (13, 25, 37):
                col = dw[2]  # mortise tenon joint peg on outer timber wall!
            else:
                col = wd[4] if (y == 23 and x < 40) else wd[3]
            c.set(x, y, col)

    # Rustic Kusatsu wooden guardrail posts along back edge (x: 6, 20, 34, 48, y: 1..4)
    c.hline(5, 49, 2, wd[4])
    c.hline(5, 49, 3, dw[2])
    for px in (6, 20, 34, 48):
        c.rect(px, 1, px + 1, 4, cd[5])
        c.set(px + 1, 1, cd[6])

    # Billowing sulfur hot-spring steam wisps drifting up from the turquoise channels
    draw_steam_wisp(c, 11, 7, height=7, phase=0)
    draw_steam_wisp(c, 27, 15, height=9, phase=2)
    draw_steam_wisp(c, 41, 7, height=7, phase=4)
    draw_steam_wisp(c, 54, 13, height=10, phase=1)

    c.save("jp-j06-yubatake-trough")


# ---------------------------------------------------------------------------
# 5. jp-j06-onsen-steam-vent (32x32, 2x2, Class C)
#    Atmospheric Beppu/Hakone hot-spring street iron-grate geothermal
#    steam vent billowing tall white clouds of mineral vapor
# ---------------------------------------------------------------------------
def gen_onsen_steam_vent() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    st = PAL["steel"]
    sn = PAL["stone"]
    ib = PAL["ibushi"]
    sw = PAL["straw"]
    yl = PAL["yellow"]
    rd = PAL["red"]
    br = PAL["brick"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    dw = PAL["darkwood"]

    # Ground shadow
    c.rect(5, 29, 29, 30, kr[0])
    c.vline(28, 18, 29, kr[0])

    # --- Heavy Street-Side Stone & Sulfur-Crusted Geothermal Vent Curb (x: 3..27, y: 15..29) ---
    c.rect(3, 15, 27, 29, kr[1])

    # 3/4 Top Stone Curb Collar (x: 4..26, y: 16..24)
    for y in range(16, 25):
        for x in range(4, 27):
            if (x + y * 2) % 8 == 0:
                col = ib[2]  # stone block joint
            elif 6 <= x <= 24 and 17 <= y <= 23 and (x + y) % 5 == 0:
                col = sw[4]  # yellow sulfur crystal crust bordering iron grate
            else:
                col = sn[5] if (y < 20 and x < 18) else sn[4]
            c.set(x, y, col)
    # Crisp 1px front stone curb highlight (y: 24)
    c.hline(4, 26, 24, sn[6])

    # Vertical Front Stone Curb Face (y: 25..28 -> 4px chiseled granite blocks + mineral stain)
    for y in range(25, 29):
        for x in range(4, 27):
            if y == 25:
                col = ib[1]  # bevel shadow
            elif x in (11, 19):
                col = kr[1]  # vertical stone joint
            elif (x + y) % 9 == 0:
                col = sw[3]  # sulfur drip stain
            else:
                col = sn[3] if x < 19 else sn[2]
            c.set(x, y, col)

    # --- Recessed Heavy Cast-Iron Geothermal Street Grate (x: 7..23, y: 17..23) ---
    c.rect(7, 17, 23, 23, kr[0])  # deep dark geothermal shaft pit
    c.rect_outline(7, 17, 23, 23, st[1])
    # Rust-oxidized iron outer flange corners
    for rx_c, ry_c in ((7, 17), (23, 17), (7, 23), (23, 23), (8, 23), (22, 23)):
        c.set(rx_c, ry_c, br[2])
    # Heavy vertical cast-iron grate bars (every 2px) + central cross-bar
    for gx in range(9, 23, 2):
        for gy in range(18, 23):
            c.set(gx, gy, st[3] if gy < 21 else st[2])
    c.hline(8, 22, 20, st[4])
    # Bright sulfur crystals crusting along grate edges
    for sx, sy in ((6, 19), (6, 20), (24, 21), (24, 22), (10, 24), (20, 16)):
        c.set(sx, sy, yl[4] if (sx + sy) % 2 == 0 else sw[5])

    # --- Small Beppu-Style Yellow Geothermal Caution Stake on Right Corner (x: 24..29, y: 12..25) ---
    c.vline(26, 18, 25, dw[1])
    c.vline(27, 18, 25, dw[2])
    c.rect(24, 12, 29, 18, rd[2])
    c.rect(25, 13, 28, 17, yl[5])
    # Tiny red exclamation / hot-steam warning icon
    c.vline(26, 14, 15, rd[2])
    c.set(27, 16, rd[2])

    # --- Billowing Tall White Clouds of Geothermal Mineral Vapor (y: 1..20) ---
    # Multi-lobed sculpted vapor plumes emerging from the iron grate slots (leaving grate bars clearly visible!)
    def draw_cloud_puff(cx: float, cy: float, rx: float, ry: float) -> None:
        c.ellipse_fill(cx + 0.3, cy + 0.5, rx, ry, cw[2])         # cool underside shadow contour
        c.ellipse_fill(cx, cy + 0.1, rx * 0.90, ry * 0.88, cw[4]) # mid vapor shade
        c.ellipse_fill(cx - 0.3, cy - 0.2, rx * 0.76, ry * 0.74, cw[5])
        c.ellipse_fill(cx - 0.7, cy - 0.5, rx * 0.56, ry * 0.54, wh[6]) # sunlit top-left crown

    # Narrow base steam jets emerging between iron grate bars at y: 17..20
    for jx, jy in ((11, 20), (12, 19), (15, 21), (16, 20), (19, 19)):
        c.set(jx, jy, cw[4])
        c.set(jx, jy - 1, cw[5])

    # Layered individual billowing puffs from back-top to front-mid so lobe folds stay distinct!
    draw_cloud_puff(15.0, 3.5, 4.0, 2.5)
    draw_cloud_puff(10.5, 6.5, 4.3, 2.9)
    draw_cloud_puff(18.5, 6.2, 4.4, 2.8)
    draw_cloud_puff(14.5, 9.8, 5.2, 3.2)
    draw_cloud_puff(10.8, 13.5, 4.4, 2.8)
    draw_cloud_puff(18.2, 13.2, 4.2, 2.7)
    draw_cloud_puff(14.8, 16.0, 4.4, 2.4)

    # Wispy curling tendrils flanking the main geothermal plume
    draw_steam_wisp(c, 7, 15, height=6, phase=1)
    draw_steam_wisp(c, 22, 11, height=6, phase=4)

    c.save("jp-j06-onsen-steam-vent")


# ---------------------------------------------------------------------------
# 6. jp-j06-onsen-mark-sign (32x48, 2x3, Class B)
#    Iconic Japanese hot-spring town warm-lit retro wooden-and-lantern
#    street signpost crowned with a bold glowing crimson '♨' onsen emblem
# ---------------------------------------------------------------------------
def gen_onsen_mark_sign() -> None:
    c = Canvas(32, 48)
    kr = PAL["kuro"]
    st = PAL["steel"]
    sn = PAL["stone"]
    ib = PAL["ibushi"]
    ms = PAL["moss"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    kw = PAL["kawara"]
    cr = PAL["cream"]
    wh = PAL["white"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    rd = PAL["red"]
    ak = PAL["aka"]

    # Ground shadow
    c.rect(7, 45, 28, 46, kr[0])
    c.rect(25, 41, 28, 45, kr[0])

    # --- Class B Sturdy Stone Plinth Pedestal Base (x: 5..24, y: 38..45) ---
    c.rect(5, 38, 24, 45, kr[1])
    # 4px 3/4 Top stone pedestal plane (y: 39..41 + 1px front bevel at y: 42)
    c.rect(6, 39, 23, 41, sn[5])
    for x in range(6, 24):
        if (x * 3) % 7 == 0:
            c.set(x, 40, sn[4])
    c.hline(6, 23, 39, sn[6])
    c.hline(6, 23, 42, sn[4])
    # Vertical chiseled stone base front (y: 43..44)
    for x in range(6, 24):
        col = ib[1] if x in (11, 18) else (sn[3] if x < 18 else sn[2])
        c.set(x, 43, col)
        c.set(x, 44, sn[2] if x < 16 else ib[1])
    # Tiny moss tuft on stone corner
    c.set(7, 44, ms[3])
    c.set(8, 44, ms[2])

    # --- Twin Dark Cedar Timber Posts & Warm-Lit Retro Signboard (x: 6..23, y: 19..40) ---
    # Left & right cedar posts (x: 6..8 and x: 21..23)
    for px in (6, 21):
        c.rect(px, 19, px + 2, 40, dw[1])
        c.vline(px + 1, 19, 39, wd[4] if px == 6 else wd[3])

    # Warm-Lit Retro Backlit Cream/Amber Vertical Signboard Box (x: 9..20, y: 21..37)
    c.rect(9, 21, 20, 37, dw[2])
    c.rect(10, 22, 19, 36, yl[4])   # warm golden backlit border glow
    c.rect(11, 23, 18, 35, cr[6])   # bright warm ivory acrylic face
    c.hline(10, 19, 22, yl[5])
    # Bold vertical dark/crimson Japanese kanji pixel motifs ('温 泉 街')
    # Top glyph '温' (y: 24..27)
    c.vline(13, 24, 26, rd[2])
    c.rect(15, 24, 17, 25, dw[1])
    c.hline(14, 17, 27, dw[1])
    # Mid glyph '泉' (y: 29..31)
    c.rect(13, 29, 16, 30, dw[1])
    c.set(14, 28, dw[1])
    c.vline(14, 30, 31, dw[1])
    c.set(13, 31, rd[2])
    c.set(16, 31, rd[2])
    # Bottom glyph '街' / directional arrow (y: 33..34)
    c.hline(12, 17, 34, rd[3])
    c.set(16, 33, rd[3])
    c.set(13, 33, dw[1])

    # --- Side Wrought-Iron Bracket & Hanging Glowing Paper Lantern (x: 23..29, y: 21..32) ---
    c.hline(23, 28, 22, kr[1])
    c.set(24, 23, kr[2])
    c.set(26, 21, kr[2])  # iron scroll curl
    # Hanging warm amber chochin lantern (x: 24..29, y: 24..31)
    c.hline(25, 28, 24, kr[1])
    c.rect(24, 25, 29, 30, og[4])
    c.rect(25, 25, 28, 29, yl[5])
    c.hline(24, 29, 27, og[3])  # lantern rib
    c.set(26, 26, rd[3])        # tiny red mark on lantern
    c.set(26, 28, rd[3])
    c.hline(25, 28, 31, kr[1])

    # --- Mini Kawara-Tile & Cedar Rooflet over Signboard (x: 4..25, y: 15..20) ---
    c.rect(5, 15, 24, 18, kw[2])
    c.hline(6, 23, 15, kw[5])
    for rx_t in range(6, 24, 3):
        c.vline(rx_t, 16, 18, kw[4])
    c.hline(4, 25, 19, cd[5])   # 1px cedar eave fascia
    c.hline(5, 24, 20, dw[0])   # under-eave shadow

    # --- Crowning Bold Glowing Crimson '♨' Onsen Emblem Medallion (x: 6..23, y: 1..15) ---
    # Iron/brass mounting neck collar atop rooflet ridge (x: 12..17, y: 14..15)
    c.rect(12, 14, 17, 15, kr[2])
    c.hline(13, 16, 14, st[4])

    # Retro Circular Metal Medallion Housing (1-2px slim 3/4 rim thickness, cx=14.5, cy=8.0, rx=7.8, ry=6.8)
    c.ellipse_fill(14.9, 8.1, 7.8, 6.8, kr[1])   # dark iron outer housing + slight right rim depth
    c.ellipse_fill(14.5, 8.0, 7.3, 6.4, st[3])   # brushed metal bezel highlight
    c.ellipse_fill(14.5, 8.2, 6.3, 5.5, cr[6])   # warm glowing ivory face
    c.ellipse_fill(14.3, 8.0, 5.6, 4.9, wh[6])   # crisp high-contrast white core

    # Razor-Sharp Glowing Crimson '♨' Hot-Spring Emblem inside Medallion!
    # 1) Bold U-shaped hot-spring tub bowl cradling the 3 steam lines (x: 10..19, y: 9..12)
    for tx, ty in (
        (10, 9), (10, 10), (11, 11), (12, 12), (13, 12), (14, 12),
        (15, 12), (16, 12), (17, 12), (18, 11), (19, 10), (19, 9),
    ):
        c.set(tx, ty, rd[3])
    c.hline(12, 17, 11, rd[4])  # glowing crimson neon core along bottom curve

    # 2) Three Distinct Separated Wavy Vertical Steam Lines (left x=11..12, center x=14..15, right x=17..18)
    # Left wavy steam line (y: 5..9)
    for lx_s, ly_s in ((12, 5), (11, 6), (11, 7), (12, 8), (12, 9)):
        c.set(lx_s, ly_s, rd[3] if ly_s != 6 else rd[4])
    # Tall center wavy steam line (y: 4..9)
    for cx_s, cy_s in ((15, 4), (14, 5), (14, 6), (15, 7), (15, 8), (14, 9)):
        c.set(cx_s, cy_s, rd[4] if cy_s in (5, 7) else rd[3])
    # Right wavy steam line (y: 5..9)
    for rx_s, ry_s in ((18, 5), (17, 6), (17, 7), (18, 8), (17, 9)):
        c.set(rx_s, ry_s, rd[3] if ry_s != 6 else rd[4])

    c.save("jp-j06-onsen-mark-sign")


# ---------------------------------------------------------------------------
# 7. jp-j06-onsen-drink-fount (32x32, 2x2, Class C)
#    Traditional Japanese hot-spring drinking fountain (insensho 飲泉所)
#    carved in mineral-crusted stone with warm trickling spout and
#    hanging wooden cups
# ---------------------------------------------------------------------------
def gen_onsen_drink_fount() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    sn = PAL["stone"]
    ib = PAL["ibushi"]
    fg = PAL["flagstone"]
    ms = PAL["moss"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    cr = PAL["cream"]
    sw = PAL["straw"]
    og = PAL["orange"]
    yl = PAL["yellow"]

    # Ground shadow
    c.ellipse_fill(16.5, 26.5, 13.0, 4.2, kr[0])

    # Stone drainage pebble base plate (x: 4..27, y: 24..29)
    c.rect(5, 25, 27, 29, fg[1])
    c.rect(6, 25, 26, 28, fg[3])
    for gx in range(8, 25, 3):
        c.set(gx, 27, kr[1])

    # --- Right-Side Cedar Cup-Rack Post with Mini Shingle Rooflet & Hanging Wooden Cups (x: 20..29, y: 4..27) ---
    # Rear/side support post (x: 24..25, y: 7..27)
    c.vline(24, 7, 27, wd[3])
    c.vline(25, 7, 27, dw[2])
    # Wooden horizontal peg board (x: 21..28, y: 9..16)
    c.rect(21, 9, 28, 16, dw[2])
    c.rect(22, 10, 27, 15, wd[4])
    # Mini pitched cedar rooflet over cup rack (x: 19..29, y: 4..8)
    c.hline(21, 27, 4, dw[2])
    c.hline(20, 28, 5, cd[5])
    c.hline(20, 28, 6, cd[4])
    c.hline(19, 29, 7, cd[6])
    c.hline(20, 28, 8, dw[0])

    # Two Inverted Hanging Cedar Drinking Cups on Pegs (x: 21..23 & x: 25..27, y: 11..14)
    for cx_cup in (21, 25):
        c.set(cx_cup + 1, 10, kr[1])  # hook peg
        c.rect(cx_cup, 11, cx_cup + 2, 14, cd[5])
        c.vline(cx_cup, 11, 14, cd[6])      # sunlit wood highlight
        c.vline(cx_cup + 2, 11, 14, wd[3])  # cup cylinder shadow
        c.hline(cx_cup, cx_cup + 2, 14, dw[2])  # open inverted cup rim shadow
    # Tiny wooden '飲泉' (drinkable spring) vertical tag hanging below rack (x: 22..25, y: 18..23)
    c.rect(22, 18, 25, 23, dw[1])
    c.rect(23, 19, 24, 22, cr[5])
    c.set(23, 20, dw[1])
    c.set(24, 21, dw[1])

    # --- Rear Carved Stone Water Pillar & Brass/Bamboo Drinking Spout (x: 9..17, y: 4..16) ---
    c.rect(9, 5, 17, 16, kr[1])
    # 3/4 Top stone cap of water pillar (y: 5..7)
    c.rect(10, 5, 16, 7, sn[5])
    c.hline(10, 16, 5, sn[6])
    # Chiseled vertical front of stone pillar (y: 8..15)
    for y in range(8, 16):
        for x in range(10, 17):
            col = sn[4] if x < 13 else (sn[3] if x < 15 else ib[2])
            if (x + y) % 7 == 0:
                col = cr[4]  # mineral deposit
            c.set(x, y, col)
    # Moss patch on top-left shoulder of stone pillar
    c.set(10, 6, ms[3])
    c.set(11, 6, ms[4])

    # --- Carved Mineral-Crusted Stone Drinking Basin Pedestal (x: 4..21, y: 14..28) ---
    # Cylindrical/octagonal carved andesite basin bowl + pedestal
    for y in range(14, 29):
        if y <= 21:
            dy = (y - 17.5) / 4.2
            hw = int(round(8.6 * math.sqrt(max(0.2, 1.0 - dy * dy * 0.7))))
        else:
            hw = 6 if y < 27 else 7
        lx, rx_e = 13 - hw, 12 + hw
        for x in range(lx, rx_e + 1):
            if x == lx or x == rx_e or y == 14 or y == 28:
                c.set(x, y, kr[1] if y < 22 else kr[0])
                continue
            if y <= 20:
                # 3/4 Top carved stone rim encrusted with ochre-white mineral sinter!
                if (x + y) % 4 == 0:
                    col = cr[5] if y < 18 else sw[4]
                elif (x * 3 + y) % 9 == 0:
                    col = og[3]  # iron-rich onsen mineral rust fleck
                else:
                    col = sn[5] if x < 13 else sn[4]
            elif y == 21:
                col = cr[4] if 9 <= x <= 16 else sn[5]  # mineral-crusted front lip
            else:
                # Chiseled stone pedestal column front
                if y == 22:
                    col = ib[1]  # bowl overhang shadow
                elif x < 11:
                    col = sn[4]
                elif x > 15:
                    col = ib[2]
                else:
                    col = sn[3]
            c.set(x, y, col)

    # Moss tufts around pedestal foot
    for mx, my in ((7, 27), (8, 27), (17, 27), (18, 26)):
        c.set(mx, my, ms[3] if my == 26 else ms[2])

    # Clear Warm Mineral Spring Water Inside Stone Bowl (x: 7..18, y: 16..19)
    c.ellipse_fill(12.5, 17.6, 5.6, 2.0, ib[2])
    c.ellipse_fill(12.5, 17.8, 5.0, 1.6, tl[4])
    c.ellipse_fill(12.5, 18.0, 4.0, 1.2, gl[5])

    # Protruding Brass Drinking Spout & Glistening Warm Trickling Stream (x: 12..14, y: 10..18)
    c.rect(12, 10, 14, 12, yl[2])
    c.hline(12, 14, 10, yl[4])
    c.set(13, 11, yl[5])
    # Trickling warm mineral stream into center of bowl + concentric white ripple
    for wy in range(12, 18):
        c.set(13, wy, wh[6] if wy % 2 == 0 else gl[6])
    c.hline(11, 15, 18, wh[6])
    c.set(10, 17, gl[6])
    c.set(16, 17, gl[6])

    # Gentle warm steam wisp rising from drinking bowl
    draw_steam_wisp(c, 9, 15, height=7, phase=1)
    draw_steam_wisp(c, 16, 14, height=6, phase=3)

    c.save("jp-j06-onsen-drink-fount")


# ---------------------------------------------------------------------------
# 8. jp-j06-onsen-stone-bridge (64x32, 4x2, Class A)
#    Iconic Ginzan/Shima-Onsen nostalgic arched vermilion-railed timber
#    bridge spanning a steaming mountain river with brass lamp finials
# ---------------------------------------------------------------------------
def gen_onsen_stone_bridge() -> None:
    c = Canvas(64, 32)
    kr = PAL["kuro"]
    sn = PAL["stone"]
    fg = PAL["flagstone"]
    ib = PAL["ibushi"]
    ms = PAL["moss"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    rd = PAL["red"]
    ak = PAL["aka"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]

    # --- 1) Steaming Mountain Onsen River Channel Flowing North-to-South (x: 9..54, y: 0..31) ---
    for y in range(0, 32):
        for x in range(9, 55):
            if x in (9, 10, 53, 54):
                col = ib[1] if (x + y) % 2 == 0 else tl[1]
            elif 20 <= y <= 25:
                # Deep shaded water underneath the bridge arch
                col = tl[2] if (x + y * 3) % 5 != 0 else tl[1]
            else:
                # Natural horizontal mountain-stream ripples (no diagonal stripe modulo!)
                h_hash = ((x // 4) * 7 + y * 13) % 9
                if h_hash == 0 and 15 <= x <= 48:
                    col = gl[6]
                elif h_hash in (1, 4):
                    col = tl[4]
                elif h_hash == 2:
                    col = gl[5]
                else:
                    col = tl[3]
            c.set(x, y, col)
    # Crisp horizontal whitewater foam riffles above and below the bridge
    for rx0, rx1, ry, rcol in (
        (16, 22, 1, wh[6]), (35, 42, 2, wh[6]), (23, 30, 3, gl[6]), (44, 49, 4, cw[5]),
        (18, 25, 27, gl[6]), (33, 41, 28, wh[6]), (21, 28, 29, wh[6]), (38, 46, 30, cw[5]), (26, 35, 31, gl[6]),
    ):
        c.hline(rx0, rx1, ry, rcol)

    # --- 2) Left & Right Dressed Ashlar Stone Bridge Abutments (x: 0..10 & x: 53..63, y: 5..29) ---
    for ax0, ax1 in ((0, 10), (53, 63)):
        c.rect(ax0, 6, ax1, 29, kr[1])
        # 3/4 Top granite approach apron (y: 7..19)
        for y in range(7, 20):
            for x in range(ax0, ax1 + 1):
                if x in (ax0, ax1) and ((ax0 == 0 and x == 10) or (ax0 == 53 and x == 53)):
                    col = kr[1]
                elif (x + y * 2) % 6 == 0:
                    col = fg[2]
                else:
                    col = sn[5] if y < 14 else sn[4]
                c.set(x, y, col)
        # Front vertical ashlar stone wing-wall (y: 20..28)
        c.hline(ax0, ax1, 20, sn[6])
        for y in range(21, 29):
            for x in range(ax0, ax1 + 1):
                if (y - 21) % 3 == 0 or (x + (y // 3) * 3) % 5 == 0:
                    col = ib[1]
                else:
                    col = sn[3] if x < ax0 + 6 else sn[2]
                c.set(x, y, col)
        # Moss patches along wet river abutment base
        c.set(ax1 if ax0 == 0 else ax0, 27, ms[3])
        c.set(ax1 if ax0 == 0 else ax0, 28, ms[2])

    # --- Gentle Arch Offset Helper across Bridge Span x: 2..61 ---
    def arch_dy(x: int) -> int:
        # Center (x: 24..39) is highest (dy=0); curves smoothly down by +1..+3 toward abutments
        dist = abs(x - 31.5) / 30.0
        return int(round(dist * dist * 3.0))

    # --- 3) Back Vermilion Lacquer Railing & Brass Giboshi Finials ---
    for x in range(3, 61):
        dy = arch_dy(x)
        # Top vermilion handrail (2px: top highlight + red face)
        c.set(x, 4 + dy, ak[5])
        c.set(x, 5 + dy, rd[3])
        # Middle horizontal vermilion rail
        c.set(x, 7 + dy, rd[2])
        # Bottom sill beam
        c.set(x, 9 + dy, rd[1])
        # Vertical balusters every 3px
        if x % 3 == 0:
            c.vline(x, 6 + dy, 8 + dy, rd[3])
            c.vline(x + 1, 6 + dy, 8 + dy, rd[1])

    # 4 Main Back Newel Posts with Gleaming Brass/Warm-Lit Giboshi Finials (x: 6, 22, 41, 57)
    newel_xs = (6, 22, 41, 57)
    for nx in newel_xs:
        dy = arch_dy(nx)
        c.rect(nx, 3 + dy, nx + 1, 9 + dy, rd[2])
        c.vline(nx, 3 + dy, 9 + dy, rd[4])
        # Brass giboshi onion-bud lamp finial cap!
        c.rect(nx, 1 + dy, nx + 1, 2 + dy, yl[4])
        c.set(nx, 1 + dy, yl[5])
        c.set(nx + 1, 2 + dy, og[3])

    # --- 4) Wide 3/4 Arched Cedar Timber Bridge Deck Walkway (9px deep Class A top surface!) ---
    for x in range(2, 62):
        dy = arch_dy(x)
        y0, y1 = 10 + dy, 18 + dy
        is_plank_seam = (x % 3 == 0)
        for y in range(y0, y1 + 1):
            if y == y0:
                col = dw[2]  # back railing cast shadow onto deck edge
            elif is_plank_seam:
                col = wd[3]
            elif 13 + dy <= y <= 16 + dy:
                # Worn sunlit central walkway path
                col = cd[5] if (x + y) % 5 != 0 else cd[6]
            else:
                col = cd[4]
            c.set(x, y, col)

    # --- 5) Arched Underside Timber & Vermilion Bridge Spandrel Girder over River ---
    for x in range(4, 60):
        dy = arch_dy(x)
        # Curved underside arch rises higher in center (revealing river underneath!)
        arch_bottom = 22 + int(round(((abs(x - 31.5) / 28.0) ** 2) * 4.0))
        c.set(x, 19 + dy, dw[1])  # deck overhang shadow
        c.set(x, 20 + dy, rd[3])  # vermilion outer fascia trim beam
        c.set(x, 21 + dy, rd[1])
        for gy in range(22 + dy, max(22 + dy, arch_bottom + 1)):
            if gy < 30:
                c.set(x, gy, dw[2] if gy < arch_bottom else kr[0])

    # --- 6) Front Vermilion Lacquer Railing & Shining Brass Giboshi Finials (foreground 3/4 layer!) ---
    for x in range(3, 61):
        dy = arch_dy(x)
        # Vertical balusters first (so deck peeks cleanly between balusters!)
        if x % 3 == 0:
            c.vline(x, 15 + dy, 18 + dy, rd[3])
            c.vline(x + 1, 15 + dy, 18 + dy, rd[1])
        # Top vermilion handrail (2px: bright 3/4 top + rich crimson front)
        c.set(x, 13 + dy, ak[5])
        c.set(x, 14 + dy, rd[3])
        # Middle rail & bottom curb beam
        c.set(x, 16 + dy, rd[2])
        c.set(x, 18 + dy, rd[4])

    for nx in newel_xs:
        dy = arch_dy(nx)
        c.rect(nx, 12 + dy, nx + 1, 19 + dy, rd[2])
        c.vline(nx, 12 + dy, 19 + dy, rd[4])
        # Shining golden-brass giboshi finial cap with tiny white specular glint
        c.rect(nx, 10 + dy, nx + 1, 11 + dy, yl[4])
        c.set(nx, 10 + dy, wh[6])
        c.set(nx + 1, 10 + dy, yl[5])
        c.set(nx + 1, 11 + dy, og[4])

    # Subtle river-steam wisps rising from the hot mountain stream below the bridge!
    draw_steam_wisp(c, 16, 28, height=5, phase=0)
    draw_steam_wisp(c, 47, 29, height=5, phase=3)

    c.save("jp-j06-onsen-stone-bridge")


# ---------------------------------------------------------------------------
# 9. jp-j06-gaslamp-ginzan (16x64, 1x4, Class C)
#    Romantic Taisho-era Ginzan-Onsen dark cast-iron street gaslamp crowned
#    with a hexagonal warm amber glowing glass lantern
# ---------------------------------------------------------------------------
def gen_gaslamp_ginzan() -> None:
    c = Canvas(16, 64)
    kr = PAL["kuro"]
    st = PAL["steel"]
    ib = PAL["ibushi"]
    sn = PAL["stone"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]
    wh = PAL["white"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    rd = PAL["red"]

    # Ground cast shadow at bottom-right
    c.rect(5, 61, 14, 63, kr[0])
    c.rect(12, 58, 14, 61, kr[0])

    # --- 1) Carved Granite Curb Plinth Block (x: 3..12, y: 57..61) ---
    c.rect(3, 57, 12, 61, kr[1])
    # 3/4 Top stone plinth plane (y: 57..58) + front face (y: 59..60)
    c.hline(4, 11, 57, sn[6])
    c.hline(4, 11, 58, sn[5])
    c.hline(4, 11, 59, sn[3])
    c.hline(4, 11, 60, sn[2])
    c.set(11, 59, ib[1])
    c.set(11, 60, ib[1])

    # --- 2) Ornate Fluted Taisho Cast-Iron Bell Pedestal (x: 4..11, y: 46..57) ---
    # Wide lower iron base flange (x: 4..11, y: 54..57)
    for y in range(54, 58):
        c.hline(4, 11, y, kr[1])
        c.set(5, y, st[2])
        c.set(6, y, st[3] if y == 54 else kr[3])
        c.set(7, y, kr[2])
        c.set(8, y, kr[2])
    c.hline(4, 11, 54, st[3])  # decorative molding ring

    # Tapered octagonal cast-iron pedestal waist (x: 5..10, y: 46..53)
    for y in range(46, 54):
        c.set(5, y, kr[1])
        c.set(6, y, st[3] if y % 2 == 0 else kr[4])  # fluted vertical highlight
        c.set(7, y, kr[3])
        c.set(8, y, kr[2])
        c.set(9, y, kr[1])
        c.set(10, y, kr[0])
    # Pedestal capital ring (y: 46..47)
    c.hline(4, 11, 46, st[3])
    c.hline(5, 10, 47, kr[2])

    # --- 3) Slender Cylindrical Cast-Iron Post Column (x: 6..9, y: 20..45) ---
    for y in range(20, 46):
        c.set(6, y, kr[1])
        c.set(7, y, st[4] if y % 5 != 0 else st[3])  # crisp cylindrical metallic highlight
        c.set(8, y, kr[3])
        c.set(9, y, kr[0])

    # Decorative cast-iron node rings along shaft
    for ry in (36, 28):
        c.hline(5, 10, ry, st[3])
        c.hline(5, 10, ry + 1, kr[1])

    # Tiny nostalgic Ginzan wooden town-crest plaque mounted on post (x: 9..12, y: 29..35)
    c.rect(9, 29, 12, 35, dw[1])
    c.rect(10, 30, 11, 34, cd[5])
    c.set(10, 31, rd[3])
    c.set(10, 33, dw[2])

    # --- 4) Vintage Gas-Lamplighter Horizontal Crossbar Ladder Rest (x: 2..13, y: 22..23) ---
    c.hline(2, 13, 22, st[3])
    c.hline(2, 13, 23, kr[1])
    # Ornamental ball finials at both ends of crossbar
    for fx in (1, 14):
        c.set(fx, 22, st[4])
        c.set(fx, 23, kr[2])
        c.set(fx, 21, kr[2])

    # Scrolled wrought-iron C-brackets cradling the lantern base (x: 4..11, y: 18..21)
    c.set(4, 19, kr[2])
    c.set(5, 20, st[2])
    c.set(11, 19, kr[1])
    c.set(10, 20, kr[2])
    c.hline(5, 10, 19, st[3])
    c.hline(6, 9, 20, kr[2])

    # --- 5) Romantic Hexagonal Warm Amber Glowing Glass Lantern (x: 2..13, y: 1..18) ---
    # Top iron spire finial (y: 1..3)
    c.vline(7, 1, 3, st[4])
    c.vline(8, 2, 3, kr[2])
    # Smoke vent crown cap (x: 5..10, y: 4)
    c.hline(5, 10, 4, st[3])

    # Hexagonal Pagoda-Sloped Cast-Iron Lantern Roof (y: 5..8)
    c.hline(4, 11, 5, kr[2])
    c.set(5, 5, st[4])
    c.set(6, 5, st[3])
    c.hline(3, 12, 6, kr[2])
    c.set(4, 6, st[4])
    c.set(5, 6, st[3])
    c.set(7, 6, kr[3])
    # Flared hexagonal eave overhang with tiny corner drip finials (x: 2..13, y: 7..8)
    c.hline(2, 13, 7, st[3])
    c.set(2, 7, st[4])
    c.set(13, 7, kr[1])
    c.hline(2, 13, 8, kr[1])
    c.set(2, 9, kr[2])
    c.set(13, 9, kr[0])

    # 3-Faceted Hexagonal Glowing Amber Glass Housing (x: 3..12, y: 9..17)
    # Slightly tapered hexagonal glass cage: y 9..14 width x:3..12, y 15..17 tapers to x:4..11
    for y in range(9, 16):
        # Warm glowing glass interior across 3 facets
        for x in range(4, 12):
            if 7 <= x <= 8 and 11 <= y <= 13:
                col = wh[6]       # incandescent white-hot gas mantle core!
            elif 6 <= x <= 9 and 10 <= y <= 14:
                col = yl[5]       # bright golden-yellow mantle halo
            elif y == 9 or y == 15:
                col = og[4]       # warm amber top/bottom glow
            else:
                col = yl[4] if x < 8 else og[5]
            c.set(x, y, col)
        # Crisp dark iron hexagonal vertical mullions separating the 3 glass panes (x = 3, 6, 9, 12)
        c.set(3, y, kr[2])
        c.set(6, y, kr[2] if y != 12 else og[3])  # warm light wrapping slightly across front mullion!
        c.set(9, y, kr[1] if y != 12 else og[2])
        c.set(12, y, kr[0])

    # Lower tapered hexagonal lantern cradle (y: 16..18)
    c.hline(4, 11, 16, og[3])  # amber reflection on bottom brass/iron rim
    c.set(4, 16, kr[2])
    c.set(11, 16, kr[1])
    c.hline(4, 11, 17, st[2])
    c.hline(5, 10, 18, kr[1])
    c.set(6, 18, st[3])

    c.save("jp-j06-gaslamp-ginzan")


# ---------------------------------------------------------------------------
# 10. jp-j06-onsen-monkey-rock (32x32, 2x2, Class C)
#     Heartwarming Nagano Jigokudani snow-monkey vignette: rosy-faced
#     Japanese macaque soaking blissfully in a tiny steaming snowy mineral
#     rock pool (animal vignette, NO human people)
# ---------------------------------------------------------------------------
def gen_onsen_monkey_rock() -> None:
    c = Canvas(32, 32)
    kr = PAL["kuro"]
    tl = PAL["teal"]
    gl = PAL["glass"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    kn = PAL["kinari"]
    cr = PAL["cream"]
    sn = PAL["stone"]
    pk = PAL["pink"]
    rd = PAL["red"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]

    # Ground shadow under snowy rock ring
    c.ellipse_fill(16.5, 25.0, 14.0, 5.8, kr[0])

    # --- Back Arc of Snow-Crowned Volcanic Boulders (y: 5..16) ---
    draw_volcanic_rock(c, 15, 8, 6, 3, 4, "ibushi", 11, snow_cap=True)
    draw_volcanic_rock(c, 8, 10, 5, 3, 4, "kuro", 12, snow_cap=True)
    draw_volcanic_rock(c, 23, 10, 5, 3, 4, "stone", 13, snow_cap=True)
    draw_volcanic_rock(c, 5, 15, 4, 3, 4, "ibushi", 14, snow_cap=True)
    draw_volcanic_rock(c, 26, 15, 4, 3, 4, "kuro", 15, snow_cap=True)

    # --- Steaming Milky-Turquoise Hot-Spring Pool Cavity (x: 6..25, y: 12..23) ---
    c.ellipse_fill(15.5, 17.2, 10.0, 5.0, kr[1])   # wet dark rock inner wall
    c.ellipse_fill(15.5, 18.0, 9.4, 4.3, tl[3])    # deep warm mineral water
    c.ellipse_fill(15.5, 18.4, 8.3, 3.6, tl[4])
    c.ellipse_fill(15.5, 18.7, 6.8, 2.8, gl[5])
    # Shimmering warm water ripples
    c.hline(8, 11, 18, gl[6])
    c.hline(20, 23, 19, cw[5])

    # --- Blissfully Soaking Japanese Snow Monkey (Macaque) in Center of Pool (x: 9..22, y: 8..20) ---
    er = PAL["earth"]
    # Submerged wet warm-taupe furry shoulders & back (x: 11..20, y: 16..20) — contrasts clearly against white snow!
    c.ellipse_fill(15.5, 18.2, 4.9, 2.5, wd[2])
    c.ellipse_fill(15.5, 17.6, 4.3, 2.0, er[2])
    c.hline(13, 18, 16, er[4])
    # Waterline ripple hugging the monkey's chest & shoulders!
    c.hline(11, 20, 19, wh[6])
    c.hline(10, 21, 20, gl[6])

    # Relaxed furry left arm draped blissfully onto the side rock ledge (x: 8..11, y: 16..18)
    c.rect(9, 16, 11, 17, er[2])
    c.set(9, 16, er[4])
    c.set(8, 17, pk[4])  # tiny rosy monkey hand resting on stone!

    # Fluffy Winter-Fur Macaque Head & Rounded Ears (x: 10..21, y: 8..16)
    # Rounded side ears peeking through warm brown-taupe winter fur
    c.rect(10, 12, 11, 13, pk[3])
    c.rect(20, 12, 21, 13, pk[2])
    # Thick fluffy brown-taupe winter fur hood around head (strong contrast against snowy back rocks!)
    c.ellipse_fill(15.5, 12.5, 4.7, 4.0, wd[2])
    c.ellipse_fill(15.3, 12.2, 4.1, 3.5, er[3])
    c.hline(13, 17, 9, er[5])  # sunlit fluffy fur crown
    c.set(12, 10, er[4])
    c.set(18, 10, er[4])
    # Adorable tiny white snow clump resting right on top of the monkey's taupe head!!
    c.hline(14, 16, 8, wh[6])
    c.set(15, 7, wh[6])
    c.set(17, 8, cw[4])

    # Iconic Rosy-Crimson Heart-Shaped Macaque Face (x: 13..18, y: 11..15)
    c.rect(13, 11, 18, 14, pk[4])
    c.hline(14, 17, 15, pk[3])
    c.set(15, 11, er[3])  # subtle center fur widow's-peak brow (heart-shaped macaque face!)
    # Warm flushed rosy cheeks
    c.set(13, 13, rd[4])
    c.set(18, 13, rd[4])
    # Blissfully closed peaceful eyes (serene sleeping slits)
    c.set(13, 12, dw[1])
    c.set(14, 12, dw[1])
    c.set(17, 12, dw[1])
    c.set(18, 12, dw[1])
    # Tiny relaxed muzzle & content smile detail
    c.hline(15, 16, 13, pk[5])
    c.hline(15, 16, 14, rd[3])

    # --- Front Arc of Snow-Pillow Boulders Framing the Pool (3/4 foreground depth, y: 19..29) ---
    draw_volcanic_rock(c, 6, 20, 4, 3, 5, "kuro", 16, snow_cap=True)
    draw_volcanic_rock(c, 25, 20, 4, 3, 5, "ibushi", 17, snow_cap=True)
    draw_volcanic_rock(c, 11, 22, 5, 2, 5, "stone", 18, snow_cap=True)
    draw_volcanic_rock(c, 20, 22, 5, 2, 5, "kuro", 19, snow_cap=True)
    draw_volcanic_rock(c, 15, 23, 4, 2, 5, "ibushi", 20, snow_cap=True)

    # Curling winter hot-spring steam wisps rising beside the monkey
    draw_steam_wisp(c, 8, 15, height=9, phase=1)
    draw_steam_wisp(c, 23, 15, height=9, phase=4)

    c.save("jp-j06-onsen-monkey-rock")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet with 1x Thumbnails & Labels
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j06-ashiyu-footbath", 4, 3, "A"),
    ("jp-j06-onsen-tamago-pot", 2, 2, "C"),
    ("jp-j06-onsen-manju-steam", 3, 2, "A"),
    ("jp-j06-yubatake-trough", 4, 2, "A"),
    ("jp-j06-onsen-steam-vent", 2, 2, "C"),
    ("jp-j06-onsen-mark-sign", 2, 3, "B"),
    ("jp-j06-onsen-drink-fount", 2, 2, "C"),
    ("jp-j06-onsen-stone-bridge", 4, 2, "A"),
    ("jp-j06-gaslamp-ginzan", 1, 4, "C"),
    ("jp-j06-onsen-monkey-rock", 2, 2, "C"),
]


def build_preview_4x() -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 300, 336
    header_h = 44
    scale = 4

    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J06 Onsen, Ryokan & Sento - Batch j06_b04 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ashiyu_footbath()
    gen_onsen_tamago_pot()
    gen_onsen_manju_steam()
    gen_yubatake_trough()
    gen_onsen_steam_vent()
    gen_onsen_mark_sign()
    gen_onsen_drink_fount()
    gen_onsen_stone_bridge()
    gen_gaslamp_ginzan()
    gen_onsen_monkey_rock()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
