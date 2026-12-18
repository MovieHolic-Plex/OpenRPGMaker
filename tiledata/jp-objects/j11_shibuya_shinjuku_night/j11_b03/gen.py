#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Japanese Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b03
(시모키타자와·시부야 라이브하우스·인디 밴드 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned stage, PA booth, bar counter, door & DJ booth!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides;
    Class C dance-floor decal flush and walkable)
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
    """Compact 3x5 / 4x5 pixel font helper for crisp 1x readable livehouse signage."""
    font_map: dict[str, list[str]] = {
        "A": ["010", "101", "111", "101", "101"],
        "B": ["110", "101", "110", "101", "110"],
        "C": ["111", "100", "100", "100", "111"],
        "D": ["110", "101", "101", "101", "110"],
        "E": ["111", "100", "110", "100", "111"],
        "F": ["111", "100", "110", "100", "100"],
        "G": ["111", "100", "101", "101", "111"],
        "H": ["101", "101", "111", "101", "101"],
        "I": ["111", "010", "010", "010", "111"],
        "J": ["001", "001", "001", "101", "111"],
        "K": ["101", "101", "110", "101", "101"],
        "L": ["100", "100", "100", "100", "111"],
        "M": ["10001", "11011", "10101", "10001", "10001"],
        "N": ["1001", "1101", "1011", "1001", "1001"],
        "O": ["111", "101", "101", "101", "111"],
        "P": ["111", "101", "111", "100", "100"],
        "R": ["110", "101", "110", "101", "101"],
        "S": ["111", "100", "111", "001", "111"],
        "T": ["111", "010", "010", "010", "010"],
        "U": ["101", "101", "101", "101", "111"],
        "V": ["101", "101", "101", "101", "010"],
        "W": ["10001", "10001", "10101", "11011", "10001"],
        "X": ["101", "101", "010", "101", "101"],
        "Y": ["101", "101", "010", "010", "010"],
        "Z": ["111", "001", "010", "100", "111"],
        "1": ["010", "110", "010", "010", "111"],
        "6": ["111", "100", "111", "101", "111"],
        "0": ["111", "101", "101", "101", "111"],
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
# 1. jp-j11-livehouse-stage-r (64x48, 4x3, Class A) — 라이브하우스 조명 트러스 무대
# ==============================================================================
def gen_livehouse_stage_r() -> None:
    """
    Unmanned intimate Tokyo underground livehouse rock stage framed by dark steel
    lighting truss, colored LED pars, drum kit and vocal mic. NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow beneath raised livehouse stage platform
    c.shadow_rect(2, 43, 62, 46, pv[0], pv[1])

    # --- 1. Acoustic Dark Brick & Pleated Curtain Stage Back Wall (x=8..55, y=10..29) ---
    c.fill_rect(8, 10, 55, 29, kr[0])
    for y in range(11, 29):
        for x in range(9, 55):
            # Subtle vertical velvet backdrop pleats + upper LED wash gradient
            pleat = (x - 9) % 4
            base = kr[1] if pleat in (0, 3) else kr[2]
            if y < 16:
                if 13 <= x <= 21:
                    base = pk[0] if pleat in (0, 3) else pk[1]
                elif 28 <= x <= 35:
                    base = nv[1] if pleat in (0, 3) else bl[1]
                elif 42 <= x <= 50:
                    base = tl[0] if pleat in (0, 3) else tl[1]
            c.set(x, y, base)

    # --- 2. Raised Livehouse Wooden Stage Deck & Front Riser (x=2..61, y=28..44) ---
    # Deep 10px 3/4 Top Stage Floor Plane (y=28..38) + 1px Bevel Lip (y=39) + Riser Front (y=40..44)
    c.fill_rect(2, 28, 61, 44, kr[0])
    for y in range(29, 39):
        for x in range(3, 61):
            col = dw[2] if (y % 2 == 0) else dw[3]
            if (x + y * 7) % 11 == 0:
                col = wd[2]
            # Colored stage spotlight pools on dark stage floorboards
            if ((x - 18) ** 2) / 36.0 + ((y - 34) ** 2) / 14.0 <= 1.0:
                col = pk[1] if y % 2 == 0 else pk[2]
            elif ((x - 32) ** 2) / 49.0 + ((y - 34) ** 2) / 16.0 <= 1.0:
                col = wd[3] if y % 2 == 0 else wd[4]
            elif ((x - 46) ** 2) / 36.0 + ((y - 34) ** 2) / 14.0 <= 1.0:
                col = tl[1] if y % 2 == 0 else gl[2]
            c.set(x, y, col)
    # Stage plank seam lines
    for py in (31, 34, 37):
        for x in range(3, 61):
            if (x % 9) != 0:
                c.set(x, py, dw[1])

    # Crisp 1px stage front steel nosing trim (y=39) & gaffer tape markers
    c.hline(3, 60, 39, sl[4])
    for tx in (16, 31, 46):
        c.hline(tx, tx + 2, 39, yl[4])

    # Vertical Stage Front Fascia / Riser Skirt (y=40..44)
    c.fill_rect(3, 40, 60, 43, kr[1])
    c.hline(3, 60, 40, kr[0])
    for sx in (3, 17, 31, 45, 59):
        c.vline(sx, 40, 43, sl[2])
        c.set(sx, 41, sl[4])
    # Subtle scuff plates along stage kickboard
    c.hline(5, 15, 42, ap[2])
    c.hline(19, 29, 42, ap[2])
    c.hline(33, 43, 42, ap[2])
    c.hline(47, 57, 42, ap[2])

    # --- 3. Center-Stage Unmanned Drum Kit on Dark Rug (x=21..42, y=15..33) ---
    # Drum rug mat on stage floor
    c.fill_rect(21, 28, 42, 33, ap[1])
    c.stroke_rect(21, 28, 42, 33, ap[2])

    # Brass Crash & Ride Cymbals on Chrome Boom Stands (left x=21..26, right x=37..42)
    # Left Crash Cymbal
    c.vline(23, 18, 31, sl[4])
    c.set(22, 31, sl[3])
    c.set(24, 31, sl[3])
    c.fill_ellipse(23.5, 17.5, 3.2, 1.4, yl[3])
    c.hline(21, 25, 17, yl[5])
    c.set(23, 17, wh[6])

    # Right Ride Cymbal
    c.vline(40, 19, 31, sl[4])
    c.set(39, 31, sl[3])
    c.set(41, 31, sl[3])
    c.fill_ellipse(39.5, 18.5, 3.4, 1.5, yl[3])
    c.hline(37, 42, 18, yl[4])
    c.set(39, 18, yl[5])

    # Hi-hat on left (x=24..27, y=22..31)
    c.vline(25, 22, 31, sl[3])
    c.hline(24, 27, 22, yl[4])
    c.hline(24, 27, 23, yl[2])

    # Snare Drum (x=25..29, y=24..29) with 3/4 elliptical white batter head
    c.fill_rect(25, 25, 29, 29, rd[1])
    c.hline(26, 28, 26, rd[3])
    c.hline(26, 28, 24, wh[6])
    c.hline(25, 29, 25, cw[4])
    c.vline(27, 28, 31, sl[3])

    # Floor Tom on right (x=35..39, y=24..30)
    c.fill_rect(35, 25, 39, 30, kr[0])
    c.fill_rect(36, 26, 38, 29, rd[2])
    c.hline(36, 38, 24, wh[5])
    c.hline(35, 39, 25, cw[3])

    # Twin Rack Toms (x=28..31 & x=32..35, y=19..23)
    for tx in (28, 32):
        c.fill_rect(tx, 20, tx + 3, 23, kr[0])
        c.hline(tx + 1, tx + 2, 21, rd[3])
        c.hline(tx + 1, tx + 2, 19, wh[6])
        c.hline(tx, tx + 3, 20, cw[4])

    # Center Bass Kick Drum facing audience (cx=31.5, cy=27.5, r=4)
    c.fill_ellipse(31.5, 27.5, 4.2, 4.2, kr[0])
    c.fill_ellipse(31.5, 27.5, 3.4, 3.4, sl[4])
    c.fill_ellipse(31.5, 27.5, 2.6, 2.6, wh[5])
    c.hline(30, 33, 26, wh[6])
    # Kick drum black logo & port hole
    c.hline(30, 32, 27, kr[1])
    c.set(33, 28, kr[0])

    # --- 4. Unmanned Stage-Left Guitar on Stand & Stage-Right Combo Amp ---
    # Stage-left resting electric guitar on A-frame stand (x=11..16, y=22..34)
    c.vline(13, 21, 29, wd[5])   # maple guitar neck
    c.set(13, 20, wh[5])         # headstock tuners
    c.fill_ellipse(13.5, 30.5, 2.5, 2.8, rd[3])  # crimson guitar body
    c.set(12, 29, rd[5])
    c.hline(13, 14, 30, wh[6])   # white pickguard
    c.set(11, 33, kr[0])
    c.set(15, 33, kr[0])

    # Stage-right compact bass/guitar combo amp stack (x=46..53, y=22..33)
    _draw_top_plane(c, 46, 22, 53, 25, kr[0], kr[1], kr[2], kr[3], sl[3], kr[0])
    c.fill_rect(46, 26, 53, 33, kr[0])
    c.hline(47, 52, 26, yl[3])   # brass control strip
    c.set(52, 26, rd[4])         # power jewel LED
    c.fill_rect(47, 27, 52, 32, ap[1])
    c.hline(48, 51, 29, wh[5])   # amp badge

    # --- 5. Center-Front Vocal Microphone on Boom Stand & Twin Floor Monitors ---
    # Twin compact front floor wedges (left x=13..19, right x=44..50, y=34..38)
    for wx in (13, 44):
        c.fill_rect(wx, 34, wx + 6, 38, kr[0])
        c.hline(wx + 1, wx + 5, 34, kr[3])
        c.fill_rect(wx + 1, 35, wx + 5, 37, ap[2])
        c.set(wx + 3, 36, sl[4])

    # Center Vocal Mic Stand (x=31..33, y=26..37) — strictly unmanned!
    c.fill_ellipse(31.5, 36.8, 2.0, 1.0, kr[0])
    c.set(31, 36, sl[3])
    c.vline(31, 27, 36, sl[5])
    c.line(31, 28, 33, 26, sl[4])
    c.set(33, 26, wh[6])  # silver dynamic mic grille ball

    # --- 6. Heavy Dark-Steel 3/4 Box-Truss Lighting Gantry & Colored LED PAR Cans ---
    # Vertical Left & Right Box-Truss Towers (x=3..8 & x=55..60, y=2..39)
    for tx in (3, 55):
        c.fill_rect(tx, 7, tx + 5, 38, kr[0])
        c.vline(tx + 1, 8, 37, sl[3])
        c.vline(tx + 4, 8, 37, sl[2])
        # Lattice diagonal X-webbing inside truss column
        for ty in range(9, 36, 4):
            c.set(tx + 2, ty, sl[4])
            c.set(tx + 3, ty + 1, sl[3])
            c.set(tx + 3, ty + 2, sl[4])
            c.set(tx + 2, ty + 3, sl[3])
        # Base plate bolted to stage corners
        c.fill_rect(tx, 37, tx + 5, 38, sl[2])
        c.hline(tx + 1, tx + 4, 37, sl[5])

    # Top Horizontal Overhead Box-Truss Span (Class A 6px 3/4 Top Plane, x=3..60, y=2..10)
    _draw_top_plane(c, 3, 2, 60, 7, kr[0], sl[1], sl[2], sl[3], sl[4], kr[0])
    # Top truss lattice cutouts / cross-bars on the 3/4 top face (y=3..5)
    for gx in range(6, 58, 5):
        c.vline(gx, 3, 5, kr[1])
        c.set(gx + 1, 3, sl[5])
        c.set(gx + 2, 4, kr[1])
    # Front vertical chord of overhead box truss (y=8..10)
    c.fill_rect(3, 8, 60, 10, kr[0])
    c.hline(4, 59, 8, sl[3])
    c.hline(4, 59, 10, sl[2])
    for gx in range(5, 58, 3):
        c.set(gx, 9, sl[4] if (gx % 2 == 0) else kr[1])

    # Six Glowing Colored LED PAR Cans Suspended Below Truss (y=10..15)
    pars = [
        (12, pk[3], pk[5]),   # hot magenta
        (19, gl[4], gl[6]),   # electric cyan
        (27, yl[3], yl[5]),   # warm amber
        (35, bl[3], bl[5]),   # cobalt blue
        (43, tl[3], tl[5]),   # mint cyan
        (50, rd[3], or_[5]),  # crimson-orange
    ]
    for lx, col_mid, col_hi in pars:
        c.vline(lx + 1, 10, 11, sl[3])  # mounting yoke
        c.fill_rect(lx, 11, lx + 3, 14, kr[0])
        c.fill_rect(lx + 1, 12, lx + 2, 14, col_mid)
        c.set(lx + 1, 13, col_hi)
        c.set(lx + 2, 14, wh[6])

    c.save("jp-j11-livehouse-stage-r")


# ==============================================================================
# 2. jp-j11-marshall-amp-wall (48x48, 3x3, Class A) — 대형 2단 기타 앰프 스택 벽
# ==============================================================================
def gen_marshall_amp_wall() -> None:
    """
    Twin towering black-and-gold rock guitar full-stack amplifier cabinets with
    glowing amber power switches and coiled instrument cables.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow under twin amplifier wall + floor pedals
    c.shadow_rect(2, 42, 45, 46, pv[0], pv[1])

    def draw_full_stack(x1: int, x2: int, led_amber: bool = True) -> None:
        # --- A. Lower 4x12 Base Speaker Cabinet (x1..x2, y=30..43) ---
        c.fill_rect(x1, 30, x2, 43, kr[0])
        # Rubber feet at y=44
        c.fill_rect(x1 + 1, 43, x1 + 3, 44, kr[1])
        c.fill_rect(x2 - 3, 43, x2 - 1, 44, kr[1])
        # Black Tolex outer cabinet casing
        c.stroke_rect(x1 + 1, 30, x2 - 1, 42, kr[2])
        # Protective steel corner caps
        for cx, cy in ((x1 + 1, 30), (x2 - 1, 30), (x1 + 1, 42), (x2 - 1, 42)):
            c.set(cx, cy, sl[3])
        # Crisp white piping trim around woven speaker grille (x1+2..x2-2, y=31..41)
        c.stroke_rect(x1 + 2, 31, x2 - 2, 41, cw[3])
        # Woven charcoal speaker cloth + subtle 4x12 speaker cone circles behind mesh
        for y in range(32, 41):
            for x in range(x1 + 3, x2 - 2):
                weave = ap[1] if ((x + y) % 2 == 0) else kr[1]
                # 4 speaker cone silhouettes
                in_cone = (
                    (x in range(x1 + 4, x1 + 9) or x in range(x2 - 8, x2 - 3))
                    and (y in (33, 34, 35) or y in (38, 39, 40))
                )
                if in_cone and ((x + y) % 2 == 0):
                    weave = ap[2]
                c.set(x, y, weave)
        # Classic white script logo badge in upper-center of grille
        mid = (x1 + x2) // 2
        c.hline(mid - 3, mid + 3, 34, wh[6])
        c.set(mid - 3, 35, cw[4])
        c.set(mid + 3, 33, wh[5])

        # --- B. Upper 4x12 Angled/Stacked Speaker Cabinet (x1..x2, y=16..29) ---
        # Slight 1px 3/4 shelf seam between lower & upper cab
        c.hline(x1 + 1, x2 - 1, 29, kr[0])
        c.fill_rect(x1, 16, x2, 29, kr[0])
        c.stroke_rect(x1 + 1, 17, x2 - 1, 28, kr[2])
        c.hline(x1 + 1, x2 - 1, 16, kr[3])  # 1px exposed cabinet rim below head
        for cx, cy in ((x1 + 1, 17), (x2 - 1, 17), (x1 + 1, 28), (x2 - 1, 28)):
            c.set(cx, cy, sl[4])
        c.stroke_rect(x1 + 2, 18, x2 - 2, 27, cw[4])
        for y in range(19, 27):
            for x in range(x1 + 3, x2 - 2):
                weave = ap[2] if ((x + y) % 2 == 0) else kr[1]
                in_cone = (
                    (x in range(x1 + 4, x1 + 9) or x in range(x2 - 8, x2 - 3))
                    and (y in (20, 21) or y in (24, 25))
                )
                if in_cone and ((x + y) % 2 == 0):
                    weave = ap[3]
                c.set(x, y, weave)
        # Crisp white script emblem
        c.hline(mid - 3, mid + 3, 21, wh[6])
        c.set(mid - 4, 22, cw[4])
        c.set(mid + 3, 20, wh[5])

        # --- C. Tube Amplifier Head on Top (x1+1..x2-1, y=3..15) — Class A 6px 3/4 Top! ---
        hx1, hx2 = x1 + 1, x2 - 1
        _draw_top_plane(c, hx1, 3, hx2, 8, kr[0], kr[1], kr[2], kr[3], sl[3], kr[0], grain=True)
        # Top strap carry handle mounted centered on 3/4 top face (y=4..6)
        c.set(mid - 4, 5, sl[5])
        c.set(mid + 4, 5, sl[5])
        c.hline(mid - 3, mid + 3, 4, kr[0])
        c.hline(mid - 3, mid + 3, 5, kr[3])
        # Amp Head Front Face (y=9..15)
        c.fill_rect(hx1, 9, hx2, 15, kr[0])
        c.stroke_rect(hx1 + 1, 9, hx2 - 1, 14, cw[3])
        # Upper dark cloth strip with miniature white script logo (y=10..11)
        c.fill_rect(hx1 + 2, 10, hx2 - 2, 11, kr[1])
        c.hline(mid - 2, mid + 2, 10, wh[6])
        # Iconic Brushed Gold Control Faceplate along bottom of head (y=12..14)
        c.fill_rect(hx1 + 2, 12, hx2 - 2, 13, yl[3])
        c.hline(hx1 + 2, hx2 - 2, 12, yl[4])
        # Glowing Amber/Red Power & Standby Rocker Switches on left + rotary EQ knobs
        c.set(hx1 + 3, 13, or_[5] if led_amber else rd[4])
        c.set(hx1 + 4, 13, rd[3])
        for kx in range(hx1 + 6, hx2 - 2, 2):
            c.set(kx, 13, kr[0])
        # Input jack glint on far right
        c.set(hx2 - 2, 13, wh[5])

    # Draw twin towering stacks side-by-side
    draw_full_stack(3, 22, led_amber=True)
    draw_full_stack(25, 44, led_amber=True)

    # --- Foreground Details: Coiled Instrument Cable (left) & Stompbox Pedalboard (right) ---
    # Coiled orange-black braided guitar cable on floor in front of left stack (x=6..19, y=42..46)
    c.fill_ellipse(12.5, 44.2, 5.2, 1.8, kr[0])
    c.hline(9, 16, 43, or_[4])
    c.hline(8, 17, 45, or_[3])
    c.set(9, 44, or_[5])
    c.set(16, 44, or_[4])
    # Cable running up into left amp head input jack
    c.vline(19, 14, 43, kr[1])
    c.set(19, 13, sl[5])

    # Compact 3-pedal Guitar Effect Pedalboard in front of right stack (x=27..41, y=41..45)
    c.fill_rect(27, 41, 41, 45, kr[0])
    c.hline(28, 40, 41, sl[2])
    # Three colorful stompboxes ( overdrive green, distortion orange, delay blue )
    pedals = [(29, gr[4], gr[5]), (33, or_[4], yl[5]), (37, P["blue"][4], wh[6])]
    for px, pcol, pled in pedals:
        c.fill_rect(px, 42, px + 2, 44, pcol)
        c.set(px + 1, 42, pled)   # glowing LED indicator
        c.set(px + 1, 44, sl[5])  # chrome footswitch

    c.save("jp-j11-marshall-amp-wall")


# ==============================================================================
# 3. jp-j11-livehouse-pa-booth (48x32, 3x2, Class B) — 객석 뒤 음향·조명 믹서 부스
# ==============================================================================
def gen_livehouse_pa_booth() -> None:
    """
    Compact livehouse sound-engineer booth holding a glowing multi-channel audio
    mixing console, DMX light faders and studio headphones. NO people.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    dw = P["darkwood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Contact shadow beneath FOH mixer booth
    c.shadow_rect(3, 27, 45, 30, pv[0], pv[1])

    # --- 1. Booth Desk Top Plane (Class B: Deep 11px 3/4 Top Surface, x=3..44, y=6..18) ---
    _draw_top_plane(c, 3, 6, 44, 18, kr[0], dw[1], dw[2], dw[3], sl[3], kr[0], grain=True)

    # --- 2. Booth Vertical Front Skirt & 19-Inch Outboard Gear Rack (x=3..44, y=19..28) ---
    c.fill_rect(3, 19, 44, 28, kr[0])
    c.fill_rect(4, 19, 43, 27, kr[1])
    # Steel corner trim posts
    c.vline(4, 19, 27, sl[3])
    c.vline(25, 19, 27, sl[2])
    c.vline(43, 19, 27, sl[2])
    c.hline(4, 43, 27, sl[1])

    # Left Bay: Recessed 19-inch Rackmount Compressor / Graphic EQ Units (x=6..23, y=20..26)
    c.fill_rect(6, 20, 23, 26, kr[0])
    # Top 1U Stereo VU Compressor unit (y=21..22)
    c.fill_rect(7, 21, 22, 22, sl[2])
    c.hline(8, 11, 21, gr[4])
    c.set(12, 21, yl[4])
    c.set(13, 21, rd[4])
    c.hline(15, 18, 21, gr[4])
    c.set(19, 21, yl[4])
    c.set(21, 21, or_[4])
    # Bottom 1U Power Conditioner & Digital Delay (y=24..25)
    c.fill_rect(7, 24, 22, 25, kr[2])
    c.hline(8, 11, 24, gl[5])  # cyan LCD readout
    for rx in (14, 16, 18, 20):
        c.set(rx, 24, sl[5])
    c.set(21, 24, rd[4])

    # Right Bay: Acoustic Foam Panel with Yellow/Black "PA BOOTH" Plaque (x=27..41, y=20..26)
    for y in range(20, 27):
        for x in range(27, 42):
            c.set(x, y, ap[1] if ((x + y) % 2 == 0) else kr[1])
    c.fill_rect(30, 21, 39, 25, kr[0])
    c.fill_rect(31, 22, 38, 24, yl[4])
    c.set(32, 23, kr[0])
    c.set(34, 23, kr[0])
    c.set(36, 23, kr[0])

    # --- 3. Multi-Channel Live Audio Mixing Console on Left Desk (x=6..27, y=4..16) ---
    # Raised angled LED Meter Bridge along back edge of mixer (x=6..27, y=4..6)
    c.fill_rect(6, 4, 27, 6, kr[0])
    for mx in range(8, 26, 2):
        h_lv = (mx * 3) % 3
        c.set(mx, 5, gr[4])
        if h_lv >= 1:
            c.set(mx + 1, 5, yl[4])
        if h_lv == 2:
            c.set(mx, 4, rd[4])
        else:
            c.set(mx, 4, gr[5])

    # Sloped Mixer Chassis Surface (x=6..27, y=7..15)
    c.fill_rect(6, 7, 27, 15, kr[0])
    c.fill_rect(7, 7, 26, 14, sl[1])
    c.vline(7, 7, 14, sl[3])  # brushed aluminum cheek left
    c.vline(26, 7, 14, sl[2]) # cheek right
    # Channel strip EQ & Aux rows (y=7..9)
    for cx in range(8, 22, 2):
        c.set(cx, 7, gl[5])   # high-EQ cyan pot
        c.set(cx, 8, or_[4])  # aux send orange pot
        c.set(cx, 9, gr[4])   # mute/signal LED
    # Glowing master TFT screen on mixer upper-right (x=22..25, y=7..9)
    c.fill_rect(22, 7, 25, 9, nv_col := P["navy"][1])
    c.hline(22, 24, 8, gl[5])
    c.set(25, 7, pk[4])

    # Parallel Channel Fader Bank + Red Master Faders (y=10..14)
    for cx in range(8, 22, 2):
        c.vline(cx, 10, 14, kr[0])
        f_pos = 11 + ((cx // 2) % 3)
        c.set(cx, f_pos, wh[6])
    # Twin Red Master Faders (x=23, 24)
    for mfx in (23, 25):
        c.vline(mfx, 10, 14, kr[0])
        c.set(mfx, 11, rd[4])

    # Tiny Flexible Gooseneck Console Lamp casting warm pool (x=5..8, y=2..6)
    c.vline(5, 3, 6, sl[3])
    c.hline(5, 7, 2, sl[4])
    c.set(7, 3, yl[5])
    c.set(8, 3, wh[6])

    # --- 4. DMX Lighting Controller Pad & Coiled Studio Headphones on Right (x=29..42, y=6..16) ---
    # DMX Lighting Cue Pad (x=29..41, y=6..11)
    c.fill_rect(29, 6, 41, 11, kr[0])
    c.fill_rect(30, 7, 40, 10, kr[2])
    cue_cols = [gl[5], pk[4], yl[4], bl[4], tl[4], or_[4]]
    for idx, qx in enumerate(range(30, 36)):
        c.set(qx, 8, cue_cols[idx])
        c.set(qx, 9, cue_cols[(idx + 2) % 6])
    # Mini DMX joystick / encoder wheel on right of pad
    c.fill_rect(37, 8, 39, 9, sl[4])
    c.set(38, 8, wh[6])

    # Studio Monitor Headphones resting flat on desk (x=31..40, y=12..15) — NO engineer!
    c.hline(33, 38, 12, kr[0])
    c.hline(34, 37, 12, sl[4])  # padded headband arch
    c.fill_rect(32, 13, 33, 15, kr[0])  # left earcup
    c.set(32, 14, sl[4])
    c.fill_rect(38, 13, 39, 15, kr[0])  # right earcup
    c.set(39, 14, sl[4])
    # Coiled headphone lead
    c.hline(28, 31, 14, kr[1])

    c.save("jp-j11-livehouse-pa-booth")


# ==============================================================================
# 4. jp-j11-livehouse-bar-cnt (64x32, 4x2, Class B) — 라이브하우스 원드링크 바 카운터
# ==============================================================================
def gen_livehouse_bar_cnt() -> None:
    """
    Unmanned gritty underground livehouse drink counter with beer tap, glowing
    mini cooler, plastic cup stack and drink-ticket tray. NO people.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow beneath bar counter
    c.shadow_rect(3, 27, 61, 30, pv[0], pv[1])

    # --- 1. Counter Top Surface (Class B: Deep 9px 3/4 Worn Wood/Steel Top, x=3..60, y=9..18) ---
    _draw_top_plane(c, 3, 9, 60, 18, kr[0], dw[2], wd[2], wd[3], wd[5], dw[0], grain=True)
    # Stainless steel spill-mat insert under beer tap area (x=20..33, y=11..15)
    c.fill_rect(20, 11, 33, 15, sl[1])
    c.stroke_rect(20, 11, 33, 15, sl[3])
    for gx in range(22, 32, 2):
        c.hline(gx, gx, 13, kr[1])

    # --- 2. Gritty Corrugated Metal & Stickered Bar Front Wall (x=3..60, y=19..28) ---
    c.fill_rect(3, 19, 60, 28, kr[0])
    for y in range(19, 27):
        for x in range(4, 60):
            rib = (x - 4) % 3
            col = sl[1] if rib == 0 else (kr[2] if rib == 1 else sl[2])
            if y == 19:
                col = kr[0]
            c.set(x, y, col)
    # Heavy dark kickplate along bottom (y=27..28)
    c.hline(4, 59, 27, kr[1])

    # Bold Underground "1 DRINK 600" Illuminated / Printed Bar Sign on Front (x=19..44, y=20..26)
    c.fill_rect(19, 20, 44, 26, kr[0])
    c.stroke_rect(19, 20, 44, 26, pk[3])
    _draw_glyphs(c, 21, 21, "1DRINK", yl[5], spacing=1)
    # Stickers flanking the 1DRINK plaque on the corrugated steel front
    c.fill_rect(8, 21, 12, 23, gl[5])
    c.hline(9, 11, 22, kr[0])
    c.fill_rect(13, 23, 16, 25, rd[4])
    c.set(14, 24, wh[6])
    c.fill_rect(48, 21, 52, 24, yl[4])
    c.hline(49, 51, 22, kr[0])
    c.fill_rect(53, 23, 56, 25, pk[4])

    # --- 3. Bar-Top Prop 1 (Left): Glowing Glass-Door Mini Beverage Cooler (x=6..17, y=2..14) ---
    # Class B compact tabletop cooler: 3px 3/4 top cap (y=2..4) + backlit glass door (y=5..14)
    c.fill_rect(6, 2, 17, 14, kr[0])
    c.hline(7, 16, 2, kr[3])
    c.hline(7, 16, 3, sl[3])
    c.hline(7, 16, 4, kr[2])
    # Glowing icy-cyan interior stocked with cans
    c.fill_rect(7, 5, 16, 13, gl[2])
    c.vline(7, 5, 13, gl[5])
    c.hline(7, 16, 9, sl[4])  # wire shelf
    # Top shelf cans (red beer, yellow lemon sour, blue chu-hi)
    can_top = [(8, rd[4]), (10, yl[4]), (12, bl[4]), (14, tl[4])]
    for cx, ccol in can_top:
        c.vline(cx, 6, 8, ccol)
        c.set(cx, 6, wh[6])
    # Bottom shelf cans/bottles
    can_bot = [(8, gr_c := P["green"][4]), (10, pk[4]), (12, or_[4]), (14, cw[5])]
    for cx, ccol in can_bot:
        c.vline(cx, 10, 12, ccol)
        c.set(cx, 10, wh[5])
    # Diagonal glass door reflection highlight
    c.line(14, 6, 16, 8, gl[6])

    # --- 4. Bar-Top Prop 2 (Center-Left): Chrome Draft Beer Tap Tower & Pint (x=23..31, y=3..14) ---
    # Chrome cylindrical tap column (x=24..27, y=6..13)
    c.fill_rect(24, 6, 27, 13, kr[0])
    c.vline(25, 6, 12, wh[6])
    c.vline(26, 6, 12, sl[4])
    c.hline(24, 27, 5, sl[5])
    # Twin angled draft tap levers & spouts (y=3..7)
    c.vline(24, 3, 5, yl[4])   # gold pilsner handle
    c.vline(27, 3, 5, kr[2])   # stout black handle
    c.set(24, 3, yl[5])
    c.set(27, 3, rd[4])
    c.set(23, 7, sl[5])        # spout
    # Fresh poured golden draft beer in clear plastic cup beside tap (x=29..32, y=10..14)
    c.fill_rect(29, 10, 32, 14, yl[4])
    c.hline(29, 32, 10, wh[6])  # creamy white foam head
    c.vline(29, 11, 13, yl[5])

    # --- 5. Bar-Top Prop 3 (Center-Right): Plastic Cup Stacks & Black Napkin Caddy (x=36..45, y=5..15) ---
    # Two nested stacks of clear plastic cups (x=36..39 & x=40..43)
    for sx, top_y in ((36, 5), (40, 7)):
        c.fill_rect(sx, top_y, sx + 3, 14, gl[4])
        c.vline(sx + 1, top_y, 14, cw[5])
        c.vline(sx + 2, top_y, 14, gl[6])
        for rim_y in range(top_y, 14, 2):
            c.hline(sx, sx + 3, rim_y, wh[6])
    # Small black straw/napkin caddy (x=44..47, y=10..14)
    c.fill_rect(44, 11, 47, 14, kr[0])
    c.set(45, 9, pk[4])   # neon pink straw
    c.set(46, 9, gl[5])   # neon cyan straw
    c.set(45, 10, pk[4])
    c.set(46, 10, gl[5])

    # --- 6. Bar-Top Prop 4 (Right): Drink-Ticket Coin Tray & Mini Menu Stand (x=49..58, y=5..15) ---
    # Upright small acrylic menu card stand (x=54..58, y=5..11)
    c.fill_rect(54, 5, 58, 11, kr[0])
    c.fill_rect(55, 6, 57, 10, wh[5])
    c.hline(55, 57, 6, rd[4])
    c.set(55, 8, kr[1])
    c.set(57, 9, bl[3])

    # Blue metallic "DRINK TICKET" tray holding neon stubs & brass tokens (x=49..56, y=11..15)
    c.fill_rect(49, 11, 56, 15, bl[1])
    c.stroke_rect(49, 11, 56, 15, bl[3])
    c.hline(50, 52, 12, pk[4])  # pink drink ticket stub
    c.hline(50, 52, 13, yl[5])  # yellow ticket stub
    c.set(54, 12, yl[4])        # brass 1-drink token coin
    c.set(55, 13, yl[5])

    c.save("jp-j11-livehouse-bar-cnt")


# ==============================================================================
# 5. jp-j11-livehouse-poster-w (48x48, 3x3, Class A) — 인디 밴드 포스터 덕지덕지 벽
# ==============================================================================
def gen_livehouse_poster_w() -> None:
    """
    Shimokitazawa stairwell concrete wall layered densely with colorful indie
    rock gig flyers, band stickers and live schedule posters.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    ap = P["asphalt"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow beneath freestanding concrete stairwell wall block
    c.shadow_rect(3, 42, 45, 46, pv[0], pv[1])

    # --- 1. Class A Concrete Stairwell Wall Top Coping Slab (6px 3/4 Top, x=3..44, y=3..10) ---
    _draw_top_plane(c, 3, 3, 44, 10, cn[0], cn[2], cn[3], cn[4], cn[5], cn[0], grain=True)
    # Exposed steel electrical conduit pipe & junction box bolted along top ledge (y=5..7)
    c.hline(6, 39, 6, sl[4])
    c.hline(6, 39, 7, sl[1])
    c.fill_rect(19, 5, 23, 7, sl[3])
    c.set(20, 5, sl[5])

    # --- 2. Weathered Shimokitazawa Concrete Wall Face & Baseboard (x=3..44, y=11..44) ---
    c.fill_rect(3, 11, 44, 44, cn[0])
    for y in range(11, 41):
        for x in range(4, 44):
            col = cn[2] if ((x * 3 + y * 5) % 13 != 0) else cn[1]
            if x in (4, 5):
                col = cn[3]
            elif x == 43:
                col = cn[1]
            c.set(x, y, col)
    # Concrete architectural tie-rod holes & subtle horizontal form seam
    c.hline(4, 43, 25, cn[1])
    for hx in (7, 40):
        c.set(hx, 13, cn[0])
        c.set(hx, 39, cn[0])

    # Scuffed dark concrete kick-baseboard at bottom (y=41..44)
    c.fill_rect(4, 41, 43, 43, pv[1])
    c.hline(4, 43, 41, cn[3])

    # --- 3. Dense Collage of Indie Rock Gig Flyers, Monthly Schedule & Band Stickers ---
    # Poster A (Top-Left, x=5..16, y=12..25): Bold Yellow/Black Punk Rock Flyer
    c.fill_rect(5, 12, 16, 25, kr[0])
    c.fill_rect(6, 13, 15, 24, yl[4])
    c.hline(6, 15, 14, kr[0])
    c.hline(7, 14, 15, rd[3])
    # Stylized black lightning/guitar graphic inside yellow flyer
    c.line(8, 22, 13, 17, kr[0])
    c.line(9, 22, 14, 17, rd[4])
    c.fill_rect(7, 22, 10, 23, kr[0])
    c.set(5, 12, wh[5])  # masking tape corner
    c.set(16, 12, wh[5])

    # Poster B (Top-Center, x=17..29, y=12..26): Shimokitazawa Monthly "LIVE" Calendar Sheet
    c.fill_rect(17, 12, 29, 26, cn[0])
    c.fill_rect(18, 13, 28, 25, wh[6])
    c.fill_rect(18, 13, 28, 15, kr[1])
    c.hline(19, 27, 14, gl[5])  # cyan header bar
    # Tiny calendar schedule rows
    for ry in range(17, 25, 2):
        c.set(19, ry, rd[4])
        c.hline(21, 27, ry, kr[2] if (ry % 4 == 1) else bl[2])

    # Poster C (Top-Right, x=30..42, y=12..24): Electric Cyan & Navy Shoegaze / Synth Gig Poster
    c.fill_rect(30, 12, 42, 24, nv[0])
    c.fill_rect(31, 13, 41, 23, nv[2])
    c.fill_ellipse(36.0, 18.0, 3.5, 3.0, gl[4])
    c.fill_ellipse(36.0, 18.0, 2.0, 1.8, pk[4])
    c.hline(32, 40, 14, wh[6])
    c.hline(33, 39, 22, gl[6])

    # Poster D (Bottom-Left, x=6..18, y=26..39): Crimson & White Indie Rock Tour Poster (overlapping A)
    c.fill_rect(6, 26, 18, 39, kr[0])
    c.fill_rect(7, 27, 17, 38, rd[3])
    c.fill_rect(8, 28, 16, 30, wh[6])
    c.hline(9, 15, 29, kr[0])
    # Bold black silhouette circle + white star burst
    c.fill_rect(9, 32, 15, 36, kr[1])
    c.hline(10, 14, 34, yl[5])
    c.vline(12, 32, 36, yl[5])

    # Poster E (Center Overlapping Tilted Zine Flyer, x=17..27, y=25..36): Hot Pink & Cream Idol/Alt-Rock
    c.fill_rect(17, 25, 27, 36, kr[0])
    c.fill_rect(18, 26, 26, 35, pk[4])
    c.fill_rect(19, 27, 25, 31, wh[6])
    c.set(20, 28, pk[3])
    c.set(22, 29, bl[3])
    c.set(24, 28, pk[3])
    c.hline(19, 25, 33, yl[5])
    c.set(17, 25, yl[4])  # yellow tape tab

    # Poster F (Center-Right Lower, x=28..35, y=25..38): Emerald/Black Underground Club Flyer
    c.fill_rect(28, 25, 35, 38, kr[0])
    c.fill_rect(29, 26, 34, 37, kr[1])
    c.stroke_rect(29, 26, 34, 37, gr[4])
    c.hline(30, 33, 28, gr[5])
    c.fill_rect(30, 30, 33, 34, tl[4])
    c.set(31, 32, wh[6])

    # Wall-Mounted Wire Take-Free Flyer Rack Pocket on Lower-Right (x=36..42, y=27..40)
    c.fill_rect(36, 28, 42, 40, kr[0])
    # Fan of colorful takeaway handbills peeking out top of rack (y=26..32)
    c.fill_rect(37, 26, 39, 31, yl[5])
    c.fill_rect(39, 27, 41, 31, gl[5])
    c.set(38, 28, rd[4])
    # Wire mesh basket front (y=32..39)
    c.fill_rect(37, 32, 41, 39, sl[3])
    for wy in (33, 35, 37):
        c.hline(37, 41, wy, sl[5])
    c.vline(39, 32, 39, sl[2])

    # Scatter of Die-Cut Band Stickers along lower concrete margin (x=19..34, y=37..40)
    c.fill_rect(19, 37, 22, 39, wh[6])
    c.hline(20, 21, 38, rd[4])
    c.fill_rect(23, 38, 26, 40, gl[5])
    c.set(24, 39, kr[0])
    c.fill_rect(28, 39, 31, 40, or_[4])

    c.save("jp-j11-livehouse-poster-w")


# ==============================================================================
# 6. jp-j11-livehouse-door-in (48x48, 3x3, Class A) — 방음 철문과 ON AIR 램프
# ==============================================================================
def gen_livehouse_door_in() -> None:
    """
    Heavy sticker-covered dark steel soundproof livehouse entrance door topped
    with a glowing red ON AIR / LIVE box lamp. NO people.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    ap = P["asphalt"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow beneath heavy acoustic doorway bulkhead
    c.shadow_rect(3, 42, 45, 46, pv[0], pv[1])

    # --- 1. Class A Soundproof Concrete/Steel Bulkhead Wall Top (6px 3/4 Top, x=3..44, y=3..10) ---
    _draw_top_plane(c, 3, 3, 44, 10, kr[0], ap[2], ap[3], cn[2], cn[4], kr[0], grain=True)

    # --- 2. Dark Acoustic Concrete Surround Wall (x=3..44, y=11..43) ---
    c.fill_rect(3, 11, 44, 43, kr[0])
    for y in range(11, 43):
        for x in range(4, 44):
            col = ap[2] if ((x + y * 3) % 9 != 0) else ap[1]
            # Red ambient glow halo cast around the glowing LIVE lamp box
            if 10 <= x <= 37 and 11 <= y <= 18:
                col = rd[0] if (x in (10, 37) or y == 18) else rd[1]
            c.set(x, y, col)
    c.vline(4, 11, 42, ap[3])

    # --- 3. Glowing Red "LIVE / ON AIR" Studio Warning Box Lamp (x=13..34, y=8..17) ---
    # Protruding steel lamp housing with 2px 3/4 top hood (y=8..9)
    c.fill_rect(13, 8, 34, 17, kr[0])
    c.hline(14, 33, 8, sl[4])
    c.hline(14, 33, 9, sl[2])
    # Illuminated crimson-orange acrylic diffuser face with 1px glowing red margin around "LIVE" (x=14..33, y=10..16)
    c.fill_rect(14, 10, 33, 16, rd[3])
    c.fill_rect(15, 10, 32, 16, rd[4])
    c.hline(15, 32, 10, or_[4])
    # Crisp 1x readable glowing "LIVE" pixel lettering centered on lamp (y=11..15)!
    _draw_glyphs(c, 17, 11, "LIVE", wh[6], spacing=1)

    # --- 4. Heavy Recessed Soundproof Steel Entrance Door & Threshold (x=11..36, y=18..44) ---
    # Thick double-gasketed acoustic steel door frame jamb (x=11..36, y=18..43)
    c.fill_rect(11, 18, 36, 43, kr[0])
    c.stroke_rect(12, 18, 35, 42, sl[3])
    c.hline(12, 35, 18, sl[4])

    # Heavy acoustic steel door leaf (x=14..33, y=20..41)
    for y in range(20, 42):
        for x in range(14, 34):
            col = kr[2] if (x < 26) else kr[1]
            if x == 14:
                col = sl[2]
            c.set(x, y, col)

    # Hydraulic Door Closer Arm at top-left of door (x=15..23, y=20..21)
    c.fill_rect(15, 20, 19, 21, sl[4])
    c.hline(20, 23, 20, sl[3])

    # Heavy Stainless Hinge Knuckles along left jamb (x=13, y=22, 30, 38)
    for hy in (22, 30, 38):
        c.vline(13, hy, hy + 2, sl[5])

    # Narrow Acoustic Wire-Glass Vision Window (x=20..26, y=22..28) showing dim neon stage inside
    c.fill_rect(20, 22, 26, 28, kr[0])
    c.stroke_rect(20, 22, 26, 28, sl[3])
    c.fill_rect(21, 23, 25, 27, nv[1])
    c.set(22, 25, pk[4])   # stage magenta spot inside
    c.set(24, 25, gl[5])   # stage cyan spot inside
    c.line(21, 23, 24, 26, gl[4])  # glass reflection

    # Heavy Industrial Acoustic Compression Lever Handle (x=28..32, y=30..33)
    c.fill_rect(30, 29, 32, 33, sl[3])
    c.hline(28, 32, 31, wh[6])
    c.set(31, 32, kr[0])  # keyhole

    # Band Stickers & Safety Decals Plastered on Heavy Steel Door Leaf
    c.fill_rect(15, 23, 18, 25, yl[4])   # yellow acoustic caution badge
    c.set(16, 24, kr[0])
    c.fill_rect(16, 29, 20, 31, rd[4])   # red punk sticker
    c.hline(17, 19, 30, wh[6])
    c.fill_rect(21, 31, 25, 33, gl[5])   # cyan band sticker
    c.hline(22, 24, 32, kr[0])
    c.fill_rect(15, 34, 19, 36, wh[6])   # white decal
    c.set(17, 35, rd[3])
    c.fill_rect(22, 35, 26, 37, pk[4])   # pink sticker
    c.fill_rect(28, 36, 31, 38, yl[5])   # yellow tour sticker
    # Brushed Stainless Kickplate at bottom of door (x=14..33, y=39..41)
    c.fill_rect(14, 39, 33, 41, sl[2])
    c.hline(14, 33, 39, sl[4])

    # Raised Stainless Steel Acoustic Door Threshold Step (x=10..37, y=42..45)
    c.fill_rect(10, 42, 37, 45, kr[0])
    c.hline(11, 36, 42, sl[5])
    c.hline(11, 36, 43, sl[3])
    c.hline(11, 36, 44, yellow_stripe := yl[4])
    for sx in range(12, 36, 3):
        c.set(sx, 44, kr[1])  # hazard stripe on raised threshold!

    # Left Wall Pillar: "TODAY'S LIVE" Chalk/Menu Board & Entry Buzzer (x=5..9, y=20..35)
    c.fill_rect(5, 20, 9, 31, kr[0])
    c.fill_rect(6, 21, 8, 30, kr[1])
    c.hline(6, 8, 22, yl[4])
    c.hline(6, 8, 25, wh[5])
    c.hline(6, 8, 27, gl[5])
    c.hline(6, 8, 29, pk[4])
    # Right Wall Pillar: Metal Ticket/Intercom Box (x=38..41, y=27..32)
    c.fill_rect(38, 27, 41, 32, kr[0])
    c.fill_rect(39, 28, 40, 31, sl[4])
    c.set(39, 29, rd[4])

    c.save("jp-j11-livehouse-door-in")


# ==============================================================================
# 7. jp-j11-dj-turntable-booth (64x32, 4x2, Class B) — 클럽 네온 DJ 턴테이블 부스
# ==============================================================================
def gen_dj_turntable_booth() -> None:
    """
    Unmanned Shibuya nightclub glowing neon-trimmed DJ booth equipped with dual
    vinyl turntables, mixer, laptop stand and monitor speakers. NO people.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow with subtle neon floor bounce
    c.shadow_rect(3, 27, 60, 30, pv[0], nv[0])

    # --- 1. DJ Booth Top Deck (Class B: Deep 9px 3/4 Matte Black/Steel Top, x=4..59, y=9..17) ---
    _draw_top_plane(c, 4, 9, 59, 17, kr[0], kr[1], kr[2], ap[3], gl[5], kr[0])
    # Electric cyan LED neon tube running full width under front bullnose (y=17)
    c.hline(5, 58, 17, gl[6])

    # --- 2. Nightclub Neon-Trimmed DJ Booth Front Fascia (x=4..59, y=18..28) ---
    c.fill_rect(4, 18, 59, 28, kr[0])
    c.fill_rect(5, 18, 58, 27, kr[1])
    # Brushed steel vertical structural pilasters
    for px in (5, 22, 41, 58):
        c.vline(px, 18, 27, sl[3])

    # Left & Right Recessed Neon Acrylic Equalizer Panels (x=7..20 & x=43..56, y=19..26)
    for bx1, bx2 in ((7, 20), (43, 56)):
        c.fill_rect(bx1, 19, bx2, 26, nv[0])
        c.stroke_rect(bx1, 19, bx2, 26, gl[4])
        # Animated-look neon spectrum bars inside panel
        heights = [3, 5, 4, 2, 5, 3]
        for idx, h_bar in enumerate(heights):
            bx = bx1 + 2 + idx * 2
            for dy in range(h_bar):
                by = 25 - dy
                bcol = gl[5] if dy < 2 else (pk[4] if dy < 4 else wh[6])
                c.set(bx, by, bcol)

    # Center Illuminated "DJ" Geometric Emblem Panel (x=24..39, y=19..26)
    c.fill_rect(24, 19, 39, 26, nv[0])
    c.stroke_rect(24, 19, 39, 26, pk[4])
    _draw_glyphs(c, 28, 20, "DJ", wh[6], shadow=pk[3], spacing=2)

    # --- 3. Dual Direct-Drive Vinyl Turntables on Deck (x=13..25 & x=38..50, y=9..15) ---
    for tx1 in (13, 38):
        tx2 = tx1 + 12
        # Brushed silver/dark-steel Technics-style turntable plinth
        c.fill_rect(tx1, 10, tx2, 15, kr[0])
        c.fill_rect(tx1 + 1, 10, tx2 - 1, 14, sl[3])
        c.hline(tx1 + 1, tx2 - 1, 10, sl[5])
        # Foreshortened 3/4 black 12-inch vinyl record platter
        cx_pl = tx1 + 5.5
        c.fill_ellipse(cx_pl, 12.2, 4.2, 2.2, kr[0])
        c.fill_ellipse(cx_pl, 12.2, 3.3, 1.6, kr[1])
        # Vinyl groove sheen + bright colored center record label!
        c.set(int(cx_pl - 2), 12, sl[3])
        c.set(int(cx_pl + 2), 12, sl[3])
        lbl_col = pk[4] if tx1 == 13 else gl[5]
        c.fill_rect(int(cx_pl), 12, int(cx_pl + 1), 12, lbl_col)
        c.set(int(cx_pl), 12, wh[6])  # silver spindle pin
        # S-shaped chrome tonearm & pitch slider on right side of deck
        c.vline(tx2 - 2, 11, 13, wh[5])
        c.set(tx2 - 3, 13, sl[5])
        c.set(tx1 + 1, 14, rd[4])     # red strobe target lamp

    # --- 4. Center 4-Channel Club DJ Mixer (x=27..36, y=10..15) ---
    c.fill_rect(27, 10, 36, 15, kr[0])
    c.fill_rect(28, 10, 35, 14, kr[2])
    # Dual glowing VU meters in center + EQ pots + horizontal crossfader
    c.vline(31, 10, 12, gr[4])
    c.vline(32, 10, 12, gr[4])
    c.set(31, 10, yl[4])
    c.set(32, 10, pk[4])
    for kx in (29, 34):
        c.set(kx, 11, gl[5])
        c.set(kx, 12, sl[5])
    c.hline(29, 34, 14, kr[0])  # crossfader slot
    c.set(31, 14, wh[6])        # crossfader cap

    # --- 5. Elevated Slim DJ Laptop on Stand Behind Mixer (Class B slim 1px bezel, x=26..37, y=2..9) ---
    # Stand legs rising from booth back
    c.vline(29, 8, 9, sl[4])
    c.vline(34, 8, 9, sl[4])
    # Slim laptop screen (x=26..37, y=2..7 — NO thick 5px CRT forehead!)
    c.fill_rect(26, 2, 37, 8, kr[0])
    c.hline(27, 36, 2, sl[4])  # 1px slim top aluminum lid rim
    c.fill_rect(27, 3, 36, 7, nv[1])
    # Dual glowing Serato/Rekordbox audio waveforms (top cyan, bottom magenta)
    c.hline(28, 35, 4, gl[5])
    c.set(30, 4, wh[6])
    c.set(33, 4, gl[6])
    c.hline(28, 35, 6, pk[4])
    c.set(31, 6, yl[5])

    # --- 6. Left & Right Booth Studio Monitor Speakers on Stands (x=5..11 & x=52..58, y=4..14) ---
    for sx in (5, 52):
        # Compact Class B monitor box: 2px 3/4 top cap (y=4..5) + front baffle (y=6..12) + stand (y=13..14)
        c.fill_rect(sx, 4, sx + 6, 12, kr[0])
        c.hline(sx + 1, sx + 5, 4, kr[3])
        c.hline(sx + 1, sx + 5, 5, sl[3])
        c.fill_rect(sx + 1, 6, sx + 5, 11, kr[1])
        # Iconic yellow Kevlar woofer cone (KRK-style) + dome tweeter!
        c.set(sx + 3, 7, sl[5])
        c.fill_rect(sx + 2, 8, sx + 4, 10, yl[4])
        c.set(sx + 3, 9, kr[0])  # dust cap
        # Short isolation stand
        c.fill_rect(sx + 2, 12, sx + 4, 14, sl[2])

    c.save("jp-j11-dj-turntable-booth")


# ==============================================================================
# 8. jp-j11-stage-monitor-row (48x32, 3x2, Class B) — 무대 앞 플로어 모니터 스피커 3열
# ==============================================================================
def gen_stage_monitor_row() -> None:
    """
    Three angled black wedge stage-monitor loudspeakers aligned along a livehouse
    stage lip with taped XLR mic cables.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Snaking XLR microphone/signal cables daisy-chaining the three wedges (y=24..28)
    c.hline(9, 39, 26, kr[1])
    c.hline(14, 19, 25, kr[2])
    c.hline(29, 34, 27, kr[2])
    # Bright yellow gaffer-tape strips taping the XLR cable flat to the stage floor!
    for gx in (15, 16, 31, 32):
        c.vline(gx, 25, 27, yl[4])

    # Small taped white paper band SETLIST sheet on the floor between monitor 1 & 2 (x=13..17, y=18..23)
    c.fill_rect(13, 18, 17, 23, kr[0])
    c.fill_rect(14, 19, 16, 22, wh[6])
    c.hline(14, 15, 20, kr[2])
    c.hline(14, 16, 21, kr[2])
    c.set(13, 18, yl[4])  # yellow tape corner
    c.set(17, 18, yl[4])

    # Draw Three Angled Wedge Stage Monitors (x=2..14, x=18..30, x=34..46)
    wedge_xs = [2, 18, 34]
    for wx in wedge_xs:
        wx2 = wx + 12
        # Contact shadow behind & beneath each wedge monitor
        c.shadow_rect(wx, 21, wx2 + 1, 25, pv[0], pv[1])

        # 1. Flat Rear/Top Horizontal Edge Cap of Wedge (3px 3/4 top plane, y=7..9)
        c.fill_rect(wx, 7, wx2, 23, kr[0])
        c.hline(wx + 1, wx2 - 1, 7, kr[3])
        c.hline(wx + 1, wx2 - 1, 8, ap[3])
        c.hline(wx + 1, wx2 - 1, 9, sl[3])  # ridge highlight between top cap & sloped grille
        # Steel protective corner bumpers on top ridge
        c.set(wx + 1, 7, sl[4])
        c.set(wx2 - 1, 7, sl[4])

        # 2. Upward-Tilted Perforated Metal Speaker Grille Plane (y=10..19)
        c.vline(wx + 1, 10, 19, kr[2])   # left wooden cheek rail
        c.vline(wx2 - 1, 10, 19, kr[1])  # right wooden cheek rail
        for y in range(10, 20):
            for x in range(wx + 2, wx2 - 1):
                mesh = ap[1] if ((x + y) % 2 == 0) else kr[1]
                # Dual coaxial woofer + horn silhouette visible under steel mesh
                dx = x - (wx + 5)
                dy = y - 14
                if dx * dx + dy * dy <= 7:
                    mesh = ap[2] if ((x + y) % 2 == 0) else kr[2]
                if dx == 0 and dy == 0:
                    mesh = sl[3]  # subtle center silver dust-cap glint
                elif x in (wx + 9, wx + 10) and y in (13, 14, 15):
                    mesh = ap[2]  # HF horn flare on right
                c.set(x, y, mesh)

        # Crisp front bevel lip at bottom of sloped grille (y=20)
        c.hline(wx + 1, wx2 - 1, 20, sl[2])
        # Tiny white oval speaker brand badge centered near lower grille edge
        c.hline(wx + 5, wx + 7, 18, wh[5])

        # 3. Short Vertical Front Kick-Base of Wedge (y=21..23)
        c.fill_rect(wx + 1, 21, wx2 - 1, 22, kr[1])
        c.set(wx + 1, 22, sl[3])
        c.set(wx2 - 1, 22, sl[3])
        # Active monitor green power LED & silver XLR plug boot on lower front panel
        c.set(wx + 3, 22, gr[4])
        c.set(wx + 9, 22, sl[5])
        c.vline(wx + 9, 23, 25, kr[1])
        c.set(wx + 9, 24, or_[4])  # orange cable colour-coding ring

    c.save("jp-j11-stage-monitor-row")


# ==============================================================================
# 9. jp-j11-backstage-gear-cs (48x32, 3x2, Class B) — 투어 하드케이스와 케이블 릴
# ==============================================================================
def gen_backstage_gear_cs() -> None:
    """
    Sticker-plastered aluminum-edged band flight equipment cases stacked beside
    a heavy orange/black stage power cable reel.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    pv = P["pavement"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow under flight case casters & cable reel stand
    c.shadow_rect(2, 26, 46, 30, pv[0], pv[1])

    # --- 1. Stacked ATA Band Flight Cases on Left (x=3..29, y=4..28) ---
    # Four heavy blue polyurethane swivel caster wheels under bottom trunk (y=25..28)
    for wx in (5, 10, 22, 26):
        c.fill_rect(wx, 25, wx + 2, 26, sl[4])
        c.fill_rect(wx, 27, wx + 2, 28, bl[3])
        c.set(wx + 1, 27, bl[4])

    # A. Lower Large ATA Road Trunk (x=3..29, y=15..25)
    c.fill_rect(3, 15, 29, 25, kr[0])
    # Dark navy laminated hex-ply panels
    c.fill_rect(4, 16, 28, 24, nv[0])
    for y in range(17, 24):
        for x in range(5, 28):
            c.set(x, y, nv[1] if ((x + y) % 5 != 0) else kr[1])
    # Extruded brushed aluminum edge binding & shiny chrome ball corners!
    c.stroke_rect(4, 16, 28, 24, sl[4])
    c.hline(4, 28, 19, sl[5])  # lid split aluminum extrusion
    for cx, cy in ((4, 16), (28, 16), (4, 24), (28, 24)):
        c.set(cx, cy, wh[6])
    # Twin recessed chrome butterfly twist-latches (x=9..11 & x=21..23, y=18..20)
    for lx in (9, 21):
        c.fill_rect(lx, 18, lx + 2, 20, kr[0])
        c.set(lx + 1, 19, wh[6])
        c.set(lx + 1, 18, sl[5])
    # Center recessed spring handle + tour stickers ("FRAGILE" red & yellow airline tag)
    c.fill_rect(14, 21, 18, 22, sl[4])
    c.fill_rect(6, 21, 8, 22, rd[4])
    c.set(7, 21, wh[6])
    c.fill_rect(24, 21, 26, 22, yl[4])

    # B. Upper Stacked Smaller Flight Case (x=5..27, y=4..15) — Deep 6px 3/4 Top Plane!
    _draw_top_plane(c, 5, 4, 27, 10, kr[0], kr[1], nv[1], nv[2], sl[5], kr[0])
    # Aluminum perimeter extrusions & gleaming chrome ball corners on 3/4 top face
    c.stroke_rect(6, 5, 26, 9, sl[4])
    for cx, cy in ((6, 5), (26, 5), (6, 9), (26, 9)):
        c.set(cx, cy, wh[6])
    # Stenciled white "CH1" & yellow gaffer tape strip on top lid (y=6..7)
    c.hline(9, 14, 7, yl[4])
    c.hline(17, 22, 6, cw[5])
    c.set(18, 7, cw[4])
    c.set(21, 7, cw[4])

    # Upper flight case front face (x=5..27, y=11..15)
    c.fill_rect(5, 11, 27, 15, kr[0])
    c.fill_rect(6, 11, 26, 14, kr[2])
    c.vline(6, 11, 14, sl[5])
    c.vline(26, 11, 14, sl[4])
    c.hline(6, 26, 14, sl[3])
    # Twin butterfly latches & neon tour stickers on upper case front
    for lx in (10, 21):
        c.fill_rect(lx, 11, lx + 1, 13, sl[5])
        c.set(lx, 12, wh[6])
    c.fill_rect(14, 12, 16, 13, pk[4])
    c.fill_rect(17, 12, 19, 13, gl[5])

    # --- 2. Heavy Orange/Black Stage Power Cable Reel on Right (x=31..45, y=8..28) ---
    # Tubular Steel A-Frame Base Legs & Top Ergonomic Carry Handle
    c.hline(35, 41, 8, kr[0])
    c.hline(36, 40, 8, yl[4])    # high-vis yellow rubber carry grip
    c.vline(35, 9, 11, sl[4])
    c.vline(41, 9, 11, sl[3])
    # Bottom A-frame feet (y=26..28)
    c.fill_rect(32, 26, 34, 28, kr[0])
    c.set(33, 27, sl[3])
    c.fill_rect(42, 26, 44, 28, kr[0])
    c.set(43, 27, sl[3])
    c.hline(33, 43, 27, sl[2])

    # Circular Black Cable Drum Flange & Thick Wound High-Vis Orange Power Cable (cx=38, cy=18)
    c.fill_ellipse(38.0, 18.0, 6.2, 7.2, kr[0])
    c.fill_ellipse(38.0, 18.0, 5.3, 6.2, kr[2])
    # Thick concentric coils of bright orange heavy-gauge stage cable wound on drum!
    c.fill_ellipse(38.0, 18.0, 4.4, 5.2, or_[3])
    for cy in range(14, 23):
        for cx in range(34, 43):
            dx = (cx - 38.0) / 4.4
            dy = (cy - 18.0) / 5.2
            if dx * dx + dy * dy <= 1.0:
                strand = or_[4] if (cy % 2 == 0) else or_[2]
                if cx < 38 and cy < 18 and (cy % 2 == 0):
                    strand = or_[5]
                c.set(cx, cy, strand)

    # Central Drum Hub Plate with Built-in Yellow/Black Industrial Power Sockets & Crank Knob
    c.fill_ellipse(38.0, 18.0, 2.4, 2.6, kr[0])
    c.fill_rect(37, 17, 39, 19, kr[2])
    c.set(37, 17, yl[4])   # covered industrial socket 1
    c.set(39, 17, yl[4])   # covered industrial socket 2
    c.set(37, 19, rd[4])   # thermal breaker reset button
    # Winding crank knob on right rim (x=42..44, y=18..19)
    c.fill_rect(42, 18, 44, 19, kr[0])
    c.set(43, 18, sl[5])

    # Loose Orange Cable Tail & Heavy Yellow CEE Stage Plug resting on floor (x=29..34, y=26..29)
    c.hline(30, 34, 28, or_[4])
    c.set(34, 27, or_[3])
    c.fill_rect(29, 27, 30, 28, yl[4])
    c.set(28, 28, sl[5])

    c.save("jp-j11-backstage-gear-cs")


# ==============================================================================
# 10. jp-j11-disco-floor-light (48x32, 3x2, Class C) — 클럽 LED 발광 댄스플로어 타일
# ==============================================================================
def gen_disco_floor_light() -> None:
    """
    Walkable ground decal of glowing cyan, magenta and amber geometric
    illuminated nightclub dance-floor light tiles.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    ap = P["asphalt"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    or_ = P["orange"]
    yl = P["yellow"]

    # Flush Walkable Perimeter Aluminum Floor Trim (x=1..46, y=1..30, rounded corners, ZERO tall wall)
    for y in range(1, 31):
        for x in range(1, 47):
            if (x in (1, 46)) and (y in (1, 30)):
                continue
            if x in (1, 46) or y in (1, 30):
                c.set(x, y, kr[1])
            elif x in (2, 45) or y in (2, 29):
                col = sl[3] if (x == 2 or y == 2) else sl[1]
                c.set(x, y, col)
            else:
                # Recessed dark mullion grid between glowing acrylic squares
                c.set(x, y, kr[1])

    # Tiny flush floor mounting rivets on outer steel trim
    for rx in (4, 16, 31, 43):
        c.set(rx, 2, sl[4])
        c.set(rx, 29, sl[2])

    # 6x4 Grid of Illuminated Acrylic Nightclub Dance-Floor Tiles inside (x=3..44, y=3..28)
    # 6 columns: width 6px each + 1px dark mullion = 6*6 + 5 = 41px (x=3..43, plus 1px inner margin at x=44 -> let's center cleanly!)
    # Let's make 6 columns of 6px tiles with 1px mullions:
    # x starts: 4, 11, 18, 25, 32, 39 (ends at 44; x=3 and x=45 are inner bezel/mullion -> perfectly symmetric: 3 + (6*6 + 5) + 4 = 48!)
    # 4 rows of 5px tiles with 1px mullions:
    # y starts: 4, 10, 16, 22 (ends at 26 -> let's use 4 rows of 6px tiles at y=3, 10, 16, 23? Wait:
    # 4 rows * 5px + 3 * 1px = 23px (y=4..26, leaving y=3 & y=27..28 asymmetric).
    # Wait: if y outer trim is y=1..30 (30px tall), inner area is y=3..28 (26px tall)!
    # With 4 rows of 5px tiles + 2px mullions or 6,5,5,6:
    # Even better: outer trim y=2..29 (28px tall), inner area y=4..27 (24px tall):
    # 4 rows of 5px tiles + 1px mullions around every tile:
    # y=3 mullion, y=4..8 row0 (5px), y=9 mullion, y=10..14 row1 (5px), y=15 mullion, y=16..20 row2 (5px), y=21 mullion, y=22..26 row3 (5px), y=27 mullion, y=28 bezel, y=29 outer rim!
    # Check symmetry: top: y=2 outer, y=3 mullion, y=4..26 tiles, y=27 mullion, y=28 inner bevel, y=29 outer! Let's make top & bottom 100% symmetric:
    c.img = Image.new("RGBA", (48, 32), TRANSPARENT)
    c._px = c.img.load()

    # Exact symmetric geometry:
    # X (width 48): x=1 outer rim, x=2 steel trim, x=3 mullion,
    #   6 cols of 6px tiles at x = 4..9, 11..16, 18..23, 25..30, 32..37, 39..44,
    #   x=44 is col 5 end -> wait: 4+6-1=9, 11..16, 18..23, 25..30, 32..37, 39..44!
    #   Then x=45 mullion? Wait: left has x=1(rim), x=2(trim), x=3(mullion), x=4(tile start).
    #   Right has x=44(tile end), x=45(trim), x=46(rim) -> 47 is transparent (1px margin left x=0, 1px margin right x=47? No: x=0 transparent, x=47 transparent! Wait: left has x=0 empty, x=1 rim, x=2 trim, x=3 mullion; right has x=44 tile, x=45 mullion, x=46 trim, x=47 rim -> let's use x=1..46 symmetric by making x=2 trim, x=45 trim and putting mullions between tiles only!).
    #   Check: x=1 outer rim, x=2 steel trim, x=3..8 col0 (6px), x=9 mullion, x=10..15 col1 (6px), x=16 mullion, x=17..22 col2 (6px), x=23..24 center 2px mullion, x=25..30 col3 (6px), x=31 mullion, x=32..37 col4 (6px), x=38 mullion, x=39..44 col5 (6px), x=45 steel trim, x=46 outer rim!
    #   Check total X: left empty x=0 (1px), right empty x=47 (1px) — 100% mirror-symmetric!
    # Y (height 32): y=1 outer rim, y=2 steel trim,
    #   y=3..8 row0 (6px), y=9 mullion, y=10..15 row1 (6px), y=16 mullion, y=17..22 row2 (6px), y=23 mullion, y=24..29 row3 (6px)? Wait: 24..29 is 6px, then y=30 steel trim, y=31 outer rim -> y=0 empty, y=31 used.
    #   If rows are 6, 5, 5, 6 or all 5px with y=2 outer rim, y=3 steel trim, y=4..8 row0 (5px), y=9 mullion, y=10..14 row1 (5px), y=15..16 center 2px mullion, y=17..21 row2 (5px), y=22 mullion, y=23..27 row3 (5px), y=28 steel trim, y=29 outer rim!
    #   Check total Y: top empty y=0..1 (2px), bottom empty y=30..31 (2px) — 100% mirror-symmetric!

    for y in range(2, 30):
        for x in range(1, 47):
            if (x in (1, 46)) and (y in (2, 29)):
                continue
            if x in (1, 46) or y in (2, 29):
                c.set(x, y, kr[1])
            elif x in (2, 45) or y in (3, 28):
                col = sl[3] if (x == 2 or y == 3) else sl[1]
                c.set(x, y, col)
            else:
                c.set(x, y, ap[0])

    # Flush corner & mid trim screws
    for rx in (5, 19, 28, 42):
        c.set(rx, 3, sl[4])
        c.set(rx, 28, sl[2])

    col_ranges = [(3, 8), (10, 15), (17, 22), (25, 30), (32, 37), (39, 44)]
    row_ranges = [(4, 8), (10, 14), (17, 21), (23, 27)]

    # Palette presets for illuminated LED acrylic tiles (outer bezel -> mid glow -> bright core)
    # Kept rich & luminous yet controlled in contrast so RPG characters stand out clearly on top!
    CYAN = (tl[1], tl[3], gl[4], gl[5])
    MAGENTA = (pk[1], pk[2], pk[3], pk[4])
    AMBER = (or_[1], or_[3], yl[3], yl[4])
    INDIGO = (nv[0], nv[1], nv[2], bl[2])

    # Geometric Shibuya Nightclub Diamond/Pulse Light Pattern (6x4)
    pattern = [
        [INDIGO, CYAN, MAGENTA, MAGENTA, CYAN, INDIGO],
        [CYAN, AMBER, CYAN, CYAN, AMBER, CYAN],
        [CYAN, AMBER, CYAN, CYAN, AMBER, CYAN],
        [INDIGO, CYAN, MAGENTA, MAGENTA, CYAN, INDIGO],
    ]

    for r_idx, (ty1, ty2) in enumerate(row_ranges):
        for c_idx, (tx1, tx2) in enumerate(col_ranges):
            rim_c, outer_c, mid_c, core_c = pattern[r_idx][c_idx]
            for y in range(ty1, ty2 + 1):
                for x in range(tx1, tx2 + 1):
                    on_edge = x in (tx1, tx2) or y in (ty1, ty2)
                    in_core = (tx1 + 2 <= x <= tx2 - 2) and (ty1 + 1 <= y <= ty2 - 1)
                    if on_edge:
                        col = rim_c if (x == tx2 or y == ty2) else outer_c
                    elif in_core:
                        col = core_c
                    else:
                        col = mid_c
                    c.set(x, y, col)
            # Subtle acrylic specular glint pixel at top-left interior of lit tiles
            if pattern[r_idx][c_idx] is not INDIGO:
                c.set(tx1 + 1, ty1 + 1, core_c)

    c.save("jp-j11-disco-floor-light")


ITEMS = [
    ("jp-j11-livehouse-stage-r", 4, 3, "A"),
    ("jp-j11-marshall-amp-wall", 3, 3, "A"),
    ("jp-j11-livehouse-pa-booth", 3, 2, "B"),
    ("jp-j11-livehouse-bar-cnt", 4, 2, "B"),
    ("jp-j11-livehouse-poster-w", 3, 3, "A"),
    ("jp-j11-livehouse-door-in", 3, 3, "A"),
    ("jp-j11-dj-turntable-booth", 4, 2, "B"),
    ("jp-j11-stage-monitor-row", 3, 2, "B"),
    ("jp-j11-backstage-gear-cs", 3, 2, "B"),
    ("jp-j11-disco-floor-light", 3, 2, "C"),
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
        "J11 Shimokitazawa & Shibuya Livehouse, Indie Band & DJ Club - Batch j11_b03 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j11-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_livehouse_stage_r()
    gen_marshall_amp_wall()
    gen_livehouse_pa_booth()
    gen_livehouse_bar_cnt()
    gen_livehouse_poster_w()
    gen_livehouse_door_in()
    gen_dj_turntable_booth()
    gen_stage_monitor_row()
    gen_backstage_gear_cs()
    gen_disco_floor_light()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
