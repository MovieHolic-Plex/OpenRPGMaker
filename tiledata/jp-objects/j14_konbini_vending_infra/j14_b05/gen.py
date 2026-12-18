#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J14 Japanese Konbini, Vending & Daily Infra — Batch j14_b05
(코인런드리(무인빨래방)·세탁소 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned coin laundry, waiting bench, dry-cleaning counter)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B rules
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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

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
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def drop_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA | None = None) -> None:
        sh = c if c is not None else P["pavement"][0]
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, sh)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


def draw_drum_porthole(
    c: Canvas,
    cx: int,
    cy: int,
    r_outer: float,
    r_glass: float,
    mode: str = "wash_cyan",
) -> None:
    """Draw a crisp circular commercial washer/dryer drum door with brushed chrome rim & interior."""
    st = P["steel"]
    kr = P["kuro"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    or_ = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    bl = P["blue"]
    cr = P["cream"]

    x0 = int(math.floor(cx - r_outer - 1))
    x1 = int(math.ceil(cx + r_outer + 1))
    y0 = int(math.floor(cy - r_outer - 1))
    y1 = int(math.ceil(cy + r_outer + 1))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            dist = math.hypot(dx, dy)
            if dist <= r_outer:
                if dist > r_outer - 1.05:
                    # Outer gasket / bevel outline
                    c.set(x, y, st[1] if (dx + dy > 0) else st[2])
                elif dist > r_glass + 0.9:
                    # Brushed chrome frame ring (lit top-left, shaded bottom-right)
                    if dx + dy < -2:
                        c.set(x, y, st[6])
                    elif dx + dy < 2:
                        c.set(x, y, st[5])
                    else:
                        c.set(x, y, st[3])
                elif dist > r_glass:
                    # Inner dark rubber door seal
                    c.set(x, y, kr[1])
                else:
                    # Interior drum cavity visible behind curved glass
                    if mode == "wash_cyan":
                        if dy < -1:
                            # Upper perforated stainless drum shadow
                            col = gl[2] if ((x + y) % 2 == 0) else st[2]
                            c.set(x, y, col)
                        elif dy <= 1:
                            # Foamy white suds crest line
                            c.set(x, y, wh[6] if ((x + cy) % 2 == 0) else tl[5])
                        else:
                            # Sloshing bright cyan wash water
                            c.set(x, y, tl[4] if (dy < 3) else tl[3])
                    elif mode == "wash_spin":
                        if dy < -1:
                            c.set(x, y, gl[2] if ((x + y) % 2 == 0) else st[3])
                        else:
                            # Tumbling pastel clothes + soapy foam
                            if dx < -1:
                                c.set(x, y, pk[4])
                            elif dx > 1:
                                c.set(x, y, bl[4])
                            else:
                                c.set(x, y, wh[6])
                            if dy == 0:
                                c.set(x, y, wh[5])
                    elif mode == "dryer_warm":
                        # Warm gas-heated honeycomb drum with tumbling cream/orange towels
                        if dy < -1:
                            c.set(x, y, kr[2] if ((x + y) % 2 == 0) else or_[1])
                        elif dy <= 1:
                            c.set(x, y, cr[5] if (dx <= 0) else or_[4])
                        else:
                            c.set(x, y, or_[3] if ((x + y) % 2 == 0) else yl[4])
                    elif mode == "dryer_pastel":
                        if dy < -1:
                            c.set(x, y, kr[2] if ((x + y) % 2 == 0) else st[2])
                        else:
                            if dx < 0:
                                c.set(x, y, pk[5] if dy == 0 else pk[4])
                            else:
                                c.set(x, y, cr[6] if dy <= 1 else yl[4])

    # Crisp curved glass reflection highlight at top-left of porthole
    gx = cx - int(r_glass * 0.45)
    gy = cy - int(r_glass * 0.45)
    c.set(gx, gy, wh[6])
    c.set(gx + 1, gy, wh[6])
    c.set(gx, gy + 1, gl[6])

    # Sturdy right-side door latch handle & left hinge block
    hx = cx + int(round(r_outer))
    c.vline(hx, cy - 1, cy + 1, kr[1])
    c.vline(hx - 1, cy - 1, cy + 1, st[6])
    lx = cx - int(round(r_outer))
    c.vline(lx, cy - 1, cy + 1, st[3])


def draw_glyph_3x5(c: Canvas, x: int, y: int, ch: str, fg: RGBA, sh: RGBA | None = None) -> None:
    """Crisp 3x5 bitmap glyphs for authentic signage ('24H LAUNDRY')."""
    glyphs: dict[str, list[tuple[int, int]]] = {
        "2": [(0, 0), (1, 0), (2, 0), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (0, 4), (1, 4), (2, 4)],
        "4": [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (2, 3), (2, 4)],
        "H": [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        "L": [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 4), (2, 4)],
        "A": [(1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        "U": [(0, 0), (2, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)],
        "N": [(0, 0), (2, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        "D": [(0, 0), (1, 0), (0, 1), (2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4)],
        "R": [(0, 0), (1, 0), (0, 1), (2, 1), (0, 2), (1, 2), (0, 3), (2, 3), (0, 4), (2, 4)],
        "Y": [(0, 0), (2, 0), (0, 1), (2, 1), (1, 2), (1, 3), (1, 4)],
    }
    pts = glyphs.get(ch, [])
    if sh is not None:
        for dx, dy in pts:
            c.set(x + dx + 1, y + dy + 1, sh)
    for dx, dy in pts:
        c.set(x + dx, y + dy, fg)


# ==============================================================================
# 1. jp-j14-laundry-wash-row (4x3 = 64x48, Class A)
# Clean bright white-and-cyan Japanese 24-hour coin-laundry wall bank of three
# stainless front-loading drum washing machines.
# ==============================================================================
def gen_laundry_wash_row() -> None:
    c = Canvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    tl = P["teal"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]

    # Bottom-right contact shadow
    c.drop_shadow(4, 44, 62, 46)

    # Outer cabinet bank silhouette (x=2..60, y=3..44)
    c.stroke_rect(2, 3, 60, 44, cw[0])

    # --- Class A 7px Deep 3/4 Top Counter Deck (y=3..9) ---
    c.fill_rect(3, 4, 59, 9, wh[5])
    # Cyan/Teal rear backsplash trim along back edge (y=3..4)
    c.hline(3, 59, 3, tl[2])
    c.hline(3, 59, 4, tl[4])
    c.hline(3, 59, 5, wh[6])
    c.vline(3, 5, 9, wh[6])
    c.vline(59, 5, 9, cw[3])

    # Unit bay seam grooves on 3/4 top surface + recessed softener/detergent hatches
    for sx in (21, 41):
        c.vline(sx, 4, 9, cw[3])
        c.vline(sx + 1, 5, 9, wh[6])
    for hx in (6, 25, 45):
        # Small top detergent hatch lid on each washer top
        c.fill_rect(hx, 6, hx + 5, 8, cw[4])
        c.hline(hx, hx + 5, 6, wh[6])
        c.hline(hx + 1, hx + 4, 8, cw[2])

    # Crisp 1px bright front brow + 1px under-brow eave shadow
    c.hline(3, 59, 10, wh[6])
    c.hline(3, 59, 11, cw[2])

    # --- Three Commercial Washer Bays: (3..20), (22..40), (42..59) ---
    bays = [
        (3, 20, 12, "wash_cyan", bl[4], "12k"),
        (22, 40, 31, "wash_spin", tl[4], "17k"),
        (42, 59, 50, "wash_cyan", or_[4], "22k"),
    ]
    for bx0, bx1, cx, drum_mode, badge_c, _cap in bays:
        # Cyan-and-white upper control fascia (y=12..18)
        c.fill_rect(bx0, 12, bx1, 15, tl[4])
        c.hline(bx0, bx1, 12, tl[5])
        c.hline(bx0, bx1, 15, tl[3])
        c.fill_rect(bx0, 16, bx1, 18, cw[5])
        c.hline(bx0, bx1, 18, cw[2])

        # Left capacity pill badge (12kg / 17kg / 22kg color-coded)
        c.fill_rect(bx0 + 1, 13, bx0 + 5, 15, badge_c)
        c.hline(bx0 + 2, bx0 + 4, 14, wh[6])

        # Center dark digital timer window + glowing green/yellow LED digits
        c.fill_rect(bx0 + 7, 13, bx0 + 11, 15, kr[0])
        c.set(bx0 + 8, 14, gr[5])
        c.set(bx0 + 10, 14, gr[5])

        # Course indicator lights on white sub-strip (y=17)
        c.set(bx0 + 2, 17, tl[4])
        c.set(bx0 + 4, 17, bl[4])
        c.set(bx0 + 6, 17, yl[4])

        # Right-side 100-yen coin slot block extending across fascia (x=bx1-4..bx1-1, y=13..17)
        c.fill_rect(bx1 - 4, 13, bx1 - 1, 17, st[4])
        c.hline(bx1 - 4, bx1 - 1, 13, st[6])
        c.vline(bx1 - 3, 14, 15, kr[0])   # coin slot slit
        c.set(bx1 - 2, 16, rd[4])         # red coin-return / price dot

        # Main Stainless & Clean White Lower Front Body (y=19..41)
        # Brushed stainless upper accent + bright white enamel lower cabinet
        c.fill_rect(bx0, 19, bx1, 22, cw[4])
        c.fill_rect(bx0, 23, bx1, 41, wh[5])
        c.vline(bx0, 19, 41, wh[6])
        c.vline(bx1, 19, 41, cw[3])
        # Subtle cyan horizontal stripe wrap at mid-waist (y=29..31) behind drum door
        c.hline(bx0, bx1, 29, tl[5])
        c.hline(bx0, bx1, 30, gl[5])
        c.hline(bx0, bx1, 31, cw[4])

        # Large Round Stainless Front-Loading Drum Door (cy=30, outer r=7.3, glass r=5.0)
        draw_drum_porthole(c, cx, 30, 7.3, 4.9, mode=drum_mode)

        # Lower drain-filter access panel & recessed dark kick plinth (y=41..44)
        c.hline(bx0, bx1, 41, cw[2])
        c.fill_rect(bx0, 42, bx1, 43, st[2])
        c.fill_rect(bx0 + 2, 42, bx0 + 5, 43, st[3])  # filter hatch
        c.hline(bx0, bx1, 44, kr[1])

    # Vertical cabinet divider seams between the 3 machines
    for sx in (21, 41):
        c.vline(sx, 11, 44, st[2])

    c.save("jp-j14-laundry-wash-row")


# ==============================================================================
# 2. jp-j14-laundry-dryer-2t (4x3 = 64x48, Class A)
# Tall twin-stack stainless-and-cream commercial gas tumble dryers with large
# round glass doors and red coin slots.
# ==============================================================================
def gen_laundry_dryer_2t() -> None:
    c = Canvas(64, 48)
    st = P["steel"]
    kr = P["kuro"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    gr = P["green"]

    # Bottom-right contact shadow
    c.drop_shadow(5, 44, 62, 46)

    # Outer twin-column double-deck gas dryer bank (x=3..59, y=1..44)
    c.stroke_rect(3, 1, 59, 44, st[1])

    # --- Class A 6px Deep 3/4 Top Stainless & Exhaust Roof Deck (y=1..6) ---
    c.fill_rect(4, 2, 58, 6, st[4])
    c.hline(4, 58, 1, st[2])
    c.hline(4, 58, 2, st[6])
    c.vline(4, 2, 6, st[5])
    c.vline(58, 2, 6, st[2])
    c.vline(31, 2, 6, st[2])
    c.vline(32, 2, 6, st[5])

    # Twin circular gas exhaust duct collars on 3/4 roof deck
    for dx in (14, 42):
        c.fill_rect(dx, 3, dx + 7, 5, st[2])
        c.hline(dx + 1, dx + 6, 3, st[5])
        c.hline(dx + 1, dx + 6, 4, kr[2])

    # Crisp 1px front roof ridge + 1px under-lip shadow
    c.hline(4, 58, 7, cr[6])
    c.hline(4, 58, 8, st[2])

    # --- Two Side-by-Side Twin-Stack Towers: Left (4..30), Right (32..58) ---
    towers = [
        (4, 30, 13, "dryer_warm", "dryer_pastel"),
        (32, 58, 41, "dryer_pastel", "dryer_warm"),
    ]
    for tx0, tx1, dcx, top_mode, bot_mode in towers:
        # Warm cream enamel cabinet panels (y=9..40) framed by brushed stainless trim
        c.fill_rect(tx0, 9, tx1, 40, cr[5])
        c.vline(tx0, 9, 40, cr[6])
        c.vline(tx1, 9, 40, cr[3])

        # Right-hand brushed stainless coin & control vertical strip (x=tx1-6..tx1)
        cx0 = tx1 - 6
        c.fill_rect(cx0, 9, tx1, 40, st[4])
        c.vline(cx0, 9, 40, st[2])
        c.vline(cx0 + 1, 9, 40, st[5])

        # --- UPPER DRYER TIER (y=9..23) ---
        # Top warm-orange gas dryer instruction ribbon above drum
        c.hline(tx0 + 1, cx0 - 1, 9, or_[4])
        # Large round glass tumble drum door (cy=16, r_outer=6.2, r_glass=4.1)
        draw_drum_porthole(c, dcx, 16, 6.2, 4.1, mode=top_mode)

        # Upper dryer control column: temp selector LEDs + prominent RED 100-yen coin box
        c.fill_rect(cx0 + 2, 10, tx1 - 1, 12, kr[0])   # digital timer LED
        c.set(cx0 + 3, 11, or_[5])
        c.set(cx0 + 4, 11, gr[5])
        # High/Med/Low temp dots
        c.set(cx0 + 2, 14, rd[4])
        c.set(cx0 + 3, 14, or_[4])
        c.set(cx0 + 4, 14, bl[4])
        # Red commercial coin slot cartridge (y=16..21)
        c.fill_rect(cx0 + 2, 16, tx1 - 1, 21, rd[3])
        c.hline(cx0 + 2, tx1 - 1, 16, rd[4])
        c.vline(cx0 + 3, 17, 19, kr[0])                # 100-yen coin slit
        c.set(cx0 + 4, 20, wh[6])                      # coin return button

        # --- MIDDLE STAINLESS DIVIDER BELT (y=24..25) ---
        c.hline(tx0, tx1, 24, st[2])
        c.hline(tx0, tx1, 25, st[5])
        # Tiny red/yellow '8min 100¥ / 高温注意' warning plate on divider
        c.hline(tx0 + 3, tx0 + 9, 24, rd[4])
        c.hline(tx0 + 11, tx0 + 15, 24, yl[5])

        # --- LOWER DRYER TIER (y=26..40) ---
        draw_drum_porthole(c, dcx, 33, 6.2, 4.1, mode=bot_mode)

        # Lower dryer control column + RED coin slot cartridge
        c.fill_rect(cx0 + 2, 27, tx1 - 1, 29, kr[0])
        c.set(cx0 + 3, 28, or_[5])
        c.set(cx0 + 4, 28, yl[5])
        c.set(cx0 + 2, 31, rd[4])
        c.set(cx0 + 3, 31, or_[4])
        c.set(cx0 + 4, 31, bl[4])
        c.fill_rect(cx0 + 2, 33, tx1 - 1, 38, rd[3])
        c.hline(cx0 + 2, tx1 - 1, 33, rd[4])
        c.vline(cx0 + 3, 34, 36, kr[0])
        c.set(cx0 + 4, 37, wh[6])

        # --- LOWER STAINLESS LINT DRAWER & GAS AIR-INTAKE LOUVERS (y=41..43) ---
        c.fill_rect(tx0, 41, tx1, 43, st[3])
        c.hline(tx0, tx1, 41, st[5])
        for lx in range(tx0 + 2, tx1 - 2, 3):
            c.hline(lx, lx + 1, 42, kr[1])
            c.hline(lx, lx + 1, 43, st[2])

    # Center vertical tower divider seam (x=31)
    c.vline(31, 8, 44, kr[1])

    c.save("jp-j14-laundry-dryer-2t")


# ==============================================================================
# 3. jp-j14-laundry-sneaker (2x3 = 32x48, Class A)
# Compact sky-blue Japanese coin-laundry stacked sneaker washer and dedicated
# shoe dryer unit with spiral brush graphic.
# ==============================================================================
def gen_laundry_sneaker() -> None:
    c = Canvas(32, 48)
    bl = P["blue"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    cr = P["cream"]
    gl = P["glass"]

    # Bottom-right contact shadow
    c.drop_shadow(6, 43, 28, 46)

    # Outer stacked sneaker-laundry frame (x=4..26, y=3..44)
    c.stroke_rect(4, 3, 26, 44, bl[1])

    # --- Class A 6px Deep 3/4 Sky-Blue Top Cap (y=3..8) ---
    c.fill_rect(5, 4, 25, 8, bl[4])
    c.hline(5, 25, 3, bl[2])
    c.hline(5, 25, 4, bl[5])
    c.vline(5, 4, 8, bl[5])
    c.vline(25, 4, 8, bl[3])
    # Top warm-air exhaust vent slot on roof
    c.fill_rect(9, 5, 18, 7, st[3])
    c.hline(10, 17, 6, kr[2])
    # Crisp 1px front brow + 1px eave shadow
    c.hline(5, 25, 9, wh[6])
    c.hline(5, 25, 10, bl[2])

    # --- Sky-Blue Header Marquee ('くつ / SNEAKER', y=11..14) ---
    c.fill_rect(5, 11, 25, 14, bl[3])
    # Tiny crisp white sneaker icon on left (x=6..11, y=12..13)
    c.hline(7, 8, 12, wh[6])
    c.hline(6, 10, 13, wh[6])
    c.set(10, 12, yl[5])
    # White label dashes ('スニーカー') on right
    for lx in (13, 16, 19, 22):
        c.hline(lx, lx + 1, 12, wh[6])
        c.set(lx, 13, bl[5])

    # --- UPPER CHAMBER: Dedicated Twin-Nozzle Shoe Dryer (y=15..26) ---
    c.fill_rect(5, 15, 25, 26, wh[5])
    c.vline(5, 15, 26, wh[6])
    # Clear acrylic viewing window into warm drying box (x=6..19, y=16..24)
    c.stroke_rect(6, 16, 19, 24, cw[2])
    c.fill_rect(7, 17, 18, 23, cr[5])
    c.hline(7, 18, 17, yl[5])            # warm heater glow at top
    # Twin angled shoe-hanger air prongs inside chamber (left & right pair)
    for px in (9, 11, 14, 16):
        c.vline(px, 19, 22, st[3])
        c.set(px, 18, bl[4])             # blue rubber shoe-holder tips
    # Diagonal acrylic reflection streak
    c.set(8, 18, wh[6])
    c.set(9, 17, wh[6])
    c.hline(6, 19, 25, cw[3])

    # Right control strip on shoe dryer (x=21..25, y=16..25)
    c.fill_rect(21, 16, 24, 25, cw[4])
    c.fill_rect(22, 17, 23, 18, or_[4])  # timer knob
    # Red 100-yen coin slot
    c.fill_rect(21, 20, 24, 24, rd[3])
    c.vline(22, 21, 23, kr[0])
    c.set(23, 21, wh[6])

    # --- MID STEP / WASHER TOP BEVEL LEDGE (y=27..28) ---
    c.hline(4, 26, 27, bl[2])
    c.hline(5, 25, 28, wh[6])

    # --- LOWER UNIT: Sky-Blue & White Sneaker Washer with Spiral Brush Graphic (y=29..42) ---
    c.fill_rect(5, 29, 25, 42, wh[5])
    c.vline(5, 29, 42, wh[6])
    c.vline(25, 29, 42, cw[3])
    # Sky-blue lower skirt band (y=39..42)
    c.fill_rect(5, 39, 25, 42, bl[4])
    c.hline(5, 25, 39, bl[5])

    # Lower Washer Right-Side 200-yen Coin Mech (x=21..24, y=30..36)
    c.fill_rect(21, 30, 24, 36, cw[4])
    c.fill_rect(21, 32, 24, 36, rd[3])
    c.vline(22, 33, 35, kr[0])
    c.set(22, 30, bl[3])

    # Iconic Circular Spiral-Brush Decal Graphic on Front Panel (cx=13, cy=35, r=5)
    c.fill_ellipse(13, 35, 5.2, 5.2, bl[5])
    c.fill_ellipse(13, 35, 4.2, 4.2, wh[6])
    # Four dynamic swirling cyan/blue brush arms radiating around yellow hub
    spiral_arms = [
        [(13, 32), (15, 32), (16, 33)],
        [(16, 35), (16, 37), (15, 38)],
        [(13, 38), (11, 38), (10, 37)],
        [(10, 35), (10, 33), (11, 32)],
    ]
    for arm in spiral_arms:
        c.set(arm[0][0], arm[0][1], bl[4])
        c.set(arm[1][0], arm[1][1], tl[4])
        c.set(arm[2][0], arm[2][1], bl[3])
    # Bright yellow central brush rotor hub + sparkling bubble accents
    c.fill_rect(12, 34, 14, 36, yl[4])
    c.set(13, 35, yl[5])
    c.set(8, 31, gl[5])
    c.set(18, 31, tl[5])

    # Recessed dark steel base plinth & rubber feet (y=43..44)
    c.fill_rect(5, 43, 25, 44, st[2])
    c.hline(4, 26, 44, kr[1])

    c.save("jp-j14-laundry-sneaker")


# ==============================================================================
# 4. jp-j14-laundry-fold-tbl (4x2 = 64x32, Class B)
# Wide pale-wood coin-laundry folding table holding a neatly folded stack of
# pastel towels and two round plastic laundry baskets.
# ==============================================================================
def gen_laundry_fold_tbl() -> None:
    c = Canvas(64, 32)
    cd = P["cedar"]
    cr = P["cream"]
    wd = P["wood"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    bl = P["blue"]
    pk = P["pink"]
    yl = P["yellow"]

    # Ground contact shadow beneath table frame
    c.drop_shadow(5, 27, 61, 30)

    # --- Under-Table Powder-Coated Steel Frame, Rear Legs, Lower Shelf & Front Legs ---
    # Rear inset legs (darker for 3/4 depth: x=7..8 and x=55..56, y=19..26)
    for rx in (7, 55):
        c.vline(rx, 19, 26, st[2])
        c.vline(rx + 1, 19, 26, st[1])

    # Lower wire/slat bag shelf connecting legs (x=6..57, y=24..25)
    c.hline(6, 57, 24, st[4])
    c.hline(6, 57, 25, st[2])
    for gx in range(10, 55, 5):
        c.set(gx, 24, st[5])

    # Front steel legs (brighter & lower: x=4..5, x=31..32 center brace, x=58..59, y=19..29)
    for fx in (4, 58):
        c.vline(fx, 19, 28, st[5])
        c.vline(fx + 1, 19, 28, st[3])
        c.hline(fx, fx + 1, 29, kr[1])   # dark leveling glide

    # --- Class B Wide Pale-Wood Folding Tabletop (x=2..60, y=8..19) ---
    # 9px deep 3/4 pale natural birch/cedar tabletop (y=8..16)
    c.stroke_rect(2, 8, 60, 19, wd[2])
    c.fill_rect(3, 9, 59, 16, cd[5])
    c.hline(3, 59, 8, wd[2])
    c.hline(3, 59, 9, cd[6])             # sunlit back-top bevel
    c.vline(3, 9, 16, cd[6])             # sunlit left bevel
    c.vline(59, 9, 16, cd[4])

    # Subtle horizontal pale-wood plank grain lines
    for gx, gy in ((8, 11), (22, 10), (38, 12), (14, 14), (47, 15)):
        c.hline(gx, gx + 6, gy, cd[4])
        c.hline(gx + 2, gx + 5, gy + 1, cd[6])

    # Crisp 1px front tabletop edge highlight (y=17) + 2px apron skirt (y=18..19) + 1px shadow (y=20)
    c.hline(3, 59, 17, cr[5])
    c.hline(3, 59, 18, cd[3])
    c.hline(3, 59, 19, wd[2])
    c.hline(4, 59, 20, st[2])

    # ==========================================================================
    # Tabletop Props: Two Round Plastic Baskets + Neatly Folded Pastel Towels
    # ==========================================================================

    # --- 1. Left Round Mint-Cyan Perforated Plastic Laundry Basket (x=6..19, y=3..14) ---
    # Basket contact shadow on wood
    c.hline(8, 19, 14, cd[3])
    c.set(20, 13, cd[3])
    # tapered round plastic basket body (y=7..13)
    for dy, (lx, rx) in enumerate([(6, 19), (6, 19), (7, 18), (7, 18), (7, 18), (8, 17), (9, 16)]):
        yy = 7 + dy
        c.hline(lx, rx, yy, tl[4])
        c.set(lx, yy, tl[2])
        c.set(lx + 1, yy, tl[5])
        c.set(rx - 1, yy, tl[3])
        c.set(rx, yy, tl[1])
    # Breathable plastic dot perforations across front wall
    for py in (9, 11):
        for px in (10, 12, 14, 16):
            c.set(px, py, tl[1])
    # 4px 3/4 elliptical basket rim & fluffy clean white laundry mound inside (y=3..8)
    c.fill_ellipse(12.5, 6.5, 6.5, 2.3, tl[5])
    c.fill_ellipse(12.5, 6.5, 5.2, 1.5, tl[2])
    # Fluffy washed white & sky-blue clothes peeking above basket rim
    c.fill_ellipse(12.5, 5.2, 4.4, 2.0, wh[5])
    c.hline(10, 14, 4, wh[6])
    c.hline(12, 15, 5, bl[5])
    c.hline(9, 16, 8, tl[5])             # front basket rim lip passing in front of laundry
    # Side arched basket carry handles
    c.vline(6, 5, 6, tl[5])
    c.vline(19, 5, 6, tl[4])

    # --- 2. Center Neatly Folded Stacks of Pastel Towels (x=23..41, y=3..15) ---
    # Contact shadow on tabletop
    c.hline(24, 42, 15, cd[3])

    # Main 3-tier folded bath towel stack (x=23..33, y=3..14)
    # Bottom towel: Pastel Pink (y=11..14)
    c.fill_rect(23, 11, 33, 14, pk[4])
    c.hline(23, 33, 11, pk[5])
    c.hline(24, 32, 13, pk[2])           # folded towel horizontal crease
    c.vline(23, 11, 14, pk[2])
    c.vline(33, 11, 14, pk[2])
    # Middle towel: Warm Butter-Cream Yellow (y=8..10)
    c.fill_rect(23, 8, 33, 10, cr[6])
    c.hline(24, 32, 9, yl[4])            # folded towel layer crease
    c.vline(23, 8, 10, cr[3])
    c.vline(33, 8, 10, cr[3])
    # Top towel: Pastel Sky-Blue with 4px 3/4 top cloth face (y=3..7)
    c.stroke_rect(23, 3, 33, 7, bl[2])
    c.fill_rect(24, 4, 32, 6, bl[5])     # 3/4 top surface of folded towel
    c.hline(24, 32, 6, wh[6])            # soft front fold highlight
    c.hline(24, 32, 7, bl[4])

    # Secondary smaller stack of crisp white & mint hand towels (x=35..41, y=7..14)
    c.fill_rect(35, 11, 41, 14, tl[4])
    c.hline(36, 40, 13, tl[2])
    c.stroke_rect(35, 7, 41, 11, cw[2])
    c.fill_rect(36, 8, 40, 9, wh[6])     # 3/4 top of white hand towel
    c.hline(36, 40, 10, cw[4])

    # --- 3. Right Round White/Coolwhite Plastic Laundry Basket (x=45..57, y=5..15) ---
    c.hline(47, 57, 15, cd[3])
    for dy, (lx, rx) in enumerate([(45, 57), (45, 57), (46, 56), (46, 56), (46, 56), (47, 55), (48, 54)]):
        yy = 8 + dy
        c.hline(lx, rx, yy, cw[4])
        c.set(lx, yy, cw[1])
        c.set(lx + 1, yy, wh[6])
        c.set(rx - 1, yy, cw[3])
        c.set(rx, yy, cw[1])
    # Perforation holes on white basket
    for py in (10, 12):
        for px in (49, 51, 53):
            c.set(px, py, cw[1])
    # 4px 3/4 open elliptical basket mouth showing dark/shaded hollow interior + coral sock/cloth
    c.fill_ellipse(51.0, 7.5, 6.0, 2.3, wh[6])
    c.fill_ellipse(51.0, 7.5, 4.7, 1.5, cw[2])
    c.hline(50, 53, 7, pk[4])            # folded pastel pink cloth resting inside basket
    c.hline(47, 55, 9, wh[6])            # crisp front rim arc
    # Basket side handles (sky-blue accent handles!)
    c.vline(45, 6, 7, bl[4])
    c.vline(57, 6, 7, bl[3])

    c.save("jp-j14-laundry-fold-tbl")


# ==============================================================================
# 5. jp-j14-laundry-change-m (2x3 = 32x48, Class A)
# Wall-mounted mint-and-white Japanese coin-laundry 1000-yen bill changer and
# boxed detergent packet dispenser.
# ==============================================================================
def gen_laundry_change_m() -> None:
    c = Canvas(32, 48)
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    bl = P["blue"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]

    # Ground/wall-skirt contact shadow
    c.drop_shadow(6, 43, 28, 46)

    # Lower wall-mount steel bracket & conduit support skirt (x=7..24, y=39..44)
    c.fill_rect(7, 39, 24, 43, st[2])
    c.vline(8, 39, 43, st[4])
    c.vline(23, 39, 43, kr[1])
    # Twin armored steel electrical conduit pipes descending from wall box
    for px in (11, 20):
        c.vline(px, 39, 44, st[4])
        c.vline(px + 1, 39, 44, st[1])
    c.hline(7, 24, 44, kr[1])

    # --- Main Wall-Mounted Mint & White Twin Utility Cabinet (x=3..28, y=4..39, Class A) ---
    c.stroke_rect(3, 4, 28, 39, tl[1])

    # Class A 6px Deep 3/4 Top Steel Housing (y=4..9)
    c.fill_rect(4, 5, 27, 9, tl[4])
    c.hline(4, 27, 4, tl[2])
    c.hline(4, 27, 5, tl[5])             # top-left lit mint bevel
    c.vline(4, 5, 9, tl[5])
    c.vline(27, 5, 9, tl[3])
    c.vline(15, 5, 9, tl[2])             # center split seam between changer & dispenser
    c.vline(16, 5, 9, tl[5])
    # Top security keylocks on both lids
    c.set(9, 7, st[6])
    c.set(21, 7, st[6])

    # Crisp 1px front brow + 1px under-brow shadow
    c.hline(4, 27, 10, wh[6])
    c.hline(4, 27, 11, tl[2])

    # ==========================================================================
    # LEFT UNIT (x=4..15): 1000-Yen to 100-Yen Bill Changer ('両替機 1000→100')
    # ==========================================================================
    c.fill_rect(4, 12, 14, 38, wh[5])
    c.vline(4, 12, 38, wh[6])
    # Mint header plaque ('両替 / ¥100', y=12..15)
    c.fill_rect(4, 12, 14, 15, tl[3])
    c.hline(5, 8, 13, wh[6])
    c.hline(10, 13, 13, yl[5])           # yellow '100¥' highlight
    c.hline(5, 13, 14, tl[5])

    # Glowing green 'IN SERVICE' LED + 1000-yen banknote insertion bezel (y=17..23)
    c.set(6, 17, gr[5])
    c.hline(8, 12, 17, cw[3])
    # Dark bill acceptor throat with green LED arrows
    c.stroke_rect(5, 19, 13, 23, st[3])
    c.fill_rect(6, 20, 12, 22, kr[1])
    c.hline(7, 11, 21, kr[0])            # banknote feed slit
    c.set(7, 20, gr[5])
    c.set(11, 20, gr[5])

    # 500-yen coin slot & orange return lever (y=25..28)
    c.vline(7, 25, 27, kr[1])
    c.fill_rect(10, 25, 12, 27, or_[4])
    c.set(10, 25, or_[5])

    # Recessed dark stainless coin payout cup at bottom (x=5..13, y=31..36)
    c.stroke_rect(5, 31, 13, 36, st[3])
    c.fill_rect(6, 32, 12, 35, kr[0])
    c.hline(6, 12, 35, st[5])            # gleaming silver coin tray lip

    # Center vertical cabinet seam (x=15)
    c.vline(15, 11, 39, tl[1])

    # ==========================================================================
    # RIGHT UNIT (x=16..27): Boxed Detergent & Softener Packet Dispenser ('洗剤')
    # ==========================================================================
    c.fill_rect(16, 12, 27, 38, wh[5])
    c.vline(27, 12, 38, cw[3])
    # Sky-blue & mint header ('洗剤・ソフター', y=12..15)
    c.fill_rect(16, 12, 27, 15, bl[4])
    c.hline(17, 26, 13, wh[6])
    c.hline(17, 22, 14, pk[5])

    # Twin vertical glass display columns showing stacked mini detergent & softener boxes (y=17..26)
    # Column 1 (x=17..20): Blue/white enzyme powder detergent boxes
    c.stroke_rect(17, 17, 20, 26, cw[2])
    for by in (18, 21, 24):
        c.hline(18, 19, by, wh[6])
        c.hline(18, 19, by + 1, bl[4])
    # Column 2 (x=22..25): Pastel pink/yellow floral fabric softener packets
    c.stroke_rect(22, 17, 25, 26, cw[2])
    for by in (18, 21, 24):
        c.hline(23, 24, by, pk[4])
        c.set(24, by + 1, yl[5])
        c.set(23, by + 1, pk[5])

    # Twin coin/push-button selectors below windows (y=28..29)
    c.fill_rect(18, 28, 19, 29, bl[4])
    c.fill_rect(23, 28, 24, 29, rd[4])

    # Lower dispenser delivery flap chute (x=17..26, y=31..36)
    c.stroke_rect(17, 31, 26, 36, st[3])
    c.fill_rect(18, 32, 25, 35, st[2])
    c.hline(18, 25, 32, kr[0])
    c.hline(19, 24, 34, st[5])           # push-flap handle bar

    c.save("jp-j14-laundry-change-m")


# ==============================================================================
# 6. jp-j14-laundry-bench-mg (3x2 = 48x32, Class B)
# Cozy retro coin-laundry padded green vinyl waiting bench beside a small wire
# rack of worn weekly magazines. NO people.
# ==============================================================================
def gen_laundry_bench_mg() -> None:
    c = Canvas(48, 32)
    gr = P["green"]
    md = P["midori"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    or_ = P["orange"]
    pk = P["pink"]
    cr = P["cream"]

    # Contact shadow under bench & magazine rack
    c.drop_shadow(4, 27, 46, 30)

    # ==========================================================================
    # LEFT (x=2..32): Retro Padded Emerald-Green Vinyl Waiting Bench (UNMANNED)
    # ==========================================================================
    # Rear inset chrome legs (darker, y=22..27)
    for rx in (6, 28):
        c.vline(rx, 22, 26, st[2])
        c.set(rx, 27, kr[1])

    # Front bright tubular chrome legs & under-seat stretcher rail (y=22..29)
    c.hline(5, 29, 25, st[3])
    for fx in (4, 17, 30):
        c.vline(fx, 22, 28, st[6])
        c.vline(fx + 1, 22, 28, st[3])
        c.hline(fx, fx + 1, 29, kr[1])   # black rubber floor caps

    # Chrome backrest uprights rising behind cushion (x=5, x=29, y=6..16)
    c.vline(5, 13, 15, st[5])
    c.vline(29, 13, 15, st[4])

    # Padded Retro Green Vinyl Backrest Cushion (x=3..31, y=6..14)
    c.stroke_rect(3, 6, 31, 14, gr[0])
    # 3px 3/4 rounded top cushion crown (y=7..8)
    c.hline(4, 30, 7, gr[5])
    c.hline(4, 30, 8, gr[4])
    # Front tufted vinyl backrest face (y=9..13)
    c.fill_rect(4, 9, 30, 13, gr[3])
    c.hline(4, 30, 13, gr[2])
    # Retro vertical pleated vinyl seams & highlight puffs
    for sx in (10, 17, 24):
        c.vline(sx, 7, 13, gr[1])
        c.vline(sx + 1, 8, 12, gr[4])
    c.vline(4, 7, 12, gr[4])

    # 1px recessed gap / shadow crease between backrest and seat
    c.hline(4, 30, 15, gr[0])

    # Class B Padded Green Vinyl Bench Seat (x=2..32, y=16..22: 5px 3/4 top + 1px piping + 1px skirt)
    c.stroke_rect(2, 15, 32, 22, gr[0])
    c.fill_rect(3, 16, 31, 19, gr[4])    # 3/4 flat-padded vinyl seat plane
    c.hline(3, 31, 16, md[5])            # back-seat bounce highlight
    c.vline(3, 16, 20, gr[5])
    # Tufted vinyl seat pleats matching backrest
    for sx in (10, 17, 24):
        c.vline(sx, 16, 19, gr[2])
        c.set(sx + 1, 18, gr[5])
    # Crisp 1px bright vinyl front piping welt (y=20) + front seat roll (y=21)
    c.hline(3, 31, 20, gr[5])
    c.hline(3, 31, 21, gr[2])

    # ==========================================================================
    # RIGHT (x=34..45): Small Wire Rack of Worn Weekly Manga & Magazines
    # ==========================================================================
    # Rear wire legs (y=24..27)
    c.vline(36, 24, 27, st[2])
    c.vline(43, 24, 27, st[2])

    # Outer white/chrome tubular wire frame (x=34..45, y=7..29)
    c.vline(34, 8, 29, st[5])
    c.vline(45, 8, 29, st[3])
    c.set(34, 29, kr[1])
    c.set(45, 29, kr[1])

    # 3/4 Open Top Wire Hoop of Magazine Stand (x=34..45, y=7..10)
    c.hline(35, 44, 7, st[4])
    c.fill_rect(35, 8, 44, 10, kr[1])

    # Tier 1 (Top Pocket, y=8..14): Thick Shonen Manga Anthology (yellow/red) & Blue Weekly
    c.fill_rect(35, 8, 39, 13, yl[4])
    c.hline(35, 39, 8, yl[5])            # worn top page edges
    c.hline(36, 38, 10, rd[4])           # bold red manga masthead
    c.fill_rect(40, 9, 44, 13, bl[4])
    c.hline(40, 44, 9, cr[6])
    c.hline(41, 43, 11, wh[6])
    # Front chrome retaining wire across Tier 1 (y=13..14)
    c.hline(34, 45, 13, st[6])
    c.hline(35, 44, 14, kr[1])

    # Tier 2 (Middle Pocket, y=15..20): Pink Fashion Weekly & Orange Sports Tabloid
    c.fill_rect(35, 15, 39, 19, pk[4])
    c.hline(35, 39, 15, cr[5])
    c.set(37, 17, wh[6])
    c.fill_rect(40, 15, 44, 19, or_[4])
    c.hline(40, 44, 15, cr[6])
    c.hline(41, 43, 17, yl[5])
    c.hline(34, 45, 19, st[6])
    c.hline(35, 44, 20, kr[1])

    # Tier 3 (Bottom Pocket, y=21..26): Folded Cream Newspaper & Green Local Guide
    c.fill_rect(35, 21, 40, 25, cr[5])
    c.hline(36, 39, 22, st[3])
    c.hline(36, 39, 24, st[2])
    c.fill_rect(41, 21, 44, 25, gr[4])
    c.hline(41, 44, 21, wh[6])
    c.hline(34, 45, 25, st[6])
    c.hline(35, 44, 26, st[2])

    c.save("jp-j14-laundry-bench-mg")


# ==============================================================================
# 7. jp-j14-laundry-cart-wl (2x2 = 32x32, Class B)
# Rolling chrome wire Japanese coin-laundry basket cart with tall overhead
# garment hanger bar.
# ==============================================================================
def gen_laundry_cart_wl() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    tl = P["teal"]
    bl = P["blue"]

    # Ground contact shadow
    c.drop_shadow(6, 28, 27, 30)

    # --- Tall Overhead Chrome Garment Hanger Pole (x=7..24, y=2..12) ---
    # Classic inverted-U chrome pole rising behind the wire basket
    c.hline(8, 23, 2, st[6])
    c.hline(8, 23, 3, st[3])
    c.set(7, 3, st[5])
    c.set(24, 3, st[4])
    # Left & right vertical chrome uprights descending to basket rim
    c.vline(7, 4, 12, st[5])
    c.vline(8, 4, 12, st[2])
    c.vline(24, 4, 12, st[4])
    c.vline(23, 4, 12, st[1])

    # Two crisp wire/pastel coat hangers dangling on the overhead hanger bar (unmanned!)
    for hx, hc in ((12, wh[6]), (18, tl[5])):
        c.set(hx, 3, st[6])              # hook over bar
        c.set(hx, 4, st[5])
        c.set(hx - 1, 5, hc)
        c.set(hx + 1, 5, hc)
        c.hline(hx - 2, hx + 2, 6, hc)   # triangular hanger crossbar

    # --- Class B Chrome Wire Basket with Red Bumper Corners (x=5..26, y=11..22) ---
    # 5px Deep 3/4 Open Wire Basket Top Rim (y=11..15)
    c.hline(6, 25, 11, st[5])            # back top chrome rim
    c.fill_rect(6, 12, 25, 14, kr[1])    # hollow interior depth
    # Back interior wire mesh visible inside open top + clean folded white towel resting inside
    for mx in range(8, 24, 3):
        c.vline(mx, 12, 14, st[2])
    c.fill_rect(9, 13, 16, 15, wh[5])    # clean white laundry bundle inside basket
    c.hline(10, 15, 13, wh[6])
    c.fill_rect(17, 13, 22, 15, bl[5])   # pastel sky-blue shirt inside basket

    # Front top chrome basket rim + red rubber corner bumpers (authentic Japanese Tosei cart detail!)
    c.hline(6, 25, 15, st[6])
    c.hline(6, 25, 16, st[2])
    # Red protective rubber corner bumpers at all 4 basket rim corners
    for bx, by in ((5, 11), (25, 11), (5, 15), (25, 15)):
        c.fill_rect(bx, by, bx + 1, by + 1, rd[4])
        c.set(bx, by, rd[5])

    # Tapered Open Chrome Wire Mesh Basket Belly (x=6..25, y=17..22)
    c.fill_rect(7, 17, 24, 21, kr[1])
    # Laundry cloth colors glimpsed through wire grid
    c.fill_rect(9, 17, 16, 20, cw[4])
    c.fill_rect(17, 17, 21, 20, bl[4])
    # Outer slanted basket frame wires
    c.vline(6, 17, 21, st[5])
    c.vline(25, 17, 21, st[3])
    # Horizontal chrome wire bands
    c.hline(6, 25, 19, st[5])
    c.hline(7, 24, 22, st[5])
    # Vertical chrome wire lattice ribs
    for wx in range(8, 25, 3):
        c.vline(wx, 17, 21, st[5] if wx < 17 else st[4])

    # --- Lower Tubular Base Undercarriage & 4 Swivel Caster Wheels (y=23..29) ---
    # Chrome tubular legs down to lower parcel rack (y=23..25)
    c.vline(8, 23, 25, st[5])
    c.vline(23, 23, 25, st[3])
    c.hline(7, 24, 25, st[5])            # lower tubular frame base
    c.hline(8, 23, 26, st[2])

    # Rear casters (slightly higher & darker: x=10, 21, y=26..27)
    for rwx in (10, 21):
        c.fill_rect(rwx, 26, rwx + 1, 27, kr[2])

    # Front swivel casters with round grey/red bumper discs (x=7, 23, y=26..29)
    for fwx in (7, 23):
        c.hline(fwx, fwx + 1, 26, rd[3])   # round wheel-guard bumper disc
        c.set(fwx, 27, st[5])              # caster fork
        c.fill_rect(fwx, 28, fwx + 1, 29, kr[1])

    c.save("jp-j14-laundry-cart-wl")


# ==============================================================================
# 8. jp-j14-laundry-sign-gl (3x2 = 48x32, Class A)
# Warm glowing retro Japanese coin-laundry storefront signboard featuring a
# cheerful spinning bubble-drum icon.
# ==============================================================================
def gen_laundry_sign_gl() -> None:
    c = Canvas(48, 32)
    st = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    or_ = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    pk = P["pink"]

    # Bottom-right drop shadow
    c.drop_shadow(4, 28, 46, 30)

    # --- Class A 6px Deep 3/4 Top Retro Metal Lightbox Housing (x=2..45, y=3..8) ---
    c.stroke_rect(2, 3, 45, 28, nv[1])
    c.fill_rect(3, 4, 44, 8, nv[3])
    c.hline(3, 44, 3, nv[1])
    c.hline(3, 44, 4, st[5])             # top-left sunlit metal coping
    c.vline(3, 4, 8, nv[4])
    c.vline(44, 4, 8, nv[2])
    # Top steel mounting brackets & weather seam
    c.hline(5, 42, 6, nv[2])
    for bx in (8, 37):
        c.fill_rect(bx, 2, bx + 3, 5, st[4])
        c.hline(bx, bx + 3, 2, st[6])

    # Crisp 1px bright front cornice rim + 1px under-brow shadow
    c.hline(3, 44, 9, st[6])
    c.hline(3, 44, 10, nv[1])

    # --- Warm Glowing Retro Backlit Signboard Face (x=3..44, y=11..27) ---
    # Warm golden-orange neon outer border tube (x=3..44, y=11..27)
    c.stroke_rect(3, 11, 44, 27, or_[4])
    c.hline(4, 43, 11, yl[5])            # glowing neon top tube highlight
    c.vline(3, 12, 26, yl[5])
    # Warm retro cream backlit acrylic field (x=4..43, y=12..26)
    c.fill_rect(4, 12, 43, 26, cr[6])
    c.hline(4, 43, 12, wh[6])
    c.hline(4, 43, 26, cr[4])

    # --- Left Icon: Cheerful Spinning Bubble-Drum Emblem (cx=10, cy=19, r=5) ---
    c.fill_ellipse(10, 19, 5.2, 5.2, bl[3])
    c.fill_ellipse(10, 19, 4.0, 4.0, gl[6])
    # Swirling turquoise water wave in lower half of drum icon
    for wx in range(7, 14):
        wy = 19 if (wx < 10) else 20
        c.vline(wx, wy, 22, tl[4])
        c.set(wx, wy, wh[6])             # frothy wave crest
    # Door latch tab on drum icon
    c.vline(15, 18, 20, or_[4])
    # Cheerful floating pastel soap bubbles popping up-right from drum!
    c.fill_rect(14, 13, 15, 14, tl[5])
    c.set(14, 13, wh[6])
    c.set(6, 13, pk[5])
    c.set(15, 16, bl[5])

    # --- Right Typography: Glowing '24H' + Retro Katakana Pill + Crisp 'LAUNDRY' ---
    # Top Left: Warm glowing red-orange '24H' badge (x=17..29, y=13..18)
    c.fill_rect(17, 13, 29, 18, rd[3])
    c.hline(17, 29, 13, or_[4])
    # Crisp 3x5 '2', '4', 'H' inside glowing pill (x=18, 22, 26, y=13)
    draw_glyph_3x5(c, 18, 13, "2", yl[5])
    draw_glyph_3x5(c, 22, 13, "4", wh[6])
    draw_glyph_3x5(c, 26, 13, "H", yl[5])

    # Top Right: Retro Teal 'コイン' (Coin) accent ribbon + warm sparkle (x=31..42, y=13..17)
    c.fill_rect(31, 14, 42, 17, tl[3])
    c.hline(31, 42, 14, tl[4])
    # Stylized mini katakana 'コ イ ン' strokes in glowing white
    c.hline(32, 33, 15, wh[6])
    c.set(33, 16, wh[6])
    c.set(36, 15, wh[6])
    c.set(36, 16, wh[6])
    c.set(39, 15, yl[5])
    c.set(40, 16, wh[6])

    # Bottom Row: Crisp 3x5 'LAUNDRY' across x=17..43, y=20..24 (exact 27px fit!)
    word = "LAUNDRY"
    for idx, ch in enumerate(word):
        gx = 17 + idx * 4
        draw_glyph_3x5(c, gx, 20, ch, nv[3], cr[4])

    c.save("jp-j14-laundry-sign-gl")


# ==============================================================================
# 9. jp-j14-dryclean-counter (4x2 = 64x32, Class B)
# Unmanned neighborhood Japanese cleaning-shop counter with hanging
# plastic-wrapped dress shirts on overhead conveyor rail. NO people.
# ==============================================================================
def gen_dryclean_counter() -> None:
    c = Canvas(64, 32)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]

    # Ground contact shadows for counter & right conveyor rack base
    c.drop_shadow(3, 28, 62, 30)

    # ==========================================================================
    # REAR / RIGHT: Overhead Automated Garment Conveyor Rail & Wrapped Shirts
    # (Spans x=26..61 so left half hangs behind counter & right half shows full-length!)
    # ==========================================================================
    # Rear steel stanchion support poles for conveyor track
    c.vline(29, 4, 15, st[3])
    c.vline(58, 4, 27, st[4])
    c.vline(59, 4, 27, st[2])
    c.fill_rect(55, 26, 61, 28, st[3])   # right floor footplate
    c.hline(55, 61, 26, st[5])

    # Overhead oval stainless conveyor rail loop (x=26..60, y=1..4)
    c.hline(27, 59, 1, st[5])
    c.hline(26, 60, 2, st[6])
    c.hline(26, 60, 3, kr[2])            # motorized chain slot groove
    c.hline(27, 59, 4, st[4])

    # 5 Hanging Plastic-Wrapped Dress Shirts / Suits on Wire Hangers (STRICTLY UNMANNED!)
    # Tuple: (cx, top_y, bot_y, body_main, body_hi, body_sh, collar_c, tag_c)
    garments = [
        (30, 5, 16, wh[5], wh[6], cw[3], bl[4], pk[4]),   # crisp white dress shirt + blue tie
        (37, 5, 16, bl[4], bl[5], bl[3], wh[6], yl[5]),   # sky-blue button-down shirt
        (44, 5, 22, nv[3], nv[4], nv[2], wh[6], or_[5]),  # navy business suit jacket
        (50, 5, 23, pk[4], pk[5], pk[3], cr[6], tl[5]),   # pastel pink blouse/cardigan
        (56, 5, 24, cr[4], cr[5], cr[3], wh[6], bl[5]),   # warm beige trench coat
    ]
    for gcx, gy0, gy1, g_main, g_hi, g_sh, col_c, tag_c in garments:
        # Wire hanger hook attaching to conveyor chain at y=3..5
        c.set(gcx, 3, st[6])
        c.set(gcx, 4, st[5])
        # Colored paper dry-cleaning claim tag clipped to hanger neck!
        c.set(gcx + 1, 5, tag_c)

        # Garment shoulders (y=6..7) & crisp hanging torso/sleeves (y=7..gy1)
        c.hline(gcx - 2, gcx + 2, 6, g_hi)
        c.fill_rect(gcx - 3, 7, gcx + 3, gy1 - 1, g_main)
        c.vline(gcx - 3, 7, gy1 - 1, g_hi)                # sunlit left sleeve fold
        c.vline(gcx + 3, 7, gy1 - 1, g_sh)                # shaded right sleeve edge
        # Shirt collar / V-neck detail at y=6..8
        c.set(gcx, 6, col_c)
        c.set(gcx, 7, col_c)
        # Vertical button placket seam
        c.vline(gcx, 8, gy1 - 2, g_hi if g_main != wh[5] else cw[3])

        # Clear protective poly-bag wrapper corners & diagonal specular glints!
        c.hline(gcx - 3, gcx + 3, gy1, gl[6])             # translucent plastic bottom skirt hem
        c.set(gcx - 3, 6, wh[6])                          # top-left plastic bag corner
        c.set(gcx + 3, 6, gl[6])
        c.set(gcx - 2, 9, wh[6])                          # diagonal cellophane reflection
        c.set(gcx - 1, 8, wh[6])

    # ==========================================================================
    # FOREGROUND LEFT-CENTER: Unmanned Neighborhood Cleaning-Shop Counter
    # (x=2..45, y=14..29, Class B: 6px deep 3/4 top + front panel skirt)
    # ==========================================================================
    c.stroke_rect(2, 14, 45, 28, bl[1])

    # Class B 6px Deep 3/4 Countertop (y=14..19: clean cream/birch laminate)
    c.fill_rect(3, 15, 44, 19, cr[6])
    c.hline(3, 44, 14, cd[3])
    c.hline(3, 44, 15, wh[6])
    c.vline(3, 15, 19, wh[6])
    c.vline(44, 15, 19, cr[4])

    # Crisp 1px bright front counter nose + 1px under-lip eave shadow
    c.hline(3, 44, 20, wh[6])
    c.hline(3, 44, 21, bl[2])

    # Friendly Blue-and-White Cleaning Shop Front Counter Skirt (y=22..27)
    c.fill_rect(3, 22, 44, 27, wh[5])
    c.hline(3, 44, 22, bl[4])            # classic Japanese cleaning-shop blue trim stripe
    c.hline(3, 44, 27, bl[3])
    # Center front shop placard ('クリーニング / Yシャツ', x=15..32, y=23..26)
    c.fill_rect(15, 23, 32, 26, bl[3])
    c.hline(17, 24, 24, wh[6])
    c.hline(26, 30, 24, yl[5])
    c.hline(17, 29, 25, bl[5])
    # Recessed dark kick-base at y=28
    c.hline(2, 45, 28, kr[1])

    # --- Unmanned Countertop Props (Register, Laundry Drop Basket, Call Bell, Tag Book) ---
    # 1. Compact White POS / Tag Printer Terminal on Left (x=5..12, y=9..17)
    c.hline(6, 13, 17, cr[4])            # shadow on counter
    c.stroke_rect(5, 9, 12, 16, cw[1])
    c.fill_rect(6, 10, 11, 12, wh[6])    # 3px 3/4 top + receipt paper roll
    c.hline(7, 9, 9, wh[6])              # white receipt slip sticking up
    c.fill_rect(6, 13, 11, 15, cw[4])
    c.fill_rect(7, 13, 10, 14, tl[4])    # glowing customer price display

    # 2. Blue Vinyl Customer Garment Drop-Off Tray (x=16..25, y=13..17)
    c.stroke_rect(16, 13, 25, 17, bl[2])
    c.fill_rect(17, 14, 24, 15, bl[5])
    c.hline(18, 23, 15, wh[6])           # folded shirt/receipt inside tray
    c.hline(17, 24, 16, bl[4])

    # 3. Silver Desk Call Bell ('チーン' unmanned service bell! x=28..30, y=14..17)
    c.hline(28, 30, 17, kr[2])
    c.hline(28, 30, 16, st[5])
    c.set(29, 15, st[6])                 # top plunger button

    # 4. Pink/Yellow Paper Claim-Ticket Pad & Stapler (x=33..40, y=15..17)
    c.fill_rect(33, 15, 37, 17, yl[5])
    c.hline(33, 37, 17, or_[4])
    c.fill_rect(39, 15, 41, 16, pk[4])

    c.save("jp-j14-dryclean-counter")


# ==============================================================================
# 10. jp-j14-laundry-detergnt (2x2 = 32x32, Class B)
# Small coin-laundry utility shelf holding pastel bottles of liquid detergent,
# fabric softener and colorful clothespins.
# ==============================================================================
def gen_laundry_detergnt() -> None:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    cr = P["cream"]
    cd = P["cedar"]

    # Ground contact shadow
    c.drop_shadow(5, 28, 28, 30)

    # --- Class B Compact 2-Tier Coin-Laundry Utility Rack (x=4..27, y=10..29) ---
    # Rear vertical posts (x=6, x=25, y=11..27, darker for 3/4 depth)
    c.vline(6, 11, 27, st[2])
    c.vline(25, 11, 27, st[2])

    # Lower Shelf Deck (x=5..26, y=22..26: 4px visible 3/4 pale-wood/white shelf + 1px front lip)
    c.fill_rect(5, 22, 26, 25, cw[4])
    c.hline(5, 26, 22, cw[2])
    c.hline(5, 26, 26, wh[6])            # crisp lower shelf front edge
    c.hline(5, 26, 27, st[2])

    # --- Lower Shelf Contents (y=18..25): Colorful Clothespin Caddy + Powder Box ---
    # Left (x=7..15, y=19..25): Small cream basket overflowing with colorful clothespins!
    c.stroke_rect(7, 20, 15, 25, cd[3])
    c.fill_rect(8, 21, 14, 24, cr[5])
    c.hline(8, 14, 21, cr[6])
    # Colorful clothespin pegs poking up out of basket (red, yellow, blue, pink, green)
    pins = [(8, 19, rd[4]), (10, 18, yl[5]), (11, 19, bl[4]), (13, 18, pk[4]), (14, 19, gr[4])]
    for px, py, pc in pins:
        c.vline(px, py, py + 1, pc)

    # Right (x=17..24, y=18..25): Boxed detergent carton + folded pink mesh laundry net
    c.stroke_rect(17, 18, 22, 25, bl[2])
    c.fill_rect(18, 19, 21, 24, wh[6])
    c.hline(18, 21, 20, bl[4])
    c.hline(19, 20, 22, or_[4])          # active enzyme sunburst logo on box
    # Folded pastel mesh net bag tucked beside box (x=23..25, y=21..25)
    c.fill_rect(23, 21, 25, 24, cw[5])
    c.hline(23, 25, 21, pk[4])           # pink zipper trim

    # --- Upper Shelf Deck (x=4..27, y=12..17: 5px deep 3/4 shelf plane + front lip + shadow) ---
    c.stroke_rect(4, 12, 27, 17, st[2])
    c.fill_rect(5, 13, 26, 15, wh[5])
    c.hline(5, 26, 13, wh[6])
    c.hline(5, 26, 16, wh[6])            # crisp 1px front shelf edge
    c.hline(5, 26, 17, cw[2])            # 1px under-shelf shadow

    # Front vertical steel corner posts & low side retaining rail (x=4, x=27, y=10..29)
    c.vline(4, 10, 28, st[5])
    c.vline(27, 10, 28, st[3])
    c.set(4, 29, kr[1])
    c.set(27, 29, kr[1])
    # Extra colorful clothespins clipped neatly along front left rail!
    c.vline(6, 15, 16, rd[4])
    c.vline(8, 15, 16, yl[5])

    # --- Upper Shelf Contents: 3 Pastel Detergent & Fabric Softener Bottles (y=3..14) ---
    # 1. Left (x=6..12, y=3..14): Large White Liquid Detergent Handle-Jug with Sky-Blue Cap
    c.hline(7, 12, 14, cw[3])            # bottle shadow
    c.fill_rect(8, 3, 10, 4, bl[4])      # sky-blue measuring cap
    c.set(8, 3, bl[5])
    c.fill_rect(7, 5, 11, 13, wh[5])     # white bottle body
    c.vline(7, 6, 13, wh[6])             # left sunlit contour
    c.vline(12, 6, 11, cw[4])            # molded side handle loop
    c.set(11, 8, cw[1])                  # handle cutout hole!
    c.set(11, 9, cw[1])
    # Cyan/blue detergent wave label on belly
    c.fill_rect(8, 8, 10, 11, tl[4])
    c.hline(8, 10, 9, bl[4])
    c.set(9, 8, wh[6])

    # 2. Center (x=14..18, y=4..14): Pastel Pink Floral Fabric Softener Bottle
    c.hline(14, 18, 14, cw[3])
    c.fill_rect(15, 4, 17, 5, cr[6])     # cream dosing cap
    c.fill_rect(14, 6, 18, 13, pk[4])    # rounded pastel-pink bottle
    c.vline(14, 7, 12, pk[5])
    c.vline(18, 7, 12, pk[3])
    # Floral white & yellow blossom label
    c.fill_rect(15, 8, 17, 11, wh[6])
    c.set(16, 9, yl[5])
    c.set(15, 10, pk[5])

    # 3. Right (x=20..25, y=5..14): Pastel Mint Delicate-Wash Bottle with Yellow Cap
    c.hline(20, 25, 14, cw[3])
    c.fill_rect(21, 5, 23, 6, yl[5])     # bright yellow cap
    c.fill_rect(20, 7, 24, 13, tl[4])    # pastel mint body
    c.vline(20, 7, 12, tl[5])
    c.vline(24, 7, 12, tl[3])
    c.fill_rect(21, 9, 23, 11, wh[6])    # crisp white label
    c.hline(21, 23, 10, tl[5])

    c.save("jp-j14-laundry-detergnt")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-laundry-wash-row", 4, 3, "A"),
    ("jp-j14-laundry-dryer-2t", 4, 3, "A"),
    ("jp-j14-laundry-sneaker", 2, 3, "A"),
    ("jp-j14-laundry-fold-tbl", 4, 2, "B"),
    ("jp-j14-laundry-change-m", 2, 3, "A"),
    ("jp-j14-laundry-bench-mg", 3, 2, "B"),
    ("jp-j14-laundry-cart-wl", 2, 2, "B"),
    ("jp-j14-laundry-sign-gl", 3, 2, "A"),
    ("jp-j14-dryclean-counter", 4, 2, "B"),
    ("jp-j14-laundry-detergnt", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 340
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
        "J14 Konbini, Vending & Daily Infra - Batch j14_b05 Coin Laundry & Dry Cleaning (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (260 - up.height) // 2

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
    gen_laundry_wash_row()
    gen_laundry_dryer_2t()
    gen_laundry_sneaker()
    gen_laundry_fold_tbl()
    gen_laundry_change_m()
    gen_laundry_bench_mg()
    gen_laundry_cart_wl()
    gen_laundry_sign_gl()
    gen_dryclean_counter()
    gen_laundry_detergnt()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
