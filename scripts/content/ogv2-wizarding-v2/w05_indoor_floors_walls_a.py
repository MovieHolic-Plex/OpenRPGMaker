#!/usr/bin/env python3
"""OGv2 Wizarding World v2 Worker WZ-W5: Indoor Floors & North Walls Pack A (Pure 1-Pass).

Generates 8 crisp 16px-grid 3/4 indoor surface sprites locked strictly to
`harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, pure_black=0, 100% full-bleed opaque):
  1. wz-v2-in-floor-limestone.png      (32x32, opaque=1024) — Hogwarts Great Hall Warm Cream-Gold Limestone Flagstones
  2. wz-v2-in-floor-oak.png            (32x32, opaque=1024) — Polished Herringbone Warm Oak Parquet Floor
  3. wz-v2-in-floor-dungeon.png        (32x32, opaque=1024) — Potions Dungeon Deep Teal-Slate Flagstones
  4. wz-v2-in-floor-terracotta.png     (32x32, opaque=1024) — Herbology Greenhouse Basketweave Terracotta Brick Paving
  5. wz-v2-in-floor-candy-check.png    (32x32, opaque=1024) — Honeydukes Sweetshop Cream & Rose-Coral Checkerboard Tile
  6. wz-v2-in-floor-carpet-crimson.png (32x32, opaque=1024) — Gryffindor Lounge Woven Crimson & Gold Filigree Carpet
  7. wz-v2-in-wall-castle-arch.png     (16x32, opaque=512)  — Hogwarts Gothic Limestone North Wall w/ Lancet Window
  8. wz-v2-in-wall-portrait.png        (16x32, opaque=512)  — Hogwarts Grand Portrait Gallery North Wall
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


class Canvas:
    def __init__(self, w: int, h: int, fill: Color = (0, 0, 0, 0)) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), fill)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ==============================================================================
# 1. wz-v2-in-floor-limestone.png (32x32, 2x2 seamless 16px-repeatable opaque)
#    Hogwarts Great Hall & Corridor Warm Cream-Gold Limestone Flagstones
# ==============================================================================
def make_floor_limestone(R: dict[str, list[Color]]) -> Canvas:
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    stw = R["straw"]
    wht = R["white"]

    c = Canvas(32, 32, crm[5])

    # Running-bond warm Cotswold/Hogwarts ashlar limestone slabs:
    # Course A (ly=0..7): vertical mortar at lx=15 (15x7 dressed slab).
    # Course B (ly=8..15): shifted by +8 mod 16 (vertical mortar at lx=7), so slabs
    # bridge seamlessly across every 16x16 quadrant edge (lx=15 -> lx=0) with zero boxy grid!
    for ty in range(2):
        for tx in range(2):
            ox, oy = tx * 16, ty * 16
            q_id = tx + ty * 2

            for ly in range(16):
                course_b = ly >= 8
                sy = ly - 8 if course_b else ly
                for lx in range(16):
                    sx = (lx - 8) % 16 if course_b else lx

                    if sy == 7 and sx == 15:
                        # Soft warm limestone mortar T-junction
                        col = crm[1]
                    elif sy == 7:
                        # Soft warm golden-sand horizontal mortar line
                        col = crm[3] if (sx in (4, 10)) else crm[2]
                    elif sx == 15:
                        # Soft vertical mortar joint
                        col = crm[3] if sy == 3 else crm[2]
                    elif sy == 0 and sx == 0:
                        # Crisp sunlit upper-left slab corner glint
                        col = wht[6]
                    elif sy == 0:
                        # Sunlit top bevel highlight
                        col = crm[6] if sx < 12 else crm[5]
                    elif sx == 0:
                        # Sunlit left bevel highlight
                        col = crm[6] if sy < 4 else crm[5]
                    elif sy == 6 or sx == 14:
                        # Gentle warm buff bottom/right stone chamfer
                        col = crm[3] if (sy == 6 and sx == 14) else (crm[3] if (sx + sy) % 2 == 0 else crm[4])
                    else:
                        # Regal bright warm ivory/gold-buff limestone face (sx=1..13, sy=1..5)
                        wave = (sx * 3 + sy * 5) % 9
                        if sy <= 2 and 1 <= sx <= 6 and wave in (0, 1, 2, 3):
                            col = crm[6]
                        elif sy in (1, 2) and sx in (3, 4) and not course_b:
                            col = yel[5]  # Subtle warm golden limestone sheen
                        elif wave in (4, 5):
                            col = kin[5]
                        elif wave == 7:
                            col = crm[4]
                        else:
                            col = crm[5]

                    c.px(ox + lx, oy + ly, col)

            # Subtle per-quadrant natural fossil/calcite flecks safely away from quadrant seams
            if q_id == 0:
                c.px(ox + 5, oy + 3, crm[4])
                c.px(ox + 6, oy + 3, stw[4])
                c.px(ox + 11, oy + 11, yel[5])
            elif q_id == 1:
                c.px(ox + 9, oy + 4, crm[3])
                c.px(ox + 10, oy + 4, crm[6])
                c.px(ox + 3, oy + 12, stw[4])
            elif q_id == 2:
                c.px(ox + 4, oy + 4, stw[4])
                c.px(ox + 11, oy + 2, yel[5])
                c.px(ox + 12, oy + 11, crm[4])
            else:
                c.px(ox + 7, oy + 3, yel[5])
                c.px(ox + 10, oy + 5, crm[4])
                c.px(ox + 2, oy + 11, crm[6])

    return c


# ==============================================================================
# 2. wz-v2-in-floor-oak.png (32x32, 2x2 seamless 16px-repeatable opaque)
#    Polished Herringbone / Plank Warm Oak Parquet Floor (Library, Dorms, Wand Shop)
# ==============================================================================
def make_floor_oak(R: dict[str, list[Color]]) -> Canvas:
    fw = R["floorwood"]
    ced = R["cedar"]
    wood = R["wood"]

    c = Canvas(32, 32, fw[4])

    # Exact 90-degree interlocking 8x4 + 4x8 herringbone parquet on a 16x16 torus:
    # 4 horizontal planks H_i at (4*i, 4*i) and 4 vertical planks V_j at (4*j, (4*j+4)%16).
    for y in range(32):
        ly = y % 16
        ty = y // 16
        i_band = ly // 4
        hx0 = (4 * i_band) % 16

        for x in range(32):
            lx = x % 16
            tx = x // 16
            u = (lx - hx0) % 16

            if u < 8:
                # Horizontal 8x4 honey-oak parquet block (catches warm top light)
                v = ly % 4
                plank_id = i_band
                if u == 7 and v == 3:
                    col = fw[1]
                elif v == 3:
                    col = fw[2] if u in (2, 5) else wood[4]
                elif u == 7:
                    col = fw[2] if v == 2 else fw[3]
                elif v == 0:
                    if u == 0:
                        col = ced[6] if plank_id % 2 == 0 else fw[5]
                    elif u <= 4:
                        col = fw[5]
                    else:
                        col = ced[5]
                elif u == 0:
                    col = fw[5] if v == 1 else ced[4]
                else:
                    # Rich longitudinal honey-oak wood grain (u=1..6, v=1..2)
                    if v == 1 and u in (2, 3, 4):
                        col = fw[5] if plank_id in (0, 2) else ced[5]
                    elif v == 2 and ((u + plank_id) % 3 == 0):
                        col = fw[3]
                    else:
                        col = fw[4]
            else:
                # Vertical 4x8 warm amber-oak parquet block (90-deg cross-grain sheen)
                j_col = lx // 4
                vy0 = (4 * j_col + 4) % 16
                vu = lx % 4
                vv = (ly - vy0) % 16
                plank_id = j_col

                if vu == 3 and vv == 7:
                    col = fw[1]
                elif vu == 3:
                    col = fw[2] if vv in (2, 5) else wood[4]
                elif vv == 7:
                    col = fw[2] if vu == 2 else wood[4]
                elif vu == 0 and vv == 0:
                    col = fw[5]
                elif vv == 0:
                    col = ced[4]
                elif vu == 0:
                    col = fw[4] if vv < 5 else ced[3]
                else:
                    # Vertical honey-amber grain (vu=1..2, vv=1..6)
                    if vu == 1 and vv in (1, 2, 3):
                        col = fw[4] if plank_id % 2 == 0 else ced[4]
                    elif vu == 2 and vv in (3, 4, 5):
                        col = wood[4] if vv == 5 else fw[3]
                    else:
                        col = ced[3] if ((vv + plank_id) % 3 == 0) else fw[3]

            # Subtle non-seam interior wood-knot/wax variation per quadrant
            if 3 <= lx <= 12 and 3 <= ly <= 12:
                if (tx, ty) == (0, 0) and (lx, ly) == (6, 5):
                    col = fw[5]
                elif (tx, ty) == (1, 0) and (lx, ly) == (10, 9):
                    col = fw[5]
                elif (tx, ty) == (0, 1) and (lx, ly) == (5, 9):
                    col = ced[5]
                elif (tx, ty) == (1, 1) and (lx, ly) == (9, 5):
                    col = ced[5]

            c.px(x, y, col)

    return c


# ==============================================================================
# 3. wz-v2-in-floor-dungeon.png (32x32, 2x2 seamless 16px-repeatable opaque)
#    Potions Dungeon Deep Teal-Slate Flagstones
# ==============================================================================
def make_floor_dungeon(R: dict[str, list[Color]]) -> Canvas:
    mid = R["midori"]
    til = R["tile"]
    tel = R["teal"]
    grn = R["green"]
    fol = R["foliage"]

    c = Canvas(32, 32, mid[1])

    # Uneven medieval dungeon slate courses per 16x16 quadrant:
    # Course 1 (ly=0..8, mortar ly=8): vertical joints at lx=4 and lx=13 (slab 1B wraps 14..15->0..3).
    # Course 2 (ly=9..15, mortar ly=15): vertical joints at lx=0 and lx=9.
    for ty in range(2):
        for tx in range(2):
            ox, oy = tx * 16, ty * 16
            q_id = tx + ty * 2

            for ly in range(16):
                for lx in range(16):
                    if ly <= 8:
                        # Course 1 (stone height = 8, mortar at ly == 8)
                        is_h_mortar = (ly == 8)
                        is_v_mortar = lx in (4, 13)
                        sy = ly
                        sh = 8
                        if 5 <= lx <= 12:
                            sx, sw, slab_tone = lx - 5, 8, 0
                        else:
                            sx, sw, slab_tone = (lx - 14) % 16, 6, 1
                    else:
                        # Course 2 (stone height = 6, mortar at ly == 15)
                        is_h_mortar = (ly == 15)
                        is_v_mortar = lx in (0, 9)
                        sy = ly - 9
                        sh = 6
                        if 1 <= lx <= 8:
                            sx, sw, slab_tone = lx - 1, 8, 1
                        else:
                            sx, sw, slab_tone = lx - 10, 6, 0

                    if is_h_mortar and is_v_mortar:
                        col = tel[0]
                    elif is_h_mortar or is_v_mortar:
                        col = mid[0] if ((lx + ly) % 3 != 0) else til[0]
                    elif sx == 0 and sy == 0:
                        col = til[3] if slab_tone == 0 else mid[3]
                    elif sy == 0:
                        col = til[2] if (slab_tone == 0 and sx < sw - 2) else mid[2]
                    elif sx == 0:
                        col = mid[2] if sy < sh - 2 else til[1]
                    elif sy == sh - 1 or sx == sw - 1:
                        col = tel[0] if (sy == sh - 1 and sx == sw - 1) else (mid[1] if slab_tone == 0 else til[1])
                    else:
                        # Cool dark teal-slate stone interior with damp mineral mottling
                        mottle = (sx * 5 + sy * 3 + slab_tone * 2) % 7
                        if slab_tone == 0:
                            if mottle in (0, 1):
                                col = til[2] if (sx + sy <= 4) else til[1]
                            elif mottle == 3:
                                col = tel[1]
                            else:
                                col = mid[1]
                        else:
                            if mottle in (0, 2):
                                col = mid[2] if (sx + sy <= 4) else tel[1]
                            elif mottle == 4:
                                col = mid[1]
                            else:
                                col = til[1]

                    c.px(ox + lx, oy + ly, col)

            # Subtle emerald dungeon moss & damp mortar accents tucked into interior T-corners
            moss_clusters = [
                # Near Course 1 / Course 2 T-junctions at (4, 8) and (9, 8) and (13, 8)
                (4, 8, grn[1]), (5, 8, grn[2]), (4, 7, fol[2]),
                (13, 8, grn[1]), (12, 8, tel[2]),
                (9, 9, grn[1]), (9, 10, fol[1]),
            ]
            for mx, my, mc in moss_clusters:
                c.px(ox + mx, oy + my, mc)

            # Tiny quadrant-specific emerald moss glint (safely inside interior)
            if q_id == 0:
                c.px(ox + 5, oy + 7, grn[3])
                c.px(ox + 8, oy + 3, mid[2])
            elif q_id == 1:
                c.px(ox + 13, oy + 7, grn[2])
                c.px(ox + 12, oy + 7, grn[3])
            elif q_id == 2:
                c.px(ox + 9, oy + 9, grn[2])
                c.px(ox + 10, oy + 9, tel[2])
            else:
                c.px(ox + 4, oy + 8, grn[2])
                c.px(ox + 3, oy + 7, tel[2])

    return c


# ==============================================================================
# 4. wz-v2-in-floor-terracotta.png (32x32, 2x2 seamless 16px-repeatable opaque)
#    Herbology Greenhouse Warm Terracotta Brick Paving
# ==============================================================================
def make_floor_terracotta(R: dict[str, list[Color]]) -> Canvas:
    brk = R["brick"]
    aka = R["aka"]
    rt = R["rooftile"]
    sol = R["soil"]
    ear = R["earth"]
    mos = R["moss"]
    fol = R["foliage"]

    c = Canvas(32, 32, brk[4])

    # Basketweave greenhouse terracotta clay bricks on a 16x16 period:
    # (0,0) and (1,1) 8x8 sub-cells = two 8x4 horizontal clay bricks;
    # (1,0) and (0,1) 8x8 sub-cells = two 4x8 vertical clay bricks.
    for ty in range(2):
        for tx in range(2):
            ox, oy = tx * 16, ty * 16
            q_id = tx + ty * 2

            for ly in range(16):
                by_cell = ly // 8
                ry8 = ly % 8
                for lx in range(16):
                    bx_cell = lx // 8
                    rx8 = lx % 8
                    horiz_pair = (bx_cell + by_cell) % 2 == 0

                    if horiz_pair:
                        # Two 8x4 horizontal clay bricks
                        brick_idx = ry8 // 4
                        u, v = rx8, ry8 % 4
                        warm_kiln = (brick_idx + bx_cell) % 2 == 0
                        if u == 7 and v == 3:
                            col = sol[1]
                        elif v == 3 or u == 7:
                            col = ear[1] if ((u + v) % 3 == 0) else sol[2]
                        elif u == 0 and v == 0:
                            col = brk[6]
                        elif v == 0:
                            col = brk[6] if (warm_kiln and u < 5) else aka[6]
                        elif u == 0:
                            col = brk[5] if warm_kiln else aka[5]
                        elif v == 2 and u >= 5:
                            col = brk[3]
                        elif u == 6:
                            col = aka[3] if warm_kiln else brk[3]
                        else:
                            if warm_kiln:
                                col = brk[5] if (v == 1 and u in (1, 2, 3)) else brk[4]
                            else:
                                col = rt[4] if (v == 1 and u in (2, 3)) else aka[4]
                    else:
                        # Two 4x8 vertical clay bricks
                        brick_idx = rx8 // 4
                        u, v = rx8 % 4, ry8
                        warm_kiln = (brick_idx + by_cell) % 2 == 1
                        if u == 3 and v == 7:
                            col = sol[1]
                        elif u == 3 or v == 7:
                            col = ear[1] if ((u + v) % 3 == 0) else sol[2]
                        elif u == 0 and v == 0:
                            col = brk[6]
                        elif v == 0:
                            col = aka[6] if warm_kiln else brk[5]
                        elif u == 0:
                            col = brk[5] if v < 5 else aka[4]
                        elif v == 6 or u == 2:
                            col = brk[3] if (v == 6 and u == 2) else (aka[3] if warm_kiln else brk[4])
                        else:
                            if warm_kiln:
                                col = rt[4] if v in (1, 2) else aka[4]
                            else:
                                col = brk[5] if v in (1, 2) else brk[4]

                    c.px(ox + lx, oy + ly, col)

            # Tiny greenhouse potting-soil crumbs & warm moss flecks at interior basket joints
            c.px(ox + 7, oy + 7, mos[2])
            c.px(ox + 8, oy + 7, mos[3] if q_id in (0, 3) else fol[3])
            c.px(ox + 7, oy + 8, sol[2])
            if q_id == 0:
                c.px(ox + 3, oy + 7, ear[2])
                c.px(ox + 11, oy + 7, mos[2])
            elif q_id == 1:
                c.px(ox + 7, oy + 3, mos[2])
                c.px(ox + 12, oy + 11, ear[2])
            elif q_id == 2:
                c.px(ox + 11, oy + 3, ear[2])
                c.px(ox + 3, oy + 11, mos[3])
            else:
                c.px(ox + 7, oy + 11, mos[2])
                c.px(ox + 4, oy + 3, ear[2])

    return c


# ==============================================================================
# 5. wz-v2-in-floor-candy-check.png (32x32, 2x2 seamless 16px-repeatable opaque)
#    Honeydukes Sweetshop Cheerful Checkerboard Tile (Cream & Pastel Rose-Coral)
# ==============================================================================
def make_floor_candy_check(R: dict[str, list[Color]]) -> Canvas:
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    pnk = R["pink"]
    red = R["red"]

    c = Canvas(32, 32, crm[6])

    # Crisp 8x8 ceramic checkerboard tiles (2x2 per 16x16 quadrant -> 100% quadrant-seamless):
    # Even tiles = warm vanilla cream ceramic; Odd tiles = pastel rose-coral candy ceramic.
    for ty in range(2):
        for tx in range(2):
            ox, oy = tx * 16, ty * 16

            for ly in range(16):
                sy = ly // 8
                ry = ly % 8
                for lx in range(16):
                    sx = lx // 8
                    rx = lx % 8
                    is_cream = (sx + sy) % 2 == 0

                    if rx == 7 and ry == 7:
                        # Soft warm rose-bisque grout intersection
                        col = kin[1]
                    elif rx == 7 or ry == 7:
                        # Clean cheerful warm ceramic grout line
                        col = crm[3] if is_cream else kin[2]
                    elif is_cream:
                        # Warm vanilla-cream glazed ceramic tile (0..6 x 0..6)
                        if rx == 0 or ry == 0:
                            col = wht[6] if (rx + ry <= 5) else crm[6]
                        elif rx == 6 or ry == 6:
                            col = crm[4] if (rx == 6 and ry == 6) else crm[5]
                        elif (rx, ry) in ((2, 2), (3, 2), (2, 3)):
                            # Diagonal ceramic specular shine
                            col = wht[6]
                        elif (rx + ry) in (7, 8):
                            col = kin[5]
                        else:
                            col = crm[6]
                    else:
                        # Cheerful pastel rose-coral glazed ceramic tile (0..6 x 0..6)
                        if rx == 0 and ry == 0:
                            col = wht[6]
                        elif rx == 0 or ry == 0:
                            col = pnk[5]
                        elif rx == 6 and ry == 6:
                            col = pnk[2]
                        elif rx == 6 or ry == 6:
                            col = pnk[3]
                        elif (rx, ry) in ((2, 2), (3, 2), (2, 3)):
                            # Glossy candy-glaze specular highlight
                            col = wht[6] if (rx == 2 and ry == 2) else pnk[5]
                        elif (rx, ry) in ((4, 3), (3, 4), (4, 4), (5, 3)):
                            # Warm pastel peach-coral ceramic undertone
                            col = red[5]
                        elif (rx + ry) == 6:
                            col = kin[4]
                        else:
                            col = pnk[4]

                    c.px(ox + lx, oy + ly, col)

    return c


# ==============================================================================
# 6. wz-v2-in-floor-carpet-crimson.png (32x32, 2x2 seamless 16px-repeatable)
#    Gryffindor / Castle Lounge Woven Crimson & Gold Carpet
# ==============================================================================
def make_floor_carpet_crimson(R: dict[str, list[Color]]) -> Canvas:
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    yel = R["yellow"]
    org = R["orange"]

    c = Canvas(32, 32, red[2])

    # 1) Plush deep crimson woven wool base across all 32x32 pixels
    for y in range(32):
        for x in range(32):
            weave = (x * 3 + y * 5) % 4
            if weave == 0:
                col = red[2]
            elif weave == 1:
                col = mpl[3]
            elif weave == 2:
                col = red[1]
            else:
                col = aka[2]
            c.px(x, y, col)

    # 2) Seamless 16x16 interlocking Gothic gold diamond trellis & heraldic medallions
    for ty in range(2):
        for tx in range(2):
            ox, oy = tx * 16, ty * 16
            lion_star = (tx + ty) % 2 == 0

            for ly in range(16):
                dy = abs(2 * ly - 15)  # 1, 3, 5, 7, 9, 11, 13, 15
                for lx in range(16):
                    dx = abs(2 * lx - 15)
                    manhattan = (dx + dy) // 2  # Distance-like metric centered on (7.5, 7.5): 1..15

                    # Interlocking diagonal gold trellis band connecting edge midpoints (7..8)
                    if manhattan == 8:
                        c.px(ox + lx, oy + ly, yel[3] if ((lx + ly) % 2 == 0) else org[2])
                    elif manhattan in (7, 9):
                        # Soft velvet relief contour flanking the gold trellis
                        if (lx + ly) % 2 == 0:
                            c.px(ox + lx, oy + ly, mpl[1])

                    # Corner 4-way filigree rosette wrapping seamlessly across (0..2, 13..15)
                    cdx = min(lx, 15 - lx)
                    cdy = min(ly, 15 - ly)
                    if cdx + cdy == 0:
                        c.px(ox + lx, oy + ly, yel[4])
                    elif cdx + cdy == 1:
                        c.px(ox + lx, oy + ly, yel[2])
                    elif cdx == 1 and cdy == 1:
                        c.px(ox + lx, oy + ly, org[2])
                    elif cdx + cdy == 2 and (cdx == 0 or cdy == 0):
                        c.px(ox + lx, oy + ly, mpl[1])

            # Center heraldic diamond filigree medallion around (7..8, 7..8)
            for k in (7, 8):
                c.px(ox + k, oy + 4, org[2])
                c.px(ox + k, oy + 11, org[2])
                c.px(ox + 4, oy + k, org[2])
                c.px(ox + 11, oy + k, org[2])

                c.px(ox + k, oy + 5, yel[3])
                c.px(ox + k, oy + 10, yel[2])
                c.px(ox + 5, oy + k, yel[3])
                c.px(ox + 10, oy + k, yel[2])

            for px_x, px_y in ((6, 6), (9, 6), (6, 9), (9, 9)):
                c.px(ox + px_x, oy + px_y, org[2] if lion_star else red[3])

            for px_x, px_y in ((7, 6), (8, 6), (6, 7), (6, 8), (9, 7), (9, 8), (7, 9), (8, 9)):
                c.px(ox + px_x, oy + px_y, yel[4] if (px_x + px_y) <= 14 else yel[3])

            if lion_star:
                # Radiant Gryffindor gold star center
                c.px(ox + 7, oy + 7, yel[5])
                c.px(ox + 8, oy + 7, yel[4])
                c.px(ox + 7, oy + 8, yel[4])
                c.px(ox + 8, oy + 8, yel[3])
            else:
                # Crimson ruby heart inside gold medallion
                c.rect(ox + 7, oy + 7, ox + 8, oy + 8, red[3])
                c.px(ox + 7, oy + 7, red[4])

    return c


# ==============================================================================
# 7. wz-v2-in-wall-castle-arch.png (16x32, 1x2 horizontally tileable north wall)
#    Hogwarts Gothic Limestone North Wall w/ Pointed Stained-Glass Lancet Window
# ==============================================================================
def make_wall_castle_arch(R: dict[str, list[Color]]) -> Canvas:
    crm = R["cream"]
    stn = R["stone"]
    yel = R["yellow"]
    org = R["orange"]
    gls = R["glass"]
    blu = R["blue"]
    red = R["red"]
    tel = R["teal"]
    ink = R["ink"]

    c = Canvas(16, 32, crm[4])

    # 1) Vaulted Gothic limestone top cornice & corbel band (y = 0..2)
    c.hline(0, 15, 0, stn[0])
    for x in range(16):
        corbel = x in (1, 2, 5, 6, 9, 10, 13, 14)
        c.px(x, 1, crm[5] if corbel else crm[3])
        c.px(x, 2, crm[3] if corbel else crm[2])

    # 2) Warm Hogwarts ashlar limestone wall courses (y = 3..27), seamless across x=15->0
    # Course joints at y = 7, 12, 17, 22, 27
    v_joints_by_band = [
        (1,),       # y = 3..6
        (14,),      # y = 8..11
        (1,),       # y = 13..16
        (7, 15),    # y = 18..21
        (3, 11),    # y = 23..26
    ]
    for y in range(3, 28):
        band = (y - 3) // 5
        ry = (y - 3) % 5
        v_joints = v_joints_by_band[band]
        for x in range(16):
            if ry == 4:
                col = crm[2] if (x % 3 != 0) else crm[1]
            elif x in v_joints:
                col = crm[2]
            elif ry == 0:
                col = crm[5] if ((x + band) % 4 != 0) else stn[6]
            else:
                col = crm[4] if ((x * 3 + y) % 5 != 0) else crm[3]
            c.px(x, y, col)

    # 3) Pointed Gothic Lancet Window + Warm Torchlight Rim (x = 3..12, y = 4..18)
    # Outer torch-warmed stone arch hood & jambs:
    # y=4: keystone (7..8)
    c.px(7, 4, yel[4])
    c.px(8, 4, org[4])
    c.px(6, 4, crm[5])
    c.px(9, 4, crm[4])

    # y=5: arch shoulders (5..6 and 9..10) + pointed glass tip (7..8)
    c.px(5, 5, crm[5])
    c.px(6, 5, yel[4])
    c.px(7, 5, yel[5])
    c.px(8, 5, yel[4])
    c.px(9, 5, org[4])
    c.px(10, 5, crm[3])

    # y=6: arch springers (4 and 11) + upper rose/sunburst glass (5..10)
    c.px(4, 6, yel[4])
    c.px(11, 6, org[3])
    for gx, gcol in ((5, gls[5]), (6, yel[4]), (7, yel[5]), (8, yel[5]), (9, org[4]), (10, gls[4])):
        c.px(gx, 6, gcol)

    # y=7..16: Vertical carved jambs at x=3 & x=12 with warm golden torchlight rim + stained glass (4..11)
    for y in range(7, 17):
        # Flanking wall warm torchlight bounce at x=2 and x=13
        if 9 <= y <= 15:
            c.px(2, y, crm[5] if y <= 12 else yel[4])
            c.px(13, y, crm[4] if y <= 12 else org[4])

        # Torchlit inner chamfer on Gothic stone jambs (x=3, x=12)
        c.px(3, y, yel[4] if 8 <= y <= 14 else org[4])
        c.px(12, y, org[4] if 9 <= y <= 15 else org[3])

        # Stained-glass lancet interior (x = 4..11)
        for x in range(4, 12):
            if y in (9, 13):
                # Horizontal lead cames
                col = ink[1]
            elif x in (7, 8) and y >= 8:
                # Central gothic mullion lead came (with warm glint on x=7)
                col = ink[1] if x == 8 else til_or_lead(R, y)
            elif y in (7, 8):
                # Upper Gothic trefoil jewel glass (ruby + gold + azure)
                if x in (5, 10):
                    col = red[4] if y == 7 else red[3]
                elif x in (6, 9):
                    col = yel[4] if y == 7 else org[4]
                else:
                    col = gls[5]
            elif 10 <= y <= 12:
                # Middle sapphire & emerald stained-glass lancet panes
                if x in (4, 11):
                    col = blu[3]
                elif x in (5, 10):
                    col = gls[5] if x == 5 else gls[4]
                else:
                    col = tel[3] if y == 11 else blu[4]
            else:
                # Lower warm-backlit azure & ruby stained-glass panes (y=14..16)
                if x in (4, 11):
                    col = blu[2]
                elif x in (5, 10):
                    col = red[3] if y == 15 else blu[4]
                else:
                    col = gls[5] if y == 14 else gls[4]
            c.px(x, y, col)

    # Splayed Gothic window sill bathed in warm torch/sun rim light (y = 17..18)
    c.hline(2, 13, 17, yel[4])
    c.hline(4, 11, 17, crm[6])
    c.px(2, 17, crm[5])
    c.px(13, 17, org[4])
    c.hline(3, 12, 18, org[3])
    c.hline(4, 11, 18, crm[3])

    # Subtle recessed Gothic blind-panel relief in lower stone dado (x = 3..12, y = 20..26)
    c.hline(3, 12, 20, crm[2])
    c.vline(3, 20, 26, crm[2])
    c.vline(12, 20, 26, crm[5])
    c.hline(3, 12, 26, crm[5])
    for y in range(21, 26):
        for x in range(4, 12):
            if x in (7, 8) and y in (21, 22):
                # Tiny carved trefoil cusp hint
                c.px(x, y, crm[2])
            else:
                c.px(x, y, crm[4] if (x + y) % 3 != 0 else stn[5])

    # 4) Carved stone dado molding + heavy baseboard along bottom 4px (y = 28..31)
    c.hline(0, 15, 27, crm[2])  # Dado necking groove above bottom 4px molding
    for x in range(16):
        # y=28: Bright carved stone dado roll-molding top highlight
        c.px(x, 28, crm[6] if x not in (0, 8) else crm[4])
        # y=29: Carved stone dado torus face with subtle dentil rhythm
        c.px(x, 29, crm[3] if (x % 4 != 3) else stn[4])
        # y=30: Heavy dressed castle stone baseboard plinth
        c.px(x, 30, crm[1] if (x % 8 != 0) else stn[2])
        # y=31: Crisp stone floor-contact shadow (non-black!)
        c.px(x, 31, stn[0])

    return c


def til_or_lead(R: dict[str, list[Color]], y: int) -> Color:
    return R["ink"][1] if y != 11 else R["tile"][1]


# ==============================================================================
# 8. wz-v2-in-wall-portrait.png (16x32, 1x2 horizontally tileable north wall)
#    Hogwarts Grand Portrait Gallery North Wall (Oak Wainscot + Wizard Portrait)
# ==============================================================================
def make_wall_portrait(R: dict[str, list[Color]]) -> Canvas:
    crm = R["cream"]
    stn = R["stone"]
    kin = R["kinari"]
    aka = R["aka"]
    wht = R["white"]
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    nvy = R["navy"]
    til = R["tile"]
    red = R["red"]

    c = Canvas(16, 32, crm[4])

    # 1) Top carved dark-oak & gilt gallery cornice (y = 0..2)
    c.hline(0, 15, 0, dw[0])
    for x in range(16):
        gilt_stud = x in (3, 7, 8, 12)
        c.px(x, 1, yel[3] if gilt_stud else dw[4])
        c.px(x, 2, dw[2])

    # 2) Upper warm Hogwarts limestone gallery wall (y = 3..19), horizontally tileable
    for y in range(3, 20):
        for x in range(16):
            if y in (7, 13, 19):
                col = crm[2]
            elif (y < 7 and x == 0) or (7 < y < 13 and x == 8) or (13 < y < 19 and x == 15):
                col = crm[2]
            elif y in (3, 8, 14):
                col = crm[5] if (x % 3 != 0) else stn[5]
            else:
                col = crm[4] if ((x + y) % 4 != 0) else crm[3]
            c.px(x, y, col)

    # Soft cast shadow of heavy gilded frame onto stone wall (right x=14, bottom y=19)
    c.vline(14, 5, 18, crm[1])
    c.hline(3, 14, 19, crm[1])

    # 3) Ornate Gold-Gilded Framed Miniature Wizard Portrait (x = 2..13, y = 3..18)
    # Top baroque crown scroll crest (x = 6..9, y = 3)
    c.px(6, 3, org[3])
    c.px(7, 3, yel[5])
    c.px(8, 3, yel[4])
    c.px(9, 3, org[2])

    # Outer sculpted gold frame (x = 2..13, y = 4..18)
    for x in range(2, 14):
        c.px(x, 4, yel[4] if x < 11 else yel[3])
        c.px(x, 18, org[2] if x > 3 else yel[2])
    for y in range(4, 19):
        c.px(2, y, yel[4] if y < 14 else yel[3])
        c.px(13, y, org[2] if y > 6 else yel[2])

    # Ornate baroque corner flourishes on frame
    c.px(2, 4, yel[5])
    c.px(13, 4, yel[4])
    c.px(2, 18, yel[3])
    c.px(13, 18, org[1])

    # Inner recessed frame rabbet (x = 3..12, y = 5..17)
    c.hline(3, 12, 5, org[1])
    c.hline(3, 12, 17, yel[3])
    c.vline(3, 5, 17, org[2])
    c.vline(12, 5, 17, yel[2])

    # Oil painting canvas background (x = 4..11, y = 6..16 -> 8x11)
    for y in range(6, 17):
        for x in range(4, 12):
            if y <= 9:
                bg = nvy[1] if ((x + y) % 2 == 0) else til[1]
            else:
                bg = til[0] if x in (4, 11) else nvy[1]
            c.px(x, y, bg)

    # Tiny painted candle/moonlight accent in upper-right of canvas
    c.px(10, 7, yel[4])
    c.px(10, 8, org[3])

    # Miniature Wizard Figure (hat + face + flowing silver beard + crimson/gold robes)
    # Pointed wizard hat (y = 6..9)
    c.px(7, 6, nvy[3])
    c.px(6, 7, nvy[3])
    c.px(7, 7, nvy[4])
    c.hline(6, 8, 8, nvy[2])
    c.px(6, 8, nvy[3])
    c.hline(5, 9, 9, yel[3])  # Gold hatband & brim
    c.px(5, 9, nvy[3])
    c.px(9, 9, nvy[2])

    # Wizard face (x = 6..8, y = 10..11)
    c.px(6, 10, kin[4])
    c.px(7, 10, kin[5])
    c.px(8, 10, aka[6])
    c.px(6, 11, aka[6])
    c.px(7, 11, kin[4])
    c.px(8, 11, wht[5])

    # Velvet crimson & gold wizard robes (x = 5..10, y = 12..16)
    for y in range(12, 17):
        c.px(5, y, red[2] if y < 15 else red[1])
        c.px(6, y, yel[3] if y >= 14 else red[3])
        c.px(7, y, red[2])
        c.px(8, y, red[2])
        c.px(9, y, yel[2] if y >= 14 else red[1])
        c.px(10, y, red[1] if y >= 13 else til[0])

    # Flowing white/silver wizard beard over chest (x = 6..8, y = 12..14)
    c.px(6, 12, wht[6])
    c.px(7, 12, wht[5])
    c.px(8, 12, wht[4])
    c.px(6, 13, wht[5])
    c.px(7, 13, wht[5])
    c.px(8, 13, wht[3])
    c.px(7, 14, wht[4])

    # Raised wizard hand + glowing wand tip on right (x = 9..10, y = 12..13)
    c.px(9, 13, kin[4])
    c.px(10, 12, ced[5])
    c.px(10, 11, yel[5])

    # 4) Rich Dark Oak Wainscot Lower Panel & Baseboard (y = 20..31, horizontally tileable)
    c.hline(0, 15, 20, wood[6])   # Polished oak chair-rail top bevel
    c.hline(0, 15, 21, dw[5])     # Chair-rail face
    c.hline(0, 15, 22, dw[1])     # Chair-rail under-shadow

    # Vertical framing stiles at x=0, x=7..8, x=15 (fuses into 2px stiles across tiles!)
    for y in range(23, 29):
        c.px(0, y, dw[4])
        c.px(7, y, dw[2])
        c.px(8, y, dw[4])
        c.px(15, y, dw[2])

    # Two recessed Tudor fielded dark-oak boiserie panels (x = 1..6 and x = 9..14, y = 23..28)
    for px0 in (1, 9):
        px1 = px0 + 5
        # Recessed panel shadow top/left & lit bevel bottom/right
        c.hline(px0, px1, 23, dw[1])
        c.vline(px0, 23, 28, dw[1])
        c.vline(px1, 24, 28, dw[5])
        c.hline(px0 + 1, px1, 28, dw[5])
        # Raised center oak field (px0+1 .. px1-1, y = 24..27 -> 4x4)
        for y in range(24, 28):
            for x in range(px0 + 1, px1):
                if x == px0 + 1:
                    col = wood[3] if y < 27 else dw[4]
                elif x == px0 + 2:
                    col = dw[4] if y in (24, 25) else dw[3]
                elif x == px0 + 3:
                    col = dw[3]
                else:
                    col = dw[2]
                c.px(x, y, col)

    # Molded dark-oak baseboard along bottom (y = 29..31)
    c.hline(0, 15, 29, wood[4])
    c.hline(0, 15, 30, dw[2])
    c.hline(0, 15, 31, dw[0])

    return c


# ==============================================================================
# Batch Entrypoint & Strict Verification
# ==============================================================================
def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    jobs: list[tuple[str, object, tuple[int, int], int]] = [
        ("wz-v2-in-floor-limestone.png", make_floor_limestone, (32, 32), 1024),
        ("wz-v2-in-floor-oak.png", make_floor_oak, (32, 32), 1024),
        ("wz-v2-in-floor-dungeon.png", make_floor_dungeon, (32, 32), 1024),
        ("wz-v2-in-floor-terracotta.png", make_floor_terracotta, (32, 32), 1024),
        ("wz-v2-in-floor-candy-check.png", make_floor_candy_check, (32, 32), 1024),
        ("wz-v2-in-floor-carpet-crimson.png", make_floor_carpet_crimson, (32, 32), 1024),
        ("wz-v2-in-wall-castle-arch.png", make_wall_castle_arch, (16, 32), 512),
        ("wz-v2-in-wall-portrait.png", make_wall_portrait, (16, 32), 512),
    ]

    with tempfile.TemporaryDirectory() as stage_tmp:
        stage_dir = Path(stage_tmp)
        all_ok = True

        for filename, builder, expected_dim, expected_opaque in jobs:
            out_path = stage_dir / filename
            canvas = builder(ramps)  # type: ignore[operator]
            canvas.save(out_path)
            rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)

            errs = list(rep.errors)
            if (rep.width, rep.height) != expected_dim:
                errs.append(f"expected {expected_dim[0]}x{expected_dim[1]}, got {rep.width}x{rep.height}")
            if rep.opaque_pixels != expected_opaque:
                errs.append(f"expected full-bleed opaque={expected_opaque}, got {rep.opaque_pixels}")

            ok = rep.ok and not errs
            status = "PASS" if ok else f"FAIL ({'; '.join(errs)})"
            print(
                f"{filename:34s} | {rep.width:2d}x{rep.height:<2d} | "
                f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256} | {status}"
            )
            if not ok:
                all_ok = False

        if not all_ok:
            return 1

        for filename, _, _, _ in jobs:
            shutil.copy2(stage_dir / filename, OUT_DIR / filename)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
