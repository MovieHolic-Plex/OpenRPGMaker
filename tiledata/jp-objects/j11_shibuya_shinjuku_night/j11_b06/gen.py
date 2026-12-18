#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Japanese Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b06
(파칭코·볼링장·배팅센터·도심 레저 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned pachinko/pachislot rows, prize counter, batting cage & mahjong table!)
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


# ==============================================================================
# 1. jp-j11-pachinko-row-3 (64x48, 4x3, Class A) — 파칭코 네온 발광 머신 3열
# ==============================================================================
def gen_pachinko_row_3() -> None:
    """
    Row of three dazzling neon-lit Japanese pachinko parlor machines with
    colorful glass playfields, chrome ball trays and stools. NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadow beneath island base & 3 stools
    c.shadow_rect(3, 39, 60, 46, pv[0], pv[1])

    # --- 1. Class A 7px Deep 3/4 Parlor Island Canopy Top (x=4..59, y=3..9) ---
    _draw_top_plane(c, 4, 3, 59, 9, kr[0], kr[1], nv[1], nv[2], sl[5], kr[0])
    # Neon magenta/cyan accent strip along top front cornice (y=8)
    for x in range(5, 59):
        c.set(x, 8, pk[4] if (x // 6) % 2 == 0 else tl[4])

    # Three Overhead Digital Data-Counter Call Lamps mounted on Island Top (y=1..6)
    cab_xs = [6, 24, 42]  # Each machine bay is 16px wide: 6..21, 24..39, 42..57
    lamp_accents = [(rd[4], yl[5]), (tl[4], wh[6]), (pk[4], yl[5])]
    for idx, bx in enumerate(cab_xs):
        lc1, lc2 = lamp_accents[idx]
        # Mini 3/4 call-lamp tower (bx+4..bx+11, y=2..6)
        c.fill_rect(bx + 4, 2, bx + 11, 6, kr[0])
        c.hline(bx + 5, bx + 10, 2, lc2)
        c.hline(bx + 5, bx + 10, 3, lc1)
        # Digital hit-count bar graph inside data counter
        c.fill_rect(bx + 5, 4, bx + 10, 5, kr[1])
        c.set(bx + 6, 4, yl[4])
        c.set(bx + 7, 4, rd[4])
        c.set(bx + 9, 4, tl[5])

    # --- 2. Vertical Island Frame & Neon Dividers (x=4..59, y=10..41) ---
    c.fill_rect(4, 10, 59, 41, kr[0])
    # Illuminated vertical divider pillars between the 3 machines (x=4..5, 22..23, 40..41, 58..59)
    for dx in (4, 22, 40, 58):
        c.vline(dx, 10, 34, kr[0])
        c.vline(dx + 1 if dx < 58 else dx, 10, 34, sl[4])
    for dx in (22, 40):
        for y in range(11, 32):
            c.set(dx, y, pk[4] if (y % 4 < 2) else tl[5])
            c.set(dx + 1, y, wh[6] if (y % 4 == 0) else pk[3])

    # --- 3. Three Dazzling Neon Pachinko Cabinets (y=10..33) ---
    themes = [
        # Machine 1: Blazing Crimson/Gold Fever Frame
        {"frame": rd[3], "frame_hi": or_[4], "bg": nv[0], "lcd1": or_[4], "lcd2": yl[5], "ring": yl[4]},
        # Machine 2: Electric Ocean Cyan/Blue Frame
        {"frame": bl[3], "frame_hi": tl[5], "bg": gl[0], "lcd1": tl[4], "lcd2": wh[6], "ring": tl[4]},
        # Machine 3: Neon Cyber-Magenta/Gold Frame
        {"frame": pk[3], "frame_hi": pk[5], "bg": nv[0], "lcd1": pk[4], "lcd2": yl[5], "ring": pk[4]},
    ]
    for idx, bx in enumerate(cab_xs):
        th = themes[idx]
        # Outer cabinet molded neon bezel (bx..bx+15, y=10..28)
        c.fill_rect(bx, 10, bx + 15, 28, kr[1])
        c.hline(bx + 1, bx + 14, 10, th["frame_hi"])
        c.vline(bx, 10, 27, th["frame_hi"])
        c.vline(bx + 15, 10, 27, th["frame"])

        # Circular/Octagonal Glass Pachinko Playfield (cx = bx + 7.5, cy = 19.0, r = 6.8)
        pcx, pcy = bx + 7.5, 19.0
        for y in range(12, 27):
            for x in range(bx + 1, bx + 15):
                dist = math.hypot((x - pcx) / 6.6, (y - pcy) / 6.8)
                if dist <= 1.04:
                    if dist >= 0.84:
                        # Chrome & brass circular ball launch rail
                        c.set(x, y, sl[6] if (x + y < bx + 25) else th["ring"])
                    else:
                        # Deep backlit playfield board with golden brass pin nails!
                        c.set(x, y, th["bg"])
                        if (x + y * 3) % 4 == 0 and y < 25:
                            c.set(x, y, yl[4])

        # Center Glowing Animated LCD Jackpot Screen inside Playfield (bx+4..bx+11, y=15..20)
        c.stroke_rect(bx + 4, 15, bx + 11, 20, th["ring"])
        c.fill_rect(bx + 5, 16, bx + 10, 19, nv[1])
        # Bold glowing jackpot '7' / starburst motif on LCD
        c.hline(bx + 6, bx + 9, 16, th["lcd2"])
        c.set(bx + 9, 17, th["lcd2"])
        c.set(bx + 8, 18, th["lcd1"])
        c.set(bx + 7, 19, th["lcd2"])
        c.set(bx + 5, 18, wh[6])

        # Bottom Tulip Attacker Pocket & Chucker under LCD (bx+6..bx+9, y=22..24)
        c.fill_rect(bx + 6, 22, bx + 9, 24, rd[4])
        c.hline(bx + 7, bx + 8, 22, yl[5])
        c.set(bx + 7, 24, sl[5])

        # Diagonal Tempered-Glass Specular Reflection Streak across Playfield
        c.line(bx + 3, 16, bx + 6, 13, wh[6])
        c.set(bx + 11, 22, gl[5])

    # --- 4. Protruding 3/4 Chrome Ball Trays (Uka-zara / Shita-zara) & Rotary Handles (y=28..35) ---
    # Continuous 3/4 parlor counter shelf ledge (x=4..59, y=28..31)
    _draw_top_plane(c, 4, 28, 59, 31, kr[0], sl[2], sl[4], sl[5], wh[6], kr[1])
    for idx, bx in enumerate(cab_xs):
        # Upper Chrome Ball Tray brimming with gleaming silver steel pachinko balls!
        c.fill_rect(bx + 1, 29, bx + 11, 31, kr[0])
        for tx in range(bx + 2, bx + 11):
            c.set(tx, 29, wh[6] if tx % 2 == 0 else sl[5])
            c.set(tx, 30, cw[4] if tx % 2 == 1 else sl[4])
        # Lower Overflow Tray (bx+2..bx+9, y=32..34) + Round Rotary Shooting Handle on right (bx+12..bx+14, y=32..34)
        c.fill_rect(bx + 2, 32, bx + 9, 34, sl[2])
        c.hline(bx + 3, bx + 8, 32, cw[5])
        # Iconic round silver/black wrist-turn pachinko shooting knob
        c.fill_rect(bx + 12, 32, bx + 14, 34, kr[0])
        c.set(bx + 13, 32, sl[5])
        c.set(bx + 13, 33, rd[4])

    # Woodgrain / Dark Laminate Lower Island Kickboard Wall (x=5..58, y=35..41)
    for y in range(35, 41):
        for x in range(5, 59):
            c.set(x, y, dw[3] if (y < 38) else dw[1])
    c.hline(5, 58, 35, wd[4])
    c.hline(4, 59, 41, kr[0])

    # --- 5. Three Unmanned Round Crimson-Vinyl Parlor Stools in 3/4 View (y=34..45) ---
    # Each stool has an authentic 5px 3/4 elliptical seat top + chrome pedestal + round floor disc!
    stool_cxs = [13.5, 31.5, 49.5]
    for scx in stool_cxs:
        ix = int(scx)
        # Chrome pedestal shaft & floor disc base (y=39..45)
        c.fill_ellipse(scx, 44.0, 4.2, 1.6, kr[0])
        c.hline(ix - 3, ix + 3, 44, sl[4])
        c.set(ix - 2, 44, cw[5])
        c.vline(ix - 1, 39, 43, sl[5])
        c.vline(ix, 39, 43, sl[3])
        c.vline(ix + 1, 39, 43, kr[0])

        # 5px Deep 3/4 Padded Round Crimson Vinyl Seat Cushion (y=34..39)
        c.fill_ellipse(scx, 36.8, 4.8, 2.7, kr[0])
        c.fill_ellipse(scx, 36.3, 4.0, 2.0, rd[3])
        c.hline(ix - 2, ix + 2, 35, rd[4])
        c.hline(ix - 2, ix + 1, 36, rd[5])
        c.set(ix - 1, 35, wh[6])  # glossy vinyl specular highlight
        # Seat front rim thickness (y=38)
        c.hline(ix - 3, ix + 3, 38, rd[1])

    c.save("jp-j11-pachinko-row-3")


# ==============================================================================
# 2. jp-j11-pachislot-row-3 (64x48, 4x3, Class A) — 파치슬롯 릴 머신 3열과 메달통
# ==============================================================================
def gen_pachislot_row_3() -> None:
    """
    Row of three flashy Japanese pachislot reel cabinets glowing with 777 displays
    and stacked silver coin baskets underneath. NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 39, 60, 46, pv[0], pv[1])

    # --- 1. Class A 7px Deep 3/4 Slot Island Top Canopy (x=4..59, y=3..9) ---
    _draw_top_plane(c, 4, 3, 59, 9, kr[0], kr[2], sl[2], sl[3], sl[5], kr[0])
    # Golden/amber parlor chase-lights along front bezel (y=8)
    for x in range(5, 59):
        c.set(x, 8, yl[5] if (x % 3 == 0) else or_[3])

    cab_xs = [6, 24, 42]  # 16px wide each: 6..21, 24..39, 42..57
    # Top Slot Bonus Beacon Lamps on Canopy (y=2..5)
    beacons = [pk[4], yl[5], tl[4]]
    for idx, bx in enumerate(cab_xs):
        bc = beacons[idx]
        c.fill_rect(bx + 3, 2, bx + 12, 5, kr[0])
        c.hline(bx + 4, bx + 11, 3, bc)
        c.hline(bx + 5, bx + 10, 2, wh[6])
        c.hline(bx + 4, bx + 11, 4, kr[2])

    # --- 2. Main Island Cabinet Body (x=4..59, y=10..42) ---
    c.fill_rect(4, 10, 59, 42, kr[0])
    # Brushed chrome side & inter-cabinet mullions
    for dx in (4, 22, 40, 58):
        c.vline(dx, 10, 41, kr[0])
        c.vline(dx + 1 if dx < 58 else dx, 10, 41, sl[4])

    # --- 3. Three Flashy Japanese Pachislot 3-Reel Cabinets (y=10..38) ---
    slot_styles = [
        # Left: Classic Purple/Pink "JUGGLER / CHANCE" Style
        {"marq": pk[3], "marq_hi": pk[5], "sym": rd[3], "belly": pk[2], "trim": pk[4]},
        # Center: Blazing Gold/Crimson "MILLION 777" Fever Cabinet
        {"marq": or_[3], "marq_hi": yl[5], "sym": rd[4], "belly": rd[3], "trim": yl[4]},
        # Right: Cyber Blue/Teal "THUNDER 777" Cabinet
        {"marq": bl[3], "marq_hi": tl[5], "sym": bl[3], "belly": nv[2], "trim": tl[4]},
    ]
    for idx, bx in enumerate(cab_xs):
        st = slot_styles[idx]
        # A. Upper Illuminated Marquee Panel (bx..bx+15, y=10..15)
        c.fill_rect(bx, 10, bx + 15, 15, kr[1])
        c.fill_rect(bx + 1, 11, bx + 14, 14, st["marq"])
        c.hline(bx + 2, bx + 13, 11, st["marq_hi"])
        # Pixel '777' / 'GOGO!' emblem lights in marquee
        for gx in (bx + 3, bx + 7, bx + 11):
            c.hline(gx, gx + 1, 12, wh[6])
            c.set(gx + 1, 13, yl[5])

        # B. Iconic Backlit 3-Reel Mechanical Drum Window (bx+1..bx+14, y=16..24)
        c.fill_rect(bx + 1, 16, bx + 14, 24, kr[0])
        # Three distinct white curved spinning reels: (bx+2..bx+4), (bx+6..bx+9), (bx+11..bx+13)
        reel_spans = [(bx + 2, bx + 4), (bx + 6, bx + 9), (bx + 11, bx + 13)]
        for r1, r2 in reel_spans:
            # Cylindrical drum shading: slightly shaded top/bottom, pure bright white center payline!
            c.fill_rect(r1, 17, r2, 23, wh[6])
            c.hline(r1, r2, 17, cw[3])
            c.hline(r1, r2, 23, cw[3])
            # Crisp glowing '7' symbol aligned across the center payline (y=18..22)!
            c.hline(r1, r2, 18, st["sym"])
            c.set(r2, 19, st["sym"])
            c.set(r1 + 1, 20, st["sym"])
            c.set(r1 + 1, 21, st["sym"])
            # Top/bottom secondary reel fruit peek (yellow bell / green melon / cherry)
            c.set(r1 + 1, 17, yl[4] if idx != 1 else gn[4])
            c.set(r1 + 1, 23, pk[4] if idx == 0 else tl[4])
        # Side neon payline arrows
        c.set(bx + 1, 20, yl[5])
        c.set(bx + 14, 20, yl[5])

        # C. Protruding 3/4 Chrome Control Deck with Start Lever & 3 Red STOP Buttons (y=25..29)
        c.fill_rect(bx, 25, bx + 15, 28, sl[4])
        c.hline(bx, bx + 15, 25, wh[6])
        c.hline(bx, bx + 15, 28, sl[2])
        c.hline(bx, bx + 15, 29, kr[0])
        # Green MAX BET button + Black ball-top Start Lever on left
        c.set(bx + 2, 26, gn[4])
        c.set(bx + 3, 27, kr[0])
        c.set(bx + 3, 26, wh[6])
        # Three iconic glowing red round STOP buttons + coin slot on right
        for sbx in (bx + 6, bx + 8, bx + 10):
            c.set(sbx, 27, rd[4])
            c.set(sbx, 26, or_[4])
        c.set(bx + 13, 26, sl[1])  # medal insert slot

        # D. Lower Illuminated Belly Art Glass & Built-in Medal Hopper Tray (y=30..38)
        c.fill_rect(bx + 1, 30, bx + 14, 34, st["belly"])
        c.stroke_rect(bx + 1, 30, bx + 14, 34, st["trim"])
        c.hline(bx + 4, bx + 11, 32, yl[5])
        # Built-in chrome coin catch tray (y=35..38)
        c.fill_rect(bx + 1, 35, bx + 14, 38, sl[2])
        c.hline(bx + 2, bx + 13, 36, kr[1])
        for mx in range(bx + 3, bx + 12, 2):
            c.set(mx, 36, yl[4])  # loose medals in machine tray

    # Dark steel plinth kickplate along bottom of island (y=39..42)
    c.fill_rect(5, 39, 58, 41, kr[2])
    c.hline(4, 59, 42, kr[0])

    # --- 4. Stacked Silver & Parlor-Red Coin Baskets (ドル箱) Overflowing with Medals Underneath (y=36..45) ---
    # 4 crisp 3/4 rectangular medal boxes stacked on floor in front of the machines!
    basket_specs = [
        # (x1, y1, x2, y2, body_ramp_hi, body_ramp_md, body_ramp_dk)
        (7, 39, 18, 45, cw[5], sl[4], sl[2]),     # Left front silver box brimming with medals
        (23, 36, 34, 41, sl[5], sl[3], sl[1]),    # Center lower-stack box
        (25, 39, 37, 45, cw[5], sl[4], sl[2]),    # Center foreground silver medal basket (2-high stack!)
        (43, 39, 55, 45, rd[4], rd[3], rd[1]),    # Right parlor-crimson VIP jackpot medal basket!
    ]
    for x1, y1, x2, y2, bhi, bmd, bdk in basket_specs:
        c.fill_rect(x1, y1, x2, y2, kr[0])
        # 3/4 Open Rectangular Rim filled with shimmering silver & gold pachislot medals (y1+1..y1+2)
        c.stroke_rect(x1 + 1, y1 + 1, x2 - 1, y1 + 3, bhi)
        for mx in range(x1 + 2, x2 - 1):
            c.set(mx, y1 + 1, wh[6] if (mx % 3 == 0) else (yl[5] if mx % 2 == 0 else cw[4]))
            c.set(mx, y1 + 2, yl[4] if (mx % 2 == 1) else sl[5])
        # Molded carry-handle front wall of medal box (y1+3..y2-1)
        c.fill_rect(x1 + 1, y1 + 3, x2 - 1, y2 - 1, bmd)
        c.hline(x1 + 1, x2 - 1, y1 + 3, bhi)
        c.hline(x1 + 1, x2 - 1, y2 - 1, bdk)
        # Side carry handles
        c.set(x1 + 1, y1 + 2, wh[6])
        c.set(x2 - 1, y1 + 2, bmd)

    c.save("jp-j11-pachislot-row-3")


# ==============================================================================
# 3. jp-j11-pachinko-prize-cn (64x32, 4x2, Class B) — 파칭코 경품 교환 카운터
# ==============================================================================
def gen_pachinko_prize_cn() -> None:
    """
    Unmanned sleek Japanese amusement parlor prize redemption counter displaying
    neatly stacked snack boxes, electronics and gold prize plaques. NO people.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 61, 30, pv[0], pv[1])

    # --- 1. Sleek Class B Deep 3/4 Countertop Slab (x=3..60, y=9..15) ---
    # 5px top surface (y=9..13) + 1px front bevel highlight (y=14) + 1px overhang shadow (y=15)
    _draw_top_plane(c, 3, 9, 60, 15, kr[0], cw[3], cw[4], cw[5], wh[6], nv[0])
    # Neon gold/cyan parlor trim stripe under counter lip (y=15)
    c.hline(4, 59, 14, wh[6])
    for x in range(4, 60):
        c.set(x, 15, yl[4] if (x // 8) % 2 == 0 else tl[4])

    # --- 2. Top-of-Counter Props (Class B thin upper items: POS counter, Gold Plaques, Electronics, Snacks) ---
    # A. Left (x=6..18, y=3..12): Digital Jet-Medal Redemption Terminal & Gold Prize Plaque Tray
    # Thin-bezel POS display monitor (1-2px slim bezel, no bulky CRT forehead!)
    c.fill_rect(6, 3, 13, 9, kr[0])
    c.fill_rect(7, 4, 12, 7, nv[1])
    c.hline(7, 10, 5, tl[5])
    c.hline(7, 11, 6, yl[5])
    c.fill_rect(8, 9, 11, 11, sl[4])  # monitor stand base on counter
    # Velvet tray holding gleaming Gold Special-Prize Plaques (特殊景品, x=14..22, y=8..12)
    c.fill_rect(14, 8, 22, 12, nv[0])
    c.fill_rect(15, 9, 21, 11, rd[1])
    for gx in (15, 17, 19):
        c.fill_rect(gx, 9, gx + 1, 11, yl[5])
        c.set(gx, 9, wh[6])
        c.set(gx + 1, 11, or_[3])

    # B. Center (x=25..41, y=3..12): Boxed Electronics Display (Headphones & Handheld Game Console Box)
    # Left gadget box: sleek blue/white game console package (x=25..32, y=4..12) with 3px 3/4 box top
    c.fill_rect(25, 4, 32, 12, kr[0])
    c.fill_rect(26, 5, 31, 6, wh[6])     # box top plane
    c.fill_rect(26, 7, 31, 11, bl[4])    # front graphic
    c.fill_rect(27, 8, 28, 10, rd[4])    # twin controller color motif!
    c.fill_rect(29, 8, 30, 10, tl[5])
    # Right gadget box: black/gold studio headphones display box (x=34..40, y=5..12)
    c.fill_rect(34, 5, 40, 12, kr[0])
    c.hline(35, 39, 6, yl[4])            # box top
    c.fill_rect(35, 7, 39, 11, kr[2])
    c.stroke_rect(36, 8, 38, 10, yl[5])  # gold headphone ring icon
    c.set(37, 8, wh[6])

    # C. Right (x=44..57, y=3..12): Neatly Stacked Japanese Snack & Confectionery Gift Cartons
    # Bottom twin snack cartons + top pyramid carton, each with crisp 3/4 top lid!
    # Red Pocky/Chocolate Carton (x=44..50, y=6..12)
    c.fill_rect(44, 6, 50, 12, kr[0])
    c.hline(45, 49, 7, rd[5])
    c.fill_rect(45, 8, 49, 11, rd[3])
    c.hline(46, 48, 9, wh[6])
    # Matcha Green Gift Tin/Box (x=51..57, y=6..12)
    c.fill_rect(51, 6, 57, 12, kr[0])
    c.hline(52, 56, 7, gn[5])
    c.fill_rect(52, 8, 56, 11, gn[3])
    c.hline(53, 55, 9, yl[5])
    # Top Golden Butter-Cookie Box stacked above (x=47..53, y=2..6)
    c.fill_rect(47, 2, 53, 6, kr[0])
    c.hline(48, 52, 3, yl[5])
    c.fill_rect(48, 4, 52, 5, or_[4])

    # --- 3. Illuminated Glass Showcase Counter Front (x=3..60, y=16..28) ---
    c.fill_rect(3, 16, 60, 28, kr[0])
    # Champagne-steel & dark-navy architectural framing
    c.fill_rect(4, 16, 59, 26, nv[1])
    c.vline(4, 16, 26, sl[5])
    c.vline(59, 16, 26, sl[3])

    # Three Backlit Glass Prize Display Bays: (6..21), (24..39), (42..57), y=17..25
    bays = [(6, 21), (24, 39), (42, 57)]
    for b_idx, (bx1, bx2) in enumerate(bays):
        c.stroke_rect(bx1, 17, bx2, 25, sl[4])
        # Warm backlit showcase interior + middle glass shelf at y=21
        c.fill_rect(bx1 + 1, 18, bx2 - 1, 24, cr[5])
        c.hline(bx1 + 1, bx2 - 1, 18, wh[6])  # top LED strip glow
        c.hline(bx1 + 1, bx2 - 1, 21, gl[5])  # glass shelf

        if b_idx == 0:
            # Bay 1: Rows of Gold & Silver Special Prize Plaques on velvet stands!
            for px in (bx1 + 2, bx1 + 6, bx1 + 10):
                c.fill_rect(px, 19, px + 2, 20, yl[4])
                c.set(px, 19, yl[5])
                c.fill_rect(px, 22, px + 2, 24, or_[4] if px != bx1 + 6 else sl[5])
                c.set(px, 22, wh[6])
        elif b_idx == 1:
            # Bay 2: Boxed Luxury Cosmetics, Watch Case & Electronics
            c.fill_rect(bx1 + 2, 19, bx1 + 5, 20, pk[4])
            c.fill_rect(bx1 + 7, 19, bx1 + 10, 20, bl[4])
            c.fill_rect(bx1 + 11, 19, bx1 + 13, 20, tl[4])
            c.fill_rect(bx1 + 2, 22, bx1 + 6, 24, nv[2])
            c.set(bx1 + 4, 23, yl[5])
            c.fill_rect(bx1 + 8, 22, bx1 + 13, 24, rd[4])
            c.hline(bx1 + 9, bx1 + 12, 23, wh[6])
        else:
            # Bay 3: Stacked Assorted Snack Cartons & Beverage Packs
            c.fill_rect(bx1 + 2, 19, bx1 + 5, 20, rd[4])
            c.fill_rect(bx1 + 6, 19, bx1 + 9, 20, yl[4])
            c.fill_rect(bx1 + 10, 19, bx1 + 13, 20, gn[4])
            c.fill_rect(bx1 + 2, 22, bx1 + 5, 24, or_[4])
            c.fill_rect(bx1 + 6, 22, bx1 + 9, 24, pk[4])
            c.fill_rect(bx1 + 10, 22, bx1 + 13, 24, bl[4])

        # Crisp diagonal glass showcase reflection streak
        c.line(bx1 + 2, 23, bx1 + 5, 20, wh[6])

    # Recessed Brushed Chrome Plinth Kickplate (x=4..59, y=27..28)
    c.hline(4, 59, 27, sl[4])
    c.hline(3, 60, 28, kr[0])

    c.save("jp-j11-pachinko-prize-cn")


# ==============================================================================
# 4. jp-j11-bowling-ball-ret (48x32, 3x2, Class B) — 볼링장 볼 리턴 머신과 컬러 볼
# ==============================================================================
def gen_bowling_ball_ret() -> None:
    """
    Retro-modern Japanese bowling alley ball-return console loaded with
    glossy blue, red, purple and neon-yellow bowling balls.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    ink = P["ink"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 24, 44, 29, pv[0], pv[1])

    # --- 1. Lower Twin-Rail Ball Rack Console & Molded Fiberglass Base (x=5..43, y=13..27) ---
    # Molded white/teal retro-modern lower console housing (x=15..43, y=15..27)
    c.fill_rect(15, 15, 43, 27, kr[0])
    # 3/4 Recessed dark rubber ball-cradle trough on top of console (x=16..42, y=15..19)
    c.fill_rect(16, 15, 42, 19, kr[1])
    c.hline(16, 42, 15, sl[5])  # back steel guard rail
    c.hline(16, 42, 19, sl[6])  # front chrome rail lip
    # Front molded fiberglass console side skirt (x=16..42, y=20..26)
    for y in range(20, 26):
        for x in range(16, 43):
            col = cw[5] if y == 20 else (cw[4] if x < 36 else cw[3])
            c.set(x, y, col)
    # Retro Showa/Heisei Japanese bowling alley racing stripe (teal + red twin stripe!)
    c.hline(16, 41, 22, tl[4])
    c.hline(16, 41, 23, rd[4])
    # Dark rubber floor bumper plinth (y=26..27)
    c.hline(5, 42, 26, kr[2])
    c.hline(4, 43, 27, kr[0])

    # --- 2. Left Molded Fiberglass Ball-Return Hood & Hand-Dryer Vent (x=4..18, y=8..26) ---
    # Class B Deep 6px 3/4 Curved/Flat Top Hood (x=4..17, y=8..14)
    c.fill_rect(5, 8, 17, 26, kr[0])
    c.vline(4, 10, 26, kr[0])
    # 3/4 Top plane of ball-return hood (y=9..13)
    for y in range(9, 14):
        for x in range(5, 17):
            c.set(x, y, wh[6] if (y == 9 or x == 5) else cw[4])
    # Built-in hand-dryer warm-air louver grille & reset button on top of hood (x=8..13, y=10..12)
    c.fill_rect(8, 10, 12, 12, sl[2])
    c.hline(9, 11, 11, kr[0])
    c.set(14, 11, tl[4])  # glowing blower indicator LED
    # Front bevel & hood front panel (y=14..25)
    c.hline(5, 16, 14, wh[6])
    for y in range(15, 26):
        for x in range(5, 16):
            c.set(x, y, cw[5] if x < 9 else cw[3])
    # Matching retro teal + red stripe wrapping across hood front
    c.hline(5, 15, 22, tl[4])
    c.hline(5, 15, 23, rd[4])
    # Dark arched ball-exit mouth opening onto the rack on right side of hood (x=15..18, y=13..19)
    c.fill_rect(15, 13, 18, 19, kr[0])
    c.vline(15, 13, 19, sl[4])

    # --- 3. Two Depth-Layered Rows of Glossy Colorful Bowling Balls (y=10..19) ---
    def draw_bowling_ball(cx: int, cy: int, dk: RGBA, md: RGBA, lt: RGBA, hi: RGBA) -> None:
        """6x6 pixel glossy spherical bowling ball with specular highlight & 3 finger holes."""
        for dy in range(-2, 4):
            for dx in range(-2, 4):
                # Corner cut for crisp 6x6 pixel circle
                if abs(dx - 0.5) > 2.1 and abs(dy - 0.5) > 2.1:
                    continue
                px, py = cx + dx, cy + dy
                # Outer rim outline in material's own dark ramp
                is_edge = (dx == -2 or dx == 3 or dy == -2 or dy == 3) or (
                    abs(dx - 0.5) >= 1.5 and abs(dy - 0.5) >= 1.5
                )
                if is_edge:
                    c.set(px, py, dk)
                elif dx <= 0 and dy <= 0:
                    c.set(px, py, lt)
                else:
                    c.set(px, py, md)
        # Bright glossy top-left specular dot + 3 tiny finger-grip holes!
        c.set(cx - 1, cy - 1, hi)
        c.set(cx + 1, cy - 1, dk)
        c.set(cx + 2, cy, dk)
        c.set(cx + 1, cy + 1, dk)

    # Back row of 4 balls resting on far track (y center = 13, slightly higher in 3/4 depth)
    draw_bowling_ball(20, 13, bl[0], bl[2], bl[4], wh[6])     # Cobalt Blue
    draw_bowling_ball(26, 13, ink[1], pk[1], pk[3], pk[5])    # Deep Royal Purple-Plum
    draw_bowling_ball(32, 13, rd[0], rd[2], rd[4], wh[6])     # Crimson Red
    draw_bowling_ball(38, 13, tl[0], tl[2], tl[4], wh[6])     # Emerald Teal

    # Front row of 4 balls resting on near track (y center = 16, overlapping cleanly in front!)
    draw_bowling_ball(22, 16, rd[0], rd[3], rd[4], wh[6])     # Glossy Cherry Red
    draw_bowling_ball(28, 16, yl[1], yl[3], yl[5], wh[6])     # Neon Yellow-Gold
    draw_bowling_ball(34, 16, bl[0], bl[3], bl[5], wh[6])     # Electric Sapphire Blue
    draw_bowling_ball(40, 16, ink[0], pk[2], pk[4], wh[6])    # Magenta-Purple Swirl

    # Front chrome retaining rail partially cradling bottom 1px of front balls (y=19)
    c.hline(17, 42, 19, sl[5])
    c.hline(18, 40, 19, wh[6])

    c.save("jp-j11-bowling-ball-ret")


# ==============================================================================
# 5. jp-j11-bowling-pins-lane (48x48, 3x3, Class A) — 볼링 레인 끝 10핀과 네온 점수판
# ==============================================================================
def gen_bowling_pins_lane() -> None:
    """
    Polished wood bowling lane pin-deck showing ten crisp white red-neck pins
    beneath a glowing retro-blue overhead scoring display.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadow beneath pin-deck slab & side walls
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Class A 7px Deep 3/4 Overhead Pinsetter Canopy Roof (x=3..44, y=2..8) ---
    _draw_top_plane(c, 3, 2, 44, 8, nv[0], nv[1], nv[2], bl[3], tl[5], kr[0])
    # Glowing cyan neon accent bar along canopy front overhang (y=7)
    c.hline(5, 42, 7, tl[5])

    # --- 2. Vertical Side Masking Pillars & Overhead Retro-Blue Scoring Console (x=3..44, y=9..44) ---
    c.fill_rect(3, 9, 44, 44, kr[0])
    # Left & Right structural lane side-walls (x=3..6 and x=41..44, strict vertical lines!)
    for sx1, sx2, hi_x in ((3, 6, 4), (41, 44, 42)):
        c.fill_rect(sx1 + 1, 9, sx2 - 1, 43, nv[1])
        c.vline(hi_x, 9, 43, sl[4])

    # Overhead Dual Retro-Blue Scoring Display Monitors (x=7..40, y=9..21)
    c.fill_rect(7, 9, 40, 21, nv[0])
    c.hline(7, 40, 21, sl[4])  # bottom chrome trim of masking unit

    # Left Screen (Lane 07: x=8..23, y=10..19) & Right Screen (Lane 08 STRIKE!: x=24..39, y=10..19)
    # Screen 1: Retro Blue Score Grid
    c.stroke_rect(8, 10, 22, 19, tl[3])
    c.fill_rect(9, 11, 21, 18, bl[1])
    c.hline(9, 21, 11, bl[4])  # top header bar
    # Lane badge '7' in amber + crisp score frame boxes
    c.fill_rect(10, 12, 12, 14, yl[5])
    c.set(11, 13, bl[1])
    for fx in (14, 17, 20):
        c.fill_rect(fx, 13, fx + 1, 14, tl[5])
        c.hline(fx - 1, fx + 1, 16, wh[6])
    c.hline(10, 20, 17, bl[3])

    # Screen 2: Glowing Retro-Blue "STRIKE X" Fever Display!
    c.stroke_rect(25, 10, 39, 19, tl[4])
    c.fill_rect(26, 11, 38, 18, bl[2])
    c.hline(26, 38, 11, tl[5])
    # Bold glowing gold/white 'X' strike emblem + star sparks
    c.line(28, 13, 32, 17, yl[5])
    c.line(32, 13, 28, 17, yl[5])
    c.set(30, 15, wh[6])
    # Score '300' / bar indicators on right of screen 2
    c.fill_rect(34, 13, 37, 14, wh[6])
    c.fill_rect(34, 16, 37, 17, or_[4])

    # Under-hood recessed neon downlight strip illuminating the pin deck (y=22)
    c.hline(8, 39, 22, gl[5])

    # --- 3. Recessed Dark Pinsetter Pit & Sweep Bar (x=7..40, y=23..30) ---
    c.fill_rect(7, 23, 40, 30, kr[0])
    c.fill_rect(8, 23, 39, 26, kr[1])
    # Metallic pinsetter sweep guard bar hovering above back pins (y=24)
    c.hline(9, 38, 24, sl[3])
    c.hline(10, 37, 23, sl[5])

    # --- 4. Twin Dark Gutters & Polished Varnished Maple Pin-Deck (x=7..40, y=29..44) ---
    # Left & Right recessed concave gutters (x=7..9 and x=38..40)
    for gx in (7, 38):
        c.vline(gx, 29, 43, kr[0])
        c.vline(gx + 1, 29, 43, sl[2])
        c.vline(gx + 2, 29, 43, kr[1])

    # Polished Golden Maple Pin-Deck Surface (x=10..37, y=29..42)
    for y in range(29, 43):
        for x in range(10, 38):
            board = (x - 10) // 2
            base = cd[5] if (board % 3 == 0) else (cr[4] if board % 3 == 1 else cd[4])
            # Overhead blue scoreboard reflection tint near back edge (y=29..30)
            if y == 29:
                base = cd[3]
            elif (x + y) in (38, 39, 48, 49):
                base = cr[5]  # glossy polyurethane lane sheen
            c.set(x, y, base)

    # Crisp 2px Front Cut-Section Slab Thickness of Maple Lane Deck (y=43..44)
    c.hline(10, 37, 43, fw[3])
    c.hline(7, 40, 44, wd[1])

    # --- 5. Ten Crisp White Red-Neck Bowling Pins in 4-3-2-1 Triangle Formation! ---
    def draw_pin(px: int, base_y: int) -> None:
        """
        Draws a 3px-wide x 8px-tall crisp white red-neck bowling pin standing
        at (px-1..px+1, base_y-7..base_y) with contact shadow on the maple deck.
        """
        # Contact shadow at pin base
        c.hline(px - 1, px + 2, base_y + 1, cd[2])
        # Rounded head (top 2px: base_y-7..base_y-6)
        c.set(px, base_y - 7, wh[6])
        c.set(px - 1, base_y - 6, wh[6])
        c.set(px, base_y - 6, wh[5])
        c.set(px + 1, base_y - 6, cw[3])
        # Narrow neck with iconic TWIN RED NECK BANDS (base_y-5..base_y-4)
        c.set(px - 1, base_y - 5, rd[4])
        c.set(px, base_y - 5, rd[3])
        c.set(px + 1, base_y - 5, rd[2])
        c.set(px - 1, base_y - 4, wh[6])
        c.set(px, base_y - 4, rd[4])
        c.set(px + 1, base_y - 4, cw[3])
        # Plump white lower belly (base_y-3..base_y-1) + tapered foot (base_y)
        for dy in (-3, -2, -1):
            c.set(px - 1, base_y + dy, wh[6])
            c.set(px, base_y + dy, wh[5])
            c.set(px + 1, base_y + dy, cw[3])
        c.set(px - 1, base_y, cw[4])
        c.set(px, base_y, wh[5])
        c.set(px + 1, base_y, cw[2])

    # Back-to-front painter's order so foreground pins cleanly overlap background pins:
    # Row 4 (Back 4 pins: #7, #8, #9, #10) at base_y = 33
    for px in (14, 20, 27, 33):
        draw_pin(px, 33)
    # Row 3 (3 pins: #4, #5, #6) at base_y = 36
    for px in (17, 23, 30):
        draw_pin(px, 36)
    # Row 2 (2 pins: #2, #3) at base_y = 39
    for px in (20, 27):
        draw_pin(px, 39)
    # Row 1 (Head Pin #1!) front and center at base_y = 41
    draw_pin(23, 41)

    c.save("jp-j11-bowling-pins-lane")


# ==============================================================================
# 6. jp-j11-batting-cage-net (64x48, 4x3, Class A) — 옥상 배팅센터 피칭·그물 부스
# ==============================================================================
def gen_batting_cage_net() -> None:
    """
    Classic Tokyo rooftop batting-center green steel-mesh cage enclosure with
    home plate, bat rack, helmet and glowing pitch-speed sign. NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gn = P["green"]
    fl = P["foliage"]
    lw = P["lawn"]
    md = P["midori"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cd = P["cedar"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Class A 7px Deep 3/4 Steel Roof Truss & Overhead Green Safety Net (x=3..60, y=3..9) ---
    c.fill_rect(3, 3, 60, 9, sl[0])
    # Overhead green safety net stretched inside steel roof frame (x=5..58, y=4..7)
    for y in range(4, 8):
        for x in range(5, 59):
            is_mesh = ((x + y) % 2 == 0)
            c.set(x, y, gn[2] if is_mesh else md[1])
    # Steel roof perimeter girders & center cross-rib in 3/4 orthographic view
    c.hline(4, 59, 3, sl[4])
    c.hline(4, 59, 8, sl[5])   # front roof girder top highlight
    c.hline(3, 60, 9, kr[0])   # front roof girder underside shadow
    for rx in (4, 21, 42, 59):
        c.vline(rx, 4, 8, sl[4])

    # --- 2. Back Pitching Curtain Wall & Side Net Walls (x=4..59, y=10..29) ---
    c.fill_rect(4, 10, 59, 29, md[0])
    for y in range(10, 29):
        for x in range(6, 58):
            # Deep Shinjuku rooftop dark-emerald vinyl tarp & woven mesh texture
            col = md[1] if ((x + y) % 3 != 0) else gn[1]
            if x < 10 or x > 53:
                # Left/right side netting panels
                col = gn[2] if ((x + y) % 2 == 0) else md[0]
            c.set(x, y, col)

    # Painted Faded White Pitcher Silhouette Backdrop Target & Strike Zone Box (x=26..37, y=15..26)
    c.stroke_rect(27, 16, 36, 25, cw[3])
    # Dark Rectangular Pitching-Machine Ball Chute Aperture in center (x=29..34, y=18..22)
    c.fill_rect(29, 18, 34, 22, kr[0])
    c.stroke_rect(29, 18, 34, 22, sl[3])
    c.set(31, 20, wh[6])  # gleaming white baseball chambered inside pitching wheel!
    c.set(32, 20, cw[4])

    # Circular Yellow/Red "HOME RUN!" Bullseye Target Board on upper-right netting (cx=49, cy=17)
    c.fill_ellipse(49.0, 17.0, 4.5, 4.5, kr[0])
    c.fill_ellipse(49.0, 17.0, 3.6, 3.6, yl[5])
    c.fill_ellipse(49.0, 17.0, 2.2, 2.2, rd[4])
    c.set(49, 17, wh[6])

    # --- 3. Glowing Overhead Digital Pitch-Speed Sign ("110 km/h", x=20..43, y=6..13) ---
    c.fill_rect(20, 6, 43, 13, kr[0])
    c.stroke_rect(21, 7, 42, 12, sl[4])
    c.fill_rect(22, 8, 41, 11, kr[1])
    # Crisp glowing amber/red LED '110' digits (x=24..33, y=8..11)
    # '1'
    c.vline(25, 8, 11, or_[5])
    # '1'
    c.vline(28, 8, 11, or_[5])
    # '0'
    c.stroke_rect(30, 8, 32, 11, or_[5])
    # Glowing cyan/green 'KM' unit indicator & active green pitch lamp on right (x=35..40)
    c.fill_rect(35, 9, 37, 11, tl[5])
    c.fill_rect(39, 9, 40, 10, rd[4])

    # --- 4. Artificial Green Astro-Turf Batter's Floor, Batter's Boxes & Home Plate (x=5..58, y=29..43) ---
    c.hline(5, 58, 29, kr[1])  # back base curb
    for y in range(30, 43):
        for x in range(6, 58):
            tcol = lw[2] if ((x // 2 + y) % 3 != 0) else gn[2]
            if y >= 40:
                tcol = gn[1] if ((x + y) % 2 == 0) else lw[1]
            c.set(x, y, tcol)

    # Crisp White Painted Left & Right Batter's Boxes + Pentagonal Home Plate!
    # Left-handed batter's box (x=21..26, y=33..40)
    c.stroke_rect(21, 33, 26, 40, wh[5])
    # Right-handed batter's box (x=37..42, y=33..40)
    c.stroke_rect(37, 33, 42, 40, wh[5])
    # Iconic White Pentagonal Home Plate in center (x=29..34, y=35..39) framed in black rubber bevel
    c.fill_rect(28, 35, 35, 38, kr[0])
    c.fill_rect(29, 35, 34, 37, wh[6])
    c.hline(30, 33, 38, wh[6])
    c.hline(31, 32, 39, wh[5])
    # Ball-return floor drain trough along back edge (x=14..49, y=30..31)
    c.hline(14, 49, 30, sl[2])

    # Front Turf Threshold Edge & Rubber Apron (y=43..44)
    c.hline(4, 59, 43, sl[3])
    c.hline(4, 59, 44, kr[0])

    # --- 5. Foreground Steel Cage Pillars, Bat Rack, Batting Helmet & Coin Box (NO people!) ---
    # Heavy Galvanized Vertical Corner Steel Posts (x=4..5 and x=58..59, y=9..44)
    for px in (4, 58):
        c.vline(px, 9, 43, sl[0] if px == 4 else sl[3])
        c.vline(px + 1, 9, 43, sl[5] if px == 4 else sl[0])

    # Left Foreground Safety Guardrail & Metal Bat Rack + Batting Helmet (x=6..18, y=28..43)
    # 3/4 Metal Bat Rack Stand (x=7..16, y=30..42)
    _draw_top_plane(c, 7, 32, 16, 35, kr[0], sl[2], sl[3], sl[4], sl[6], kr[1])
    c.fill_rect(7, 36, 16, 42, kr[0])
    c.fill_rect(8, 36, 15, 41, sl[2])
    # Three upright baseball bats leaning in rack slots: Silver Aluminum, Gold Alloy, Maple Wood!
    bat_specs = [(9, sl[6], sl[4]), (11, yl[5], or_[3]), (13, cd[6], cd[4])]
    for bx, b_hi, b_sh in bat_specs:
        c.vline(bx, 25, 33, b_hi)
        c.vline(bx, 36, 40, b_sh)
        c.set(bx, 24, kr[0])  # bat grip knob

    # Glossy Navy-Blue Batting Helmet resting on right corner of rack shelf (x=14..18, y=29..33)
    c.fill_rect(14, 29, 18, 33, kr[0])
    c.fill_rect(15, 30, 17, 32, nv[3])
    c.set(15, 30, bl[5])      # glossy crown highlight
    c.hline(16, 18, 32, nv[2])  # helmet visor bill

    # Right Foreground Yellow Coin-Insert Control Box ("100¥", x=48..56, y=27..42)
    _draw_top_plane(c, 48, 27, 56, 31, kr[0], yl[3], yl[4], yl[5], wh[6], kr[1])
    c.fill_rect(48, 32, 56, 42, kr[0])
    c.fill_rect(49, 32, 55, 41, yl[4])
    c.vline(49, 32, 41, yl[5])
    # Coin slot, red pitch-height buttons & black coin return cup
    c.fill_rect(50, 33, 54, 35, kr[1])
    c.set(51, 34, rd[4])
    c.set(53, 34, tl[5])
    c.fill_rect(51, 38, 53, 39, kr[0])

    c.save("jp-j11-batting-cage-net")


# ==============================================================================
# 7. jp-j11-mahjong-auto-tbl (48x32, 3x2, Class B) — 마작장 자동 마작탁과 의자 4개
# ==============================================================================
def gen_mahjong_auto_tbl() -> None:
    """
    Square green-felt Japanese parlor automatic mahjong table with neat tile walls,
    red/white scoring sticks and four tucked-in chairs. NO people.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gn = P["green"]
    lw = P["lawn"]
    tl = P["teal"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    ch = P["cha"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    nv = P["navy"]
    pv = P["pavement"]

    # Ground contact shadow under table & 4 tucked parlor chairs
    c.shadow_rect(4, 21, 43, 29, pv[0], pv[1])

    # --- 1. Back (North) Tucked Parlor Chair peeking behind Table (x=18..29, y=2..8) ---
    # Crisp 4px 3/4 padded burgundy-brown leather top plane + backrest front
    _draw_top_plane(c, 18, 2, 29, 6, dw[0], ch[2], ch[3], ch[4], ch[5], dw[1])
    c.fill_rect(18, 7, 29, 8, ch[2])

    # --- 2. Left (West) & Right (East) Tucked Parlor Chairs in True Orthographic 3/4 Volume ---
    # Viewed from 3/4 overhead: each side chair extends in depth (y=9..18), showing a deep
    # rectangular top plane on both backrest and seat cushion, a south-facing front thickness,
    # and a grounded parlor swivel/caster base (never a flat 2D L-shaped side profile).
    # Left Chair (x=3..11, y=9..25):
    # Seat cushion 3/4 top plane (x=6..10, y=10..16) + south front apron (y=17..19)
    c.fill_rect(6, 10, 11, 20, dw[0])
    for y in range(11, 17):
        for x in range(7, 11):
            c.set(x, y, ch[4] if (x + y < 22) else ch[3])
    c.hline(7, 10, 17, ch[5])  # front bevel of seat cushion
    c.fill_rect(7, 18, 10, 19, ch[2])  # south-facing seat thickness
    # Outer backrest 3/4 top plane (x=3..6, y=9..16) + south-facing vertical thickness (y=17..20)
    c.fill_rect(3, 9, 7, 21, dw[0])
    for y in range(10, 16):
        c.set(4, y, ch[5])
        c.set(5, y, ch[4])
        c.set(6, y, ch[3])
    c.hline(4, 6, 16, ch[6])   # front bevel edge of backrest top
    c.fill_rect(4, 17, 6, 20, ch[2])  # south-facing front face of backrest
    # Parlor swivel pedestal & twin visible caster legs grounded in 3/4 (y=21..25)
    c.fill_rect(6, 20, 8, 23, sl[3])
    c.fill_rect(4, 22, 5, 24, sl[2])   # outer caster foot
    c.fill_rect(8, 22, 9, 25, sl[4])   # inner-front caster foot
    c.set(8, 24, sl[5])

    # Right Chair (x=36..44, y=9..25): mirror orthographic 3/4 volume
    # Seat cushion 3/4 top plane (x=37..41, y=10..16) + south front apron (y=17..19)
    c.fill_rect(36, 10, 41, 20, dw[0])
    for y in range(11, 17):
        for x in range(37, 41):
            c.set(x, y, ch[4] if (x < 39 and y < 15) else ch[3])
    c.hline(37, 40, 17, ch[5])
    c.fill_rect(37, 18, 40, 19, ch[2])
    # Outer backrest 3/4 top plane (x=41..44, y=9..16) + south-facing vertical thickness (y=17..20)
    c.fill_rect(40, 9, 44, 21, dw[0])
    for y in range(10, 16):
        c.set(41, y, ch[5])
        c.set(42, y, ch[4])
        c.set(43, y, ch[3])
    c.hline(41, 43, 16, ch[5])
    c.fill_rect(41, 17, 43, 20, ch[2])
    # Parlor swivel pedestal & twin visible caster legs grounded in 3/4 (y=21..25)
    c.fill_rect(39, 20, 41, 23, sl[3])
    c.fill_rect(42, 22, 43, 24, sl[2])  # outer caster foot
    c.fill_rect(38, 22, 39, 25, sl[4])  # inner-front caster foot
    c.set(38, 24, sl[5])

    # --- 3. Automatic Mahjong Table (全自動麻雀卓, x=10..37, y=6..26) ---
    # Heavy Dark-Steel Motorized Central Pedestal Column & Floor Base Plate (x=19..28, y=22..27)
    c.fill_rect(18, 25, 29, 27, kr[0])
    c.hline(19, 28, 25, sl[4])
    c.hline(19, 28, 26, sl[2])
    c.fill_rect(21, 22, 26, 25, kr[2])
    c.vline(22, 22, 24, sl[3])

    # Deep 3/4 Square Table Top Frame in Polished Walnut/Mahogany (x=10..37, y=6..22)
    c.fill_rect(10, 6, 37, 22, dw[0])
    # Walnut raised rim frame (2px border around green baize felt)
    c.fill_rect(11, 7, 36, 20, wd[4])
    c.hline(11, 36, 7, cd[5])   # top-left sunlit wood rim highlight
    c.vline(11, 7, 20, cd[5])
    c.hline(11, 36, 20, cd[4])  # front wood rail top bevel
    # Front vertical apron skirt of automatic table with point-stick drawer slots (y=21..22)
    c.hline(11, 36, 21, wd[2])
    c.hline(10, 37, 22, dw[0])
    # Red/white scoring sticks (点棒) visible in front rail tray slot (x=20..27, y=20)
    for sx in (21, 23, 25):
        c.set(sx, 20, wh[6])
        c.set(sx + 1, 20, rd[4])

    # Recessed Emerald-Green Baize Felt Playing Field (x=13..34, y=9..18)
    for y in range(9, 19):
        for x in range(13, 35):
            col = gn[3] if (x + y * 2 < 48) else gn[2]
            if x == 13 or y == 9:
                col = gn[1]  # inner rim drop shadow on felt!
            c.set(x, y, col)

    # Center Automatic Digital Dice & Wind-Indicator Unit (x=21..26, y=12..15)
    c.fill_rect(21, 12, 26, 15, kr[0])
    c.fill_rect(22, 13, 25, 14, kr[2])
    c.set(22, 13, or_[4])  # East wind '東' amber indicator
    c.set(23, 13, wh[6])   # tiny white die 1
    c.set(24, 14, wh[6])   # tiny white die 2
    c.set(25, 13, rd[4])   # digital LED score counter glow

    # Four Neat 2-Tier Mahjong Tile Walls (牌山) Arranged Squarely on the Green Felt!
    # North tile wall (x=18..29, y=10..11): ivory fronts + green/yellow backs
    c.hline(18, 29, 10, tl[4])
    c.hline(18, 29, 11, wh[6])
    # South tile wall (x=18..29, y=16..17): ivory tops + green backs
    c.hline(18, 29, 16, wh[6])
    c.hline(18, 29, 17, yl[4])
    # West tile wall (x=15..16, y=11..16)
    c.vline(15, 11, 16, tl[4])
    c.vline(16, 11, 16, wh[6])
    # East tile wall (x=31..32, y=11..16)
    c.vline(31, 11, 16, wh[6])
    c.vline(32, 11, 16, tl[3])
    # Tiny red dragon '中' / Dora flipped indicator tile on North wall (x=25, y=10)
    c.set(25, 10, wh[6])
    c.set(25, 11, rd[4])

    # --- 4. Front (South) Tucked Parlor Chair (x=18..29, y=20..29) ---
    # Seen from behind in crisp 3/4 view: 4px thick padded top backrest edge + vertical back + 2 chrome legs!
    _draw_top_plane(c, 18, 20, 29, 24, dw[0], ch[2], ch[3], ch[4], ch[5], dw[1])
    c.fill_rect(18, 25, 29, 26, ch[2])
    c.hline(18, 29, 27, dw[0])
    # Twin chrome legs grounded at y=28..29
    c.fill_rect(19, 27, 20, 29, sl[4])
    c.fill_rect(27, 27, 28, 29, sl[3])

    c.save("jp-j11-mahjong-auto-tbl")


# ==============================================================================
# 8. jp-j11-donki-discount-rk (64x48, 4x3, Class A) — 대형 잡화점(돈키풍) 압축 진열대
# ==============================================================================
def gen_donki_discount_rk() -> None:
    """
    Iconic chaotic Japanese mega-discount store floor-to-ceiling compressed
    merchandise rack bursting with bright yellow/red hand-lettered POP price tags.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    cd = P["cedar"]
    st = P["straw"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Class A Deep 3/4 Top Gondola Deck & Crammed Overstock Cardboard Cartons (x=4..59, y=2..11) ---
    # Heavy dark-blue steel gondola top canopy shelf (x=4..59, y=6..11)
    _draw_top_plane(c, 4, 6, 59, 11, kr[0], nv[1], nv[2], bl[3], sl[5], kr[0])

    # Compressed Overstock Shipping Cartons stacked across the 3/4 roof (each with crisp 3/4 box top!)
    cartons = [
        (6, 3, 17, 9, cd[5], cd[3], yl[4]),    # Kraft carton 1 with yellow tape
        (19, 2, 31, 9, st[4], st[2], wh[5]),   # Tall tan carton 2 with white label
        (33, 4, 44, 9, rd[4], rd[2], yl[5]),   # Red ramen case carton 3
        (46, 2, 57, 9, cd[5], cd[3], tl[4]),   # Kraft carton 4 with cyan shipping label
    ]
    for x1, y1, x2, y2, top_c, fr_c, tape_c in cartons:
        c.fill_rect(x1, y1, x2, y2, kr[0])
        # 3px 3/4 flat top face of cardboard carton (y1+1..y1+3)
        c.fill_rect(x1 + 1, y1 + 1, x2 - 1, y1 + 3, top_c)
        c.hline(x1 + 2, x2 - 2, y1 + 2, tape_c)  # center packing tape strip on top!
        # Front face of carton (y1+4..y2-1)
        c.fill_rect(x1 + 1, y1 + 4, x2 - 1, y2 - 1, fr_c)
        c.hline(x1 + 1, x2 - 1, y1 + 3, wh[5] if top_c == rd[4] else cd[6])

    # --- 2. Main Heavy Gondola Steel Frame & 3 Jam-Packed Merchandise Shelves (x=4..59, y=12..35) ---
    c.fill_rect(4, 12, 59, 36, kr[0])
    # Dark pegboard backing + 3 steel bay uprights (x=4..5, 22, 41, 58..59)
    c.fill_rect(5, 12, 58, 35, nv[0])
    for ux in (5, 22, 41, 58):
        c.vline(ux, 12, 35, sl[4])

    # Horizontal Shelf Lips at y=19, y=27, y=35
    for sy in (19, 27, 35):
        c.hline(5, 58, sy, sl[5])
        c.hline(5, 58, sy + 1, nv[2])

    # Dense Crammed Japanese Variety Goods across all 3 bays & 3 tiers!
    # Tier 1 (y=13..18): Cup Ramen Towers, Matcha Snack Packs, Bright Cereal/Pocky Boxes
    tier1_items = [
        (7, 10, rd[4], wh[6]), (11, 14, yl[4], rd[4]), (15, 18, gn[4], yl[5]), (19, 21, or_[4], wh[6]),
        (24, 27, pk[4], wh[6]), (28, 31, bl[4], yl[5]), (32, 35, rd[3], yl[4]), (36, 40, gn[3], wh[6]),
        (43, 46, yl[5], rd[4]), (47, 50, tl[4], wh[6]), (51, 54, or_[4], yl[5]), (55, 57, pk[4], wh[6]),
    ]
    for ix1, ix2, c_main, c_acc in tier1_items:
        c.fill_rect(ix1, 13, ix2, 18, c_main)
        c.hline(ix1, ix2, 13, wh[6] if c_main != yl[5] else yl[5])
        c.hline(ix1, ix2, 15, c_acc)

    # Tier 2 (y=21..26): Cosmetics, Shampoo Bottles, Blue Detergent Jugs & Gadget Boxes
    tier2_items = [
        (7, 9, tl[4], wh[6]), (10, 13, pk[4], yl[5]), (14, 17, wh[6], bl[4]), (18, 21, yl[4], kr[0]),
        (24, 27, bl[4], wh[6]), (28, 30, gn[4], wh[6]), (31, 35, or_[4], yl[5]), (36, 40, cw[5], rd[4]),
        (43, 46, pk[3], pk[5]), (47, 51, nv[2], yl[5]), (52, 54, tl[5], bl[3]), (55, 57, rd[4], wh[6]),
    ]
    for ix1, ix2, c_main, c_acc in tier2_items:
        top_y = 21 if (ix1 % 2 == 1) else 22
        c.fill_rect(ix1, top_y, ix2, 26, c_main)
        c.hline(ix1, ix2, top_y, c_acc)
        if ix2 - ix1 >= 2:
            c.set(ix1 + 1, 24, c_acc)

    # Tier 3 (y=29..34): Bulk Beverage Cans, Party Goods & Household Boxes
    tier3_items = [
        (7, 11, yl[4], rd[3]), (12, 15, bl[3], wh[6]), (16, 21, rd[4], yl[5]),
        (24, 28, gn[4], wh[6]), (29, 34, pk[4], yl[5]), (35, 40, or_[4], wh[6]),
        (43, 47, cw[5], bl[4]), (48, 52, yl[5], rd[4]), (53, 57, tl[4], wh[6]),
    ]
    for ix1, ix2, c_main, c_acc in tier3_items:
        c.fill_rect(ix1, 29, ix2, 34, c_main)
        c.hline(ix1 + 1, ix2 - 1, 31, c_acc)

    # --- 3. Protruding 3/4 Wire Bargain Dump-Bins along Bottom Base (x=3..60, y=35..44) ---
    # 3 protruding wire-mesh bargain baskets overflowing with colorful discount items!
    c.fill_rect(3, 35, 60, 44, kr[0])
    bin_spans = [(4, 21), (23, 40), (42, 59)]
    bin_goods = [
        [rd[4], yl[5], pk[4], wh[6], or_[4]],
        [tl[4], yl[4], bl[4], wh[6], gn[4]],
        [pk[4], or_[4], yl[5], rd[4], cw[5]],
    ]
    for b_idx, (bx1, bx2) in enumerate(bin_spans):
        pal_g = bin_goods[b_idx]
        # 3/4 Open Top Rim of Bargain Bin packed with colorful tumbled packs (y=36..38)
        for y in range(36, 39):
            for x in range(bx1 + 1, bx2):
                c.set(x, y, pal_g[(x + y * 2) % len(pal_g)])
        # Chrome wire-grid front of dump bin (y=39..43)
        c.hline(bx1, bx2, 38, wh[6])  # bright chrome top wire rail
        for y in range(39, 43):
            for x in range(bx1, bx2 + 1):
                if x in (bx1, bx2) or (x % 3 == 0) or y == 41:
                    c.set(x, y, sl[4] if y < 42 else sl[2])
                else:
                    c.set(x, y, pal_g[(x + y) % len(pal_g)])
        c.hline(bx1, bx2, 43, nv[1])

    # --- 4. Bursting Hand-Lettered Bright Yellow & Crimson POP Price Tags ("激安!" / "¥980") ---
    # Placed last so they jut vibrantly across shelf rails like authentic Donki POP cards!
    def draw_pop_tag(px1: int, py1: int, pw: int, ph: int, red_header: bool = True) -> None:
        px2, py2 = px1 + pw - 1, py1 + ph - 1
        c.fill_rect(px1 - 1, py1 - 1, px2 + 1, py2 + 1, rd[3])
        c.fill_rect(px1, py1, px2, py2, yl[5])
        if red_header:
            c.hline(px1, px2, py1, rd[4])
        # Bold hand-lettered crimson & black price digits inside yellow POP card!
        for gx in range(px1 + 1, px2, 2):
            c.set(gx, py1 + (2 if red_header and ph >= 4 else 1), rd[3])
            if ph >= 4:
                c.set(gx, py2, kr[0])
        c.set(px1, py2, yl[4])

    # Top giant banner POP ("驚安 / MEGA SALE", x=21..42, y=9..13)
    draw_pop_tag(22, 9, 19, 4, red_header=True)
    # 6 jutting shelf & bin POP price explosion cards!
    draw_pop_tag(4, 17, 8, 4, red_header=True)
    draw_pop_tag(35, 17, 9, 4, red_header=False)
    draw_pop_tag(16, 25, 9, 4, red_header=True)
    draw_pop_tag(49, 25, 9, 4, red_header=True)
    draw_pop_tag(8, 38, 8, 4, red_header=False)
    draw_pop_tag(46, 38, 8, 4, red_header=True)

    c.save("jp-j11-donki-discount-rk")


# ==============================================================================
# 9. jp-j11-capsule-vending-n (48x48, 3x3, Class A) — 신주쿠 야간 음료·아이스크림 자판기
# ==============================================================================
def gen_capsule_vending_n() -> None:
    """
    Glowing nighttime pair of Tokyo street vending machines: one blue/white
    hot-cold drinks machine beside a colorful Seventeen-style ice cream dispenser.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadow beneath both side-by-side street machines
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # ==========================================================================
    # LEFT MACHINE (x=4..23, y=5..44): Glowing Blue & White Tokyo Hot/Cold Drink Machine
    # ==========================================================================
    # Class A 7px Deep 3/4 Roof (x=4..23, y=5..11: 5px top surface + 1px bevel + 1px eave)
    _draw_top_plane(c, 4, 5, 23, 11, nv[0], bl[3], cw[4], cw[5], wh[6], nv[1])
    # Blue side trim on roof edge
    c.vline(5, 6, 9, bl[4])
    c.vline(22, 6, 9, bl[3])

    # Main Cabinet Body (x=4..23, y=12..43)
    c.fill_rect(4, 12, 23, 43, nv[0])
    for y in range(12, 43):
        for x in range(5, 23):
            col = wh[6] if x == 5 else (cw[5] if x < 18 else cw[4])
            if x in (5, 22) and y >= 28:
                col = bl[4] if x == 5 else bl[3]
            c.set(x, y, col)

    # Bright Glowing Nighttime Sample Display Window (x=6..21, y=13..27)
    c.stroke_rect(6, 13, 21, 27, sl[3])
    c.fill_rect(7, 14, 20, 26, wh[6])
    c.hline(7, 20, 14, gl[6])  # top fluorescent tube glow

    # Row 1 of Sample Cans/PET Bottles (y=15..18) + Cold Blue Button Bar (y=19)
    row1_drinks = [(8, gn[4], wh[6]), (11, bl[4], tl[5]), (14, rd[4], wh[6]), (17, yl[4], or_[4])]
    for dx, dc1, dc2 in row1_drinks:
        c.fill_rect(dx, 15, dx + 1, 18, dc1)
        c.set(dx, 16, dc2)
        c.hline(dx, dx + 1, 19, bl[4])  # blue 'つめたい' COLD selection buttons!

    c.hline(7, 20, 20, cw[3])  # shelf divider

    # Row 2 of Sample Cans (y=21..24) + Cold Blue & Hot Red Button Bars (y=25)
    row2_drinks = [(8, tl[4], wh[6]), (11, wd[4], yl[5]), (14, or_[4], wh[6]), (17, rd[3], yl[5])]
    for idx, (dx, dc1, dc2) in enumerate(row2_drinks):
        c.fill_rect(dx, 21, dx + 1, 24, dc1)
        c.set(dx, 22, dc2)
        # Left 2 = cold blue, Right 2 = warm 'あったかい' HOT red/orange buttons!
        c.hline(dx, dx + 1, 25, bl[4] if idx < 2 else rd[4])

    # Diagonal glass specular highlight across drink window
    c.line(8, 23, 12, 19, wh[6])

    # Mid Blue Brand Banner & Digital Coin/IC Card Module (y=28..34)
    c.fill_rect(6, 29, 14, 33, bl[3])
    c.hline(7, 13, 30, tl[5])
    c.hline(7, 12, 31, wh[6])
    # Dark steel payment console (x=15..21, y=28..34)
    c.fill_rect(15, 28, 21, 34, kr[1])
    c.fill_rect(16, 29, 18, 30, rd[4])   # glowing red '130' price LED
    c.fill_rect(16, 31, 18, 32, gn[4])   # glowing green Suica/IC tap pad!
    c.set(20, 29, sl[5])                 # coin slot
    c.set(20, 32, yl[4])                 # coin return lever

    # Recessed Illuminated Drink Pickup Flap (x=7..20, y=36..41) & Rubber Feet
    c.fill_rect(7, 36, 20, 41, kr[0])
    c.fill_rect(8, 37, 19, 40, gl[2])
    c.hline(8, 19, 37, gl[5])
    c.line(10, 40, 12, 38, gl[6])
    c.hline(5, 22, 42, bl[2])
    c.fill_rect(5, 43, 7, 44, kr[0])
    c.fill_rect(20, 43, 22, 44, kr[0])

    # ==========================================================================
    # RIGHT MACHINE (x=25..43, y=5..44): Colorful Seventeen-Style Ice Cream Dispenser!
    # ==========================================================================
    # Class A 7px Deep 3/4 Roof in Strawberry-Pink & Cream-White (x=25..43, y=5..11)
    _draw_top_plane(c, 25, 5, 43, 11, pk[1], pk[3], pk[4], pk[5], wh[6], pk[2])

    # Main Ice-Cream Dispenser Body (x=25..43, y=12..43)
    c.fill_rect(25, 12, 43, 43, pk[0])
    for y in range(12, 43):
        for x in range(26, 43):
            col = wh[6] if x == 26 else (pk[5] if (x in (27, 42) or y >= 31) else wh[5])
            if x == 42:
                col = pk[3]
            c.set(x, y, col)

    # Glowing Header Sign ("17 ICE" / Cone Emblem, x=27..41, y=13..16)
    c.fill_rect(27, 13, 41, 16, pk[3])
    c.hline(27, 41, 13, pk[5])
    # Cute mini ice-cream cone icon + glowing white/yellow lettering
    c.set(29, 14, yl[5])
    c.set(29, 15, or_[4])
    for lx in (32, 35, 38):
        c.fill_rect(lx, 14, lx + 1, 15, wh[6])

    # Illuminated 3x3 Flavor Selection Grid Showcase (x=27..41, y=17..30)
    c.stroke_rect(27, 17, 41, 30, pk[2])
    c.fill_rect(28, 18, 40, 29, cr[6])
    # 9 Colorful Ice-Cream Cone & Popsicle Cards (3 cols x 3 rows)!
    flavors = [
        [pk[4], tl[4], yl[4]],   # Row 1: Strawberry cone, Choco-Mint cone, Vanilla-Gold cone
        [or_[4], gn[4], bl[4]],  # Row 2: Mandarin bar, Matcha cone, Soda popsicle
        [rd[4], wd[4], pk[3]],   # Row 3: Raspberry swirl, Rich Choco cone, Grape sherbet
    ]
    col_xs = [29, 33, 37]
    row_ys = [18, 22, 26]
    for r_i, ry in enumerate(row_ys):
        for c_i, cx in enumerate(col_xs):
            fcol = flavors[r_i][c_i]
            # 3x2 flavor scoop/bar + waffle cone dot + glowing selection button!
            c.fill_rect(cx, ry, cx + 2, ry + 1, fcol)
            c.set(cx, ry, wh[6])          # creamy highlight
            c.set(cx + 1, ry + 2, or_[3]) # cone / stick + button
            c.set(cx + 2, ry + 2, yl[5])  # lit button LED

    # Lower Pastel-Pink & White Front Apron, Payment Panel & Insulated Ice-Cream Door (y=31..42)
    # Decorative diagonal pop stripe (pink/yellow/cyan) on lower left
    c.fill_rect(27, 31, 35, 34, wh[6])
    c.hline(27, 35, 32, pk[4])
    c.hline(27, 35, 33, tl[4])
    # Coin/IC slot panel on right (x=37..41, y=31..35)
    c.fill_rect(37, 31, 41, 35, sl[2])
    c.set(38, 32, rd[4])
    c.fill_rect(38, 33, 40, 34, tl[5])

    # Thick Insulated White Freezer Pickup Flap Door (x=27..37, y=36..41)
    c.fill_rect(27, 36, 37, 41, pk[2])
    c.fill_rect(28, 37, 36, 40, cw[5])
    c.hline(28, 36, 37, wh[6])
    c.hline(30, 34, 38, pk[3])  # recessed pull handle slot

    c.hline(26, 42, 42, pk[2])
    c.fill_rect(26, 43, 28, 44, kr[0])
    c.fill_rect(40, 43, 42, 44, kr[0])

    c.save("jp-j11-capsule-vending-n")


# ==============================================================================
# 10. jp-j11-bowling-gutter-dc (48x32, 3x2, Class C) — 볼링장 나무 레인 화살표 데칼
# ==============================================================================
def gen_bowling_gutter_dc() -> None:
    """
    Walkable ground decal of a varnished maple bowling lane segment with
    dark aiming arrows and twin recessed side gutters.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cd = P["cedar"]
    cr = P["cream"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]

    # --- 1. Flush Walkable Perimeter Frame (x=1..46, y=1..30, rounded corners, ZERO tall wall) ---
    for y in range(1, 31):
        for x in range(1, 47):
            if (x in (1, 46)) and (y in (1, 30)):
                continue
            if x in (1, 46) or y in (1, 30):
                c.set(x, y, dw[1])

    # Outer Walnut Lane-Divider Capping Strips on Left (x=2..3) & Right (x=44..45)
    for y in range(2, 30):
        c.set(2, y, wd[4])
        c.set(3, y, wd[2])
        c.set(44, y, wd[4])
        c.set(45, y, wd[2])

    # --- 2. Twin Recessed Concave Side Gutters (Left x=4..8, Right x=39..43, y=2..29) ---
    # Cylindrical concave shading across 5px gutter width: shadow edge -> trough highlight -> deep center
    gutter_profile = [kr[0], kr[1], sl[2], sl[3], kr[1]]
    for y in range(2, 30):
        for dx in range(5):
            gcol_l = gutter_profile[dx]
            gcol_r = gutter_profile[4 - dx]
            # Subtle horizontal PVC gutter joint ring at y=15
            if y == 15 and dx in (1, 2, 3):
                gcol_l = kr[0]
                gcol_r = kr[0]
            c.set(4 + dx, y, gcol_l)
            c.set(39 + dx, y, gcol_r)

    # --- 3. Varnished Golden Maple Bowling Lane Planks (x=9..38, y=2..29, 30px = ten 3px strips!) ---
    strip_tones = [cd[5], cr[4], cd[4], cr[5], cd[5], cr[4], cd[4], cr[5], cd[5], cr[4]]
    butt_joints = [9, 21, 14, 25, 7, 19, 12, 23, 8, 17]
    for y in range(2, 30):
        for x in range(9, 39):
            b_idx = (x - 9) // 3
            sub_x = (x - 9) % 3
            col = strip_tones[b_idx]
            # Fine subtle board seam along right 1px of each 3px laminated maple strip
            if sub_x == 2 and (y % 2 == 0):
                col = cd[4] if col in (cr[4], cr[5]) else cd[3]
            # Staggered board butt-joint tick
            if y == butt_joints[b_idx] and sub_x != 2:
                col = cd[3]
            # Soft diagonal overhead alley-light lacquer sheen across oiled maple boards
            sheen_d = x + y
            if sheen_d in (29, 30, 44, 45) and col in (cd[5], cr[4], cr[5]):
                col = cr[6]
            # Edge chamfer bevel next to left/right gutters
            if x == 9:
                col = cr[5]
            elif x == 38:
                col = cd[3]
            c.set(x, y, col)

    # --- 4. Iconic 7 Dark Walnut Aiming Arrows (Range-Finder Chevron Formation!) ---
    def draw_aim_arrow(ax: int, tip_y: int) -> None:
        """Crisp 3px-wide x 5px-tall bowling lane inlay dart pointing north toward the pins."""
        c.set(ax, tip_y, dw[2])          # sharp north tip
        c.hline(ax - 1, ax + 1, tip_y + 1, dw[2])
        c.set(ax, tip_y + 1, dw[1])
        c.hline(ax - 1, ax + 1, tip_y + 2, dw[2])
        c.set(ax, tip_y + 2, dw[1])
        # Forked chevron tail (tip_y + 3..4)
        c.set(ax - 1, tip_y + 3, dw[2])
        c.set(ax + 1, tip_y + 3, dw[2])
        c.set(ax, tip_y + 3, fw[3])

    # Authentic V-chevron across the 30px maple surface (centered at x=23..24):
    # Center lead arrow at x=23, tip_y=5 + symmetric pairs stepping back!
    arrow_coords = [
        (23, 5),            # Center target arrow (Board 15/20)
        (19, 8), (28, 8),   # Inner pair
        (15, 11), (32, 11), # Mid pair
        (11, 14), (36, 14), # Outer pair
    ]
    for ax, ay in arrow_coords:
        draw_aim_arrow(ax, ay)

    # Row of 7 Recessed Dark Alignment Range-Finder Dots across lower approach zone (y=25)
    for dx in (11, 15, 19, 23, 28, 32, 36):
        c.set(dx, 25, dw[2])
        c.set(dx, 26, fw[3])

    c.save("jp-j11-bowling-gutter-dc")


ITEMS = [
    ("jp-j11-pachinko-row-3", 4, 3, "A"),
    ("jp-j11-pachislot-row-3", 4, 3, "A"),
    ("jp-j11-pachinko-prize-cn", 4, 2, "B"),
    ("jp-j11-bowling-ball-ret", 3, 2, "B"),
    ("jp-j11-bowling-pins-lane", 3, 3, "A"),
    ("jp-j11-batting-cage-net", 4, 3, "A"),
    ("jp-j11-mahjong-auto-tbl", 3, 2, "B"),
    ("jp-j11-donki-discount-rk", 4, 3, "A"),
    ("jp-j11-capsule-vending-n", 3, 3, "A"),
    ("jp-j11-bowling-gutter-dc", 3, 2, "C"),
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
        "J11 Pachinko, Bowling, Batting Center & Urban Leisure - Batch j11_b06 (4x QA + 1x | fable-city.json)",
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
    gen_pachinko_row_3()
    gen_pachislot_row_3()
    gen_pachinko_prize_cn()
    gen_bowling_ball_ret()
    gen_bowling_pins_lane()
    gen_batting_cage_net()
    gen_mahjong_auto_tbl()
    gen_donki_discount_rk()
    gen_capsule_vending_n()
    gen_bowling_gutter_dc()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
