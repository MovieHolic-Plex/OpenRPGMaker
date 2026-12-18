#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J14 Japanese Konbini, Vending & Daily Infra — Batch j14_b01
(콘비니 계산대·핫스낵·커피머신·오뎅·호빵 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned registers, counters, machines, eat-in bar)
  - True 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules, no trapezoid/isometric tilt)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def drop_shadow(self, x1: int, y1: int, x2: int, y2: int) -> None:
        """Opaque bottom-right floor contact shadow under top-left light."""
        sh = P["pavement"][0]
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, sh)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j14-konbini-register (4x2 = 64x32, Class B)
# Unmanned bright Japanese convenience-store counter with dual POS registers,
# barcode scanner, clear splash guard, candy tray and shopping basket. NO people.
# ==============================================================================
def gen_konbini_register() -> None:
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    gr = P["green"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]

    # Bottom-right contact shadow
    c.drop_shadow(4, 28, 62, 30)

    # --- Main Counter Base (x=2..60, y=11..29) ---
    # Outer silhouette frame (material-dark, non-black)
    c.stroke_rect(2, 11, 60, 29, st[1])

    # 3/4 Counter Top Plane (6px deep: y=11..16)
    c.hline(3, 59, 11, cw[1])
    c.fill_rect(3, 12, 59, 16, wh[5])
    c.hline(3, 59, 12, wh[6])  # top-left lit back bevel
    c.vline(3, 12, 16, wh[6])
    c.vline(59, 12, 16, cw[3])
    # Subtle counter panel seam lines
    c.vline(24, 12, 16, wh[4])
    c.vline(46, 12, 16, wh[4])

    # Front 1px bright lip + 1px eave shadow
    c.hline(3, 59, 17, wh[6])
    c.hline(3, 59, 18, cw[2])

    # Iconic Konbini Tri-Color Fascia Stripe Band across upper front (y=19..21)
    c.hline(3, 59, 19, or_[4])   # bright konbini orange
    c.hline(3, 59, 20, gr[3])    # crisp konbini emerald green
    c.hline(3, 59, 21, rd[3])    # classic konbini crimson

    # Bright white lower counter facade (y=22..27) + stainless kickplate (y=28..29)
    c.fill_rect(3, 22, 59, 27, wh[4])
    c.hline(3, 59, 22, wh[2])    # shadow under tri-color trim
    c.vline(3, 23, 27, wh[5])
    c.vline(24, 22, 27, cw[2])   # modular counter bay seams
    c.vline(46, 22, 27, cw[2])

    # Front promotional poster / point-card sign & mini gum rack on front panel
    c.fill_rect(7, 23, 19, 26, gr[4])
    c.stroke_rect(7, 23, 19, 26, gr[2])
    c.hline(9, 17, 24, wh[6])
    c.hline(9, 14, 25, yl[5])

    # Center front impulse display alcove
    c.fill_rect(27, 23, 43, 27, cw[1])
    c.hline(28, 42, 24, yl[4])
    c.hline(28, 33, 25, rd[4])
    c.hline(34, 38, 25, bl[4])
    c.hline(39, 42, 25, pk[4])
    c.hline(28, 42, 26, wh[5])

    # Right bay clean signage badge (24H / IC Card)
    c.fill_rect(49, 23, 56, 26, bl[3])
    c.hline(50, 55, 24, wh[6])
    c.hline(50, 53, 25, tl[5])

    # Stainless toe-kick (y=28..29)
    c.hline(3, 59, 28, st[2])
    c.hline(2, 60, 29, st[0])

    # --- Dual POS Registers + Scanners + IC Pads (Class B upper units) ---
    for rx in (7, 32):
        # Rubber cash tray / IC reader mat on counter
        c.fill_rect(rx, 13, rx + 12, 16, st[2])
        # Customer IC / NFC touch pad in front
        c.fill_rect(rx + 8, 13, rx + 12, 16, kr[1])
        c.fill_rect(rx + 9, 14, rx + 11, 15, tl[4])
        c.set(rx + 10, 14, wh[6])

        # POS base & cash drawer housing (x=rx..rx+8, y=9..14)
        c.fill_rect(rx, 10, rx + 7, 14, cw[4])
        c.stroke_rect(rx, 10, rx + 7, 14, st[1])
        c.hline(rx + 1, rx + 6, 10, wh[6])  # 2px top cap highlight
        # Receipt printer slot + white paper tongue
        c.fill_rect(rx + 1, 8, rx + 3, 10, wh[5])
        c.set(rx + 2, 7, wh[6])

        # Slim flat LCD customer screen facing viewer (Class B: 1px slim bezel!)
        c.stroke_rect(rx + 1, 4, rx + 9, 10, kr[1])
        c.hline(rx + 2, rx + 8, 4, kr[3])   # slim 1px top bezel highlight
        c.fill_rect(rx + 2, 5, rx + 8, 9, kr[0])
        # Glowing price readout & green OK bar
        c.hline(rx + 3, rx + 7, 6, gr[5])
        c.hline(rx + 4, rx + 7, 8, bl[5])
        c.set(rx + 3, 8, yl[5])

        # Handheld barcode scanner on cradle stand (to right of each POS)
        sx = rx + 11
        c.vline(sx, 9, 12, kr[2])
        c.fill_rect(sx - 1, 8, sx + 1, 9, kr[3])
        c.set(sx - 1, 8, rd[4])  # red laser window

    # --- Center Impulse Candy / Chocolate Tray (x=23..30, y=10..16) ---
    c.fill_rect(23, 11, 30, 16, rd[2])
    c.stroke_rect(23, 11, 30, 16, kr[1])
    c.hline(24, 29, 11, rd[4])
    # Tiny colorful candy packs
    c.fill_rect(24, 12, 25, 13, yl[4])
    c.fill_rect(26, 12, 27, 13, pk[4])
    c.fill_rect(28, 12, 29, 13, gr[4])
    c.fill_rect(24, 14, 25, 15, bl[4])
    c.fill_rect(26, 14, 27, 15, wh[6])
    c.fill_rect(28, 14, 29, 15, or_[4])

    # --- Clear Acrylic Splash Guard Partition (x=5..46, y=2..15) ---
    # Slim silver vertical posts at ends & center
    for px in (5, 22, 46):
        c.vline(px, 2, 15, st[4])
        c.set(px, 15, st[2])
    # Top slim 1px acrylic edge + bottom pass-through gap at y=13..15
    c.hline(6, 45, 2, gl[6])
    c.hline(6, 21, 12, gl[5])
    c.hline(23, 45, 12, gl[5])
    # Crisp diagonal glass sheen streaks (without obscuring POS screens)
    for gx, gy in ((6, 4), (7, 3), (18, 6), (19, 5), (20, 4), (27, 5), (28, 4), (29, 3), (43, 6), (44, 5)):
        c.set(gx, gy, wh[6])
    for gx, gy in ((7, 4), (19, 6), (28, 5), (44, 6)):
        c.set(gx, gy, gl[5])

    # --- Konbini Green Shopping Basket on Right Bagging Counter (x=48..58, y=9..15) ---
    # 3/4 rectangular basket mouth + lattice body
    c.fill_rect(49, 11, 57, 15, gr[2])
    c.stroke_rect(48, 9, 58, 12, gr[1])
    c.hline(49, 57, 9, gr[4])    # back basket rim
    c.fill_rect(49, 10, 57, 11, gr[0])  # dark hollow basket interior
    c.hline(49, 57, 12, gr[5])   # bright front basket rim
    # Basket mesh vents on front face
    for bx in (50, 52, 54, 56):
        c.set(bx, 14, gr[0])
    c.hline(48, 58, 15, gr[1])
    # Folded white plastic handles resting left & right
    c.hline(49, 51, 10, wh[5])
    c.hline(55, 57, 10, wh[5])
    c.set(50, 9, wh[6])
    c.set(56, 9, wh[6])

    c.save("jp-j14-konbini-register")


# ==============================================================================
# 2. jp-j14-konbini-hot-snack (3x2 = 48x32, Class B)
# Illuminated glass heated Japanese konbini counter showcase displaying crispy
# fried chicken, karaage cups, croquettes and paper tongs.
# ==============================================================================
def gen_konbini_hot_snack() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    ch = P["cha"]
    gl = P["glass"]
    gr = P["green"]

    c.drop_shadow(5, 28, 46, 30)

    # --- Top Roof Cap (x=4..43, y=3..8: 6px deep 3/4 top!) ---
    c.stroke_rect(4, 3, 43, 9, kr[1])
    c.fill_rect(5, 4, 42, 7, st[4])
    c.hline(5, 42, 4, st[6])      # top-left bright bevel
    c.vline(5, 4, 7, st[5])
    # Warm red-orange konbini hot-snack fascia brow (y=7..8)
    c.hline(5, 42, 7, rd[4])
    c.hline(5, 42, 8, or_[5])     # bright 1px front lip
    c.hline(5, 42, 9, rd[1])      # 1px eave shadow

    # Paper sleeve & tongs holder caddy perched on top-right (x=31..41, y=1..6)
    c.fill_rect(31, 3, 41, 6, kr[2])
    c.stroke_rect(31, 3, 41, 6, kr[0])
    # Yellow-and-white striped Famichiki paper pouches sticking up
    for px in range(32, 37):
        c.vline(px, 1, 4, yl[4] if px % 2 == 0 else wh[6])
    c.hline(32, 36, 1, wh[6])
    # Stainless tongs sticking out on right of caddy
    c.vline(38, 1, 4, st[5])
    c.vline(40, 2, 4, st[4])
    c.set(39, 1, st[6])

    # --- Illuminated Glass Showcase Chamber (x=4..43, y=10..22) ---
    c.stroke_rect(4, 10, 43, 22, kr[1])
    # Warm halogen golden interior glow
    c.fill_rect(5, 10, 42, 21, yl[1])
    c.hline(5, 42, 10, yl[5])     # warm top LED lamp bar
    c.hline(5, 42, 11, or_[4])

    # Center vertical glass mullion
    c.vline(23, 11, 21, st[3])
    c.vline(24, 11, 21, st[1])

    # Upper Wire Tray (y=15) + Golden Fried Chicken & Croquettes (y=12..15)
    c.hline(6, 22, 15, st[5])
    c.hline(25, 41, 15, st[5])
    # Left upper tray: 3 crispy golden boneless fried chicken fillets
    for fx in (7, 12, 17):
        c.fill_rect(fx, 12, fx + 3, 14, or_[3])
        c.hline(fx, fx + 2, 12, yl[4])
        c.set(fx + 1, 13, or_[4])
        c.set(fx + 3, 14, ch[3])
    # Right upper tray: oval korokke croquettes & spring rolls
    for cx_ in (26, 31, 36):
        c.fill_rect(cx_, 13, cx_ + 3, 14, ch[5])
        c.hline(cx_ + 1, cx_ + 2, 12, or_[4])
        c.set(cx_, 14, ch[3])
    # Tiny price tags on upper shelf lip
    for tx in (8, 15, 28, 36):
        c.fill_rect(tx, 15, tx + 2, 16, wh[6])
        c.set(tx, 15, rd[3])

    # Lower Wire Tray (y=21) + Karaage Cups & Skewers (y=17..21)
    c.hline(6, 22, 21, st[5])
    c.hline(25, 41, 21, st[5])
    # Left lower: 3 colorful karaage fried chicken cups (red & yellow cups)
    for idx, kx in enumerate((7, 12, 17)):
        cup_c = rd[3] if idx % 2 == 0 else yl[4]
        c.fill_rect(kx, 19, kx + 3, 20, cup_c)
        c.hline(kx, kx + 3, 18, wh[6])
        # Karaage nuggets piled on top
        c.set(kx + 1, 17, or_[4])
        c.set(kx + 2, 17, yl[4])
    # Right lower: American dogs / yakitori skewers on white tray
    c.fill_rect(26, 20, 40, 20, wh[5])
    for sx in (27, 31, 35, 38):
        c.fill_rect(sx, 18, sx + 2, 19, or_[3])
        c.set(sx + 1, 18, yl[4])
        c.set(sx + 1, 20, cr[5])  # wooden stick tip

    # Glass specular diagonal highlights & corner silver posts
    c.vline(5, 10, 21, st[4])
    c.vline(42, 10, 21, st[3])
    for gx, gy in ((7, 11), (6, 12), (26, 12), (25, 13), (40, 18), (41, 17)):
        c.set(gx, gy, wh[6])

    # --- Heated Base Unit (x=3..44, y=23..29) ---
    c.fill_rect(3, 23, 44, 29, st[2])
    c.stroke_rect(3, 23, 44, 29, kr[1])
    c.hline(4, 43, 23, st[5])     # stainless sill highlight
    # Red/Orange promotional "HOT SNACK" front plaque
    c.fill_rect(6, 24, 29, 27, rd[3])
    c.hline(7, 28, 24, or_[4])
    c.hline(8, 15, 25, yl[5])
    c.hline(18, 26, 25, wh[6])
    c.hline(8, 24, 26, rd[2])
    # Thermostat dial, green/orange lamps & vent slots on right
    c.fill_rect(32, 24, 41, 27, kr[1])
    c.set(34, 25, or_[4])
    c.set(34, 26, gr[4])
    for vx in (37, 39, 41):
        c.vline(vx, 25, 26, st[4])
    c.hline(4, 43, 28, st[1])

    c.save("jp-j14-konbini-hot-snack")


# ==============================================================================
# 3. jp-j14-konbini-nikuman (2x2 = 32x32, Class B)
# Classic Japanese convenience-store steaming glass nikuman bun warmer tower
# holding plump white pork buns, yellow curry buns and red-bean buns.
# ==============================================================================
def gen_konbini_nikuman() -> None:
    c = Canvas(32, 32)
    rd = P["red"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    pk = P["pink"]
    br = P["brick"]
    gr = P["green"]

    c.drop_shadow(6, 28, 29, 30)

    # --- Steamer Top Hood (x=4..26, y=2..8: 6px deep 3/4 top!) ---
    c.stroke_rect(4, 2, 26, 9, rd[0])
    c.fill_rect(5, 3, 25, 7, rd[3])
    c.hline(5, 25, 3, rd[4])      # top-left warm highlight
    c.vline(5, 3, 7, rd[4])
    # Round stainless steam exhaust cap centered on top
    c.fill_rect(12, 3, 18, 6, st[4])
    c.hline(13, 17, 3, st[6])
    c.hline(13, 17, 6, st[2])
    c.set(15, 4, kr[2])
    # Front hood marquee lip ("中華まん" red & gold sign band)
    c.hline(5, 25, 7, rd[5])      # bright front edge
    c.hline(5, 25, 8, wh[6])      # crisp white banner strip
    for mx in (8, 12, 15, 18, 22):
        c.set(mx, 8, rd[3])
    c.hline(5, 25, 9, rd[1])      # 1px eave shadow

    # --- Tall Glass Steamer Tower (x=5..25, y=10..23) ---
    c.stroke_rect(5, 10, 25, 23, st[1])
    c.fill_rect(6, 10, 24, 22, gl[2])
    # Stainless corner framing pillars + center door seam
    c.vline(6, 10, 22, st[4])
    c.vline(24, 10, 22, st[3])
    c.vline(15, 10, 22, gl[4])

    # 3 Perforated Stainless Steamer Racks (y=13, y=18, y=22)
    for sy in (13, 18, 22):
        c.hline(7, 23, sy, st[5])

    # Shelf 1 (y=11..12): Plump white Nikuman pork buns (4 buns, 2 left + 2 right)
    for bx in (7, 11, 16, 20):
        c.fill_rect(bx, 11, bx + 2, 12, wh[5])
        c.hline(bx, bx + 2, 11, wh[6])
        c.set(bx + 1, 11, cw[3])  # pleated bun twist dot

    # Shelf 2 (y=15..17): Golden yellow Kareman curry buns & orange Pizza-man
    for bx, col_top, col_mid in (
        (7, yl[5], yl[4]),
        (11, yl[5], yl[4]),
        (16, or_[5], or_[4]),
        (20, or_[5], or_[4]),
    ):
        c.fill_rect(bx, 16, bx + 2, 17, col_mid)
        c.hline(bx, bx + 2, 15, col_top)
        c.set(bx + 2, 17, or_[2])

    # Shelf 3 (y=19..21): Anman red-bean buns & white pork buns on paper squares
    for bx, is_anman in ((7, True), (11, True), (16, False), (20, False)):
        if is_anman:
            c.fill_rect(bx, 20, bx + 2, 21, pk[4])
            c.hline(bx, bx + 2, 19, pk[5])
            c.set(bx + 1, 19, br[2])  # red-bean sesame stamp
        else:
            c.fill_rect(bx, 20, bx + 2, 21, cr[5])
            c.hline(bx, bx + 2, 19, wh[6])

    # Subtle steam & glass specular highlights
    for gx, gy in ((8, 10), (7, 14), (22, 11), (23, 16)):
        c.set(gx, gy, gl[6])

    # --- Lower Water-Bath Boiler Base (x=4..26, y=24..29) ---
    c.fill_rect(4, 24, 26, 29, wh[4])
    c.stroke_rect(4, 24, 26, 29, kr[1])
    c.hline(5, 25, 24, wh[6])     # stainless/cream ledge highlight
    # Red lower brand stripe + control panel + water sight-glass
    c.fill_rect(6, 25, 16, 27, rd[3])
    c.hline(7, 15, 26, yl[5])
    # Water level gauge + green power & orange heat switches
    c.vline(19, 25, 27, gl[5])
    c.set(21, 26, gr[4])
    c.set(23, 26, or_[4])
    c.hline(5, 25, 28, cw[2])

    c.save("jp-j14-konbini-nikuman")


# ==============================================================================
# 4. jp-j14-konbini-oden-case (3x2 = 48x32, Class B)
# Divided stainless-steel Japanese convenience-store winter oden simmering pot
# with sneeze shield filled with radish, boiled egg, konnyaku and fishcakes.
# ==============================================================================
def gen_konbini_oden_case() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["steel"]
    kr = P["kuro"]
    sw = P["straw"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    pv = P["pavement"]
    ch = P["cha"]
    or_ = P["orange"]
    fl = P["foliage"]
    rd = P["red"]
    gl = P["glass"]

    c.drop_shadow(5, 28, 46, 30)

    # --- Counter Stand & Simmering Vat Top (x=3..44, y=7..29) ---
    # Side cup & karashi mustard ledge on right (x=37..44, y=8..19)
    c.fill_rect(37, 8, 44, 19, st[3])
    c.stroke_rect(37, 8, 44, 19, kr[1])
    c.hline(38, 43, 8, st[5])
    # Stack of white oden takeout cups & lids (x=39..42, y=4..12)
    c.fill_rect(39, 5, 42, 12, wh[5])
    c.stroke_rect(39, 4, 42, 12, st[1])
    c.hline(40, 41, 4, wh[6])
    c.hline(39, 42, 7, rd[3])
    c.hline(39, 42, 10, rd[3])
    # Yellow karashi mustard packet box in front right (x=38..43, y=14..18)
    c.fill_rect(38, 14, 43, 18, wd[2])
    c.fill_rect(39, 15, 42, 17, yl[4])
    c.set(40, 15, yl[5])

    # --- Hinoki Cedar Framed Stainless Oden Pot (x=3..37, y=7..19: 13px deep 3/4 top!) ---
    c.stroke_rect(3, 7, 37, 20, dw[0])
    # Thick hinoki wood outer rim
    c.stroke_rect(4, 8, 36, 18, cd[4])
    c.hline(4, 36, 8, cd[6])      # top-left lit wooden rim
    c.vline(4, 8, 18, cd[5])
    c.hline(4, 36, 19, cd[6])     # 1px bright front wooden lip
    c.hline(4, 36, 20, wd[1])     # 1px eave shadow

    # Stainless inner vat rim + golden simmering dashi broth (x=5..35, y=9..17)
    c.stroke_rect(5, 9, 35, 17, st[5])
    c.fill_rect(6, 10, 34, 16, sw[2])  # rich amber dashi soup

    # Stainless 2x3 Compartment Dividers (x=15, x=25, y=13)
    c.vline(15, 10, 16, st[5])
    c.vline(25, 10, 16, st[5])
    c.hline(6, 34, 13, st[5])

    # 6 Appetizing Oden Ingredients inside the broth:
    # 1. Top-Left (x=6..14, y=10..12): Golden soaked Daikon radish rounds
    c.fill_rect(7, 10, 9, 12, cr[4])
    c.set(8, 11, yl[5])
    c.fill_rect(11, 10, 13, 12, cr[4])
    c.set(12, 11, yl[5])

    # 2. Top-Mid (x=16..24, y=10..12): Boiled eggs (tamago)
    c.fill_rect(17, 10, 19, 12, cr[5])
    c.set(18, 10, wh[6])
    c.fill_rect(21, 10, 23, 12, cr[5])
    c.set(22, 10, wh[6])

    # 3. Top-Right (x=26..34, y=10..12): Triangular grey speckled Konnyaku
    c.fill_rect(27, 10, 29, 12, pv[3])
    c.set(27, 10, sw[2])
    c.set(28, 11, pv[1])
    c.fill_rect(31, 10, 33, 12, pv[4])
    c.set(31, 10, sw[2])
    c.set(32, 11, pv[1])

    # 4. Bot-Left (x=6..14, y=14..16): Toasted Chikuwa tube fishcakes
    c.hline(7, 10, 14, cr[5])
    c.hline(8, 9, 14, ch[4])
    c.hline(9, 13, 16, cr[5])
    c.hline(10, 12, 16, ch[5])

    # 5. Bot-Mid (x=16..24, y=14..16): White Hanpen + Kinchaku mochi pouch
    c.fill_rect(17, 14, 19, 16, wh[6])
    c.set(19, 16, sw[2])
    c.fill_rect(21, 14, 23, 16, or_[4])
    c.set(22, 14, fl[4])          # green kanpyo tie on mochi bag

    # 6. Bot-Right (x=26..34, y=14..16): Skewered fishballs / gyusuji
    c.hline(27, 33, 15, cr[4])
    c.set(28, 14, or_[3])
    c.set(30, 15, wh[5])
    c.set(32, 16, ch[4])

    # Silver ladle handle resting at front-left corner
    c.vline(6, 6, 9, st[6])
    c.set(6, 5, kr[2])

    # --- Clear Angled Sneeze Shield Hood over Back/Top of Vat (x=4..36, y=3..8) ---
    c.hline(5, 35, 3, gl[6])
    c.vline(4, 4, 7, st[4])
    c.vline(36, 4, 7, st[4])
    c.hline(5, 35, 6, gl[5])
    # Subtle specular sheen ticks on glass hood
    for gx, gy in ((9, 4), (10, 5), (22, 4), (23, 5), (31, 4)):
        c.set(gx, gy, wh[6])

    # --- Front Heater Cabinet & Menu Apron (x=3..44, y=21..29) ---
    c.fill_rect(3, 21, 44, 29, wd[2])
    c.stroke_rect(3, 21, 44, 29, dw[0])
    c.vline(4, 21, 28, wd[3])
    c.vline(37, 21, 28, dw[1])

    # Classic Japanese winter Oden menu plaque ("おでん" warm cream & red lanterns)
    c.fill_rect(6, 22, 34, 27, cr[5])
    c.stroke_rect(6, 22, 34, 27, rd[2])
    # Red lantern emblem on left + menu columns
    c.fill_rect(8, 23, 10, 26, rd[3])
    c.hline(8, 10, 24, yl[5])
    for mx in (13, 16, 19, 22, 25, 28, 31):
        c.vline(mx, 23, 25, dw[2])
        c.set(mx, 26, rd[3])

    # Stainless heater control panel on right base (x=38..43, y=22..27)
    c.fill_rect(38, 22, 43, 27, st[2])
    c.set(40, 24, or_[4])         # glowing heat dial
    c.set(42, 24, rd[4])
    c.hline(39, 42, 26, st[4])

    c.save("jp-j14-konbini-oden-case")


# ==============================================================================
# 5. jp-j14-konbini-coffee-mc (3x2 = 48x32, Class B)
# Sleek Japanese convenience-store self-serve black-and-silver bean-to-cup
# coffee machine station with cup dispenser, lids, syrup pump and straws.
# ==============================================================================
def gen_konbini_coffee_mc() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    bl = P["blue"]
    or_ = P["orange"]
    gr = P["green"]
    rd = P["red"]
    yl = P["yellow"]

    c.drop_shadow(4, 28, 46, 30)

    # --- Lower Station Cabinet & Countertop (x=2..45, y=13..29) ---
    c.stroke_rect(2, 13, 45, 29, kr[0])
    # Counter top plane (5px deep: y=13..17)
    c.fill_rect(3, 13, 44, 17, cd[4])
    c.hline(3, 44, 13, cd[5])
    c.hline(3, 44, 17, cd[6])     # 1px front wood bevel
    c.hline(3, 44, 18, wd[1])     # 1px eave shadow

    # Sleek charcoal front cabinet (y=19..29) with trash disposal chute & signage
    c.fill_rect(3, 19, 44, 28, kr[2])
    c.vline(3, 19, 28, kr[3])
    c.vline(29, 19, 28, kr[1])    # cabinet door seam
    # Brushed silver door handles
    c.vline(27, 21, 24, st[4])
    c.vline(31, 21, 24, st[4])
    # Coffee cup emblem plaque on left door
    c.fill_rect(8, 21, 18, 26, kr[1])
    c.fill_rect(11, 23, 14, 25, wh[5])
    c.hline(10, 15, 22, cd[5])
    # Trash chute ring for used stirrers/straws on right door
    c.stroke_rect(35, 21, 40, 25, st[4])
    c.fill_rect(36, 22, 39, 24, kr[0])
    c.hline(3, 44, 28, st[1])

    # --- Bean-to-Cup Coffee Machine (x=4..28, y=4..16, Class B) ---
    # Clear Roasted Bean Hoppers on top (x=7..13 and x=17..23, y=1..5)
    for hx in (7, 17):
        c.stroke_rect(hx, 1, hx + 6, 5, st[2])
        c.hline(hx + 1, hx + 5, 1, st[5])      # silver hopper lid
        c.fill_rect(hx + 1, 2, hx + 5, 4, wd[2])  # dark roasted coffee beans
        c.set(hx + 2, 2, wd[4])
        c.set(hx + 4, 3, wd[1])
        c.vline(hx + 1, 2, 4, gl[5])           # clear hopper reflection

    # Machine Main Housing Top (y=4..8: 5px deep 3/4 top)
    c.stroke_rect(4, 4, 28, 16, kr[0])
    c.fill_rect(5, 5, 27, 7, kr[3])
    c.hline(5, 27, 4, st[4])
    c.hline(5, 27, 8, st[6])      # crisp chrome front brow
    c.hline(5, 27, 9, kr[1])

    # Machine Front Face (y=10..16): glossy black cheeks + brushed silver center brew bay
    c.fill_rect(5, 10, 27, 15, kr[2])
    c.fill_rect(9, 10, 23, 15, st[3])
    # Illuminated Hot / Iced Push Buttons (R / L)
    c.fill_rect(10, 10, 22, 11, kr[1])
    c.set(11, 10, or_[4])         # Hot R
    c.set(13, 10, rd[4])          # Hot L
    c.set(19, 10, bl[5])          # Iced R
    c.set(21, 10, wh[6])          # Iced L
    # Recessed dark dispensing alcove (x=11..21, y=12..15)
    c.fill_rect(11, 12, 21, 15, kr[0])
    # Twin silver espresso nozzles + white paper cup being filled
    c.set(15, 12, st[5])
    c.set(17, 12, st[5])
    c.fill_rect(15, 13, 17, 15, wh[6])
    c.hline(15, 17, 14, cd[4])    # kraft sleeve on cup
    # Stainless drip tray grate at y=16
    c.hline(8, 24, 16, st[5])
    for gx in range(9, 24, 2):
        c.set(gx, 16, kr[1])

    # --- Condiment, Lid, Syrup & Straw Organizer Caddy (x=30..43, y=6..16) ---
    c.fill_rect(30, 8, 43, 16, kr[1])
    c.stroke_rect(30, 8, 43, 16, kr[0])
    c.hline(31, 42, 8, kr[3])
    c.hline(31, 42, 11, kr[3])    # stepped 3/4 caddy divider

    # Back row: Black hot-lid stack + clear iced-dome-lid stack + syrup pump bottle
    c.fill_rect(31, 5, 34, 9, kr[3])
    c.hline(31, 34, 5, kr[5])     # black lids
    c.fill_rect(35, 5, 38, 9, wh[5])
    c.hline(35, 38, 5, gl[6])     # clear dome lids
    # Syrup pump bottle on right rear
    c.fill_rect(40, 6, 42, 10, cr[5])
    c.hline(40, 42, 7, yl[4])
    c.set(41, 4, wh[6])           # pump nozzle
    c.set(41, 5, st[4])

    # Front row compartments: green straws, sugar packets, wooden stirrers
    c.fill_rect(31, 12, 34, 14, gr[4])   # green straws
    c.set(32, 11, gr[5])
    c.fill_rect(35, 12, 38, 14, wh[6])   # white sugar & milk pods
    c.set(36, 13, bl[4])
    c.fill_rect(39, 12, 42, 14, cd[5])   # wooden stirrers & brown sugar
    c.set(40, 12, rd[4])

    c.save("jp-j14-konbini-coffee-mc")


# ==============================================================================
# 6. jp-j14-konbini-copy-fax (3x3 = 48x48, Class A)
# Modern Japanese convenience-store white multi-function copier/printer/ticket
# kiosk with glowing green touchscreen and stacked paper trays.
# ==============================================================================
def gen_konbini_copy_fax() -> None:
    c = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    kr = P["kuro"]
    gr = P["green"]
    bl = P["blue"]
    or_ = P["orange"]
    tl = P["teal"]
    yl = P["yellow"]

    c.drop_shadow(8, 44, 45, 46)

    # --- Main Multi-Copy Body + Right Ticket Kiosk Wing (x=5..42, y=3..45) ---
    # Class A Scanner / ADF Top Assembly (x=5..33, y=3..11: 9px deep 3/4 top!)
    c.stroke_rect(5, 3, 33, 12, cw[0])
    c.fill_rect(6, 4, 32, 10, cw[4])
    c.hline(6, 32, 4, wh[6])      # top-left bright bevel
    c.vline(6, 4, 10, cw[5])
    # Raised ADF document feeder tray on left-top of scanner lid (x=8..23, y=2..8)
    c.fill_rect(8, 3, 23, 8, cw[5])
    c.stroke_rect(8, 2, 23, 8, cw[1])
    c.hline(9, 22, 2, wh[6])
    c.fill_rect(18, 4, 25, 7, cw[2])  # dark document feed slope
    c.hline(10, 17, 5, cw[3])         # paper width guides
    # Front scanner lid lip + 1px eave shadow
    c.hline(6, 32, 11, wh[6])
    c.hline(6, 32, 12, cw[1])

    # --- Right Integrated Ticket / Photo / Coin Kiosk Wing (x=33..42, y=6..44) ---
    c.stroke_rect(33, 6, 42, 44, cw[0])
    # 5px deep 3/4 top cap on kiosk wing (y=6..10)
    c.fill_rect(34, 7, 41, 10, cw[4])
    c.hline(34, 41, 6, wh[6])
    c.hline(34, 41, 11, wh[6])    # front lip
    # Glowing Green Konbini Touchscreen UI (x=34..41, y=12..19)
    c.stroke_rect(34, 12, 41, 19, kr[1])
    c.fill_rect(35, 13, 40, 18, gr[3])
    c.hline(35, 40, 13, gr[5])
    # Screen UI tiles (Copy / Ticket / Photo / Print)
    c.fill_rect(35, 14, 37, 15, wh[6])
    c.fill_rect(38, 14, 40, 15, yl[5])
    c.fill_rect(35, 17, 37, 18, gr[5])
    c.fill_rect(38, 17, 40, 18, bl[5])
    # Lower Kiosk Body: Coin/Bill acceptor, IC reader & Photo output slot (y=20..43)
    c.fill_rect(34, 20, 41, 43, cw[3])
    # Green/Blue service header badge
    c.fill_rect(35, 21, 40, 23, gr[3])
    c.hline(36, 39, 22, wh[6])
    # Coin slot + return cup + bill acceptor
    c.fill_rect(35, 25, 40, 31, kr[2])
    c.set(36, 26, gr[4])          # glowing coin slot LED
    c.hline(38, 39, 26, yl[4])
    c.hline(36, 39, 28, tl[4])    # IC / QR reader window
    c.fill_rect(36, 30, 39, 30, kr[0])  # coin return slot
    # Photo / Ticket dispenser chute
    c.fill_rect(35, 34, 40, 36, st[2])
    c.hline(36, 39, 35, wh[6])    # ticket stub peeking out

    # --- Main Copier Control Strip & Recessed Paper Output Belly (x=5..33, y=13..24) ---
    c.stroke_rect(5, 13, 33, 44, cw[0])
    # Slanted front control panel strip (y=13..15)
    c.fill_rect(6, 13, 32, 15, cw[4])
    c.hline(7, 13, 14, kr[2])     # status sub-display
    c.set(16, 14, bl[4])
    c.set(18, 14, or_[4])
    c.fill_rect(21, 13, 23, 14, gr[4])  # big green START key
    c.set(26, 14, tl[4])          # USB / SD media port LEDs
    c.set(28, 14, kr[1])
    c.hline(6, 32, 15, cw[2])

    # Deep Charcoal Paper-Output Cavity (x=6..32, y=16..23)
    c.fill_rect(6, 16, 32, 23, kr[1])
    c.hline(6, 32, 16, kr[0])     # deep ceiling shadow inside output bay
    c.vline(6, 16, 23, cw[3])     # left white pillar
    c.fill_rect(7, 22, 32, 23, kr[2])  # dark output tray floor
    # Crisp printed white A4 sheet resting on the dark output tray!
    c.fill_rect(12, 19, 24, 22, wh[6])
    c.hline(14, 21, 20, cw[2])
    c.hline(14, 19, 21, gr[3])

    # --- 4 Stacked Paper Cassette Drawers (x=6..32, y=24..43) ---
    c.fill_rect(6, 24, 32, 43, cw[4])
    c.vline(6, 24, 43, cw[5])
    for idx, dy in enumerate((25, 30, 35, 40)):
        c.stroke_rect(7, dy, 31, dy + 3, cw[2])
        c.hline(8, 30, dy, wh[6])  # top bevel of each drawer
        # Recessed dark grip handle in center
        c.fill_rect(16, dy + 1, 22, dy + 2, st[2])
        c.hline(16, 22, dy + 1, kr[1])
        # Color-coded paper size badge (A4 / B4 / A3 / Plain)
        badge_c = (gr[3], bl[3], or_[3], tl[3])[idx]
        c.fill_rect(9, dy + 1, 11, dy + 2, badge_c)

    # Dark caster base plinth (y=44..45)
    c.fill_rect(6, 44, 41, 45, kr[1])
    c.set(8, 45, kr[0])
    c.set(31, 45, kr[0])
    c.set(40, 45, kr[0])

    c.save("jp-j14-konbini-copy-fax")


# ==============================================================================
# 7. jp-j14-konbini-atm-booth (3x3 = 48x48, Class A)
# Compact indoor Japanese convenience-store bank ATM terminal framed by side
# privacy panels, glowing blue touchscreen and metal keypad.
# ==============================================================================
def gen_konbini_atm_booth() -> None:
    c = Canvas(48, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    gr = P["green"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]

    c.drop_shadow(8, 44, 44, 46)

    # --- Class A Top Canopy & Illuminated Bank Sign Header (x=6..41, y=2..13) ---
    # 8px deep rectangular 3/4 top roof (y=2..9)
    c.stroke_rect(6, 2, 41, 14, nv[0])
    c.fill_rect(7, 3, 40, 9, cw[4])
    c.hline(7, 40, 3, wh[6])      # top-left bright roof edge
    c.vline(7, 3, 9, cw[5])
    c.fill_rect(11, 4, 36, 7, cw[5])
    c.hline(7, 40, 9, wh[6])      # crisp 1px front canopy lip

    # Illuminated Bank ATM Lightbox Header (y=10..13)
    c.fill_rect(7, 10, 40, 13, bl[3])
    c.hline(8, 39, 10, bl[4])
    # Red/Orange bank mark + crisp white "ATM 24H" pixel lettering blocks
    c.fill_rect(9, 11, 13, 12, rd[4])
    c.set(10, 11, wh[6])
    for lx in (16, 17, 20, 21, 24, 25, 26):
        c.vline(lx, 11, 12, wh[6])
    c.fill_rect(31, 11, 38, 12, wh[6])
    c.hline(32, 37, 11, gr[4])
    c.hline(7, 40, 14, nv[1])     # 1px eave shadow under header

    # --- Side Privacy Wings + Recessed Customer Console (x=6..41, y=15..29) ---
    c.stroke_rect(6, 15, 41, 44, cw[0])
    # Left & Right Vertical Frosted Privacy Partitions (strictly vertical, zero isometric slant)
    for wx1, wx2 in ((6, 10), (37, 41)):
        c.fill_rect(wx1, 15, wx2, 29, gl[5])
        c.stroke_rect(wx1, 15, wx2, 29, cw[1])
        c.vline(wx1 + 1, 16, 28, gl[6])
        c.vline(wx2 - 1, 16, 28, gl[4])
        c.set(wx1 + 2, 18, wh[6])
        c.set(wx1 + 2, 23, wh[6])

    # Recessed ATM Console Backboard (x=11..36, y=15..24)
    c.fill_rect(11, 15, 36, 24, cw[3])
    c.hline(11, 36, 15, cw[1])
    # Overhead convex rearview security mirror & camera dot
    c.fill_rect(20, 15, 27, 16, st[5])
    c.set(22, 15, wh[6])
    c.set(14, 16, kr[1])          # tiny security camera

    # Glowing Blue ATM Touchscreen (x=15..30, y=17..23)
    c.stroke_rect(14, 17, 30, 23, kr[1])
    c.fill_rect(15, 18, 29, 22, bl[4])
    c.hline(15, 29, 18, bl[5])
    # Clean transaction UI buttons on screen
    c.fill_rect(16, 19, 20, 20, wh[6])
    c.fill_rect(24, 19, 28, 20, yl[5])
    c.fill_rect(16, 21, 20, 22, gr[5])
    c.fill_rect(24, 21, 28, 22, wh[6])

    # Side customer handset / QR scanner & card slot on right of screen (x=32..35)
    c.fill_rect(32, 17, 34, 22, kr[2])
    c.set(33, 18, gr[4])          # glowing card/QR reader

    # Projecting 3/4 Keypad & Cash Desk Ledge (x=11..36, y=24..29: 5px deep shelf!)
    c.fill_rect(11, 24, 36, 28, cw[4])
    c.hline(11, 36, 24, cw[2])
    c.hline(11, 36, 28, wh[6])    # bright front counter lip
    c.hline(11, 36, 29, cw[1])    # eave shadow under keypad ledge
    # Brushed steel recessed PIN keypad (center: x=19..25, y=25..27)
    c.fill_rect(19, 25, 25, 27, st[4])
    c.stroke_rect(18, 25, 26, 27, st[2])
    for kx in (20, 22, 24):
        c.set(kx, 26, kr[2])
    # Cash bill shutter on left + glowing green card/receipt slot on right
    c.fill_rect(13, 25, 16, 27, kr[1])
    c.hline(13, 16, 26, st[4])
    c.fill_rect(28, 25, 32, 26, kr[1])
    c.hline(29, 31, 25, gr[5])    # green LED card guide
    # Red cane/umbrella hook ring at right edge
    c.set(35, 27, rd[4])

    # --- Sturdy Lower Bank Vault Cabinet (x=7..40, y=30..44) ---
    c.fill_rect(7, 30, 40, 43, cw[4])
    c.vline(7, 30, 43, cw[5])
    c.vline(40, 30, 43, cw[2])
    # Vertical corporate blue accent stripe & vault door seam
    c.fill_rect(9, 31, 12, 42, bl[3])
    c.vline(10, 31, 42, bl[4])
    c.stroke_rect(15, 31, 37, 42, cw[2])
    c.hline(16, 36, 31, wh[6])
    # Security lock cylinder & partner bank logo decals
    c.set(35, 36, st[2])
    c.fill_rect(18, 33, 21, 35, rd[3])
    c.fill_rect(23, 33, 26, 35, bl[4])
    c.fill_rect(28, 33, 31, 35, gr[3])
    # Recessed dark steel plinth (y=44..45)
    c.fill_rect(6, 44, 41, 45, kr[1])

    c.save("jp-j14-konbini-atm-booth")


# ==============================================================================
# 8. jp-j14-konbini-microwave (3x2 = 48x32, Class B)
# Konbini customer service table holding dual commercial microwaves, hot-water
# kettle for cup noodles, disposable chopsticks and condiment packets.
# ==============================================================================
def gen_konbini_microwave() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    st = P["steel"]
    kr = P["kuro"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    gl = P["glass"]
    wd = P["wood"]
    cd = P["cedar"]

    c.drop_shadow(4, 28, 46, 30)

    # --- Service Counter Cabinet (x=2..45, y=13..29) ---
    c.stroke_rect(2, 13, 45, 29, st[1])
    # 5px deep 3/4 counter top (y=13..17)
    c.fill_rect(3, 13, 44, 17, cr[5])
    c.hline(3, 44, 13, cr[6])
    c.hline(3, 44, 17, wh[6])     # 1px front lip
    c.hline(3, 44, 18, cr[2])     # 1px eave shadow

    # Cabinet Front (y=19..29): clean white konbini utility cabinet with bag cubby & doors
    c.fill_rect(3, 19, 44, 28, wh[4])
    c.vline(3, 19, 28, wh[5])
    c.vline(17, 19, 28, cw[2])
    c.vline(32, 19, 28, cw[2])
    # Door handles on left & middle bays
    c.vline(15, 21, 24, st[3])
    c.vline(19, 21, 24, st[3])
    # Open cubby on right bay holding stacked plastic bags & paper napkins
    c.fill_rect(34, 20, 42, 26, kr[2])
    c.fill_rect(35, 23, 38, 25, wh[6])
    c.fill_rect(39, 22, 41, 25, cr[4])
    # Green/Orange self-service instruction sticker on left door
    c.fill_rect(6, 21, 13, 24, gr[3])
    c.hline(7, 12, 22, wh[6])
    c.hline(3, 44, 28, st[2])

    # --- Dual Commercial 1500W Microwaves (x=3..16 and x=18..31, y=4..15) ---
    for idx, mx in enumerate((3, 18)):
        c.stroke_rect(mx, 4, mx + 13, 15, kr[1])
        # 4px deep 3/4 stainless top plane (y=4..7)
        c.fill_rect(mx + 1, 5, mx + 12, 7, st[4])
        c.hline(mx + 1, mx + 12, 4, st[6])
        # Orange "1500W" commercial konbini label strip + top air vents
        c.hline(mx + 2, mx + 6, 6, or_[4])
        c.set(mx + 9, 6, st[2])
        c.set(mx + 11, 6, st[2])
        c.hline(mx + 1, mx + 12, 8, wh[6])  # bright front brow

        # Microwave Front (y=9..15): Window on left + preset keypad on right
        c.fill_rect(mx + 1, 9, mx + 12, 14, wh[5])
        # Window (x=mx+2..mx+8, y=10..13)
        if idx == 0:
            # Active warm orange interior glow in microwave #1!
            c.stroke_rect(mx + 2, 9, mx + 9, 14, kr[1])
            c.fill_rect(mx + 3, 10, mx + 8, 13, or_[3])
            c.hline(mx + 4, mx + 7, 11, yl[5])
            c.hline(mx + 4, mx + 7, 12, wh[6])  # bento inside
        else:
            # Idle dark tinted glass with diagonal sheen in microwave #2
            c.stroke_rect(mx + 2, 9, mx + 9, 14, kr[1])
            c.fill_rect(mx + 3, 10, mx + 8, 13, kr[0])
            c.set(mx + 4, 11, gl[4])
            c.set(mx + 5, 10, gl[5])
        # Door pull handle
        c.vline(mx + 9, 10, 13, st[4])
        # Commercial preset number buttons (1, 2, 3, Start)
        c.set(mx + 11, 10, gr[4])
        c.set(mx + 11, 11, or_[4])
        c.set(mx + 11, 12, bl[4])
        c.set(mx + 11, 13, rd[4])

    # --- Hot-Water Kettle Dispenser for Cup Ramen (x=33..39, y=4..15) ---
    c.stroke_rect(33, 4, 39, 15, st[1])
    # 4px oval/rounded 3/4 top lid (y=4..7) with silver push-pump circle
    c.fill_rect(34, 4, 38, 7, wh[5])
    c.hline(34, 38, 4, wh[6])
    c.fill_rect(35, 5, 37, 6, st[4])  # push dispense button
    c.hline(34, 38, 8, wh[6])
    # Cylindrical white kettle front with vertical blue water-level gauge & "98C" red LED
    c.fill_rect(34, 9, 38, 14, wh[4])
    c.vline(34, 9, 14, wh[6])
    c.vline(36, 10, 13, bl[4])        # water sight gauge
    c.set(37, 9, rd[4])               # hot boil lamp
    c.set(35, 9, kr[1])               # spout

    # --- Disposable Chopsticks, Spoons & Condiment Caddy (x=40..44, y=7..15) ---
    c.fill_rect(40, 10, 44, 15, wd[2])
    c.stroke_rect(40, 10, 44, 15, wd[0])
    c.hline(41, 43, 10, cd[4])
    # Upright paper-wrapped waribashi chopsticks & white plastic spoons
    c.vline(41, 7, 11, cr[6])
    c.vline(42, 6, 11, wh[6])
    c.set(41, 8, gr[3])               # green paper wrapper band
    c.vline(43, 8, 11, yl[4])         # condiment / soy-sauce / shichimi packets
    c.set(43, 12, rd[4])

    c.save("jp-j14-konbini-microwave")


# ==============================================================================
# 9. jp-j14-konbini-eatin-bar (4x2 = 64x32, Class B)
# Bright wood-grain convenience-store window eat-in bar with three high stools,
# power outlets, iced coffee cup and bento tray. NO people.
# ==============================================================================
def gen_konbini_eatin_bar() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    gr = P["green"]
    md = P["midori"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gl = P["glass"]
    fl = P["foliage"]

    # Contact shadows under counter side legs & 3 stools
    c.drop_shadow(4, 26, 61, 28)
    for sx in (13, 32, 51):
        c.drop_shadow(sx - 4, 28, sx + 6, 30)

    # --- Rear Window-Sill Power Outlet Backsplash Rail (x=2..61, y=4..8) ---
    c.stroke_rect(2, 4, 61, 8, dw[1])
    c.hline(3, 60, 5, cd[6])      # 2px slim top cap of backsplash
    c.fill_rect(3, 6, 60, 8, wh[4])
    # 3 AC/USB charging outlet plates + green Free Wi-Fi badges
    for ox in (11, 30, 49):
        c.fill_rect(ox, 6, ox + 4, 7, wh[6])
        c.set(ox + 1, 6, kr[1])   # twin socket holes
        c.set(ox + 3, 6, kr[1])
        c.fill_rect(ox - 3, 6, ox - 2, 7, gr[4])  # Wi-Fi / USB sticker

    # --- Bright Wood-Grain Eat-In Bar Counter Top (x=2..61, y=9..17) ---
    # 7px deep rectangular 3/4 cedar plank top (y=9..15)
    c.stroke_rect(2, 8, 61, 17, dw[0])
    c.fill_rect(3, 9, 60, 15, cd[5])
    c.hline(3, 60, 9, cd[6])      # lit back bevel
    c.vline(3, 9, 15, cd[6])
    # Warm natural wood-grain horizontal plank streaks
    for gx, gy in ((6, 11), (18, 13), (24, 10), (38, 12), (45, 14), (53, 11)):
        c.hline(gx, gx + 5, gy, cd[4])
    c.hline(3, 60, 12, cd[4])
    c.hline(3, 60, 16, cd[6])     # 1px crisp front wood lip highlight
    c.hline(3, 60, 17, wd[2])     # 1px front apron / eave shadow

    # Counter Side Frame Legs & Under-Bar Footrest Stretcher (open knee space!)
    for lx in (3, 58):
        c.fill_rect(lx, 18, lx + 2, 27, kr[1])
        c.vline(lx + 1, 18, 26, kr[3])
    # Dark steel modesty bar & rear footrest pipe under counter
    c.hline(6, 57, 18, dw[1])
    c.hline(6, 57, 24, st[2])

    # --- Unmanned Props on Eat-In Counter Top ---
    # 1. Left seat: Konbini Iced Coffee Cup with Clear Dome Lid & Green Straw (x=11..14, y=7..13)
    c.fill_rect(11, 10, 14, 13, wd[1])  # dark iced coffee inside clear cup
    c.vline(11, 10, 12, gl[6])          # clear plastic reflection
    c.hline(11, 14, 9, wh[6])           # clear dome lid rim
    c.hline(12, 13, 8, gl[5])
    c.vline(13, 6, 8, gr[4])            # green konbini straw

    # 2. Center seat: Open Konbini Makunouchi Bento Box & Chopsticks (x=27..37, y=9..14)
    c.fill_rect(27, 9, 36, 14, kr[1])   # black bento outer tray
    c.stroke_rect(28, 10, 35, 13, rd[2])  # red lacquer inner divider
    # White rice compartment with red umeboshi plum in center
    c.fill_rect(28, 10, 31, 13, wh[6])
    c.set(29, 11, rd[4])
    # Golden fried karaage/tonkatsu, tamagoyaki & green broccoli side compartments
    c.fill_rect(32, 10, 33, 11, or_[4])
    c.fill_rect(34, 10, 35, 11, yl[5])
    c.fill_rect(32, 12, 33, 13, rd[4])
    c.fill_rect(34, 12, 35, 13, fl[4])
    # Wooden chopsticks resting beside bento
    c.hline(28, 35, 15, wh[6])

    # 3. Right seat: Small Napkin Holder & Green Tea Bottle (x=48..54, y=8..13)
    c.fill_rect(48, 10, 51, 13, st[4])
    c.hline(49, 50, 9, wh[6])           # white napkins
    c.fill_rect(53, 9, 54, 13, gr[3])   # PET green tea bottle
    c.hline(53, 54, 11, wh[5])          # bottle label
    c.set(53, 8, or_[4])                # bottle cap

    # --- Three Unmanned High Bar Stools in Front (cx = 13, 32, 51) ---
    for sx in (13, 32, 51):
        # Back legs (further away: higher & darker, ending at y=27)
        c.vline(sx - 3, 21, 27, kr[0])
        c.vline(sx + 3, 21, 27, kr[0])

        # Padded Square/Rounded Stool Seat Cushion (5px 3/4 top: y=16..20)
        c.stroke_rect(sx - 4, 16, sx + 4, 21, kr[0])
        c.fill_rect(sx - 3, 17, sx + 3, 19, md[4])
        c.hline(sx - 3, sx + 3, 17, md[5])  # top-left cushion highlight
        c.hline(sx - 3, sx + 3, 20, md[6])  # 1px front seat bevel
        c.hline(sx - 3, sx + 3, 21, md[2])  # seat underside rim

        # Chrome footrest ring (y=25)
        c.hline(sx - 3, sx + 3, 25, st[4])

        # Front legs (closer: brighter & lower, ending at y=29)
        c.vline(sx - 4, 21, 29, kr[0])
        c.vline(sx - 3, 21, 29, st[3])
        c.vline(sx + 3, 21, 29, st[2])
        c.vline(sx + 4, 21, 29, kr[0])

    c.save("jp-j14-konbini-eatin-bar")


# ==============================================================================
# 10. jp-j14-konbini-basket-st (2x2 = 32x32, Class B)
# Tidy stack of green-and-navy plastic Japanese convenience-store shopping
# baskets resting on a wheeled floor dolly.
# ==============================================================================
def gen_konbini_basket_st() -> None:
    c = Canvas(32, 32)
    gr = P["green"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]

    c.drop_shadow(6, 28, 28, 30)

    # --- Wheeled Stainless Floor Dolly at Base (x=5..26, y=22..29) ---
    # Rear caster wheels (higher & darker: y=26..27)
    c.fill_rect(7, 26, 8, 27, kr[1])
    c.fill_rect(23, 26, 24, 27, kr[1])

    # Tubular chrome corner guide rails rising slightly around lower basket
    c.vline(5, 19, 25, st[4])
    c.vline(26, 19, 25, st[3])
    c.set(5, 18, st[6])
    c.set(26, 18, st[5])

    # Dolly rectangular steel frame platform (y=23..26)
    c.stroke_rect(5, 23, 26, 26, kr[1])
    c.hline(6, 25, 24, st[4])
    c.hline(6, 25, 25, st[5])     # bright front chrome rail

    # Front caster wheels (closer & brighter: y=27..29)
    for wx in (6, 23):
        c.fill_rect(wx, 27, wx + 2, 29, kr[0])
        c.set(wx + 1, 27, st[5])  # chrome caster fork
        c.set(wx + 1, 28, kr[3])  # rubber wheel highlight

    # --- Lower 4 Nested Navy-Blue Konbini Baskets (x=6..25, y=16..23) ---
    c.stroke_rect(6, 16, 25, 23, nv[0])
    for idx, ry in enumerate((16, 18, 20, 22)):
        # Each nested basket rim flares 1px cleanly with bright top edge + mesh groove
        c.hline(6, 25, ry, nv[4] if idx % 2 == 0 else nv[3])
        c.set(7, ry, nv[5])
        c.hline(7, 24, ry + 1, nv[2])
        # Lattice basket slots
        for mx in range(9, 23, 3):
            c.set(mx, ry + 1, nv[0])
        # Folded white handle tips peeking at left & right sides
        c.set(8, ry, cw[4])
        c.set(23, ry, cw[3])

    # --- Upper 4 Nested Emerald-Green Konbini Baskets + Deep Open 3/4 Top Mouth ---
    # Nested green basket rims (y=11..15)
    c.stroke_rect(6, 10, 25, 15, gr[0])
    for idx, ry in enumerate((11, 13, 15)):
        c.hline(6, 25, ry, gr[4])
        c.set(7, ry, gr[5])
        if ry + 1 <= 15:
            c.hline(7, 24, ry + 1, gr[2])
            for mx in range(9, 23, 3):
                c.set(mx, ry + 1, gr[0])

    # Topmost Open Basket 3/4 Rectangular Mouth (x=6..25, y=3..10: 8px deep 3/4 top!)
    c.stroke_rect(6, 3, 25, 10, gr[0])
    # Thick plastic outer rim ring
    c.stroke_rect(7, 4, 24, 9, gr[4])
    c.hline(7, 24, 4, gr[5])      # bright back-top rim
    c.vline(7, 4, 9, gr[5])       # lit left rim

    # Hollow interior of top basket showing mesh inner walls & bottom grid (x=8..23, y=5..8)
    c.fill_rect(8, 5, 23, 8, gr[1])
    c.hline(8, 23, 5, gr[0])      # inner rear lip shadow
    for gx in range(9, 23, 2):
        for gy in (6, 8):
            c.set(gx, gy, gr[2])  # molded bottom diamond mesh

    # Twin Folding White Plastic Carry Handles resting inward on left & right!
    # Left handle folded inward
    c.vline(9, 4, 8, wh[6])
    c.hline(10, 12, 5, wh[5])
    c.hline(10, 12, 8, wh[5])
    c.vline(12, 5, 8, cw[4])
    # Right handle folded inward
    c.vline(22, 4, 8, wh[5])
    c.hline(19, 21, 5, wh[6])
    c.hline(19, 21, 8, cw[4])
    c.vline(19, 5, 8, wh[5])

    # Bright front rim lip of topmost basket (y=9..10)
    c.hline(7, 24, 9, gr[5])
    c.hline(8, 12, 9, wh[6])      # front brand/size white label plate on top basket!
    c.hline(7, 24, 10, gr[2])

    c.save("jp-j14-konbini-basket-st")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-konbini-register", 4, 2, "B"),
    ("jp-j14-konbini-hot-snack", 3, 2, "B"),
    ("jp-j14-konbini-nikuman", 2, 2, "B"),
    ("jp-j14-konbini-oden-case", 3, 2, "B"),
    ("jp-j14-konbini-coffee-mc", 3, 2, "B"),
    ("jp-j14-konbini-copy-fax", 3, 3, "A"),
    ("jp-j14-konbini-atm-booth", 3, 3, "A"),
    ("jp-j14-konbini-microwave", 3, 2, "B"),
    ("jp-j14-konbini-eatin-bar", 4, 2, "B"),
    ("jp-j14-konbini-basket-st", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Daily Infra - Batch j14_b01 Konbini Counter, Hot Snack, Coffee, Oden & Kiosks (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 14 + (224 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_konbini_register()
    gen_konbini_hot_snack()
    gen_konbini_nikuman()
    gen_konbini_oden_case()
    gen_konbini_coffee_mc()
    gen_konbini_copy_fax()
    gen_konbini_atm_booth()
    gen_konbini_microwave()
    gen_konbini_eatin_bar()
    gen_konbini_basket_st()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
