#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Japanese Akihabara, Otaku, Retro Game Shop, Gacha & Maid Cafe — Batch j10_b09
(코스프레 스튜디오·캡슐호텔·VR·아키바 시설 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned cosplay studio, vanity, coin lockers, capsule pods & VR booth!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides)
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


def _draw_glyphs(
    c: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: RGBA,
    shadow: RGBA | None = None,
    spacing: int = 1,
) -> None:
    """Compact 3x5 / 4x5 pixel font helper for crisp 1x readable Akiba signage."""
    font_map: dict[str, list[str]] = {
        "T": ["111", "010", "010", "010", "010"],
        "A": ["010", "101", "111", "101", "101"],
        "X": ["101", "101", "010", "101", "101"],
        "F": ["111", "100", "110", "100", "100"],
        "R": ["110", "101", "110", "101", "101"],
        "E": ["111", "100", "110", "100", "111"],
        "V": ["101", "101", "101", "101", "010"],
        "M": ["10001", "11011", "10101", "10001", "10001"],
        "P": ["111", "101", "111", "100", "100"],
        "K": ["101", "101", "110", "101", "101"],
        "I": ["111", "010", "010", "010", "111"],
        "B": ["110", "101", "110", "101", "110"],
        "C": ["111", "100", "100", "100", "111"],
        "Z": ["111", "001", "010", "100", "111"],
        "O": ["111", "101", "101", "101", "111"],
        "N": ["1001", "1101", "1011", "1001", "1001"],
    }
    cx = x0
    for ch in text:
        if ch == " ":
            cx += 2
            continue
        rows = font_map.get(ch)
        if not rows:
            cx += 3
            continue
        gw = len(rows[0])
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    if shadow is not None:
                        c.set(cx + rx, y0 + ry + 1, shadow)
                    c.set(cx + rx, y0 + ry, fg)
        cx += gw + spacing


# ==============================================================================
# 1. jp-j10-cosplay-backdrop (64x48, 4x3, Class A) — 코스프레 촬영 스튜디오 백드롭
# ==============================================================================
def gen_cosplay_backdrop() -> None:
    """
    Professional Japanese photo studio seamless backdrop frame with softbox
    studio strobes on tripods and reflective umbrella. NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadows under seamless paper floor sweep and twin light-stand tripods
    c.shadow_rect(14, 42, 49, 46, pv[0], pv[1])
    c.shadow_rect(2, 42, 13, 46, pv[0], pv[1])
    c.shadow_rect(50, 42, 61, 46, pv[0], pv[1])

    # --- 1. Center Studio Overhead Motorized Paper-Roller Housing (Class A 7px 3/4 Top Plane, x=13..50, y=2..8) ---
    _draw_top_plane(c, 13, 2, 50, 8, kr[0], kr[2], sl[2], sl[4], sl[6], kr[1])
    # Left & Right motorized roller drive end-caps (x=13..16, x=47..50, y=3..9)
    c.fill_rect(13, 3, 16, 9, kr[1])
    c.stroke_rect(13, 3, 16, 9, kr[0])
    c.set(14, 5, gn[4])  # power ready LED
    c.set(15, 7, sl[5])
    c.fill_rect(47, 3, 50, 9, kr[1])
    c.stroke_rect(47, 3, 50, 9, kr[0])
    c.set(48, 5, rd[4])  # roll lock indicator
    # Hanging manual pull-chain loop on right end-cap (x=50, y=10..21)
    for cy in range(10, 21, 2):
        c.set(50, cy, sl[5])
        c.set(50, cy + 1, cw[3])
    c.set(50, 21, rd[4])  # red pull toggle weight

    # Rolled cyan-sky paper cylinder visible inside lower roller slot (x=17..46, y=8..10)
    c.hline(17, 46, 8, wh[6])
    c.hline(17, 46, 9, gl[6])
    c.hline(17, 46, 10, gl[4])

    # Vertical heavy-duty black anodized C-stand uprights flanking backdrop (x=14..15, x=48..49, y=9..41)
    for px in (14, 48):
        c.vline(px, 9, 41, kr[0])
        c.vline(px + 1, 9, 41, sl[3])
        # Chrome height-lock collar knobs
        c.set(px + 1, 16, wh[6])
        c.set(px + 1, 27, wh[6])
        # Rear spreader feet behind paper sweep
        c.fill_rect(px - 1, 39, px + 2, 41, kr[1])

    # --- 2. Seamless Studio Backdrop Paper Wall & Coved Floor Sweep (x=16..47, y=11..44) ---
    # Bright Akiba cosplay studio sky-pastel blue-to-white illuminated paper roll!
    # Vertical hanging wall section (y=11..30) with gentle studio key-light center glow
    for y in range(11, 31):
        for x in range(16, 48):
            dist = math.hypot((x - 31.5) / 14.0, (y - 20.0) / 10.0)
            if dist < 0.48:
                col = wh[6]
            elif dist < 0.85:
                col = cw[5]
            elif dist < 1.15:
                col = gl[6]
            else:
                col = gl[5]
            c.set(x, y, col)

    # Subtle coved horizon transition curve where vertical backdrop meets floor sweep (y=31..33)
    c.hline(16, 47, 31, gl[5])
    c.hline(16, 47, 32, cw[4])
    c.hline(16, 47, 33, cw[5])

    # Forward orthographic floor paper sweep (x=16..47, y=34..43)
    for y in range(34, 44):
        for x in range(16, 48):
            col = wh[6] if (20 <= x <= 43 and y <= 40) else cw[5]
            if x in (16, 47):
                col = cw[3]
            c.set(x, y, col)

    # Corner chroma/framing reference L-ticks & unmanned center pink/cyan gaffer-tape standing '+' mark!
    c.hline(30, 33, 38, pk[4])
    c.vline(31, 37, 39, pk[4])
    c.vline(32, 37, 39, pk[4])
    # Corner studio alignment ticks on floor sweep
    c.hline(18, 19, 35, tl[4])
    c.vline(18, 35, 36, tl[4])
    c.hline(44, 45, 35, tl[4])
    c.vline(45, 35, 36, tl[4])

    # Weighted chrome & rubber bottom paper-clamp bar holding seamless edge flat (x=15..48, y=44..45)
    c.hline(15, 48, 44, sl[5])
    c.hline(15, 48, 45, kr[1])
    c.set(16, 44, yl[4])
    c.set(47, 44, yl[4])

    # --- 3. Left Foreground: Rectangular Studio Softbox Strobe on Tripod + Sandbag (x=2..14, y=13..45) ---
    # Softbox 3/4 Top Hood Plane (x=2..13, y=13..16 — 4px black fabric hood top showing 3/4 depth!)
    c.fill_rect(2, 13, 13, 16, kr[0])
    c.fill_rect(3, 14, 12, 15, kr[2])
    c.hline(3, 11, 14, sl[3])
    # Softbox Hood Frame & Glowing White Diffuser Face angled slightly inward toward backdrop (x=2..13, y=17..26)
    c.fill_rect(2, 17, 13, 26, kr[1])
    c.stroke_rect(2, 17, 13, 26, kr[0])
    # Inner glowing white nylon diffuser panel (x=4..12, y=18..25)
    c.fill_rect(4, 18, 12, 25, cw[5])
    c.fill_rect(5, 19, 11, 24, wh[6])
    # Subtle silver eggcrate diffuser grid lines across softbox face
    c.hline(4, 12, 21, cw[4])
    c.vline(8, 18, 25, cw[4])
    c.set(3, 18, sl[4])  # recessed silver lip

    # Strobe tilt bracket & telescoping tripod column (x=7..8, y=27..40)
    c.fill_rect(6, 27, 9, 28, kr[2])
    c.set(6, 27, rd[4])  # strobe ready LED
    c.vline(7, 29, 40, kr[0])
    c.vline(8, 29, 40, sl[3])
    c.set(8, 33, wh[6])  # chrome lock knob

    # Tripod 3-leg spreader (back leg higher/darker, twin front legs lower/brighter for 3/4 depth)
    c.line(7, 38, 12, 41, kr[1])  # back-right leg
    c.line(7, 39, 3, 44, kr[0])   # front-left leg shadow
    c.line(7, 38, 3, 43, sl[2])   # front-left leg highlight
    c.line(8, 39, 12, 44, kr[0])  # front-right leg shadow
    c.line(8, 38, 12, 43, sl[2])  # front-right leg highlight
    c.set(3, 44, kr[1])
    c.set(12, 44, kr[1])
    # Bright yellow/orange studio counterweight sandbag draped over tripod collar (x=5..10, y=39..42)
    c.fill_rect(5, 40, 10, 42, yl[4])
    c.hline(5, 10, 40, yl[5])
    c.hline(5, 10, 42, or_[3])
    c.vline(7, 40, 42, kr[1])

    # --- 4. Right Foreground: Studio Strobe with Parabolic Reflective Silver Umbrella on Tripod (x=50..61, y=12..45) ---
    # Octagonal/Parabolic Studio Umbrella Canopy (x=51..61, y=12..25)
    # Outer black backing on right + gleaming silver-white faceted inner reflector bowl facing left!
    c.fill_ellipse(56.0, 18.5, 5.2, 6.5, kr[0])
    c.fill_ellipse(55.5, 18.5, 4.4, 5.6, cw[4])
    c.fill_ellipse(54.8, 18.2, 3.4, 4.5, wh[6])
    # Black outer umbrella shell crescent on right edge (x=59..61)
    c.vline(60, 14, 23, kr[1])
    c.vline(59, 13, 24, kr[2])
    # Metallic umbrella rib spokes & center ferrule
    c.hline(52, 58, 18, sl[4])
    c.line(53, 14, 58, 22, cw[3])
    c.line(53, 22, 58, 14, cw[3])
    c.set(59, 18, sl[6])  # outer umbrella tip spike

    # Monolight Strobe Head mounted on umbrella shaft (x=51..55, y=17..20)
    c.fill_rect(51, 17, 54, 20, kr[1])
    c.hline(51, 54, 17, sl[4])
    c.set(54, 18, wh[6])  # modeling flash tube firing into umbrella!
    c.set(52, 19, gn[4])  # digital strobe ready indicator

    # Telescoping tripod stand column (x=55..56, y=25..40)
    c.vline(55, 25, 40, kr[0])
    c.vline(56, 25, 40, sl[3])
    c.set(56, 32, wh[6])
    # Coiled orange studio sync/AC power cord neat on floor at base (x=50..53, y=42..44)
    c.hline(50, 53, 43, or_[4])
    c.set(51, 42, or_[3])

    # Tripod legs (x=51..60, y=38..44)
    c.line(55, 38, 51, 41, kr[1])  # back-left leg
    c.line(55, 39, 52, 44, kr[0])  # front-left leg
    c.line(55, 38, 52, 43, sl[2])
    c.line(56, 39, 60, 44, kr[0])  # front-right leg
    c.line(56, 38, 60, 43, sl[2])

    c.save("jp-j10-cosplay-backdrop")


# ==============================================================================
# 2. jp-j10-cosplay-vanity-mir (48x48, 3x3, Class A) — 분장실 조명 화장대와 가발 스탠드
# ==============================================================================
def gen_cosplay_vanity_mir() -> None:
    """
    Brightly lit Hollywood-bulb cosplay dressing room mirror table lined with
    makeup palette, hairspray and colorful wig heads. NO people.
    """
    c = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    gn = P["green"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # --- 1. Upper Hollywood Mirror Cabinet Box (Class A 6px 3/4 Top Crown, x=5..42, y=2..23) ---
    _draw_top_plane(c, 5, 2, 42, 7, pk[1], pk[3], wh[5], wh[6], wh[6], pk[2])
    # Pastel-pink decorative trim stripe along upper vanity crown bevel
    c.hline(7, 40, 5, pk[4])

    # Mirror Cabinet Outer Housing (x=5..42, y=8..23 — strict vertical sides!)
    c.fill_rect(5, 8, 42, 23, pk[1])
    c.fill_rect(6, 8, 41, 23, wh[5])
    c.vline(6, 8, 23, wh[6])
    c.vline(41, 8, 23, cw[3])

    # Large Gleaming Dressing Mirror Glass Pane (x=10..37, y=12..22)
    c.stroke_rect(9, 11, 38, 22, pk[3])
    for my in range(12, 23):
        for mx in range(10, 38):
            # Soft sky-glass mirror gradient (reflecting studio ceiling light, ZERO faces/people!)
            col = gl[5] if (mx + my < 38) else gl[4]
            if my == 12:
                col = gl[3]
            c.set(mx, my, col)
    # Crisp diagonal mirror specular reflection streaks
    c.line(12, 20, 19, 13, gl[6])
    c.line(13, 20, 20, 13, wh[6])
    c.line(16, 21, 22, 15, gl[6])
    c.line(29, 20, 34, 15, gl[6])

    # 13 Glowing Warm Hollywood Vanity Bulbs around Top, Left & Right Mirror Frame!
    # Top row of 7 bulbs (y=9..10)
    for bx in (8, 13, 18, 23, 28, 33, 38):
        c.fill_rect(bx, 9, bx + 1, 10, yl[5])
        c.set(bx, 9, wh[6])
    # Left & Right columns of 3 bulbs each (x=7..8 and x=39..40, y=13, 17, 20)
    for by in (13, 17, 20):
        c.fill_rect(7, by, 8, by + 1, yl[5])
        c.set(7, by, wh[6])
        c.fill_rect(39, by, 40, by + 1, yl[5])
        c.set(39, by, wh[6])

    # --- 2. Lower Vanity Dressing Table (Class A 7px 3/4 Tabletop + Twin Drawer Pedestals, x=3..44, y=24..45) ---
    _draw_top_plane(c, 3, 24, 44, 30, pk[1], cw[3], wh[5], wh[6], wh[6], pk[2])
    c.hline(4, 43, 29, pk[4])  # cute pastel-pink tabletop edge molding

    # Left & Right 3-Drawer White Makeup Pedestals (x=3..14 and x=33..44, y=31..44)
    # Center Open Kneehole Recess (x=15..32, y=31..43)
    c.fill_rect(15, 31, 32, 42, nv[0])
    c.hline(15, 32, 31, pk[1])

    for dx1, dx2 in ((3, 14), (33, 44)):
        c.fill_rect(dx1, 31, dx2, 44, pk[1])
        c.fill_rect(dx1 + 1, 31, dx2 - 1, 43, wh[5])
        c.vline(dx1 + 1, 31, 43, wh[6])
        c.vline(dx2 - 1, 31, 43, cw[3])
        # 3 stacked vanity drawers (y=32..34, 36..38, 40..42) with golden/pink knobs
        for dy in (32, 36, 40):
            c.stroke_rect(dx1 + 2, dy, dx2 - 2, dy + 2, cw[3])
            c.hline(dx1 + 3, dx2 - 3, dy, wh[6])
            kx = (dx1 + dx2) // 2
            c.set(kx, dy + 1, yl[5])
            c.set(kx + 1, dy + 1, pk[4])
        # Base plinth foot
        c.hline(dx1, dx2, 44, pk[0])

    # Tucked-in Unmanned Quilted Pastel-Pink Dressing Stool in Center Kneehole (x=18..29, y=34..45)
    # 4px 3/4 tufted pink velvet stool cushion top (y=34..37) + cream apron (y=38) + 4 white legs (y=39..45)
    c.fill_rect(18, 34, 29, 38, pk[1])
    c.fill_rect(19, 35, 28, 36, pk[5])
    c.hline(19, 27, 35, wh[6])
    c.set(21, 36, pk[3])  # tuft dimple
    c.set(26, 36, pk[3])
    c.hline(19, 28, 37, pk[4])
    c.hline(19, 28, 38, cr[5])
    # Stool rear legs (darker, shorter) & front legs (bright white, y=39..45)
    c.vline(20, 39, 43, cw[2])
    c.vline(27, 39, 43, cw[2])
    c.fill_rect(18, 39, 19, 45, wh[5])
    c.vline(18, 39, 44, wh[6])
    c.fill_rect(28, 39, 29, 45, wh[5])
    c.vline(29, 39, 44, cw[3])

    # --- 3. Rich Cosplay Props on Vanity Tabletop (Wig Heads, 12-Pan Eyeshadow Palette, Hairspray!) ---
    # (A) Left: Faceless White Foam Wig-Stand Head wearing a Twin-Tail Strawberry-Pink Anime Wig (x=4..12, y=17..27)
    # Wig stand clamp & neck base on left tabletop (x=7..9, y=25..27)
    c.fill_rect(7, 26, 9, 27, sl[4])
    # Blank smooth white styrofoam mannequin dome (x=7..9, y=21..25 — strictly ZERO eyes/mouth/face!)
    c.fill_rect(7, 21, 9, 25, wh[6])
    c.vline(9, 22, 25, cw[4])
    # Voluminous pastel-pink cosplay wig crown + twin cascading side-tails!
    c.fill_rect(6, 18, 10, 21, pk[4])
    c.hline(7, 9, 18, pk[5])
    c.set(8, 21, pk[3])  # center fringe bang tip over blank foam
    # Left & Right twin-tails with tiny yellow star hairclips!
    c.fill_rect(4, 19, 5, 26, pk[4])
    c.vline(4, 19, 24, pk[5])
    c.set(5, 19, yl[5])  # left star clip
    c.fill_rect(11, 19, 12, 26, pk[3])
    c.vline(11, 19, 24, pk[4])
    c.set(11, 19, yl[5])  # right star clip

    # (B) Center-Left: Open 12-Color Cosplay Makeup Eyeshadow Palette + Brush (x=14..22, y=24..28)
    # Tilted open black compact lid (y=24..25) + 2x4 jewel-toned powder pans (y=26..28)
    c.fill_rect(14, 24, 21, 28, kr[1])
    c.fill_rect(15, 24, 20, 25, gl[5])  # inner palette mirror strip
    pan_cols = [pk[4], yl[5], tl[5], or_[4], rd[4], bl[4]]
    for pi, pcol in enumerate(pan_cols):
        px = 15 + (pi % 3) * 2
        py = 26 + (pi // 3)
        c.set(px, py, pcol)
        c.set(px + 1, py, pcol)
    # Tiny silver makeup applicator brush beside palette
    c.hline(22, 23, 27, sl[5])
    c.set(23, 27, pk[4])

    # (C) Center-Right: Tall Cyan Super-Hard Cosplay Hairspray Can + Brush Cup + Contact Lens Case (x=25..34, y=20..28)
    # Tall aerosol hairspray cylinder (x=25..27, y=20..27)
    c.fill_rect(25, 20, 27, 21, wh[6])  # white spray nozzle cap
    c.set(26, 20, pk[4])                # spray dot
    c.fill_rect(25, 22, 27, 27, tl[4])
    c.vline(25, 22, 27, tl[5])
    c.hline(25, 27, 24, yl[5])          # bold label stripe
    # Pink cup filled with upright makeup brushes & comb (x=29..31, y=22..27)
    c.set(29, 22, or_[4])
    c.set(30, 21, kr[2])
    c.set(31, 22, pk[5])
    c.fill_rect(29, 24, 31, 27, pk[3])
    c.hline(29, 31, 24, pk[5])
    # Twin pastel contact-lens case on counter (x=32..34, y=26..27)
    c.set(32, 27, tl[5])
    c.set(33, 27, wh[6])
    c.set(34, 27, pk[4])

    # (D) Right: Faceless White Foam Wig-Stand Head wearing a Spiky Electric-Cyan/Blue Shonen Anime Wig (x=36..43, y=17..27)
    c.fill_rect(38, 26, 40, 27, sl[4])  # stand base
    c.fill_rect(38, 21, 40, 25, wh[6])  # blank smooth white styrofoam dome (NO face!)
    c.vline(40, 22, 25, cw[4])
    # Spiky dynamic electric-cyan & cobalt anime wig silhouette!
    c.fill_rect(37, 18, 41, 21, bl[4])
    c.hline(38, 40, 18, tl[5])
    c.set(36, 17, tl[5])  # spiky anime tuft L
    c.set(39, 16, tl[5])  # spiky top cowlick
    c.set(42, 17, bl[4])  # spiky anime tuft R
    c.set(36, 20, bl[3])  # side hair spike L
    c.set(42, 20, bl[3])  # side hair spike R
    c.set(39, 21, tl[4])  # center fringe bang tip

    c.save("jp-j10-cosplay-vanity-mir")


# ==============================================================================
# 3. jp-j10-coin-locker-akiba (48x48, 3x3, Class A) — 아키바 역전 대형 코인로커
# ==============================================================================
def gen_coin_locker_akiba() -> None:
    """
    Blue-and-silver Japanese station coin locker bank with touch payment screen,
    numbered doors and one open empty compartment.
    """
    c = Canvas(48, 48)
    nv = P["navy"]
    bl = P["blue"]
    ti = P["tile"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    gn = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Brushed-Steel Locker Roof (x=3..44, y=2..8, 7px total) ---
    _draw_top_plane(c, 3, 2, 44, 8, nv[0], ti[4], cw[3], cw[4], wh[6], nv[1])

    # --- 2. JR Station "COIN LOCKER" Blue-and-Yellow Header Fascia (x=3..44, y=9..12) ---
    c.fill_rect(3, 9, 44, 45, nv[0])  # strict vertical outer cabinet frame
    c.fill_rect(4, 9, 43, 12, bl[2])
    c.hline(4, 43, 9, bl[4])
    # Yellow suitcase + key station pictogram on left (x=6..10, y=10..11)
    c.fill_rect(6, 10, 9, 11, yl[5])
    c.set(7, 9, yl[4])
    # Bold white/yellow station lettering bars ("コインロッカー / COIN LOCKER")
    for lx in (13, 16, 19, 23, 26, 29, 32):
        c.fill_rect(lx, 10, lx + 1, 11, wh[6] if lx < 22 else yl[5])
    # Green IC Suica/Pasmo accepted badge on right (x=37..41, y=10..11)
    c.fill_rect(37, 10, 41, 11, gn[4])
    c.set(38, 10, wh[6])

    # Main Silver-Grey Steel Locker Grid Chassis (x=4..43, y=13..42)
    c.fill_rect(4, 13, 43, 42, cw[3])
    c.vline(4, 13, 42, cw[5])
    c.vline(43, 13, 42, sl[3])
    # Vertical steel column dividers separating 4 bays:
    # Col 1: x=5..13 | Col 2 (IC Touch Kiosk): x=15..22 | Col 3 (includes Open Empty Locker!): x=24..32 | Col 4 (Large): x=34..42
    for dvx in (14, 23, 33):
        c.vline(dvx, 13, 42, sl[2])

    def draw_locker_door(x1: int, y1: int, x2: int, y2: int, occupied: bool, is_large: bool = False) -> None:
        c.fill_rect(x1, y1, x2, y2, bl[3])
        c.hline(x1, x2, y1, bl[4])
        c.vline(x1, y1, y2, bl[4])
        c.hline(x1, x2, y2, bl[1])
        c.vline(x2, y1, y2, bl[2])
        # White numbered tag plate at top-left
        c.fill_rect(x1 + 1, y1 + 1, x1 + 3, y1 + 1, wh[6])
        # Occupancy LED dot at top-right (red=in use, green=vacant)
        c.set(x2 - 1, y1 + 1, rd[4] if occupied else gn[4])
        # Ventilation louver slots on left half
        c.hline(x1 + 1, x1 + 3, y1 + 3, bl[1])
        if y2 - y1 >= 7:
            c.hline(x1 + 1, x1 + 3, y1 + 5, bl[1])
        # Recessed silver electronic latch plate on right edge
        mid_y = (y1 + y2) // 2
        c.fill_rect(x2 - 2, mid_y, x2 - 1, mid_y + 1, cw[4])
        c.set(x2 - 1, mid_y, kr[1])
        if is_large:
            # Tiny yellow price / suitcase sticker ("¥600")
            c.fill_rect(x1 + 1, y2 - 2, x1 + 3, y2 - 2, yl[4])

    # --- 3. Column 1 (x=5..13): 4 Stacked Small 300-Yen Station Lockers ---
    small_rows = [(14, 19, True), (21, 26, True), (28, 34, False), (36, 41, True)]
    for y1, y2, occ in small_rows:
        draw_locker_door(5, y1, 13, y2, occ)
    for hy in (20, 27, 35):
        c.hline(5, 13, hy, sl[2])

    # --- 4. Column 2 (x=15..22): Central Stainless-Steel IC Touch Payment Terminal + Bottom Locker ---
    c.fill_rect(15, 14, 22, 33, sl[5])
    c.hline(15, 22, 14, wh[6])
    # Top navy/yellow terminal header ("TOUCH / IC")
    c.fill_rect(16, 15, 21, 16, nv[2])
    c.set(17, 15, yl[5])
    c.set(20, 15, gn[4])
    # Glowing cyan-blue Touchscreen LCD Display (x=16..21, y=18..23)
    c.stroke_rect(15, 17, 22, 24, kr[1])
    c.fill_rect(16, 18, 21, 23, tl[4])
    c.hline(16, 20, 18, wh[6])
    c.fill_rect(17, 20, 18, 22, yl[5])  # touch button L
    c.fill_rect(19, 20, 20, 22, wh[6])  # touch button R
    # Contactless Green IC Card Reader Pad + Coin Slot + Receipt Chute (y=25..32)
    c.fill_rect(16, 26, 18, 28, gn[4])  # glowing green Suica/IC tap pad
    c.set(17, 27, wh[6])
    c.vline(20, 26, 27, kr[1])          # 100-yen coin slot
    c.set(20, 25, yl[4])
    c.hline(16, 21, 30, kr[0])          # receipt/QR ticket dispenser slot
    c.fill_rect(17, 31, 19, 32, wh[6])  # tiny white QR receipt peeking out!
    c.hline(15, 22, 34, sl[2])
    # Bottom medium locker under payment console (y=35..41)
    draw_locker_door(15, 35, 22, 41, True)

    # --- 5. Column 3 (x=24..32): Top Closed Locker + ONE OPEN EMPTY COMPARTMENT + Bottom Large Locker ---
    # Top closed locker (y=14..20)
    draw_locker_door(24, 14, 32, 20, True)
    c.hline(24, 32, 21, sl[2])

    # *** OPEN EMPTY COMPARTMENT (x=24..32, y=22..31) ***
    # Deep dark steel recess + visible 3/4 interior grey floor shelf (y=29..31) — 100% empty!
    c.fill_rect(24, 22, 32, 31, kr[0])
    c.fill_rect(25, 23, 30, 28, kr[1])   # deep inner back steel wall
    c.vline(25, 23, 29, sl[1])           # inner left shadow wall
    # Visible 3/4 interior locker bottom floor shelf (y=29..30) proving orthographic depth!
    c.fill_rect(25, 29, 31, 30, sl[3])
    c.hline(25, 31, 30, sl[4])
    c.hline(24, 32, 31, cw[4])           # front bottom metal sill lip
    # Ajar blue steel door swung forward on right hinge (x=31..33, y=22..31)
    c.vline(31, 22, 31, bl[2])
    c.vline(32, 22, 31, bl[4])
    c.vline(33, 23, 30, cw[5])           # gleaming inner door edge & latch bolt!
    c.set(33, 26, yl[5])

    c.hline(24, 32, 32, sl[2])
    # Bottom medium-large locker (y=33..41)
    draw_locker_door(24, 33, 32, 41, False, is_large=True)

    # --- 6. Column 4 (x=34..42): 3 Tall Carry-On Suitcase Lockers ---
    draw_locker_door(34, 14, 42, 22, True, is_large=True)
    c.hline(34, 42, 23, sl[2])
    draw_locker_door(34, 24, 42, 32, True, is_large=True)
    c.hline(34, 42, 33, sl[2])
    draw_locker_door(34, 34, 42, 41, False, is_large=True)

    # Heavy Dark-Navy & Steel Station Base Plinth (y=43..45)
    c.fill_rect(3, 43, 44, 45, nv[0])
    c.hline(4, 43, 43, sl[3])
    c.hline(4, 43, 44, nv[1])

    c.save("jp-j10-coin-locker-akiba")


# ==============================================================================
# 4. jp-j10-akiba-guide-map (48x48, 3x3, Class A) — 아키하바라 전자상가 안내 지도판
# ==============================================================================
def gen_akiba_guide_map() -> None:
    """
    Freestanding backlit Akihabara district tourist map kiosk displaying
    color-coded shopping zones and station exits.
    """
    c = Canvas(48, 48)
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gn = P["green"]
    gl = P["glass"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Architectural Canopy Roof (x=3..44, y=2..8, 7px total) ---
    _draw_top_plane(c, 3, 2, 44, 8, kr[0], nv[2], sl[3], sl[4], cw[5], nv[0])
    # Vivid Akiba Electric-Town yellow accent trim along canopy front bevel (y=7)
    c.hline(5, 42, 7, yl[4])

    # Main Freestanding Tourist Kiosk Frame (x=4..43, y=9..45 — strict vertical pillars!)
    c.fill_rect(4, 9, 43, 45, kr[0])
    c.fill_rect(5, 9, 42, 43, nv[1])
    c.vline(5, 9, 43, sl[4])
    c.vline(42, 9, 43, sl[2])

    # --- 2. Illuminated District Header Band ("AKIBA MAP / 秋葉原電気街", x=6..41, y=9..13) ---
    c.fill_rect(6, 9, 41, 13, nv[0])
    c.hline(6, 41, 13, yl[4])
    # Green JR station square badge on left (x=7..10, y=10..12)
    c.fill_rect(7, 10, 10, 12, gn[4])
    c.fill_rect(8, 11, 9, 11, wh[6])
    # Crisp pixel "AKIBA" yellow header text (x=12..30, y=9..13) — 3px mini glyphs inside band
    # Hand-placed crisp 3px tall micro-letters "AKIBA MAP" at y=10..12:
    c.fill_rect(13, 10, 15, 12, yl[5]); c.set(14, 12, nv[0])  # A
    c.vline(17, 10, 12, yl[5]); c.set(18, 11, yl[5]); c.set(19, 10, yl[5]); c.set(19, 12, yl[5])  # K
    c.vline(21, 10, 12, yl[5])  # I
    c.fill_rect(23, 10, 24, 12, yl[5]); c.set(25, 10, yl[4]); c.set(25, 12, yl[4])  # B
    c.fill_rect(27, 10, 29, 12, yl[5]); c.set(28, 12, nv[0])  # A
    # Multilingual "[i]" tourist info blue icon on right (x=36..40, y=10..12)
    c.fill_rect(36, 10, 40, 12, bl[4])
    c.set(38, 10, wh[6])
    c.set(38, 11, wh[6])
    c.set(38, 12, wh[6])

    # --- 3. Backlit Glass Akihabara District Map Lightbox (x=6..41, y=14..35) ---
    c.stroke_rect(6, 14, 41, 35, sl[4])
    # Bright backlit map board field (x=7..35, y=15..34) + Right Legend Sidebar (x=36..40, y=15..34)
    c.fill_rect(7, 15, 35, 34, wh[6])
    c.fill_rect(36, 15, 40, 34, cw[4])
    c.vline(35, 15, 34, cw[2])

    # (A) Kanda River flowing horizontally near south edge of map (x=7..34, y=32..34)
    c.fill_rect(7, 32, 34, 34, tl[4])
    c.hline(7, 34, 32, bl[4])
    # Brick-red Manseibashi Bridge spanning Kanda River at Chuo-dori (x=18..21, y=32..34)
    c.fill_rect(18, 32, 21, 34, or_[3])

    # (B) Main North-South Chuo-dori Boulevard (x=18..21, y=15..31) & East-West Kanda-Myojin-dori (y=21..22)
    c.fill_rect(18, 15, 21, 31, cw[3])
    c.hline(7, 34, 21, cw[3])
    c.hline(7, 34, 22, cw[3])
    # Dashed red "Pedestrian Paradise" center stripe down Chuo-dori
    for ry in range(16, 31, 3):
        c.vline(19, ry, ry + 1, rd[4])

    # (C) Elevated JR Yamanote/Keihin-Tohoku Line (vertical green/blue track x=28..29, y=15..31)
    #     intersecting JR Chuo-Sobu Line (horizontal yellow track y=26..27, x=7..34)!
    c.vline(28, 15, 31, gn[4])
    c.vline(29, 15, 31, bl[4])
    c.hline(7, 34, 26, yl[4])
    c.hline(7, 34, 27, yl[5])
    # JR Akihabara Station Hub & Electric-Town Exit Plaza (x=26..31, y=24..29)
    c.fill_rect(26, 24, 31, 29, nv[1])
    c.fill_rect(27, 25, 30, 28, wh[6])
    c.fill_rect(28, 26, 29, 27, gn[4])  # JR Akiba core
    # Yellow Station Exit badges ("E1", "E2")
    c.set(25, 25, yl[5])
    c.set(32, 26, yl[5])

    # (D) Color-Coded Akihabara Shopping District Blocks!
    # NW Zone (x=8..16, y=16..20): Electronic Parts & PC Alley (Cobalt Blue + Cyan)
    c.fill_rect(8, 16, 12, 20, bl[4])
    c.fill_rect(13, 16, 16, 19, tl[4])
    c.set(10, 18, wh[6])
    # SW Zone (x=8..16, y=23..30): Maid Cafes & Anime Goods Zone (Pastel Pink & Magenta)
    c.fill_rect(8, 23, 12, 25, pk[4])
    c.fill_rect(13, 23, 16, 25, pk[3])
    c.fill_rect(8, 28, 15, 30, pk[4])
    # NE Zone (x=22..26, y=16..20 & x=31..34, y=16..20): Retro Games, Gacha & Hobby Towers (Crimson & Gold)
    c.fill_rect(22, 16, 26, 20, rd[4])
    c.set(24, 18, yl[5])
    c.fill_rect(31, 16, 34, 20, or_[4])
    # Central Radio-Kaikan landmark block just west of JR Station (x=22..25, y=23..25)
    c.fill_rect(22, 23, 25, 25, yl[4])
    c.hline(22, 25, 23, rd[3])

    # Glowing Red "現在地 / YOU ARE HERE" Bullseye Marker at Electric-Town Plaza (x=23..24, y=28..29)
    c.fill_rect(22, 28, 24, 30, wh[6])
    c.set(23, 29, rd[3])
    c.set(23, 28, rd[4])

    # Right Legend Sidebar (x=36..40, y=16..33): 5 color-coded zone swatches + QR guide square
    for ly, lcol in ((16, bl[4]), (19, pk[4]), (22, rd[4]), (25, yl[4]), (28, gn[4])):
        c.fill_rect(37, ly, 38, ly + 1, lcol)
        c.set(39, ly, kr[2])
    # Mini black-and-white tourist mobile QR square at bottom of legend (x=37..39, y=31..33)
    c.fill_rect(37, 31, 39, 33, wh[6])
    c.set(37, 31, kr[1])
    c.set(39, 31, kr[1])
    c.set(38, 32, kr[1])
    c.set(37, 33, kr[1])

    # Subtle diagonal protective glass reflection streak across map corners
    c.line(8, 20, 13, 15, cw[5])

    # --- 4. Lower 3/4 Sloped Directory Shelf & Brushed-Steel Kiosk Base Plinth (x=5..42, y=36..45) ---
    # 3px 3/4 brushed-steel brochure/braille directory ledge (y=36..38)
    c.hline(6, 41, 36, wh[6])
    c.hline(6, 41, 37, cw[4])
    c.hline(6, 41, 38, sl[3])
    # Colored zone quick-index tabs along ledge
    c.hline(9, 13, 37, bl[4])
    c.hline(15, 19, 37, pk[4])
    c.hline(21, 25, 37, rd[4])
    c.hline(27, 31, 37, gn[4])

    # Sturdy dark-navy & steel architectural pedestal base (x=5..42, y=39..45)
    c.fill_rect(6, 39, 41, 44, nv[1])
    c.stroke_rect(8, 40, 39, 43, nv[2])
    c.hline(10, 37, 41, sl[3])
    c.hline(4, 43, 45, kr[0])

    c.save("jp-j10-akiba-guide-map")


# ==============================================================================
# 5. jp-j10-tax-free-kiosk (48x32, 3x2, Class B) — 면세(TAX FREE) 안내 카운터
# ==============================================================================
def gen_tax_free_kiosk() -> None:
    """
    Unmanned red-and-white Japanese electronics store TAX FREE service desk
    with passport scanner and stacked shopping bags. NO people.
    """
    c = Canvas(48, 32)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadow under desk and side stack of duty-free bags
    c.shadow_rect(2, 28, 45, 30, pv[0], pv[1])

    # --- 1. Lower Red-and-White TAX FREE Service Desk (Class B 7px 3/4 Top + Front Emblem, x=3..35, y=10..28) ---
    _draw_top_plane(c, 3, 10, 35, 16, rd[1], cw[3], wh[5], wh[6], wh[6], rd[2])
    # Signature bright crimson trim strip along front counter edge (y=15)
    c.hline(4, 34, 15, rd[4])

    # Desk Front Panel (x=3..35, y=17..28 — strict vertical sides!)
    c.fill_rect(3, 17, 35, 28, rd[1])
    c.fill_rect(4, 17, 34, 27, wh[6])
    # Inner vivid crimson TAX FREE banner plaque (x=5..33, y=18..26)
    c.fill_rect(5, 18, 33, 26, rd[3])
    c.hline(5, 33, 18, rd[4])

    # Japan Duty-Free Official Sakura/Rising-Sun Emblem Circle on Left of Front Panel (x=6..10, y=20..24)
    c.fill_rect(6, 20, 10, 24, wh[6])
    c.fill_rect(7, 21, 9, 23, rd[4])
    c.set(8, 22, wh[6])

    # Crisp readable 1x pixel "TAX" (x=12..22, y=20..24) + yellow "10% OFF / 免税" badge on right (x=25..32)
    _draw_glyphs(c, 12, 20, "TAX", wh[6], shadow=rd[1], spacing=1)
    c.fill_rect(25, 19, 32, 25, wh[6])
    c.hline(25, 32, 19, yl[4])
    # Mini "FREE" red bars inside white badge (y=21, 23, 24)
    c.hline(26, 31, 21, rd[3])
    c.hline(26, 29, 23, rd[3])
    c.hline(26, 31, 24, nv[2])

    # Chrome kickplate base (y=28)
    c.hline(3, 35, 28, sl[2])

    # --- 2. Tabletop Unmanned Duty-Free Equipment (Class B Slim Top Props, y=2..14 — NO people!) ---
    # (A) Left (x=5..13, y=5..13): Optical Passport MRZ Scanner & Thermal Seal Receipt Printer
    # Angled dark passport scanner cradle (x=5..10, y=7..13) with glowing cyan/green optical scan glass!
    c.fill_rect(5, 7, 10, 13, kr[1])
    c.hline(5, 10, 7, sl[4])
    c.fill_rect(6, 8, 9, 11, gl[2])
    c.hline(6, 9, 9, tl[5])   # active cyan optical passport laser bar!
    c.set(6, 12, gn[4])       # green READY LED
    # White thermal tax-free receipt printer beside scanner (x=11..14, y=8..13)
    c.fill_rect(11, 8, 14, 13, cw[4])
    c.hline(11, 14, 8, wh[6])
    c.fill_rect(12, 6, 13, 8, wh[6])  # curled white tax-free receipt slip emerging from top!

    # (B) Center (x=16..25, y=3..13): Slim Flat-Panel Multilingual Touch Verification Screen (1px slim bezel!)
    c.fill_rect(16, 3, 25, 10, kr[1])
    c.hline(16, 25, 3, sl[4])  # slim 1px bezel top (Class B rule: no thick CRT block!)
    c.fill_rect(17, 4, 24, 9, bl[3])
    c.hline(17, 24, 4, rd[4])  # red duty-free UI header bar
    c.fill_rect(18, 6, 20, 8, wh[6])  # passport scan illustration icon on screen
    c.fill_rect(22, 6, 23, 8, yl[5])  # yellow "OK" button
    # Monitor neck & stand foot on desk (x=19..22, y=10..13)
    c.fill_rect(20, 10, 21, 12, sl[3])
    c.hline(18, 23, 12, sl[4])

    # (C) Right of Countertop (x=27..33, y=4..13): Red/White Tabletop "TAX FREE" Acrylic Standee + Tape Dispenser
    c.fill_rect(28, 4, 33, 10, rd[3])
    c.stroke_rect(28, 4, 33, 10, wh[6])
    c.hline(29, 32, 6, wh[6])
    c.hline(29, 32, 8, yl[5])
    c.hline(28, 33, 11, sl[4])
    # Red tamper-evident consumable bag tape dispenser at front-right corner (x=26..28, y=11..13)
    c.fill_rect(26, 11, 27, 13, bl[3])
    c.set(27, 11, rd[4])

    # --- 3. Stacked Sealed Tax-Free Shopping Bags & Electronics Box on Right Floor (x=36..45, y=12..28) ---
    # Rear/Bottom Large Electronics Box with Yellow Carry Handle Strap (x=36..43, y=13..26)
    _draw_top_plane(c, 36, 13, 43, 17, nv[1], bl[3], bl[4], cw[5], wh[6], bl[2])
    c.hline(38, 41, 12, yl[5])  # yellow plastic box carry handle!
    c.fill_rect(36, 18, 43, 26, bl[3])
    c.fill_rect(37, 19, 42, 24, wh[6])
    c.hline(38, 41, 20, rd[4])

    # Foreground Sealed White-and-Red "TAX FREE" Consumables Carrier Bag (x=38..45, y=17..28)
    # Corded red bag handles looping at top (y=15..17)
    c.set(40, 16, rd[3])
    c.set(41, 15, rd[3])
    c.set(42, 15, rd[3])
    c.set(43, 16, rd[3])
    # Glossy white sealed duty-free bag body with red tamper-seal top band & crimson bottom band
    c.fill_rect(38, 17, 45, 28, cw[2])
    c.fill_rect(39, 18, 44, 27, wh[6])
    c.hline(38, 45, 17, rd[4])  # official red duty-free tamper seal tape!
    c.fill_rect(39, 21, 44, 23, rd[3])  # red TAX FREE belly band
    c.hline(40, 43, 22, wh[6])
    c.hline(39, 44, 26, rd[4])

    c.save("jp-j10-tax-free-kiosk")


# ==============================================================================
# 6. jp-j10-anime-collab-cafe (48x48, 3x3, Class A) — 애니 콜라보 카페 마스코트 패널
# ==============================================================================
def gen_anime_collab_cafe() -> None:
    """
    Freestanding illustrated cardboard promo standee frame featuring a cute chibi
    slime/cat mascot cutout and colorful collab cafe menu poster. NO people.
    """
    c = Canvas(48, 48)
    pk = P["pink"]
    tl = P["teal"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    sl = P["steel"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Lower Freestanding Display Stage Plinth Box (Class A 6px 3/4 Deck, x=3..44, y=35..45) ---
    _draw_top_plane(c, 3, 35, 44, 40, pk[0], pk[3], pk[4], pk[5], wh[6], pk[2])
    # Festive pink-and-cream checkered collab-cafe plinth front skirt (x=3..44, y=41..45)
    c.fill_rect(3, 41, 44, 45, pk[0])
    for sx in range(4, 44):
        for sy in range(41, 45):
            chk = wh[6] if ((sx // 2 + sy) % 2 == 0) else pk[4]
            c.set(sx, sy, chk)
    # Golden ribbon plaque in center of plinth ("★ CAFE ★", x=17..30, y=41..44)
    c.fill_rect(17, 41, 30, 44, yl[4])
    c.stroke_rect(17, 41, 30, 44, or_[3])
    c.hline(19, 28, 42, wh[6])
    c.set(20, 43, rd[3])
    c.set(27, 43, rd[3])

    # --- 2. Left Half: Boxed Collab-Cafe Menu Showcase Kiosk (Class A 6px 3/4 Awning Canopy, x=4..25, y=2..37) ---
    _draw_top_plane(c, 4, 2, 25, 7, tl[1], tl[3], tl[4], tl[5], wh[6], tl[2])
    # Cute scalloped cafe awning valance alternating mint-teal & cream-white (x=4..25, y=8..10)
    for ax in range(4, 26):
        acol = wh[6] if ((ax - 4) // 2) % 2 == 0 else pk[4]
        c.vline(ax, 8, 9, acol)
        if ax % 2 == 0:
            c.set(ax, 10, acol)

    # Menu Poster Frame Cabinet (x=5..24, y=10..37 — strict vertical wooden/gold frame!)
    c.fill_rect(5, 10, 24, 37, cd[2])
    c.stroke_rect(5, 10, 24, 37, wd[2])
    c.vline(6, 11, 36, yl[5])
    c.vline(23, 11, 36, yl[4])
    # Warm cream illustrated menu poster board (x=7..22, y=11..36)
    c.fill_rect(7, 11, 22, 36, cr[6])

    # Poster Header Ribbon ("COLLAB MENU", x=8..21, y=12..15)
    c.fill_rect(8, 12, 21, 15, pk[3])
    c.hline(8, 21, 12, pk[4])
    for tx in (9, 12, 15, 18, 20):
        c.fill_rect(tx, 13, min(tx + 1, 20), 14, wh[6] if tx < 18 else yl[5])

    # 4 Illustrated Collab Food & Drink Menu Cards inside Poster (y=17..29):
    # (1) Top-Left (x=8..14, y=17..22): Blue Neko-Slime Cream Soda Float with red cherry!
    c.fill_rect(8, 17, 14, 22, wh[6])
    c.fill_rect(10, 18, 12, 21, tl[4])   # cyan soda glass
    c.hline(10, 12, 18, wh[6])           # vanilla ice-cream scoop
    c.set(11, 17, rd[4])                 # maraschino cherry!
    c.set(13, 21, yl[4])                 # price dot

    # (2) Top-Right (x=15..21, y=17..22): Golden Cat-Ear Souffle Pancakes with berry syrup!
    c.fill_rect(15, 17, 21, 22, wh[6])
    c.fill_rect(16, 19, 20, 21, yl[4])   # fluffy golden pancake stack
    c.set(16, 18, yl[5])                 # cat ear L
    c.set(20, 18, yl[5])                 # cat ear R
    c.hline(17, 19, 19, rd[4])           # strawberry glaze

    # (3) Mid-Left (x=8..14, y=24..29): Cute Mascot Curry / Omurice Plate
    c.fill_rect(8, 24, 14, 29, wh[6])
    c.fill_rect(9, 25, 13, 28, yl[5])
    c.hline(10, 12, 26, rd[4])           # ketchup heart

    # (4) Mid-Right (x=15..21, y=24..29): Strawberry Parfait Sundae
    c.fill_rect(15, 24, 21, 29, wh[6])
    c.fill_rect(17, 25, 19, 28, pk[4])
    c.set(18, 24, rd[4])

    # Bottom Bonus Coaster Banner ("NOVELTY COASTER 4種", x=8..21, y=31..35)
    c.hline(8, 21, 31, rd[3])
    for ci, ccol in enumerate((tl[4], pk[4], yl[4], bl[4])):
        cx = 8 + ci * 3 + (1 if ci >= 2 else 0)
        c.fill_rect(cx, 33, cx + 2, 35, ccol)
        c.set(cx + 1, 34, wh[6])

    # --- 3. Right Half: Die-Cut Foamcore Chibi Cat-Slime Mascot Standee + Rear Easel Box (x=26..43, y=9..38) ---
    # Rear triangular cardboard easel support box peeking behind right side (x=40..43, y=22..37) for tangible 3D prop depth!
    c.fill_rect(40, 22, 43, 37, cd[3])
    c.vline(43, 22, 37, wd[2])
    c.hline(40, 43, 22, cd[5])

    # White die-cut foamcore board silhouette with 2px top cardboard thickness edge (non-human chibi Neko-Slime cutout!)
    # Top Waiter Mini-Crown / Cafe Beret on Mascot Cutout (x=31..37, y=9..13)
    c.fill_rect(31, 9, 37, 13, wh[6])    # white foamcore die-cut margin
    c.hline(31, 37, 9, cw[3])            # 3/4 top foamcore board thickness
    c.fill_rect(32, 10, 36, 12, pk[4])   # cute pink cafe beret hat!
    c.set(34, 10, yl[5])                 # golden star pin on beret

    # Pointed Kitty-Slime Ears (Left x=27..30, Right x=38..41, y=12..16)
    c.fill_rect(27, 12, 30, 16, wh[6])
    c.fill_rect(28, 13, 29, 16, tl[5])
    c.set(28, 14, pk[4])                 # pink inner kitty ear L
    c.fill_rect(38, 12, 41, 16, wh[6])
    c.fill_rect(39, 13, 40, 16, tl[5])
    c.set(40, 14, pk[4])                 # pink inner kitty ear R

    # Bouncy Chubby Chibi Cat-Slime Mascot Body on Die-Cut Foamcore Board (x=26..42, y=15..36)
    c.fill_ellipse(34.0, 25.5, 8.2, 10.5, wh[6])   # white die-cut cardboard border!
    c.fill_ellipse(34.0, 25.5, 6.8, 9.0, tl[4])    # mint-aqua slime-cat mascot body
    c.fill_ellipse(33.3, 24.5, 5.5, 7.5, tl[5])    # bright top-left studio highlight
    # Glossy slime droplet sheen dot at top-left forehead
    c.fill_rect(29, 18, 30, 19, wh[6])

    # Happy chibi creature face (`^ ω ^` closed cat-slime arcs + rosy cheeks — 100% creature mascot, zero human!)
    c.hline(30, 31, 22, nv[1])           # happy arched eye L
    c.hline(37, 38, 22, nv[1])           # happy arched eye R
    c.fill_rect(28, 23, 29, 24, pk[4])   # rosy blush cheek L
    c.fill_rect(39, 23, 40, 24, pk[4])   # rosy blush cheek R
    # Tiny 'w' cat mouth at center (x=33..35, y=23..24)
    c.set(33, 24, nv[1])
    c.set(34, 23, rd[4])
    c.set(35, 24, nv[1])

    # Red/Pink Cafe Ribbon Bow-Tie + Illustrated Mini Parfait Cup held on Mascot Belly (y=27..33)
    c.fill_rect(32, 26, 36, 27, rd[3])   # cute waiter bow-tie
    c.set(34, 26, yl[5])                 # gold bow bell!
    # Little white cafe apron & strawberry parfait motif printed on cutout
    c.fill_rect(30, 29, 38, 33, wh[6])
    c.fill_rect(33, 29, 35, 32, pk[4])
    c.set(34, 28, rd[4])

    # Twin Silver Steel Standee Clamps bolting the cardboard cutout cleanly onto the 3/4 stage plinth (y=36..38)!
    c.fill_rect(28, 36, 30, 38, sl[4])
    c.set(29, 36, wh[6])
    c.fill_rect(38, 36, 40, 38, sl[4])
    c.set(39, 36, wh[6])

    c.save("jp-j10-anime-collab-cafe")


# ==============================================================================
# 7. jp-j10-capsule-hotel-pod (64x48, 4x3, Class A) — 아키바 2단 캡슐호텔 수면 포드
# ==============================================================================
def gen_capsule_hotel_pod() -> None:
    """
    Clean futuristic white-and-navy stacked two-level Japanese capsule hotel
    sleeping pods with soft cyan interior glow and ladder. NO people.
    """
    c = Canvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    sl = P["steel"]
    yl = P["yellow"]
    gn = P["green"]
    rd = P["red"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Molded White-and-Navy Capsule Module Roof (x=3..60, y=2..9, 8px total) ---
    _draw_top_plane(c, 3, 2, 60, 9, nv[0], cw[3], cw[4], cw[5], wh[6], nv[1])
    # Recessed futuristic navy HVAC ventilation channels on top roof plane (y=4..6)
    for vx1, vx2 in ((8, 27), (36, 55)):
        c.fill_rect(vx1, 4, vx2, 6, nv[2])
        c.hline(vx1 + 1, vx2 - 1, 5, sl[4])
    # Soft cyan LED guide accent along front roof overhang bevel (y=8)
    c.hline(6, 57, 8, tl[5])

    # --- 2. Molded ABS White-and-Navy Two-Tier Pod Wall Shell (x=3..60, y=10..45 — strict vertical walls!) ---
    c.fill_rect(3, 10, 60, 45, nv[0])
    c.fill_rect(4, 10, 59, 42, cw[5])
    c.vline(4, 10, 42, wh[6])
    c.vline(59, 10, 42, cw[3])
    # Horizontal structural inter-level deck divider between Upper Pods & Lower Pods (y=26..27)
    c.hline(4, 59, 26, wh[6])
    c.hline(4, 59, 27, cw[3])
    # Central control & ladder column panel (x=29..34, y=10..42)
    c.fill_rect(29, 10, 34, 42, nv[1])
    c.vline(29, 10, 42, cw[2])
    c.vline(34, 10, 42, cw[2])

    def draw_capsule_bay(x1: int, y1: int, x2: int, y2: int, half_blind: bool = False) -> None:
        """Draws one futuristic octagonal-chamfered Japanese sleeping pod opening — strictly unmanned!"""
        # Navy chamfered pod bezel frame
        c.fill_rect(x1, y1, x2, y2, nv[1])
        # Chamfered futuristic ABS white corners
        for cx_c in (x1, x2):
            for cy_c in (y1, y2):
                c.set(cx_c, cy_c, cw[4])
        c.hline(x1 + 1, x2 - 1, y1, nv[2])
        c.hline(x1 + 1, x2 - 1, y2, wh[6])  # crisp lower pod entry sill

        # Deep pod interior cavity (x1+1..x2-1, y1+1..y2-1) bathed in soft cyan-blue ambient LED glow!
        ix1, iy1, ix2, iy2 = x1 + 1, y1 + 1, x2 - 1, y2 - 1
        c.fill_rect(ix1, iy1, ix2, iy2, gl[2])
        c.fill_rect(ix1 + 1, iy1 + 1, ix2 - 1, iy2 - 3, gl[3])
        # Glowing soft-cyan ceiling LED cove strip along inner ceiling & side cove
        c.hline(ix1 + 2, ix2 - 2, iy1, tl[5])
        c.hline(ix1 + 3, ix2 - 3, iy1 + 1, gl[6])
        # Perspective side ceiling ribs showing deep capsule tunnel!
        c.line(ix1, iy1 + 2, ix1 + 3, iy1 + 5, gl[4])
        c.line(ix2, iy1 + 2, ix2 - 3, iy1 + 5, gl[4])

        # Back wall ambient headboard console (small dark control panel + warm reading lamp dot + cyan clock)
        c.fill_rect(ix1 + 5, iy1 + 4, ix2 - 5, iy1 + 7, nv[0])
        c.hline(ix1 + 6, ix1 + 8, iy1 + 5, tl[5])   # digital alarm clock glow
        c.set(ix2 - 6, iy1 + 5, yl[5])              # warm pinpoint reading LED

        # 3/4 Interior Empty Made Mattress, Crisp White Pillow & Navy Duvet Band (iy2-3..iy2) — ZERO people!
        c.fill_rect(ix1 + 1, iy2 - 3, ix2 - 1, iy2, cw[4])
        c.hline(ix1 + 1, ix2 - 1, iy2 - 2, wh[6])   # clean white fitted sheet top plane
        # Fluffy white pillow neatly placed at left head of mattress
        c.fill_rect(ix1 + 2, iy2 - 3, ix1 + 6, iy2 - 2, wh[6])
        c.hline(ix1 + 2, ix1 + 6, iy2 - 1, cw[5])
        # Neat folded navy-blue hotel duvet runner across right half of empty mattress
        c.fill_rect(ix1 + 9, iy2 - 2, ix2 - 2, iy2 - 1, nv[3])
        c.hline(ix1 + 9, ix2 - 2, iy2 - 2, bl[4])

        if half_blind:
            # Pull-down slatted privacy roll-shade lowered halfway down upper-right pod (iy1..iy1+6)
            for by in range(iy1, iy1 + 7):
                scol = nv[2] if (by % 2 == 0) else nv[3]
                c.hline(ix1, ix2, by, scol)
            c.hline(ix1, ix2, iy1 + 6, sl[5])       # silver bottom pull-bar of privacy blind
            c.hline(ix1 + 8, ix2 - 8, iy1 + 6, wh[6])  # center finger pull tab

    # Left Stack: Upper Pod 101 (x=6..27, y=11..24) & Lower Pod 102 (x=6..27, y=28..41)
    draw_capsule_bay(6, 11, 27, 24, half_blind=False)
    draw_capsule_bay(6, 28, 27, 41, half_blind=False)

    # Right Stack: Upper Pod 201 with Half-Lowered Privacy Blind (x=36..57, y=11..24) & Lower Pod 202 (x=36..57, y=28..41)
    draw_capsule_bay(36, 11, 57, 24, half_blind=True)
    draw_capsule_bay(36, 28, 57, 41, half_blind=False)
    # Neatly folded blue capsule-hotel yukata & white towel set resting on Pod 202's empty mattress!
    c.fill_rect(47, 37, 51, 38, wh[6])
    c.hline(47, 51, 38, tl[4])

    # --- 3. Central Digital Pod Number Plaques & Brushed Stainless Boarding Ladder (x=29..34, y=11..45) ---
    # Illuminated Pod Number & Green "VACANT" Indicator Plates at Upper (y=12..15) and Lower (y=29..32)
    for py in (12, 29):
        c.fill_rect(30, py, 33, py + 2, kr[1])
        c.set(30, py + 1, tl[5])   # left pod number glow
        c.set(31, py + 1, gn[4])   # vacant green LED
        c.set(32, py + 1, gn[4])
        c.set(33, py + 1, tl[5])   # right pod number glow

    # Sleek Vertical Chrome Boarding Ladder mounted slightly forward of center column (x=29..34, y=17..45)
    # Cast shadow on navy column
    c.vline(30, 18, 43, nv[0])
    c.vline(34, 18, 43, nv[0])
    # Twin brushed stainless ladder side rails (x=29, x=33, y=17..45) + top grab loops (y=16..17)
    c.hline(29, 30, 16, wh[6])
    c.hline(32, 33, 16, wh[6])
    c.vline(29, 17, 45, sl[5])
    c.vline(29, 17, 32, wh[6])
    c.vline(33, 17, 45, sl[4])
    # 5 anti-slip chrome ladder rungs (y=21, 26, 31, 36, 41)
    for ry in (21, 26, 31, 36, 41):
        c.hline(30, 32, ry, wh[6])
        c.hline(30, 32, ry + 1, sl[2])
    # Rubberized floor anchor pads under ladder rails (y=45)
    c.set(29, 45, kr[1])
    c.set(33, 45, kr[1])

    # Dark Navy Recessed Base Kickplate with Glowing Cyan Corridor Night-Light Dots (y=43..45)
    c.fill_rect(4, 43, 28, 44, nv[1])
    c.fill_rect(35, 43, 59, 44, nv[1])
    for lx in (10, 22, 41, 53):
        c.hline(lx, lx + 1, 44, tl[5])

    c.save("jp-j10-capsule-hotel-pod")


# ==============================================================================
# 8. jp-j10-vr-booth-stand (48x48, 3x3, Class A) — VR 체험 존 스탠드와 헤드셋
# ==============================================================================
def gen_vr_booth_stand() -> None:
    """
    Compact dark-and-cyan Akiba VR demo booth with wall-mounted VR headset,
    motion controllers and glowing neon floor grid. NO people.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    pk = P["pink"]
    yl = P["yellow"]
    gn = P["green"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A Orthographic 3/4 Dark-and-Cyan VR Booth Canopy Header (x=3..44, y=2..11) ---
    _draw_top_plane(c, 3, 2, 44, 7, kr[0], kr[2], kr[3], sl[3], sl[5], nv[0])
    # Glowing electric-cyan neon tube along front bevel of upper canopy (y=6)
    c.hline(5, 42, 6, tl[5])

    # Illuminated "VR ZONE" Canopy Fascia (x=3..44, y=8..11)
    c.fill_rect(3, 8, 44, 11, kr[0])
    c.fill_rect(4, 8, 43, 10, nv[1])
    # Corner Base-Station IR Lighthouse Tracking Cubes (x=5..7 and x=40..42, y=8..10)
    for sx in (5, 40):
        c.fill_rect(sx, 8, sx + 2, 10, kr[1])
        c.set(sx + 1, 9, gn[5])  # active green laser-tracking status LED!
    # Bold glowing cyan/white pixel "VR" badge + magenta neon pulse bar in center header
    c.vline(13, 8, 9, wh[6]); c.set(14, 10, tl[5]); c.vline(15, 8, 9, wh[6])  # V
    c.vline(17, 8, 10, wh[6]); c.set(18, 8, tl[5]); c.set(19, 9, wh[6]); c.set(19, 10, tl[5])  # R
    c.hline(22, 34, 9, pk[4])
    c.hline(25, 37, 10, tl[5])

    # --- 2. Booth Back Tech Wall & Twin Neon Side Pillars (x=4..43, y=12..32) ---
    c.fill_rect(4, 12, 43, 32, kr[0])
    c.fill_rect(7, 12, 40, 32, nv[0])
    # Vertical dark-steel side partition pillars with embedded glowing cyan neon vertical strips (x=5, x=42)
    c.vline(4, 12, 32, sl[2])
    c.vline(5, 13, 31, tl[5])
    c.vline(6, 12, 32, kr[1])
    c.vline(41, 12, 32, kr[1])
    c.vline(42, 13, 31, tl[5])
    c.vline(43, 12, 32, sl[2])

    # (A) Left Back-Wall Spectator Preview Screen (x=8..24, y=14..27):
    #     Displays a vibrant Synthwave/Cyber-Arena VR demo preview!
    c.stroke_rect(8, 14, 24, 27, sl[3])
    c.fill_rect(9, 15, 23, 26, nv[1])
    # Glowing magenta-gold retro cyber sun on horizon (x=14..18, y=17..20)
    c.fill_rect(14, 17, 18, 20, pk[4])
    c.hline(15, 17, 17, yl[5])
    c.hline(14, 18, 19, nv[1])  # synthwave sun scanline cut
    # Cyan wireframe horizon & perspective lines on screen (y=21..25)
    c.hline(9, 23, 21, tl[5])
    c.hline(9, 23, 24, tl[3])
    c.line(16, 21, 10, 26, tl[4])
    c.line(16, 21, 16, 26, tl[5])
    c.line(16, 21, 22, 26, tl[4])
    # Tiny yellow "DEMO FREE" POP tag under screen (x=9..14, y=29..30)
    c.fill_rect(9, 29, 14, 30, yl[4])
    c.hline(9, 14, 29, rd[3])

    # (B) Right Back-Wall Illuminated VR Headset & Motion Controllers Dock (x=26..39, y=13..32):
    # Overhead retractable pulley tether cable running from ceiling to headset!
    c.vline(32, 12, 15, kr[2])
    c.set(32, 13, tl[4])
    # Illuminated dark-blue acrylic dock backboard (x=26..39, y=14..27)
    c.fill_rect(26, 14, 39, 27, nv[2])
    c.stroke_rect(26, 14, 39, 27, tl[4])

    # Wall-Mounted White-and-Black Futuristic VR Headset (HMD) on Cradle (x=28..37, y=15..20)
    c.hline(30, 35, 15, kr[1])            # top halo headstrap arch
    c.fill_rect(28, 16, 37, 20, kr[1])    # headset cushion frame
    c.fill_rect(29, 17, 36, 19, wh[6])    # sleek curved white HMD front visor!
    c.hline(29, 36, 19, cw[4])
    c.hline(30, 35, 18, tl[5])            # glowing cyan front visor light bar!
    c.set(29, 17, kr[2])                  # corner SLAM tracking camera L
    c.set(36, 17, kr[2])                  # corner SLAM tracking camera R

    # Pair of Ring-Halo VR Motion Controllers docked below headset (Left x=28..31, Right x=34..37, y=22..26)
    for cx_m in (28, 34):
        c.stroke_rect(cx_m, 22, cx_m + 3, 24, cw[5])  # white tracking ring halo
        c.set(cx_m + 1, 22, tl[5])                    # cyan tracking LED
        c.fill_rect(cx_m + 1, 24, cx_m + 2, 26, kr[1])  # ergonomic controller grip

    # Compact Lower VR Rig PC Console Box at Right Rear Corner (x=26..39, y=28..32)
    c.hline(26, 39, 28, sl[4])            # 3/4 console top bevel
    c.fill_rect(26, 29, 39, 32, kr[1])
    c.hline(28, 33, 30, tl[5])            # glowing GPU intake bar
    c.set(37, 30, gn[4])

    # --- 3. Walk-On Raised VR Platform Deck with Glowing Neon Floor Grid (x=3..44, y=33..45 — ZERO people!) ---
    # Deep 10px orthographic 3/4 dark matte VR play-zone floor deck (y=33..42)
    c.fill_rect(3, 33, 44, 42, kr[1])
    c.hline(3, 44, 33, sl[3])
    c.vline(3, 33, 42, sl[2])
    c.vline(44, 33, 42, sl[2])

    # Glowing Neon-Cyan Orthographic 3/4 VR Guardian Floor Grid (x=6..41, y=34..41)
    for gy in (34, 37, 41):
        c.hline(6, 41, gy, tl[3] if gy == 37 else tl[4])
    for gx in (6, 13, 20, 27, 34, 41):
        c.vline(gx, 34, 41, tl[3] if gx not in (6, 41) else tl[4])
    # Glowing Center Player Standing Target Ring (empty, unmanned!) at (x=19..28, y=36..40)
    c.stroke_rect(20, 36, 27, 40, tl[5])
    c.hline(22, 25, 38, pk[4])

    # Front 3px Step Edge with Yellow/Black Safety Corner Chevrons & Cyan Underglow (y=43..45)
    c.fill_rect(3, 43, 44, 45, kr[0])
    c.hline(4, 43, 43, sl[4])
    c.hline(12, 35, 44, tl[5])  # glowing cyan step underglow!
    # Left & Right yellow-black hazard step corner stripes
    for hx in (4, 6, 8, 39, 41, 43):
        c.set(hx, 44, yl[5])

    c.save("jp-j10-vr-booth-stand")


# ==============================================================================
# 9. jp-j10-claw-prize-cart (48x32, 3x2, Class B) — 오락실 경품 보충용 투명 카트
# ==============================================================================
def gen_claw_prize_cart() -> None:
    """
    Wheeled wire arcade utility cart loaded with wrapped pastel plushies
    and boxed figures ready for restocking.
    """
    c = Canvas(48, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    pk = P["pink"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 28, 43, 30, pv[0], pv[1])

    # --- 1. Cart Rear Wire Rim & Left Tubular Push Handle (x=3..42, y=7..25) ---
    # Ergonomic tubular chrome push-handle loop extending on left (x=3..6, y=7..23)
    c.hline(3, 6, 7, wh[6])
    c.hline(4, 6, 8, sl[4])
    c.vline(3, 7, 17, wh[6])
    c.vline(4, 8, 17, sl[4])
    c.fill_rect(3, 9, 4, 12, rd[3])   # red non-slip arcade handle grip!
    c.hline(3, 6, 17, sl[4])

    # Rear upper basket wire rail (x=6..42, y=9) & deep basket interior shadow base
    c.hline(6, 42, 9, sl[4])
    c.fill_rect(7, 10, 41, 23, nv[0])

    # --- 2. Overflowing Load of Wrapped Pastel Plushies & Boxed UFO-Catcher Figures (x=7..41, y=3..23) ---
    # (A) Left Pile (x=7..17, y=5..22): Jumbo Cellophane-Wrapped Pastel-Pink Lop-Bunny Plush & Mint Slime Plush!
    # Clear cellophane bag top twist-tie & yellow ribbon at y=4..5
    c.set(11, 4, wh[6])
    c.set(12, 4, gl[6])
    c.hline(11, 12, 5, yl[5])
    # Pink bunny ears + chubby pastel-pink plush body (x=8..16, y=6..17)
    c.fill_rect(9, 6, 10, 7, pk[5])
    c.fill_rect(13, 6, 14, 7, pk[5])
    c.fill_rect(8, 8, 16, 17, pk[4])
    c.fill_rect(9, 8, 15, 14, pk[5])
    c.fill_rect(10, 12, 14, 15, wh[6])  # cute white bunny belly
    c.set(10, 10, kr[1])                # button eye L
    c.set(14, 10, kr[1])                # button eye R
    c.set(12, 11, rd[4])                # tiny nose
    # Lower-left tucked pastel-mint plush visible through lower cart mesh (x=8..16, y=18..23)
    c.fill_rect(8, 18, 16, 23, tl[4])
    c.hline(9, 15, 19, tl[5])
    c.set(10, 20, kr[1])
    c.set(14, 20, kr[1])
    # Glossy diagonal clear plastic poly-bag sheen over pink bunny plush!
    c.line(9, 13, 12, 10, wh[6])

    # (B) Center Stack (x=18..29, y=3..23): Stacked Boxed Anime Scale Figures (with clear 3/4 box tops!)
    # Upper Figure Box (x=18..28, y=3..14): Royal-Blue & Gold Mecha/Heroine Prize Figure Box
    _draw_top_plane(c, 18, 3, 28, 7, nv[1], bl[3], bl[4], cw[5], wh[6], bl[2])
    c.set(25, 5, yl[5])  # gold authenticity hologram sticker on top flap!
    c.fill_rect(18, 8, 28, 15, bl[3])
    c.stroke_rect(18, 8, 28, 15, nv[1])
    # Clear blister display window inside figure box showing chibi figure silhouette (x=20..26, y=9..13)
    c.fill_rect(20, 9, 26, 13, gl[2])
    c.fill_rect(22, 10, 24, 12, pk[5])  # colorful figure hair/outfit inside blister!
    c.set(23, 12, wh[6])
    c.set(20, 9, wh[6])                 # blister window glare
    c.hline(19, 27, 14, yl[5])          # gold "PRIZE FIGURE" trim band

    # Lower Figure Box visible behind lower cart wires (x=18..29, y=16..23): Crimson & White Idol Box
    c.fill_rect(18, 16, 29, 23, rd[3])
    c.hline(18, 29, 16, wh[6])
    c.fill_rect(20, 18, 27, 22, wh[6])
    c.fill_rect(22, 19, 25, 21, yl[4])

    # (C) Right Pile (x=30..41, y=5..23): Wrapped Lemon-Yellow Chick Plush & Sky-Blue Cat Plush!
    c.set(35, 5, wh[6])                 # top cellophane crinkle tuft
    c.hline(34, 36, 6, pk[4])           # pink bag ribbon tie
    # Plump sunny yellow mascot chick plush (x=30..39, y=7..15)
    c.fill_rect(30, 7, 39, 15, yl[4])
    c.fill_rect(31, 7, 38, 13, yl[5])
    c.set(32, 10, kr[1])                # eye L
    c.set(36, 10, kr[1])                # eye R
    c.hline(34, 35, 11, or_[4])         # cute orange beak!
    c.line(37, 10, 39, 8, wh[6])        # clear bag specular glint
    # Lower-right pastel sky-blue & aqua plushies inside lower cage (x=30..40, y=16..23)
    c.fill_rect(30, 16, 40, 23, gl[5])
    c.fill_rect(31, 17, 39, 21, cw[5])
    c.set(33, 19, kr[1])
    c.set(37, 19, kr[1])
    c.set(35, 20, pk[4])

    # --- 3. Foreground Clear Acrylic & Chrome Wire-Mesh Cage Front (x=6..42, y=12..25) ---
    # Left & Right structural chrome corner posts (x=6, x=42, y=9..25)
    c.vline(6, 9, 25, wh[6])
    c.vline(7, 9, 25, sl[4])
    c.vline(41, 9, 25, sl[4])
    c.vline(42, 9, 25, sl[2])

    # Front upper chrome cage rim bar at y=12 (prizes rise proudly above y=12 in 3/4 view!)
    c.hline(6, 42, 12, wh[6])
    c.hline(7, 41, 13, sl[3])

    # Open vertical chrome wire bars & mid-rail letting all pastel prizes shine clearly behind!
    c.hline(7, 41, 18, cw[4])           # horizontal mid-cage wire
    for wx in range(11, 41, 5):
        c.vline(wx, 13, 23, cw[4])      # vertical chrome wire bars
    # Subtle acrylic side-shield corner specular ticks
    c.line(8, 22, 10, 20, wh[6])

    # Clipped Yellow Arcade Restock Inventory Tag / Clipboard hanging on front-right rail (x=38..44, y=11..16)
    c.fill_rect(39, 11, 44, 16, kr[1])
    c.fill_rect(40, 12, 43, 15, yl[4])
    c.hline(40, 43, 12, rd[3])
    c.hline(40, 42, 14, wh[6])

    # Bottom Chrome Steel Cart Tray Base (x=6..42, y=24..25)
    c.hline(6, 42, 24, wh[6])
    c.hline(6, 42, 25, sl[2])

    # --- 4. Four Arcade Swivel Caster Wheels (Front y=26..29, Rear 1px higher/darker y=26..28 for 3/4 depth) ---
    for rwx in (13, 34):
        c.fill_rect(rwx, 26, rwx + 1, 28, kr[0])
    for fwx in (8, 38):
        c.fill_rect(fwx, 26, fwx + 2, 27, sl[5])  # chrome caster fork
        c.fill_rect(fwx, 28, fwx + 2, 29, bl[2])  # non-marking blue polyurethane arcade wheel!
        c.set(fwx + 1, 28, wh[6])                 # axle hub

    c.save("jp-j10-claw-prize-cart")


# ==============================================================================
# 10. jp-j10-akiba-manhole-cvr (32x32, 2x2, Class C) — 아키바 일러스트 컬러 맨홀 뚜껑
# ==============================================================================
def gen_akiba_manhole_cvr() -> None:
    """
    Walkable ground decal of a colorful ornate circular Japanese anime-district
    commemorative street manhole cover.
    Class C flat walkable street decal (flush cast-iron bezel, zero vertical box wall).
    """
    c = Canvas(32, 32)
    ib = P["ibushi"]
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]

    cx, cy = 15.5, 15.5

    # --- 1. Flush Cast-Iron Outer Street Collar & Bevel Ring (r <= 14.2) ---
    for y in range(32):
        for x in range(32):
            r = math.hypot(x - cx, y - cy)
            if r <= 14.2:
                if r > 13.0:
                    # Outer street collar seated flush into pavement (top-left catchlight, bottom-right recessed seam)
                    col = ib[4] if (x + y < 30) else ib[1]
                elif r > 12.0:
                    # Dark cast-iron manhole lid groove seam
                    col = kr[0]
                elif r > 10.0:
                    # Ornate Cobalt-Blue & Cast-Iron Commemorative Outer Ring!
                    col = bl[2] if ((x + y) % 2 == 0) else nv[2]
                elif r > 9.0:
                    # Golden cloisonne inner separator rim
                    col = yl[4] if (x + y < 31) else or_[3]
                else:
                    # Inner commemorative enamel sky backdrop (vivid Akiba electric night blue!)
                    col = bl[3] if (y < 15) else nv[2]
                c.set(x, y, col)

    # Authentic Japanese manhole side pry-bar keyhole notches at East & West collar edges (y=15..16)
    c.fill_rect(2, 15, 3, 16, kr[0])
    c.fill_rect(28, 15, 29, 16, kr[0])

    # 8 Golden/Silver Radial Cast-Iron Studs & Sakura Petals around the Cobalt Outer Ring (r ≈ 11)
    ring_studs = [
        (15, 4, yl[5]), (16, 4, yl[5]),      # N gold crest
        (23, 7, pk[5]), (8, 7, pk[5]),       # NE / NW pink sakura studs
        (26, 15, sl[6]), (5, 15, sl[6]),     # E / W silver bolt lugs
        (23, 23, pk[4]), (8, 23, pk[4]),     # SE / SW pink sakura studs
    ]
    for sx, sy, scol in ring_studs:
        c.set(sx, sy, scol)

    # --- 2. Center Full-Color Cloisonne Enamel Akihabara Illustration (inside r <= 9.0) ---
    # (A) Neon Electric-Town Building Skyline Silhouette on Left & Right Horizon (y=15..20)
    c.fill_rect(8, 15, 10, 20, tl[4])
    c.set(9, 16, yl[5])
    c.set(9, 18, pk[4])
    c.fill_rect(21, 14, 23, 20, pk[3])
    c.set(22, 15, wh[6])
    c.set(22, 17, tl[5])

    # (B) Central Iconic Akiba Crowned Electric-Neko / Retro-Pad Enamel Emblem (x=11..20, y=8..21)
    # Golden Electric Lightning Bolt / Crown Crest at Top Center (x=14..17, y=8..10)
    c.hline(14, 17, 9, yl[5])
    c.set(14, 8, yl[5])
    c.set(16, 8, wh[6])
    c.set(17, 8, yl[4])

    # Cute Cloisonne White-and-Cyan Chibi Electric-Cat / Console Mascot Medallion (x=11..20, y=10..19)
    # Pointed kitty ears (x=11..12 and x=19..20, y=10..11)
    c.fill_rect(11, 10, 12, 11, wh[6])
    c.set(12, 11, pk[4])
    c.fill_rect(19, 10, 20, 11, wh[6])
    c.set(19, 11, pk[4])
    # Rounded enamel mascot head/body in crisp white & mint-cyan cloisonne!
    c.fill_rect(11, 12, 20, 18, wh[6])
    c.hline(12, 19, 11, wh[6])
    c.hline(12, 19, 19, cw[4])
    # Cyan headphones worn on left & right of mascot head (`x=10, x=21, y=13..16`)!
    c.fill_rect(10, 13, 10, 16, tl[5])
    c.fill_rect(21, 13, 21, 16, tl[5])
    c.hline(12, 19, 11, tl[4])  # headphone band
    # Expressive dark-navy enamel eyes + pink cheeks + cute golden lightning collar!
    c.fill_rect(13, 14, 13, 15, nv[0])
    c.fill_rect(18, 14, 18, 15, nv[0])
    c.set(12, 16, pk[4])
    c.set(19, 16, pk[4])
    c.hline(15, 16, 16, rd[4])  # happy mouth

    # Mini Classic Red-and-Gold Retro Gamepad Held at Mascot Center (x=13..18, y=18..20)
    c.fill_rect(13, 18, 18, 20, rd[3])
    c.fill_rect(14, 19, 17, 19, yl[5])
    c.set(14, 19, kr[1])        # micro D-pad
    c.set(17, 19, wh[6])        # micro A/B buttons

    # --- 3. Bottom Curved Crimson-and-Gold "AKIBA" Commemorative Nameplate Ribbon (x=10..21, y=22..25) ---
    c.fill_rect(10, 22, 21, 25, rd[3])
    c.hline(10, 21, 22, yl[5])
    c.hline(11, 20, 25, yl[4])
    # Crisp alternating white/gold pixel lettering ticks inside ribbon (y=23..24)
    for lx in (11, 13, 15, 17, 19):
        c.vline(lx, 23, 24, wh[6])
    c.set(12, 23, wh[6])
    c.set(20, 24, yl[5])

    # Subtle Anti-Slip Cast-Iron Waffle Texture Dots in Sky Corners so it reads unmistakably as a street manhole lid!
    for tx, ty in ((10, 11), (21, 11), (9, 21), (22, 21)):
        c.set(tx, ty, yl[5])

    c.save("jp-j10-akiba-manhole-cvr")


ITEMS = [
    ("jp-j10-cosplay-backdrop", 4, 3, "A"),
    ("jp-j10-cosplay-vanity-mir", 3, 3, "A"),
    ("jp-j10-coin-locker-akiba", 3, 3, "A"),
    ("jp-j10-akiba-guide-map", 3, 3, "A"),
    ("jp-j10-tax-free-kiosk", 3, 2, "B"),
    ("jp-j10-anime-collab-cafe", 3, 3, "A"),
    ("jp-j10-capsule-hotel-pod", 4, 3, "A"),
    ("jp-j10-vr-booth-stand", 3, 3, "A"),
    ("jp-j10-claw-prize-cart", 3, 2, "B"),
    ("jp-j10-akiba-manhole-cvr", 2, 2, "C"),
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
        "J10 Akihabara Cosplay Studio, Capsule Hotel, VR Booth & District Facilities - Batch j10_b09 (4x QA + 1x | fable-city.json)",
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
    gen_cosplay_backdrop()
    gen_cosplay_vanity_mir()
    gen_coin_locker_akiba()
    gen_akiba_guide_map()
    gen_tax_free_kiosk()
    gen_anime_collab_cafe()
    gen_capsule_hotel_pod()
    gen_vr_booth_stand()
    gen_claw_prize_cart()
    gen_akiba_manhole_cvr()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
