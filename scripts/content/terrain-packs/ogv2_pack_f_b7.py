#!/usr/bin/env python3
"""OGv2 Pack F Batch 7 — 4 Medieval / Ancient Village Centerpiece Props.

Pure 1-Pass Carbon Medium pixel-art generator locked 100% to
`harness/object-gen-v2/palettes/fable-city.json`:
  1. merchant-cart    (48x32, 3x2) — Handcrafted medieval timber trade wagon
  2. stone-well       (32x32, 2x2) — Mossy fieldstone town well with shingle canopy
  3. market-stall     (48x32, 3x2) — Striped crimson-and-cream merchant awning stall
  4. barrel-crate-set (32x32, 2x2) — Clustered oak ale barrels, braced crates & hemp rope

Verifies every output PNG via `objectgen_v2.palette.load_palette` +
`verify_sprite(..., forbid_pure_black=True)` (`pv=0 av=0 black=0`, 25..55 colors)
and renders a 4x QA contact sheet to `_qa_b7_4x.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2" / "src"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PACK_DIR = (
    ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_f_props"
)
QA_SHEET_PATH = PACK_DIR / "_qa_b7_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[y][x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: RGBA
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.p(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [c for row in self.px for c in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. merchant-cart (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_merchant_cart() -> Image.Image:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    st = R["straw"]
    cr = R["cream"]
    soil = R["soil"]
    red = R["red"]
    mp = R["maple"]
    mid = R["midori"]

    # Grounded opaque cast shadow (SE offset under wagon bed, wheels & shafts)
    c.ellipse_fill(20.0, 27.8, 16.2, 2.8, asph[1])
    c.ellipse_fill(19.5, 27.5, 13.8, 2.1, kuro[0])
    c.ellipse_fill(12.0, 28.6, 6.2, 2.0, asph[0])
    c.ellipse_fill(28.5, 28.3, 5.4, 1.9, asph[0])
    # Cast shadow trail beneath pull shafts
    for x in range(34, 46):
        sy = 27 + (x - 34) // 7
        c.p(x, min(30, sy), asph[1])
        if x < 43:
            c.p(x, min(30, sy - 1), asph[0])

    # Far-side background wheels peeking behind undercarriage for 3/4 depth
    for fx, fr in ((14, 4.4), (30, 3.8)):
        for y in range(20, 27):
            for x in range(fx - 5, fx + 6):
                d = math.hypot(x - fx, y - 22.0)
                if fr - 1.3 <= d <= fr:
                    c.p(x, y, stl[1] if y < 24 else kuro[1])
                elif abs(x - fx) <= 1 and abs(y - 22) <= 2:
                    c.p(x, y, dw[1])

    # Back sideboard upper rail (3/4 far rim visible behind cargo)
    c.hline(5, 33, 6, dw[2])
    c.hline(5, 33, 7, wd[4])
    c.hline(5, 33, 8, wd[2])
    c.p(4, 7, dw[1])
    c.p(34, 7, dw[1])

    # --- Cargo heaped inside wagon bed ---
    # 1) Rear-left plump tied burlap grain sack (x=6..15, y=4..14)
    for y in range(5, 15):
        for x in range(6, 16):
            nx = (x - 10.6) / 4.8
            ny = (y - 9.8) / 4.6
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 > 0.78:
                    col = soil[1] if (nx + ny) > 0.1 else st[1]
                else:
                    light = -0.55 * nx - 0.65 * ny
                    weave = ((x * 3 + y * 5) % 4 == 0)
                    if light > 0.35:
                        col = cr[5] if not weave else st[4]
                    elif light > 0.05:
                        col = st[4] if not weave else st[3]
                    elif light > -0.25:
                        col = st[3] if not weave else soil[3]
                    else:
                        col = st[2] if not weave else st[1]
                c.p(x, y, col)
    # Sack tied neck tuft & crimson cord at top-left (connected smoothly to sack shoulder)
    c.hline(8, 12, 5, st[3])
    c.p(9, 5, cr[4])
    c.p(10, 5, st[4])
    c.hline(9, 11, 4, mp[3])
    c.p(10, 4, red[4])
    c.p(8, 4, soil[1])
    c.p(12, 4, soil[1])
    c.hline(9, 11, 3, st[4])
    c.p(9, 2, cr[5])
    c.p(10, 3, cr[5])
    c.p(11, 2, st[3])
    # Pleat creases radiating from tie
    c.p(9, 6, st[2])
    c.p(10, 7, st[2])
    c.p(11, 6, soil[2])

    # 2) Center-tall bulging grain sack overlapping slightly forward (x=14..23, y=3..14)
    for y in range(4, 15):
        for x in range(14, 24):
            nx = (x - 18.6) / 4.9
            ny = (y - 9.2) / 5.0
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 > 0.80:
                    col = soil[0] if nx < -0.5 else (soil[1] if (nx + ny) > 0.15 else st[1])
                else:
                    light = -0.55 * nx - 0.60 * ny
                    weave = ((x + y * 2) % 3 == 0)
                    if light > 0.36:
                        col = cr[5] if not weave else cr[4]
                    elif light > 0.06:
                        col = cr[4] if not weave else st[4]
                    elif light > -0.25:
                        col = st[3] if not weave else st[2]
                    else:
                        col = soil[2] if not weave else st[1]
                c.p(x, y, col)
    # Neck tie & ears for center sack (connected smoothly to sack shoulder at y=4)
    c.hline(16, 20, 4, st[3])
    c.p(17, 4, cr[5])
    c.p(18, 4, cr[4])
    c.hline(17, 19, 3, mp[2])
    c.p(18, 3, red[3])
    c.p(16, 3, soil[1])
    c.p(20, 3, soil[1])
    c.hline(17, 20, 2, st[4])
    c.p(17, 1, cr[5])
    c.p(18, 2, cr[5])
    c.p(19, 1, st[4])
    c.p(20, 2, st[2])
    c.p(17, 5, st[2])
    c.p(19, 5, soil[2])
    c.p(18, 6, st[2])

    # 3) Wrapped sage-green cloth/herb bundle tucked mid-front (x=20..25, y=8..14)
    for y in range(8, 14):
        for x in range(20, 26):
            nx = (x - 22.5) / 2.9
            ny = (y - 11.0) / 2.8
            if nx * nx + ny * ny <= 1.0:
                if y == 8 or x == 21:
                    c.p(x, y, mid[5])
                elif x >= 24 or y >= 12:
                    c.p(x, y, mid[2])
                else:
                    c.p(x, y, mid[4] if (x + y) % 2 == 0 else mid[3])
    # Twine cross-tie on green parcel
    c.vline(22, 8, 13, st[4])
    c.hline(20, 25, 10, st[3])

    # 4) Miniature horizontal oak wine cask at front-right of bed (x=24..33, y=5..13)
    for y in range(5, 14):
        arch = 1 if 7 <= y <= 11 else 0
        for x in range(24 - arch, 33):
            if y == 5:
                col = dw[1] if x in (24, 32) else cha[5]
            elif y == 6:
                col = cha[6] if x < 29 else cha[4]
            elif y in (7, 8):
                col = cha[5] if x < 28 else cha[4]
            elif y in (9, 10):
                col = cha[4] if x < 29 else cha[3]
            elif y == 11:
                col = cha[3] if x < 29 else cha[2]
            else:
                col = dw[2]
            c.p(x, y, col)
    # Iron hoops on miniature wine cask
    for hx in (26, 30):
        c.vline(hx, 5, 12, stl[2])
        c.p(hx, 6, stl[5])
        c.p(hx, 7, stl[4])
        c.p(hx, 11, stl[1])
    # Elliptical 3/4 cask head on right end (x=31..33, y=6..12)
    for y in range(6, 13):
        c.p(32, y, cha[3] if 7 <= y <= 11 else dw[1])
        if 7 <= y <= 11:
            c.p(33, y, dw[1])
            c.p(31, y, dw[2] if y in (7, 11) else cha[4])
    # Crimson wine-stained bung plug
    c.p(28, 7, red[3])
    c.p(28, 8, mp[2])

    # --- Twin curved wooden pull shafts (far shaft drawn before near body) ---
    far_pts = [
        (34, 14), (35, 14), (36, 15), (37, 15), (38, 15), (39, 16),
        (40, 16), (41, 16), (42, 16), (43, 16), (44, 15), (45, 15),
    ]
    for sx, sy in far_pts:
        c.p(sx, sy - 1, dw[1])
        c.p(sx, sy, wd[4] if sx < 41 else cd[4])
        c.p(sx, sy + 1, dw[2])
    # Far iron hitch ring
    c.p(45, 14, stl[4])
    c.p(46, 15, stl[2])
    c.p(45, 16, stl[1])

    # --- Slatted timber wagon body (x=3..35, y=11..22) ---
    # Tailgate left edge thickness (x=3..4, y=10..21) showing 3/4 angle
    c.vline(3, 10, 20, dw[0])
    c.vline(4, 10, 20, wd[4])
    c.p(4, 10, cd[5])

    # Front right angled headboard (x=33..35, y=9..20)
    c.vline(34, 9, 20, wd[3])
    c.vline(35, 10, 20, dw[1])
    c.p(33, 9, cd[5])
    c.p(34, 9, cd[4])
    for y in (12, 15, 18):
        c.p(34, y, dw[2])

    # Horizontal slatted sideboards (3 slats with recessed dark gaps showing cargo hints)
    # Top cap rail (y=11..12)
    c.hline(4, 33, 11, dw[1])
    for x in range(5, 33):
        c.p(x, 12, cd[5] if (x % 7 != 0) else cd[4])
    # Slat 1 (y=13..14), gap y=15, Slat 2 (y=16..17), gap y=18, Slat 3 (y=19..20)
    for x in range(5, 33):
        grain = (x * 5) % 7
        c.p(x, 13, cd[4] if grain < 4 else wd[5])
        c.p(x, 14, wd[4] if grain < 5 else wd[3])
        # Gap 1: burlap peek in middle, dark shadow elsewhere
        c.p(x, 15, st[2] if 8 <= x <= 22 and x % 2 == 0 else dw[1])
        c.p(x, 16, wd[5] if grain < 3 else wd[4])
        c.p(x, 17, wd[3] if grain < 5 else wd[2])
        # Gap 2
        c.p(x, 18, dw[0] if x % 3 == 0 else dw[1])
        c.p(x, 19, wd[4] if grain < 3 else wd[3])
        c.p(x, 20, wd[2])

    # Vertical wooden side stakes (x=12, 20, 27) breaking up horizontal slats
    for sx in (12, 20, 27):
        c.p(sx, 11, cd[5])
        for sy in range(12, 21):
            c.p(sx, sy, cd[4] if sy < 16 else wd[4])
            c.p(sx + 1, sy, dw[2] if sy > 13 else wd[3])

    # Heavy chassis sill & undercarriage axle beam (y=21..23, x=5..34)
    c.hline(4, 34, 21, dw[0])
    for x in range(6, 33):
        c.p(x, 22, dw[3] if x < 24 else dw[2])
        if 15 <= x <= 23:
            c.p(x, 23, dw[1])

    # Wrought-iron corner straps & riveted brackets (left corner x=4..6, center x=19..20, right x=32..34)
    for bx in (5, 32):
        for by in range(11, 22):
            c.p(bx, by, stl[3] if by < 16 else stl[2])
        c.p(bx, 12, stl[5])  # top rivet highlight
        c.p(bx, 16, stl[5])  # mid rivet highlight
        c.p(bx, 20, stl[4])  # bottom rivet
    # Horizontal iron corner strap ears
    c.hline(5, 7, 12, stl[4])
    c.hline(5, 7, 20, stl[2])
    c.hline(30, 33, 12, stl[4])
    c.hline(30, 33, 20, stl[2])
    c.p(7, 12, stl[5])
    c.p(30, 12, stl[5])

    # Hanging coiled hemp rope loop on side hook (x=16..18, y=14..20)
    c.p(17, 13, stl[4])
    for ry, rx0, rx1 in ((14, 16, 18), (15, 15, 18), (16, 15, 19), (17, 15, 19), (18, 16, 18), (19, 16, 18)):
        for rx in range(rx0, rx1 + 1):
            is_inner = (rx in (17,) and 15 <= ry <= 17)
            if is_inner:
                c.p(rx, ry, dw[1])
            else:
                c.p(rx, ry, cr[4] if (rx + ry) % 2 == 0 and ry < 17 else st[3])
    c.p(17, 20, st[2])

    # Singletree wooden crossbar joining the twin pull shafts (x=35..36, y=15..21)
    for y in range(15, 22):
        c.p(35, y, dw[2])
        c.p(36, y, cd[4] if y < 18 else wd[3])
    c.p(36, 15, stl[4])
    c.p(36, 21, stl[3])

    # Near foreground curved wooden pull shaft (x=33..46, y=19..22)
    near_pts = [
        (33, 20), (34, 20), (35, 20), (36, 21), (37, 21), (38, 21), (39, 22),
        (40, 22), (41, 22), (42, 22), (43, 22), (44, 21), (45, 21),
    ]
    for sx, sy in near_pts:
        c.p(sx, sy - 1, dw[1])
        c.p(sx, sy, cd[5] if sx < 39 else cd[4])
        c.p(sx, sy + 1, wd[3])
        c.p(sx, sy + 2, dw[0])
    # Forged iron draft tip & ring on near shaft (x=45..46, y=20..22)
    c.p(45, 20, stl[5])
    c.p(46, 21, stl[4])
    c.p(46, 22, stl[2])
    c.p(45, 22, stl[1])

    # --- Detailed multi-spoke iron-rimmed wooden wheels ---
    def draw_wheel(cx: int, cy: int, r_outer: float) -> None:
        r_felloe_in = r_outer - 1.9
        # 1) Clear interior hole to dark chassis/shadow or spoke background
        for y in range(int(cy - r_outer - 1), int(cy + r_outer + 2)):
            for x in range(int(cx - r_outer - 1), int(cx + r_outer + 2)):
                d = math.hypot(x - cx, y - cy)
                if d < r_felloe_in:
                    # Keep upper body pixels partially shadowed behind spokes, lower ground shadow
                    if y >= 26:
                        c.p(x, y, kuro[0])
                    elif y >= 22:
                        c.p(x, y, asph[0] if (x + y) % 3 == 0 else (0, 0, 0, 0))
                    else:
                        c.p(x, y, dw[0])

        # 2) 8 radial wooden spokes (cardinal + diagonal)
        spoke_dirs = [
            (0, -1), (0, 1), (-1, 0), (1, 0),
            (-0.72, -0.72), (0.72, -0.72), (-0.72, 0.72), (0.72, 0.72),
        ]
        for dx, dy in spoke_dirs:
            steps = int(r_outer)
            for s in range(1, steps):
                sx = int(round(cx + dx * s))
                sy = int(round(cy + dy * s))
                if math.hypot(sx - cx, sy - cy) < r_outer - 0.9:
                    lit = (dx + dy) < 0
                    c.p(sx, sy, cd[4] if lit else wd[3])

        # 3) Wooden felloe + outer wrought-iron tire rim
        for y in range(int(cy - r_outer - 1), int(cy + r_outer + 2)):
            for x in range(int(cx - r_outer - 1), int(cx + r_outer + 2)):
                d = math.hypot(x - cx, y - cy)
                nw = (x - cx) + (y - cy)
                if r_outer - 0.85 <= d <= r_outer + 0.35:
                    # Iron tire rim
                    if nw < -2.5:
                        col = stl[5] if nw > -6.5 else stl[3]
                    elif nw < 1.5:
                        col = stl[2]
                    else:
                        col = stl[0]
                    c.p(x, y, col)
                elif r_felloe_in <= d < r_outer - 0.85:
                    # Wooden felloe ring
                    if nw < -1.5:
                        col = cd[5] if nw < -4.0 else cd[4]
                    elif nw < 2.0:
                        col = wd[4]
                    else:
                        col = wd[2]
                    c.p(x, y, col)

        # 4) Protruding iron-banded wooden hub
        for hy in range(cy - 1, cy + 2):
            for hx in range(cx - 1, cx + 2):
                if abs(hx - cx) + abs(hy - cy) <= 1:
                    c.p(hx, hy, stl[2])
        c.p(cx - 1, cy, stl[4])
        c.p(cx, cy - 1, stl[5])
        c.p(cx, cy, cd[5])
        c.p(cx + 1, cy, stl[1])

    # Rear large trade wheel (r=5.8 at 11,23) & steerable front wheel (r=4.8 at 28,24)
    draw_wheel(11, 23, 5.7)
    draw_wheel(28, 24, 4.8)

    return c.to_image()


# ---------------------------------------------------------------------------
# 2. stone-well (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_stone_well() -> Image.Image:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    stn = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    moss = R["moss"]
    fol = R["foliage"]
    teal = R["teal"]
    gls = R["glass"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cha = R["cha"]
    rt = R["rooftile"]
    stl = R["steel"]
    st = R["straw"]
    cr = R["cream"]

    # Grounded opaque cast shadow shifted SE
    c.ellipse_fill(16.8, 27.5, 12.6, 3.3, asph[1])
    c.ellipse_fill(16.2, 27.2, 10.6, 2.5, kuro[0])

    # --- Lower cylindrical/octagonal fieldstone masonry wall (x=4..27, y=18..28) ---
    cx, top_cy, bot_cy = 15.5, 18.5, 25.2
    rx = 11.2
    # Course boundaries with subtle curved perspective
    for x in range(4, 28):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        curve = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(top_cy + 1.2 * curve))
        y_bot = int(round(bot_cy + 3.1 * curve))
        for y in range(y_top, y_bot + 1):
            # Course index (3 staggered stone rows)
            rel_y = y - int(round(19.0 + 2.2 * curve))
            course = 0 if rel_y < 2 else (1 if rel_y < 5 else 2)
            # Staggered vertical mortar joints per course
            offset = (0, 3, 1)[course]
            joint_x = ((x + offset) % 5 == 0)
            joint_y = rel_y in (2, 5)
            is_edge = abs(nx) > 0.88 or y == y_bot

            if is_edge:
                col = stn[0] if nx >= 0 else pav[1]
            elif joint_y or joint_x:
                # Mortar crevices + damp moss pockets near bottom/right
                if y >= y_bot - 2 and ((x + y) % 3 == 0):
                    col = moss[1] if nx > 0.2 else moss[2]
                else:
                    col = stn[1] if nx < 0.25 else pav[0]
            else:
                # Individual beveled stone lighting (NW sunlit left -> SE deep shadow right)
                stone_id = ((x + offset) // 5 + course * 7) % 4
                stone_top = rel_y in (0, 3, 6)
                if nx < -0.35:
                    col = stn[6] if (stone_top and stone_id != 2) else (flg[5] if stone_id == 1 else stn[5])
                elif nx < 0.15:
                    col = stn[5] if stone_top else (flg[4] if stone_id % 2 == 0 else stn[4])
                elif nx < 0.55:
                    col = stn[4] if stone_top else (flg[3] if stone_id == 0 else stn[3])
                else:
                    col = stn[2] if stone_top else pav[1]
            c.p(x, y, col)

    # Organic moss clusters creeping up stone base & joints
    moss_patches = [
        (7, 25, moss[3]), (8, 25, moss[4]), (8, 26, moss[2]), (9, 26, fol[3]),
        (13, 27, moss[3]), (14, 27, moss[4]), (14, 28, moss[2]), (15, 27, moss[2]),
        (21, 25, moss[2]), (22, 25, moss[3]), (22, 26, moss[1]), (23, 24, moss[2]),
        (6, 22, moss[3]), (18, 23, moss[3]), (19, 23, moss[2]),
    ]
    for mx, my, mc in moss_patches:
        c.p(mx, my, mc)

    # --- Elliptical beveled coping rim + shimmering blue-green water interior ---
    rim_rx, rim_ry = 11.4, 4.2
    in_rx, in_ry = 7.6, 2.5
    for y in range(14, 24):
        for x in range(4, 28):
            ox = (x - cx) / rim_rx
            oy = (y - top_cy) / rim_ry
            od2 = ox * ox + oy * oy
            ix = (x - cx) / in_rx
            iy = (y - top_cy) / in_ry
            id2 = ix * ix + iy * iy

            if id2 <= 1.0:
                # Interior well shaft: upper-north dark stone shadow lip, lower shimmering water
                if y <= 17 and (y == 16 or x < 12 or x > 20):
                    col = kuro[1] if y == 16 else stn[1]
                else:
                    # Shimmering blue-green water
                    wx = x - 15.5
                    wy = y - 19.0
                    if (x, y) in ((12, 18), (13, 18), (19, 19), (15, 20)):
                        col = gls[6]  # crisp water specular glint
                    elif (x, y) in ((11, 18), (14, 18), (18, 19), (20, 19), (14, 20), (16, 20)):
                        col = teal[5] if (x + y) % 2 == 0 else gls[5]
                    elif wx < -3.5 or y == 17:
                        col = teal[1] if wx < -4.5 else gls[2]
                    elif wy > 0.8:
                        col = teal[3] if (x % 3 != 0) else gls[4]
                    else:
                        col = teal[2] if (x + y) % 2 == 0 else gls[3]
                c.p(x, y, col)
            elif od2 <= 1.0:
                # Beveled radial coping stones around the oval well rim
                ang = math.atan2(y - top_cy, x - cx)
                sector = int(round((ang + math.pi) / (math.pi / 5.0)))
                sector_edge = abs(((ang + math.pi) / (math.pi / 5.0)) - sector) > 0.41

                if od2 > 0.84:
                    # Outer coping bevel outline
                    col = stn[1] if oy < 0 else stn[0]
                elif id2 < 1.32:
                    # Inner lip edge around water shaft
                    col = stn[1] if oy < 0 else stn[5]
                elif sector_edge:
                    col = stn[2] if oy < 0.2 else stn[1]
                else:
                    # Sunlit NW coping stones vs shaded SE stones
                    nw = ox * 0.6 + oy * 0.8
                    alt = (sector % 2 == 0)
                    if nw < -0.25:
                        col = stn[6] if alt else flg[5]
                    elif nw < 0.25:
                        col = stn[5] if alt else flg[4]
                    else:
                        col = stn[4] if alt else stn[3]
                c.p(x, y, col)

    # Tiny moss flecks on coping rim joints
    for mx, my, mc in ((7, 17, moss[4]), (8, 16, moss[3]), (22, 20, moss[3]), (23, 19, moss[4]), (11, 21, moss[4])):
        c.p(mx, my, mc)

    # --- Mortised timber A-frame posts (left x=6..8, right x=23..25, y=8..19) ---
    # Iron base brackets anchored into stone coping
    for bx in (6, 7, 8):
        c.p(bx, 18, stl[2] if bx == 8 else stl[4])
        c.p(bx, 19, stl[1])
    for bx in (23, 24, 25):
        c.p(bx, 18, stl[3] if bx == 23 else stl[1])
        c.p(bx, 19, stl[0])

    for y in range(8, 18):
        # Left post
        c.p(6, y, dw[1])
        c.p(7, y, cd[5] if y < 14 else cd[4])
        c.p(8, y, wd[3])
        # Right post
        c.p(23, y, wd[4] if y < 14 else wd[3])
        c.p(24, y, wd[2])
        c.p(25, y, dw[0])

    # Diagonal timber knee-braces under roof tie-beam
    c.line(8, 11, 11, 8, cd[4])
    c.line(9, 11, 11, 9, wd[3])
    c.line(23, 11, 20, 8, wd[3])
    c.line(22, 11, 20, 9, dw[2])

    # --- Horizontal rope winch spindle + iron crank + hanging oak bucket ---
    # Wooden roller axle (x=9..22, y=11..12)
    c.hline(9, 22, 11, wd[4])
    c.hline(9, 22, 12, dw[2])
    # Tightly wound hemp rope coil wrapped around center of roller (x=12..19, y=10..13)
    for rx in range(12, 20):
        even = (rx % 2 == 0)
        c.p(rx, 10, dw[1])
        c.p(rx, 11, cr[5] if even else st[4])
        c.p(rx, 12, st[4] if even else st[2])
        c.p(rx, 13, st[1] if even else dw[1])
    # Iron axle bearings & S-curved hand crank on right post (x=25..29, y=11..15)
    c.p(8, 12, stl[4])
    c.p(23, 12, stl[3])
    c.p(25, 12, stl[4])
    c.p(26, 12, stl[5])
    c.p(26, 13, stl[3])
    c.p(26, 14, stl[2])
    c.p(27, 14, cd[5])  # wooden crank grip
    c.p(28, 14, cd[4])
    c.p(29, 14, dw[1])

    # Vertical taut rope descending to oak bucket (x=15..16, y=13..15)
    c.p(15, 13, st[4])
    c.p(15, 14, cr[4])
    c.p(16, 14, st[2])
    # Hanging oak bucket (x=13..18, y=15..19) suspended right at the well mouth
    c.p(14, 15, stl[4])  # iron bail handle
    c.p(15, 15, stl[5])
    c.p(16, 15, stl[3])
    c.p(17, 15, stl[2])
    # Bucket top rim with brimming blue-green water
    c.p(13, 16, dw[1])
    c.p(14, 16, cd[5])
    c.p(15, 16, teal[5])
    c.p(16, 16, gls[5])
    c.p(17, 16, wd[3])
    c.p(18, 16, dw[1])
    # Bucket oak staves & iron hoop (y=17..19)
    for by, cols in (
        (17, (dw[1], cd[5], cd[4], wd[4], wd[2], dw[0])),
        (18, (dw[1], stl[4], stl[5], stl[3], stl[2], stl[0])),  # middle iron hoop
        (19, (0, dw[1], wd[4], wd[3], dw[2], 0)),
    ):
        for idx, col in enumerate(cols):
            if col != 0:
                c.p(13 + idx, by, col)

    # --- Pitched weathered shingle roof canopy (x=2..29, y=1..9) ---
    # Under-eave cast shadow across top of A-frame posts (y=8..9)
    c.hline(5, 26, 9, dw[0])
    c.hline(6, 25, 8, dw[1])

    # Ridge beam & iron finials (y=1..2, x=5..26)
    c.p(4, 2, stl[3])
    c.p(27, 2, stl[2])
    c.hline(5, 26, 1, dw[1])
    for x in range(5, 27):
        c.p(x, 2, cd[6] if x < 17 else (cd[5] if x < 23 else cd[4]))

    # Left 3/4 gable end depth (x=2..6, y=3..8) + broad front shingle slope (y=3..8)
    for y in range(3, 9):
        spread = (y - 2) // 2 + 1
        x_left = max(2, 5 - spread)
        x_right = min(29, 26 + spread)
        course = (y - 3) // 2  # 3 overlapping shingle tiers: y=3..4, 5..6, 7..8
        is_lip = (y in (4, 6, 8))
        for x in range(x_left, x_right + 1):
            shingle_w = 3
            stagger = (course * 2) % shingle_w
            seam = ((x + stagger) % shingle_w == 0)
            sh_id = (x + stagger) // shingle_w + course * 5

            if x == x_left:
                col = dw[1]
            elif x == x_right:
                col = dw[0]
            elif x <= x_left + 2 and y < 8:
                # Sunlit left 3/4 gable bargeboard trim
                col = cd[5] if x == x_left + 1 else wd[4]
            elif y == 8 and ((x + 1) % 3 == 0):
                # Scalloped jagged shingle eave tooth notch
                col = dw[0]
            elif seam and not is_lip:
                col = dw[2] if x < 18 else dw[1]
            else:
                # Weathered cedar/cha shingle patina (NW lit -> SE shaded)
                nw_bias = (18 - x) * 0.08 + (5 - y) * 0.12
                warm_tile = (sh_id % 4 == 1)
                if nw_bias > 0.55:
                    col = cha[6] if not is_lip else (cd[4] if warm_tile else cha[5])
                elif nw_bias > 0.0:
                    col = (cd[5] if warm_tile else cha[5]) if not is_lip else cha[4]
                elif nw_bias > -0.55:
                    col = cha[4] if not is_lip else (wd[3] if warm_tile else cha[3])
                else:
                    col = cha[3] if not is_lip else wd[2]
            c.p(x, y, col)

    # Lively green moss flecks settled on damp weathered roof shingles
    roof_moss = [
        (8, 4, moss[4]), (9, 4, moss[5]), (9, 5, moss[3]),
        (15, 3, moss[4]), (16, 3, moss[3]),
        (21, 5, moss[3]), (22, 5, moss[4]), (22, 6, moss[2]), (23, 6, moss[3]),
        (12, 7, moss[3]), (13, 7, fol[4]),
    ]
    for mx, my, mc in roof_moss:
        c.p(mx, my, mc)

    return c.to_image()


# ---------------------------------------------------------------------------
# 3. market-stall (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_market_stall() -> Image.Image:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stl = R["steel"]
    st = R["straw"]
    cr = R["cream"]
    red = R["red"]
    mp = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    fol = R["foliage"]
    moss = R["moss"]
    blu = R["blue"]

    # Grounded opaque cast shadow under counter, posts & side basket
    for y in range(26, 31):
        for x in range(4, 46):
            if y == 26 and 6 <= x <= 43:
                c.p(x, y, kuro[0])
            elif y in (27, 28) and 5 <= x <= 45:
                c.p(x, y, kuro[0] if 7 <= x <= 43 else asph[1])
            elif y == 29 and 6 <= x <= 44:
                c.p(x, y, asph[1] if 8 <= x <= 42 else asph[0])
            elif y == 30 and 10 <= x <= 41:
                c.p(x, y, asph[0])

    # --- Shaded stall interior backdrop & rear mortised posts (y=10..17, x=6..41) ---
    for y in range(10, 18):
        for x in range(7, 41):
            c.p(x, y, dw[0] if y < 13 else dw[1])
    # Rear timber posts (x=8..9 and x=38..39) + rear shelf rail (y=13..14)
    for y in range(10, 17):
        c.p(8, y, dw[3])
        c.p(9, y, dw[2])
        c.p(38, y, dw[2])
        c.p(39, y, dw[1])
    c.hline(9, 38, 14, dw[3])
    c.hline(9, 38, 15, dw[1])

    # Hanging dried herb bunches on rear-left beam (x=11..17, y=10..13)
    for hx in (12, 16):
        c.p(hx, 10, st[4])
        c.p(hx - 1, 11, moss[3])
        c.p(hx, 11, moss[4])
        c.p(hx + 1, 11, moss[2])
        c.p(hx - 1, 12, moss[2])
        c.p(hx, 12, moss[3])
        c.p(hx, 13, moss[2])

    # Rear shelf cloth bolts (x=28..37, y=11..13) for rich 3/4 interior depth
    for x in range(28, 33):
        c.p(x, 11, blu[4] if x < 31 else blu[3])
        c.p(x, 12, blu[2])
    c.p(32, 11, cr[4])  # spiral cloth core end
    for x in range(33, 38):
        c.p(x, 11, yel[4] if x < 36 else yel[3])
        c.p(x, 12, yel[2])
    c.p(37, 11, cr[5])

    # --- Foreground mortised timber posts (left x=5..6, right x=41..42, y=10..28) ---
    for y in range(10, 28):
        # Left post (sunlit NW outer bevel)
        c.p(4, y, dw[0] if y >= 11 else (0, 0, 0, 0))
        c.p(5, y, cd[5] if 13 <= y <= 24 else wd[4])
        c.p(6, y, wd[3] if y >= 13 else dw[2])
        # Right post
        c.p(41, y, wd[4] if 13 <= y <= 23 else wd[3])
        c.p(42, y, wd[2])
        c.p(43, y, dw[0] if y >= 11 else (0, 0, 0, 0))
    # Diagonal mortised knee braces at y=11..14
    c.line(7, 14, 10, 11, wd[4])
    c.line(7, 15, 11, 11, dw[2])
    c.line(40, 14, 37, 11, wd[3])
    c.line(40, 15, 36, 11, dw[1])

    # --- Hanging wrought-iron lantern on right post bracket (x=43..47, y=10..17) ---
    c.hline(43, 46, 10, stl[3])
    c.p(44, 10, stl[5])
    c.p(46, 11, stl[2])
    c.p(45, 11, stl[4])
    # Lantern cap
    c.hline(44, 46, 12, stl[4])
    c.p(45, 12, stl[5])
    # Glowing amber glass chamber (y=13..15)
    for ly in range(13, 16):
        c.p(43, ly, stl[1])
        c.p(44, ly, yel[5] if ly == 14 else org[4])
        c.p(45, ly, cr[6] if ly == 14 else yel[4])
        c.p(46, ly, org[3] if ly != 14 else yel[4])
        c.p(47, ly, stl[0])
    # Lantern base finial
    c.hline(44, 46, 16, stl[2])
    c.p(45, 17, stl[1])
    # Warm lantern bounce glow on right post
    c.p(42, 13, cd[5])
    c.p(42, 14, org[4])
    c.p(42, 15, cd[4])

    # --- Rustic wooden counter (top plank surface y=17..20, front apron y=21..27) ---
    # Counter top planked 3/4 surface (x=4..43, y=17..20)
    c.hline(4, 43, 17, dw[1])
    for x in range(5, 43):
        c.p(x, 18, cd[5] if x < 30 else cd[4])
        c.p(x, 19, cd[4] if (x % 6 != 0) else wd[3])
        c.p(x, 20, cd[6] if x < 28 else cd[5])  # crisp front counter lip highlight
    c.p(4, 18, dw[1])
    c.p(4, 19, dw[1])
    c.p(4, 20, dw[1])
    c.p(43, 18, dw[0])
    c.p(43, 19, dw[0])
    c.p(43, 20, dw[0])

    # Planked counter front apron (x=6..41, y=21..27)
    c.hline(6, 41, 21, dw[1])  # under-lip overhang shadow
    for y in range(22, 27):
        for x in range(7, 41):
            plank_idx = (x - 7) // 4
            seam = ((x - 7) % 4 == 0)
            if y == 26:
                col = dw[2] if not seam else dw[0]
            elif seam:
                col = dw[2] if y < 25 else dw[1]
            else:
                # Warm varied oak planks, subtly darker toward bottom & right
                tone = (plank_idx * 3 + (1 if x < 24 else 0)) % 3
                if y == 22:
                    col = cd[4] if tone == 2 else wd[4]
                elif y in (23, 24):
                    col = wd[4] if tone == 2 else (cd[4] if tone == 1 else wd[3])
                else:
                    col = wd[3] if tone == 2 else wd[2]
            c.p(x, y, col)
    # Horizontal timber ledger rail & iron studs across front apron (y=24 & y=27)
    c.hline(5, 42, 27, dw[0])
    for rx in range(8, 40, 4):
        c.p(rx + 2, 22, stl[3])
        c.p(rx + 2, 26, stl[2])

    # Crimson & gold merchant tapestry pennant draped center-front (x=20..27, y=21..26)
    for y in range(21, 26):
        x0 = 20 + (1 if y == 25 else 0)
        x1 = 27 - (1 if y == 25 else 0)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 25:
                col = yel[4] if x < 25 and y < 25 else yel[2]
            elif (x, y) in ((23, 23), (24, 23)):
                col = yel[5]  # embroidered emblem crest
            else:
                col = red[3] if x < 24 else mp[2]
            c.p(x, y, col)
    c.hline(21, 26, 26, mp[0])

    # --- Lively goods heaped on the 3/4 counter (breaking above y=17!) ---
    # 1) Woven wicker basket of glossy red & green apples (x=7..15, y=14..19)
    for y in range(17, 20):
        for x in range(7, 16):
            if x in (7, 15) or y == 19:
                c.p(x, y, st[1] if x == 15 or y == 19 else st[2])
            else:
                c.p(x, y, st[4] if (x + y) % 2 == 0 else cd[4])
    apples = [
        (9, 16, True), (11, 16, True), (13, 16, False),
        (8, 15, True), (10, 14, False), (12, 15, True), (14, 15, True),
    ]
    for ax, ay, is_red in apples:
        if is_red:
            c.p(ax, ay, red[3])
            c.p(ax - 1, ay, red[4])
            c.p(ax - 1, ay - 1, cr[6])  # tiny glossy highlight
            c.p(ax, ay - 1, red[4])
            c.p(ax + 1, ay, mp[1])
        else:
            c.p(ax, ay, fol[4])
            c.p(ax - 1, ay - 1, fol[5])
            c.p(ax, ay - 1, fol[5])
            c.p(ax + 1, ay, fol[2])

    # 2) Golden artisan bread loaves on cream linen cloth (x=16..24, y=15..19)
    c.hline(16, 24, 19, cr[4])
    c.hline(17, 23, 18, cr[5])
    c.p(16, 20, cr[3])
    c.p(24, 20, cr[2])
    # Plump round loaf 1 (x=17..20, y=15..18) & scored loaf 2 (x=20..24, y=15..18)
    for lx0, lx1, ly0 in ((17, 20, 15), (20, 24, 15)):
        for y in range(ly0, 19):
            for x in range(lx0, lx1 + 1):
                if y == ly0 and x in (lx0, lx1):
                    continue
                if y == ly0:
                    col = yel[4] if x % 2 == 0 else org[4]
                elif y == ly0 + 1:
                    col = cr[5] if x == lx0 + 1 else org[4]  # flour slash highlight
                elif y == 17:
                    col = org[3] if x < lx1 else org[2]
                else:
                    col = wd[3]
                c.p(x, y, col)

    # 3) Three open spice sacks/bowls (x=25..33, y=15..19): saffron gold, paprika red, sage green
    spice_mounds = [
        (26, [yel[2], yel[4], yel[5]]),
        (29, [mp[2], red[3], org[4]]),
        (32, [moss[2], moss[4], moss[5]]),
    ]
    for sx, s_cols in spice_mounds:
        # Burlap sack rim
        c.hline(sx - 1, sx + 1, 19, st[1])
        c.hline(sx - 1, sx + 1, 18, st[3])
        c.p(sx - 1, 17, st[4])
        c.p(sx + 1, 17, st[2])
        # Conical heaped spice powder
        c.p(sx, 17, s_cols[1])
        c.p(sx - 1, 16, s_cols[2])
        c.p(sx, 16, s_cols[1])
        c.p(sx + 1, 16, s_cols[0])
        c.p(sx, 15, s_cols[2])

    # 4) Stacked & draped dyed cloth bolts on right end of counter (x=34..41, y=14..22)
    # Bottom indigo-blue bolt (x=34..40, y=17..19) + draping corner over front lip (x=36..39, y=20..22)
    for x in range(34, 41):
        c.p(x, 17, blu[4] if x < 39 else blu[3])
        c.p(x, 18, blu[3] if x < 39 else blu[2])
        c.p(x, 19, blu[1])
    c.p(40, 18, cr[4])  # spiral roll end
    # Trailing cloth drape breaking the horizontal counter line
    c.hline(36, 39, 20, blu[4])
    c.hline(36, 38, 21, blu[3])
    c.p(37, 22, blu[2])
    c.p(39, 21, blu[1])
    # Top crimson-rose silk bolt stacked at angle (x=35..40, y=14..16)
    for x in range(35, 41):
        c.p(x, 14, red[5] if x < 39 else red[4])
        c.p(x, 15, red[4] if x < 39 else red[3])
        c.p(x, 16, mp[2])
    c.p(40, 15, cr[6])

    # --- Scalloped crimson-and-cream striped fabric canopy (x=2..45, y=1..12) ---
    # Timber ridge pole tips at y=1..2
    c.p(4, 2, dw[2])
    c.p(5, 1, cd[5])
    c.p(42, 1, cd[4])
    c.p(43, 2, dw[1])

    # Sloped 3/4 canopy plane (y=1..8): widens from x=5..42 at ridge to x=2..45 at front eave
    for y in range(1, 9):
        t = (y - 1) / 7.0  # 0 at ridge -> 1 at front eave
        xl = int(round(5 - 3 * t))
        xr = int(round(42 + 3 * t))
        for x in range(xl, xr + 1):
            # Perspective-fanned stripe coordinate centered at x=23.5
            rel = (x - 23.5) / (1.0 + 0.16 * t)
            stripe_f = (rel + 22.0) / 4.4
            stripe_idx = int(math.floor(stripe_f))
            in_stripe = stripe_f - stripe_idx  # 0..1 across each stripe fold
            is_crimson = (stripe_idx % 2 == 0)

            if x in (xl, xr):
                col = mp[0] if is_crimson else cr[0]
            elif y == 1:
                col = mp[1] if is_crimson else cr[1]
            elif y == 2:
                # Sunlit ridge crest
                col = red[5] if is_crimson else cr[6]
            else:
                # Soft draped concave fold between rafters + NW-to-SE lighting + eave bend highlight at y=8
                fold_shade = -1 if (0.35 <= in_stripe <= 0.72 and 4 <= y <= 6) else 0
                nw_lift = 1 if (in_stripe < 0.32 and x < 34) else 0
                eave_lift = 1 if y == 8 else 0
                se_drop = -1 if x > 36 else 0
                lvl = 3 + fold_shade + nw_lift + eave_lift + se_drop
                if is_crimson:
                    lut = [mp[1], mp[2], red[2], red[3], red[4], red[5]]
                else:
                    lut = [cr[1], cr[2], cr[3], cr[4], cr[5], cr[6]]
                col = lut[max(0, min(5, lvl))]
            c.p(x, y, col)

    # Scalloped front valance fringe (y=9..12, x=2..45)
    for x in range(2, 46):
        rel = (x - 23.5) / 1.16
        stripe_f = (rel + 22.0) / 4.4
        stripe_idx = int(math.floor(stripe_f))
        in_stripe = stripe_f - stripe_idx
        is_crimson = (stripe_idx % 2 == 0)

        # Rounded scallop depth: deeper in middle of each stripe, notched at seam
        edge_dist = min(in_stripe, 1.0 - in_stripe)
        max_y = 12 if edge_dist > 0.18 else 11
        if x in (2, 45):
            max_y = 10

        # Crease line at y=9 where sloped canopy folds into vertical valance
        c.p(x, 9, mp[1] if is_crimson else cr[1])
        for y in range(10, max_y + 1):
            if y == max_y or x in (2, 45):
                col = mp[0] if is_crimson else cr[0]
            else:
                lit = (x < 33 and in_stripe < 0.55)
                if is_crimson:
                    col = red[3] if lit else mp[2]
                else:
                    col = cr[5] if lit else cr[3]
            c.p(x, y, col)

    return c.to_image()


# ---------------------------------------------------------------------------
# 4. barrel-crate-set (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_barrel_crate_set() -> Image.Image:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    asph = R["asphalt"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cha = R["cha"]
    fw = R["floorwood"]
    stl = R["steel"]
    st = R["straw"]
    cr = R["cream"]
    soil = R["soil"]
    yel = R["yellow"]
    red = R["red"]
    mp = R["maple"]
    mid = R["midori"]

    # Multi-lobed opaque cast shadow hugging barrels, crates & foreground rope coil
    c.ellipse_fill(10.5, 26.8, 7.6, 2.7, asph[1])
    c.ellipse_fill(10.0, 26.5, 6.2, 2.0, kuro[0])
    c.ellipse_fill(23.5, 26.6, 6.8, 2.6, asph[1])
    c.ellipse_fill(23.0, 26.3, 5.4, 1.9, kuro[0])
    c.ellipse_fill(16.2, 28.4, 5.8, 2.1, asph[1])
    c.ellipse_fill(15.8, 28.1, 4.3, 1.5, kuro[0])

    # --- 1) Back-left secondary oak barrel peeking behind cluster (x=5..15, y=2..12) ---
    for y in range(4, 12):
        bulge = 1 if 6 <= y <= 10 else 0
        for x in range(6 - bulge, 15 + bulge):
            if x in (6 - bulge, 14 + bulge):
                col = dw[0]
            elif y == 7:
                # Iron hoop on rear barrel
                col = stl[4] if x < 10 else (stl[3] if x < 13 else stl[1])
            else:
                col = wd[4] if x < 9 else (wd[3] if x < 12 else dw[2])
            c.p(x, y, col)
    # Recessed 3/4 lid of rear barrel (x=6..14, y=2..5)
    for y in range(2, 6):
        for x in range(6, 15):
            nx = (x - 10.0) / 4.4
            ny = (y - 3.6) / 1.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.68:
                    col = cd[4] if (nx + ny) < 0 else dw[1]
                else:
                    col = dw[2] if y == 3 else wd[3]
                c.p(x, y, col)

    # --- 2) Large diagonal-braced timber cargo crate (back-right, x=14..28, y=4..20) ---
    # 3/4 Top planked lid (x=14..28, y=4..9)
    c.hline(15, 27, 4, dw[1])
    for y in range(5, 9):
        for x in range(15, 28):
            if x in (15, 27):
                col = cd[5] if x == 15 else dw[2]
            elif y == 7:
                col = wd[3]  # horizontal lid plank seam
            else:
                col = cd[6] if (x < 22 and y == 5) else (cd[5] if x < 24 else cd[4])
            c.p(x, y, col)
    c.hline(14, 28, 9, cd[6])  # sunlit front lid bevel
    c.p(14, 9, dw[1])
    c.p(28, 9, dw[0])

    # Crate vertical front face with recessed slats & diagonal timber cross-brace (y=10..19)
    for y in range(10, 20):
        c.p(14, y, dw[1])
        c.p(28, y, dw[0])
        for x in range(15, 28):
            in_frame = x in (15, 16, 26, 27) or y in (10, 19)
            if in_frame:
                if y == 10:
                    col = dw[2]  # under-lid shadow
                elif x in (15, 16):
                    col = cd[4] if x == 15 else wd[4]
                elif x in (26, 27):
                    col = wd[3] if x == 26 else dw[2]
                else:
                    col = dw[2]
            else:
                # Recessed horizontal cargo slats
                col = dw[1] if y in (13, 16) else (wd[3] if x < 22 else wd[2])
            c.p(x, y, col)
    # Crisp diagonal batten brace across recessed crate panel
    for step in range(8):
        bx = 17 + step
        by = 11 + step
        c.p(bx, by, cd[5] if step < 5 else cd[4])
        c.p(bx + 1, by, wd[4])
        c.p(bx, by + 1, dw[2])
    # Wrought-iron corner brackets on large crate
    for cx_b, cy_b in ((15, 5), (27, 5), (15, 9), (27, 9), (15, 10), (27, 10)):
        c.p(cx_b, cy_b, stl[4] if cx_b == 15 else stl[2])
    c.p(16, 10, stl[5])
    c.p(26, 10, stl[3])

    # --- 3) Smaller foreground supply box with tucked green canvas tarp (x=18..29, y=15..26) ---
    # 3/4 top lid (y=15..18)
    c.hline(19, 28, 15, dw[1])
    for y in range(16, 19):
        for x in range(18, 30):
            if x in (18, 29):
                col = dw[1] if x == 18 else dw[0]
            elif y == 18:
                col = cha[6] if x < 25 else cha[5]
            else:
                col = cha[5] if (x + y) % 4 != 0 else fw[4]
            c.p(x, y, col)
    # Tucked sage-green canvas tarp corner draping over left lid edge (x=19..22, y=16..20)
    for tx, ty, tc in (
        (19, 16, mid[4]), (20, 16, mid[5]), (21, 16, mid[4]),
        (19, 17, mid[5]), (20, 17, mid[4]), (21, 17, mid[3]),
        (19, 18, mid[4]), (20, 18, mid[3]),
        (19, 19, mid[3]), (20, 19, mid[2]), (19, 20, mid[1]),
    ):
        c.p(tx, ty, tc)

    # Front face of smaller crate (y=19..26, x=18..29) with opposite diagonal brace
    for y in range(19, 27):
        c.p(18, y, dw[1])
        c.p(29, y, dw[0])
        for x in range(19, 29):
            if y == 26:
                col = dw[0]
            elif x in (19, 28) or y == 19:
                col = dw[2] if (y == 19 or x == 28) else cha[4]
            else:
                col = dw[1] if y == 22 else (fw[3] if x < 24 else fw[2])
            if not (x in (19, 20) and y <= 20):  # keep tarp drape intact
                c.p(x, y, col)
    for step in range(5):
        bx = 26 - step
        by = 20 + step
        c.p(bx, by, cha[5])
        c.p(bx + 1, by, fw[3])
    # Iron corner studs on small crate
    c.p(28, 18, stl[3])
    c.p(19, 25, stl[4])
    c.p(28, 25, stl[2])

    # --- 4) Hero upright oak ale barrel (front-left, x=2..16, y=8..27) ---
    bcx = 9.0
    for y in range(11, 28):
        # True barrel curve: swells wider at middle y=16..21
        t = (y - 19.0) / 8.0
        half_w = 6.7 - 1.35 * (t * t)
        xl = int(round(bcx - half_w))
        xr = int(round(bcx + half_w))
        for x in range(xl, xr + 1):
            nx = (x - bcx) / max(1.0, half_w)
            # Elliptical downward curve for bottom & iron hoops
            hoop_curve = int(round(1.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            is_upper_hoop = (y == 14 + hoop_curve)
            is_lower_hoop = (y == 22 + hoop_curve)
            is_bottom_edge = (y >= 26 + hoop_curve)

            if y > 26 + hoop_curve:
                continue
            if x == xl:
                col = dw[1]
            elif x == xr or is_bottom_edge:
                col = dw[0]
            elif is_upper_hoop or is_lower_hoop:
                # Curved riveted wrought-iron hoop
                rivet = x in (xl + 2, int(bcx), xr - 2)
                if nx < -0.25:
                    col = stl[6] if rivet else stl[4]
                elif nx < 0.25:
                    col = stl[5] if rivet else stl[3]
                elif nx < 0.65:
                    col = stl[3] if rivet else stl[2]
                else:
                    col = stl[1]
            else:
                # Curved cylindrical oak staves with vertical stave seams
                stave_seam = x in (5, 8, 11, 14)
                if stave_seam:
                    col = wd[2] if nx < 0.1 else dw[1]
                elif nx < -0.62:
                    col = wd[3]  # subtle left bounce/rim
                elif nx < -0.15:
                    col = cd[5] if y < 21 else cd[4]  # bright NW stave highlight
                elif nx < 0.25:
                    col = cha[4] if y < 20 else wd[4]
                elif nx < 0.62:
                    col = wd[3] if y < 20 else wd[2]
                else:
                    col = dw[2]
            c.p(x, y, col)

    # Recessed 3/4 oak barrel head & raised chime rim (x=3..15, y=8..13)
    for y in range(8, 14):
        for x in range(3, 16):
            nx = (x - bcx) / 5.7
            ny = (y - 10.6) / 2.5
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.76:
                    # Raised outer wooden chime ring
                    if ny < -0.2:
                        col = dw[1] if d2 > 0.9 else cd[5]
                    elif nx < 0.1:
                        col = cd[6]
                    else:
                        col = wd[3] if ny < 0.5 else dw[2]
                else:
                    # Recessed inner planked lid with north chime cast shadow
                    if ny < -0.28:
                        col = dw[2]
                    elif y == 11:
                        col = wd[3]  # lid plank seam
                    else:
                        col = cd[4] if nx < 0.15 else wd[4]
                c.p(x, y, col)
    # Top cork bung in recessed barrel lid + lower brass/crimson tap spigot on front belly
    c.p(11, 10, st[4])
    c.p(10, 20, mp[2])   # crimson wax seal ring
    c.p(9, 21, red[3])
    c.p(10, 21, yel[5])  # brass tap spigot highlight
    c.p(11, 21, yel[3])
    c.p(10, 22, yel[2])  # tap spout tip

    # --- 5) Coiled braided hemp rope on foreground ground (x=11..22, y=23..29) ---
    rcx, rcy = 15.5, 26.3
    for y in range(23, 30):
        for x in range(11, 21):
            nx = (x - rcx) / 4.6
            ny = (y - rcy) / 2.6
            r = math.sqrt(nx * nx + ny * ny)
            if 0.28 <= r <= 1.0:
                if r > 0.86:
                    col = soil[0] if (ny > 0.2 or nx > 0.3) else soil[1]
                elif 0.54 <= r <= 0.64:
                    # Concentric crease between inner & outer rope coils
                    col = soil[2] if ny < 0 else soil[1]
                else:
                    # Diagonal braided hemp strand highlights
                    twist = ((x * 2 + y) % 3 == 0)
                    lit = (nx * 0.5 + ny * 0.8) < 0.05
                    if lit:
                        col = cr[5] if twist else st[4]
                    else:
                        col = st[3] if twist else st[2]
                c.p(x, y, col)
            elif r < 0.28:
                c.p(x, y, kuro[0])  # dark center eye of rope coil
    # Loose frayed hemp rope tail snaking right (x=19..23, y=28..29)
    c.p(19, 28, st[4])
    c.p(20, 28, cr[4])
    c.p(21, 28, st[3])
    c.p(22, 29, st[4])
    c.p(23, 29, soil[2])
    c.p(21, 29, soil[1])

    return c.to_image()


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder & Verification Runner
# ---------------------------------------------------------------------------
def build_qa_sheet_4x(sprites: list[tuple[str, Image.Image]]) -> Image.Image:
    """Render a clean 4x nearest-neighbor QA contact sheet on neutral dark slate."""
    scale = 4
    pad = 16
    bg = R["asphalt"][1]
    card_bg = R["pavement"][1]
    grid_c = R["pavement"][2]
    border_c = R["steel"][3]

    scaled = [(slug, im.resize((im.width * scale, im.height * scale), Image.NEAREST)) for slug, im in sprites]
    cols = 2
    rows = 2
    cell_w = max(im.width for _, im in scaled) + pad * 2
    cell_h = max(im.height for _, im in scaled) + pad * 2
    sheet_w = cols * cell_w + (cols + 1) * pad
    sheet_h = rows * cell_h + (rows + 1) * pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    px = sheet.load()

    for idx, (_slug, sim) in enumerate(scaled):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * (cell_w + pad)
        y0 = pad + row * (cell_h + pad)
        # Card fill + 16px*4 subtle tile grid
        for yy in range(y0, y0 + cell_h):
            for xx in range(x0, x0 + cell_w):
                if xx in (x0, x0 + cell_w - 1) or yy in (y0, y0 + cell_h - 1):
                    px[xx, yy] = border_c
                else:
                    px[xx, yy] = card_bg
        ox = x0 + (cell_w - sim.width) // 2
        oy = y0 + (cell_h - sim.height) // 2
        for yy in range(oy, oy + sim.height):
            for xx in range(ox, ox + sim.width):
                if (xx - ox) % (16 * scale) == 0 or (yy - oy) % (16 * scale) == 0:
                    px[xx, yy] = grid_c
        sheet.alpha_composite(sim, (ox, oy))

    return sheet


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        ("merchant-cart", build_merchant_cart),
        ("stone-well", build_stone_well),
        ("market-stall", build_market_stall),
        ("barrel-crate-set", build_barrel_crate_set),
    ]

    rendered: list[tuple[str, Image.Image]] = []
    all_ok = True

    for slug, fn in builders:
        im = fn()
        out_path = PACK_DIR / slug / f"{slug}.png"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_path, format="PNG")
        rendered.append((slug, im))

        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        in_color_band = 25 <= rep.unique_colors <= 55
        status = "PASS" if (rep.ok and in_color_band) else "FAIL"
        if status != "PASS":
            all_ok = False
        print(
            f"[{status}] {slug:18s} "
            f"size={rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} "
            f"pv={rep.palette_violations} "
            f"av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels} "
            f"sha256={rep.pixel_sha256[:12]}"
        )
        if rep.errors:
            for err in rep.errors:
                print(f"   error: {err}")
        if not in_color_band:
            print(f"   error: color count {rep.unique_colors} outside 25..55 target")

    qa_sheet = build_qa_sheet_4x(rendered)
    qa_sheet.save(QA_SHEET_PATH, format="PNG")
    print(f"[QA] saved 4x contact sheet -> {QA_SHEET_PATH}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
