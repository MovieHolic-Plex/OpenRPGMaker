#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b04 (항만 컨테이너·부두·선박 화물·크레인 10종)
Blank-slate 1-Pass pixel art generator locked 100% to fable-city.json.
Enforces Form-Class A / C 3/4 orthographic physical depth, binary alpha, and 0 pure black (#000000).
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps = {}
    allowed = set()
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            rgba = (rgb[0], rgb[1], rgb[2], 255)
            cols.append(rgba)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TR = (0, 0, 0, 0)

# Tiny 3x5 / 4x5 pixel glyphs for authentic maritime container & port stencils
GLYPHS_3X5 = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "101", "101", "101"],
    "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "110", "001", "110"],
    "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "110"],
    "-": ["000", "000", "111", "000", "000"],
}


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TR)
        self.px = self.img.load()

    def set(self, x: int, y: int, col):
        if 0 <= x < self.w and 0 <= y < self.h and col is not None:
            self.px[x, y] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TR

    def rect(self, x0: int, y0: int, x1: int, y1: int, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col, thick: int = 1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if thick <= 1:
                self.set(x, y, col)
            else:
                r = thick // 2
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.set(x + ox, y + oy, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col):
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col, inner_ratio: float = 0.62):
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        ir2 = inner_ratio * inner_ratio
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.5)
                ny = (y - cy) / max(ry, 0.5)
                d2 = nx * nx + ny * ny
                if ir2 <= d2 <= 1.0:
                    self.set(x, y, col)

    def text3x5(self, x: int, y: int, text: str, col_fn):
        cx = x
        for ch in text:
            if ch == " ":
                cx += 2
                continue
            g = GLYPHS_3X5.get(ch)
            if g:
                for gy, row in enumerate(g):
                    for gx, bit in enumerate(row):
                        if bit == "1":
                            px_x = cx + gx
                            px_y = y + gy
                            c = col_fn(px_x, px_y) if callable(col_fn) else col_fn
                            self.set(px_x, px_y, c)
            cx += 4

    def shadow_box(self, x0: int, y0: int, x1: int, y1: int):
        """Opaque 2-tone bottom-right ground contact shadow."""
        self.rect(x0 + 2, y0, x1 + 1, y1, P["asphalt"][1])
        self.rect(x0 + 1, y0, x1, y1 - 1, P["asphalt"][0])
        self.set(x0 + 1, y1, P["asphalt"][1])
        self.set(x1 + 1, y0, TR)


def draw_iso_corner_casting(c: Canvas, x: int, y: int, body_ramp, is_top: bool = True):
    """4x4 heavy container corner casting block with dark twist-lock aperture."""
    c.rect(x, y, x + 3, y + 3, P["steel"][2])
    c.hline(x, x + 3, y, P["steel"][4] if is_top else body_ramp[3])
    c.vline(x, y, y + 3, P["steel"][3])
    c.vline(x + 3, y, y + 3, P["steel"][1])
    c.hline(x, x + 3, y + 3, P["kuro"][1])
    # Twist-lock oval slot
    c.set(x + 1, y + 1, P["kuro"][0])
    c.set(x + 2, y + 1, P["kuro"][0])
    c.set(x + 1, y + 2, P["steel"][1])
    c.set(x + 2, y + 2, P["steel"][3])


def gen_container_red() -> Image.Image:
    """1. mo2k-c18-container-red (5x3 = 80x48, Form-Class A)
    Corrugated crimson-red 20ft shipping container with steel locking bars, white serial stencil, corner castings."""
    c = Canvas(5, 3)
    red = P["red"]
    maple = P["maple"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]

    # Ground contact shadow (bottom-right)
    c.shadow_box(3, 42, 77, 46)

    # Outer orthographic silhouette frame (x=2..75, y=3..43) — strictly vertical left/right walls!
    c.rect(2, 3, 75, 43, maple[0])

    # === 3/4 TOP ROOF (y=3..14, 12px deep rectangular roof) ===
    c.rect(3, 4, 74, 14, red[2])
    c.hline(3, 74, 3, maple[1])  # back roof outline
    c.hline(6, 71, 4, red[3])    # back top structural rail
    c.hline(6, 71, 13, red[3])   # front top structural rail

    # Transverse pressed roof corrugations (x=7..70, y=5..12)
    for x in range(7, 71):
        phase = (x - 7) % 4
        if phase == 0:
            col = red[4]
        elif phase == 1:
            col = red[3]
        elif phase == 2:
            col = red[2]
        else:
            col = red[1]
        c.vline(x, 5, 12, col)
        if phase == 0:
            c.set(x, 5, red[4])
            c.set(x, 12, red[5] if x < 42 else red[4])
        elif phase == 3:
            c.set(x, 5, maple[2])

    # Subtle weathered sun/salt patches on roof
    for wx, wy in [(19, 7), (20, 7), (21, 8), (47, 9), (48, 9), (49, 10)]:
        c.set(wx, wy, P["aka"][4])
    for rx, ry in [(34, 6), (35, 6), (62, 11)]:
        c.set(rx, ry, P["brick"][3])

    # 4 Roof ISO corner castings (top-back & top-front corners)
    draw_iso_corner_casting(c, 2, 3, red, True)
    draw_iso_corner_casting(c, 72, 3, red, True)
    draw_iso_corner_casting(c, 2, 11, red, True)
    draw_iso_corner_casting(c, 72, 11, red, True)

    # Crisp 1px front roof lip (y=15) + 1px deep eave shadow (y=16)
    c.hline(6, 71, 15, red[4])
    for x in range(7, 50, 4):
        c.set(x, 15, red[5])
    c.hline(2, 5, 15, steel[5])
    c.hline(72, 75, 15, steel[4])
    c.hline(3, 74, 16, maple[0])

    # === FRONT ELEVATION (y=17..40) ===
    # Left 2/3: Deep vertical corrugated steel wall (x=3..50, y=17..40)
    c.vline(2, 16, 40, maple[1])
    c.vline(3, 17, 40, red[3])
    c.vline(4, 17, 40, red[2])

    def rib_phase(x: int) -> int:
        return (x - 5) % 4

    for x in range(5, 51):
        ph = rib_phase(x)
        if ph == 0:
            col = red[4]   # lit left ridge bevel
        elif ph == 1:
            col = red[3]   # flat ridge crest
        elif ph == 2:
            col = red[1]   # right shadow slope
        else:
            col = maple[2] # deep recessed trough
        c.vline(x, 17, 40, col)
        # Top under-header & bottom sill ambient occlusion inside troughs
        if ph in (2, 3):
            c.set(x, 17, maple[0])
            c.set(x, 18, maple[1])
            c.set(x, 40, maple[0])
        else:
            c.set(x, 17, red[2])
            c.set(x, 39, red[2])
            c.set(x, 40, red[1])

    # Maritime rust & salt-spray weathering near bottom sill
    for rx, ry in [(7, 39), (8, 40), (16, 38), (16, 39), (28, 40), (39, 39), (40, 40)]:
        c.set(rx, ry, P["rooftile"][1])
    for sx, sy in [(11, 39), (25, 40), (45, 39)]:
        c.set(sx, sy, P["brick"][4])

    # Crisp white shipping line badge & ISO serial stencil modulated over 3D ribs!
    def stencil_col(px_x: int, _px_y: int):
        ph = rib_phase(px_x)
        return white[6] if ph in (0, 1) else P["coolwhite"][2]

    # Bold shipping line emblem box + "KMTC" / "BSNU 408"
    c.rect(7, 20, 13, 26, white[5])
    c.rect(8, 21, 12, 25, red[2])
    c.hline(9, 11, 22, white[6])
    c.hline(9, 11, 24, P["yellow"][4])
    c.text3x5(16, 21, "BSNU", stencil_col)
    c.text3x5(33, 21, "408", stencil_col)

    # Secondary ISO size/weight table lines (y=29..35)
    c.text3x5(16, 29, "22G1", stencil_col)
    for row_y, length in [(30, 11), (32, 9), (34, 11)]:
        for tx in range(33, 33 + length):
            if tx % 2 == 0:
                c.set(tx, row_y, stencil_col(tx, row_y))

    # High-cube / heavy cargo yellow-black hazard triangle sticker on upper right of wall
    c.rect(45, 19, 49, 23, P["yellow"][4])
    c.rect(46, 20, 48, 22, P["yellow"][5])
    c.set(47, 20, kuro[1])
    c.set(47, 21, kuro[1])
    c.hline(45, 49, 23, kuro[1])

    # === RIGHT CARGO DOUBLE-DOOR BAY WITH 4 GALVANIZED LOCKING BARS (x=51..74, y=17..40) ===
    # Heavy vertical divider steel post (x=51..52)
    c.vline(51, 16, 41, maple[0])
    c.vline(52, 17, 40, red[3])

    # Two recessed cargo door leaves (x=53..62 and x=64..73) with black rubber gaskets
    c.rect(53, 17, 73, 40, kuro[1])  # rubber perimeter seal
    for lx0, lx1 in [(54, 62), (64, 72)]:
        c.rect(lx0, 18, lx1, 39, red[2])
        # Horizontal pressed door panels
        for py in (20, 25, 30, 35):
            c.hline(lx0, lx1, py, red[4])
            c.hline(lx0, lx1, py + 1, red[3])
            c.hline(lx0, lx1, py + 2, maple[2])
        # Door hinges on outer edges
        for hy in (20, 29, 37):
            hx = lx0 if lx0 == 54 else lx1
            c.rect(hx, hy, hx, hy + 1, steel[3])

    # Customs CSC brass/silver data plate & warning decal on left door leaf
    c.rect(56, 26, 59, 28, steel[4])
    c.rect(66, 26, 69, 28, P["orange"][4])

    # 4 Heavy vertical galvanized steel locking bars + cam keepers + latch handles!
    for bx in (56, 60, 66, 70):
        c.vline(bx, 17, 40, steel[5])
        c.vline(bx + 1, 17, 40, maple[0])  # 1px crisp shadow beside rod
        # Top & bottom cam engagement jaws
        c.set(bx, 17, steel[6])
        c.set(bx, 40, steel[3])
        # Guide brackets along the door
        for ky in (21, 29, 37):
            c.set(bx - 1, ky, steel[3])
            c.set(bx, ky, steel[6])
        # Forged locking lever handles at y=33..34
        c.hline(bx - 1, bx + 1, 33, steel[4])
        c.set(bx + 1, 34, P["yellow"][4] if bx == 60 else steel[2])

    # Right outer corner column (x=74..75)
    c.vline(74, 16, 40, red[2])
    c.vline(75, 16, 40, maple[0])

    # === BOTTOM BASE SILL & FORKLIFT POCKETS (y=41..43) ===
    c.rect(6, 41, 71, 43, maple[1])
    c.hline(6, 71, 41, red[2])
    c.hline(6, 71, 43, kuro[0])
    # Reinforced forklift tine pockets
    for fx in (17, 32):
        c.rect(fx, 41, fx + 7, 43, steel[2])
        c.rect(fx + 1, 42, fx + 6, 43, kuro[0])
    # Bottom ISO corner castings
    draw_iso_corner_casting(c, 2, 40, red, False)
    draw_iso_corner_casting(c, 72, 40, red, False)

    return c.img


def gen_container_blue() -> Image.Image:
    """2. mo2k-c18-container-blue (5x3 = 80x48, Form-Class A)
    Corrugated royal-blue shipping container with weathered ribs, cargo seal markings, and wooden crate stacks inside a cracked door."""
    c = Canvas(5, 3)
    blue = P["blue"]
    navy = P["navy"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cedar = P["cedar"]
    wood = P["wood"]

    # Ground contact shadow (including ajar right door shadow extension)
    c.shadow_box(3, 42, 77, 46)

    # Outer orthographic box (x=2..75, y=3..43)
    c.rect(2, 3, 75, 43, navy[0])

    # === 3/4 TOP ROOF (y=3..14, 12px deep) ===
    c.rect(3, 4, 74, 14, blue[2])
    c.hline(3, 74, 3, navy[0])
    c.hline(6, 71, 4, blue[3])
    c.hline(6, 71, 13, blue[3])

    for x in range(7, 71):
        ph = (x - 7) % 4
        col = [blue[4], blue[3], blue[2], navy[2]][ph]
        c.vline(x, 5, 12, col)
        if ph == 0:
            c.set(x, 12, blue[5] if x < 45 else blue[4])
        elif ph == 3:
            c.set(x, 5, navy[1])

    # Sea-salt & rust wear patches on roof
    for wx, wy in [(15, 8), (16, 8), (17, 9), (53, 6), (54, 7)]:
        c.set(wx, wy, P["tile"][5])
    for rx, ry in [(26, 10), (27, 10), (61, 8), (62, 8)]:
        c.set(rx, ry, P["rooftile"][2])

    draw_iso_corner_casting(c, 2, 3, blue, True)
    draw_iso_corner_casting(c, 72, 3, blue, True)
    draw_iso_corner_casting(c, 2, 11, blue, True)
    draw_iso_corner_casting(c, 72, 11, blue, True)

    # Crisp 1px front roof edge (y=15) + 1px eave shadow (y=16)
    c.hline(6, 71, 15, blue[5])
    for x in range(8, 46, 4):
        c.set(x, 15, P["coolwhite"][4])
    c.hline(2, 5, 15, steel[5])
    c.hline(72, 75, 15, steel[4])
    c.hline(3, 74, 16, navy[0])

    # === FRONT CORRUGATED WALL (x=3..46, y=17..40) ===
    c.vline(2, 16, 40, navy[0])
    c.vline(3, 17, 40, blue[3])
    c.vline(4, 17, 40, blue[2])

    def rib_phase(x: int) -> int:
        return (x - 5) % 4

    for x in range(5, 47):
        ph = rib_phase(x)
        col = [blue[4], blue[3], blue[1], navy[1]][ph]
        c.vline(x, 17, 40, col)
        if ph in (2, 3):
            c.set(x, 17, navy[0])
            c.set(x, 40, navy[0])
        else:
            c.set(x, 17, blue[2])
            c.set(x, 40, blue[1])

    # Weathered harbor rust streaks & weld patina on blue ribs
    for rx, ry in [(9, 38), (9, 39), (10, 40), (21, 18), (21, 19), (33, 39), (34, 40), (42, 37), (42, 38)]:
        c.set(rx, ry, P["rooftile"][2])
    for rx, ry in [(10, 39), (33, 40), (42, 39)]:
        c.set(rx, ry, P["soil"][2])

    def stencil_col(px_x: int, _px_y: int):
        return white[6] if rib_phase(px_x) in (0, 1) else P["coolwhite"][2]

    # Korean port line wave emblem + "ICNU 719" stencil
    c.hline(7, 22, 20, P["glass"][5])
    c.hline(8, 23, 21, white[6])
    c.text3x5(7, 23, "ICNU", stencil_col)
    c.text3x5(25, 23, "719", stencil_col)

    # Customs cargo seal & hazard placards
    c.rect(8, 31, 12, 35, white[5])
    c.rect(9, 32, 11, 34, P["orange"][3])
    for tx in range(15, 34, 2):
        c.set(tx, 32, stencil_col(tx, 32))
        if tx < 29:
            c.set(tx, 34, stencil_col(tx, 34))

    # === CRACKED / OPEN CARGO DOOR BAY REVEALING WOODEN CRATES INSIDE (x=47..75, y=17..40) ===
    # Structural divider post
    c.vline(47, 16, 41, navy[0])
    c.vline(48, 17, 40, blue[3])

    # Left door leaf CLOSED with locking bars & broken cargo seal tag (x=49..58)
    c.rect(49, 17, 58, 40, kuro[1])
    c.rect(50, 18, 57, 39, blue[2])
    for py in (21, 27, 33):
        c.hline(50, 57, py, blue[4])
        c.hline(50, 57, py + 1, navy[2])
    for bx in (52, 56):
        c.vline(bx, 17, 40, steel[5])
        c.vline(bx + 1, 17, 40, navy[0])
        for ky in (20, 29, 37):
            c.set(bx, ky, steel[6])
    # Dangling broken orange customs security seal tag at latch
    c.hline(54, 57, 33, steel[4])
    c.set(57, 34, P["orange"][4])
    c.set(57, 35, P["orange"][3])

    # OPEN DARK INTERIOR HOLD (x=59..71, y=18..40)
    c.rect(59, 17, 72, 40, kuro[0])
    # Deep doorway soffit & left jamb shadow so crates sit genuinely recessed inside!
    c.rect(59, 18, 71, 20, kuro[0])
    c.vline(59, 18, 40, kuro[0])
    c.vline(60, 18, 40, navy[0])
    c.hline(59, 71, 39, wood[3])
    c.hline(59, 71, 40, wood[1])

    # Stacked Wooden Cargo Crates clearly visible inside the open bay!
    # Bottom crate 1 (x=61..66, y=29..38)
    c.rect(61, 29, 66, 31, cedar[5])  # 3px 3/4 crate top
    c.hline(61, 66, 31, cedar[6])
    c.rect(61, 32, 66, 38, cedar[3])
    c.rect(62, 33, 65, 37, cedar[2])
    c.line(62, 37, 65, 33, cedar[4])  # diagonal brace
    c.set(62, 34, white[5])           # shipping label
    c.set(63, 34, white[5])

    # Bottom crate 2 tucked beside it (x=67..71, y=30..38)
    c.rect(67, 30, 71, 32, P["straw"][4])
    c.rect(67, 33, 71, 38, wood[4])
    c.vline(69, 30, 38, kuro[1])      # steel strap

    # Upper crate stacked on top (x=62..69, y=22..28)
    c.rect(62, 22, 69, 24, cedar[4])  # 3px 3/4 top catching doorway light
    c.hline(62, 69, 24, cedar[5])
    c.rect(62, 25, 69, 28, cedar[3])
    c.hline(63, 68, 26, wood[2])
    c.rect(65, 25, 67, 27, P["yellow"][4])  # yellow customs sticker

    # Right door leafajar / swung open edge-on at x=72..75 (strict vertical orthographic foreshortened leaf!)
    c.rect(72, 17, 75, 41, navy[1])
    c.vline(72, 17, 41, kuro[1])     # rubber gasket edge
    c.vline(73, 17, 40, blue[4])     # lit inner steel edge of open door
    c.vline(74, 17, 40, steel[5])    # gleaming locking rod on open door edge
    for ky in (20, 28, 36):
        c.set(75, ky, steel[4])      # protruding cam latch ears

    # === BOTTOM BASE SILL & FORKLIFT POCKETS (y=41..43) ===
    c.rect(6, 41, 71, 43, navy[1])
    c.hline(6, 58, 41, blue[2])
    # Polished steel threshold plate beneath open doorway (x=59..71)
    c.hline(59, 71, 41, steel[5])
    c.hline(59, 71, 42, steel[3])
    c.hline(6, 71, 43, kuro[0])
    for fx in (15, 30):
        c.rect(fx, 41, fx + 7, 43, steel[2])
        c.rect(fx + 1, 42, fx + 6, 43, kuro[0])

    draw_iso_corner_casting(c, 2, 40, blue, False)
    draw_iso_corner_casting(c, 72, 40, blue, False)

    return c.img


def gen_container_reefer() -> Image.Image:
    """3. mo2k-c18-container-reefer (5x3 = 80x48, Form-Class A)
    Crisp white insulated maritime refrigerated reefer container fitted with front cooling fan grille & digital temp unit."""
    c = Canvas(5, 3)
    white = P["white"]
    cw = P["coolwhite"]
    steel = P["steel"]
    kuro = P["kuro"]
    navy = P["navy"]
    blue = P["blue"]
    glass = P["glass"]

    # Ground contact shadow
    c.shadow_box(3, 42, 77, 46)

    # Outer orthographic box (x=2..75, y=3..43)
    c.rect(2, 3, 75, 43, cw[0])

    # === 3/4 INSULATED WHITE ROOF (y=3..14, 12px deep) ===
    c.rect(3, 4, 74, 14, white[5])
    c.hline(3, 74, 3, cw[0])
    c.hline(6, 71, 4, white[6])
    c.hline(6, 71, 13, cw[4])

    # Smooth insulated sandwich-panel expansion seams on roof (every 9px)
    for sx in range(32, 70, 9):
        c.vline(sx, 5, 13, cw[3])
        c.vline(sx + 1, 5, 13, white[6])

    # Top machinery vent hatch & refrigerant service plate on left roof (x=7..27, y=5..12)
    c.rect(7, 5, 27, 12, cw[2])
    c.rect(8, 6, 26, 11, steel[4])
    for gx in range(10, 20, 2):
        c.vline(gx, 7, 10, kuro[2])
    # Copper/brass refrigerant header valve block on roof hatch
    c.rect(21, 7, 25, 10, steel[2])
    c.hline(22, 24, 8, P["orange"][4])

    # Stainless steel ISO corner castings
    draw_iso_corner_casting(c, 2, 3, cw, True)
    draw_iso_corner_casting(c, 72, 3, cw, True)
    draw_iso_corner_casting(c, 2, 11, cw, True)
    draw_iso_corner_casting(c, 72, 11, cw, True)

    # Crisp 1px front roof edge (y=15) + 1px cool eave shadow (y=16)
    c.hline(6, 71, 15, white[6])
    c.hline(2, 5, 15, steel[6])
    c.hline(72, 75, 15, steel[5])
    c.hline(3, 74, 16, cw[0])

    # === LEFT INTEGRATED MARINE REFRIGERATION MACHINERY UNIT (x=4..29, y=17..40) ===
    c.vline(2, 16, 40, cw[0])
    c.vline(3, 17, 40, steel[4])
    c.rect(4, 17, 29, 40, kuro[2])
    c.rect(5, 18, 28, 39, steel[2])
    c.vline(29, 17, 40, cw[0])

    # Large circular condenser cooling fan grille (center cx=12.5, cy=25.5, r=6)
    c.ellipse(12.5, 25.5, 6.2, 6.2, kuro[0])
    # 4 silver axial turbine blades inside fan shroud
    for dx, dy in [(-3, -2), (-2, -2), (2, 2), (3, 2), (-2, 2), (-2, 3), (2, -2), (2, -3)]:
        c.set(12 + dx, 25 + dy, steel[4])
    for dx, dy in [(-4, -1), (4, 1), (-1, 4), (1, -4)]:
        c.set(12 + dx, 25 + dy, steel[3])
    # Central fan motor hub + protective cross wire guard
    c.hline(7, 18, 25, steel[3])
    c.vline(12, 20, 31, steel[3])
    c.ellipse_ring(12.5, 25.5, 6.2, 6.2, steel[4], 0.80)
    c.rect(12, 25, 13, 26, steel[6])

    # Bottom compressor intake louvers below fan (x=6..18, y=33..38)
    c.rect(6, 33, 18, 38, kuro[1])
    for ly in (34, 36, 38):
        c.hline(7, 17, ly, steel[3])
    # Brand badge above fan ("CARRIER/TK" blue bar)
    c.hline(8, 16, 18, blue[4])

    # Right control column (x=20..28, y=18..39): Digital temp LED + gauges + coiled 440V shore cable
    c.rect(20, 18, 27, 30, navy[1])
    c.rect(21, 19, 26, 23, kuro[0])  # Digital LED screen bezel
    # Glowing "-18" cyan/emerald pixels!
    c.set(21, 21, glass[6])
    c.vline(23, 20, 22, glass[6])
    c.rect(25, 20, 26, 22, P["green"][4])
    # Status LEDs & analog pressure dial
    c.set(21, 25, P["green"][5])
    c.set(23, 25, P["yellow"][4])
    c.set(25, 25, P["red"][4])
    c.rect(21, 27, 26, 29, steel[4])
    c.set(22, 28, navy[2])
    c.set(25, 28, kuro[1])

    # Coiled bright-yellow 3-phase marine power cable hung at x=20..27, y=31..38
    c.ellipse_ring(23.5, 35.0, 3.3, 3.2, P["yellow"][4], 0.45)
    c.set(22, 33, P["yellow"][5])
    c.set(23, 32, steel[5])          # hanger hook
    c.rect(26, 36, 27, 38, P["red"][3])  # red industrial CEE plug

    # === RIGHT INSULATED WHITE REEFER BODY & SEALED INSPECTION DOOR (x=30..74, y=17..40) ===
    c.rect(30, 17, 73, 40, white[5])
    c.hline(30, 73, 17, cw[3])
    c.hline(30, 73, 40, cw[2])

    # Subtle vertical stainless T-panel seams (distinct smooth reefer cladding!)
    for px_x in range(31, 60):
        if (px_x - 31) % 6 == 0:
            c.vline(px_x, 18, 39, cw[3])
            c.vline(px_x + 1, 18, 39, white[6])

    # Crisp blue & ice-cyan "REEFER" stripe across y=20..22
    c.hline(31, 59, 20, blue[4])
    c.hline(31, 59, 21, glass[4])
    c.hline(31, 59, 22, blue[3])

    # Pixel Snowflake / Cold-Chain Emblem (x=33..39, y=25..31)
    cx, cy = 36, 28
    c.hline(cx - 3, cx + 3, cy, blue[4])
    c.vline(cx, cy - 3, cy + 3, blue[4])
    for d in (-2, 2):
        c.set(cx + d, cy + d, glass[5])
        c.set(cx + d, cy - d, glass[5])
    c.set(cx, cy, white[6])

    # Navy serial & temperature stencil ("RFRU 902" + "-25C")
    c.text3x5(42, 25, "RFRU", navy[2])
    c.text3x5(42, 32, "902", blue[3])

    # Right sealed thermal access door with stainless locking rods (x=60..73, y=17..40)
    c.rect(60, 17, 73, 40, kuro[1])  # black thermal rubber gasket
    c.rect(61, 18, 72, 39, white[5])
    c.vline(66, 18, 39, kuro[2])     # center door seal
    for bx in (63, 70):
        c.vline(bx, 17, 40, steel[6])
        c.vline(bx + 1, 17, 40, cw[1])
        for ky in (21, 29, 37):
            c.set(bx - 1, ky, steel[4])
            c.set(bx, ky, white[6])
        c.hline(bx - 1, bx + 1, 33, steel[4])

    c.vline(74, 16, 40, cw[3])
    c.vline(75, 16, 40, cw[0])

    # === BOTTOM ALUMINUM/STEEL UNDERFRAME & FORKLIFT POCKETS (y=41..43) ===
    c.rect(6, 41, 71, 43, steel[2])
    c.hline(6, 71, 41, steel[4])
    c.hline(6, 71, 43, kuro[1])
    for fx in (35, 50):
        c.rect(fx, 41, fx + 7, 43, steel[3])
        c.rect(fx + 1, 42, fx + 6, 43, kuro[0])
    # Condensate drain pipe under cooling unit
    c.set(11, 42, glass[5])
    c.set(11, 43, glass[4])

    draw_iso_corner_casting(c, 2, 40, cw, False)
    draw_iso_corner_casting(c, 72, 40, cw, False)

    return c.img


def gen_port_bollard() -> Image.Image:
    """4. mo2k-c18-port-bollard-hd (2x2 = 32x32, Form-Class C)
    Massive weathered yellow-painted cast-iron harbor mooring bollard wrapped tightly in thick coiled marine hawser rope."""
    c = Canvas(2, 2)
    yel = P["yellow"]
    org = P["orange"]
    steel = P["steel"]
    kuro = P["kuro"]
    straw = P["straw"]
    cedar = P["cedar"]
    wood = P["wood"]

    # Ground contact shadow under plinth & coiled rope
    c.ellipse(13.5, 25.8, 11.5, 4.0, P["asphalt"][0])
    c.ellipse(22.5, 25.8, 7.2, 3.6, P["asphalt"][0])

    # Heavy bolted steel & concrete pier mounting base plate (x=2..21, y=21..27)
    c.rect(2, 22, 21, 26, kuro[1])
    c.rect(3, 21, 20, 23, steel[3])   # 3px 3/4 beveled base plate top
    c.hline(3, 20, 21, steel[4])
    c.rect(3, 24, 20, 26, steel[1])   # base plate front thickness
    # Chipped hazard-yellow warning edge stripes on base flange
    for sx in (4, 8, 12, 16):
        c.hline(sx, sx + 1, 24, yel[3])
        c.hline(sx, sx + 1, 25, org[2])
    # 4 heavy hex anchor bolts clearly visible at base corners
    for bx, by in [(4, 22), (18, 22), (4, 23), (18, 23)]:
        c.set(bx, by, steel[6])
        c.set(bx + 1, by, kuro[2])

    # === MASSIVE T-HORN HARBOR CAST-IRON BOLLARD (x=4..20, y=4..22) ===
    # Waisted cast-iron trunk with clearly exposed yellow flared iron foot (x=7..16, y=10..22)
    for y in range(10, 22):
        c.hline(7, 16, y, yel[2])
        c.set(7, y, org[0])
        c.set(8, y, yel[3])
        c.set(9, y, yel[4])
        c.set(10, y, yel[5])
        c.set(14, y, org[2])
        c.set(15, y, org[1])
        c.set(16, y, kuro[1])
    # Flared yellow cast-iron base collar bolting onto steel plate (y=20..22)
    c.rect(6, 20, 17, 21, yel[3])
    c.hline(7, 13, 20, yel[5])
    c.hline(6, 17, 22, org[1])

    # Projecting Left & Right Mooring Horns (ears preventing hawser slip!)
    # Left horn (x=3..7, y=7..10)
    c.rect(3, 8, 7, 9, yel[4])
    c.hline(4, 7, 7, yel[5])
    c.hline(3, 6, 10, org[0])
    # Right horn (x=16..20, y=7..10)
    c.rect(16, 8, 20, 9, yel[2])
    c.hline(16, 19, 7, yel[4])
    c.hline(17, 20, 10, kuro[1])

    # Broad 3/4 Elliptical Domed Bollard Head Cap (cx=11.5, cy=6.8, rx=6.5, ry=3.2 -> 6px deep ellipse!)
    c.ellipse(11.5, 7.0, 6.6, 3.3, org[1])
    c.ellipse(11.5, 6.5, 6.2, 2.9, yel[3])
    c.ellipse(11.0, 6.1, 4.8, 2.1, yel[4])
    c.ellipse(10.2, 5.6, 3.0, 1.3, yel[5])
    c.hline(9, 11, 5, P["cream"][6])  # crisp specular metal highlight

    # Authentic cast-iron scuff & rust wear patches on horn & foot
    for wx, wy in [(14, 7), (15, 8), (5, 9), (13, 20)]:
        c.set(wx, wy, kuro[2])
    for rx, ry in [(15, 7), (12, 8), (14, 21)]:
        c.set(rx, ry, P["rooftile"][2])

    # === THICK BRAIDED MARINE HAWSER ROPE WRAPS & DOCKSIDE COIL ===
    # Two fat braided rope turns cinched snugly under T-horns (y=11..13 and y=15..17), leaving y=18..21 iron base clear!
    for turn_y in (11, 15):
        c.rect(6, turn_y, 17, turn_y + 2, straw[3])
        c.set(5, turn_y + 1, straw[3])
        c.set(18, turn_y + 1, straw[1])
        c.hline(6, 17, turn_y + 3, org[0] if turn_y == 15 else wood[1])  # rope shadow on yellow iron
        for rx in range(6, 18):
            m = (rx + turn_y) % 3
            if m == 0:
                c.set(rx, turn_y, straw[5])
                c.set(rx, turn_y + 1, straw[4])
                c.set(rx, turn_y + 2, cedar[3])
            elif m == 1:
                c.set(rx, turn_y, straw[4])
                c.set(rx, turn_y + 1, cedar[4])
                c.set(rx, turn_y + 2, straw[1])
            else:
                c.set(rx, turn_y, wood[2])
                c.set(rx, turn_y + 1, straw[2])
                c.set(rx, turn_y + 2, wood[1])

    # Trailing hawser line dropping from lower wrap (17,17) into a heavy 3/4 coiled heap (x=15..29, y=19..28)
    c.line(16, 17, 22, 21, straw[4], 2)
    c.ellipse(22.5, 24.2, 6.8, 3.8, wood[1])
    c.ellipse(22.5, 23.7, 6.4, 3.4, straw[2])
    c.ellipse_ring(22.5, 23.6, 6.2, 3.2, straw[4], 0.65)
    c.ellipse_ring(22.5, 23.3, 3.9, 2.0, straw[5], 0.45)
    c.ellipse(22.5, 23.3, 1.6, 0.9, wood[1])
    for cx_p, cy_p in [(18, 22), (20, 21), (23, 21), (26, 22), (19, 25), (22, 26), (25, 25), (27, 24)]:
        c.set(cx_p, cy_p, wood[2])
        c.set(cx_p + 1, cy_p, straw[5])
    # Whipped rope bitter end sticking out front of coil
    c.hline(14, 17, 26, straw[4])
    c.set(14, 26, P["red"][3])
    c.hline(14, 17, 27, wood[1])

    return c.img


def gen_cargo_crate_wood() -> Image.Image:
    """5. mo2k-c18-cargo-crate-wood (3x2 = 48x32, Form-Class A)
    Heavy diagonally-braced pine export shipping crates stamped with fragile glass & up-arrow stencils beside steel banding straps."""
    c = Canvas(3, 2)
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    cream = P["cream"]
    straw = P["straw"]
    steel = P["steel"]
    kuro = P["kuro"]
    red = P["red"]

    # Ground contact shadow
    c.shadow_box(2, 26, 45, 30)

    # === LEFT LARGE PINE EXPORT CRATE (x=2..28, y=3..28, strict Class A box) ===
    c.rect(2, 3, 28, 26, wood[0])

    # 7px deep 3/4 planked pine top face (y=3..9)
    c.rect(3, 4, 27, 9, cedar[4])
    c.hline(3, 27, 3, wood[1])
    c.hline(3, 27, 4, cedar[5])
    # Horizontal top plank seams & subtle woodgrain
    for sy in (6, 8):
        c.hline(3, 27, sy, cedar[2])
    for gx, gy in [(6, 5), (7, 5), (15, 7), (16, 7), (23, 5)]:
        c.set(gx, gy, cedar[6])

    # Crisp 1px front rim (y=10) + 1px under-rim eave shadow (y=11)
    c.hline(3, 27, 10, cedar[6])
    c.hline(3, 27, 11, wood[1])

    # Front recessed horizontal slats (x=4..26, y=12..24)
    c.rect(4, 12, 26, 24, cedar[3])
    for py in (15, 18, 21):
        c.hline(4, 26, py, wood[2])
        c.hline(4, 26, py + 1, cedar[4])

    # Raised outer pine frame battens (2px border)
    c.rect(3, 12, 4, 25, cedar[4])
    c.rect(26, 12, 27, 25, cedar[3])
    c.hline(3, 27, 12, cedar[4])
    c.hline(3, 27, 24, cedar[4])
    c.hline(3, 27, 25, wood[2])

    # Bold diagonal cross-brace timber plank from bottom-left (5,23) to top-right (25,13)
    c.line(5, 23, 25, 13, cedar[5], 2)
    c.line(5, 24, 25, 14, wood[2], 1)

    # Dark steel corner brackets & nail studs
    for cx_b, cy_b in [(2, 3), (26, 3), (2, 9), (26, 9), (2, 24), (26, 24)]:
        c.rect(cx_b, cy_b, cx_b + 2, cy_b + 1, steel[2])
        c.set(cx_b + 1, cy_b, steel[5])

    # Taut vertical steel banding straps wrapping over top & down front (x=8 and x=22)
    for sx in (8, 22):
        c.vline(sx, 3, 26, kuro[2])
        c.set(sx, 10, steel[5])      # bright bend glint at front edge
        c.rect(sx, 17, sx, 18, steel[4])  # steel crimp seal

    # Crisp red Fragile Wineglass stencil (x=10..12, y=14..19)
    c.set(10, 14, red[3])
    c.set(12, 14, red[3])
    c.hline(10, 12, 15, red[3])
    c.hline(10, 12, 16, red[2])
    c.vline(11, 17, 18, red[2])
    c.hline(10, 12, 19, red[2])

    # Crisp twin Up-Arrows stencil (x=17..20, y=18..22)
    for ax in (17, 20):
        c.vline(ax, 18, 21, P["ink"][0])
        c.set(ax - 1, 19, P["ink"][0])
    c.hline(16, 20, 22, red[3])

    # Bottom heavy timber pallet skids & dark fork openings (y=26..28)
    c.rect(2, 26, 28, 28, kuro[0])
    for kx in (3, 13, 23):
        c.rect(kx, 26, kx + 4, 28, dw[4])
        c.hline(kx, kx + 4, 26, cedar[3])
        c.vline(kx + 4, 26, 28, dw[1])

    # === RIGHT MEDIUM SPRUCE EXPORT CRATE (x=29..45, y=9..29, stepped 1px forward) ===
    c.rect(29, 9, 45, 27, wood[1])

    # 6px deep 3/4 lighter spruce top face (y=9..14)
    c.rect(30, 10, 44, 14, cream[4])
    c.hline(30, 44, 9, straw[1])
    c.hline(30, 44, 10, cream[5])
    c.hline(30, 44, 12, straw[3])

    # Crisp 1px front rim (y=15) + 1px shadow (y=16)
    c.hline(30, 44, 15, cream[6])
    c.hline(30, 44, 16, straw[1])

    # Front framed spruce panel (x=30..44, y=17..26)
    c.rect(30, 17, 44, 26, cream[3])
    c.hline(31, 43, 20, straw[2])
    c.hline(31, 43, 23, straw[2])
    # Outer frame battens & reverse diagonal brace
    c.vline(30, 17, 26, cream[4])
    c.vline(44, 17, 26, straw[3])
    c.hline(30, 44, 26, straw[2])
    c.line(31, 18, 43, 25, cream[4], 1)

    # Steel strap band around medium crate (x=33, 41)
    for sx in (33, 41):
        c.vline(sx, 9, 27, kuro[2])
        c.set(sx, 15, steel[5])

    # Blue-and-white "EXPORT / BUSAN" waterproof manifest card (x=35..39, y=18..22)
    c.rect(35, 18, 39, 22, P["white"][6])
    c.hline(35, 39, 18, P["blue"][4])
    c.hline(36, 38, 20, P["navy"][2])
    c.hline(36, 37, 21, red[3])

    # Bottom skid feet (y=27..29)
    c.rect(29, 27, 45, 29, kuro[0])
    for kx in (30, 40):
        c.rect(kx, 27, kx + 4, 29, dw[4])
        c.hline(kx, kx + 4, 27, straw[3])

    return c.img


def gen_fishing_nets() -> Image.Image:
    """6. mo2k-c18-fishing-nets-b (3x2 = 48x32, Form-Class C)
    Authentic harbor pier vignette of piled emerald fishing nets, glossy orange floats, and blue iced seafood baskets."""
    c = Canvas(3, 2)
    teal = P["teal"]
    green = P["green"]
    org = P["orange"]
    straw = P["straw"]
    wood = P["wood"]
    blue = P["blue"]
    navy = P["navy"]
    steel = P["steel"]
    white = P["white"]
    glass = P["glass"]

    # Ground contact shadow across dock floor
    c.ellipse(17.0, 26.5, 15.0, 4.0, P["asphalt"][0])
    c.ellipse(37.0, 26.5, 9.5, 3.8, P["asphalt"][0])

    # === LEFT/CENTER MOUNDED EMERALD FISHING NETS (x=2..30, y=9..28) ===
    # Sculpt 3 overlapping organic folded net mounds with genuine diamond knot-mesh texture!
    mounds = [
        (14.5, 17.5, 10.5, 7.5, 1),  # back-center high pile
        (9.5, 22.0, 8.0, 6.0, 0),    # front-left fold
        (21.5, 22.5, 8.5, 5.8, 0),   # front-right fold spilling near crates
    ]
    for cx, cy, rx, ry, lift in mounds:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Slight organic wave distortion
                wobble = 0.08 * ((x * 3 + y * 5) % 3 - 1)
                d2 = nx * nx + ny * ny + wobble
                if d2 <= 1.0:
                    # Directional 3/4 top-left lighting + diamond mesh weave
                    light = -0.55 * nx - 0.65 * ny + 0.15 * lift
                    mesh = (x + y) % 2 == 0
                    knot = (x % 3 == 0) and (y % 2 == 0)
                    if d2 > 0.84:
                        col = teal[0] if ny > 0 else teal[1]
                    elif knot and light > -0.1:
                        col = teal[5] if light > 0.35 else teal[4]
                    elif mesh:
                        if light > 0.3:
                            col = teal[4]
                        elif light > -0.1:
                            col = teal[3]
                        else:
                            col = teal[1]
                    else:
                        # Open dark mesh hole / deeper fold layer
                        col = green[1] if light > 0.1 else teal[0]
                    c.set(x, y, col)

    # Fold crease shadows separating the net layers + dark lead sinker weights at bottom hem
    c.line(6, 19, 16, 21, teal[0])
    c.line(15, 18, 25, 22, teal[0])
    for lx, ly in [(5, 26), (9, 27), (14, 27), (19, 27), (24, 27)]:
        c.rect(lx, ly, lx + 1, ly, steel[3])
        c.set(lx, ly + 1, P["kuro"][1])

    # Tan braided headline bolch rope snaking across the net pile
    rope_pts = [(4, 19), (8, 15), (13, 11), (19, 13), (23, 18), (26, 24)]
    for i in range(len(rope_pts) - 1):
        x0, y0 = rope_pts[i]
        x1, y1 = rope_pts[i + 1]
        c.line(x0, y0 + 1, x1, y1 + 1, wood[1])
        c.line(x0, y0, x1, y1, straw[4])
    for rx in range(5, 26, 2):
        for ry in range(10, 25):
            if c.get(rx, ry) == straw[4]:
                c.set(rx, ry, straw[5])

    # 5 Glossy Bright-Orange Harbor Buoys/Floats attached along the headline!
    floats = [(7, 15, 2.3), (13, 11, 2.5), (20, 13, 2.3), (11, 21, 2.2), (22, 21, 2.4)]
    for fx, fy, fr in floats:
        c.ellipse(fx + 0.3, fy + 0.5, fr, fr, P["red"][0])
        c.ellipse(fx, fy, fr, fr, org[2])
        c.ellipse(fx - 0.4, fy - 0.4, fr * 0.72, fr * 0.72, org[4])
        c.set(int(fx - 1), int(fy - 1), P["cream"][6])  # glossy specular highlight dot!
        c.set(int(fx + fr), int(fy), P["kuro"][1])      # dark rope grommet lug

    # === RIGHT STACKED ROYAL-BLUE ICED SEAFOOD BASKETS (x=28..45, y=6..28) ===
    # Lower blue plastic fishery crate (x=28..44, y=17..27)
    c.rect(28, 17, 44, 27, navy[0])
    c.rect(29, 18, 43, 26, blue[2])
    for vx in range(30, 43, 2):
        c.vline(vx, 19, 25, blue[3])
        c.set(vx + 1, 21, navy[0])  # drainage vent slots
        c.set(vx + 1, 24, navy[0])
    c.hline(28, 44, 18, blue[1])    # shadow cast by upper crate
    # Yellow side carry handles on lower crate
    c.rect(28, 20, 28, 22, P["yellow"][4])
    c.rect(44, 20, 44, 22, P["yellow"][3])

    # Upper blue plastic fishery crate (x=29..45, y=6..18, 7px 3/4 open top brimming with ice & fish!)
    c.rect(29, 6, 45, 18, navy[0])
    # 7px 3/4 rectangular open crate collar (y=6..12)
    c.rect(29, 6, 45, 12, blue[4])
    c.hline(29, 45, 6, blue[5])
    c.hline(29, 45, 12, blue[5])
    c.rect(31, 7, 43, 11, blue[1])  # inner crate rim wall

    # Crushed glistening white/cyan ice bed inside open top (x=31..43, y=7..11)
    for iy in range(7, 12):
        for ix in range(31, 44):
            col = [white[6], P["coolwhite"][5], glass[6], P["coolwhite"][4]][(ix * 3 + iy * 5) % 4]
            c.set(ix, iy, col)
    # Mound of ice crystals peeking 1px above back/center
    for ix in (33, 34, 37, 38, 41):
        c.set(ix, 6, white[6])

    # Gleaming silver-blue fresh harbor fish (mackerel) nestled on the crushed ice!
    # Fish 1 (angled top-left to center-right)
    c.line(32, 8, 37, 9, P["tile"][2])      # dark blue-back mackerel dorsal
    c.line(32, 9, 37, 10, steel[6])         # bright silver belly
    c.set(31, 7, steel[4])                  # forked tail fin
    c.set(31, 9, steel[4])
    c.set(37, 9, P["kuro"][1])              # fish eye
    # Fish 2 (right side)
    c.line(38, 8, 42, 10, P["tile"][3])
    c.line(38, 9, 41, 11, steel[5])
    c.set(43, 10, steel[4])                 # forked tail peeking over right rim!
    c.set(43, 11, steel[3])

    # Upper crate front molded ribs & white waterproof tally tag (y=13..18)
    c.rect(30, 13, 44, 17, blue[3])
    c.hline(30, 44, 13, navy[1])
    for vx in range(31, 44, 2):
        c.vline(vx, 14, 17, blue[4])
    # Yellow carry handles & white fishery tag
    c.rect(29, 14, 29, 15, P["yellow"][4])
    c.rect(45, 14, 45, 15, P["yellow"][3])
    c.rect(35, 14, 38, 16, white[6])
    c.set(36, 15, P["red"][3])

    return c.img


def gen_port_gate_check() -> Image.Image:
    """7. mo2k-c18-port-gate-check (3x3 = 48x48, Form-Class A)
    Harbor terminal white-and-navy security checkpoint guard cabin with striped cargo barrier arm and glowing 'PORT GATE' sign."""
    c = Canvas(3, 3)
    white = P["white"]
    cw = P["coolwhite"]
    navy = P["navy"]
    blue = P["blue"]
    glass = P["glass"]
    steel = P["steel"]
    kuro = P["kuro"]
    yel = P["yellow"]
    red = P["red"]

    # Ground contact shadow under cabin & barrier gate
    c.shadow_box(2, 41, 29, 45)
    c.shadow_box(29, 41, 36, 45)
    c.hline(35, 45, 44, P["asphalt"][1])  # subtle boom-arm ground shadow line!

    # === LEFT HARBOR SECURITY GUARD CABIN (x=2..28, y=4..43, strict Class A booth) ===
    # 8px deep 3/4 flat roof overhang (x=2..28, y=4..11)
    c.rect(2, 4, 28, 11, navy[0])
    c.rect(3, 5, 27, 10, cw[3])
    c.hline(3, 27, 5, cw[4])
    c.vline(15, 5, 10, cw[2])   # roof slab seam
    c.hline(2, 28, 11, cw[5])   # crisp 1px bright roof overhang edge!

    # Rooftop HVAC condenser mini-box on upper-left (x=5..12, y=2..8)
    c.rect(5, 2, 12, 8, steel[1])
    c.rect(6, 3, 11, 5, cw[5])  # 3px 3/4 top
    c.rect(6, 6, 11, 7, cw[3])  # front grille
    c.rect(7, 4, 9, 4, kuro[2]) # top vent

    # Rooftop flashing amber/red security beacon on upper-right (x=22..25, y=2..6)
    c.rect(22, 5, 25, 6, steel[3])
    c.rect(22, 3, 25, 4, P["orange"][4])
    c.hline(23, 24, 2, yel[5])
    c.set(23, 3, white[6])

    # === GLOWING 'PORT' / 'PORT GATE' FASCIA SIGNBOARD (x=2..28, y=12..18) ===
    c.rect(2, 12, 28, 18, navy[0])
    c.rect(3, 13, 27, 17, navy[1])
    c.hline(3, 27, 12, blue[3])
    # Crisp glowing yellow-white "PORT" pixel letters (x=4..19, y=13..17)
    c.text3x5(4, 13, "PORT", yel[5])
    # Glowing emerald green entry lane arrow indicator on right of fascia (x=22..26, y=13..17)
    c.rect(21, 13, 26, 17, kuro[0])
    c.vline(23, 14, 16, P["green"][5])
    c.vline(24, 14, 16, P["green"][5])
    c.set(22, 15, P["green"][4])
    c.set(25, 15, P["green"][4])
    c.set(23, 16, P["green"][5])

    # === CABIN GLAZED WATCH WINDOWS & WHITE STEEL MULLIONS (x=3..27, y=19..31) ===
    c.rect(3, 19, 27, 40, kuro[1])
    # White insulated corner walls & center mullion
    c.rect(3, 19, 4, 31, white[5])
    c.vline(3, 19, 31, white[6])
    c.vline(15, 19, 31, cw[4])
    c.rect(26, 19, 27, 31, cw[3])

    # Panoramic tinted harbor security windows (left pane x=5..14, right pane x=16..25, y=19..30)
    for wx0, wx1 in [(5, 14), (16, 25)]:
        c.rect(wx0, 19, wx1, 30, glass[1])
        c.hline(wx0, wx1, 19, glass[0])  # upper eave tint shadow
        # Crisp diagonal sky reflection streaks
        c.line(wx0 + 1, 28, wx0 + 7, 20, glass[4])
        c.line(wx0 + 2, 29, wx0 + 8, 21, glass[6])
        c.line(wx0 + 5, 29, wx0 + 8, 25, glass[3])

    # Interior guard station details visible through glass!
    # Left window: glowing cyan security camera monitor + guard cap silhouette
    c.rect(7, 25, 11, 28, kuro[2])
    c.rect(8, 26, 10, 27, glass[5])
    c.hline(8, 12, 29, steel[3])
    # Right window: warm desk lamp & manifest clipboard at sliding pass-through window
    c.rect(19, 26, 21, 28, yel[4])
    c.set(20, 25, yel[5])
    c.rect(22, 28, 24, 29, white[5])

    # Stainless steel exterior pass-through counter ledge (x=3..27, y=31)
    c.hline(3, 27, 31, steel[5])
    c.hline(3, 27, 32, cw[1])

    # === CABIN LOWER NAVY WAINSCOT & HAZARD CONCRETE PLINTH (x=3..27, y=33..43) ===
    c.rect(3, 33, 27, 40, navy[2])
    c.vline(3, 33, 40, navy[3])
    c.vline(27, 33, 40, navy[0])
    for rx in range(5, 26, 3):
        c.vline(rx, 33, 40, navy[1])
    # Harbor Authority gold/white anchor shield crest on center wainscot (x=12..18, y=34..39)
    c.rect(12, 34, 18, 38, blue[4])
    c.hline(13, 17, 39, blue[4])
    c.vline(15, 35, 38, yel[5])
    c.hline(14, 16, 36, white[6])
    c.hline(13, 17, 38, yel[4])

    # Concrete & yellow-black hazard bumper curb (x=2..28, y=41..43)
    c.rect(2, 41, 28, 43, P["concrete"][2])
    c.hline(2, 28, 41, P["concrete"][4])
    for hx in range(3, 27):
        c.set(hx, 42, yel[4] if (hx // 2) % 2 == 0 else kuro[1])
    c.hline(2, 28, 43, kuro[0])

    # === RIGHT AUTOMATED BARRIER GATE PEDESTAL & STRIPED BOOM ARM (x=29..46, y=25..43) ===
    # Concrete mounting pad
    c.rect(29, 41, 36, 43, P["concrete"][3])
    c.hline(29, 36, 43, kuro[0])

    # Safety-yellow motorized barrier pedestal (x=30..35, y=25..40 — 4px 3/4 top cap y=25..28)
    c.rect(30, 25, 35, 40, kuro[1])
    c.rect(30, 25, 35, 28, yel[4])
    c.hline(30, 35, 25, yel[5])
    c.hline(30, 35, 28, yel[5])
    c.rect(30, 29, 35, 40, yel[3])
    c.vline(30, 29, 40, yel[4])
    c.vline(35, 29, 40, P["orange"][1])
    # Recessed dark service door + Red/Green lane traffic LEDs
    c.rect(31, 34, 34, 39, kuro[2])
    c.set(31, 26, red[4])
    c.set(34, 26, P["green"][4])

    # Dark cast-iron boom pivot hub (x=31..34, y=29..32)
    c.rect(31, 29, 34, 32, kuro[1])
    c.set(32, 30, steel[5])

    # Horizontal Red-and-White Warning Striped Cargo Boom Arm (x=34..46, y=29..31)
    for bx in range(34, 47):
        is_red = ((bx - 34) // 3) % 2 == 0
        c.set(bx, 29, red[4] if is_red else white[6])
        c.set(bx, 30, red[3] if is_red else white[5])
        c.set(bx, 31, P["maple"][1] if is_red else cw[2])
    c.vline(46, 29, 31, kuro[1])  # rubber end cap

    # Hanging red circular "STOP" disc sign under the barrier arm (x=39..43, y=32..37)
    c.set(40, 32, steel[3])
    c.set(42, 32, steel[3])
    c.ellipse(41.0, 35.0, 2.4, 2.4, red[3])
    c.hline(40, 42, 35, white[6])  # crisp white "STOP / DO NOT ENTER" bar!

    return c.img


def gen_anchor_chain() -> Image.Image:
    """8. mo2k-c18-anchor-chain-dk (2x2 = 32x32, Form-Class C)
    Monumental dark-iron ship's anchor resting on timber dunnage beside a coiled heap of heavy rust-patinated maritime chain links."""
    c = Canvas(2, 2)
    kuro = P["kuro"]
    steel = P["steel"]
    brick = P["brick"]
    rt = P["rooftile"]
    wood = P["wood"]
    cedar = P["cedar"]

    # Ground contact shadow under timber dunnage & chain heap
    c.ellipse(15.5, 26.2, 13.5, 4.2, P["asphalt"][0])

    # === HEAVY TIMBER DUNNAGE SLEEPERS CRADLING THE ANCHOR ===
    # Back timber beam (x=3..20, y=14..17 — 2px 3/4 top + 2px front)
    c.rect(3, 14, 20, 15, cedar[4])
    c.hline(3, 20, 14, cedar[5])
    c.rect(3, 16, 20, 17, wood[2])
    c.rect(3, 14, 4, 17, cedar[3])   # square sawed end-grain
    c.vline(18, 14, 17, kuro[1])     # iron tie band

    # Front heavy timber beam (x=2..21, y=23..28 — 3px 3/4 top + 3px front)
    c.rect(2, 23, 21, 25, cedar[4])
    c.hline(2, 21, 23, cedar[5])
    c.rect(2, 26, 21, 27, wood[2])
    c.hline(2, 21, 28, wood[0])
    c.rect(2, 23, 3, 27, cedar[3])
    c.set(2, 25, wood[2])
    c.vline(6, 23, 27, kuro[1])
    c.vline(18, 23, 27, kuro[1])

    # === MONUMENTAL DARK-IRON ADMIRALTY/HALL SHIP'S ANCHOR (x=3..21, y=3..26) ===
    # Cast shadow of anchor onto the timber beams
    c.rect(9, 15, 14, 17, wood[1])
    c.rect(6, 24, 18, 26, wood[1])

    # Top forged iron shackle ring (cx=11.0, cy=5.0, r=2.8)
    c.ellipse_ring(11.0, 5.0, 2.8, 2.6, kuro[1], 0.36)
    c.set(9, 3, steel[5])
    c.set(10, 3, steel[5])
    c.set(11, 3, steel[4])
    c.set(8, 4, kuro[4])

    # Heavy forged iron cross-stock bar with ball tips (x=6..16, y=8..9)
    c.hline(6, 16, 8, steel[4])
    c.hline(6, 16, 9, kuro[1])
    c.rect(5, 8, 6, 9, steel[5])    # left ball tip
    c.rect(16, 8, 17, 9, kuro[2])   # right ball tip

    # Thick square-forged central iron shank inclining slightly from (11,8) down to crown (12,23)
    for y in range(8, 24):
        sx = 11 + (y - 8) // 8
        c.set(sx - 1, y, steel[4] if y < 19 else steel[3])  # cold-iron left highlight ridge
        c.set(sx, y, kuro[3])
        c.set(sx + 1, y, kuro[1])
        c.set(sx + 2, y, kuro[0])

    # Iconic Symmetrical Curved Twin Anchor Arms & Pointed Triangular Fluke Bills!
    # Curved crescent crown & arms sweeping from left fluke (4,17) through crown (12,24) to right fluke (20,17)
    # Left arm & broad pointed fluke bill (x=3..9, y=15..23)
    c.line(12, 23, 5, 19, kuro[2], 3)
    c.line(11, 22, 5, 18, steel[4], 1)
    c.line(12, 24, 5, 20, kuro[0], 1)
    # Left triangular fluke barb
    c.rect(4, 16, 7, 19, kuro[3])
    c.set(4, 15, steel[6])           # sharp upturned left fluke point!
    c.set(5, 15, steel[4])
    c.set(3, 17, steel[4])
    c.set(8, 17, kuro[4])

    # Right arm & broad pointed fluke bill (x=15..21, y=15..23)
    c.line(12, 23, 19, 19, kuro[2], 3)
    c.line(13, 22, 19, 18, steel[3], 1)
    c.line(13, 24, 19, 20, kuro[0], 1)
    # Right triangular fluke barb
    c.rect(17, 16, 20, 19, kuro[2])
    c.set(20, 15, steel[5])          # sharp upturned right fluke point!
    c.set(19, 15, steel[4])
    c.set(16, 17, steel[3])

    # Heavy pivoted crown block & bottom point at (10..15, 21..25)
    c.rect(10, 21, 15, 24, kuro[2])
    c.hline(10, 14, 21, steel[4])
    c.hline(11, 14, 25, kuro[0])
    c.set(12, 22, steel[5])          # central forged crown rivet

    # Authentic oxidized marine rust patina flecks on dark iron anchor
    for rx, ry in [(12, 13), (12, 14), (6, 19), (11, 23), (18, 18)]:
        c.set(rx, ry, brick[2])

    # === COILED HEAP OF HEAVY RUST-PATINATED MARITIME STUD-LINK CHAIN (x=13..30, y=5..28) ===
    def draw_chain_link(lx: int, ly: int, bright: bool = True):
        """3x4 interlocking oval iron/rust link with dark aperture."""
        c.rect(lx, ly, lx + 2, ly + 3, kuro[1])
        c.set(lx, ly, rt[3] if bright else brick[3])
        c.set(lx + 1, ly, steel[4] if bright else rt[2])
        c.set(lx, ly + 1, brick[3])
        c.set(lx + 1, ly + 1, kuro[0])  # dark hollow link eye
        c.set(lx + 1, ly + 2, kuro[0])
        c.set(lx + 2, ly + 2, brick[2])
        c.set(lx + 1, ly + 3, kuro[0])

    # Trailing links from top shackle down into dockside heap
    chain_trail = [(14, 5), (17, 7), (20, 10), (22, 13)]
    for i, (lx, ly) in enumerate(chain_trail):
        draw_chain_link(lx, ly, i % 2 == 0)

    # Dense piled heap of heavy rusted chain links on right side of pier (x=20..29, y=16..28)
    heap_links = [
        (22, 16, False), (25, 17, True), (20, 19, True),
        (23, 19, True), (26, 20, False), (21, 22, False),
        (24, 22, True), (27, 23, True),
        (20, 25, True), (23, 25, False), (26, 25, True),
    ]
    for lx, ly, br in heap_links:
        draw_chain_link(lx, ly, br)

    return c.img


def gen_dock_crane_base() -> Image.Image:
    """9. mo2k-c18-dock-crane-base (3x4 = 48x64, Form-Class C)
    Bright-yellow pedestal harbor pier slewing jib crane with taut steel hoist cable, yellow-striped hook block, and counterweights."""
    c = Canvas(3, 4)
    yel = P["yellow"]
    org = P["orange"]
    steel = P["steel"]
    kuro = P["kuro"]
    conc = P["concrete"]
    glass = P["glass"]
    red = P["red"]

    # Ground contact shadow under concrete pier foundation + drop shadow directly under suspended hook!
    c.ellipse(15.5, 58.0, 12.5, 4.0, P["asphalt"][0])
    c.ellipse(41.0, 58.5, 3.5, 1.8, P["asphalt"][0])  # 3D ground projection under suspended cargo hook!

    # === PIER CONCRETE FOUNDATION & HAZARD-STRIPED STEEL MOUNTING COLLAR (x=4..25, y=47..60) ===
    # Concrete plinth (3px 3/4 top apron y=53..55 + vertical curb y=56..59)
    c.rect(4, 53, 25, 59, conc[1])
    c.rect(5, 53, 24, 55, conc[4])
    c.hline(5, 24, 53, conc[5])
    c.rect(5, 56, 24, 58, conc[2])
    c.hline(4, 25, 59, kuro[0])

    # Bolted hazard-striped octagonal steel flange (x=7..22, y=47..54)
    c.rect(7, 48, 22, 54, kuro[1])
    c.rect(8, 47, 21, 49, steel[3])  # 3px 3/4 flange top
    for hx in range(8, 22):
        is_yel = ((hx - 8) // 2) % 2 == 0
        col = yel[4] if is_yel else kuro[1]
        c.vline(hx, 50, 53, col)
    # 5 heavy silver anchor bolts
    for bx in (8, 11, 15, 18, 21):
        c.set(bx, 48, steel[6])
        c.set(bx, 54, steel[4])

    # === CYLINDRICAL YELLOW SLEWING PEDESTAL COLUMN & LADDER (x=9..20, y=33..48) ===
    for y in range(33, 49):
        c.set(9, y, org[1])
        c.set(10, y, yel[2])
        c.set(11, y, yel[4])
        c.set(12, y, yel[5])
        c.set(13, y, yel[5])
        c.set(14, y, yel[4])
        c.set(15, y, yel[3])
        c.set(16, y, yel[3])
        c.set(17, y, yel[2])
        c.set(18, y, org[2])
        c.set(19, y, org[1])
        c.set(20, y, kuro[1])

    # Heavy greased toothed slewing bearing ring at y=34..36
    c.rect(8, 34, 21, 36, kuro[1])
    for gx in range(9, 21, 2):
        c.set(gx, 35, steel[4])
    c.hline(8, 21, 33, steel[3])

    # Side galvanized steel access ladder (x=21..23, y=36..52)
    c.vline(21, 36, 52, steel[3])
    c.vline(23, 36, 52, steel[4])
    for ry in range(37, 52, 3):
        c.hline(21, 23, ry, steel[5])

    # Electrical junction box on lower pedestal
    c.rect(12, 42, 16, 46, steel[3])
    c.rect(13, 43, 15, 45, steel[4])
    c.set(14, 44, red[4])

    # === UPPER SLEWING MACHINERY HOUSE, COUNTERWEIGHTS & OPERATOR CAB (x=3..24, y=18..33) ===
    # Rear dark cast-iron stacked counterweight ballast slabs (x=3..9, y=21..32, 4px 3/4 top y=21..24)
    c.rect(3, 21, 9, 32, kuro[0])
    c.rect(4, 21, 9, 24, kuro[4])
    c.hline(4, 9, 21, steel[4])
    c.rect(4, 25, 9, 31, kuro[2])
    c.hline(4, 9, 27, kuro[0])  # ballast slab seam
    c.hline(4, 9, 29, kuro[0])
    # Yellow-black hazard bumper band on counterweight tail
    for hx in range(3, 10):
        c.set(hx, 31, yel[4] if hx % 2 == 0 else kuro[1])

    # Central yellow winch housing & glazed operator cab (x=9..23, y=19..33)
    c.rect(9, 19, 23, 33, kuro[1])
    # 4px 3/4 top roof of machinery house (y=19..22)
    c.rect(10, 19, 22, 22, yel[4])
    c.hline(10, 22, 19, yel[5])
    c.hline(10, 22, 22, yel[5])
    # Red aviation/harbor warning beacon on cab roof (x=11..13, y=16..18)
    c.rect(11, 17, 13, 18, red[3])
    c.set(12, 16, red[5])

    # Winch housing side (x=10..15, y=23..32) with visible steel hoist drum!
    c.rect(10, 23, 15, 32, yel[3])
    c.rect(11, 25, 14, 29, kuro[1])
    for wy in range(25, 30):
        c.hline(12, 13, wy, steel[4] if wy % 2 == 0 else steel[2])

    # Glazed operator cabin front/right window (x=16..22, y=23..30)
    c.rect(16, 23, 22, 30, glass[1])
    c.line(17, 29, 21, 24, glass[5])
    c.line(18, 29, 22, 25, glass[6])
    c.vline(19, 27, 29, yel[4])  # control joystick silhouette inside
    c.rect(16, 31, 22, 32, yel[3])

    # A-frame steel gantry mast rising behind pivot (x=11..14, y=12..19)
    c.line(11, 19, 13, 12, yel[4], 2)
    c.set(13, 12, steel[5])

    # === HYDRAULIC LUFFING CYLINDER & ANGLED TRUSS SLEWING JIB BOOM (x=15..45, y=3..28) ===
    # Hydraulic luffing ram pushing boom from lower pivot (19,28) up to (29,16)
    c.line(19, 28, 24, 22, kuro[2], 3)    # dark hydraulic cylinder barrel
    c.line(19, 27, 24, 21, steel[3], 1)
    c.line(24, 21, 29, 15, steel[6], 2)   # gleaming chrome piston rod!

    # Steel tension backstay cable from A-frame peak (13,12) to boom head (40,4)
    c.line(14, 12, 40, 4, steel[3], 1)

    # Main inclined bright-yellow lattice/box jib boom from pivot (16,22) up to boom head (43,4)
    # Upper chord & lower chord separated by open diagonal steel truss web!
    c.line(16, 20, 41, 4, yel[5], 2)      # bright top chord
    c.line(16, 19, 41, 3, org[1], 1)      # top outline
    c.line(18, 24, 43, 8, yel[3], 2)      # lower compression chord
    c.line(18, 25, 43, 9, kuro[1], 1)     # underside outline

    # Zig-zag internal truss struts connecting upper & lower chords (with genuine open sky windows!)
    truss_nodes_top = [(19, 18), (24, 15), (29, 12), (34, 9), (39, 6)]
    truss_nodes_bot = [(21, 22), (26, 19), (31, 16), (36, 13), (41, 9)]
    for i in range(len(truss_nodes_top)):
        tx, ty = truss_nodes_top[i]
        bx, by = truss_nodes_bot[i]
        c.line(tx, ty, bx, by, yel[2], 1)
        if i + 1 < len(truss_nodes_top):
            ntx, nty = truss_nodes_top[i + 1]
            c.line(bx, by, ntx, nty, org[2], 1)

    # Boom root pivot pin at (17,21)
    c.rect(16, 20, 18, 22, steel[5])
    c.set(17, 21, kuro[1])

    # High-visibility Crimson Boom Head & Twin Cable Pulley Sheaves (x=40..45, y=3..9)
    c.rect(40, 3, 45, 8, red[3])
    c.hline(40, 44, 3, red[5])
    c.ellipse(42.5, 6.5, 2.2, 2.2, kuro[1])  # grooved cable sheave wheel
    c.set(42, 6, steel[6])                   # pulley axle pin

    # === TAUT STEEL HOIST WIRE CABLES, HAZARD HOOK BLOCK & FORGED CARGO HOOK (x=38..44, y=9..49) ===
    # Twin vertical taut steel wire cables
    for y in range(9, 36):
        col_l = steel[4] if y % 2 == 0 else steel[2]
        col_r = steel[2] if y % 2 == 0 else steel[4]
        c.set(40, y, col_l)
        c.set(42, y, col_r)

    # Heavy yellow-and-black hazard-striped pulley snatch block (x=38..44, y=35..42)
    c.rect(38, 35, 44, 42, kuro[1])
    c.hline(39, 43, 35, steel[5])  # 2px 3/4 top cap of block
    c.hline(39, 43, 36, yel[5])
    for by in range(37, 42):
        for bx in range(39, 44):
            is_yel = ((bx + by) // 2) % 2 == 0
            c.set(bx, by, yel[4] if is_yel else kuro[1])
    c.set(41, 39, steel[6])        # center sheave axle bolt

    # Swivel shackle & forged dark-steel cargo J-hook (x=39..43, y=43..49)
    c.rect(40, 43, 42, 44, steel[4])
    c.vline(41, 45, 47, kuro[2])
    c.vline(42, 45, 48, kuro[1])
    c.hline(39, 42, 48, kuro[2])
    c.hline(39, 41, 49, kuro[0])
    c.set(39, 47, steel[5])        # upturned hook point glint!
    c.set(40, 46, steel[3])        # spring safety latch across hook throat!
    c.set(41, 46, steel[5])

    return c.img


def gen_dock_buoy_bell() -> Image.Image:
    """10. mo2k-c18-dock-buoy-bell (2x3 = 32x48, Form-Class C)
    Tall crimson maritime navigation channel lattice buoy sitting on the dockyard for maintenance with solar beacon lantern on top."""
    c = Canvas(2, 3)
    red = P["red"]
    maple = P["maple"]
    steel = P["steel"]
    kuro = P["kuro"]
    yel = P["yellow"]
    org = P["orange"]
    blue = P["blue"]
    navy = P["navy"]
    wood = P["wood"]
    cedar = P["cedar"]
    white = P["white"]

    # Ground contact shadow under dry-dock maintenance cradle
    c.ellipse(16.0, 43.0, 13.0, 3.8, P["asphalt"][0])

    # === DOCKYARD TIMBER MAINTENANCE CRADLE CHOCKS (x=3..28, y=38..45) ===
    # Heavy creosote timber cross-cradle beams holding buoy upright on pier
    c.rect(3, 40, 28, 44, wood[0])
    c.rect(4, 39, 27, 41, cedar[4])  # 3px 3/4 timber top plane
    c.hline(4, 27, 39, cedar[5])
    c.rect(4, 42, 27, 43, wood[2])
    # Angled wooden V-chock wedges on left & right cradling the hull
    c.rect(4, 37, 8, 40, wood[3])
    c.hline(4, 8, 37, cedar[5])
    c.rect(23, 37, 27, 40, wood[2])
    c.hline(23, 27, 37, cedar[4])
    # Steel tie-down brackets & short mooring chain tail on right chock
    c.vline(8, 38, 43, steel[3])
    c.vline(23, 38, 43, steel[2])
    for cx_l, cy_l in [(25, 42), (27, 43), (28, 44)]:
        c.rect(cx_l, cy_l, cx_l + 1, cy_l + 1, kuro[2])
        c.set(cx_l, cy_l, P["brick"][3])

    # === CYLINDRICAL CRIMSON BUOY FLOAT HULL (x=5..26, y=25..41) ===
    # Lower anti-fouling dark hull with dry-dock marine moss & barnacle waterline patina (y=37..41)
    c.ellipse(15.5, 39.2, 8.8, 2.8, maple[0])
    c.rect(7, 36, 24, 39, maple[1])
    for mx, my in [(9, 38), (10, 39), (14, 40), (15, 39), (19, 39), (21, 38)]:
        c.set(mx, my, P["moss"][2])
    for bx, by in [(12, 39), (17, 40), (20, 39)]:
        c.set(bx, by, P["stone"][5])  # pale barnacle flecks!

    # Main crimson steel float drum (x=5..26, y=27..36)
    for y in range(27, 37):
        for x in range(5, 27):
            if x in (5, 6):
                col = maple[1]
            elif x in (7, 8, 9):
                col = red[4]
            elif x in (10, 11):
                col = red[5]
            elif x in (12, 13, 14, 15, 16, 17):
                col = red[3]
            elif x in (18, 19, 20, 21):
                col = red[2]
            elif x in (22, 23, 24):
                col = red[1]
            else:
                col = maple[0]
            c.set(x, y, col)

    # Heavy black rubber marine fender bumper ring around mid-hull (x=4..27, y=34..36)
    c.rect(4, 34, 27, 36, kuro[1])
    c.hline(5, 26, 34, steel[2])
    c.hline(7, 13, 35, kuro[3])
    c.hline(5, 26, 36, kuro[0])

    # Clear 5px 3/4 Elliptical Upper Deck Shoulder of Float Drum (cx=15.5, cy=27.0, rx=10.5, ry=2.8)
    c.ellipse(15.5, 27.2, 10.5, 2.8, maple[1])
    c.ellipse(15.5, 26.8, 10.0, 2.4, red[3])
    c.ellipse(14.5, 26.4, 7.5, 1.7, red[4])
    c.hline(9, 16, 25, red[5])
    # Steel deck bolt studs & heavy lifting pad-eye loops at left/right shoulders
    for bx in (8, 12, 16, 20, 23):
        c.set(bx, 27, steel[4])
    c.rect(6, 24, 7, 26, steel[4])
    c.rect(24, 24, 25, 26, steel[3])

    # Crisp white channel buoy ID stencil "B-4" on crimson drum above rubber fender (y=29..33)
    c.text3x5(10, 29, "B-4", white[6])

    # === TAPERED 4-LEG CRIMSON LATTICE SKELETON TOWER & BRASS FOG BELL (x=8..23, y=10..26) ===
    # Back lattice legs & cross-braces rendered darker first for true 3/4 depth!
    c.line(11, 25, 12, 11, maple[1], 1)
    c.line(20, 25, 19, 11, maple[0], 1)
    c.line(11, 23, 19, 16, maple[1], 1)
    c.line(20, 23, 12, 16, maple[0], 1)

    # Suspended Gleaming Brass/Bronze Maritime Fog Bell inside the central cage (x=13..18, y=18..23)!
    c.set(15, 17, steel[4])            # bell hanger shackle
    c.set(16, 17, steel[2])
    c.rect(14, 18, 17, 20, yel[3])     # upper bell crown
    c.rect(13, 21, 18, 22, yel[4])     # flared lower bell skirt
    c.vline(14, 18, 22, yel[5])        # bright brass left highlight
    c.set(14, 20, P["cream"][6])       # specular bronze gleam
    c.vline(17, 18, 22, org[2])        # warm bronze right shade
    c.hline(12, 19, 22, yel[4])        # flared bell lip
    c.hline(13, 18, 23, org[1])
    c.set(15, 23, kuro[1])             # dark iron clapper ball peeking below!

    # Front tapered crimson angle-iron lattice legs & horizontal/diagonal gussets
    c.line(8, 26, 10, 10, red[4], 2)   # front-left lit leg
    c.line(8, 26, 10, 10, red[5], 1)
    c.line(22, 26, 20, 10, red[2], 2)  # front-right shaded leg
    c.line(23, 26, 21, 10, maple[1], 1)

    # Horizontal gusset rings & open X-braces (carefully leaving brass bell visible in center!)
    c.hline(9, 22, 16, red[3])
    c.hline(9, 22, 17, maple[1])
    # Upper bay X-brace (y=11..16)
    c.line(10, 11, 20, 16, red[3], 1)
    c.line(20, 11, 10, 16, red[2], 1)
    # Lower bay corner knee braces (framing the brass bell!)
    c.line(9, 25, 12, 22, red[4], 1)
    c.line(22, 25, 19, 22, red[2], 1)

    # === UPPER LANTERN GALLERY, SOLAR PANELS & GLOWING LED BEACON (x=7..24, y=1..12) ===
    # Angled crystalline blue photovoltaic solar wings flanking the gallery (y=10..13)
    # Left solar wing (x=7..11, y=10..13)
    c.rect(7, 10, 11, 13, navy[0])
    c.rect(8, 10, 10, 12, blue[4])
    c.set(8, 10, P["glass"][5])
    c.set(9, 11, blue[5])
    # Right solar wing (x=20..24, y=10..13)
    c.rect(20, 10, 24, 13, navy[0])
    c.rect(21, 10, 23, 12, blue[3])
    c.set(21, 10, blue[5])

    # 3/4 Elliptical crimson steel service gallery ring & battery box (x=9..22, y=8..11)
    c.rect(13, 10, 18, 12, steel[3])   # marine battery housing
    c.ellipse_ring(15.5, 9.2, 6.5, 1.8, red[3], 0.55)
    c.hline(10, 18, 8, red[5])

    # Marine LED Fresnel Beacon Lantern at peak (x=13..18, y=2..8)
    c.rect(13, 7, 18, 8, steel[4])     # stainless lantern base
    c.rect(13, 3, 18, 6, red[3])       # crimson Fresnel lens cylinder
    c.rect(14, 3, 17, 6, org[4])       # glowing warm inner lens
    c.rect(14, 4, 16, 5, yel[5])       # bright beacon filament core
    c.set(15, 4, white[6])             # intense center point
    c.hline(14, 17, 2, red[4])         # domed lantern cap
    c.set(15, 1, steel[4])             # top bird-spike / lightning finial

    return c.img


ITEMS = [
    ("mo2k-c18-container-red", 5, 3, "A", gen_container_red),
    ("mo2k-c18-container-blue", 5, 3, "A", gen_container_blue),
    ("mo2k-c18-container-reefer", 5, 3, "A", gen_container_reefer),
    ("mo2k-c18-port-bollard-hd", 2, 2, "C", gen_port_bollard),
    ("mo2k-c18-cargo-crate-wood", 3, 2, "A", gen_cargo_crate_wood),
    ("mo2k-c18-fishing-nets-b", 3, 2, "C", gen_fishing_nets),
    ("mo2k-c18-port-gate-check", 3, 3, "A", gen_port_gate_check),
    ("mo2k-c18-anchor-chain-dk", 2, 2, "C", gen_anchor_chain),
    ("mo2k-c18-dock-crane-base", 3, 4, "C", gen_dock_crane_base),
    ("mo2k-c18-dock-buoy-bell", 2, 3, "C", gen_dock_buoy_bell),
]


def verify_image_strict(item_id: str, img: Image.Image, exp_w: int, exp_h: int):
    assert img.size == (exp_w * 16, exp_h * 16), f"{item_id}: size {img.size} != {(exp_w*16, exp_h*16)}"
    px = img.load()
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert pv == 0 and av == 0 and pure_black == 0 and opaque > 0, (
        f"{item_id} failed self-check: pv={pv}, av={av}, black={pure_black}, opaque={opaque}"
    )
    return opaque


def build_preview_4x(rendered):
    """Build crisp 4x labeled QA contact sheet at preview_4x.png."""
    scale = 4
    cols = 4
    cell_w = 360
    cell_h = 336
    pad = 20
    rows = (len(rendered) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 56 + pad + rows * cell_h

    bg = (34, 36, 48, 255)
    card_bg = (46, 49, 64, 255)
    grid_minor = (58, 62, 78, 255)
    grid_major = (76, 82, 102, 255)
    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (pad, 18),
        "Modern Objects 2000 - c18_b04 (Harbor Containers, Pier, Ship Cargo & Crane - 4x QA Sheet)",
        fill=(242, 238, 234, 255),
    )

    for idx, (item_id, wt, ht, fclass, img) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * cell_w
        y0 = 56 + r * cell_h
        draw.rectangle([x0 + 6, y0 + 6, x0 + cell_w - 8, y0 + cell_h - 8], fill=card_bg, outline=grid_major)

        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 36 + (cell_h - 56 - up.height) // 2

        # Draw 16px*4 tile grid backdrop inside sprite bounds
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], fill=(38, 41, 54, 255), outline=(110, 120, 145, 255))
        for gx in range(1, wt):
            lx = sx + gx * 16 * scale
            draw.line([(lx, sy), (lx, sy + up.height - 1)], fill=grid_minor)
        for gy in range(1, ht):
            ly = sy + gy * 16 * scale
            draw.line([(sx, ly), (sx + up.width - 1, ly)], fill=grid_minor)

        sheet.alpha_composite(up, (sx, sy))

        label = f"{item_id}  [{wt}x{ht} | {img.width}x{img.height}px | Class {fclass}]"
        draw.text((x0 + 14, y0 + 12), label, fill=(225, 230, 240, 255))

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for item_id, wt, ht, fclass, fn in ITEMS:
        img = fn()
        opaque = verify_image_strict(item_id, img, wt, ht)
        out_file = PIECES_DIR / f"{item_id}.png"
        img.save(out_file)
        rendered.append((item_id, wt, ht, fclass, img))
        print(f"OK  {item_id:28s} {img.width:3d}x{img.height:<3d} Class={fclass} opaque={opaque}")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
