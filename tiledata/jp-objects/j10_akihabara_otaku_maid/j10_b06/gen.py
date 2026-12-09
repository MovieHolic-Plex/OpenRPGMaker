#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Japanese Akihabara, Otaku, Retro Game Shop, Gacha & Maid Cafe — Batch j10_b06
(아키하바라 전자상가·부품골목·PC샵 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned Akiba Radio-Center stalls, PC/GPU showcases, audio racks & repair benches!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides)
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
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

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

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    Strict vertical left/right edges (no trapezoid, no isometric side face).
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_pop_tag(c: Canvas, x: int, y: int, w: int = 5) -> None:
    """Draws a classic Akihabara yellow-and-red price/POP tag."""
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    c.fill_rect(x, y, x + w - 1, y + 2, yl[4])
    c.hline(x, x + w - 1, y, rd[3])
    if w >= 4:
        c.set(x + 1, y + 1, rd[2])
        c.set(x + w - 2, y + 1, wh[6])


def _draw_cable_coil(
    c: Canvas,
    cx: int,
    cy: int,
    col_dk: RGBA,
    col_lt: RGBA,
    tip_col: RGBA,
    tag_col: RGBA,
) -> None:
    """Draws a 7x9 hanging coiled cable bundle on a retail peg hook at (cx..cx+6, cy..cy+8)."""
    sl = P["steel"]
    wh = P["white"]
    # Retail hang tab + silver peg hook dot at top center
    c.fill_rect(cx + 2, cy, cx + 4, cy + 1, tag_col)
    c.set(cx + 3, cy, sl[6])
    # Outer loop of coiled cable (cx..cx+6, cy+2..cy+8)
    c.hline(cx + 1, cx + 5, cy + 2, col_lt)
    c.hline(cx + 1, cx + 5, cy + 8, col_dk)
    c.vline(cx, cy + 3, cy + 7, col_lt)
    c.vline(cx + 6, cy + 3, cy + 7, col_dk)
    # Second inner strand thickness
    c.hline(cx + 2, cx + 4, cy + 3, col_dk)
    c.hline(cx + 2, cx + 4, cy + 7, col_lt)
    c.vline(cx + 1, cy + 3, cy + 7, col_dk)
    c.vline(cx + 5, cy + 3, cy + 7, col_lt)
    # White cable tie wrap on left/right waist
    c.set(cx, cy + 5, wh[5])
    c.set(cx + 6, cy + 5, wh[4])
    # Hanging connector plug tips inside/bottom of loop
    c.set(cx + 2, cy + 5, sl[4])
    c.set(cx + 2, cy + 6, tip_col)
    c.set(cx + 4, cy + 5, sl[4])
    c.set(cx + 4, cy + 6, tip_col)


# ==============================================================================
# 1. jp-j10-parts-bin-counter (64x32, 4x2, Class B) — 라디오회관 전자부품 소분함 매대
# ==============================================================================
def gen_parts_bin_counter() -> None:
    """
    Classic Akihabara Radio-Center electronic parts stall packed with dozens of tiny
    drawer bins of resistors, LEDs, switches and cables. NO people.
    """
    c = Canvas(64, 32)
    sl = P["steel"]
    tl = P["tile"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    rd = P["red"]
    gn = P["green"]
    or_ = P["orange"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 28, 61, 30, pv[0], pv[1])

    # --- 1. Lower Steel Stall Counter Base (x=2..61, y=12..29) ---
    # Deep 7px 3/4 counter worktop (y=12..18: 5px top surface + 1px front bevel y=17 + 1px overhang shadow y=18)
    _draw_top_plane(c, 2, 12, 61, 18, kr[1], sl[3], sl[4], cw[3], wh[5], sl[1])

    # Green ESD anti-static parts tray mat on the right-hand open service area (x=47..59, y=13..16)
    c.fill_rect(47, 13, 59, 16, gn[2])
    c.hline(47, 59, 13, gn[3])
    c.vline(47, 13, 16, gn[3])
    # Loose sample tray of gold pins, IC chip & ribbon cable on the green ESD mat
    c.fill_rect(49, 14, 52, 15, kr[1])
    c.set(49, 14, yl[4])
    c.set(52, 15, yl[4])
    c.set(54, 14, rd[4])
    c.set(55, 15, tl[5])
    c.hline(56, 58, 14, or_[4])
    c.hline(56, 58, 15, bl[4])

    # Counter Front Face (x=2..61, y=19..28) — Industrial steel housing packed with lower parts bins!
    c.fill_rect(2, 19, 61, 28, kr[1])
    c.fill_rect(3, 19, 60, 27, tl[2])
    c.vline(3, 19, 27, sl[4])
    c.vline(31, 19, 27, sl[4])
    c.vline(46, 19, 27, sl[4])
    c.vline(60, 19, 27, sl[2])
    c.hline(3, 60, 28, kr[0])

    # Left & Center Lower Bulk Parts Bins (8 pull-out blue/grey component bins across x=4..45, y=20..26)
    bin_accents = [rd[4], yl[4], gn[4], bl[4], or_[4], tl[5], pk[4], wh[6]]
    for bi in range(8):
        bx = 4 + bi * 5 + (2 if bi >= 5 else 0)
        if bx + 4 > 45:
            break
        # Open-lip blue plastic bin box
        c.fill_rect(bx, 20, bx + 3, 22, bl[3])
        c.hline(bx, bx + 3, 20, kr[0])  # dark bin mouth opening
        c.set(bx + 1, 20, bin_accents[bi])  # colorful wires/caps peeking out!
        c.set(bx + 2, 20, wh[5])
        c.hline(bx, bx + 3, 21, wh[5])  # white paper label strip
        c.fill_rect(bx, 24, bx + 3, 26, tl[3])
        c.hline(bx, bx + 3, 24, kr[0])
        c.set(bx + 1, 24, bin_accents[(bi + 3) % 8])
        c.hline(bx, bx + 3, 25, yl[4])  # yellow price label strip

    # Right Front Cabinet Bay (x=47..59, y=20..26): Classic yellow/red Radio-Center "IC・LED・抵抗" sign plaque!
    c.fill_rect(48, 20, 58, 26, yl[4])
    c.stroke_rect(48, 20, 58, 26, rd[3])
    # Bold pixel characters / resistor band emblem inside sign
    c.hline(50, 56, 22, kr[1])
    c.fill_rect(51, 21, 55, 23, rd[3])
    c.vline(52, 21, 23, yl[5])
    c.vline(54, 21, 23, bl[3])
    c.hline(50, 56, 25, nv[2])

    # --- 2. Upper Multi-Drawer Raaco/HOZAN Component Organizer Cabinets (x=4..45, y=2..15) ---
    # Two side-by-side steel-blue component drawer towers sitting atop the rear of the counter!
    # Tower A (x=4..24, y=2..15) & Tower B (x=25..45, y=2..15)
    for tx1, tx2, frame_lt, frame_md in (
        (4, 24, tl[4], tl[2]),
        (25, 45, sl[4], sl[2]),
    ):
        # 4px crisp 3/4 top cap on each parts cabinet (y=2..5)
        c.fill_rect(tx1, 2, tx2, 5, kr[1])
        c.fill_rect(tx1 + 1, 3, tx2 - 1, 4, frame_lt)
        c.hline(tx1 + 1, tx2 - 2, 3, wh[5])
        c.hline(tx1 + 1, tx2 - 1, 4, frame_md)
        # Main drawer grid body (y=5..15)
        c.fill_rect(tx1, 5, tx2, 15, kr[1])
        c.vline(tx1, 5, 15, kr[1])
        c.vline(tx2, 5, 15, kr[1])
        # 3 rows x 6 columns = 18 tiny clear acrylic component drawers per cabinet (36 drawers total!)
        part_cols = [rd[4], yl[4], gn[4], bl[4], or_[4], pk[4], wh[6], cw[4]]
        for dr in range(3):
            dy = 6 + dr * 3
            for dc in range(6):
                dx = tx1 + 2 + dc * 3
                if dx + 1 >= tx2:
                    continue
                pcol = part_cols[(dr * 5 + dc + tx1) % len(part_cols)]
                # Clear blue-tinted acrylic micro-drawer (2x2 px)
                c.set(dx, dy, gl[5])       # clear top drawer glare + white tiny label
                c.set(dx + 1, dy, wh[6])   # micro part code label
                c.set(dx, dy + 1, pcol)    # resistor/LED/capacitor batch inside drawer!
                c.set(dx + 1, dy + 1, gl[2])

    # Top of Cabinet A: Mini yellow POP header strip ("RESISTOR 10Ω~1MΩ") at x=6..22, y=1..2
    _draw_pop_tag(c, 7, 1, 7)
    _draw_pop_tag(c, 28, 1, 7)

    # Right tabletop upright yellow/red "LED ¥10" standee sign + magnifying lamp arm (x=48..58, y=5..12)
    c.fill_rect(50, 5, 58, 11, kr[1])
    c.fill_rect(51, 6, 57, 10, yl[4])
    c.hline(51, 57, 6, rd[3])
    c.set(52, 8, rd[4])
    c.set(54, 8, gn[4])
    c.set(56, 8, bl[4])
    c.hline(52, 56, 9, kr[1])
    c.vline(54, 11, 13, sl[4])  # sign stand post on counter

    c.save("jp-j10-parts-bin-counter")


# ==============================================================================
# 2. jp-j10-pc-gpu-showcase (48x48, 3x3, Class A) — 커스텀 게이밍 PC·그래픽카드 진열장
# ==============================================================================
def gen_pc_gpu_showcase() -> None:
    """
    Neon-lit RGB gaming PC showroom shelf displaying glowing glass-side desktop
    towers, graphics card boxes and mechanical keyboards.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    gn = P["green"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Top Plane (x=3..44, y=2..9, 8px total) ---
    _draw_top_plane(c, 3, 2, 44, 9, kr[0], kr[2], kr[3], sl[3], sl[5], nv[1])
    # Neon RGB cyan-to-magenta accent LED strip embedded in front fascia overhang (y=8)
    for x in range(5, 43):
        if x < 18:
            led = tl[5]
        elif x < 30:
            led = bl[4]
        else:
            led = pk[4]
        c.set(x, 8, led)

    # Main Showroom Gondola Frame (x=3..44, y=10..45) — strict vertical sides
    c.fill_rect(3, 10, 44, 45, kr[0])
    c.fill_rect(4, 10, 43, 43, nv[0])
    # Brushed dark-steel side uprights
    c.vline(4, 10, 44, sl[2])
    c.vline(43, 10, 44, sl[1])

    # --- 2. Upper Tier (y=10..23): Twin Custom RGB Glass-Side Gaming PC Towers ---
    # Backlit dark showroom wall glow
    c.hline(5, 42, 10, tl[3])

    # Left Tower: Obsidian Dark Mid-Tower PC (x=7..21, y=11..23)
    # 2px top case bevel + front mesh RGB fan column (x=19..21) + tempered glass side window (x=7..18)
    c.fill_rect(7, 11, 21, 23, kr[1])
    c.hline(7, 21, 11, sl[4])  # tower top edge
    # Tempered glass window interior (x=8..17, y=12..21)
    c.fill_rect(8, 12, 17, 21, nv[1])
    # Glowing round AIO CPU Liquid Cooler RGB Ring (x=10..13, y=13..16)
    c.stroke_rect(10, 13, 13, 16, tl[5])
    c.fill_rect(11, 14, 12, 15, wh[6])
    # RGB DDR5 RAM sticks next to CPU (x=15..16, y=13..16)
    c.vline(15, 13, 16, pk[4])
    c.vline(16, 13, 16, tl[5])
    # Horizontal Triple-Fan RTX Graphics Card bar with neon magenta/cyan RGB edge (x=9..17, y=18..19)
    c.hline(9, 17, 18, pk[4])
    c.hline(9, 17, 19, sl[3])
    # PSU shroud at bottom of tower (y=21..22) + diagonal glass glare
    c.hline(8, 17, 21, kr[2])
    c.line(8, 15, 10, 13, gl[6])
    # Front mesh panel with 3 stacked glowing RGB ring fans (x=19..20, y=13..21)
    for fy in (13, 16, 19):
        c.fill_rect(19, fy, 20, fy + 1, tl[5] if fy != 16 else pk[4])

    # Right Tower: Snow-White Custom Gaming PC (x=26..40, y=11..23)
    c.fill_rect(26, 11, 40, 23, cw[4])
    c.hline(26, 40, 11, wh[6])
    c.vline(40, 11, 23, cw[2])
    # Tempered glass window interior (x=27..36, y=12..21)
    c.fill_rect(27, 12, 36, 21, gl[1])
    # Glowing emerald-green & cyan AIO waterblock + white cooling tubes
    c.stroke_rect(29, 13, 32, 16, gn[4])
    c.fill_rect(30, 14, 31, 15, wh[6])
    c.vline(34, 13, 16, yl[5])
    c.vline(35, 13, 16, gn[5])
    # White GPU bar inside window
    c.hline(28, 36, 18, wh[6])
    c.hline(28, 36, 19, tl[4])
    c.hline(27, 36, 21, cw[3])
    # Front white mesh with 3 glowing green/cyan fans (x=38..39)
    for fy in (13, 16, 19):
        c.fill_rect(38, fy, 39, fy + 1, gn[4] if fy != 16 else tl[5])

    # Yellow POP price tags under each tower
    _draw_pop_tag(c, 22, 19, 4)

    # Shelf 1 Divider (y=24..25) with glowing cyan LED strip
    c.hline(5, 42, 24, sl[4])
    c.hline(5, 42, 25, tl[4])

    # --- 3. Middle Tier (y=26..34): Flagship GPU Retail Boxes ---
    # 3 distinct boxed Graphics Cards arranged front-facing with 1px top box thickness!
    # Box 1 (x=6..16, y=27..33): GeForce-style Black & Emerald Green GPU Box
    c.hline(6, 16, 27, sl[4])
    c.fill_rect(6, 28, 16, 33, kr[1])
    c.fill_rect(13, 28, 16, 33, gn[3])
    c.hline(7, 12, 29, wh[6])  # bold GPU title
    # Twin fan shroud illustration on box
    c.fill_rect(7, 31, 8, 32, sl[4])
    c.fill_rect(10, 31, 11, 32, sl[4])
    c.set(14, 30, gn[5])

    # Box 2 (x=18..29, y=27..33): Radeon/ROG-style Crimson & Dark Navy RGB GPU Box
    c.hline(18, 29, 27, rd[4])
    c.fill_rect(18, 28, 29, 33, nv[1])
    c.line(19, 32, 24, 28, rd[4])
    c.line(20, 32, 25, 28, pk[4])
    c.fill_rect(25, 30, 28, 32, sl[3])
    c.set(26, 31, tl[5])

    # Box 3 (x=31..41, y=27..33): White/Cyan OC Edition GPU Box
    c.hline(31, 41, 27, wh[6])
    c.fill_rect(31, 28, 41, 33, cw[4])
    c.fill_rect(32, 29, 37, 32, bl[3])
    c.set(33, 30, wh[6])
    c.set(36, 31, tl[5])
    _draw_pop_tag(c, 38, 31, 4)

    # Shelf 2 Divider (y=34..35) with magenta-pink LED strip
    c.hline(5, 42, 34, sl[4])
    c.hline(5, 42, 35, pk[4])

    # --- 4. Lower Tier (y=36..42): Angled RGB Mechanical Keyboards & Gaming Mice ---
    # Left Mechanical Keyboard (x=6..21, y=37..42): Black aluminum frame + rainbow per-key RGB!
    c.fill_rect(6, 37, 21, 42, kr[2])
    c.stroke_rect(6, 37, 21, 42, sl[3])
    rgb_row = [rd[4], or_[4], yl[5], gn[4], tl[5], bl[4], pk[4]]
    for kx in range(7, 20):
        c.set(kx, 38, rgb_row[(kx - 7) % len(rgb_row)])
        c.set(kx, 39, rgb_row[(kx - 5) % len(rgb_row)])
        c.set(kx, 40, wh[5] if kx in (11, 12, 13, 14) else rgb_row[(kx - 3) % len(rgb_row)])

    # Right White 65% RGB Custom Keyboard (x=23..35, y=37..42)
    c.fill_rect(23, 37, 35, 42, wh[5])
    c.hline(23, 35, 42, cw[2])
    for kx in range(24, 35):
        c.set(kx, 38, tl[5] if kx % 2 == 0 else pk[4])
        c.set(kx, 39, pk[4] if kx % 2 == 0 else yl[4])
        c.set(kx, 40, cw[4])

    # Display RGB Gaming Mouse on glowing pad (x=37..41, y=37..42)
    c.fill_rect(37, 37, 41, 42, nv[2])
    c.fill_rect(38, 38, 40, 41, kr[1])
    c.set(39, 38, tl[5])  # scroll wheel glow
    c.set(39, 41, pk[4])  # palm RGB logo

    # Base steel kickplate (y=43..45)
    c.fill_rect(3, 43, 44, 45, kr[1])
    c.hline(4, 43, 43, sl[3])
    c.hline(4, 43, 44, tl[3])

    c.save("jp-j10-pc-gpu-showcase")


# ==============================================================================
# 3. jp-j10-junk-pc-wagon (48x32, 3x2, Class B) — 아키바 중고 정크 PC·케이블 매대
# ==============================================================================
def gen_junk_pc_wagon() -> None:
    """
    Cluttered Akihabara back-alley junk electronics sidewalk cart filled with used
    laptops, tangled AC adapters, motherboards and red JUNK price tag.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    md = P["midori"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 44, 30, pv[0], pv[1])

    # --- 1. Thin Rear Metal Sign Frame & Bold Red/Yellow "JUNK" Price Banner (Class B slim top, x=13..34, y=1..8) ---
    # Twin thin vertical steel sign poles behind bin
    c.vline(15, 7, 10, sl[3])
    c.vline(32, 7, 10, sl[3])
    # Vivid Red & Yellow Akihabara "JUNK ¥500" POP Signboard (x=13..34, y=1..7)
    c.fill_rect(13, 1, 34, 7, rd[2])
    c.hline(13, 34, 1, rd[4])  # slim 1px top signboard rim (Class B thin sign!)
    c.fill_rect(14, 2, 33, 6, rd[3])
    # Bold yellow-white pixel letters reading "JUNK" inside sign (y=3..5)
    # 'J' (x=16..18)
    c.vline(18, 3, 5, yl[5])
    c.set(16, 5, yl[5])
    c.set(17, 5, yl[5])
    # 'U' (x=20..22)
    c.vline(20, 3, 5, yl[5])
    c.vline(22, 3, 5, yl[5])
    c.set(21, 5, yl[5])
    # 'N' (x=24..27)
    c.vline(24, 3, 5, yl[5])
    c.set(25, 4, yl[5])
    c.vline(26, 3, 5, yl[5])
    # 'K' (x=28..30)
    c.vline(28, 3, 5, yl[5])
    c.set(29, 4, yl[5])
    c.set(30, 3, yl[5])
    c.set(30, 5, yl[5])
    # Exclamation / starburst dot on right (x=32)
    c.set(32, 3, wh[6])
    c.set(32, 5, wh[6])

    # --- 2. Deep 3/4 Open Dump Wagon Tray Filled with Junk PC Hardware (x=3..44, y=9..19) ---
    # Outer metallic cart tray rim (vertical left/right walls x=3, x=44!)
    c.fill_rect(3, 9, 44, 19, kr[1])
    c.hline(4, 43, 9, sl[5])   # back upper metal rail
    c.hline(4, 43, 10, sl[2])  # inner back shadow wall
    c.vline(4, 10, 17, sl[4])
    c.vline(43, 10, 17, sl[3])

    # Interior bed base (x=5..42, y=11..17)
    c.fill_rect(5, 11, 42, 17, nv[0])

    # Item A (Left, x=5..15, y=8..16): Slightly opened matte-black ThinkPad-style Used Laptop!
    # Tilted dark LCD lid rising 2px above back rim (x=6..14, y=8..13)
    c.fill_rect(6, 8, 14, 13, kr[2])
    c.stroke_rect(6, 8, 14, 13, kr[1])
    c.fill_rect(7, 9, 13, 12, gl[1])  # matte unpowered LCD reflection
    c.line(8, 11, 10, 9, gl[4])
    c.set(13, 9, yl[4])  # yellow "¥980" corner sticker on screen!
    # Laptop keyboard base inside bin (x=6..15, y=14..16)
    c.fill_rect(6, 14, 15, 16, kr[3])
    c.hline(7, 14, 15, kr[1])
    c.set(10, 15, rd[4])  # iconic red ThinkPad TrackPoint dot!

    # Item B (Center-Left, x=16..25, y=11..17): Stacked Silver/Grey Aluminium Laptops & 3.5" Hard Drives
    c.fill_rect(16, 11, 24, 14, cw[3])
    c.hline(16, 24, 11, wh[5])
    c.set(20, 12, sl[2])
    # Exposed silver 3.5" SATA HDD platter casing at y=14..17
    c.fill_rect(17, 14, 23, 17, sl[5])
    c.fill_rect(18, 15, 20, 16, wh[6])  # drive label
    c.set(22, 15, kr[1])

    # Item C (Center-Right, x=25..34, y=10..17): Raw Green ATX Motherboard PCB with CPU socket & heatsink!
    c.fill_rect(25, 10, 34, 17, gn[2])
    c.hline(25, 34, 10, gn[3])
    # Silver LGA CPU socket + copper VRM choke + blue PCIe slots
    c.fill_rect(27, 11, 29, 13, sl[5])
    c.set(28, 12, wh[6])
    c.vline(31, 11, 14, yl[4])  # gold RAM slot traces
    c.vline(32, 11, 14, or_[3])
    c.hline(26, 32, 15, bl[4])  # blue PCIe slot
    c.hline(26, 32, 16, yl[5])  # brass PCI bracket

    # Item D (Right, x=35..42, y=11..17): Tangled Black/Blue/Yellow AC Adapters & Ribbon Cables
    c.fill_rect(35, 12, 39, 15, kr[1])  # black AC power brick
    c.set(37, 13, cw[3])                # spec label on brick
    # Snaking colorful cables & DC barrel plugs spilling nicely inside right corner
    c.line(35, 11, 41, 13, bl[4])
    c.line(36, 16, 42, 14, yl[4])
    c.line(38, 11, 42, 16, rd[4])
    c.set(41, 12, sl[6])  # silver USB/DC tip

    # Front metal tray lip bevel (y=18) & overhang shadow (y=19)
    c.hline(4, 43, 18, sl[5])
    c.hline(4, 43, 19, sl[1])
    # Two yellow "AS-IS / ジャンク" price tags clipped to front rim
    _draw_pop_tag(c, 9, 17, 5)
    _draw_pop_tag(c, 28, 17, 5)

    # --- 3. Wagon Blue Industrial Tarp Apron & Wheeled Lower Frame (x=4..43, y=20..29) ---
    c.fill_rect(4, 20, 43, 25, bl[2])
    c.hline(4, 43, 20, bl[3])
    c.hline(4, 43, 25, nv[1])
    c.vline(4, 20, 25, nv[0])
    c.vline(43, 20, 25, nv[0])
    # Vertical tarp crease folds + bold white/yellow stencil label in center
    for fx in (11, 18, 30, 37):
        c.vline(fx, 21, 24, nv[2])
    c.fill_rect(20, 21, 28, 24, yl[4])
    c.hline(21, 27, 22, rd[3])
    c.hline(21, 27, 23, kr[1])

    # Steel undercarriage rail (y=26) + Left & Right Heavy Caster Wheels (y=26..29)
    c.hline(5, 42, 26, sl[2])
    for wx in (6, 39):
        c.fill_rect(wx, 26, wx + 2, 27, sl[4])  # caster fork
        c.fill_rect(wx, 28, wx + 2, 29, kr[1])  # dark rubber wheel
        c.set(wx + 1, 28, sl[3])                # axle rivet
    # Peeking rear caster wheels (1px higher & darker for 3/4 depth)
    for rwx in (11, 34):
        c.fill_rect(rwx, 27, rwx + 1, 28, kr[0])

    c.save("jp-j10-junk-pc-wagon")


# ==============================================================================
# 4. jp-j10-retro-audio-stack (48x48, 3x3, Class A) — 빈티지 앰프·스피커 오디오 샵
# ==============================================================================
def gen_retro_audio_stack() -> None:
    """
    Warm wood-and-silver vintage Japanese hi-fi audio stack with turntable,
    VU-meter amplifier, cassette deck and big speakers.
    """
    c = Canvas(48, 48)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]
    bl = P["blue"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow spanning center audio rack & twin floorstanding speakers
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Flanking Vintage Walnut Floorstanding Hi-Fi Speakers (Left x=2..13, Right x=34..45, y=11..44) ---
    for sx1, sx2 in ((2, 13), (34, 45)):
        # Class A 6px 3/4 walnut wood top plane (y=11..16)
        _draw_top_plane(c, sx1, 11, sx2, 16, dw[1], wd[3], wd[4], wd[5], cd[5], dw[2], grain=True)
        # Walnut speaker cabinet front body (y=17..44) — strict vertical sides
        c.fill_rect(sx1, 17, sx2, 44, dw[1])
        c.fill_rect(sx1 + 1, 17, sx2 - 1, 43, wd[3])
        c.vline(sx1 + 1, 17, 43, wd[5])
        c.vline(sx2 - 1, 17, 43, wd[2])
        # Dark acoustic baffle face inset (sx1+2..sx2-2, y=18..41)
        c.fill_rect(sx1 + 2, 18, sx2 - 2, 41, kr[1])

        # Silver-rimmed Dome Tweeter at top (y=19..21)
        cx_s = (sx1 + sx2) // 2
        c.fill_rect(cx_s - 1, 19, cx_s + 2, 21, sl[4])
        c.fill_rect(cx_s, 20, cx_s + 1, 20, wh[6])
        # Brass L-pad attenuator knob dot beside tweeter
        c.set(sx2 - 3, 20, yl[4])

        # Mid-range Cone Driver (y=23..27)
        c.fill_rect(cx_s - 2, 23, cx_s + 3, 27, sl[3])
        c.fill_rect(cx_s - 1, 24, cx_s + 2, 26, kr[2])
        c.fill_rect(cx_s, 25, cx_s + 1, 25, sl[6])

        # Large 8x8 Paper-Cone Bass Woofer with Brushed Aluminum Trim Ring (y=30..39)
        c.fill_ellipse(cx_s + 0.5, 34.5, 3.8, 4.2, sl[5])
        c.fill_ellipse(cx_s + 0.5, 34.5, 2.8, 3.2, cd[2])  # warm vintage tan/charcoal paper cone
        c.fill_ellipse(cx_s + 0.5, 34.5, 1.3, 1.3, sl[6])  # silver center dustcap
        c.set(cx_s, 34, wh[6])
        # Bass reflex port slot at bottom of baffle (y=40)
        c.hline(cx_s - 1, cx_s + 2, 40, dw[0])
        # Wooden base plinth highlight (y=42..43)
        c.hline(sx1 + 1, sx2 - 1, 42, wd[5])
        c.hline(sx1 + 1, sx2 - 1, 43, wd[2])

    # --- 2. Center Vintage Japanese Walnut & Brushed-Silver Hi-Fi Rack (x=14..33, y=3..44) ---
    # Top Turntable Dust-Cover & Walnut Plinth (x=14..33, y=3..13)
    # Smoked-glass acrylic dust cover with 7px 3/4 top plane (y=3..9) showing spinning vinyl LP inside!
    _draw_top_plane(c, 15, 3, 32, 9, kr[2], gl[2], gl[3], gl[4], gl[6], gl[1])
    # Dark 12-inch Vinyl Record oval visible through top acrylic lid (x=17..27, y=4..7)
    c.fill_ellipse(22.0, 5.5, 4.5, 1.8, kr[1])
    c.fill_rect(21, 5, 23, 6, rd[4])  # red center vinyl label!
    c.set(22, 5, wh[6])               # silver spindle pin
    # Silver S-shaped tonearm on right of platter (x=28..30, y=4..7)
    c.vline(29, 4, 6, wh[6])
    c.set(28, 7, yl[5])               # gold headshell cartridge!
    # Walnut wood turntable plinth base (x=14..33, y=10..13)
    c.fill_rect(14, 10, 33, 13, dw[1])
    c.fill_rect(15, 10, 32, 12, wd[4])
    c.hline(15, 32, 10, cd[5])
    c.set(16, 11, or_[4])             # glowing orange strobe pitch lamp!
    c.hline(28, 31, 11, sl[5])        # silver start/stop buttons

    # Main Walnut Rack Frame Body (x=14..33, y=14..44) — strict vertical posts
    c.fill_rect(14, 14, 33, 44, dw[1])
    c.vline(15, 14, 43, wd[4])
    c.vline(32, 14, 43, wd[3])
    c.fill_rect(16, 14, 31, 43, dw[0])

    # Tier 1 (y=15..23): Iconic Silver Pioneer/Sansui Integrated Amplifier with Twin Glowing Analog VU Meters!
    c.fill_rect(16, 15, 31, 22, sl[5])
    c.hline(16, 31, 15, wh[6])        # brushed aluminum top chamfer
    c.hline(16, 31, 22, sl[3])
    # Twin warm golden-amber backlit VU Meter windows (Left x=17..21, Right x=23..27, y=16..19)
    for vx in (17, 23):
        c.fill_rect(vx, 16, vx + 4, 19, yl[4])
        c.hline(vx, vx + 4, 16, or_[3])
        c.hline(vx + 1, vx + 3, 17, yl[5])
        # Diagonal red VU needle!
        c.set(vx + 2, 19, rd[3])
        c.set(vx + 3, 18, rd[3])
    # Oversized machined silver Master Volume rotary knob on right (x=28..30, y=16..19)
    c.fill_rect(28, 16, 30, 19, sl[4])
    c.fill_rect(28, 16, 29, 18, wh[6])
    c.set(29, 17, sl[2])
    # Row of silver bass/treble tone knobs & power toggle along bottom of amp (y=20..21)
    for kx in (17, 19, 21, 24, 26):
        c.set(kx, 21, sl[2])
        c.set(kx, 20, wh[5])
    c.set(16, 20, rd[4])  # red power jewel indicator

    # Walnut shelf divider (y=23)
    c.hline(15, 32, 23, wd[4])

    # Tier 2 (y=24..31): Silver & Charcoal Stereo Cassette Tape Deck + Green/Amber Spectrum Equalizer
    c.fill_rect(16, 24, 31, 31, sl[4])
    c.hline(16, 31, 24, cw[5])
    # Left Cassette Tape Well Window (x=17..21, y=25..28)
    c.fill_rect(17, 25, 21, 28, kr[1])
    c.set(18, 26, wh[5])              # left tape reel hub
    c.set(20, 26, wh[5])              # right tape reel hub
    c.hline(18, 20, 27, or_[4])       # cassette shell label
    # Piano-key transport buttons under tape well (y=29..30)
    c.hline(17, 21, 30, sl[6])
    # Right Fluorescent Green/Cyan/Red Peak-Level Meter Display (x=23..30, y=25..29)
    c.fill_rect(23, 25, 30, 29, kr[0])
    bars = [gn[4], gn[5], yl[5], gn[4], yl[4], rd[4]]
    for bi, bx in enumerate(range(24, 30)):
        bh = 2 if bi % 2 == 0 else 3
        for by in range(28, 28 - bh, -1):
            c.set(bx, by, bars[bi])
    c.set(29, 26, rd[4])  # red peak hold dot!

    # Walnut shelf divider (y=32)
    c.hline(15, 32, 32, wd[4])

    # Tier 3 (y=33..42): Packed Vertical 12" Vinyl LP Record Jackets with Japanese Obi Strips!
    spine_cols = [
        rd[3], cr[5], bl[3], yl[4], kr[2], or_[3], gn[3],
        wh[5], rd[4], bl[4], cr[4], sl[4], yl[5], P["pink"][3], P["teal"][3], cr[5],
    ]
    for idx_v, vx in enumerate(range(16, 32)):
        sc = spine_cols[idx_v % len(spine_cols)]
        c.vline(vx, 34, 42, sc)
        # Japanese obi-strip top band on alternating records
        if idx_v % 3 == 0:
            c.set(vx, 34, rd[4])
            c.set(vx, 35, wh[6])
        elif idx_v % 3 == 1:
            c.set(vx, 34, yl[4])
    # Featured front-leaning Jazz/City-Pop LP Sleeve on right side of bin (x=26..31, y=34..42)
    c.fill_rect(26, 34, 31, 42, bl[3])
    c.vline(26, 34, 42, rd[4])        # classic red Japanese obi sash on left of LP cover!
    c.vline(27, 34, 42, wh[6])
    c.fill_rect(28, 36, 30, 39, yl[4])
    c.set(29, 37, or_[4])

    # Yellow Akiba Hi-Fi Shop spec tag on top-right speaker corner
    _draw_pop_tag(c, 36, 17, 5)

    # Bottom walnut rack plinth (y=43..44)
    c.hline(15, 32, 43, wd[4])
    c.hline(14, 33, 44, dw[1])

    c.save("jp-j10-retro-audio-stack")


# ==============================================================================
# 5. jp-j10-camera-lens-case (48x32, 3x2, Class B) — 중고 카메라·렌즈 유리 진열장
# ==============================================================================
def gen_camera_lens_case() -> None:
    """
    Akiba camera shop glass cabinet neatly arranged with classic silver film SLRs,
    telephoto lenses and yellow price stickers.
    """
    c = Canvas(48, 32)
    gl = P["glass"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    nv = P["navy"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 28, 44, 30, pv[0], pv[1])

    # --- 1. Class B 7px 3/4 Brushed-Aluminum & Glass Counter Top (x=3..44, y=5..11) ---
    _draw_top_plane(c, 3, 5, 44, 11, sl[1], gl[3], gl[4], gl[5], gl[6], sl[2])
    # Brushed silver aluminum outer frame & crisp diagonal glass reflection streaks on top plane
    c.stroke_rect(3, 5, 44, 10, sl[2])
    c.hline(4, 43, 5, sl[5])
    c.hline(4, 43, 10, wh[6])
    for gx in (9, 22, 35):
        c.line(gx, 9, gx + 3, 6, wh[6])
        c.line(gx + 2, 9, gx + 4, 7, gl[6])
    # Small blue/yellow velvet lens-inspection pad resting on right corner of glass top (x=35..41, y=6..8)
    c.fill_rect(35, 6, 41, 8, nv[3])
    c.hline(35, 41, 6, nv[4])

    # --- 2. Illuminated Two-Tier Glass Vitrine Body (x=3..44, y=12..23) ---
    c.fill_rect(3, 12, 44, 23, sl[1])
    # Silver aluminum vertical corner mullions + center sliding glass seam (x=24)
    c.vline(4, 12, 23, sl[5])
    c.vline(43, 12, 23, sl[4])
    # Deep velvet-navy illuminated showcase interior (x=5..42, y=12..23)
    c.fill_rect(5, 12, 42, 23, nv[0])
    # Warm-white LED showcase top strip light (y=12)
    c.hline(5, 42, 12, wh[6])

    # --- Upper Glass Shelf (y=13..17): Three Classic Silver-Top 35mm Film SLR Cameras! ---
    def draw_vintage_slr(cx: int, cy: int, silver_body: bool = True) -> None:
        """Draws a crisp 7x4 vintage Japanese 35mm SLR camera with pentaprism hump & round lens."""
        top_col = wh[6] if silver_body else kr[3]
        grip_col = kr[1]
        # Silver top plate (cx..cx+6, cy+1) + center pentaprism hump (cx+2..cx+4, cy)
        c.hline(cx, cx + 6, cy + 1, top_col)
        c.hline(cx + 2, cx + 4, cy, top_col)
        c.set(cx + 1, cy, sl[5])       # shutter dial knob
        c.set(cx + 5, cy, sl[4])       # film rewind crank
        # Black leatherette lower camera body (cx..cx+6, cy+2..cy+3)
        c.fill_rect(cx, cy + 2, cx + 6, cy + 3, grip_col)
        # Center protruding circular glass lens barrel (cx+2..cx+4, cy+1..cy+3)
        c.fill_rect(cx + 2, cy + 1, cx + 4, cy + 3, sl[4])
        c.fill_rect(cx + 2, cy + 2, cx + 3, cy + 3, gl[2])
        c.set(cx + 2, cy + 2, gl[6])   # cyan lens coating glint!

    draw_vintage_slr(7, 13, silver_body=True)    # Nikon FM2 / Olympus OM style silver SLR
    draw_vintage_slr(19, 13, silver_body=False)  # Pro black F3 SLR with red grip stripe!
    c.vline(20, 14, 16, rd[4])
    draw_vintage_slr(31, 13, silver_body=True)   # Rangefinder / Pentax Spotmatic silver SLR

    # Tiny yellow Akiba grade/price stickers ("AB ¥29,800") beside each camera (y=15..16)
    for tx in (15, 27, 39):
        c.fill_rect(tx, 15, tx + 2, 16, yl[4])
        c.set(tx, 15, rd[4])

    # Crisp pale-aqua Glass Middle Shelf Bar (y=18)
    c.hline(5, 42, 18, gl[5])

    # --- Lower Shelf (y=19..23): Upright Telephoto Zooms & Prime Camera Lenses ---
    # 1. Tall Pro White L-Series Telephoto Lens with Red Ring (x=7..9, y=19..23)
    c.fill_rect(7, 19, 9, 23, wh[5])
    c.hline(7, 9, 19, kr[1])   # front hood
    c.hline(7, 9, 20, rd[4])   # iconic red L-ring!
    c.vline(9, 21, 23, cw[3])
    c.fill_rect(10, 22, 11, 23, yl[4])  # yellow price card

    # 2. Medium Black 85mm Fast Prime Lens with Gold Ring (x=13..16, y=20..23)
    c.fill_rect(13, 20, 16, 23, kr[2])
    c.hline(13, 16, 20, gl[5])  # multi-coated front glass element
    c.hline(13, 16, 21, yl[4])  # gold ring
    c.fill_rect(17, 22, 18, 23, yl[4])

    # 3. Vintage Silver/Zebra Manual Prime Lens Pair (x=20..22 & x=26..28, y=20..23)
    c.fill_rect(20, 20, 22, 23, sl[5])
    c.hline(20, 22, 20, gl[4])
    c.hline(20, 22, 22, kr[1])

    c.fill_rect(26, 19, 28, 23, kr[1])
    c.hline(26, 28, 19, gl[5])
    c.hline(26, 28, 21, sl[4])
    c.fill_rect(29, 22, 30, 23, yl[4])

    # 4. Second White/Silver Telephoto + Vintage Leather Lens Case on right (x=32..34, x=37..40)
    c.fill_rect(32, 19, 34, 23, cw[4])
    c.hline(32, 34, 20, kr[2])
    c.fill_rect(37, 20, 40, 23, wd[4])
    c.hline(37, 40, 20, cd_col := P["cedar"][5])
    c.fill_rect(41, 22, 42, 23, yl[4])

    # Center vertical glass door overlap seam + subtle diagonal glass reflection
    c.vline(24, 12, 23, gl[4])
    c.line(8, 22, 11, 19, gl[5])
    c.line(34, 16, 36, 14, gl[6])

    # --- 3. Lower Walnut & Dark-Steel Cabinet Plinth (x=3..44, y=24..28) ---
    c.fill_rect(3, 24, 44, 28, dw[1])
    c.hline(4, 43, 24, sl[5])  # lower aluminum glass track rail
    c.fill_rect(4, 25, 43, 27, wd[3])
    c.hline(4, 43, 25, wd[4])
    c.vline(24, 25, 27, dw[1])
    # Brass trim accent & yellow "USED CAMERA / 中古カメラ" sticker badge on plinth
    c.fill_rect(14, 25, 20, 27, yl[4])
    c.hline(15, 19, 26, rd[3])

    c.save("jp-j10-camera-lens-case")


# ==============================================================================
# 6. jp-j10-led-strip-display (48x48, 3x3, Class A) — 네온·LED 부품 테스트 벽판
# ==============================================================================
def gen_led_strip_display() -> None:
    """
    Electronics stall demo pegboard glowing with multicolored LED strips,
    digital 7-segment displays, toggle switches and coiled hookup wires.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A 7px 3/4 Industrial Steel Demo Board Canopy (x=3..44, y=2..8) ---
    _draw_top_plane(c, 3, 2, 44, 8, kr[1], sl[2], sl[3], sl[4], sl[6], kr[0])
    # Top-mounted silver 12V DC Switching Power Supply cage on left of roof (x=7..16, y=3..5)
    c.fill_rect(7, 3, 16, 5, sl[5])
    c.hline(8, 15, 4, sl[3])
    c.set(15, 4, gn[5])  # green 12V power indicator LED

    # Main Steel & Dark Pegboard Cabinet Frame (x=3..44, y=9..45) — strict vertical edges
    c.fill_rect(3, 9, 44, 45, kr[1])
    c.vline(4, 9, 44, sl[4])
    c.vline(43, 9, 44, sl[3])

    # --- 2. Header Marquee Band (x=5..42, y=9..12): Yellow/Blue "LED TEST 12V/5V" Fascia ---
    c.fill_rect(5, 9, 42, 12, nv[2])
    c.hline(5, 42, 9, yl[4])
    c.hline(5, 42, 12, sl[3])
    # Bold glowing "LED" pixel badge on left (x=7..17, y=10..11)
    c.fill_rect(7, 10, 17, 11, yl[4])
    c.set(8, 10, rd[3])
    c.set(11, 10, rd[3])
    c.set(14, 10, rd[3])
    # Rainbow indicator pilot lamps across right of header (x=24..40, y=10..11)
    for lx, lcol in ((25, rd[4]), (28, or_[4]), (31, yl[5]), (34, gn[5]), (37, tl[5]), (40, pk[4])):
        c.fill_rect(lx, 10, lx + 1, 11, lcol)
        c.set(lx, 10, wh[6])

    # --- 3. Dark Demo Pegboard Interior (x=5..42, y=13..35) ---
    c.fill_rect(5, 13, 42, 35, kr[0])
    # Subtle perforated pegboard dot grid on dark background
    for py in range(14, 35, 3):
        for px in range(6, 42, 3):
            c.set(px, py, kr[2])

    # Zone A (Left, x=6..23, y=14..28): 6 Vertical & Horizontal Glowing 5050 RGB LED Demo Strips!
    # Vertical glowing LED strips (x=7..8 Red, x=10..11 Warm-Amber, x=13..14 Emerald, x=16..17 Cyan, x=19..20 Royal-Blue, x=22..23 Pink)
    strip_specs = [
        (7, rd[3], rd[5]),
        (10, or_[3], yl[5]),
        (13, gn[3], gn[5]),
        (16, tl[3], tl[5]),
        (19, bl[3], bl[5]),
        (22, pk[3], pk[5]),
    ]
    for sx, glow_col, core_col in strip_specs:
        # Soft lateral glow on adjacent column + bright white/colored diode emitters every 2px!
        c.vline(sx, 14, 27, glow_col)
        c.vline(sx + 1, 14, 27, glow_col)
        for dy in range(15, 27, 2):
            c.set(sx, dy, wh[6] if dy % 4 == 1 else core_col)
            c.set(sx + 1, dy, core_col)
        # Tiny white 2-pin JST wire connector at bottom of each LED strip (y=28)
        c.hline(sx, sx + 1, 28, wh[5])

    # Zone B (Top-Right, x=25..41, y=14..21): Green PCB Breakout Board with Glowing Red 7-Segment Display!
    c.fill_rect(25, 14, 41, 21, gn[2])
    c.stroke_rect(25, 14, 41, 21, gn[3])
    # Corner silver mounting screws
    for mx, my in ((26, 15), (40, 15), (26, 20), (40, 20)):
        c.set(mx, my, sl[6])
    # Dark 3-digit 7-segment display module window (x=27..37, y=16..19) showing bright red/orange digits!
    c.fill_rect(27, 16, 37, 19, kr[0])
    for dx_d in (28, 31, 34):
        c.fill_rect(dx_d, 16, dx_d + 1, 19, rd[4])
        c.set(dx_d, 16, or_[5])
        c.set(dx_d + 1, 18, yl[5])
    # Tiny green/cyan status LEDs on right of PCB
    c.set(39, 17, gn[5])
    c.set(39, 19, tl[5])

    # Zone C (Mid-Right, x=25..41, y=23..29): Brushed Aluminum Toggle-Switch & Push-Button Test Panel!
    c.fill_rect(25, 23, 41, 29, sl[4])
    c.hline(25, 41, 23, wh[6])
    c.hline(25, 41, 29, sl[2])
    # 3 Chrome toggle switches with red/green pilot LEDs above (x=27, 30, 33)
    for sw_i, sw_x in enumerate((27, 30, 33)):
        c.set(sw_x, 24, gn[5] if sw_i != 1 else rd[4])  # lit status indicator
        c.set(sw_x, 26, kr[1])                          # switch nut bushing
        c.set(sw_x, 25 if sw_i % 2 == 0 else 27, wh[6]) # chrome toggle lever up/down!
    # Red & Yellow arcade momentary test buttons + black rotary PWM dimmer knob on right (x=36..40)
    c.fill_rect(36, 24, 37, 25, rd[4])
    c.fill_rect(36, 27, 37, 28, yl[4])
    c.fill_rect(39, 25, 40, 27, kr[1])
    c.set(39, 25, wh[5])

    # Zone D (Lower Pegboard Row, x=6..41, y=30..35): Coiled Hookup Wire Spools & LED Tape Reels!
    reel_cols = [rd[4], yl[4], gn[4], bl[4], wh[5], or_[4]]
    for ri, rx in enumerate(range(7, 41, 6)):
        if rx + 3 > 41:
            break
        rc = reel_cols[ri % len(reel_cols)]
        # Round mini reel of LED strip / hookup wire (4x4 px) with dark hub
        c.fill_rect(rx, 31, rx + 3, 34, rc)
        c.fill_rect(rx + 1, 32, rx + 2, 33, kr[1])
        c.set(rx, 31, wh[6])  # plastic flange glint
    _draw_pop_tag(c, 25, 30, 4)

    # --- 4. Stepped Lower Counter Shelf & Storage Drawers (x=3..44, y=36..45) ---
    c.hline(4, 43, 36, sl[5])  # 2px stepped ledge highlight
    c.hline(4, 43, 37, sl[3])
    c.fill_rect(4, 38, 43, 44, tl[2] if False else P["tile"][2])
    # 3 neat steel supply drawers at base (x=6..16, 19..28, 31..41, y=39..43)
    for dx1, dx2 in ((6, 16), (19, 28), (31, 41)):
        c.fill_rect(dx1, 39, dx2, 43, sl[3])
        c.hline(dx1, dx2, 39, sl[5])
        c.hline(dx1 + 3, dx2 - 3, 41, kr[1])  # drawer pull slot
        c.set(dx1 + 1, 40, yl[4])             # tiny yellow bin label
    c.hline(3, 44, 44, kr[1])

    c.save("jp-j10-led-strip-display")


# ==============================================================================
# 7. jp-j10-cable-bundle-rack (48x48, 3x3, Class A) — HDMI·오디오 케이블 걸이 선반
# ==============================================================================
def gen_cable_bundle_rack() -> None:
    """
    Tall metal Akiba electronics shop pegboard hung densely with coiled black,
    blue and red USB/HDMI/power cables.
    """
    c = Canvas(48, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    gn = P["green"]
    gl = P["glass"]
    tile = P["tile"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A 7px 3/4 Brushed-Steel Gondola Top Canopy (x=3..44, y=2..8) ---
    _draw_top_plane(c, 3, 2, 44, 8, kr[1], sl[3], sl[4], sl[5], wh[5], sl[2])

    # Main Tall Metal Gondola Frame (x=3..44, y=9..45) — strict vertical sides
    c.fill_rect(3, 9, 44, 45, kr[1])
    c.vline(4, 9, 43, sl[5])
    c.vline(43, 9, 43, sl[3])

    # --- 2. Royal-Blue & Yellow Akiba Category Header Sign ("HDMI / USB / AUDIO", x=5..42, y=9..12) ---
    c.fill_rect(5, 9, 42, 12, bl[2])
    c.hline(5, 42, 9, yl[4])
    # Color-coded category tabs across header
    c.fill_rect(6, 10, 14, 11, yl[4])    # HDMI Gold tab
    c.set(8, 10, kr[1])
    c.set(11, 10, rd[3])
    c.fill_rect(16, 10, 24, 11, wh[6])   # USB 3.0 tab
    c.hline(17, 22, 10, bl[3])
    c.fill_rect(26, 10, 34, 11, rd[4])   # AUDIO / RCA tab
    c.hline(27, 32, 10, wh[6])
    c.fill_rect(36, 10, 41, 11, gn[4])   # LAN / AC tab

    # --- 3. Metallic Perforated Pegboard Back Panel (x=5..42, y=13..36) ---
    c.fill_rect(5, 13, 42, 36, cw[2])
    # Crisp perforated pegboard micro-hole grid
    for py in range(14, 36, 2):
        for px in range(6, 42, 2):
            c.set(px, py, sl[3])

    # Upper Tier of 4 Densely Hung Coiled Cable Bundles (y=14..22)
    # 1. Thick Black Braided 4K HDMI Cables with Gold Plugs (x=6..12)
    _draw_cable_coil(c, 6, 14, kr[0], kr[2], yl[5], yl[4])
    # 2. Electric-Blue High-Speed USB 3.0 / CAT6 LAN Cables with Silver Tips (x=15..21)
    _draw_cable_coil(c, 15, 14, bl[2], bl[4], wh[6], wh[6])
    # 3. Crimson-Red Shielded Audio / Guitar TRS Cables with Gold Plugs (x=25..31)
    _draw_cable_coil(c, 25, 14, rd[2], rd[4], yl[5], yl[4])
    # 4. Crisp Cool-White USB-C PD Braided Cords (x=34..40)
    _draw_cable_coil(c, 34, 14, cw[2], wh[6], sl[5], bl[4])

    # Mid-rack horizontal steel pegbar + yellow Akiba price strip (y=24)
    c.hline(5, 42, 24, sl[4])
    for px_tag in (7, 16, 26, 35):
        c.hline(px_tag, px_tag + 4, 24, yl[4])
        c.set(px_tag, 24, rd[4])

    # Lower Tier of 4 Densely Hung Coiled Cable Bundles (y=26..34)
    # 1. Teal-Cyan Shielded DisplayPort / VGA Monitor Cables (x=6..12)
    _draw_cable_coil(c, 6, 26, tl[2], tl[4], bl[3], wh[5])
    # 2. Heavy Black 3-Prong AC Power Cords with Orange Safety Tag (x=15..21)
    _draw_cable_coil(c, 15, 26, kr[0], kr[2], sl[5], or_[4])
    # 3. Classic Tri-Color RCA Composite AV Cables (Yellow/Red/White tips! x=25..31)
    _draw_cable_coil(c, 25, 26, kr[1], sl[3], yl[5], yl[4])
    c.set(27, 32, rd[4])   # Red right-audio RCA plug
    c.set(28, 32, wh[6])   # White left-audio RCA plug
    c.set(29, 32, yl[5])   # Yellow video RCA plug
    # 4. Crimson/Navy Optical & Extension Cords (x=34..40)
    _draw_cable_coil(c, 34, 26, nv[2], bl[3], yl[5], rd[4])

    # --- 4. Bottom Base Wire Basket Shelf with Bulk Adapter Bags (x=3..44, y=37..45) ---
    # 3px protruding lower bin top plane (y=37..39)
    c.hline(4, 43, 37, sl[5])
    c.fill_rect(4, 38, 43, 41, tile[1])
    # Clear bagged HDMI/USB gender-changer adapters & yellow bargain tags inside lower bin!
    bag_cols = [wh[6], yl[4], bl[4], rd[4], gn[4], cw[4]]
    for bi, bx in enumerate(range(6, 41, 6)):
        c.fill_rect(bx, 38, bx + 4, 40, gl[4])
        c.set(bx, 38, wh[6])
        c.fill_rect(bx + 1, 39, bx + 2, 40, bag_cols[bi % len(bag_cols)])
        c.set(bx + 3, 39, yl[5])
    # Front wire-mesh lip & dark steel base kickplate (y=42..45)
    c.hline(4, 43, 42, sl[5])
    c.fill_rect(4, 43, 43, 44, sl[2])
    for wx in range(6, 42, 3):
        c.set(wx, 43, kr[1])
    c.hline(3, 44, 45, kr[1])

    c.save("jp-j10-cable-bundle-rack")


# ==============================================================================
# 8. jp-j10-solder-repair-desk (48x32, 3x2, Class B) — 전자공작 수리 작업대와 오실로스코프
# ==============================================================================
def gen_solder_repair_desk() -> None:
    """
    Compact Akiba repair bench topped with green-wave oscilloscope, soldering iron,
    multimeter and disassembled circuit board. NO people.
    """
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    gn = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    tile = P["tile"]
    pv = P["pavement"]

    # Ground contact shadow under legs & drawer pedestal
    c.shadow_rect(3, 28, 44, 30, pv[0], pv[1])

    # --- 1. Deep 3/4 Workbench Tabletop (x=3..44, y=10..19: 8px top + 1px front bevel + 1px overhang) ---
    _draw_top_plane(c, 3, 10, 44, 19, dw[1], cd[3], cd[4], cd[5], cd[6], dw[2], grain=True)

    # Green ESD Anti-Static Soldering Mat laid centrally on desk (x=17..35, y=11..17)
    c.fill_rect(17, 11, 35, 17, gn[2])
    c.stroke_rect(17, 11, 35, 17, gn[3])
    c.set(18, 12, wh[5])  # ESD ground snap button in top-left corner

    # --- 2. Benchtop Instruments & Electronics Work-in-Progress (Class B) ---
    # A. Boxy Cream/Grey Bench Oscilloscope on Top-Left (x=5..16, y=3..15)
    # 3px 3/4 instrument top case (y=3..5) + front bezel (y=6..15)
    c.fill_rect(5, 3, 16, 15, kr[1])
    c.fill_rect(6, 4, 15, 5, cw[4])
    c.hline(6, 14, 4, wh[6])
    c.fill_rect(6, 6, 15, 14, cw[3])
    c.hline(6, 15, 6, wh[5])
    # Recessed dark-teal CRT graticule screen (x=7..12, y=7..12) displaying glowing green sine wave!
    c.fill_rect(7, 7, 12, 12, tl[0])
    # Bright glowing phosphor-green sine waveform across screen!
    c.set(7, 10, gn[4])
    c.set(8, 8, gn[5])
    c.set(9, 9, wh[6])
    c.set(10, 11, gn[5])
    c.set(11, 10, gn[5])
    c.set(12, 8, gn[4])
    # Oscilloscope right control column: rotary time/div knobs & BNC probe jacks (x=13..15, y=7..13)
    c.set(14, 7, rd[4])   # power button
    c.set(14, 9, sl[2])   # CH1 volts knob
    c.set(14, 11, sl[2])  # timebase knob
    c.set(13, 13, sl[5])  # CH1 BNC port
    c.set(15, 13, sl[5])  # CH2 BNC port
    # Coiled scope probe cable leading onto the green ESD mat (x=13..19, y=14..15)
    c.line(13, 14, 19, 14, kr[2])
    c.set(19, 14, rd[4])  # red IC hook clip attached to PCB!

    # B. Disassembled Circuit Board (PCB) on Green ESD Mat (x=19..29, y=12..16)
    c.fill_rect(19, 12, 29, 16, tl[2])
    c.hline(19, 29, 12, tl[4])
    # Black QFP IC microcontroller chip in center + gold edge connector pins + electrolytic capacitors
    c.fill_rect(22, 13, 24, 15, kr[1])
    c.set(21, 13, sl[6])
    c.set(25, 14, sl[6])
    c.set(27, 13, bl[4])  # blue capacitor cylinder
    c.set(28, 15, yl[4])
    c.hline(20, 28, 16, yl[5])  # gold PCI/cartridge edge fingers!

    # C. Blue/Yellow Hakko-Style Soldering Station & Iron Stand at Back-Right (x=28..36, y=5..12)
    # Temperature controller box (x=28..33, y=5..11)
    c.fill_rect(28, 5, 33, 11, bl[2])
    c.hline(28, 33, 5, bl[4])
    c.hline(28, 33, 6, yl[4])           # iconic Hakko yellow trim stripe!
    c.fill_rect(29, 7, 31, 8, kr[0])    # digital LED window
    c.set(29, 7, rd[4])                 # glowing red "350°" LED digits
    c.set(30, 8, rd[5])
    c.set(32, 9, yl[4])                 # temp dial knob
    # Angled silver Soldering Iron resting in spring holder + yellow brass-wool sponge tray (x=34..37, y=6..12)
    c.fill_rect(34, 9, 37, 12, sl[3])
    c.fill_rect(35, 10, 36, 11, yl[4])  # cleaning sponge
    c.line(34, 9, 36, 5, sl[6])         # angled hot iron tip pointing safely up-right
    c.set(34, 8, bl[3])                 # blue insulated handle grip

    # D. Bright Yellow Handheld Digital Multimeter on Right of Desk (x=37..42, y=11..16)
    c.fill_rect(37, 11, 42, 16, yl[4])
    c.stroke_rect(37, 11, 42, 16, or_[3])
    c.fill_rect(38, 12, 41, 13, cw[4])  # grey LCD readout
    c.set(39, 14, kr[1])                # central range selector dial
    c.set(38, 15, rd[4])                # red V/Ω jack + lead
    c.set(40, 15, kr[1])                # black COM jack
    c.line(36, 16, 38, 15, rd[4])       # red test probe wire

    # --- 3. Under-Desk Steel Legs, Suspended Tool Drawer Unit & Lower Shelf (y=20..29) ---
    # Rear legs (darker, 1px shorter at y=27 for 3/4 depth)
    c.fill_rect(7, 20, 8, 27, sl[1])
    c.fill_rect(28, 20, 29, 27, sl[1])

    # Lower Parts Cross-Shelf between left legs and drawer pedestal (x=6..30, y=24..26)
    c.hline(6, 30, 24, sl[4])
    c.hline(6, 30, 25, sl[2])
    # Spare grey component organizer box & solder wire spool sitting on lower shelf (y=21..23)
    c.fill_rect(10, 21, 16, 23, tile[3])
    c.hline(10, 16, 21, cw[4])
    c.set(13, 22, yl[4])
    # Roll of solder wire & flux bottle (x=19..24, y=21..23)
    c.fill_rect(19, 21, 21, 23, sl[5])
    c.set(20, 22, bl[3])
    c.fill_rect(23, 21, 24, 23, or_[4])

    # Suspended 2-Drawer Steel Tool Pedestal on Right (x=30..41, y=20..27)
    c.fill_rect(30, 20, 41, 27, kr[1])
    c.fill_rect(31, 20, 40, 23, tile[2])
    c.hline(34, 37, 21, sl[5])  # top drawer handle
    c.fill_rect(31, 24, 40, 26, tile[2])
    c.hline(34, 37, 25, sl[5])  # bottom drawer handle

    # Front Left & Front Right Heavy Steel Bench Legs (x=4..6 and x=41..43, y=20..28)
    for lx in (4, 41):
        c.fill_rect(lx, 20, lx + 2, 28, kr[1])
        c.vline(lx + 1, 20, 27, sl[4])
        c.hline(lx, lx + 2, 28, sl[5])  # leveling foot pad

    c.save("jp-j10-solder-repair-desk")


# ==============================================================================
# 9. jp-j10-electronics-arch (64x48, 4x3, Class A) — 아키바 전기상가 복도 네온 아치
# ==============================================================================
def gen_electronics_arch() -> None:
    """
    Retro Akihabara Radio-Department narrow arcade corridor overhead sign arch with
    yellow/blue Japanese electronics signage. Open walkthrough center, NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # Separate ground contact shadows under Left Pillar (x=2..16) & Right Pillar (x=47..61)
    # Center walkthrough (x=17..46, y=20..47) remains 100% open & transparent!
    c.shadow_rect(2, 44, 16, 46, pv[0], pv[1])
    c.shadow_rect(47, 44, 61, 46, pv[0], pv[1])

    # --- 1. Class A 7px 3/4 Industrial Roof Beam & Conduit Canopy (x=2..61, y=2..8) ---
    _draw_top_plane(c, 2, 2, 61, 8, kr[1], nv[1], nv[2], sl[4], sl[6], kr[0])
    # Rooftop galvanized conduit pipe & twin junction transformer boxes (authentic Radio-Center detail!)
    c.hline(6, 57, 4, sl[5])
    c.hline(6, 57, 5, sl[2])
    for jx in (9, 49):
        c.fill_rect(jx, 3, jx + 5, 6, sl[4])
        c.hline(jx, jx + 5, 3, wh[5])
        c.set(jx + 1, 5, rd[4])  # tiny power pilot light

    # --- 2. Overhead Illuminated Akihabara Electric-Town Lightbox Arch Fascia (x=2..61, y=9..18) ---
    c.fill_rect(2, 9, 61, 18, kr[1])
    # Glowing Red-Orange & Cyan Neon Perimeter Tube Frame around main signboard!
    c.hline(3, 60, 9, rd[4])
    c.hline(3, 60, 17, tl[5])
    c.vline(3, 9, 17, rd[4])
    c.vline(60, 9, 17, rd[4])

    # Left Sign Bay (x=4..15, y=10..16): Royal-Blue Panel with Glowing Yellow Lightning/Radio Emblem!
    c.fill_rect(4, 10, 15, 16, bl[2])
    c.stroke_rect(5, 11, 14, 15, bl[4])
    # Crisp pixel electric lightning bolt icon (x=8..11, y=11..15)
    c.line(10, 11, 8, 13, yl[5])
    c.hline(8, 11, 13, wh[6])
    c.line(11, 13, 9, 15, yl[5])

    # Center Main Backlit Yellow Acrylic Signboard (x=16..47, y=10..16):
    # Classic Akihabara "秋葉原 / ラジオ会館 / 電気街" yellow-and-navy bold Japanese electronics fascia!
    c.fill_rect(16, 10, 47, 16, yl[4])
    c.hline(16, 47, 10, yl[5])
    c.vline(16, 10, 16, sl[3])
    c.vline(47, 10, 16, sl[3])

    # 4 crisp bold Japanese Kanji/Katakana-inspired pixel glyphs in dark navy + red shadow across center fascia (y=11..15):
    # Glyph 1 (x=19..23, '電' style): top bar + window + vertical hook
    c.hline(19, 23, 11, nv[1])
    c.stroke_rect(19, 12, 23, 14, nv[1])
    c.vline(21, 11, 15, nv[1])
    c.hline(21, 23, 15, rd[3])

    # Glyph 2 (x=26..30, '気' style): upper radials + cross strokes
    c.hline(26, 30, 11, nv[1])
    c.hline(27, 30, 13, nv[1])
    c.vline(30, 12, 15, nv[1])
    c.line(26, 15, 29, 12, rd[3])

    # Glyph 3 (x=33..37, '街' / '館' style): left radical + center tower + right gate
    c.vline(33, 11, 15, nv[1])
    c.hline(35, 37, 11, nv[1])
    c.hline(35, 37, 13, nv[1])
    c.hline(34, 37, 15, nv[1])
    c.vline(36, 11, 15, rd[3])

    # Glyph 4 (x=40..44, Red Circle "AKIBA" Stamp Seal + Radio Wave arcs!)
    c.fill_rect(40, 11, 44, 15, rd[3])
    c.hline(41, 43, 12, wh[6])
    c.hline(41, 43, 14, yl[5])
    c.set(42, 13, wh[6])

    # Right Sign Bay (x=48..59, y=10..16): Royal-Blue Panel with "IC・PC" Badge & Pilot LEDs
    c.fill_rect(48, 10, 59, 16, bl[2])
    c.stroke_rect(49, 11, 58, 15, bl[4])
    # Mini green IC chip icon with silver pins
    c.fill_rect(51, 12, 55, 14, kr[1])
    c.hline(51, 55, 11, sl[6])
    c.hline(51, 55, 15, sl[6])
    c.set(52, 13, gn[5])
    c.set(54, 13, yl[5])
    c.set(57, 12, rd[4])
    c.set(57, 14, gn[5])

    # Under-arch soffit beam + bright white/cyan fluorescent corridor tube along soffit (y=18..19)
    c.hline(16, 47, 18, kr[1])
    c.hline(18, 45, 19, wh[6])
    c.set(17, 19, tl[4])
    c.set(46, 19, tl[4])

    # Angled steel corner gusset brackets framing the open 28px walkthrough (y=19..22)
    for bx, step in ((16, 1), (47, -1)):
        c.vline(bx, 19, 22, sl[3])
        c.vline(bx + step, 19, 21, tl[5])
        c.set(bx + step * 2, 19, sl[4])
        c.set(bx + step * 2, 20, tl[4])

    # --- 3. Left & Right Arcade Pillars Clad in Stacked Akiba Tenant Directory Lightboxes (y=19..45) ---
    pillar_signs = [
        (yl[4], rd[3], kr[1]),   # 1F: Yellow/Red "PARTS & LED"
        (wh[6], bl[3], nv[1]),   # 2F: White/Blue "PC & GPU"
        (rd[3], yl[5], wh[6]),   # 3F: Red/Yellow "JUNK & CABLE"
        (tl[4], nv[2], wh[6]),   # 4F: Cyan/Navy "RETRO AUDIO"
    ]
    for px1, px2, is_left in ((3, 15, True), (48, 60, False)):
        # Dark steel pillar housing (strict vertical walls!)
        c.fill_rect(px1, 19, px2, 45, kr[1])
        c.vline(px1 + 1, 19, 43, sl[4])
        c.vline(px2 - 1, 19, 43, sl[2])

        # Silver exposed electrical conduit pipe running down inner edge of each pillar
        cond_x = px2 - 2 if is_left else px1 + 2
        sx1 = px1 + 2 if is_left else px1 + 4
        sx2 = px2 - 4 if is_left else px2 - 2
        c.vline(cond_x, 19, 42, sl[5])
        for clamp_y in (22, 28, 34, 40):
            c.set(cond_x, clamp_y, wh[6])

        # 4 stacked glowing mini tenant directory plaques (y=20..39)
        for idx_s, (bg, acc1, acc2) in enumerate(pillar_signs):
            sy = 20 + idx_s * 5
            b_col, a1, a2 = (bg, acc1, acc2) if is_left else pillar_signs[(idx_s + 2) % 4]
            c.fill_rect(sx1, sy, sx2, sy + 3, b_col)
            c.hline(sx1, sx2, sy, a1)
            c.hline(sx1 + 1, sx2 - 1, sy + 2, a2)

        # Yellow-and-dark-steel hazard bumper stripe near floor (y=41..42)
        for hx in range(px1 + 2, px2 - 1):
            c.set(hx, 41, yl[4] if (hx % 2 == 0) else kr[1])
            c.set(hx, 42, yl[4] if (hx % 2 == 1) else kr[1])

        # Heavy anchored steel pillar base plinth (y=43..45)
        c.fill_rect(px1, 43, px2, 45, sl[2])
        c.hline(px1 + 1, px2 - 1, 43, sl[5])
        c.hline(px1, px2, 45, kr[0])

    c.save("jp-j10-electronics-arch")


# ==============================================================================
# 10. jp-j10-shipping-carton-pc (32x32, 2x2, Class B) — 전자상가 부품 골판지 박스 더미
# ==============================================================================
def gen_shipping_carton_pc() -> None:
    """
    Neatly stacked brown cardboard electronics import cartons labeled with fragile
    arrows and shrink-wrapped component trays.
    """
    c = Canvas(32, 32)
    cd = P["cedar"]
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 28, 29, 30, pv[0], pv[1])

    # Low dark-blue plastic shop skid / mini pallet platform at base (x=3..28, y=26..28)
    c.fill_rect(3, 26, 28, 28, nv[1])
    c.hline(3, 28, 26, bl[3])
    # Skid fork openings at bottom (y=28)
    for gap_x in (8, 9, 15, 16, 22, 23):
        c.set(gap_x, 28, pv[0])

    # --- 1. Bottom-Left Large Master Corrugated Carton (x=3..18, y=13..26) ---
    # 5px 3/4 Kraft cardboard top plane (y=13..17)
    _draw_top_plane(c, 3, 13, 18, 17, dw[2], cd[3], cd[4], cd[5], cd[6], wd[2])
    # Tan kraft packing tape strip running horizontally across top seam
    c.hline(4, 17, 15, cr[4])
    # Master carton front face (x=3..18, y=18..26)
    c.fill_rect(3, 18, 18, 26, dw[2])
    c.fill_rect(4, 18, 17, 25, cd[4])
    c.vline(4, 18, 25, cd[5])
    c.vline(17, 18, 25, cd[3])
    # Vertical packing tape flap overhang on front center (x=10..11, y=18..19)
    c.fill_rect(10, 18, 11, 19, cr[5])
    # White barcode shipping waybill label on front-left (x=5..9, y=20..24)
    c.fill_rect(5, 20, 9, 24, wh[6])
    c.hline(6, 8, 21, bl[3])
    c.hline(6, 8, 23, kr[2])
    # Red "THIS SIDE UP ↑↑ / FRAGILE" twin arrow stencil on front-right (x=12..16, y=20..24)
    c.vline(13, 20, 23, rd[3])
    c.set(12, 21, rd[3])
    c.vline(15, 20, 23, rd[3])
    c.set(16, 21, rd[3])
    c.hline(12, 16, 24, rd[2])

    # --- 2. Bottom-Right Buff Electronics Import Carton (x=18..29, y=15..26) ---
    _draw_top_plane(c, 18, 15, 29, 19, dw[2], cr[2], cr[3], cr[4], cr[5], cd[2])
    # Blue "PC PARTS" security tape across top
    c.hline(19, 28, 17, bl[4])
    # Front face (x=18..29, y=20..26)
    c.fill_rect(18, 20, 29, 26, dw[2])
    c.fill_rect(19, 20, 28, 25, cr[3])
    c.vline(19, 20, 25, cr[4])
    c.fill_rect(23, 20, 24, 21, bl[4])  # blue tape tab
    # Blue electronics RoHS/CE stencil box & white SKU label (x=20..27, y=22..24)
    c.stroke_rect(20, 22, 23, 24, bl[2])
    c.fill_rect(25, 22, 27, 24, wh[6])
    c.set(26, 23, kr[2])

    # --- 3. Upper-Left Stacked Smaller Component Box (x=5..16, y=4..14) ---
    # 5px 3/4 cardboard top plane (y=4..8)
    _draw_top_plane(c, 5, 4, 16, 8, dw[2], ch[4], cd[4], cd[5], cr[5], wd[2])
    c.hline(6, 15, 6, cr[5])  # center packing tape strip
    # Front face (x=5..16, y=9..14)
    c.fill_rect(5, 9, 16, 14, dw[2])
    c.fill_rect(6, 9, 15, 13, cd[4])
    c.fill_rect(10, 9, 11, 10, cr[5])  # tape flap
    # Bold red-and-white FRAGILE band + yellow price sticker
    c.fill_rect(7, 11, 11, 12, rd[3])
    c.set(8, 11, wh[6])
    c.set(10, 12, wh[6])
    c.fill_rect(13, 11, 14, 12, yl[4])

    # --- 4. Upper-Right Shrink-Wrapped Anti-Static IC Component Tray Stack (x=17..28, y=8..16) ---
    # Glossy clear shrink-film wrapped stack of blue/silver ESD IC trays strapped with yellow band!
    _draw_top_plane(c, 17, 8, 28, 12, sl[2], gl[3], gl[4], gl[5], wh[6], bl[2])
    # Dark IC microchip grid visible beneath clear top shrink-wrap (x=19..26, y=9..10)
    for ix in (19, 21, 24, 26):
        c.set(ix, 9, kr[2])
        c.set(ix, 10, sl[5])
    # Diagonal glossy plastic shrink-wrap specular highlight
    c.line(20, 10, 22, 9, wh[6])
    # Stacked tray front edges (x=17..28, y=13..16): 3 layered blue/silver ESD trays
    c.fill_rect(17, 13, 28, 16, sl[1])
    c.hline(18, 27, 13, bl[4])
    c.hline(18, 27, 14, cw[4])
    c.hline(18, 27, 15, bl[3])
    # Bright yellow polypropylene strapping band wrapping vertically over the tray stack & lower right box!
    c.vline(22, 8, 16, yl[5])
    c.vline(22, 16, 25, yl[4])

    c.save("jp-j10-shipping-carton-pc")


ITEMS = [
    ("jp-j10-parts-bin-counter", 4, 2, "B"),
    ("jp-j10-pc-gpu-showcase", 3, 3, "A"),
    ("jp-j10-junk-pc-wagon", 3, 2, "B"),
    ("jp-j10-retro-audio-stack", 3, 3, "A"),
    ("jp-j10-camera-lens-case", 3, 2, "B"),
    ("jp-j10-led-strip-display", 3, 3, "A"),
    ("jp-j10-cable-bundle-rack", 3, 3, "A"),
    ("jp-j10-solder-repair-desk", 3, 2, "B"),
    ("jp-j10-electronics-arch", 4, 3, "A"),
    ("jp-j10-shipping-carton-pc", 2, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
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
        "J10 Akihabara Electric Town, Radio-Center Parts Stalls & PC/Audio Shops - Batch j10_b06 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 10 + (266 - up.height) // 2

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

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_parts_bin_counter()
    gen_pc_gpu_showcase()
    gen_junk_pc_wagon()
    gen_retro_audio_stack()
    gen_camera_lens_case()
    gen_led_strip_display()
    gen_cable_bundle_rack()
    gen_solder_repair_desk()
    gen_electronics_arch()
    gen_shipping_carton_pc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
