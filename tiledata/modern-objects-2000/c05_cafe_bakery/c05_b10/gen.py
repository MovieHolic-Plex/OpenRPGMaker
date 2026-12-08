#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Modern Objects 2,000
Category: c05_cafe_bakery | Batch: c05_b10 (카페 인테리어 조명·장식·포토존 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int, int]] = {(0, 0, 0, 0)}
    for name, colors in data["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for rgba in rgba_list:
            assert rgba[:3] != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgba)
    return ramps, allowed


class Canvas:
    def __init__(
        self,
        w_tiles: int,
        h_tiles: int,
        ramps: dict[str, list[tuple[int, int, int, int]]],
        allowed: set[tuple[int, int, int, int]],
    ) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.R = ramps
        self.allowed = allowed
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if color not in self.allowed:
                raise ValueError(f"Illegal color {color} at ({x}, {y})")
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, "PNG")


# ---------------------------------------------------------------------------
# 1. mo2k-c05-pendant-light-3 (3x2 = 48x32, FormClass C)
#    Ceiling-suspended bar holding three warm glowing ribbed amber-glass pendant lamps
# ---------------------------------------------------------------------------
def draw_pendant_light_3(R: dict, allowed: set) -> Canvas:
    c = Canvas(3, 2, R, allowed)
    kuro = R["kuro"]
    yel = R["yellow"]
    ora = R["orange"]
    roof = R["rooftile"]
    crm = R["cream"]
    wood = R["wood"]

    # 3/4 Ceiling canopy mounting bar (x=5..42, y=1..6 -> 3px top plane + 1px bevel + 2px front face)
    c.hline(6, 41, 1, kuro[1])
    c.hline(5, 42, 2, kuro[4])   # 3/4 top surface left-lit
    c.hline(25, 42, 2, kuro[3])
    c.hline(5, 42, 3, kuro[3])
    c.hline(5, 42, 4, kuro[5])   # 1px front top edge highlight
    c.hline(26, 42, 4, kuro[4])
    c.hline(5, 42, 5, kuro[1])   # front vertical face
    c.hline(6, 41, 6, kuro[0])   # underside lip
    c.vline(5, 2, 5, kuro[1])
    c.vline(42, 2, 5, kuro[0])

    # Brass mounting screws on front face
    for sx in (7, 17, 30, 40):
        c.set(sx, 5, yel[4])

    # Three pendant lamps: left (cx=10), center (cx=24, 1px lower), right (cx=38)
    lamps = [(10, 12), (24, 13), (38, 12)]
    for cx, sock_y in lamps:
        # Brass strain-relief collar under ceiling bar
        c.hline(cx - 1, cx + 1, 6, yel[2])
        c.set(cx - 1, 6, yel[4])
        c.set(cx, 7, yel[3])

        # Braided dark suspension cord
        for y in range(8, sock_y):
            c.set(cx, y, kuro[1] if y % 2 == 0 else kuro[2])

        # Vintage brass 3/4 cylindrical socket cup
        c.hline(cx - 1, cx + 1, sock_y, yel[3])
        c.set(cx - 1, sock_y, yel[5])
        c.hline(cx - 2, cx + 2, sock_y + 1, yel[2])
        c.set(cx - 2, sock_y + 1, yel[5])
        c.set(cx - 1, sock_y + 1, yel[4])
        c.set(cx + 2, sock_y + 1, ora[1])
        c.hline(cx - 2, cx + 2, sock_y + 2, ora[1])
        c.set(cx - 1, sock_y + 2, yel[3])

        # Flared ribbed amber-glass bell dome (flares outward to an unmistakable open 3/4 bell skirt!)
        widths = {
            3: 3,   # 7px shoulder
            4: 4,   # 9px upper dome
            5: 5,   # 11px mid dome
            6: 5,   # 11px
            7: 5,   # 11px waist
            8: 6,   # 13px flared skirt
            9: 6,   # 13px flared skirt rim top
            10: 6,  # 13px 3/4 open elliptical mouth
            11: 5,  # 11px lower front ellipse arc
            12: 3,  # 7px bottom lip curve
        }
        for dy, hw in widths.items():
            gy = sock_y + dy
            for dx in range(-hw, hw + 1):
                gx = cx + dx
                if dy >= 10:
                    continue
                if abs(dx) == hw:
                    c.set(gx, gy, ora[1] if (dx < 0 and dy <= 6) else (ora[0] if dx < 0 else wood[0]))
                    continue

                # Vertical fluted glass ribs every 2px
                is_rib = (dx + 6) % 2 == 0
                dist = abs(dx)
                if dy <= 4:
                    col = yel[4] if (dx <= 0 and is_rib) else (ora[3] if dx <= 1 else ora[2])
                else:
                    if dist <= 1:
                        col = yel[5] if (dy in (6, 7, 8) and dx <= 0) else yel[4]
                    elif dist <= 3:
                        if dx < 0:
                            col = yel[4] if is_rib else ora[4]
                        else:
                            col = ora[4] if is_rib else ora[3]
                    else:
                        if dx < 0:
                            col = ora[4] if is_rib else ora[2]
                        else:
                            col = ora[2] if is_rib else roof[2]
                c.set(gx, gy, col)

        # Specular glass highlight along upper-left rib
        c.set(cx - 3, sock_y + 4, crm[6])
        c.set(cx - 4, sock_y + 5, yel[5])
        c.set(cx - 4, sock_y + 6, yel[5])

        # 3/4 Open Elliptical Bell Mouth at bottom (dy=9..12): clear dark outer rim + warm inner cavity + glowing bulb!
        my = sock_y + 9
        # Front/upper rim edge of flared bell opening
        c.hline(cx - 5, cx + 5, my, ora[4])
        c.hline(cx - 3, cx + 1, my, yel[4])
        c.set(cx - 6, my, ora[0])
        c.set(cx + 6, my, wood[0])

        # Inside the open 3/4 glass bell cavity (dy=10..11)
        c.hline(cx - 5, cx + 5, my + 1, ora[1])
        c.hline(cx - 4, cx + 4, my + 1, ora[2])
        c.set(cx - 6, my + 1, ora[0])
        c.set(cx + 6, my + 1, wood[0])

        c.hline(cx - 4, cx + 4, my + 2, ora[2])
        c.hline(cx - 3, cx + 3, my + 2, ora[3])
        c.set(cx - 5, my + 2, ora[0])
        c.set(cx + 5, my + 2, wood[0])

        # Rear-bottom rim lip closing the 3/4 ellipse (dy=12)
        c.hline(cx - 3, cx + 3, my + 3, wood[0])
        c.hline(cx - 2, cx + 2, my + 3, ora[1])

        # Glowing warm Edison bulb & filament core hanging into the open bell mouth
        c.set(cx, my - 2, crm[6])
        c.set(cx, my - 1, crm[6])
        c.set(cx - 1, my, yel[5])
        c.set(cx, my, crm[6])
        c.set(cx + 1, my, yel[5])
        c.set(cx - 1, my + 1, yel[5])
        c.set(cx, my + 1, crm[6])
        c.set(cx + 1, my + 1, yel[4])
        c.set(cx, my + 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c05-wall-shelf-cups (3x2 = 48x32, FormClass B)
#    Two-tier oak café wall shelf lined with stacked pastel espresso cups, drippers, and trailing ivy
# ---------------------------------------------------------------------------
def draw_wall_shelf_cups(R: dict, allowed: set) -> Canvas:
    c = Canvas(3, 2, R, allowed)
    ced = R["cedar"]
    wood = R["wood"]
    kuro = R["kuro"]
    stn = R["stone"]
    pnk = R["pink"]
    crm = R["cream"]
    teal = R["teal"]
    wht = R["white"]
    cw = R["coolwhite"]
    yel = R["yellow"]
    ora = R["orange"]
    gls = R["glass"]
    fol = R["foliage"]
    grn = R["green"]
    brk = R["brick"]
    blu = R["blue"]

    def draw_oak_plank(y_top: int) -> None:
        # 3/4 oak plank: 3px top depth (y_top..y_top+2), 1px bright front bevel (y_top+3), 1px front face, 1px dark underside
        c.hline(3, 44, y_top, wood[2])
        c.rect(3, y_top + 1, 44, y_top + 2, ced[4])
        for gx in (6, 7, 14, 15, 23, 24, 32, 33, 40):
            c.set(gx, y_top + 1, ced[5])
        for gx in (10, 19, 28, 37):
            c.set(gx, y_top + 2, ced[3])
        c.hline(3, 44, y_top + 3, ced[5])
        c.hline(4, 24, y_top + 3, ced[6])
        c.hline(3, 44, y_top + 4, wood[4])
        c.hline(30, 44, y_top + 4, wood[3])
        c.hline(3, 44, y_top + 5, wood[1])
        c.vline(2, y_top + 1, y_top + 4, wood[1])
        c.vline(45, y_top + 1, y_top + 4, wood[0])
        c.hline(4, 44, y_top + 6, stn[1])
        for bx in (9, 37):
            c.rect(bx, y_top + 5, bx + 1, y_top + 8, kuro[1])
            c.set(bx, y_top + 6, kuro[3])
            c.set(bx + 2, y_top + 6, stn[1])
            c.set(bx + 2, y_top + 7, stn[1])

    draw_oak_plank(9)
    draw_oak_plank(23)

    # --- UPPER SHELF PROPS (sitting on 3/4 surface y=9..11) ---
    # 1) Stacked pastel pink & cream espresso cups on saucer (x=5..10, y=3..10)
    c.hline(5, 10, 10, crm[3])
    c.hline(6, 9, 10, crm[5])
    # Bottom pink cup with flared rim & nested shadow
    c.hline(6, 9, 7, pnk[2])   # shadow under top cup sitting inside bottom cup rim!
    c.set(6, 7, pnk[5])
    c.rect(6, 8, 9, 9, pnk[3])
    c.vline(6, 8, 9, pnk[4])
    c.vline(9, 8, 9, pnk[2])
    c.set(10, 8, pnk[4])       # right loop handle
    # Top cream espresso cup slightly offset/nested
    c.hline(6, 9, 3, crm[6])   # 3/4 cup rim
    c.hline(7, 8, 4, wood[2])  # dark inner coffee cavity peek
    c.set(6, 4, crm[6])
    c.set(9, 4, crm[4])
    c.hline(6, 9, 5, crm[5])
    c.set(6, 5, crm[6])
    c.set(9, 5, crm[3])
    c.hline(7, 8, 6, crm[4])   # tapered cup base nesting into pink cup!
    c.set(5, 4, crm[5])        # left loop handle
    c.set(5, 5, crm[4])

    # 2) Stacked mint-teal ceramic mugs (x=13..18, y=3..10)
    c.hline(13, 16, 7, teal[1])  # separation rim shadow between stacked mugs!
    c.set(13, 7, teal[4])
    c.rect(13, 8, 16, 10, teal[3])
    c.vline(13, 8, 10, teal[4])
    c.vline(16, 8, 10, teal[1])
    c.set(17, 8, teal[4])
    c.set(17, 9, teal[2])
    # Upper stacked teal mug
    c.hline(13, 16, 3, teal[5])
    c.hline(14, 15, 4, teal[1])
    c.set(13, 4, teal[5])
    c.set(16, 4, teal[3])
    c.hline(13, 16, 5, teal[4])
    c.set(13, 5, teal[5])
    c.set(16, 5, teal[2])
    c.hline(14, 15, 6, teal[3])  # tapered base
    c.set(12, 4, teal[4])
    c.set(12, 5, teal[3])

    # 3) White ribbed ceramic V60 pour-over dripper (x=19..26, y=4..10)
    c.hline(20, 25, 10, cw[2])
    c.hline(21, 24, 10, wht[5])
    c.hline(21, 24, 9, wht[4])
    c.hline(20, 25, 8, wht[5])
    c.hline(20, 25, 7, wht[5])
    c.hline(19, 25, 6, wht[6])
    c.hline(20, 24, 5, cw[3])
    c.hline(21, 23, 5, cw[1])
    c.set(21, 7, cw[3])
    c.set(23, 8, cw[3])
    c.set(26, 6, wht[5])
    c.set(26, 7, cw[3])
    c.set(25, 8, cw[2])

    # 4) Matte-black airtight coffee bean canister with brass lid (x=28..33, y=2..10)
    c.rect(28, 4, 33, 10, kuro[2])
    c.vline(28, 4, 10, kuro[1])
    c.vline(29, 4, 10, kuro[3])
    c.vline(33, 4, 10, kuro[0])
    c.hline(29, 32, 2, yel[4])
    c.hline(28, 33, 3, yel[3])
    c.set(29, 3, yel[5])
    c.set(33, 3, ora[1])
    c.rect(29, 6, 32, 8, crm[5])
    c.hline(30, 31, 7, wood[2])

    # 5) Small terracotta pot & connected lush trailing ivy clusters (x=35..45, y=2..24)
    c.rect(36, 6, 40, 10, brk[4])
    c.vline(36, 6, 10, brk[5])
    c.vline(40, 6, 10, brk[2])
    c.hline(35, 41, 5, brk[5])
    c.set(41, 5, brk[2])

    # Connected trailing ivy vine stem + 2~3px leafy tufts cascading over right shelf end
    vine_stem = [
        (38, 4), (40, 4), (41, 5), (42, 6), (42, 7), (43, 8), (43, 9), (43, 10),
        (43, 11), (42, 12), (42, 13), (43, 14), (43, 15), (43, 16), (42, 17),
        (42, 18), (43, 19), (43, 20), (43, 21),
    ]
    for vx, vy in vine_stem:
        c.set(vx, vy, fol[1])

    ivy_clusters = [
        # Crown leaves above pot
        (36, 3, fol[5]), (37, 2, fol[6]), (37, 3, fol[4]), (38, 2, grn[4]),
        (39, 3, fol[5]), (40, 3, fol[4]), (35, 4, fol[4]), (36, 4, fol[3]), (39, 4, fol[2]),
        # Cascade leaf tuft 1 (y=5..7)
        (41, 4, fol[5]), (42, 5, fol[6]), (43, 5, fol[4]), (41, 6, fol[3]), (43, 6, fol[2]),
        # Cascade leaf tuft 2 (y=8..10)
        (42, 8, fol[5]), (44, 8, fol[4]), (41, 9, fol[4]), (42, 9, fol[3]), (44, 9, fol[2]),
        # Cascade leaf tuft 3 crossing shelf edge (y=11..13)
        (42, 11, fol[6]), (44, 11, fol[4]), (43, 12, fol[5]), (44, 12, fol[2]), (41, 13, fol[4]),
        # Cascade leaf tuft 4 mid-air (y=15..17)
        (42, 15, fol[5]), (44, 15, fol[4]), (43, 16, fol[3]), (44, 16, fol[2]), (41, 17, fol[4]),
        # Cascade leaf tip (y=19..22)
        (42, 19, fol[5]), (44, 19, fol[3]), (43, 20, fol[4]), (42, 21, fol[5]), (43, 22, fol[3]),
    ]
    for ix, iy, ic in ivy_clusters:
        c.set(ix, iy, ic)

    # --- LOWER SHELF PROPS (sitting on 3/4 surface y=23..25) ---
    # 1) Gleaming copper gooseneck pour-over kettle (x=4..14, y=16..24)
    c.set(5, 19, kuro[2])
    c.set(4, 20, kuro[2])
    c.set(4, 21, kuro[1])
    c.set(5, 22, kuro[1])
    c.hline(7, 9, 17, yel[4])
    c.set(8, 16, kuro[2])
    c.hline(6, 10, 18, ora[4])
    c.set(7, 18, yel[5])
    for ky in range(19, 25):
        c.hline(6, 10, ky, ora[3])
        c.set(6, ky, ora[2])
        c.set(7, ky, yel[4] if ky < 22 else ora[4])
        c.set(10, ky, ora[1])
    c.set(11, 23, ora[3])
    c.set(12, 22, ora[4])
    c.set(12, 21, ora[4])
    c.set(12, 20, yel[4])
    c.set(13, 19, yel[4])
    c.set(14, 19, ora[3])

    # 2) Glass pour-over coffee carafe half-full of rich coffee (x=16..22, y=17..24)
    c.hline(17, 20, 17, kuro[2])
    c.hline(17, 20, 18, gls[5])
    c.hline(16, 21, 19, gls[4])
    c.set(17, 19, gls[6])
    c.hline(16, 21, 20, gls[5])
    c.set(17, 20, wht[6])
    c.hline(16, 21, 21, ora[2])
    for cy in range(22, 25):
        c.hline(16, 21, cy, wood[1])
        c.set(17, cy, ora[2])
        c.set(16, cy, gls[3])
        c.set(21, cy, gls[2])
    c.set(22, 19, kuro[2])
    c.set(22, 20, kuro[1])
    c.set(22, 21, kuro[1])

    # 3) Specialty kraft whole-bean bag (x=24..29, y=16..24)
    c.hline(25, 28, 16, ced[5])
    c.rect(24, 17, 29, 24, ced[4])
    c.vline(24, 17, 24, ced[5])
    c.vline(29, 17, 24, wood[3])
    c.rect(25, 19, 28, 22, grn[1])
    c.hline(26, 27, 20, crm[5])
    c.set(26, 21, yel[4])

    # 4) Pair of pastel butter-yellow & periwinkle ceramic mugs (x=31..41, y=19..24)
    c.rect(31, 20, 34, 24, yel[4])
    c.vline(31, 20, 24, yel[5])
    c.vline(34, 20, 24, yel[2])
    c.hline(31, 34, 19, yel[5])
    c.hline(32, 33, 20, wood[2])
    c.set(35, 21, yel[4])
    c.set(35, 22, yel[3])

    c.rect(37, 20, 40, 24, blu[4])
    c.vline(37, 20, 24, blu[5])
    c.vline(40, 20, 24, blu[2])
    c.hline(37, 40, 19, blu[5])
    c.hline(38, 39, 20, wood[2])
    c.set(41, 21, blu[4])
    c.set(41, 22, blu[3])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c05-photo-mirror-cf (2x3 = 32x48, FormClass B slim)
#    Trendy arched full-length café selfie mirror with tiny cream lettering and dried flowers beside base
# ---------------------------------------------------------------------------
def draw_photo_mirror_cf(R: dict, allowed: set) -> Canvas:
    c = Canvas(2, 3, R, allowed)
    wood = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    gls = R["glass"]
    tile = R["tile"]
    cw = R["coolwhite"]
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]
    pnk = R["pink"]
    ora = R["orange"]
    yel = R["yellow"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(4, 44, 26, 45, pav[0])
    c.hline(6, 28, 46, asp[1])
    c.hline(20, 29, 45, asp[1])

    # Subtle rear wooden easel leg peeking behind right side
    for ey, ex in ((34, 23), (35, 23), (36, 24), (37, 24), (38, 24), (39, 25), (40, 25), (41, 25), (42, 25)):
        c.set(ex, ey, dw[2])
        c.set(ex + 1, ey, dw[0])

    cx = 13
    arch_cy = 12
    rx_out = 10.2
    ry_out = 10.2
    rx_in = 8.1
    ry_in = 8.1

    for y in range(2, 43):
        for x in range(3, 24):
            in_outer = False
            in_inner = False
            if y <= arch_cy:
                dx_o = (x - cx) / rx_out
                dy_o = (y - arch_cy) / ry_out
                if dx_o * dx_o + dy_o * dy_o <= 1.0:
                    in_outer = True
                dx_i = (x - cx) / rx_in
                dy_i = (y - arch_cy) / ry_in
                if dx_i * dx_i + dy_i * dy_i <= 1.0:
                    in_inner = True
            else:
                in_outer = 3 <= x <= 23
                in_inner = 5 <= x <= 21

            if not in_outer:
                continue

            if not in_inner:
                # Slim 2px walnut/oak frame (Class B slim!)
                if x == 3 or (
                    y <= arch_cy
                    and (x - 1 - cx) ** 2 / (rx_out ** 2) + (y - arch_cy) ** 2 / (ry_out ** 2) > 1.0
                    and x < cx
                ):
                    c.set(x, y, wood[1])
                elif x == 23 or (
                    y <= arch_cy
                    and (x + 1 - cx) ** 2 / (rx_out ** 2) + (y - arch_cy) ** 2 / (ry_out ** 2) > 1.0
                    and x > cx
                ):
                    c.set(x, y, dw[0])
                elif y <= 3:
                    c.set(x, y, ced[5] if x <= cx else wood[4])
                else:
                    c.set(x, y, ced[4] if x < cx else wood[3])
            else:
                # Smooth, high-clarity café interior mirror reflection (no noisy checkerboard!)
                # Keep y=12..20 deeper slate-blue glass so cream "CAFE" vinyl lettering pops cleanly!
                diag = x + y
                if x == 5 or y == 4:
                    col = tile[3]  # recessed inner frame shadow on mirror glass
                elif 30 <= diag <= 33 and y >= 21:
                    col = wht[5]   # crisp diagonal sheen across mid-lower mirror
                elif 27 <= diag <= 29 and y >= 19:
                    col = cw[4]
                elif 34 <= diag <= 36 and y >= 22:
                    col = cw[4]
                elif y >= 34:
                    # Smooth warm café wainscot/floor reflection at bottom of mirror
                    if y == 34:
                        col = kin[2]
                    elif x <= 13:
                        col = kin[3]
                    else:
                        col = kin[2]
                elif y <= 11:
                    col = gls[5] if x <= 14 else tile[4]
                else:
                    col = tile[4] if x <= 12 else gls[4]
                c.set(x, y, col)

    # Reflected warm glowing café pendant lamp orb inside upper-left mirror arch
    c.vline(9, 5, 7, tile[2])
    c.set(8, 8, ora[4])
    c.set(9, 8, yel[5])
    c.set(10, 8, ora[4])
    c.set(8, 9, yel[4])
    c.set(9, 9, crm[6])
    c.set(10, 9, yel[4])

    # Crisp trendy cream vinyl selfie-mirror lettering: "CAFE" at y=13..17 (x=6..20)
    glyphs = {
        "C": [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (2, 4)],
        "A": [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        "F": [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 2), (0, 3), (0, 4)],
        "E": [(0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 2), (0, 3), (0, 4), (1, 4), (2, 4)],
    }
    gx0 = 6
    gy0 = 13
    for ch in ("C", "A", "F", "E"):
        for dx, dy in glyphs[ch]:
            c.set(gx0 + dx + 1, gy0 + dy + 1, tile[2])
        for dx, dy in glyphs[ch]:
            c.set(gx0 + dx, gy0 + dy, crm[6])
        gx0 += 4

    # Delicate cream script sub-caption line under "CAFE"
    for sx in (8, 9, 11, 12, 13, 15, 16, 18):
        c.set(sx, 20, crm[6])

    # Sturdy low walnut floor base molding of mirror (x=2..24, y=42..44)
    c.hline(2, 24, 42, ced[5])
    c.hline(16, 24, 42, wood[4])
    c.hline(2, 24, 43, wood[3])
    c.hline(2, 24, 44, dw[1])
    c.set(2, 43, dw[1])
    c.set(24, 43, dw[0])

    # --- Dried Flowers & Pampas Grass in Ceramic Floor Vase (x=19..29, y=25..44) ---
    stems = [(22, 35), (23, 34), (24, 34), (25, 35), (26, 35)]
    for sx, sy in stems:
        c.set(sx, sy, strw[2])
        c.set(sx, sy + 1, strw[1])

    pampas_l = [
        (20, 27, crm[6]), (21, 28, crm[6]), (20, 28, crm[5]), (19, 29, crm[6]),
        (20, 29, crm[5]), (21, 29, strw[4]), (20, 30, crm[6]), (21, 30, crm[4]),
        (21, 31, strw[5]), (22, 31, crm[4]), (21, 32, strw[3]), (22, 33, strw[3]),
    ]
    pampas_c = [
        (24, 25, crm[6]), (23, 26, crm[6]), (24, 26, crm[5]), (23, 27, crm[6]),
        (24, 27, strw[5]), (25, 27, crm[4]), (23, 28, crm[5]), (24, 28, strw[4]),
        (25, 28, strw[3]), (24, 29, crm[5]), (25, 29, strw[4]), (24, 30, strw[3]),
        (24, 31, strw[4]), (24, 32, strw[2]), (24, 33, strw[2]),
    ]
    dried_r = [
        (27, 28, crm[5]), (28, 29, crm[6]), (27, 29, strw[4]), (28, 30, strw[5]),
        (26, 30, pnk[5]), (27, 30, pnk[4]), (26, 31, pnk[4]), (27, 31, pnk[3]),
        (22, 32, ora[4]), (23, 32, ora[5]), (22, 33, ora[3]),
        (26, 32, strw[3]), (27, 32, pnk[2]), (28, 32, strw[4]), (29, 31, crm[5]),
        (27, 33, strw[3]), (26, 34, strw[2]),
    ]
    for fx, fy, fc in pampas_l + pampas_c + dried_r:
        c.set(fx, fy, fc)

    # Ribbed matte-sand ceramic floor vase (x=21..27, y=35..44)
    c.hline(22, 26, 35, kin[4])
    c.hline(23, 25, 36, kin[1])
    c.set(22, 36, crm[6])
    c.set(26, 36, kin[2])
    vase_rows = [
        (37, 22, 26),
        (38, 21, 27),
        (39, 21, 27),
        (40, 21, 27),
        (41, 21, 27),
        (42, 21, 27),
        (43, 22, 26),
        (44, 22, 26),
    ]
    for vy, vx0, vx1 in vase_rows:
        for vx in range(vx0, vx1 + 1):
            if vx == vx0:
                col = kin[1]
            elif vx == vx1:
                col = kin[0]
            elif vx <= 23:
                col = crm[6] if vy % 2 == 0 else kin[5]
            elif vx <= 25:
                col = kin[4] if vy % 2 == 0 else kin[3]
            else:
                col = kin[2]
            c.set(vx, vy, col)

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c05-flower-cart-cf (2x2 = 32x32, FormClass C)
#    Charming wooden flower-café cart filled with zinc buckets of tulips, daisies, and eucalyptus
# ---------------------------------------------------------------------------
def draw_flower_cart_cf(R: dict, allowed: set) -> Canvas:
    c = Canvas(2, 2, R, allowed)
    wood = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    stl = R["steel"]
    kuro = R["kuro"]
    pnk = R["pink"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    crm = R["cream"]
    pav = R["pavement"]

    # Ground contact shadow
    c.rect(4, 28, 29, 29, pav[0])
    c.hline(6, 28, 30, pav[0])

    # Push handle on left (x=1..4, y=15..17)
    c.hline(1, 4, 15, ced[5])
    c.hline(1, 4, 16, wood[3])
    c.set(1, 16, wood[1])
    c.set(3, 17, kuro[2])

    # Three clearly visible galvanized zinc buckets rising out of upper cart trough (y=10..14)
    for bx in (5, 12, 19):
        c.hline(bx, bx + 5, 10, stl[5])  # zinc rim
        for by in range(11, 15):
            c.set(bx, by, stl[2])
            c.set(bx + 1, by, stl[6])    # shiny brushed zinc highlight
            c.set(bx + 2, by, stl[5])
            c.set(bx + 3, by, stl[4])
            c.set(bx + 4, by, stl[3])
            c.set(bx + 5, by, stl[1])

    # Clustered organic foliage tufts inside buckets (y=5..10 — NO checkerboard dither!)
    leaf_clusters = [
        # Left bucket tulip leaves
        (4, 8, fol[3]), (5, 8, fol[4]), (5, 9, fol[3]), (6, 9, fol[2]),
        (7, 7, fol[4]), (8, 8, fol[5]), (9, 8, fol[3]), (9, 9, fol[2]),
        (10, 8, fol[4]), (10, 9, fol[3]),
        # Middle bucket daisy leaves
        (12, 7, grn[3]), (13, 8, fol[4]), (13, 9, fol[2]), (14, 7, fol[5]),
        (15, 8, fol[3]), (15, 9, fol[2]), (16, 8, grn[4]), (17, 8, fol[3]), (17, 9, fol[2]),
        # Right bucket silvery-sage eucalyptus leaves
        (19, 8, mid[3]), (20, 8, mid[4]), (20, 9, mid[2]), (21, 7, mid[5]),
        (22, 8, mid[4]), (22, 9, mid[3]), (23, 8, mid[5]), (24, 9, mid[3]), (25, 8, mid[3]),
    ]
    for lx, ly, lc in leaf_clusters:
        c.set(lx, ly, lc)

    # Bucket 1 (left, x=4..11): Plump pink & coral-red tulips
    tulips_1 = [
        (5, 5, pnk[5]), (6, 5, pnk[4]), (5, 6, pnk[4]), (6, 6, pnk[3]), (6, 7, fol[4]),
        (8, 3, red[5]), (9, 3, red[4]), (8, 4, red[4]), (9, 4, red[3]), (8, 5, red[3]), (8, 6, fol[5]),
        (10, 5, pnk[5]), (11, 5, pnk[4]), (10, 6, pnk[4]), (11, 6, pnk[2]), (10, 7, fol[3]),
        (4, 7, pnk[5]), (5, 7, pnk[3]),
    ]
    for fx, fy, fc in tulips_1:
        c.set(fx, fy, fc)

    # Bucket 2 (center, x=12..18): Crisp white & sunny-gold daisies
    for dcx, dcy in ((13, 5), (16, 4), (15, 7)):
        c.set(dcx, dcy, yel[4])
        c.set(dcx - 1, dcy, wht[6])
        c.set(dcx + 1, dcy, wht[5])
        c.set(dcx, dcy - 1, wht[6])
        c.set(dcx, dcy + 1, wht[5])

    # Bucket 3 (right, x=19..26): Silvery eucalyptus sprigs & golden-amber tulips
    euc_and_gold = [
        (20, 3, mid[6]), (21, 4, mid[5]), (19, 5, mid[6]), (20, 5, mid[4]),
        (23, 2, mid[6]), (23, 3, mid[5]), (24, 4, mid[6]), (25, 4, mid[4]),
        (26, 5, mid[6]), (25, 6, mid[4]), (26, 7, mid[3]),
        (20, 6, yel[5]), (21, 6, yel[4]), (20, 7, ora[4]), (21, 7, ora[3]),
        (23, 6, yel[5]), (24, 6, yel[4]), (23, 7, ora[4]), (24, 7, ora[3]),
    ]
    for fx, fy, fc in euc_and_gold:
        c.set(fx, fy, fc)

    # Wooden Flower Cart Trough Box (x=4..25, y=14..23)
    c.hline(4, 25, 14, ced[6])
    c.hline(16, 25, 14, ced[5])
    c.hline(4, 25, 15, wood[3])
    c.rect(4, 16, 25, 18, ced[4])
    c.hline(5, 15, 16, ced[5])
    c.hline(4, 25, 19, wood[2])
    c.rect(4, 20, 25, 22, ced[3])
    c.hline(5, 14, 20, ced[4])
    c.hline(4, 25, 23, wood[1])
    c.vline(4, 14, 23, wood[1])
    c.vline(25, 14, 23, dw[0])
    for by in (15, 22):
        c.set(5, by, kuro[2])
        c.set(24, by, kuro[1])

    # Tiny hanging dark chalkboard sign on cart front (x=9..14, y=16..20)
    c.rect(9, 16, 14, 20, kuro[1])
    c.rect(10, 17, 13, 19, kuro[2])
    c.hline(10, 13, 17, crm[6])
    c.hline(10, 12, 19, yel[4])

    # Left wooden support leg & lower slatted shelf (y=24..28)
    c.rect(6, 24, 7, 28, wood[3])
    c.vline(6, 24, 28, ced[4])
    c.vline(8, 24, 28, wood[1])
    c.hline(8, 15, 25, ced[3])
    c.hline(8, 15, 26, wood[1])

    # Vintage spoked iron-rimmed cart wheel (cx=19, cy=25, r=4)
    wheel_rim = [
        (18, 21), (19, 21), (20, 21),
        (16, 22), (17, 22), (21, 22), (22, 22),
        (15, 23), (23, 23),
        (15, 24), (23, 24),
        (15, 25), (23, 25),
        (15, 26), (23, 26),
        (16, 27), (22, 27),
        (17, 28), (21, 28),
        (18, 29), (19, 29), (20, 29),
    ]
    for sx in range(16, 23):
        c.set(sx, 25, wood[4])
    for sy in range(22, 29):
        c.set(19, sy, wood[4])
    c.set(17, 23, wood[3])
    c.set(21, 27, wood[2])
    c.set(21, 23, wood[3])
    c.set(17, 27, wood[2])
    for wx, wy in wheel_rim:
        c.set(wx, wy, kuro[2] if wx <= 19 and wy <= 25 else kuro[0])
    c.rect(18, 24, 20, 26, kuro[1])
    c.set(19, 25, yel[4])

    # Small galvanized zinc flower bucket standing beside cart front-right (x=24..30, y=15..28)
    side_flowers = [
        (25, 16, fol[4]), (26, 15, pnk[5]), (27, 15, pnk[4]), (26, 16, pnk[3]),
        (28, 16, wht[6]), (29, 16, yel[4]), (30, 16, wht[5]), (29, 15, wht[6]),
        (25, 17, fol[3]), (27, 17, grn[4]), (28, 17, fol[5]), (29, 17, fol[2]),
        (24, 18, mid[5]), (30, 18, fol[3]),
    ]
    for fx, fy, fc in side_flowers:
        c.set(fx, fy, fc)

    c.hline(25, 29, 19, stl[6])
    c.hline(24, 30, 20, stl[4])
    c.hline(25, 29, 20, stl[2])
    c.hline(25, 29, 21, stl[5])
    for by in range(22, 28):
        for bx in range(25, 30):
            if bx == 25:
                col = stl[2]
            elif bx == 26:
                col = stl[6]
            elif bx == 29:
                col = stl[0]
            else:
                col = stl[4] if bx == 27 else stl[3]
            c.set(bx, by, col)
    c.hline(25, 29, 28, stl[1])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c05-plant-olive-cafe (2x3 = 32x48, FormClass C)
#    Large weathered Mediterranean terracotta planter with sculptural silvery-green café olive tree
# ---------------------------------------------------------------------------
def draw_plant_olive_cafe(R: dict, allowed: set) -> Canvas:
    c = Canvas(2, 3, R, allowed)
    mid = R["midori"]
    mos = R["moss"]
    fol = R["foliage"]
    brk = R["brick"]
    aka = R["aka"]
    kin = R["kinari"]
    stn = R["stone"]
    soil = R["soil"]
    eth = R["earth"]
    wood = R["wood"]
    ink = R["ink"]
    pav = R["pavement"]
    asp = R["asphalt"]

    c.ellipse_fill(16.5, 44.5, 9.5, 2.2, pav[0])
    c.ellipse_fill(17.0, 44.8, 7.5, 1.5, asp[0])

    pot_profile = [
        (35, 8, 23),
        (36, 8, 23),
        (37, 8, 23),
        (38, 9, 22),
        (39, 9, 22),
        (40, 9, 22),
        (41, 10, 21),
        (42, 10, 21),
        (43, 10, 21),
        (44, 11, 20),
    ]
    for py, x0, x1 in pot_profile:
        w = x1 - x0
        for px in range(x0, x1 + 1):
            rel = (px - x0) / max(w, 1)
            if px == x0:
                col = brk[2]
            elif px == x1:
                col = brk[0]
            elif rel < 0.25:
                col = aka[6] if py in (36, 39) else brk[6]
            elif rel < 0.55:
                col = brk[5]
            elif rel < 0.8:
                col = brk[4]
            else:
                col = brk[2]
            c.set(px, py, col)

    c.hline(12, 19, 45, brk[1])
    c.hline(13, 17, 45, brk[3])

    c.hline(9, 21, 38, brk[6])
    c.hline(17, 21, 38, brk[3])
    c.hline(10, 20, 41, brk[3])
    for wx, wy, wc in (
        (11, 37, kin[4]), (12, 37, kin[3]), (14, 40, kin[3]),
        (15, 40, aka[5]), (13, 43, stn[5]), (18, 39, aka[4]),
    ):
        c.set(wx, wy, wc)

    c.ellipse_fill(15.5, 33.2, 8.8, 2.6, brk[2])
    c.ellipse_fill(15.3, 33.0, 8.2, 2.2, brk[5])
    for rx in range(8, 17):
        c.set(rx, 31 if 11 <= rx <= 19 else 32, aka[6])
    c.ellipse_fill(15.5, 33.2, 6.6, 1.5, soil[1])
    c.hline(11, 19, 33, soil[2])
    for sx, sy, sc in ((11, 33, stn[5]), (12, 34, stn[4]), (18, 33, stn[5]), (19, 34, stn[3])):
        c.set(sx, sy, sc)
    c.hline(9, 22, 35, brk[5])
    c.hline(10, 16, 35, aka[6])
    c.hline(18, 22, 35, brk[3])
    c.hline(9, 22, 36, brk[2])

    trunk_pixels = [
        (14, 34, eth[2]), (15, 34, eth[4]), (16, 34, eth[3]), (17, 34, wood[1]),
        (14, 33, eth[4]), (15, 33, stn[5]), (16, 33, eth[3]), (17, 33, wood[1]),
        (14, 32, eth[4]), (15, 32, stn[5]), (16, 32, eth[2]),
        (14, 31, eth[3]), (15, 31, eth[5]), (16, 31, eth[2]),
        (15, 30, eth[5]), (16, 30, eth[3]), (17, 30, wood[1]),
        (15, 29, stn[5]), (16, 29, eth[3]), (17, 29, wood[1]),
        (15, 28, eth[4]), (16, 28, eth[3]),
        (14, 27, eth[4]), (15, 27, eth[5]), (16, 27, eth[2]),
        (14, 26, eth[5]), (15, 26, eth[3]), (16, 26, wood[1]),
        (13, 25, eth[4]), (12, 24, eth[5]), (11, 23, eth[3]), (10, 22, eth[4]),
        (15, 25, eth[4]), (15, 24, eth[3]), (15, 23, eth[2]),
        (17, 25, eth[3]), (18, 24, eth[4]), (19, 23, eth[3]), (20, 22, wood[2]),
    ]
    for tx, ty, tc in trunk_pixels:
        c.set(tx, ty, tc)

    clusters = [
        (15.0, 9.0, 6.2, 5.2),
        (8.5, 15.0, 5.8, 4.8),
        (22.5, 14.5, 5.8, 4.8),
        (7.5, 21.0, 5.2, 4.0),
        (24.0, 20.5, 5.2, 4.2),
        (15.5, 16.0, 6.5, 5.0),
        (14.5, 20.5, 5.5, 3.8),
    ]

    for ccx, ccy, crx, cry in clusters:
        for y in range(int(ccy - cry - 1), int(ccy + cry + 2)):
            for x in range(int(ccx - crx - 1), int(ccx + crx + 2)):
                dx = (x - ccx) / crx
                dy = (y - ccy) / cry
                jag = 0.14 * (((x * 7 + y * 13) % 5) - 2) / 2.0
                if dx * dx + dy * dy <= 1.0 + jag:
                    c.set(x, y, mid[1] if (y > ccy + 1 or x > ccx + 2) else mid[2])

    render_order = [5, 0, 2, 1, 4, 3, 6]
    for idx in render_order:
        ccx, ccy, crx, cry = clusters[idx]
        for y in range(int(ccy - cry), int(ccy + cry + 1)):
            for x in range(int(ccx - crx), int(ccx + crx + 1)):
                if c.get(x, y)[3] == 0:
                    continue
                dx = (x - ccx) / crx
                dy = (y - ccy) / cry
                d2 = dx * dx + dy * dy
                if d2 > 0.88:
                    continue
                light = -(dx * 0.55 + dy * 0.75)
                leaf_pat = (x * 3 + y * 5 + idx) % 4
                if light > 0.38:
                    col = mid[7] if leaf_pat == 0 else mid[6]
                elif light > 0.10:
                    col = mid[6] if leaf_pat == 1 else (mos[5] if leaf_pat == 2 else mid[5])
                elif light > -0.22:
                    col = mid[4] if leaf_pat % 2 == 0 else mos[3]
                else:
                    col = mid[2] if leaf_pat != 0 else fol[1]
                c.set(x, y, col)

    pocket_shadows = [
        (12, 13, mid[1]), (13, 13, fol[0]), (18, 13, mid[1]), (19, 14, fol[0]),
        (11, 18, fol[0]), (12, 19, mid[1]), (19, 18, fol[0]), (20, 19, mid[1]),
    ]
    for px, py, pc in pocket_shadows:
        c.set(px, py, pc)

    leaf_tips = [
        (14, 3, mid[6]), (17, 3, mid[5]), (9, 8, mid[6]), (5, 11, mid[6]),
        (2, 15, mid[5]), (2, 21, mid[4]), (27, 11, mid[5]), (29, 19, mid[3]),
        (28, 23, mid[2]), (5, 24, mid[3]),
    ]
    for lx, ly, lc in leaf_tips:
        c.set(lx, ly, lc)

    olives = [
        (9, 17, ink[1]), (10, 17, ink[2]),
        (15, 14, mos[4]),
        (21, 16, ink[1]), (21, 17, ink[2]),
        (13, 21, mos[5]),
        (24, 22, ink[1]),
    ]
    for ox, oy, oc in olives:
        c.set(ox, oy, oc)

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c05-espresso-art-frm (2x2 = 32x32, FormClass B slim)
#    Slim walnut framed minimalist botanical coffee-bean and moka-pot illustration poster
# ---------------------------------------------------------------------------
def draw_espresso_art_frm(R: dict, allowed: set) -> Canvas:
    c = Canvas(2, 2, R, allowed)
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    stl = R["steel"]
    kuro = R["kuro"]
    ora = R["orange"]
    fol = R["foliage"]
    mid = R["midori"]
    red = R["red"]
    stn = R["stone"]
    pav = R["pavement"]

    c.hline(4, 29, 29, pav[1])
    c.vline(29, 4, 29, pav[1])

    # Class B Slim Walnut Frame (2px frame + 1px slim 3/4 top edge)
    c.hline(3, 28, 2, ced[5])
    c.hline(20, 28, 2, wood[4])
    c.set(3, 2, dw[1])
    c.set(28, 2, dw[0])

    c.rect(3, 3, 28, 28, dw[1])
    c.rect(4, 3, 27, 27, wood[4])
    c.vline(27, 3, 27, wood[2])
    c.hline(4, 27, 27, wood[3])
    c.hline(4, 18, 3, ced[4])
    c.vline(4, 3, 18, ced[4])

    # Museum Mat Board
    c.rect(5, 4, 26, 26, wht[6])
    c.hline(5, 26, 4, crm[4])
    c.vline(5, 4, 26, crm[5])

    # Recessed Poster Canvas (x=7..24, y=6..24)
    c.rect(7, 6, 24, 24, kin[5])
    c.hline(7, 24, 6, kin[3])
    c.vline(7, 6, 24, kin[4])

    # Warm terracotta sun circle motif behind moka pot
    c.ellipse_fill(14.0, 14.0, 4.6, 4.6, kin[3])
    c.ellipse_fill(13.8, 13.8, 3.8, 3.8, ora[5])

    # Editorial minimalist header/footer lines
    c.hline(9, 13, 8, stn[2])
    c.hline(9, 12, 23, stn[3])

    # Bialetti-style Octagonal Moka Pot Illustration (x=9..16, y=10..21)
    c.set(12, 10, kuro[1])
    c.hline(10, 14, 11, stl[5])
    c.set(14, 11, stl[3])
    c.set(9, 12, stl[5])
    for my in range(12, 16):
        c.set(10, my, stl[6])
        c.set(11, my, stl[5])
        c.set(12, my, stl[4])
        c.set(13, my, stl[3])
        c.set(14, my, stl[2])
    c.set(15, 12, kuro[1])
    c.set(16, 12, kuro[1])
    c.set(16, 13, kuro[1])
    c.set(16, 14, kuro[1])
    c.set(15, 15, kuro[2])
    c.hline(11, 13, 16, stl[2])
    c.set(11, 16, stl[4])
    for my in range(17, 22):
        c.set(10, my, stl[5])
        c.set(11, my, stl[6] if my >= 18 else stl[4])
        c.set(12, my, stl[4])
        c.set(13, my, stl[3])
        c.set(14, my, stl[1])
    c.set(13, 18, ora[4])

    # Botanical Coffee Branch Illustration on right (x=18..23, y=8..20)
    stem = [(19, 20), (19, 19), (20, 18), (20, 17), (20, 16), (20, 15), (20, 14), (20, 13), (21, 12), (21, 11), (22, 10)]
    for sx, sy in stem:
        c.set(sx, sy, wood[3])

    leaves = [
        (19, 11, fol[5]), (18, 10, fol[4]), (19, 10, mid[5]),
        (22, 9, fol[5]), (23, 9, fol[4]), (22, 8, mid[5]),
        (18, 15, fol[4]), (17, 14, fol[5]), (18, 14, fol[3]),
        (21, 15, fol[5]), (22, 14, fol[4]), (23, 14, fol[3]), (22, 15, mid[4]),
        (21, 19, fol[4]), (22, 18, fol[5]), (22, 19, fol[3]),
    ]
    for lx, ly, lc in leaves:
        c.set(lx, ly, lc)

    cherries = [
        (20, 12, red[4]), (21, 13, red[3]),
        (19, 16, red[4]), (21, 16, red[3]),
        (19, 18, red[3]),
    ]
    for rx, ry, rc in cherries:
        c.set(rx, ry, rc)

    # Distinct roasted coffee bean emblem with dark center cleft at lower-right (x=15..18, y=20..22)
    c.rect(16, 20, 18, 22, wood[4])
    c.set(16, 20, wood[5])
    c.set(18, 22, wood[3])
    c.set(16, 22, dw[1])  # diagonal roasted bean cleft
    c.set(17, 21, dw[1])
    c.set(18, 20, dw[1])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c05-open-sign-hang (1x1 = 16x16, FormClass B)
#    Wooden hanging café door plaque painted deep forest green with crisp cream 'OPEN' lettering
# ---------------------------------------------------------------------------
def draw_open_sign_hang(R: dict, allowed: set) -> Canvas:
    c = Canvas(1, 1, R, allowed)
    fol = R["foliage"]
    grn = R["green"]
    crm = R["cream"]
    yel = R["yellow"]
    strw = R["straw"]
    ink = R["ink"]

    # Brass glass-door suction/hook stud
    c.set(7, 0, yel[5])
    c.set(8, 0, yel[3])
    c.set(7, 1, yel[4])
    c.set(8, 1, yel[2])

    # Braided twine hanging cord
    c.set(6, 2, strw[4])
    c.set(5, 3, strw[4])
    c.set(4, 3, strw[3])
    c.set(3, 4, strw[4])
    c.set(9, 2, strw[3])
    c.set(10, 3, strw[3])
    c.set(11, 3, strw[2])
    c.set(12, 4, strw[3])

    # Forest-green wooden plaque (x=0..15, y=5..14)
    c.hline(1, 14, 5, grn[2])
    c.hline(1, 9, 5, grn[3])
    c.set(3, 5, yel[4])
    c.set(12, 5, yel[4])

    for py in range(6, 13):
        c.hline(1, 14, py, grn[1] if py <= 9 else fol[2])
        c.set(0, py, fol[0])
        c.set(15, py, fol[0])

    c.hline(1, 14, 6, grn[2])
    c.hline(1, 14, 13, fol[1])
    c.set(0, 13, fol[0])
    c.set(15, 13, fol[0])
    c.hline(1, 14, 14, ink[0])

    # Crisp 'OPEN' lettering (y=7..11, x=1..14)
    # O (x=1..3)
    c.set(1, 7, crm[4])
    c.set(2, 7, crm[6])
    c.set(3, 7, crm[4])
    for oy in (8, 9, 10):
        c.set(1, oy, crm[6])
        c.set(3, oy, crm[6])
    c.set(1, 11, crm[4])
    c.set(2, 11, crm[6])
    c.set(3, 11, crm[4])

    # P (x=5..7)
    for py in range(7, 12):
        c.set(5, py, crm[6])
    c.set(6, 7, crm[6])
    c.set(7, 7, crm[5])
    c.set(7, 8, crm[6])
    c.set(6, 9, crm[6])
    c.set(7, 9, crm[5])

    # E (x=9..10)
    for ey in range(7, 12):
        c.set(9, ey, crm[6])
    c.set(10, 7, crm[6])
    c.set(10, 9, crm[5])
    c.set(10, 11, crm[6])

    # N (x=12..14 — crisp diagonal top-left to bottom-right without M-blob)
    for ny in range(7, 12):
        c.set(12, ny, crm[6])
        c.set(14, ny, crm[6])
    c.set(14, 7, crm[5])
    c.set(13, 8, crm[6])
    c.set(13, 9, crm[5])

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c05-coat-basket-seat (1x1 = 16x16, FormClass A)
#    Compact foldable canvas-and-wood café floor basket designed for guests' handbags beside chairs
# ---------------------------------------------------------------------------
def draw_coat_basket_seat(R: dict, allowed: set) -> Canvas:
    c = Canvas(1, 1, R, allowed)
    wood = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    crm = R["cream"]
    kin = R["kinari"]
    cha = R["cha"]
    yel = R["yellow"]
    mos = R["moss"]
    pav = R["pavement"]
    asp = R["asphalt"]

    c.hline(3, 14, 15, pav[0])
    c.hline(4, 13, 14, asp[1])
    c.set(14, 14, pav[0])

    # Class A 3/4 Rectangular Open Top Plane (5px tall: y=1..5)
    c.hline(3, 12, 1, ced[5])
    c.set(2, 1, wood[3])
    c.set(13, 1, wood[2])
    c.hline(3, 12, 2, wood[3])

    c.rect(4, 2, 11, 4, crm[0])
    # Guest's caramel leather handbag with handle & brass clasp tucked inside basket
    c.hline(5, 9, 2, cha[5])
    c.hline(5, 10, 3, cha[4])
    c.hline(6, 9, 4, cha[3])
    c.set(7, 2, yel[4])
    c.set(10, 4, kin[4])
    c.set(11, 3, kin[5])

    for sy in range(2, 6):
        c.set(2, sy, wood[2])
        c.set(3, sy, ced[5])
        c.set(12, sy, ced[4])
        c.set(13, sy, dw[1])

    # 1px bright front wooden bar at y=5
    c.hline(2, 13, 5, ced[6])
    c.set(2, 5, wood[4])
    c.set(13, 5, wood[3])
    c.set(3, 5, yel[4])
    c.set(12, 5, yel[4])

    # Foldable wooden side legs & bottom dowel crossbar
    for ly in range(6, 15):
        c.set(2, ly, wood[2] if ly < 14 else dw[1])
        c.set(3, ly, ced[4] if ly < 13 else wood[3])
        c.set(12, ly, wood[3] if ly < 13 else wood[2])
        c.set(13, ly, dw[1])
    c.set(3, 10, yel[3])   # brass X-pivot rivet left
    c.set(12, 10, yel[2])  # brass X-pivot rivet right

    # Heavy natural canvas sling pouch (x=4..11, y=6..13)
    for cy in range(6, 13):
        for cx in range(4, 12):
            if cy == 6:
                col = crm[1] if cx >= 9 else crm[2]
            elif cy == 12 and (cx == 4 or cx == 11):
                col = pav[1]
            elif cx == 5:
                col = crm[4]  # natural vertical pleat shadow
            elif cx <= 8:
                col = crm[6] if cy <= 10 else crm[5]
            elif cx <= 10:
                col = crm[4] if cy <= 10 else crm[3]
            else:
                col = crm[2]
            c.set(cx, cy, col)

    c.hline(5, 10, 13, crm[2])
    c.hline(6, 8, 13, crm[3])

    # Minimalist forest-sage printed café stripe on canvas front
    c.hline(6, 9, 9, mos[2])
    c.set(7, 9, mos[3])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c05-speaker-vintage-cf (1x1 = 16x16, FormClass A)
#    Warm walnut bookshelf café audio speaker with woven cream grille and brass badge
# ---------------------------------------------------------------------------
def draw_speaker_vintage_cf(R: dict, allowed: set) -> Canvas:
    c = Canvas(1, 1, R, allowed)
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    crm = R["cream"]
    yel = R["yellow"]
    pav = R["pavement"]

    c.hline(3, 14, 15, pav[0])
    c.vline(14, 5, 14, pav[0])

    # Class A 3/4 Rectangular Rich Walnut Cabinet Top (5px top assembly: y=1..5)
    c.hline(2, 13, 1, dw[1])
    for ty in range(2, 5):
        c.set(2, ty, dw[2])
        for tx in range(3, 13):
            if (tx + ty * 2) % 5 == 0:
                c.set(tx, ty, wood[6])
            elif tx <= 8:
                c.set(tx, ty, wood[5])
            else:
                c.set(tx, ty, wood[4])
        c.set(13, ty, dw[1])

    # 1px crisp front walnut bevel highlight (y=5)
    c.hline(2, 13, 5, ced[5])
    c.hline(9, 13, 5, wood[6])
    c.set(2, 5, wood[3])
    c.set(13, 5, dw[1])

    # Front Vertical Speaker Face (y=6..14, x=2..13)
    c.vline(2, 6, 14, dw[1])
    c.vline(13, 6, 14, dw[0])
    c.hline(2, 13, 14, dw[1])

    c.hline(3, 12, 6, dw[2])   # 1px recessed eave shadow under front walnut lip
    c.vline(3, 6, 13, wood[4])
    c.vline(12, 6, 13, wood[2])
    c.hline(3, 12, 13, wood[3])

    # Woven vintage cream/oatmeal tweed acoustic grille (x=4..11, y=7..12)
    for gy in range(7, 13):
        for gx in range(4, 12):
            weave = (gx + gy) % 2 == 0
            dist2 = (gx - 7.5) ** 2 + (gy - 10.0) ** 2
            if dist2 <= 3.6:
                col = crm[3] if weave else crm[2]
            elif gx <= 8 and gy <= 9:
                col = crm[6] if weave else crm[4]
            else:
                col = crm[4] if weave else crm[3]
            c.set(gx, gy, col)

    # Gleaming vintage brass logo script & corner badge
    c.set(7, 8, yel[5])
    c.set(8, 8, yel[4])
    c.set(10, 12, yel[4])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c05-wifi-qr-stand (1x1 = 16x16, FormClass B)
#     Tiny walnut acrylic café counter plaque displaying crisp mini Wi-Fi icon and QR square
# ---------------------------------------------------------------------------
def draw_wifi_qr_stand(R: dict, allowed: set) -> Canvas:
    c = Canvas(1, 1, R, allowed)
    dw = R["darkwood"]
    wood = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    cw = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    teal = R["teal"]
    ink = R["ink"]
    kuro = R["kuro"]
    yel = R["yellow"]
    pav = R["pavement"]

    c.hline(3, 14, 15, pav[0])
    c.set(14, 14, pav[0])

    # Lower 3/4 Walnut Wooden Base Block (x=2..13, y=11..14)
    c.hline(3, 12, 11, ced[4])
    c.set(2, 11, wood[2])
    c.set(13, 11, dw[1])
    c.hline(2, 13, 12, ced[5])
    c.hline(9, 13, 12, wood[4])
    c.set(2, 12, wood[2])
    c.set(13, 12, dw[1])
    c.hline(4, 11, 11, dw[2])

    c.hline(2, 13, 13, wood[4])
    c.hline(9, 13, 13, wood[3])
    c.set(2, 13, dw[1])
    c.set(13, 13, dw[0])
    c.set(7, 13, yel[4])
    c.set(8, 13, yel[3])
    c.hline(2, 13, 14, dw[1])

    # Upper Slim Clear-Acrylic & White Card Plaque (x=3..12, y=1..11, Class B slim!)
    c.hline(4, 11, 1, gls[6])
    c.set(4, 1, wht[6])
    c.vline(3, 2, 11, gls[5])
    c.set(3, 2, gls[6])
    c.vline(12, 2, 11, teal[2])
    c.set(12, 2, gls[4])

    for py in range(2, 11):
        for px in range(4, 12):
            c.set(px, py, wht[6] if px <= 9 else cw[5])

    # Mini Wi-Fi Wave & Dot Icon (y=2..4)
    c.set(6, 2, teal[3])
    c.set(7, 2, blu[3])
    c.set(8, 2, blu[3])
    c.set(9, 2, teal[3])
    c.set(5, 3, teal[4])
    c.set(10, 3, teal[4])
    c.set(7, 4, blu[1])
    c.set(8, 4, blu[1])

    # Mini Pixel QR Code Matrix (x=5..10, y=6..10)
    qr_dark = [
        (5, 6, ink[0]), (6, 6, ink[0]),
        (5, 7, ink[0]),
        (9, 6, ink[0]), (10, 6, ink[0]),
        (10, 7, ink[0]),
        (5, 9, ink[0]),
        (5, 10, ink[0]), (6, 10, ink[0]),
        (7, 7, kuro[2]), (8, 8, ink[1]), (7, 8, ink[0]),
        (9, 8, kuro[2]), (8, 9, ink[1]), (10, 9, ink[0]),
        (8, 10, kuro[2]), (10, 10, ink[0]),
    ]
    for qx, qy, qc in qr_dark:
        c.set(qx, qy, qc)

    return c


def render_preview_4x(items: list[tuple[str, Canvas]]) -> None:
    """Render a clean 4x nearest-neighbor inspection sheet over neutral slate checkerboard."""
    scale = 4
    pad = 16
    cols = 5
    cell_w = 48 * scale + pad * 2
    cell_h = 48 * scale + pad * 2
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (44, 42, 56, 255))

    for idx, (_item_id, canvas) in enumerate(items):
        col = idx % cols
        row = idx // cols
        ox = col * cell_w
        oy = row * cell_h

        up = canvas.img.resize((canvas.w * scale, canvas.h * scale), Image.Resampling.NEAREST)
        bx = ox + (cell_w - up.width) // 2
        by = oy + (cell_h - up.height) // 2

        bg = Image.new("RGBA", (up.width, up.height), (62, 60, 76, 255))
        bg_px = bg.load()
        for y in range(up.height):
            for x in range(up.width):
                if ((x // 8) + (y // 8)) % 2 == 1:
                    bg_px[x, y] = (52, 50, 66, 255)
        sheet.paste(bg, (bx, by))
        sheet.alpha_composite(up, (bx, by))

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH, "PNG")


def main() -> None:
    ramps, allowed = load_palette()
    builders = [
        ("mo2k-c05-pendant-light-3", draw_pendant_light_3),
        ("mo2k-c05-wall-shelf-cups", draw_wall_shelf_cups),
        ("mo2k-c05-photo-mirror-cf", draw_photo_mirror_cf),
        ("mo2k-c05-flower-cart-cf", draw_flower_cart_cf),
        ("mo2k-c05-plant-olive-cafe", draw_plant_olive_cafe),
        ("mo2k-c05-espresso-art-frm", draw_espresso_art_frm),
        ("mo2k-c05-open-sign-hang", draw_open_sign_hang),
        ("mo2k-c05-coat-basket-seat", draw_coat_basket_seat),
        ("mo2k-c05-speaker-vintage-cf", draw_speaker_vintage_cf),
        ("mo2k-c05-wifi-qr-stand", draw_wifi_qr_stand),
    ]

    rendered: list[tuple[str, Canvas]] = []
    for item_id, fn in builders:
        canvas = fn(ramps, allowed)
        out_file = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_file)
        rendered.append((item_id, canvas))
        print(f"Wrote {out_file.relative_to(ROOT)} ({canvas.w}x{canvas.h})")

    render_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
