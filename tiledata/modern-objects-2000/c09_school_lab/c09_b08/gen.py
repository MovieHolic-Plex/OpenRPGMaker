#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c09_b08:
체육관·운동장·강당 스포츠 기물 10종 (School Gym, Yard & Auditorium Sports Props).

100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
Strict Form-Class A/B/C physical-depth 3/4 orthographic perspective.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hv = h.lstrip("#")
            r, g, b = int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)


def draw_small_ball(c: Canvas, cx: int, cy: int, kind: str) -> None:
    """Draw a crisp 6x6 sports ball (basketball, volleyball, soccer) centered around (cx, cy)."""
    x0, y0 = cx - 3, cy - 3
    mask = [
        " #### ",
        "######",
        "######",
        "######",
        "######",
        " #### ",
    ]
    if kind == "bball":
        outline = P["orange"][0]
        dark = P["orange"][2]
        mid = P["orange"][3]
        bright = P["orange"][4]
        spec = P["orange"][5]
        seam = P["wood"][1]
        for dy in range(6):
            for dx in range(6):
                if mask[dy][dx] != "#":
                    continue
                is_edge = dy in (0, 5) or dx in (0, 5)
                if is_edge and (dx + dy >= 6):
                    col = outline
                elif is_edge:
                    col = dark
                elif dx <= 2 and dy <= 2:
                    col = bright
                elif dx + dy >= 7:
                    col = dark
                else:
                    col = mid
                c.set(x0 + dx, y0 + dy, col)
        c.set(x0 + 1, y0 + 1, spec)
        for dx, dy in [(3, 1), (3, 2), (3, 3), (3, 4), (1, 3), (2, 3), (4, 2)]:
            c.set(x0 + dx, y0 + dy, seam)
    elif kind == "vball":
        for dy in range(6):
            for dx in range(6):
                if mask[dy][dx] != "#":
                    continue
                is_edge = dy in (0, 5) or dx in (0, 5)
                if is_edge and (dx + dy >= 6):
                    col = P["coolwhite"][0]
                elif dx + dy in (3, 4):
                    col = P["yellow"][4] if dy <= 2 else P["yellow"][3]
                elif dx >= 3 and dy <= 2:
                    col = P["blue"][4]
                elif dx + dy >= 7:
                    col = P["coolwhite"][2]
                else:
                    col = P["white"][6] if (dx <= 2 and dy <= 2) else P["white"][4]
                c.set(x0 + dx, y0 + dy, col)
    else:
        for dy in range(6):
            for dx in range(6):
                if mask[dy][dx] != "#":
                    continue
                is_edge = dy in (0, 5) or dx in (0, 5)
                if is_edge and (dx + dy >= 6):
                    col = P["coolwhite"][0]
                elif dx + dy >= 7:
                    col = P["coolwhite"][2]
                elif dx <= 2 and dy <= 2:
                    col = P["white"][6]
                else:
                    col = P["white"][5]
                c.set(x0 + dx, y0 + dy, col)
        for dx, dy in [(2, 2), (3, 2), (1, 4), (4, 3), (4, 1)]:
            c.set(x0 + dx, y0 + dy, P["kuro"][1])


# ==============================================================================
# 1. mo2k-c09-basketball-hoop (48x48, Class C)
# ==============================================================================
def gen_basketball_hoop() -> Image.Image:
    c = Canvas(48, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    og = P["orange"]
    rd = P["red"]

    # Ground shadow under portable base & overhanging hoop drop zone
    c.rect(14, 43, 35, 45, sh1)
    c.rect(15, 42, 34, 44, sh0)
    c.ellipse_fill(23.5, 45.2, 5.2, 1.3, sh1)

    # Rear transport wheels peeking from behind base
    c.rect(13, 35, 14, 39, P["kuro"][1])
    c.set(13, 36, st[3])
    c.rect(33, 35, 34, 39, P["kuro"][1])
    c.set(33, 36, st[3])

    # Weighted padded blue portable base (strictly vertical sides x=15..32)
    c.box_outline(15, 29, 32, 43, nv[0])
    c.rect(16, 30, 31, 34, bl[3])
    c.hline(16, 31, 30, bl[4])
    c.hline(16, 25, 31, bl[4])
    c.rect(21, 30, 26, 33, bl[1])  # mast anchor socket recess
    # 1px bright front lip at y=35 + 1px seam at y=36
    c.hline(16, 31, 35, bl[5])
    c.hline(16, 31, 36, bl[1])
    # Front vertical padded apron y=37..42 with vertical cushion panels & gym stripe
    c.rect(16, 37, 31, 42, bl[2])
    for px in range(17, 31):
        if px not in (20, 24, 27):
            c.vline(px, 37, 41, bl[3] if px < 26 else bl[2])
    c.vline(16, 37, 41, bl[4])
    c.hline(18, 29, 39, wh[5])
    c.rect(22, 38, 25, 40, P["yellow"][4])

    # Diagonal rear steel ballast struts
    c.line(18, 32, 22, 24, st[2])
    c.line(19, 32, 22, 25, st[4])
    c.line(29, 32, 25, 24, st[1])
    c.line(28, 32, 25, 25, st[3])

    # Slender padded blue pole protector sleeve (x=22..25, y=22..33) so white net flares wider on both sides!
    c.rect(22, 22, 25, 33, nv[0])
    c.vline(22, 22, 32, bl[3])
    c.vline(23, 22, 32, bl[4])
    c.vline(24, 22, 32, bl[2])
    c.vline(25, 22, 32, nv[0])

    # Clear Acrylic Backboard (x=6..41, y=3..21) — slim 2px brushed aluminum frame
    c.box_outline(6, 3, 41, 21, st[1])
    c.hline(7, 40, 3, st[5])       # slim 1px top aluminum edge highlight
    c.box_outline(7, 4, 40, 20, wh[5])

    # Translucent acrylic glass interior (x=8..39, y=5..19)
    for y in range(5, 20):
        for x in range(8, 40):
            d = x + y
            if d in (19, 20, 21, 34, 35):
                col = gl[6]
            elif d in (22, 36):
                col = gl[5]
            elif y < 11 and x < 24:
                col = gl[4]
            else:
                col = gl[3]
            c.set(x, y, col)

    # Steel gooseneck upper arm & mounting plate visible THROUGH clear acrylic
    c.rect(22, 7, 25, 18, gl[2])
    c.hline(14, 33, 9, gl[2])
    c.hline(14, 33, 16, gl[2])
    c.rect(22, 7, 25, 17, st[3])

    # Crisp white inner shooter's square (x=18..29, y=10..17)
    c.box_outline(18, 10, 29, 17, wh[6])
    c.set(9, 6, wh[6])
    c.set(10, 6, wh[6])
    c.set(9, 7, wh[6])

    # Breakaway Orange Rim Bracket (x=21..26, y=17..19)
    c.rect(21, 17, 26, 19, og[2])
    c.hline(22, 25, 17, og[4])

    # Airy White Diamond-Mesh Net hanging from rim (y=22..32, tapering x=17..30 -> x=19..28)
    for ny in range(22, 33):
        t = (ny - 22) / 10.0
        lx = int(round(17 + 2.0 * t))
        rx = int(round(30 - 2.0 * t))
        for nx in range(lx, rx + 1):
            if nx == lx or nx == rx:
                c.set(nx, ny, wh[6] if nx == lx else cw[3])
            elif (nx + ny) % 3 == 0 or (nx - ny) % 3 == 0:
                c.set(nx, ny, wh[6] if nx < 24 else cw[4])
        if ny == 32:
            for nx in range(lx, rx + 1, 2):
                c.set(nx, ny, wh[5])

    # 3/4 Oval Orange Steel Hoop Rim (x=16..31, y=18..23 — clear 6px 3/4 oval opening!)
    c.hline(18, 29, 18, rd[1])
    c.hline(18, 29, 19, og[3])
    for ry in (19, 20, 21, 22):
        c.set(16, ry, rd[0])
        c.set(17, ry, og[4])
        c.set(30, ry, og[3])
        c.set(31, ry, rd[0])
    # Front arc of rim (y=22..23) with crisp white net attachment loops
    c.hline(18, 29, 22, og[5])
    c.hline(17, 30, 23, og[3])
    for nx in range(18, 30, 2):
        c.set(nx, 23, wh[6])

    return c.img


# ==============================================================================
# 2. mo2k-c09-ball-cage-gym (32x32, Class C)
# ==============================================================================
def gen_ball_cage_gym() -> Image.Image:
    c = Canvas(32, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    st = P["steel"]
    bl = P["blue"]
    wh = P["white"]

    # Ground cast shadow
    c.rect(4, 28, 28, 30, sh1)
    c.rect(5, 27, 27, 29, sh0)

    # Side blue-rubber push handles at upper left & right (x=1..2 and x=29..30, y=8..11)
    c.rect(1, 8, 2, 11, P["navy"][0])
    c.set(2, 8, bl[4])
    c.vline(1, 9, 10, bl[3])
    c.rect(29, 8, 30, 11, P["navy"][0])
    c.set(29, 8, bl[4])
    c.vline(30, 9, 10, bl[2])

    # Rear caster wheels (higher in Y for Class C 3/4 depth)
    for wx in (6, 24):
        c.rect(wx, 25, wx + 1, 27, P["kuro"][1])
        c.set(wx, 25, st[3])

    # Rear upper steel rim bar (y=5..6, x=4..27)
    c.hline(4, 27, 5, st[1])
    c.hline(4, 27, 6, st[4])

    # Interior lower-layer sports balls (y=13..24) visible inside the wire cage
    c.rect(5, 12, 26, 24, P["kuro"][1])
    draw_small_ball(c, 8, 21, "bball")
    draw_small_ball(c, 14, 22, "soccer")
    draw_small_ball(c, 20, 21, "vball")
    draw_small_ball(c, 24, 21, "bball")
    draw_small_ball(c, 10, 16, "vball")
    draw_small_ball(c, 17, 16, "bball")
    draw_small_ball(c, 23, 16, "soccer")

    # Overflowing top-layer balls mounded inside the 3/4 cage mouth (y=4..12)
    draw_small_ball(c, 9, 8, "bball")
    draw_small_ball(c, 16, 7, "vball")
    draw_small_ball(c, 22, 8, "soccer")
    draw_small_ball(c, 7, 11, "soccer")
    draw_small_ball(c, 13, 11, "bball")
    draw_small_ball(c, 19, 11, "bball")
    draw_small_ball(c, 24, 11, "vball")

    # Front & outer steel tubular cage frame (strictly vertical posts x=3..4 and x=27..28)
    c.vline(3, 6, 26, st[0])
    c.vline(4, 6, 26, st[5])
    c.vline(27, 6, 26, st[4])
    c.vline(28, 6, 26, st[0])
    c.set(4, 5, st[5])
    c.set(27, 5, st[4])

    # Front horizontal top steel rim bar (y=11..12) — crosses IN FRONT of top balls!
    c.hline(4, 27, 11, st[6])
    c.hline(4, 27, 12, st[2])

    # Front vertical & horizontal wire mesh bars (y=13..24)
    for vx in (8, 12, 16, 20, 24):
        for vy in range(13, 25):
            c.set(vx, vy, st[5] if vy % 2 == 0 else st[4])
    for hy in (16, 20):
        for hx in range(5, 27):
            c.set(hx, hy, st[5])
            if hx in (8, 12, 16, 20, 24):
                c.set(hx, hy, st[6])

    # Blue school gym ID plate clipped on center-front wire grid (x=12..19, y=15..18)
    c.rect(12, 15, 19, 18, P["navy"][0])
    c.rect(13, 16, 18, 17, bl[3])
    c.hline(14, 17, 16, wh[5])

    # Bottom steel base chassis bar (y=25..26)
    c.hline(3, 28, 25, st[5])
    c.hline(3, 28, 26, st[1])

    # Front swivel caster wheels (y=27..30 at x=4..6 and x=25..27)
    for wx in (4, 25):
        c.rect(wx, 27, wx + 2, 27, st[4])
        c.rect(wx, 28, wx + 2, 30, P["kuro"][1])
        c.set(wx + 1, 29, st[3])

    return c.img


# ==============================================================================
# 3. mo2k-c09-vaulting-box-gym (48x32, Class A)
# ==============================================================================
def gen_vaulting_box_gym() -> Image.Image:
    c = Canvas(48, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    cr = P["cream"]
    kn = P["kinari"]
    fw = P["floorwood"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]

    # Ground shadow across full ensemble
    c.rect(3, 29, 46, 30, sh1)
    c.hline(4, 45, 29, sh0)

    # --- PART A: Thick Blue Safety Landing Mat (x=21..45, y=13..28) ---
    # Strictly vertical outer walls, clean 9px 3/4 rectangular top deck (y=14..22)
    c.box_outline(21, 13, 45, 28, nv[0])
    for y in range(14, 23):
        for x in range(22, 45):
            if x == 33:
                col = bl[2]
            elif x == 34:
                col = bl[4]
            elif (x + y) in (39, 40, 41):
                col = bl[4]
            elif y <= 15:
                col = bl[4]
            else:
                col = bl[3]
            c.set(x, y, col)

    # Reinforced navy leather corner patches on top corners of safety mat
    for cx0, cy0 in [(22, 14), (42, 14), (22, 21), (42, 21)]:
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, nv[2])

    # 1px crisp bright front piping lip (y=23) + 4px rich shaded foam front face (y=24..27)
    c.hline(22, 44, 23, bl[5])
    c.hline(22, 44, 24, bl[1])
    c.rect(22, 25, 44, 27, bl[2])
    c.hline(22, 44, 27, bl[1])
    c.rect(25, 25, 28, 26, P["kuro"][1])  # left carry strap
    c.rect(38, 25, 41, 26, P["kuro"][1])  # right carry strap
    c.set(32, 26, P["yellow"][3])         # brass air grommets
    c.set(35, 26, P["yellow"][3])

    # --- PART B: Classic Stacked Wooden Vaulting Box (x=2..20, y=3..28) ---
    # Strictly vertical outer silhouette x=2..20 (Class A compliance: zero trapezoid tilt!)
    # 1) Plush Cream Leather Saddle Cushion Top:
    #    6px flat/padded 3/4 top deck (y=4..9) + 1px bright front lip (y=10) + 2px shaded vertical skirt (y=11..12)
    c.box_outline(2, 3, 20, 12, wd[1])
    c.set(2, 3, TRANSPARENT)
    c.set(20, 3, TRANSPARENT)
    c.hline(3, 19, 3, cr[1])
    for y in range(4, 10):
        for x in range(3, 20):
            if x in (4, 18):
                col = cr[3] if y % 2 == 0 else cr[4]
            elif y <= 5 and x <= 16:
                col = cr[6]
            elif y <= 8:
                col = cr[5]
            else:
                col = cr[4]
            c.set(x, y, col)
    # 1px bright front saddle edge lip (y=10)
    c.hline(3, 19, 10, cr[6])
    # 2px clearly shaded vertical leather front apron (y=11..12) + brown leather corner tabs!
    c.hline(3, 19, 11, kn[2])
    c.hline(3, 19, 12, cr[1])
    c.rect(3, 11, 4, 12, wd[3])
    c.rect(18, 11, 19, 12, wd[2])

    # 2) 4 Stacked Varnished Wooden Box Tiers (y=13..28, strictly vertical x=2..20)
    c.vline(2, 13, 28, dw[1])
    c.vline(20, 13, 28, dw[1])
    c.hline(3, 19, 13, dw[0])  # crisp 1px under-cushion eave shadow

    tier_rows = [(14, 16, 1), (18, 20, 2), (22, 24, 3), (26, 27, 4)]
    for idx, (ty0, ty1, _num) in enumerate(tier_rows):
        if idx > 0:
            c.hline(2, 20, ty0 - 1, dw[1])
        for ty in range(ty0, ty1 + 1):
            for tx in range(3, 20):
                if tx == 3:
                    col = cd[5]
                elif tx == 19:
                    col = fw[2]
                elif ty == ty0 and idx > 0:
                    col = cd[5]
                elif tx < 14:
                    col = fw[4] if (tx + idx) % 5 != 0 else cd[4]
                else:
                    col = fw[3]
                c.set(tx, ty, col)
        # Recessed dark hand-grip slot on front of each wooden section
        c.hline(13, 16, ty0 + 1, dw[0])
        # Crisp white painted tier number mark on left
        c.set(6, ty0, wh[5])
        if ty1 > ty0:
            c.set(6, ty0 + 1, wh[4])
        # Steel corner brackets
        c.set(3, ty0, P["steel"][3])
        c.set(19, ty0, P["steel"][2])

    c.hline(2, 20, 28, dw[0])
    c.rect(2, 28, 4, 29, P["kuro"][1])
    c.rect(18, 28, 20, 29, P["kuro"][1])

    # Contact occlusion where tall vaulting box meets left side of blue mat
    c.vline(21, 14, 28, nv[0])
    c.vline(22, 14, 22, bl[1])

    return c.img


# ==============================================================================
# 4. mo2k-c09-gym-bleachers (64x48, Class A)
# ==============================================================================
def gen_gym_bleachers() -> Image.Image:
    c = Canvas(64, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    st = P["steel"]
    cd = P["cedar"]
    fw = P["floorwood"]
    cr = P["cream"]
    dw = P["darkwood"]
    nv = P["navy"]
    yl = P["yellow"]

    # Ground shadow
    c.rect(3, 46, 61, 47, sh1)
    c.hline(4, 60, 46, sh0)

    # Strictly vertical outer steel frame boundary x=2..61
    # Rear steel safety guardrail (y=2..9, x=2..61)
    c.hline(3, 60, 2, st[1])
    c.hline(3, 60, 3, st[5])
    c.hline(3, 60, 4, st[1])
    c.hline(3, 60, 6, st[4])
    c.hline(3, 60, 7, st[1])
    # Vertical rear rail stanchions with crisp dark side outlines
    for px in (3, 15, 27, 36, 48, 60):
        if 3 < px < 60:
            c.vline(px - 1, 3, 8, st[1])
            c.vline(px + 1, 3, 8, st[1])
        c.vline(px, 2, 9, st[5])
    c.vline(2, 2, 45, st[0])
    c.vline(61, 2, 45, st[0])

    # Three stepped Class A seating tiers (6px flat 3/4 maple top deck + 1px lip + 1px eave + 4px riser)
    tiers = [
        (9, 14, 15, 16, 17, 20),
        (21, 26, 27, 28, 29, 32),
        (33, 38, 39, 40, 41, 45),
    ]

    for t_idx, (top0, top1, lip_y, eave_y, ris0, ris1) in enumerate(tiers):
        for y in range(top0, top1 + 1):
            is_groove = (y == top0 + 3)
            for x in range(3, 61):
                if x in (3, 60):
                    c.set(x, y, st[5] if y == top0 else (st[4] if x == 3 else st[3]))
                    continue
                if 28 <= x <= 35:
                    if x in (28, 35):
                        col = st[1]
                    elif (x + y) % 2 == 0:
                        col = st[4]
                    else:
                        col = st[3]
                    c.set(x, y, col)
                    continue
                if is_groove:
                    col = fw[2]
                elif y == top0:
                    col = cd[6] if x < 45 else cd[5]
                elif (x // 9 + t_idx) % 3 == 0 and y == top0 + 1:
                    col = cr[5]
                elif x > 50:
                    col = cd[4]
                else:
                    col = cd[5] if y < top0 + 3 else fw[4]
                c.set(x, y, col)

        for sx in (10, 20, 43, 53):
            c.set(sx, top1 - 1, P["white"][5])

        # 1px crisp bright front bullnose lip
        for x in range(3, 61):
            if x in (3, 60):
                c.set(x, lip_y, st[5] if x == 3 else st[3])
            elif 28 <= x <= 35:
                c.set(x, lip_y, yl[5] if x % 2 == 0 else yl[3])
            else:
                c.set(x, lip_y, cr[5] if x < 48 else cd[6])

        # 1px dark under-lip eave shadow
        c.hline(3, 60, eave_y, dw[0])

        if t_idx < 2:
            for y in range(ris0, ris1 + 1):
                for x in range(3, 61):
                    if x in (3, 60):
                        c.set(x, y, st[3] if x == 3 else st[2])
                    elif 28 <= x <= 35:
                        if y == ris0 + 1:
                            c.set(x, y, yl[4])
                        elif y > ris0 + 1:
                            c.set(x, y, st[3])
                        else:
                            c.set(x, y, P["kuro"][1])
                    elif y >= ris1 - 1:
                        c.set(x, y, P["kuro"][3] if y == ris1 - 1 else P["kuro"][2])
                    else:
                        if x in (9, 10, 21, 22, 41, 42, 53, 54):
                            c.set(x, y, st[3] if x % 2 == 1 else st[1])
                        else:
                            c.set(x, y, P["kuro"][0])
        else:
            c.rect(3, ris0, 60, ris1, nv[1])
            c.hline(3, 60, ris1, P["kuro"][0])
            c.rect(28, ris0, 35, ris1 - 1, st[2])
            c.hline(28, 35, ris0 + 1, yl[4])
            for lx in (4, 15, 26, 36, 47, 58):
                c.rect(lx, ris0, lx + 1, ris1 - 1, st[4])
                c.vline(lx + 1, ris0, ris1 - 1, st[2])
                c.rect(lx, ris1, lx + 1, ris1, P["kuro"][1])
            for hx in (9, 20, 41, 52):
                c.hline(hx, hx + 3, ris0 + 2, st[5])
                c.hline(hx, hx + 3, ris0 + 3, P["kuro"][0])

    return c.img


# ==============================================================================
# 5. mo2k-c09-scoreboard-gym (48x32, Class B)
# ==============================================================================
def draw_7seg(
    c: Canvas, x: int, y: int, digit: str,
    lit: tuple[int, int, int, int],
    core: tuple[int, int, int, int],
    dim: tuple[int, int, int, int],
    big: bool = True,
) -> None:
    segs_map = {
        "0": "abcdef",
        "1": "bc",
        "2": "abged",
        "3": "abgcd",
        "4": "fgbc",
        "5": "afgcd",
        "6": "afedcg",
        "7": "abc",
        "8": "abcdefg",
        "9": "abcdfg",
    }
    on = segs_map.get(digit, "")
    if big:
        coords = {
            "a": [(1, 0), (2, 0), (3, 0)],
            "f": [(0, 1), (0, 2), (0, 3)],
            "b": [(4, 1), (4, 2), (4, 3)],
            "g": [(1, 4), (2, 4), (3, 4)],
            "e": [(0, 5), (0, 6), (0, 7)],
            "c": [(4, 5), (4, 6), (4, 7)],
            "d": [(1, 8), (2, 8), (3, 8)],
        }
    else:
        coords = {
            "a": [(0, 0), (1, 0), (2, 0)],
            "f": [(0, 1)],
            "b": [(2, 1)],
            "g": [(0, 2), (1, 2), (2, 2)],
            "e": [(0, 3)],
            "c": [(2, 3)],
            "d": [(0, 4), (1, 4), (2, 4)],
        }
    for s, pts in coords.items():
        if s not in on:
            for dx, dy in pts:
                c.set(x + dx, y + dy, dim)
    for s in on:
        pts = coords[s]
        for idx, (dx, dy) in enumerate(pts):
            col = core if idx == len(pts) // 2 else lit
            c.set(x + dx, y + dy, col)


def gen_scoreboard_gym() -> Image.Image:
    c = Canvas(48, 32)
    st = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]

    # Wall drop shadow (Class B wall-mounted LED panel)
    c.rect(3, 29, 46, 30, P["pavement"][0])

    # Top wall-mounting steel hangers
    for mx in (7, 39):
        c.rect(mx, 1, mx + 1, 2, st[3])
        c.set(mx, 1, st[5])

    # Sleek Class B 2px brushed steel top & outer bezel (NO thick 5px forehead!)
    c.box_outline(2, 3, 45, 28, kr[0])
    c.hline(3, 44, 3, st[5])
    c.hline(3, 44, 4, st[2])
    c.vline(3, 4, 27, st[3])
    c.vline(44, 4, 27, st[2])
    c.hline(3, 44, 27, st[1])

    # Matte dark LED cabinet face (x=4..43, y=5..26)
    c.rect(4, 5, 43, 26, kr[0])
    c.box_outline(4, 5, 43, 26, nv[2])

    # --- Top Row (y=5..11): HOME badge | AMBER GAME CLOCK ("08:24") | GUEST badge ---
    c.rect(5, 6, 13, 9, rd[1])
    for hx in (6, 8, 10, 12):
        c.set(hx, 7, wh[6])
    c.rect(35, 6, 42, 9, gr[1])
    for gx in (36, 38, 40, 41):
        c.set(gx, 7, wh[6])

    # Center Amber Clock Window (x=14..33, y=5..11) — zero overlap with score boxes below!
    c.box_outline(14, 5, 33, 11, nv[3])
    c.rect(15, 6, 32, 10, P["ink"][0])
    draw_7seg(c, 15, 6, "0", yl[4], yl[5], P["ink"][0], big=False)
    draw_7seg(c, 19, 6, "8", yl[4], yl[5], P["ink"][0], big=False)
    c.set(23, 7, og[5])
    c.set(23, 9, og[5])
    draw_7seg(c, 25, 6, "2", yl[4], yl[5], P["ink"][0], big=False)
    draw_7seg(c, 29, 6, "4", yl[4], yl[5], P["ink"][0], big=False)

    # --- Middle Main Score Panels (y=12..22) ---
    # Left HOME Red LED Score ("84", x=5..17, y=12..22)
    c.box_outline(5, 12, 17, 22, kr[2])
    c.rect(6, 13, 16, 21, P["ink"][0])
    draw_7seg(c, 6, 13, "8", rd[4], rd[5], rd[0], big=True)
    draw_7seg(c, 12, 13, "4", rd[4], rd[5], rd[0], big=True)

    # Right GUEST Green LED Score ("79", x=30..42, y=12..22)
    c.box_outline(30, 12, 42, 22, kr[2])
    c.rect(31, 13, 41, 21, P["ink"][0])
    draw_7seg(c, 31, 13, "7", gr[4], gr[5], gr[0], big=True)
    draw_7seg(c, 37, 13, "9", gr[4], gr[5], gr[0], big=True)

    # Center PERIOD ("4") & Possession Arrows (x=19..28, y=14..21)
    c.hline(21, 26, 14, wh[4])
    c.set(19, 18, rd[5])
    c.vline(20, 17, 19, rd[4])
    draw_7seg(c, 22, 16, "4", og[4], yl[5], P["ink"][0], big=False)
    c.vline(27, 17, 19, gr[3])
    c.set(28, 18, gr[4])

    # --- Bottom Strip: Team Fouls & Center Horn Louver Grille (y=23..25) ---
    c.rect(6, 23, 15, 25, kr[1])
    for fx in (7, 9, 11):
        c.set(fx, 24, og[4])
    c.set(13, 24, kr[2])

    c.rect(19, 23, 28, 25, kr[2])
    for gx in range(20, 28, 2):
        c.set(gx, 24, st[3])

    c.rect(32, 23, 41, 25, kr[1])
    for fx in (34, 36):
        c.set(fx, 24, yl[4])
    c.set(38, 24, kr[2])

    return c.img


# ==============================================================================
# 6. mo2k-c09-soccer-goal-sch (64x48, Class C)
# ==============================================================================
def gen_soccer_goal_sch() -> Image.Image:
    c = Canvas(64, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    og = P["orange"]

    # Ground shadows
    c.hline(7, 56, 35, sh1)
    c.rect(5, 35, 8, 44, sh1)
    c.rect(55, 35, 59, 44, sh1)
    c.hline(6, 59, 43, sh1)
    c.rect(4, 43, 9, 45, sh0)
    c.rect(55, 43, 60, 45, sh0)

    # Rear galvanized ground anchor tube (y=33..34, x=7..56)
    c.hline(7, 56, 33, st[4])
    c.hline(7, 56, 34, st[1])
    for sx in (13, 46):
        c.rect(sx, 32, sx + 4, 34, og[1])
        c.hline(sx + 1, sx + 3, 32, og[4])
        c.hline(sx + 1, sx + 3, 33, og[3])

    # Side ground return tubes (strictly vertical x=6..7 and x=56..57)
    c.vline(6, 33, 42, st[4])
    c.vline(7, 33, 42, st[2])
    c.vline(56, 33, 42, st[4])
    c.vline(57, 33, 42, st[1])

    # Rear vertical net-tension struts behind posts
    c.vline(7, 6, 33, st[2])
    c.vline(56, 6, 33, st[2])

    # --- Recessed Rear Diamond-Mesh Net Wall (x=8..55, y=14..32) ---
    # Airy 5px diamond pitch in shaded coolwhite so the blazing white front posts pop!
    for y in range(14, 33):
        for x in range(8, 56):
            d1 = (x + y) % 5 == 0
            d2 = (x - y) % 5 == 0
            if d1 and d2:
                c.set(x, y, wh[4])
            elif d1 or d2:
                c.set(x, y, cw[2] if y < 25 else cw[1])

    # --- 3/4 Horizontal Top Net Roof (x=7..56, y=6..10) ---
    c.hline(6, 57, 5, st[5])
    c.hline(6, 57, 6, st[2])
    for ex in (5, 56):
        c.vline(ex, 5, 11, cw[0])
        c.vline(ex + 1, 5, 11, wh[5])
        c.vline(ex + 2, 5, 11, cw[2])

    for y in range(6, 11):
        for x in range(8, 56):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                c.set(x, y, wh[5])
            elif d1 or d2:
                c.set(x, y, cw[3])

    # --- Classic Soccer Ball inside the 3/4 goal mouth floor ---
    c.ellipse_fill(21.5, 40.5, 3.5, 1.3, sh0)
    draw_small_ball(c, 21, 38, "soccer")

    # --- Front Crisp White Tubular Goalposts & Crossbar (x=4..59, y=11..43) ---
    c.hline(5, 58, 10, cw[0])
    c.hline(5, 58, 11, wh[6])
    c.hline(5, 58, 12, wh[5])
    c.hline(7, 56, 13, cw[2])
    for cx0 in range(9, 55, 6):
        c.set(cx0, 13, P["red"][3])

    # Front Left Goalpost (strictly vertical!)
    c.vline(4, 11, 43, cw[0])
    c.vline(5, 11, 43, wh[6])
    c.vline(6, 11, 43, wh[4])
    c.vline(7, 13, 43, cw[1])
    c.hline(4, 7, 43, st[1])

    # Front Right Goalpost (strictly vertical!)
    c.vline(56, 13, 43, cw[0])
    c.vline(57, 11, 43, wh[6])
    c.vline(58, 11, 43, wh[4])
    c.vline(59, 11, 43, cw[0])
    c.hline(56, 59, 43, st[1])

    return c.img


# ==============================================================================
# 7. mo2k-c09-pullup-bar-yard (48x48, Class C)
# ==============================================================================
def gen_pullup_bar_yard() -> Image.Image:
    c = Canvas(48, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    st = P["steel"]
    cn = P["concrete"]
    cd = P["cedar"]

    posts = [
        (5, 6, "blue"),
        (18, 6, "yellow"),
        (31, 13, "blue"),
        (42, 20, "yellow"),
    ]

    c.hline(7, 17, 43, sh1)
    c.hline(20, 30, 44, sh1)
    c.hline(33, 41, 44, sh1)
    for px, _, _ in posts:
        c.rect(px - 2, 42, px + 4, 44, sh1)
        c.line(px + 1, 42, px + 5, 45, sh0)
        c.line(px + 2, 42, px + 6, 45, sh1)

    for px, _, _ in posts:
        c.rect(px - 2, 40, px + 2, 42, cn[4])
        c.hline(px - 1, px + 1, 39, cn[5])
        c.set(px - 3, 41, cn[3])
        c.set(px + 3, 41, cn[2])
        c.hline(px - 2, px + 2, 42, cn[2])
        c.hline(px - 2, px + 2, 43, cn[0])

    bars = [
        (6, 17, 9),
        (19, 30, 16),
        (32, 41, 23),
    ]
    for bx0, bx1, by in bars:
        c.hline(bx0, bx1, by - 1, st[1])
        c.hline(bx0, bx1, by, st[6])
        c.hline(bx0, bx1, by + 1, st[3])
        mid = (bx0 + bx1) // 2
        c.hline(mid - 2, mid + 2, by, P["white"][6])

    for p_idx, (px, top_y, color_kind) in enumerate(posts):
        if color_kind == "blue":
            out_c, hi_c, mid_c, sh_c = nv[0], bl[4], bl[3], bl[1]
            cap_hi, cap_mid, cap_out = yl[5], yl[3], P["straw"][0]
        else:
            out_c, hi_c, mid_c, sh_c = P["straw"][0], yl[5], yl[3], yl[1]
            cap_hi, cap_mid, cap_out = bl[5], bl[3], nv[0]

        for y in range(top_y + 2, 41):
            c.set(px - 1, y, hi_c)
            c.set(px, y, mid_c)
            c.set(px + 1, y, sh_c)
            if (y + p_idx * 3) % 9 == 0:
                c.set(px, y, st[4])
            elif (y + p_idx * 5) % 13 == 0:
                c.set(px + 1, y, cd[2])

        bar_ys = set()
        if p_idx in (0, 1):
            bar_ys.update([8, 9, 10])
        if p_idx in (1, 2):
            bar_ys.update([15, 16, 17])
        if p_idx in (2, 3):
            bar_ys.update([22, 23, 24])

        for y in range(top_y + 2, 41):
            if not (y in bar_ys and p_idx > 0 and y == (9 if p_idx == 1 else 16 if p_idx == 2 else 23)):
                c.set_if_empty(px - 2, y, out_c)
            c.set_if_empty(px + 2, y, out_c)

        for by in (9, 16, 23):
            if (by == 9 and p_idx in (0, 1)) or (by == 16 and p_idx in (1, 2)) or (by == 23 and p_idx in (2, 3)):
                c.rect(px - 1, by - 1, px + 1, by + 1, st[3])
                c.hline(px - 1, px + 1, by, st[5])
                c.set(px, by, st[1])

        c.hline(px - 1, px + 1, top_y - 1, cap_out)
        c.rect(px - 1, top_y, px + 1, top_y + 1, cap_mid)
        c.set(px - 1, top_y, cap_hi)
        c.set(px, top_y, cap_hi)
        c.set(px - 2, top_y + 1, cap_out)
        c.set(px + 2, top_y + 1, cap_out)

    return c.img


# ==============================================================================
# 8. mo2k-c09-school-podium-yd (48x32, Class A)
# ==============================================================================
def gen_school_podium_yd() -> Image.Image:
    c = Canvas(48, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    cn = P["concrete"]
    cd = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    yl = P["yellow"]

    # Ground shadow
    c.rect(3, 29, 46, 30, sh1)
    c.hline(4, 45, 29, sh0)

    # --- Back & Right Sky-Blue Painted Steel Safety Railing (y=3..10, x=11..45) ---
    # Posts spaced at (12, 19, 36, 44) so center microphone silhouette stands cleanly in open bay!
    c.hline(12, 44, 3, nv[0])
    c.hline(12, 44, 4, bl[5])
    c.hline(12, 44, 5, nv[1])
    c.hline(12, 44, 7, bl[4])
    for rx in (12, 19, 36, 44):
        c.vline(rx, 4, 10, bl[4])
        c.vline(rx + 1, 4, 10, nv[1])
    c.vline(44, 4, 17, bl[4])
    c.vline(45, 4, 17, nv[0])

    # --- Main Rostrum Platform (x=11..45, Class A: 8px 3/4 top deck y=10..17) ---
    c.box_outline(11, 10, 45, 28, cn[0])
    for y in range(10, 18):
        for x in range(12, 45):
            if y == 10 or x in (12, 44):
                col = cn[5] if x < 44 else cn[4]
            elif y in (12, 15):
                col = fw[2]
            elif (x + y) % 7 == 0:
                col = cd[5]
            else:
                col = cd[4] if y < 15 else fw[4]
            c.set(x, y, col)

    # 1px crisp bright concrete front lip (y=18) + 1px under-lip eave shadow (y=19)
    c.hline(12, 44, 18, cn[6])
    c.hline(12, 44, 19, cn[1])

    # Concrete front vertical facade wall (y=20..27, x=12..44)
    c.rect(12, 20, 44, 27, cn[4])
    c.hline(12, 44, 27, cn[2])
    for px0, px1 in [(14, 23), (33, 42)]:
        c.rect(px0, 21, px1, 25, cn[3])
        c.hline(px0, px1, 21, cn[1])
        c.vline(px0, 21, 25, cn[2])
        c.hline(px0, px1, 25, cn[5])
    # Center bronze/gold school emblem plaque
    c.rect(26, 21, 30, 25, dw[2])
    c.rect(27, 22, 29, 24, yl[3])
    c.set(27, 22, yl[5])

    # --- Left Stepped Concrete Stairs (x=2..11, strictly vertical outer wall at x=2) ---
    steps = [
        (8, 10, 13, 15),
        (5, 7, 16, 18),
        (2, 4, 19, 22),
    ]
    for sx0, sx1, ty0, ty1 in steps:
        c.vline(sx0, ty0, 28, cn[0])
        c.rect(sx0 + (1 if sx0 == 2 else 0), ty0, sx1, ty1, cn[5])
        c.hline(sx0 + (1 if sx0 == 2 else 0), sx1, ty0, cn[0])
        c.hline(sx0 + (1 if sx0 == 2 else 0), sx1, ty1 + 1, cn[6])
        c.rect(sx0 + (1 if sx0 == 2 else 0), ty1 + 2, sx1, 27, cn[3])
        c.hline(sx0, sx1, 28, cn[0])
        c.vline(sx1, ty1 + 2, 27, cn[1])

    # --- Compact Reading Table & Gleaming Chrome Microphone Stand (x=25..31) ---
    # Small wooden speech sheet stand + weighted mic base on front-center of deck
    c.rect(25, 14, 30, 16, dw[1])
    c.rect(26, 13, 29, 14, P["white"][6])  # principal's speech notes sheet
    # Chrome vertical mic stem rising clearly above rear blue rail to y=1..2
    c.vline(27, 2, 13, st[6])
    c.vline(28, 2, 13, st[1])
    c.vline(26, 3, 12, nv[0])  # subtle contrast edge against railing
    # Angled dark foam microphone head at y=1..2
    c.rect(25, 1, 27, 2, P["kuro"][1])
    c.set(25, 1, st[5])

    return c.img


# ==============================================================================
# 9. mo2k-c09-hurdle-cones-set (32x32, Class C)
# ==============================================================================
def gen_hurdle_cones_set() -> Image.Image:
    c = Canvas(32, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["steel"]
    og = P["orange"]

    # --- 1. Track-and-Field Striped Hurdle (back-left x=2..20, y=2..19) ---
    c.hline(3, 19, 19, sh1)
    for lx in (4, 17):
        c.vline(lx, 15, 19, st[4])
        c.vline(lx + 1, 15, 19, st[1])
        c.rect(lx - 1, 15, lx + 1, 15, P["kuro"][2])
        c.rect(lx, 19, lx + 1, 19, bl[3])
        c.vline(lx, 8, 13, st[5])
        c.vline(lx + 1, 8, 13, st[1])
        c.vline(lx, 13, 17, bl[4])
        c.vline(lx + 1, 13, 17, nv[1])

    # Hurdle top crossbar plank (x=2..20, y=2..7): 2px 3/4 top edge + 3px striped front face
    c.box_outline(2, 2, 20, 7, cw[0])
    for x in range(3, 20):
        stripe = ((x - 3) // 3) % 2 == 0
        c.set(x, 3, wh[6] if stripe else rd[5])
        c.set(x, 4, wh[5] if stripe else rd[4])
        for y in range(5, 7):
            c.set(x, y, wh[4] if stripe else rd[3])

    # --- 2. White Chalk Field-Line Roller / Lime Marker (right x=18..30, y=9..29) ---
    c.rect(19, 28, 29, 30, sh1)
    # Fresh white chalk line streak laid down behind the roller!
    c.hline(17, 24, 29, wh[6])
    c.hline(18, 24, 30, cw[3])

    c.line(24, 16, 28, 10, st[5])
    c.line(25, 16, 29, 10, st[2])
    c.rect(27, 9, 30, 10, rd[3])
    c.hline(27, 29, 9, rd[5])

    c.box_outline(19, 15, 28, 25, nv[0])
    c.rect(20, 16, 23, 18, wh[6])
    c.set(23, 18, cw[3])
    c.rect(24, 16, 27, 18, bl[4])
    c.hline(20, 27, 19, cw[5])
    c.rect(20, 20, 27, 24, bl[3])
    c.vline(20, 20, 24, bl[4])
    c.set(22, 23, wh[5])
    c.set(24, 24, wh[6])
    c.set(25, 23, wh[4])

    c.rect(19, 25, 21, 29, P["kuro"][1])
    c.set(20, 27, st[4])
    c.rect(26, 25, 28, 29, P["kuro"][1])
    c.set(27, 27, st[4])
    c.rect(22, 26, 25, 28, wh[6])

    # --- 3. Pair of Vibrant Orange Agility Cones (front-left x=2..17, y=18..29) ---
    def draw_cone(bx: int, by: int) -> None:
        c.rect(bx + 1, by + 2, bx + 8, by + 3, sh0)
        c.rect(bx, by, bx + 7, by + 2, og[0])
        c.hline(bx + 1, bx + 6, by, og[4])
        c.hline(bx + 1, bx + 6, by + 1, og[3])
        widths = [
            (bx + 1, bx + 6),
            (bx + 2, bx + 5),
            (bx + 2, bx + 5),
            (bx + 2, bx + 5),
            (bx + 3, bx + 4),
            (bx + 3, bx + 4),
        ]
        for idx, (lx, rx) in enumerate(widths):
            cy = by - 1 - idx
            is_band = idx in (1, 2)
            c.set(lx - 1, cy, cw[1] if is_band else og[0])
            c.set(rx + 1, cy, cw[1] if is_band else og[0])
            for x in range(lx, rx + 1):
                if is_band:
                    c.set(x, cy, wh[6] if x <= (lx + rx) // 2 else cw[3])
                else:
                    c.set(x, cy, og[5] if x == lx else (og[4] if x < rx else og[2]))
        c.hline(bx + 3, bx + 4, by - 7, og[0])

    draw_cone(2, 24)
    draw_cone(9, 27)

    return c.img


# ==============================================================================
# 10. mo2k-c09-archery-target-cl (32x48, Class C)
# ==============================================================================
def gen_archery_target_cl() -> Image.Image:
    c = Canvas(32, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    st = P["steel"]

    # Ground shadows connecting rear tripod leg (y=38) & front legs (y=44)
    c.line(15, 38, 25, 45, sh1)
    c.line(15, 38, 7, 45, sh1)
    c.rect(4, 44, 9, 46, sh0)
    c.rect(22, 44, 27, 46, sh0)
    c.rect(13, 37, 18, 39, sh0)

    # 1) Rear tripod wooden leg (planted higher at y=38 for Class C 3/4 depth)
    c.vline(14, 29, 38, wd[0])
    c.vline(15, 29, 38, wd[3])
    c.vline(16, 29, 38, wd[1])
    c.hline(14, 16, 38, wd[0])

    # 2) Top wooden easel apex peg (x=13..17, y=2..6)
    c.box_outline(13, 2, 17, 6, wd[0])
    c.rect(14, 3, 16, 5, cd[4])
    c.set(14, 3, cd[6])
    c.set(15, 4, yl[4])

    # 3) Front wooden tripod legs below target ledge (y=32..44) + horizontal brace
    c.hline(7, 23, 38, cd[4])
    c.hline(7, 23, 39, wd[1])
    for y in range(32, 45):
        off = -1 if y >= 39 else 0
        c.set(5 + off, y, wd[0])
        c.set(6 + off, y, cd[5])
        c.set(7 + off, y, wd[2])
        c.set(8 + off, y, wd[0])
    c.hline(4, 7, 44, wd[0])
    for y in range(32, 45):
        off = 1 if y >= 39 else 0
        c.set(22 + off, y, wd[0])
        c.set(23 + off, y, cd[5])
        c.set(24 + off, y, wd[2])
        c.set(25 + off, y, wd[0])
    c.hline(23, 26, 44, wd[0])

    # 4) Horizontal Wooden Target Support Shelf Ledge (x=3..27, y=29..32)
    c.box_outline(3, 29, 27, 32, wd[0])
    c.hline(4, 26, 30, cd[6])
    c.hline(4, 26, 31, cd[3])

    # 5) Thick Coiled Straw Target Butt (3/4 cylinder rim + razor-sharp Olympic concentric rings)
    for y in range(5, 31):
        for x in range(2, 29):
            dist_straw = math.hypot(x - 14.8, (y - 17.8) * 1.03)
            dist_face = math.hypot(x - 15.5, (y - 18.5) * 1.03)
            if dist_face <= 10.6:
                shade = (x - 15.5) + (y - 18.5) > 6.0
                if dist_face <= 2.3:
                    col = yl[4] if shade else yl[5]
                elif dist_face <= 4.4:
                    col = rd[3] if shade else rd[4]
                elif dist_face <= 6.5:
                    col = bl[3] if shade else bl[4]
                elif dist_face <= 8.5:
                    col = kr[1] if shade else kr[2]
                elif dist_face <= 10.2:
                    col = cw[3] if shade else wh[6]
                else:
                    col = sw[1]
                c.set(x, y, col)
            elif dist_straw <= 11.8:
                if dist_straw >= 10.9:
                    col = sw[0]
                elif (x + y) % 3 == 0:
                    col = sw[2]
                elif x + y < 30:
                    col = sw[4]
                else:
                    col = sw[3]
                c.set(x, y, col)

    # Tiny center bullseye pinhole
    c.set(15, 18, yl[2])

    # Steel J-hook brackets clamping bottom of target onto wooden ledge
    for hx in (8, 22):
        c.rect(hx, 29, hx + 1, 31, st[4])
        c.set(hx + 1, 31, st[1])

    # Top wooden clip holding upper straw rim
    c.box_outline(13, 5, 17, 7, wd[0])
    c.hline(14, 16, 6, cd[5])

    # 6) Two Razor-Sharp Arrows Embedded in Target (preserving clean concentric ring readability!)
    arrows = [
        (16, 18, 26, 15, P["green"][5], P["green"][3]),  # Bullseye arrow!
        (14, 21, 24, 22, P["pink"][4], P["pink"][2]),    # Inner red-ring arrow!
    ]
    for tx, ty, rx, ry, f_hi, f_lo in arrows:
        c.line(tx, ty, rx, ry, cd[6])
        c.set(tx, ty, kr[0])
        c.set(tx + 1, ty, st[2])
        # Bright neon fletching vanes at tail end (outside inner bullseye rings)
        c.set(rx, ry - 1, f_hi)
        c.set(rx - 1, ry - 1, f_hi)
        c.set(rx, ry + 1, f_lo)
        c.set(rx + 1, ry, wh[6])

    return c.img


SPRITES = [
    ("mo2k-c09-basketball-hoop", "3x3 (48x48) Class C", gen_basketball_hoop),
    ("mo2k-c09-ball-cage-gym", "2x2 (32x32) Class C", gen_ball_cage_gym),
    ("mo2k-c09-vaulting-box-gym", "3x2 (48x32) Class A", gen_vaulting_box_gym),
    ("mo2k-c09-gym-bleachers", "4x3 (64x48) Class A", gen_gym_bleachers),
    ("mo2k-c09-scoreboard-gym", "3x2 (48x32) Class B", gen_scoreboard_gym),
    ("mo2k-c09-soccer-goal-sch", "4x3 (64x48) Class C", gen_soccer_goal_sch),
    ("mo2k-c09-pullup-bar-yard", "3x3 (48x48) Class C", gen_pullup_bar_yard),
    ("mo2k-c09-school-podium-yd", "3x2 (48x32) Class A", gen_school_podium_yd),
    ("mo2k-c09-hurdle-cones-set", "2x2 (32x32) Class C", gen_hurdle_cones_set),
    ("mo2k-c09-archery-target-cl", "2x3 (32x48) Class C", gen_archery_target_cl),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 310
    cell_h = 280
    pad = 20
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c09_b08 (School Gym, Playground & Sports Props 10) @ 4x + 1x QA",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(42, 45, 60, 255),
            outline=(78, 84, 108, 255),
        )

        stage_x = cx0 + 14
        stage_y = cy0 + 14
        stage_w = cell_w - 28
        stage_h = 204
        tile = 8
        for ty in range(0, stage_h, tile):
            for tx in range(0, stage_w, tile):
                even = ((tx // tile) + (ty // tile)) % 2 == 0
                bg = (58, 62, 78, 255) if even else (50, 54, 68, 255)
                draw.rectangle(
                    [stage_x + tx, stage_y + ty,
                     min(stage_x + stage_w - 1, stage_x + tx + tile - 1),
                     min(stage_y + stage_h - 1, stage_y + ty + tile - 1)],
                    fill=bg,
                )

        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        ux = stage_x + (stage_w - up.width) // 2 - 14
        uy = stage_y + (stage_h - up.height) // 2
        sheet.alpha_composite(up, (ux, uy))

        tx1 = stage_x + stage_w - img.width - 8
        ty1 = stage_y + stage_h - img.height - 8
        draw.rectangle(
            [tx1 - 3, ty1 - 3, tx1 + img.width + 2, ty1 + img.height + 2],
            fill=(34, 36, 48, 255),
            outline=(92, 98, 122, 255),
        )
        sheet.alpha_composite(img, (tx1, ty1))

        short_id = sid.replace("mo2k-c09-", "")
        draw.text((cx0 + 14, cy0 + 226), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 14, cy0 + 244), meta, fill=(168, 178, 198, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, meta, fn in SPRITES:
        img = fn()
        out = PIECES_DIR / f"{sid}.png"
        img.save(out)
        rendered.append((sid, meta, img))
        print(f"Wrote {out.name} ({img.width}x{img.height})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
