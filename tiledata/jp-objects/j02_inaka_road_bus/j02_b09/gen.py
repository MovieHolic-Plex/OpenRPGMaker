#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for OpenRPGMaker object-gen-v2
Batch: j02_inaka_road_bus / j02_b09 (제방 土手·시골 다리·폐터널 입구·하천 시설 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps = {}
    allowed = set()
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black found in palette {name}"
            cols.append(rgb)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple):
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

    def shadow_under(self, x0: int, x1: int, y: int, col: tuple):
        for x in range(x0, x1 + 1):
            if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                self.px[x, y] = col

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        # Self-check strict palette & binary alpha
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[x, y]
                assert c[3] in (0, 255), f"Alpha violation at {name} ({x},{y}): {c}"
                if c[3] == 255:
                    assert c in ALLOWED, f"Palette violation at {name} ({x},{y}): {c}"
                    assert c[:3] != (0, 0, 0), f"Pure black at {name} ({x},{y})"
        self.img.save(out)
        return out


# ==============================================================================
# 1. jp-j02-bridge-truss-red (4x2 = 64x32, Form-Class C)
# Weathered crimson-red riveted steel rural Japanese river truss bridge railing
# section with concrete abutment edge.
# ==============================================================================
def gen_bridge_truss_red():
    c = Canvas(64, 32)
    red = P["red"]
    aka = P["aka"]
    cha = P["cha"]
    conc = P["concrete"]
    pave = P["pavement"]
    asph = P["asphalt"]
    steel = P["steel"]
    moss = P["moss"]
    white = P["white"]

    # Grounded drop shadow along bottom base
    c.hline(2, 62, 30, asph[0])
    c.hline(3, 61, 29, asph[0])

    # Bridge roadway deck & concrete curb in 3/4 perspective (y=21..29)
    # Top asphalt strip visible behind/under truss (y=21..24)
    c.rect(9, 21, 54, 23, asph[3])
    c.hline(9, 54, 21, asph[2])
    # White roadside edge line
    c.hline(9, 54, 22, white[4])
    for x in range(11, 54, 7):
        c.set(x, 22, pave[3])  # weathered wear in line

    # Raised concrete deck curb (3/4 top y=23..24, front face y=25..26)
    c.hline(9, 54, 23, conc[5])
    c.hline(9, 54, 24, conc[4])
    c.hline(9, 54, 25, conc[2])
    c.hline(9, 54, 26, conc[1])
    # Scupper drainage slots along curb
    for sx in (15, 26, 37, 48):
        c.rect(sx, 25, sx + 1, 26, asph[0])

    # Lower crimson steel I-beam deck girder (y=27..29)
    c.hline(9, 54, 27, red[3])
    c.hline(9, 54, 28, red[1])
    c.hline(9, 54, 29, red[0])
    # Rust streaks & rivets on bottom girder
    for rx in range(11, 54, 4):
        c.set(rx, 27, red[4])
        if rx % 8 == 3:
            c.set(rx + 1, 28, cha[3])

    # Secondary inner horizontal pipe guardrail behind truss (y=15..16)
    c.hline(9, 54, 15, steel[4])
    c.hline(9, 54, 16, steel[2])

    # Vertical steel truss posts & diagonal Warren/Pratt struts (open Form-Class C!)
    # Truss bays: x=9..20, 20..32, 32..43, 43..54
    posts = [9, 20, 32, 43, 54]

    def draw_diag(x0, y0, x1, y1):
        c.line(x0, y0, x1, y1, red[2])
        c.line(x0 - 1, y0, x1 - 1, y1, red[3])
        c.line(x0 + 1, y0, x1 + 1, y1, red[0])
        # Highlight edge on upper-left side
        c.line(x0 - 1, y0 - 1, x1 - 1, y1 - 1, red[4])

    draw_diag(10, 21, 19, 8)
    draw_diag(21, 8, 31, 21)
    draw_diag(33, 21, 42, 8)
    draw_diag(44, 8, 53, 21)

    # Vertical H-beam posts
    for px in posts:
        c.vline(px - 1, 7, 22, red[0])
        c.vline(px, 7, 22, red[4])
        c.vline(px + 1, 7, 22, red[2])
        c.vline(px + 2, 7, 22, red[0])

    # Riveted gusset plates at top (y=7..10) & bottom (y=19..22) joints
    for px in posts:
        gx0 = max(9, px - 2)
        gx1 = min(54, px + 3)
        # Top gusset
        c.rect(gx0, 8, gx1, 10, red[2])
        c.hline(gx0, gx1, 10, red[0])
        c.set(gx0 + 1, 9, aka[5])
        if gx1 - gx0 >= 3:
            c.set(gx1 - 1, 9, aka[5])
        # Bottom gusset
        c.rect(gx0, 20, gx1, 22, red[2])
        c.hline(gx0, gx1, 19, red[3])
        c.set(gx0 + 1, 21, aka[5])
        if gx1 - gx0 >= 3:
            c.set(gx1 - 1, 21, aka[5])

    # Top horizontal box-girder chord (y=4..7, 3/4 top flange visible!)
    c.hline(8, 55, 4, red[0])
    c.hline(8, 55, 5, red[4])   # 3/4 top flat surface
    c.hline(8, 55, 6, red[5])   # bright front-top bevel edge
    c.hline(8, 55, 7, red[2])   # front face
    c.hline(8, 55, 8, red[0])   # under-chord shadow

    # Weathered rust patches on top chord & posts
    for wx, wy in [(14, 5), (15, 6), (27, 5), (28, 7), (39, 6), (48, 5), (20, 14), (32, 12), (43, 16)]:
        c.set(wx, wy, cha[3])
        c.set(wx + 1, wy, cha[4])

    # Left & Right Concrete Abutment Pillars (Form-Class 3/4 solid piers: x=1..8 and x=55..62)
    for ax0, ax1, has_plaque in [(1, 8, True), (55, 62, False)]:
        # Outer contour
        c.rect(ax0, 8, ax1, 29, conc[0])
        # 5px deep 3/4 flat concrete cap (y=9..13)
        c.rect(ax0 + 1, 9, ax1 - 1, 12, conc[5])
        c.hline(ax0 + 1, ax1 - 1, 9, conc[4])
        c.hline(ax0 + 1, ax1 - 1, 13, conc[6])  # bright front cap edge
        # 1px under-cap shadow
        c.hline(ax0 + 1, ax1 - 1, 14, conc[1])
        # Vertical pier front face (y=15..28)
        c.rect(ax0 + 1, 15, ax1 - 1, 28, conc[3])
        c.vline(ax0 + 1, 15, 28, conc[4])  # left lit edge
        c.vline(ax1 - 1, 15, 28, conc[2])  # right shaded edge
        # Horizontal stonework joint
        c.hline(ax0 + 1, ax1 - 1, 21, conc[1])
        c.hline(ax0 + 1, ax1 - 1, 22, conc[4])
        # Base plinth step
        c.hline(ax0 + 1, ax1 - 1, 26, conc[4])
        c.rect(ax0 + 1, 27, ax1 - 1, 28, conc[1])
        # Damp moss at abutment foot
        c.set(ax0 + 1, 27, moss[2])
        c.set(ax0 + 2, 28, moss[3])
        c.set(ax1 - 2, 28, moss[2])
        if has_plaque:
            # Bronze/dark-iron bridge name plaque ("○○橋")
            c.rect(ax0 + 2, 16, ax0 + 4, 20, cha[1])
            c.vline(ax0 + 3, 17, 19, conc[6])

    return c.save("jp-j02-bridge-truss-red")


# ==============================================================================
# 2. jp-j02-bridge-stone-arch (4x2 = 64x32, Form-Class A)
# Charming mossy stone-block rural Japanese village footbridge with low rounded
# stone parapets spanning a clear brook.
# ==============================================================================
def gen_bridge_stone_arch():
    c = Canvas(64, 32)
    stone = P["stone"]
    flag = P["flagstone"]
    moss = P["moss"]
    teal = P["teal"]
    glass = P["glass"]
    white = P["white"]
    ink = P["ink"]

    # Gentle arch rise function across x=2..61 (0 at ends, -3 at center)
    def arch_dy(x: int) -> int:
        d = abs(x - 31.5) / 30.0
        if d > 0.75:
            return 0
        elif d > 0.42:
            return -1
        elif d > 0.18:
            return -2
        return -3

    # Clear village brook beneath bridge center (x=14..49, y=22..30)
    for y in range(22, 31):
        for x in range(13, 51):
            if y < 25:
                col = teal[1]
            elif y < 28:
                col = teal[2] if (x + y) % 5 else glass[3]
            else:
                col = teal[3] if (x * 3 + y) % 4 else glass[4]
            c.set(x, y, col)
    # Sparkling horizontal water ripples & foam under arch
    c.hline(19, 25, 27, glass[5])
    c.hline(34, 41, 26, teal[4])
    c.hline(26, 32, 29, glass[6])
    c.hline(21, 24, 30, white[5])
    c.hline(38, 42, 29, glass[5])

    # Back stone parapet (3/4 top rounded coping + shaded inner wall: y=4..11 + dy)
    for x in range(3, 61):
        dy = arch_dy(x)
        y0 = 4 + dy
        c.set(x, y0, stone[0])
        c.set(x, y0 + 1, stone[5])  # coping top rear
        c.set(x, y0 + 2, stone[5])  # coping top mid
        c.set(x, y0 + 3, stone[6])  # coping front highlight
        c.set(x, y0 + 4, stone[2])  # inner parapet vertical face
        c.set(x, y0 + 5, stone[1])  # inner parapet base shadow
        if x % 8 == 0:
            c.vline(x, y0 + 1, y0 + 4, stone[2])  # block joints

    # Back end stone newel posts (giboshi-style carved pillars at x=3..7, 56..60)
    for px0 in (3, 56):
        c.rect(px0, 2, px0 + 4, 9, stone[0])
        c.rect(px0 + 1, 3, px0 + 3, 5, stone[5])
        c.hline(px0 + 1, px0 + 3, 5, stone[6])
        c.rect(px0 + 1, 6, px0 + 3, 8, stone[3])

    # 3/4 Cobblestone / flagstone bridge walkway deck (y=10..15 + dy)
    for x in range(3, 61):
        dy = arch_dy(x)
        for wy in range(9 + dy, 15 + dy):
            col = flag[4] if (x // 5 + wy // 3) % 2 == 0 else flag[3]
            if x % 6 == 0 or wy == 12 + dy:
                col = flag[2]
            c.set(x, wy, col)

    # Front stone parapet (5px broad 3/4 flat coping + ashlar spandrel wall)
    for x in range(2, 62):
        dy = arch_dy(x)
        yt = 13 + dy
        c.set(x, yt, stone[1])       # inner edge lip
        c.set(x, yt + 1, stone[5])   # 3/4 coping top
        c.set(x, yt + 2, stone[5])   # 3/4 coping top
        c.set(x, yt + 3, stone[4])   # 3/4 coping top
        c.set(x, yt + 4, stone[6])   # bright front coping edge
        c.set(x, yt + 5, stone[1])   # eave overhang shadow
        if x % 7 == 2:
            c.vline(x, yt + 1, yt + 4, stone[3])

    # Spandrel ashlar masonry wall & semicircular stone arch opening
    for x in range(2, 62):
        dy = arch_dy(x)
        y_wall_top = 19 + dy
        # Compute arch soffit height for center brook opening (x=17..46)
        dx = (x - 31.5) / 15.0
        if abs(dx) < 1.0:
            # Arch opening ceiling y
            arch_h = int((1.0 - dx * dx) * 7.5)
            y_arch_open = 29 - arch_h
        else:
            y_arch_open = 31

        for y in range(y_wall_top, 31):
            if y < y_arch_open - 2:
                # Spandrel masonry blocks
                row = (y - y_wall_top) // 3
                brick_edge = ((x + row * 4) % 8 == 0) or ((y - y_wall_top) % 3 == 2)
                col = stone[2] if brick_edge else (stone[4] if (x + row) % 2 == 0 else stone[3])
                c.set(x, y, col)
            elif y < y_arch_open:
                # Cut-stone arch ring voussoirs
                is_keystone = 30 <= x <= 33
                c.set(x, y, stone[6] if is_keystone else (stone[5] if x % 3 else stone[2]))
            else:
                # Inside arch opening: smooth shifted arch soffit curve for 3/4 barrel-vault thickness!
                sdx = (x - 33.2) / 13.8
                sdy = (29.5 - y) / 6.2
                if (sdx * sdx + max(0.0, sdy) ** 2) >= 0.86:
                    c.set(x, y, ink[0] if y == y_arch_open else stone[0])
                # Otherwise leave clear brook water visible!

    # Outer vertical contour & solid stone abutments on left/right riverbanks
    c.vline(2, 13, 30, stone[0])
    c.vline(61, 13, 30, stone[0])
    c.hline(2, 17, 30, stone[0])
    c.hline(46, 61, 30, stone[0])

    # Front end stone newel pillars (x=2..7, x=56..61) with 4px 3/4 caps
    for px0 in (2, 56):
        c.rect(px0, 11, px0 + 5, 21, stone[0])
        c.rect(px0 + 1, 12, px0 + 4, 15, stone[5])  # 4px 3/4 top face
        c.hline(px0 + 1, px0 + 4, 15, stone[6])     # front lip
        c.hline(px0 + 1, px0 + 4, 16, stone[1])     # eave shadow
        c.rect(px0 + 1, 17, px0 + 4, 20, stone[3])

    # Lush village moss clusters on parapet tops, abutments & waterlines
    moss_patches = [
        (8, 14, 3), (15, 13, 4), (25, 11, 3), (41, 12, 4), (50, 14, 3),
        (5, 27, 4), (11, 28, 4), (14, 25, 3), (48, 26, 4), (53, 28, 3),
    ]
    for mx, my, mw in moss_patches:
        for i in range(mw):
            c.set(mx + i, my, moss[4] if i == 1 else moss[3])
            if i % 2 == 0:
                c.set(mx + i, my + 1, moss[2])

    return c.save("jp-j02-bridge-stone-arch")


# ==============================================================================
# 3. jp-j02-bridge-rust-foot (4x2 = 64x32, Form-Class C)
# Aged pale-blue rusted steel rural creek footbridge railing & deck edge with
# peeling paint and fallen autumn leaves.
# ==============================================================================
def gen_bridge_rust_foot():
    c = Canvas(64, 32)
    tile = P["tile"]      # weathered municipal pale-blue steel ramp
    glass = P["glass"]
    cha = P["cha"]        # rust brown
    orange = P["orange"]  # bright rust
    brick = P["brick"]
    steel = P["steel"]
    conc = P["concrete"]
    maple = P["maple"]
    yellow = P["yellow"]
    asph = P["asphalt"]

    # Grounded drop shadow
    c.hline(2, 62, 30, asph[0])
    c.hline(4, 60, 29, asph[0])

    # 3/4 Footbridge weathered plank/steel deck surface (y=19..25, 7px deep crisp horizontal deck plane!)
    c.hline(7, 56, 19, conc[4])
    for y in range(20, 26):
        for x in range(7, 57):
            # Horizontal deck plank/plate bands so horizontal 3/4 surface pops cleanly against vertical pickets!
            if y == 22:
                col = conc[2]
            elif y == 25:
                col = conc[5]
            elif x in (23, 39) and y in (20, 21, 23, 24):
                col = conc[2]
            else:
                col = conc[4] if (x + y * 2) % 4 else conc[3]
            c.set(x, y, col)

    # Rust stains along deck edges & stanchion bases
    for rx, ry in [(15, 23), (23, 21), (28, 20), (39, 24), (47, 21), (11, 24), (52, 23)]:
        c.set(rx, ry, cha[4])
        c.set(rx + 1, ry, cha[3])

    # Front pale-blue steel I-beam edge girder (y=26..29) with peeling paint & rust
    c.hline(7, 56, 26, tile[5])  # top flange lip
    c.hline(7, 56, 27, tile[4])  # web
    c.hline(7, 56, 28, tile[2])  # lower shadow
    c.hline(7, 56, 29, tile[0])  # bottom contour
    for rx in (12, 13, 14, 23, 24, 34, 35, 36, 45, 46, 51):
        c.set(rx, 27, cha[3] if rx % 2 else orange[2])
        if rx % 3 == 0:
            c.set(rx, 26, cha[4])
            c.set(rx, 28, cha[2])

    # Open Form-Class C aged pale-blue steel pipe railing along rear/top of deck (y=5..19)
    # Main stanchion posts at x=8, 20, 32, 44, 55
    stanchions = [8, 20, 32, 44, 55]
    # Intermediate slim vertical pickets (alpha=0 open gaps between all bars!)
    for px in range(11, 55, 3):
        if px not in stanchions and (px - 1) not in stanchions and (px + 1) not in stanchions:
            for y in range(8, 19):
                col = tile[4] if y < 14 else tile[3]
                if (px * 7 + y) % 11 == 0:
                    col = cha[3]  # flaking rust spot
                c.set(px, y, col)
            # Picket shadow on deck
            c.set(px + 1, 19, steel[2])

    # Mid horizontal tie bar (y=13..14)
    c.hline(8, 55, 13, tile[5])
    c.hline(8, 55, 14, tile[2])
    for rx in (14, 15, 28, 29, 30, 41, 49, 50):
        c.set(rx, 13, orange[3])
        c.set(rx, 14, cha[2])

    # Main stanchion posts (2px wide cylindrical shading + base flange on deck)
    for sx in stanchions:
        for y in range(5, 20):
            c.set(sx, y, tile[5] if y % 5 != 0 else cha[4])
            c.set(sx + 1, y, tile[2] if y % 4 != 0 else cha[2])
        # Base mounting plate on 3/4 deck
        c.rect(sx - 1, 19, sx + 2, 20, tile[1])
        c.set(sx, 19, tile[4])

    # Top tubular handrail (y=5..7: sleek 3px rounded pipe with peeling blue paint & rust)
    c.hline(7, 56, 5, tile[1])
    c.hline(7, 56, 6, glass[6])  # pale-blue enamel highlight
    c.hline(7, 56, 7, tile[3])
    for rx in (11, 12, 18, 19, 25, 26, 27, 38, 39, 47, 48):
        c.set(rx, 6, orange[3] if rx % 2 else cha[4])
        c.set(rx, 7, cha[2])

    # Left & Right weathered concrete curb plinths (x=2..7, x=56..61, y=14..29)
    for cx0 in (2, 56):
        c.rect(cx0, 14, cx0 + 5, 29, conc[0])
        c.rect(cx0 + 1, 15, cx0 + 4, 18, conc[5])  # 4px 3/4 top cap
        c.hline(cx0 + 1, cx0 + 4, 18, conc[6])
        c.hline(cx0 + 1, cx0 + 4, 19, conc[1])
        c.rect(cx0 + 1, 20, cx0 + 4, 28, conc[3])
        c.vline(cx0 + 1, 20, 28, conc[4])

    # Scattered fallen autumn leaves (crimson maple & golden ginkgo) on deck & curb!
    leaves = [
        (12, 21, maple[4], maple[2]),
        (14, 23, orange[4], orange[2]),
        (22, 22, yellow[4], yellow[2]),
        (25, 24, maple[5], maple[3]),
        (35, 21, orange[5], cha[3]),
        (39, 24, maple[4], maple[2]),
        (42, 22, yellow[5], orange[3]),
        (50, 23, maple[5], maple[3]),
        (58, 17, orange[4], cha[3]),  # leaf resting on right concrete plinth top!
    ]
    for lx, ly, c1, c2 in leaves:
        c.set(lx, ly, c1)
        c.set(lx + 1, ly, c2)
        c.set(lx, ly + 1, c2)

    return c.save("jp-j02-bridge-rust-foot")


# ==============================================================================
# 4. jp-j02-dote-concrete-st (3x3 = 48x48, Form-Class A)
# Iconic Japanese anime riverbank levee (dote 土手) grassy slope inlaid with
# crisp weathered concrete steps and slim steel pipe handrail!
# ==============================================================================
def gen_dote_concrete_st():
    c = Canvas(48, 48)
    lawn = P["lawn"]
    fol = P["foliage"]
    moss = P["moss"]
    earth = P["earth"]
    cream = P["cream"]
    conc = P["concrete"]
    pave = P["pavement"]
    steel = P["steel"]
    white = P["white"]
    yellow = P["yellow"]
    asph = P["asphalt"]

    # Grounded toe shadow at bottom (y=46)
    c.hline(2, 46, 46, asph[0])

    # 1) Top flat 3/4 levee crown path (y=2..9, x=2..45: 8px deep 3/4 top surface!)
    c.hline(2, 45, 2, fol[1])
    # Rear grass fringe along crest back (y=3..4)
    for x in range(2, 46):
        c.set(x, 3, lawn[4] if (x % 3) else lawn[5])
        c.set(x, 4, lawn[3] if (x % 2) else lawn[4])
    # Compacted sandy gravel levee top path (y=5..8)
    for y in range(5, 9):
        for x in range(2, 46):
            col = earth[4] if (x + y * 2) % 3 else earth[5]
            if (x * 5 + y) % 11 == 0:
                col = cream[3]
            elif y == 8:
                col = earth[3]
            c.set(x, y, col)
    # Grassy brow transition at y=9..10 on left & right of stairs
    for x in range(2, 46):
        if x < 13 or x > 34:
            c.set(x, 9, lawn[5] if x % 2 else fol[5])
            c.set(x, 10, lawn[4])

    # 2) Lush sloped grassy dote embankment (y=11..42, x=2..45)
    for y in range(11, 43):
        for x in range(2, 46):
            # Layered 2~4px grass tuft clusters sloping gently downward
            band = (y - 11) // 6
            cluster = ((x // 3) * 7 + (y // 2) * 5) % 7
            if y < 18:
                col = lawn[4] if cluster < 4 else (fol[5] if cluster == 4 else lawn[3])
            elif y < 32:
                col = lawn[3] if cluster < 3 else (lawn[4] if cluster < 5 else lawn[2])
            else:
                col = lawn[2] if cluster < 3 else (lawn[3] if cluster < 5 else fol[2])
            # Grass blade tuft tops
            if (x + y) % 7 == 0 and y > 13 and (x % 3 == 1):
                col = lawn[5] if y < 28 else lawn[4]
            c.set(x, y, col)

    # Tiny anime wildflowers (white clover & yellow dandelions) on grassy slope
    flowers = [
        (5, 16, white[6]), (8, 22, yellow[5]), (6, 31, white[5]), (10, 36, yellow[4]),
        (39, 15, yellow[5]), (42, 23, white[6]), (38, 30, yellow[4]), (43, 37, white[5]),
    ]
    for fx, fy, fcol in flowers:
        c.set(fx, fy, fcol)
        c.set(fx + 1, fy + 1, fol[3])

    # Concrete retaining toe curb at bottom of grass embankment (y=42..45)
    for x in range(2, 46):
        if x < 13 or x > 34:
            c.set(x, 42, conc[5])  # 3/4 curb lip
            c.set(x, 43, conc[3])
            c.set(x, 44, conc[2])
            c.set(x, 45, conc[0])
    # Moss smudges on lower curb
    for mx in (5, 6, 9, 38, 39, 42):
        c.set(mx, 44, moss[2])

    # Vertical clean outer side edges of the 3x3 embankment module
    c.vline(1, 3, 45, fol[0])
    c.vline(46, 3, 45, fol[0])

    # 3) Inlaid Concrete Stairway (x=13..34, y=9..45)
    # Left & Right sloped concrete cheek walls (x=13..15 and x=32..34)
    for y in range(9, 46):
        # Outer dark seam against grass
        c.set(13, y, fol[1] if y < 42 else conc[0])
        c.set(34, y, fol[1] if y < 42 else conc[0])
        # 3/4 sloped cheek wall top bevel (2px wide!)
        c.set(14, y, conc[5])
        c.set(15, y, conc[4])
        c.set(32, y, conc[4])
        c.set(33, y, conc[5])
    # Bottom cheek caps (y=44..45)
    c.rect(14, 44, 15, 45, conc[2])
    c.rect(32, 44, 33, 45, conc[2])
    c.hline(13, 34, 45, conc[0])

    # 7 Crisp 3/4 Concrete Steps (x=16..31, each step = 3px horizontal tread + 2px vertical shaded riser)
    # y=9..43 -> 7 steps * 5px = 35px (y=9..43) + bottom landing nose y=44
    for s in range(7):
        yt = 9 + s * 5
        # 3px horizontal tread (3/4 top surface!)
        c.hline(16, 31, yt, conc[4])      # rear of tread (slightly shaded by riser above)
        c.hline(16, 31, yt + 1, conc[5])  # mid tread
        c.hline(16, 31, yt + 2, conc[6])  # bright front nose edge!
        # Subtle cheek-wall cast shadow on left side of tread
        c.set(16, yt, conc[3])
        c.set(16, yt + 1, conc[4])
        # 2px vertical riser
        c.hline(16, 31, yt + 3, conc[2])
        c.hline(16, 31, yt + 4, conc[1])
        # Weathered hairline cracks / moss specks on steps
        if s in (1, 4):
            c.set(19 + s, yt + 1, conc[3])
        if s in (2, 5, 6):
            c.set(29 - (s % 2), yt + 4, moss[2])
    c.hline(16, 31, 44, conc[3])

    # 4) Iconic Slim Center Steel Pipe Handrail descending the concrete stairs (x=23..25, y=4..43)
    # Cast shadow of handrail onto concrete steps (offset +3px right)
    for y in range(10, 43):
        if c.get(27, y)[3] == 255:
            c.set(27, y, pave[2] if (y - 9) % 5 < 3 else pave[1])

    # Three vertical steel posts anchored into steps: top (y=5..11), mid (y=20..26), bottom (y=35..43)
    for py0, py1 in [(5, 11), (20, 26), (35, 43)]:
        c.vline(23, py0, py1, steel[2])
        c.vline(24, py0, py1, steel[5])
        # Base flange on step tread
        c.hline(23, 25, py1, steel[1])

    # Top 3/4 gooseneck loop & inclined continuous steel pipe rail (y=4..38)
    c.hline(23, 25, 4, steel[6])
    c.set(25, 5, steel[4]); c.set(26, 6, steel[3]); c.set(26, 7, steel[1])  # curved return anchor on top crown!
    for y in range(5, 38):
        c.set(23, y, steel[3])
        c.set(24, y, steel[6])  # gleaming sunlit pipe highlight
        c.set(25, y, steel[1])  # crisp dark right pipe edge

    return c.save("jp-j02-dote-concrete-st")


# ==============================================================================
# 5. jp-j02-dote-bench-bike (3x2 = 48x32, Form-Class C)
# Romantic Japanese anime riverbank levee scene: weathered wooden bench beside
# a parked blue mamachari bicycle and leather school bag.
# ==============================================================================
def gen_dote_bench_bike():
    c = Canvas(48, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    cha = P["cha"]
    steel = P["steel"]
    kuro = P["kuro"]
    blue = P["blue"]
    red = P["red"]
    white = P["white"]
    yellow = P["yellow"]
    asph = P["asphalt"]

    # Grounded shadows under bench & parked mamachari (y=28..30)
    c.hline(3, 26, 29, asph[0])
    c.hline(4, 25, 28, asph[0])
    c.hline(27, 46, 29, asph[0])
    c.hline(29, 45, 30, asph[0])

    # --- A) Weathered Wooden Park Bench (x=1..24, y=10..29) ---
    # Rear legs (depth-offset higher & darker: y=21..27 at x=4, x=21)
    for lx in (4, 21):
        c.vline(lx, 21, 27, kuro[1])
        c.vline(lx + 1, 21, 27, steel[1])

    # Backrest steel frame uprights (x=3..4, x=21..22, y=10..18)
    for ux in (3, 21):
        c.vline(ux, 10, 18, steel[1])
        c.vline(ux + 1, 10, 18, steel[3])

    # Two horizontal weathered cedar backrest slats (y=11..13 and y=15..16, with 1px open gap y=14!)
    c.hline(2, 23, 10, wood[1])
    c.hline(2, 23, 11, cedar[5])
    c.hline(2, 23, 12, cedar[3])
    c.hline(2, 23, 13, wood[1])
    # Lower backrest slat (y=15..16)
    c.hline(2, 23, 15, cedar[4])
    c.hline(2, 23, 16, wood[2])
    # Wood grain weathering specks
    for wx in (7, 12, 18):
        c.set(wx, 12, wood[2])
        c.set(wx + 2, 15, cedar[2])

    # 3/4 Bench Seat Plane (y=18..22: 5px deep 3/4 slatted wooden seat + front lip!)
    c.hline(1, 24, 18, cedar[4])
    c.hline(1, 24, 19, cedar[5])
    c.hline(1, 24, 20, wood[2])   # slat seam
    c.hline(1, 24, 21, cedar[6])  # front slat top highlight
    c.hline(1, 24, 22, wood[2])   # front seat thickness edge
    c.vline(1, 18, 22, wood[1])
    c.vline(24, 18, 22, wood[1])

    # Cast-iron side armrests (x=2, x=23, y=15..21)
    for ax in (2, 23):
        c.hline(ax, ax + 1, 15, steel[4])
        c.vline(ax, 16, 21, steel[2])

    # Front legs (brighter & lower: y=23..29 at x=2..3 and x=22..23)
    for lx in (2, 22):
        c.vline(lx, 23, 29, steel[3])
        c.vline(lx + 1, 23, 29, kuro[1])
        c.hline(lx, lx + 1, 29, kuro[0])

    # --- B) Japanese Leather School Bag (スクールバッグ) resting on bench (x=13..21, y=14..20) ---
    c.rect(13, 15, 21, 20, wood[0])
    # 3/4 bag top gusset (y=15..16)
    c.hline(14, 20, 15, cha[4])
    c.hline(14, 20, 16, cha[5])
    # Front leather body (y=17..19)
    c.rect(14, 17, 20, 19, wood[2])
    c.hline(14, 20, 19, wood[1])
    # Twin leather handles arched over top + silver zipper/clasp + cute red/white charm!
    c.set(15, 14, wood[1])
    c.set(16, 13, cha[3])
    c.set(18, 13, cha[3])
    c.set(19, 14, wood[1])
    c.set(17, 17, steel[6])  # silver front buckle
    c.set(13, 17, white[6])  # dangling plush charm
    c.set(13, 18, red[4])

    # --- C) Parked Blue Mamachari Bicycle (x=27..46, y=5..29) ---
    # Rear wheel (center x=42, y=23, r=5 -> x=37..47 clipped to 37..46, y=18..28)
    def draw_wheel(cx, cy):
        # Outer dark tire ring
        tire_pts = [
            (-2, -5), (-1, -5), (0, -5), (1, -5), (2, -5),
            (-3, -4), (3, -4), (-4, -3), (4, -3),
            (-4, -2), (4, -2), (-5, -1), (5, -1),
            (-5, 0), (5, 0), (-5, 1), (5, 1),
            (-4, 2), (4, 2), (-4, 3), (4, 3),
            (-3, 4), (3, 4),
            (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 5),
        ]
        # Spokes & silver rim inside
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dist2 = dx * dx + dy * dy
                if 9 <= dist2 <= 17:
                    c.set(cx + dx, cy + dy, steel[5] if (dx + dy) % 2 == 0 else steel[3])
                elif dist2 < 9 and (dx == 0 or dy == 0):
                    c.set(cx + dx, cy + dy, steel[4])
        for dx, dy in tire_pts:
            c.set(cx + dx, cy + dy, kuro[1] if dy < 3 else kuro[0])
        c.set(cx, cy, steel[6])  # hub

    draw_wheel(31, 23)  # Front wheel (x=26..36, y=18..28)
    draw_wheel(42, 23)  # Rear wheel (x=37..47 -> 37..46, y=18..28)

    # Blue curved fenders over front & rear wheels
    for dx, dy in [(-3, -5), (-2, -6), (-1, -6), (0, -6), (1, -6), (2, -5), (3, -4)]:
        c.set(31 + dx, 23 + dy, blue[4])
    for dx, dy in [(-3, -5), (-2, -6), (-1, -6), (0, -6), (1, -6), (2, -5), (3, -4), (4, -2)]:
        c.set(42 + dx, 23 + dy, blue[4] if dy < -4 else blue[3])

    # Step-through blue mamachari frame tubes
    c.line(32, 13, 31, 23, blue[4])   # front fork
    c.line(32, 13, 37, 23, blue[4])   # curved down-tube
    c.line(33, 15, 38, 22, blue[2])   # tube underside
    c.line(39, 13, 37, 23, blue[4])   # seat tube
    c.line(37, 23, 42, 23, steel[3])  # chain guard (silver/blue)
    c.hline(37, 41, 22, blue[3])
    c.line(39, 15, 42, 22, blue[3])   # seat stay

    # Kickstand angled down from rear axle/bottom bracket
    c.line(41, 23, 43, 29, steel[2])
    c.line(37, 24, 36, 28, steel[1])  # pedal crank

    # Chrome handlebars & head stem (x=31..35, y=6..12)
    c.vline(32, 8, 12, steel[5])
    c.hline(31, 34, 7, steel[6])
    c.set(35, 8, kuro[1])  # handgrip
    c.set(30, 14, yellow[5])  # dynamo headlamp

    # Front wireframe shopping basket (x=27..31, y=9..14)
    c.rect(27, 9, 31, 14, steel[2])
    c.hline(27, 31, 9, steel[5])  # 3/4 basket rim
    c.set(28, 11, white[5])       # glimpsed item/notebook inside basket
    c.set(29, 11, steel[4])
    c.set(28, 13, steel[4])
    c.set(30, 12, steel[4])

    # Brown leather saddle (x=38..41, y=10..12) & rear chrome carrier rack (x=41..46, y=15..16)
    c.hline(38, 41, 11, cha[4])
    c.hline(38, 41, 12, wood[1])
    c.set(39, 10, cha[5])
    c.hline(40, 46, 15, steel[5])
    c.hline(41, 46, 16, steel[2])
    c.set(46, 17, red[4])  # rear red reflector

    return c.save("jp-j02-dote-bench-bike")


# ==============================================================================
# 6. jp-j02-tunnel-brick-dead (4x3 = 64x48, Form-Class A)
# Atmospheric Showa red-brick abandoned mountain railway tunnel portal overgrown
# with hanging vines, rusted rail stubs, dark abyss, and wooden barricade!
# ==============================================================================
def gen_tunnel_brick_dead():
    c = Canvas(64, 48)
    brick = P["brick"]
    aka = P["aka"]
    stone = P["stone"]
    flag = P["flagstone"]
    fol = P["foliage"]
    lawn = P["lawn"]
    moss = P["moss"]
    soil = P["soil"]
    cedar = P["cedar"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    cha = P["cha"]
    kuro = P["kuro"]
    ink = P["ink"]
    red = P["red"]
    white = P["white"]
    asph = P["asphalt"]

    # Grounded base shadow (y=46)
    c.hline(3, 60, 46, asph[0])

    # 1) Mountain Earth & Grassy Crown behind/above portal headwall (y=1..6, x=5..58)
    for y in range(1, 6):
        for x in range(6, 58):
            dx = abs(x - 31.5)
            if y == 1 and dx > 20:
                continue
            if y == 2 and dx > 24:
                continue
            col = fol[2] if (x + y) % 3 == 0 else (lawn[3] if y < 4 else soil[2])
            if y <= 2 and (x % 4 == 1):
                col = lawn[4]
            c.set(x, y, col)

    # 2) Crisp Form-Class A 3/4 Top Parapet Stone Coping & Stepped Wing-Wall Tops!
    # Center headwall coping slab: 5px deep flat 3/4 top (y=4..8, x=11..52) + front lip y=8 + eave shadow y=9
    c.rect(11, 4, 52, 8, stone[4])
    c.hline(11, 52, 4, stone[1])
    c.hline(12, 51, 5, stone[5])
    c.hline(12, 51, 6, stone[5])
    c.hline(12, 51, 7, stone[4])
    c.hline(12, 51, 8, stone[6])  # bright front coping lip!
    for jx in range(17, 51, 7):
        c.vline(jx, 5, 8, stone[2])

    # Left & Right Stepped Wing-Wall Pilasters (x=3..11 and x=52..60, strictly vertical sides!)
    for wx0, wx1 in [(3, 11), (52, 60)]:
        c.rect(wx0, 7, wx1, 45, brick[0])
        # 5px deep 3/4 stone cap on wing wall (y=7..11)
        c.rect(wx0 + 1, 8, wx1 - 1, 10, stone[5])
        c.hline(wx0 + 1, wx1 - 1, 11, stone[6])  # front lip
        c.hline(wx0 + 1, wx1 - 1, 12, brick[0])  # under-cap eave shadow

    # 3) Main Showa Red-Brick Portal Headwall & Wing Walls (y=9..45, x=3..60)
    c.vline(3, 7, 45, brick[0])
    c.vline(60, 7, 45, brick[0])
    for y in range(9, 45):
        for x in range(4, 60):
            in_wing = (x <= 10) or (x >= 53)
            if in_wing and y <= 12:
                continue
            if not in_wing and y == 9:
                c.set(x, y, brick[0])  # eave shadow under center stone coping
                continue
            if not in_wing and y == 10:
                c.set(x, y, brick[1])
                continue
            # Running-bond red brick texture (2px course height, 5px brick width)
            course = y // 2
            is_mortar = (y % 2 == 0 and (x + course * 3) % 6 == 0) or (y % 4 == 0 and (x + y) % 5 == 0)
            if is_mortar:
                col = stone[2] if y > 16 else brick[1]
            else:
                v = (x * 3 + course * 5) % 7
                col = brick[3] if v < 3 else (brick[4] if v < 5 else aka[3])
                if in_wing and (x == 10 or x == 53):
                    col = brick[1]  # pilaster recess shadow
            c.set(x, y, col)

    # Steam locomotive soot stains above tunnel arch crown (x=22..41, y=10..17)
    for y in range(10, 18):
        for x in range(22, 42):
            if abs(x - 31.5) < (19 - y) * 1.3 and (x + y) % 2 == 0:
                c.set(x, y, kuro[1] if y < 15 else brick[1])

    # Stone portal plaque above arch ("昭和...") at x=27..36, y=10..12
    c.rect(27, 10, 36, 12, stone[2])
    c.hline(28, 35, 11, stone[5])

    # 4) Horseshoe / Semicircular Multi-Ring Brick Arch & Dark Abyss (x=16..47, y=15..44)
    cx, cy = 31.5, 29.0
    for y in range(14, 45):
        for x in range(15, 49):
            dx = (x - cx) / 15.5
            dy = (y - cy) / 14.5 if y < cy else 0.0
            r2 = dx * dx + dy * dy
            in_lower = (y >= 29) and (abs(x - cx) <= 15.5)
            in_lower_open = (y >= 29) and (abs(x - cx) <= 12.2)

            if (y < 29 and 0.62 <= r2 <= 1.02) or (in_lower and not in_lower_open and abs(x - cx) <= 15.5):
                # Triple-ring brick arch voussoirs
                if y < 18 and 30 <= x <= 33:
                    c.set(x, y, stone[5] if y < 17 else stone[3])  # pale stone keystone!
                else:
                    ring = int((r2 ** 0.5) * 8) + x + y
                    c.set(x, y, brick[4] if ring % 3 == 0 else (brick[2] if ring % 3 == 1 else aka[4]))
            elif (y < 29 and r2 < 0.62) or in_lower_open:
                # Inside tunnel mouth! Smooth shifted 3/4 inner brick barrel vault soffit + deep abyss!
                inner_dx = ((x - 2.2) - cx) / 11.4
                inner_dy = ((y - 3.2) - cy) / 10.6 if (y - 3.2) < cy else 0.0
                ir2 = inner_dx * inner_dx + inner_dy * inner_dy
                if ir2 >= 0.88 and y < 42:
                    # Smoothly curved 3/4 receding inner brick barrel vault lining!
                    c.set(x, y, brick[0] if (x + y) % 2 == 0 else ink[1])
                else:
                    # Deep pitch-dark tunnel abyss (strictly kuro[0]/ink[0], ZERO #000000!)
                    c.set(x, y, kuro[0] if y > 24 else ink[0])

    # 5) Rusted Railway Track Stubs & Ballast Gravel emerging from tunnel (y=39..46, x=18..45)
    for y in range(41, 46):
        for x in range(17, 47):
            c.set(x, y, flag[1] if (x + y) % 2 else flag[2])
    # Old rotted wooden sleepers (ties)
    for sy in (41, 43, 45):
        w_half = 8 + (sy - 41)
        c.hline(int(32 - w_half), int(32 + w_half), sy, darkwood[2])
    # Twin rusted steel rails converging slightly into abyss (y=38..46)
    c.line(27, 38, 24, 46, cha[4])
    c.line(28, 38, 25, 46, cha[2])
    c.line(36, 38, 39, 46, cha[4])
    c.line(37, 38, 40, 46, cha[2])

    # Stone plinth bases on left/right portal jambs (y=43..45)
    c.rect(4, 43, 18, 45, stone[2])
    c.hline(4, 18, 43, stone[4])
    c.rect(45, 43, 59, 45, stone[2])
    c.hline(45, 59, 43, stone[4])

    # 6) Overgrown Hanging Vines, Ivy & Weeds (foliage & moss draping over top coping and arch!)
    vine_cols = [
        (14, 5, 19), (16, 6, 24), (19, 6, 22), (21, 7, 27), (24, 8, 21),
        (38, 7, 23), (41, 6, 28), (43, 6, 25), (46, 5, 20), (49, 6, 17),
        (7, 8, 22), (55, 8, 24),
    ]
    for vx, vy0, vy1 in vine_cols:
        for vy in range(vy0, vy1 + 1):
            shade = fol[4] if vy < vy0 + 5 else (fol[3] if (vy + vx) % 2 == 0 else fol[2])
            if vy == vy1:
                shade = fol[5]
            c.set(vx, vy, shade)
            if vy % 3 == 1 and vy < vy1 - 1:
                c.set(vx + (1 if vx % 2 else -1), vy, fol[1] if vy > 15 else lawn[4])

    # Weeds & moss tufts at tunnel base
    for wx in (15, 17, 19, 22, 41, 44, 46, 48):
        c.set(wx, 44, lawn[3])
        c.set(wx, 43, lawn[4] if wx % 2 else moss[3])

    # 7) Weathered Wooden Barricade Planks nailed across tunnel mouth (x=17..46, y=32..44)
    # Two vertical timber posts
    for px in (20, 43):
        c.vline(px, 32, 44, wood[1])
        c.vline(px + 1, 32, 44, cedar[3])
    # Crossed diagonal & horizontal weathered planks
    c.line(18, 34, 45, 41, cedar[4])
    c.line(18, 35, 45, 42, wood[2])
    c.line(18, 41, 45, 34, cedar[4])
    c.line(18, 42, 45, 35, wood[2])
    # Top horizontal barrier board (y=33..34)
    c.hline(17, 46, 33, cedar[5])
    c.hline(17, 46, 34, wood[2])
    # Small weathered red/white danger placard in center (x=29..34, y=35..38)
    c.rect(29, 35, 34, 38, white[4])
    c.rect(30, 36, 33, 37, red[3])

    return c.save("jp-j02-tunnel-brick-dead")


# ==============================================================================
# 7. jp-j02-tunnel-conc-lit (4x3 = 64x48, Form-Class A)
# Weathered grey concrete rural mountain road tunnel entrance with arched vault,
# eerie warm amber sodium ceiling lamp glow, and height clearance sign.
# ==============================================================================
def gen_tunnel_conc_lit():
    c = Canvas(64, 48)
    conc = P["concrete"]
    pave = P["pavement"]
    asph = P["asphalt"]
    tarmac = P["tarmac"]
    fol = P["foliage"]
    lawn = P["lawn"]
    moss = P["moss"]
    orange = P["orange"]
    yellow = P["yellow"]
    roof = P["rooftile"]
    red = P["red"]
    white = P["white"]
    kuro = P["kuro"]

    # Grounded base shadow (y=46)
    c.hline(2, 61, 46, asph[0])

    # 1) Mountain shrub crest above tunnel headwall (y=1..4, x=6..57)
    for y in range(1, 5):
        for x in range(7, 57):
            if y == 1 and (x < 14 or x > 49):
                continue
            c.set(x, y, lawn[3] if (x + y) % 3 else fol[2])
            if y == 2 and x % 5 == 0:
                c.set(x, y, lawn[4])

    # 2) Form-Class A 3/4 Top Concrete Headwall Crown & Stepped Retaining Wing Tops!
    # Main headwall top slab: 6px deep horizontal 3/4 slab (y=4..9, x=10..53)
    c.rect(10, 4, 53, 9, conc[4])
    c.hline(10, 53, 4, conc[1])
    c.rect(11, 5, 52, 8, conc[5])
    c.hline(11, 52, 9, conc[6])   # crisp bright front cornice edge!
    c.hline(11, 52, 10, conc[1])  # 2px cornice overhang shadow
    c.hline(11, 52, 11, conc[2])
    # Expansion joints on 3/4 top slab
    for jx in (20, 32, 43):
        c.vline(jx, 5, 9, conc[3])

    # Left & Right Stepped Concrete Wing-Wall Buttresses (x=2..10 and x=53..61, strictly vertical sides!)
    for wx0, wx1 in [(2, 10), (53, 61)]:
        c.rect(wx0, 8, wx1, 45, conc[0])
        # 5px deep 3/4 concrete cap on wing buttress (y=8..12)
        c.rect(wx0 + 1, 9, wx1 - 1, 11, conc[5])
        c.hline(wx0 + 1, wx1 - 1, 12, conc[6])  # bright lip
        c.hline(wx0 + 1, wx1 - 1, 13, conc[1])  # overhang shadow
        c.rect(wx0 + 1, 14, wx1 - 1, 44, conc[3])
        c.vline(wx0 + 1, 14, 44, conc[4])
        # Formwork panel lines & tie-rod holes
        for py in (21, 29, 37):
            c.hline(wx0 + 1, wx1 - 1, py, conc[2])
            c.set(wx0 + 3, py - 3, conc[1])
            c.set(wx1 - 3, py - 3, conc[1])
        # Damp moss at base
        c.hline(wx0 + 1, wx1 - 1, 44, moss[2])
        c.set(wx0 + 2, 43, moss[3])

    # 3) Main Cast-Concrete Portal Facade (x=11..52, y=12..44)
    for y in range(12, 45):
        for x in range(11, 53):
            col = conc[3] if (x // 8 + y // 6) % 2 == 0 else pave[4]
            # Formwork seam grid
            if y in (18, 26, 34) or x in (19, 32, 44):
                col = conc[2]
            # Subtle vertical rainwater streaks under cornice
            if y < 18 and x in (15, 23, 40, 48):
                col = pave[2]
            c.set(x, y, col)

    # Concrete tunnel nameplate plaque above keystone (x=26..37, y=12..14)
    c.rect(26, 12, 37, 14, conc[1])
    c.hline(27, 36, 13, white[5])
    for tx in (28, 30, 33, 35):
        c.set(tx, 13, kuro[2])

    # 4) Arched Road Tunnel Bore with Eerie Warm Amber Sodium Ceiling Glow! (x=14..49, y=16..45)
    cx, cy = 31.5, 30.0
    for y in range(16, 46):
        for x in range(14, 50):
            dx = (x - cx) / 17.5
            dy = (y - cy) / 14.0 if y < cy else 0.0
            r2 = dx * dx + dy * dy
            in_lower = (y >= 30) and (abs(x - cx) <= 17.5)
            in_lower_open = (y >= 30) and (abs(x - cx) <= 15.0)

            if (y < 30 and 0.74 <= r2 <= 1.0) or (in_lower and not in_lower_open):
                # Concrete arch ring molding
                c.set(x, y, conc[5] if r2 < 0.86 else conc[1])
            elif (y < 30 and r2 < 0.74) or in_lower_open:
                # Inside tunnel vault!
                # Distance from main warm amber sodium ceiling lamp at (31.5, 21)
                ld2 = ((x - 31.5) / 1.35) ** 2 + (y - 21.5) ** 2
                # Smooth receding 3/4 concrete vault ring vs deeper dark bore
                inner_dx = (x - cx) / 11.4
                inner_dy = ((y - 4.5) - 31.5) / 9.8 if (y - 4.5) < 31.5 else 0.0
                ir2 = inner_dx * inner_dx + inner_dy * inner_dy
                deeper_bore = (ir2 < 1.0) and (24 <= y < 39)

                if y >= 39:
                    # Wet asphalt roadway inside & emerging from tunnel mouth
                    rcol = tarmac[1] if abs(x - 31.5) < 11 else conc[2]  # concrete inner sidewalk curbs!
                    if abs(x - 31.5) < 11:
                        # Amber sodium reflection sheen on wet road center!
                        if abs(x - 31.5) <= 4 and (x + y) % 2 == 0:
                            rcol = roof[1] if y < 42 else tarmac[2]
                    c.set(x, y, rcol)
                elif not deeper_bore:
                    # 3/4 Receding concrete tunnel vault ceiling & side walls washed by warm amber sodium glow!
                    if ld2 < 15:
                        wcol = orange[3] if ld2 < 7 else roof[3]
                    elif ld2 < 46:
                        wcol = roof[2] if (x + y) % 2 == 0 else pave[2]
                    elif ld2 < 98:
                        wcol = pave[1] if (x + y) % 3 else roof[1]
                    else:
                        wcol = pave[0]
                    c.set(x, y, wcol)
                else:
                    # Deeper receding tunnel interior darkness with smooth warm sodium atmospheric falloff
                    if ld2 < 24:
                        c.set(x, y, roof[2] if (x + y) % 2 == 0 else roof[1])
                    elif ld2 < 56:
                        c.set(x, y, roof[1] if (x + y) % 2 == 0 else asph[1])
                    else:
                        c.set(x, y, asph[0])

    # Front sodium ceiling lamp fixture (x=29..34, y=19..21) + receding second deeper lamp (x=31..32, y=27)
    c.rect(29, 19, 34, 20, steel_col := P["steel"][2])
    c.hline(29, 34, 20, orange[4])
    c.hline(30, 33, 21, yellow[5])  # bright glowing sodium core!
    c.set(28, 21, orange[3])
    c.set(35, 21, orange[3])
    # Deeper second receding ceiling sodium lamp inside tunnel perspective!
    c.hline(31, 32, 27, orange[4])
    c.set(31, 28, yellow[4])

    # Dashed orange/yellow center road line emerging from tunnel (x=31..32, y=39..45)
    for ry in (39, 40, 43, 44, 45):
        c.hline(31, 32, ry, orange[4] if ry >= 43 else orange[3])
    # White tunnel lane edge lines
    c.line(21, 39, 19, 45, white[3])
    c.line(42, 39, 44, 45, white[3])

    # 5) Circular Height Clearance Sign ("3.8m") mounted on upper-right portal wall (x=47..53, y=14..20)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                col = red[3] if d2 >= 6 else yellow[4]
                c.set(50 + dx, 17 + dy, col)
    # Dark clearance digits & top/bottom limit triangles inside sign
    c.set(50, 15, kuro[1])
    c.set(49, 17, kuro[1])
    c.set(51, 17, kuro[1])
    c.set(50, 19, kuro[1])

    # Yellow/black hazard reflector strip on left & right entrance jambs (y=34..40)
    for jy in range(34, 41):
        scol = yellow[4] if jy % 2 == 0 else kuro[1]
        c.set(14, jy, scol)
        c.set(49, jy, scol)

    return c.save("jp-j02-tunnel-conc-lit")


# ==============================================================================
# 8. jp-j02-barricade-tachiiri (3x2 = 48x32, Form-Class C)
# Yellow-and-black striped Japanese '立入禁止' steel A-frame roadblock draped
# with keep-out hazard tape and red flashing cone.
# ==============================================================================
def gen_barricade_tachiiri():
    c = Canvas(48, 32)
    yellow = P["yellow"]
    kuro = P["kuro"]
    steel = P["steel"]
    red = P["red"]
    orange = P["orange"]
    white = P["white"]
    asph = P["asphalt"]

    # Grounded shadows under A-frame legs & traffic cone (y=28..30)
    c.hline(2, 10, 29, asph[0])
    c.hline(27, 35, 29, asph[0])
    c.hline(11, 26, 28, asph[0])
    c.hline(36, 46, 29, asph[0])
    c.hline(37, 45, 30, asph[0])

    # --- A) Left & Right Steel A-Frame Stands (Form-Class C front/back leg depth!) ---
    # Left A-frame stand (x=3..9) & Right A-frame stand (x=28..34)
    for sx in (5, 30):
        # Rear leg (depth-offset higher & darker: reaches y=25)
        c.line(sx + 1, 9, sx + 3, 25, kuro[2])
        c.set(sx + 3, 25, kuro[0])
        # Front spread A-legs (brighter yellow tubular steel reaching y=28)
        c.line(sx, 8, sx - 2, 28, yellow[4])
        c.line(sx - 1, 9, sx - 3, 28, kuro[1])
        c.line(sx + 1, 8, sx + 2, 28, yellow[3])
        # Horizontal A-frame brace bar (y=21)
        c.hline(sx - 2, sx + 2, 21, yellow[3])
        c.hline(sx - 2, sx + 2, 22, kuro[1])
        # Top curved pipe loop above rail (y=6..8)
        c.hline(sx - 1, sx + 1, 6, yellow[5])
        c.set(sx - 1, 7, yellow[4])
        c.set(sx + 1, 7, yellow[3])
        # Black rubber foot caps
        c.hline(sx - 3, sx - 2, 28, kuro[0])
        c.hline(sx + 1, sx + 2, 28, kuro[0])

    # --- B) Top Horizontal Yellow-and-Black Striped Rail Bar (x=2..35, y=9..13) ---
    # 3/4 top edge (y=9) + 4px striped front face (y=10..13)
    c.hline(2, 35, 8, kuro[1])
    for x in range(2, 36):
        is_yellow_top = ((x // 3) % 2 == 0)
        c.set(x, 9, yellow[5] if is_yellow_top else kuro[2])  # 3/4 top pipe/bar bevel
        for y in range(10, 14):
            stripe = ((x + (y - 10)) // 3) % 2 == 0
            c.set(x, y, yellow[4] if stripe else kuro[1])
    c.hline(2, 35, 14, kuro[0])

    # Lower thin stabilizing pipe rail (x=5..31, y=24)
    for x in range(5, 32):
        c.set(x, 24, yellow[3] if (x // 3) % 2 == 0 else kuro[1])

    # --- C) Hanging '立入禁止' Placard Signboard (x=9..28, y=15..22) ---
    # Hanging chain rings at x=12, x=25
    c.set(12, 14, steel[5])
    c.set(25, 14, steel[5])
    c.rect(9, 15, 28, 22, red[2])       # crisp red border
    c.rect(10, 16, 27, 21, white[6])    # bright white enamel plate
    # 4 crisp 3x4 pixel kanji motifs for "立 入 禁 止" across x=11..25, y=17..20!
    # '立' (x=11..13)
    c.set(12, 17, red[2]); c.hline(11, 13, 18, red[2]); c.set(11, 19, red[3]); c.set(13, 19, red[3]); c.hline(11, 13, 20, red[2])
    # '入' (x=15..17)
    c.hline(15, 16, 17, red[2]); c.set(16, 18, red[2]); c.set(15, 19, red[2]); c.set(17, 19, red[2]); c.set(15, 20, red[3]); c.set(17, 20, red[2])
    # '禁' (x=19..21)
    c.set(19, 17, kuro[1]); c.set(21, 17, kuro[1]); c.hline(19, 21, 18, kuro[1]); c.set(20, 19, kuro[1]); c.hline(19, 21, 20, kuro[2])
    # '止' (x=23..25)
    c.vline(24, 17, 20, kuro[1]); c.set(25, 18, kuro[1]); c.vline(23, 19, 20, kuro[2]); c.hline(23, 25, 20, kuro[1])

    # --- D) Red Traffic Cone with Flashing Solar Blinker on Right (x=36..46, y=11..29) ---
    # 3/4 Square red rubber base (x=36..45, y=26..29)
    c.rect(36, 26, 45, 28, red[3])
    c.hline(37, 44, 26, red[4])  # 3/4 base top surface
    c.hline(36, 45, 28, red[1])
    c.hline(36, 45, 29, red[0])
    # Tapered cone body (y=15..26, center x=40.5)
    for y in range(15, 27):
        hw = 1 + (y - 15) * 3 // 10  # tapers from width 3 at top to width 8 at base
        x0 = 40 - hw
        x1 = 41 + hw
        is_collar = 19 <= y <= 21
        for x in range(x0, x1 + 1):
            if is_collar:
                col = white[6] if x <= 40 else (white[5] if x < x1 else white[3])
            else:
                col = red[4] if x <= 40 else (red[3] if x < x1 else red[1])
            c.set(x, y, col)

    # Glowing Red-Amber LED Warning Blinker atop cone (x=39..42, y=10..14)
    c.rect(39, 13, 42, 14, kuro[2])  # mount collar
    c.rect(39, 10, 42, 12, red[4])
    c.set(40, 11, yellow[5])         # bright flash core!
    c.set(41, 11, orange[5])
    # Subtle light rays
    c.set(37, 11, orange[4])
    c.set(44, 11, orange[4])
    c.set(40, 8, orange[4])

    # --- E) Draped Keep-Out Hazard Tape ('立入禁止' yellow/black tape sagging from A-frame to cone!) ---
    tape_pts = [
        (4, 12), (5, 14), (6, 16), (7, 17), (8, 18),
        (29, 15), (31, 16), (33, 18), (35, 19), (37, 19), (38, 18), (39, 17),
    ]
    for i, (tx, ty) in enumerate(tape_pts):
        tcol = yellow[5] if (i % 2 == 0) else kuro[1]
        c.set(tx, ty, tcol)
        c.set(tx, ty + 1, yellow[3] if (i % 2 == 0) else kuro[0])
    # Fluttering loose tape tail on left
    c.set(3, 15, yellow[4])
    c.set(2, 17, kuro[1])
    c.set(2, 18, yellow[5])

    return c.save("jp-j02-barricade-tachiiri")


# ==============================================================================
# 9. jp-j02-river-gauge-sign (2x3 = 32x48, Form-Class C)
# White-and-blue graduated vertical river water-level gauge post (量水標)
# standing beside a weathered riverbank caution sign.
# ==============================================================================
def gen_river_gauge_sign():
    c = Canvas(32, 48)
    white = P["white"]
    cool = P["coolwhite"]
    blue = P["blue"]
    teal = P["teal"]
    red = P["red"]
    yellow = P["yellow"]
    steel = P["steel"]
    conc = P["concrete"]
    cha = P["cha"]
    moss = P["moss"]
    lawn = P["lawn"]
    kuro = P["kuro"]
    asph = P["asphalt"]

    # Grounded shadows under concrete gauge footing & caution sign posts (y=45..46)
    c.hline(2, 14, 46, asph[0])
    c.hline(3, 14, 45, asph[0])
    c.hline(16, 30, 46, asph[0])
    c.hline(17, 29, 45, asph[0])

    # --- A) Left: River Water-Level Gauge Post (量水標, x=3..12, y=3..45) ---
    # 3/4 Concrete Riverbank Plinth Footing (x=3..12, y=38..45)
    c.rect(3, 38, 12, 45, conc[0])
    c.rect(4, 39, 11, 40, conc[5])   # 3/4 top bevel surface
    c.hline(4, 11, 40, conc[6])      # front lip
    c.rect(4, 41, 11, 44, conc[3])
    c.vline(4, 41, 44, conc[4])
    # Waterline algae/moss stain on concrete plinth base
    c.hline(4, 11, 44, moss[2])
    c.set(5, 43, moss[3])
    c.set(9, 43, teal[2])

    # Steel backing H-post & round top finial cap (x=6..9, y=3..38)
    c.hline(6, 9, 3, steel[5])
    c.hline(5, 10, 4, steel[3])
    c.vline(4, 5, 38, steel[2])   # dark left border frame
    c.vline(11, 5, 38, steel[1])  # dark right border frame

    # White-and-Blue Graduated Enamel Staff Gauge Face (x=5..10, y=5..38)
    for y in range(5, 39):
        for x in range(5, 11):
            c.set(x, y, white[6] if x < 9 else cool[4])

    # Top Red Danger High-Water Warning Zone (y=6..10)
    c.rect(5, 6, 10, 10, red[3])
    c.hline(5, 10, 6, red[4])
    c.hline(6, 8, 8, white[6])  # danger level tick

    # Blue-and-White Graduated Meter/Decimeter E-pattern Tick Marks (y=12..37)
    for y in range(12, 38):
        zone_even = ((y - 12) // 6) % 2 == 0
        sub = (y - 12) % 6
        if sub == 0:
            # Major meter division line + numeric dot
            c.hline(5, 10, y, blue[3])
        elif sub in (2, 4):
            # Graduated E-ticks alternating left/right
            if zone_even:
                c.hline(5, 8, y, blue[3])
            else:
                c.hline(7, 10, y, blue[4])
        if sub in (1, 3, 5) and not zone_even:
            c.set(5, y, blue[3])
    # Subtle water stain near bottom of gauge (y=36..38)
    c.hline(5, 10, 38, moss[3])

    # --- B) Right: Weathered Riverbank Caution Signboard ('増水注意', x=15..29, y=14..45) ---
    # Two vertical steel legs anchored in riverbank weeds (x=17..18, x=26..27, y=31..45)
    for lx in (17, 26):
        c.vline(lx, 31, 45, steel[4])
        c.vline(lx + 1, 31, 45, steel[1])
    # Horizontal cross-brace under board
    c.hline(17, 27, 36, steel[2])
    # Riverbank grass tufts around sign feet
    for gx, gc in [(16, lawn[3]), (19, lawn[4]), (25, lawn[3]), (28, lawn[4])]:
        c.set(gx, 44, gc)
        c.set(gx, 45, lawn[2])

    # Signboard outer frame + 3/4 rusted steel weather hood top (x=15..29, y=14..31)
    c.rect(15, 14, 29, 31, steel[1])
    # 2px 3/4 top hood cap (y=14..15) with rust patches
    c.hline(15, 29, 14, steel[4])
    c.hline(15, 29, 15, steel[5])
    c.set(18, 14, cha[3]); c.set(19, 15, cha[4])
    c.set(26, 14, cha[3])

    # Sign face interior (x=16..28, y=16..30)
    # Yellow caution header band (y=16..19)
    c.rect(16, 16, 28, 19, yellow[4])
    c.hline(16, 28, 16, yellow[2])  # hood shadow
    # Small hazard triangle / header text inside yellow band
    c.set(18, 17, kuro[1]); c.hline(17, 19, 18, kuro[1])
    c.hline(21, 26, 18, kuro[1])

    # White body panel (y=20..30) with rust streak & blue river-wave hazard pictogram!
    c.rect(16, 20, 28, 30, white[5])
    c.vline(28, 20, 30, cool[3])
    # Rust drip from bolt
    c.set(17, 20, cha[4]); c.set(17, 21, cha[5])
    # Red vertical/horizontal warning text strokes (y=21..24)
    c.hline(18, 22, 21, red[3])
    c.hline(24, 26, 21, red[3])
    c.hline(18, 26, 23, kuro[1])

    # Blue surging river wave graphic at bottom of sign (y=26..29)
    for wx in range(16, 29):
        wy = 27 if (wx % 4 < 2) else 26
        c.vline(wx, wy, 29, blue[3] if wy == 27 else blue[4])
        if wx in (19, 23, 27):
            c.set(wx, wy - 1, teal[5])  # wave crest spray!

    return c.save("jp-j02-river-gauge-sign")


# ==============================================================================
# 10. jp-j02-rural-toilet-hut (3x3 = 48x48, Form-Class A)
# Compact rustic cream-and-cedar Japanese rural park/roadside public restroom
# hut with sloped dark roof and crisp red/blue gender pictograms.
# ==============================================================================
def gen_rural_toilet_hut():
    c = Canvas(48, 48)
    kawara = P["kawara"]
    ibushi = P["ibushi"]
    cream = P["cream"]
    kinari = P["kinari"]
    cedar = P["cedar"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    conc = P["concrete"]
    steel = P["steel"]
    cool = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    blue = P["blue"]
    red = P["red"]
    yellow = P["yellow"]
    orange = P["orange"]
    moss = P["moss"]
    lawn = P["lawn"]
    asph = P["asphalt"]

    # Grounded drop shadow at bottom & right base (y=45..46)
    c.hline(4, 45, 46, asph[0])
    c.hline(5, 46, 45, asph[0])
    c.vline(45, 42, 45, asph[0])

    # 1) Concrete Foundation Slab & Threshold Step (x=4..44, y=42..45, 3/4 top ledge!)
    c.rect(4, 42, 44, 45, conc[0])
    c.hline(5, 43, 42, conc[5])   # 3/4 concrete slab top
    c.hline(5, 43, 43, conc[6])   # crisp bright step nose
    c.hline(5, 43, 44, conc[2])   # vertical riser face
    # Small grass/moss tuft at foundation corners
    c.set(5, 44, moss[3]); c.set(6, 44, moss[2])
    c.set(42, 44, moss[2]); c.set(43, 44, lawn[2])

    # 2) Strictly Orthographic Vertical Hut Walls (x=5..42, y=17..41)
    c.rect(5, 17, 42, 41, wood[0])
    # Cream stucco upper facade (y=18..33)
    for y in range(18, 34):
        for x in range(6, 42):
            col = cream[5] if (x + y) % 5 != 0 else cream[4]
            if x >= 39:
                col = cream[3]  # subtle right-side shading
            c.set(x, y, col)

    # Rustic horizontal/vertical cedar timber wainscot lower wall (y=34..41)
    for y in range(34, 42):
        for x in range(6, 42):
            if y == 34:
                col = cedar[5]  # top wooden trim rail
            elif x % 3 == 0:
                col = wood[2]   # vertical cedar plank groove
            else:
                col = cedar[3] if y < 39 else cedar[2]
            c.set(x, y, col)

    # Cedar structural corner posts & center dividing timber post (x=6..7, x=23..24, x=40..41)
    for px in (6, 23, 40):
        c.vline(px, 18, 41, cedar[3])
        c.vline(px + 1, 18, 41, wood[2])
    # Under-eave horizontal timber lintel & deep roof overhang shadow (y=17..19)
    c.hline(6, 41, 17, darkwood[1])
    c.hline(6, 41, 18, wood[1])

    # Clerestory frosted ventilation windows high on wall (y=19..21)
    for wx0, wx1 in [(9, 13), (16, 20), (27, 31), (34, 38)]:
        c.rect(wx0, 19, wx1, 21, wood[1])
        c.hline(wx0 + 1, wx1 - 1, 20, glass[3])
        c.set(wx0 + 1, 20, glass[5])

    # 3) Left Men's Doorway (x=9..20, y=23..41) & Right Women's Doorway (x=27..38, y=23..41)
    # Left Stall (Men's - Blue Pictogram)
    c.rect(9, 23, 20, 41, wood[1])
    # Warm cedar slatted door panel (x=10..19, y=24..41)
    for y in range(24, 42):
        for x in range(10, 20):
            c.set(x, y, cedar[4] if x % 2 == 0 else cedar[3])
    c.vline(10, 24, 41, wood[2])
    c.hline(10, 19, 24, wood[1])
    c.set(18, 33, steel[5])  # silver door handle

    # Crisp White Plaque + Blue Male Pictogram (x=12..17, y=26..33)
    c.rect(12, 26, 17, 33, white[6])
    c.vline(17, 26, 33, cool[3])
    # Male icon in blue: head (14..15, 27), broad shoulders (13..16, 29..30), legs (14 & 15, 31..32)
    c.hline(14, 15, 27, blue[3])
    c.hline(13, 16, 29, blue[3])
    c.hline(13, 16, 30, blue[2])
    c.set(14, 31, blue[3]); c.set(15, 31, blue[2])
    c.set(14, 32, blue[3]); c.set(15, 32, blue[2])

    # Right Stall (Women's - Red Pictogram)
    c.rect(27, 23, 38, 41, wood[1])
    for y in range(24, 42):
        for x in range(28, 38):
            c.set(x, y, cedar[4] if x % 2 == 0 else cedar[3])
    c.vline(28, 24, 41, wood[2])
    c.hline(28, 37, 24, wood[1])
    c.set(29, 33, steel[5])  # silver door handle

    # Crisp White Plaque + Red Female Pictogram (x=30..35, y=26..33)
    c.rect(30, 26, 35, 33, white[6])
    c.vline(35, 26, 33, cool[3])
    # Female icon in red: head (32..33, 27), narrow shoulders (32..33, 29), flared skirt (31..34, 30..31), legs (32..33, 32)
    c.hline(32, 33, 27, red[3])
    c.hline(32, 33, 29, red[3])
    c.hline(31, 34, 30, red[3])
    c.hline(31, 34, 31, red[2])
    c.set(32, 32, red[3]); c.set(33, 32, red[2])

    # 4) Center Wall Lamp & Outdoor Ceramic Hand-Wash Sink (x=21..26)
    # Warm glowing porch sconce lamp (x=23..24, y=21..23)
    c.rect(23, 20, 24, 21, steel[2])
    c.hline(23, 24, 22, yellow[5])
    c.hline(23, 24, 23, orange[4])
    c.set(22, 22, cream[6]); c.set(25, 22, cream[6])

    # Compact 3/4 Ceramic Wash Basin between doors (x=21..26, y=33..41)
    c.set(23, 32, steel[5]); c.set(24, 32, steel[3])  # chrome tap
    c.hline(21, 26, 33, white[6])  # 3/4 oval basin rim
    c.hline(21, 26, 34, cool[3])   # basin bowl interior
    c.set(23, 34, glass[4]); c.set(24, 34, glass[3])  # water shadow inside bowl
    c.hline(21, 26, 35, white[5])  # front lip of basin
    c.hline(22, 25, 36, cool[2])   # basin underside
    c.vline(23, 37, 41, steel[3])  # drain pipe
    c.vline(24, 37, 41, steel[1])

    # PVC Rainwater Downspout along right corner (x=42..43, y=17..42)
    c.vline(42, 17, 42, steel[4])
    c.vline(43, 17, 42, steel[2])

    # 5) Generous Form-Class A 3/4 Sloped Dark Corrugated/Slate Roof! (x=2..45, y=4..16: 13px deep roof!)
    # Ridge cap beam at top (y=4..5, x=4..43)
    c.hline(4, 43, 3, kawara[0])
    c.hline(3, 44, 4, ibushi[5])  # lit ridge cap top
    c.hline(3, 44, 5, kawara[2])  # ridge cap shadow seam

    # Broad front-sloping 3/4 dark roof plane (y=6..14, x=2..45)
    for y in range(6, 15):
        # Slight overhang step near eaves (strictly rectangular/parallel roof plane!)
        for x in range(3, 45):
            # Standing-seam / corrugated dark slate metal ribs every 4px
            if x % 4 == 0:
                col = kawara[4] if y < 11 else kawara[3]  # lit rib ridge
            elif x % 4 == 1:
                col = kawara[1]  # rib shadow groove
            else:
                col = kawara[2] if y > 9 else kawara[3]
            c.set(x, y, col)
        c.set(2, y, kawara[0])
        c.set(45, y, kawara[0])

    # Subtle rustic moss patches on shaded right roof slope
    for mx, my in [(34, 7), (35, 7), (35, 8), (39, 11), (40, 11), (40, 12), (9, 12), (10, 13)]:
        c.set(mx, my, moss[2] if my % 2 else moss[3])

    # Crisp roof front fascia & rain gutter lip (y=15..16, x=2..45)
    c.hline(2, 45, 15, ibushi[6])  # bright front gutter highlight!
    c.hline(2, 45, 16, kawara[0])  # bottom fascia edge

    # Cylindrical Roof Stink-Vent Pipe protruding through right roof slope (x=36..39, y=1..7)
    c.hline(36, 39, 1, steel[5])   # 3/4 cap top
    c.hline(35, 40, 2, steel[6])   # weather hood brim
    c.hline(36, 39, 3, steel[1])
    for vy in range(4, 8):
        c.set(36, vy, steel[2])
        c.set(37, vy, steel[5])
        c.set(38, vy, steel[3])
        c.set(39, vy, kawara[0])
    c.hline(36, 39, 8, kawara[1])  # roof flashing collar

    return c.save("jp-j02-rural-toilet-hut")


# ==============================================================================
# 4x Nearest-Neighbor QA Contact Sheet Builder
# ==============================================================================
SPECS = [
    ("jp-j02-bridge-truss-red", "4x2 (64x32) | Class C", gen_bridge_truss_red),
    ("jp-j02-bridge-stone-arch", "4x2 (64x32) | Class A", gen_bridge_stone_arch),
    ("jp-j02-bridge-rust-foot", "4x2 (64x32) | Class C", gen_bridge_rust_foot),
    ("jp-j02-dote-concrete-st", "3x3 (48x48) | Class A", gen_dote_concrete_st),
    ("jp-j02-dote-bench-bike", "3x2 (48x32) | Class C", gen_dote_bench_bike),
    ("jp-j02-tunnel-brick-dead", "4x3 (64x48) | Class A", gen_tunnel_brick_dead),
    ("jp-j02-tunnel-conc-lit", "4x3 (64x48) | Class A", gen_tunnel_conc_lit),
    ("jp-j02-barricade-tachiiri", "3x2 (48x32) | Class C", gen_barricade_tachiiri),
    ("jp-j02-river-gauge-sign", "2x3 (32x48) | Class C", gen_river_gauge_sign),
    ("jp-j02-rural-toilet-hut", "3x3 (48x48) | Class A", gen_rural_toilet_hut),
]


def build_preview(paths):
    scale = 4
    cols, rows = 5, 2
    card_w, card_h = 300, 280
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (22, 23, 30, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
        font_label = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except Exception:
        font_title = font_label = font_sub = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J02_B09 - Japanese Rural Levee (Dote), Bridges, Tunnels & River Props (4x Nearest-Neighbor QA)",
        fill=(230, 232, 240, 255),
        font=font_title,
    )

    for idx, ((name, meta, _), png_path) in enumerate(zip(SPECS, paths)):
        r = idx // cols
        c_idx = idx % cols
        cx = pad + c_idx * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        # Card box
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(33, 35, 46, 255), outline=(66, 70, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        up = sp.resize((sw * scale, sh * scale), Image.Resampling.NEAREST)

        # Center 16px-grid checkerboard stage inside card
        stage_x = cx + (card_w - sw * scale) // 2
        stage_y = cy + (215 - sh * scale) // 2 + 8

        tile_px = 16 * scale
        for ty in range(sh // 16):
            for tx in range(sw // 16):
                chk = (52, 56, 70, 255) if (tx + ty) % 2 == 0 else (45, 48, 61, 255)
                bx0 = stage_x + tx * tile_px
                by0 = stage_y + ty * tile_px
                draw.rectangle([bx0, by0, bx0 + tile_px - 1, by0 + tile_px - 1], fill=chk)

        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sw * scale, stage_y + sh * scale],
            outline=(92, 98, 120, 255),
        )
        sheet.alpha_composite(up, (stage_x, stage_y))

        short_name = name.replace("jp-j02-", "")
        draw.text((cx + 12, cy + card_h - 46), f"{idx + 1}. {short_name}", fill=(238, 240, 246, 255), font=font_label)
        draw.text((cx + 12, cy + card_h - 26), meta, fill=(158, 164, 184, 255), font=font_sub)

    sheet.save(PREVIEW_PATH)


def main():
    paths = []
    for name, meta, fn in SPECS:
        p = fn()
        paths.append(p)
        print(f"Generated {p.name} ({meta})")
    build_preview(paths)
    print(f"Saved 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
