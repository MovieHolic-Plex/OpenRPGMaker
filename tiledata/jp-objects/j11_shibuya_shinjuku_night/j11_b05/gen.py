#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Japanese Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b05
(도쿄 교번(파출소)·치안·야간 공사장 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned Koban duty desk, noticeboard & emergency phone booth!)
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


def _draw_glyphs_3x4(
    c: Canvas,
    x0: int,
    y0: int,
    text: str,
    fg: RGBA,
    spacing: int = 1,
) -> None:
    """Crisp 3x4 pixel glyphs for compact signage ('KEEP OUT', 'TEL', digits)."""
    font_map: dict[str, list[str]] = {
        "K": ["101", "110", "101", "101"],
        "E": ["111", "110", "100", "111"],
        "P": ["111", "111", "100", "100"],
        "O": ["111", "101", "101", "111"],
        "U": ["101", "101", "101", "111"],
        "T": ["111", "010", "010", "010"],
        "L": ["100", "100", "100", "111"],
        "0": ["111", "101", "101", "111"],
        "1": ["010", "110", "010", "111"],
        "2": ["111", "001", "110", "111"],
        "3": ["111", "011", "001", "111"],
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
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    c.set(cx + rx, y0 + ry, fg)
        cx += len(rows[0]) + spacing


# ==============================================================================
# 1. jp-j11-koban-red-lamp (32x48, 2x3, Class A) — 일본 교번 붉은 경광등 기둥
# ==============================================================================
def gen_koban_red_lamp() -> None:
    """
    Iconic Japanese neighborhood police box (Koban) entrance post topped with a
    glowing crimson round globe lamp (akai monban) and golden police crest plaque.
    """
    c = Canvas(32, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    nv = P["navy"]
    bl = P["blue"]

    # Ground contact shadow
    c.shadow_rect(6, 42, 26, 46, pv[0], pv[1])

    # --- 1. Stepped Granite Plinth Base (x=7..24, y=38..44) ---
    _draw_top_plane(c, 7, 38, 24, 41, cn[0], cn[2], cn[3], cn[4], cn[5], cn[1])
    c.fill_rect(7, 42, 24, 44, cn[0])
    for y in range(42, 44):
        for x in range(8, 24):
            col = cn[3] if x < 17 else cn[2]
            if (x + y) % 5 == 0:
                col = cn[4] if x < 17 else cn[1]
            c.set(x, y, col)
    c.hline(8, 23, 44, cn[0])

    # --- 2. Architectural Koban Tiled & Brushed-Steel Entrance Pillar (x=9..22, y=15..39) ---
    # Deep 5px 3/4 Top Cap Plane (y=15..19) + 1px bevel (y=20) + 1px eave (y=21)
    _draw_top_plane(c, 8, 15, 23, 21, sl[0], sl[2], sl[4], sl[5], sl[6], sl[1])
    # Warm crimson glow reflection from the red globe onto the top cap center
    for x in range(12, 20):
        c.set(x, 16, rd[4] if 13 <= x <= 18 else rd[3])
        c.set(x, 17, or_[4] if 14 <= x <= 17 else rd[4])
        c.set(x, 18, rd[3])

    # Vertical Front Pillar Body (x=9..22, y=22..38)
    c.fill_rect(9, 22, 22, 38, sl[0])
    for y in range(22, 38):
        for x in range(10, 22):
            # Clean Tokyo modern Koban ceramic tile grid + left-to-right cylindrical bevel
            if x == 10:
                col = cw[5]
            elif x <= 18:
                col = cw[4] if (y % 4 != 0) else cw[3]
            elif x <= 20:
                col = cw[3] if (y % 4 != 0) else cw[2]
            else:
                col = cw[1]
            c.set(x, y, col)
    # Brushed dark-steel vertical trim strips on left & right flanks of pillar face
    c.vline(10, 22, 38, sl[5])
    c.vline(21, 22, 38, sl[2])
    c.hline(10, 21, 38, sl[1])

    # --- 3. Golden Police Sun-Crest Shield (Asahi-sho 旭日章, x=12..19, y=22..27) ---
    c.fill_rect(12, 22, 19, 27, nv[0])
    c.fill_rect(13, 23, 18, 26, nv[1])
    # 5-ray golden emblem
    c.fill_rect(14, 24, 17, 25, yl[4])
    c.set(15, 23, yl[5])
    c.set(16, 23, yl[4])
    c.set(13, 24, yl[4])
    c.set(18, 24, yl[3])
    c.set(14, 26, yl[3])
    c.set(17, 26, yl[3])
    c.set(15, 24, wh[6])
    c.set(16, 25, or_[3])

    # --- 4. Vertical '交番' Nameplate & Blue Emergency Intercom Box (x=12..19, y=29..37) ---
    c.fill_rect(12, 28, 17, 37, kr[1])
    c.fill_rect(13, 29, 16, 36, wh[6])
    # Pixel Kanji motif '交' (y=30..32)
    c.hline(13, 16, 30, kr[0])
    c.set(14, 29, kr[0])
    c.set(14, 31, kr[0])
    c.set(15, 31, kr[0])
    c.set(13, 32, kr[0])
    c.set(16, 32, kr[0])
    # Pixel Kanji motif '番' (y=34..36)
    c.hline(13, 16, 34, kr[0])
    c.fill_rect(14, 35, 15, 36, kr[1])
    c.set(13, 36, kr[0])
    c.set(16, 36, kr[0])

    # Small blue Koban emergency call button box on right side of post (x=18..20, y=30..35)
    c.fill_rect(18, 30, 20, 35, nv[1])
    c.set(19, 31, bl[4])
    c.set(19, 33, rd[4])
    c.set(19, 34, sl[4])

    # --- 5. Brass/Chrome Lamp Collar & Glowing Crimson Round Globe (y=2..16) ---
    # Cylindrical brass/steel mounting neck (x=12..19, y=13..16)
    c.fill_rect(12, 14, 19, 16, sl[0])
    c.hline(13, 18, 14, yl[4])
    c.hline(13, 18, 15, yl[2])
    c.set(13, 14, yl[5])

    # Glowing crimson round globe lamp (cx=15.5, cy=8.0, rx=6.2, ry=5.8)
    cx, cy, rx, ry = 15.5, 8.0, 6.2, 5.8
    for y in range(2, 15):
        for x in range(8, 23):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.76:
                    col = rd[0] if (dx > 0.25 or dy > 0.35) else rd[1]
                else:
                    # Offset light center toward top-left for luminous 3D glass sphere
                    ld2 = ((x - 14.3) / 4.8) ** 2 + ((y - 6.8) / 4.5) ** 2
                    if ld2 < 0.12:
                        col = wh[6]
                    elif ld2 < 0.28:
                        col = yl[5]
                    elif ld2 < 0.52:
                        col = or_[4]
                    elif ld2 < 0.85:
                        col = rd[4]
                    elif ld2 < 1.25:
                        col = rd[3]
                    else:
                        col = rd[2]
                c.set(x, y, col)
    # Subtle outer warm-red night glow accents on upper rim pixels
    c.set(12, 3, rd[3])
    c.set(19, 3, rd[2])

    c.save("jp-j11-koban-red-lamp")


# ==============================================================================
# 2. jp-j11-koban-desk-radio (64x32, 4x2, Class B) — 파출소 근무 책상과 무전기
# ==============================================================================
def gen_koban_desk_radio() -> None:
    """
    Unmanned Japanese Koban interior steel duty desk with district street map,
    black desk phone, radio handset, logbook and teapot. STRICTLY NO PEOPLE.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    pv = P["pavement"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    rd = P["red"]
    yl = P["yellow"]
    gn = P["green"]
    md = P["midori"]
    bl = P["blue"]
    nv = P["navy"]
    fl = P["foliage"]

    # Ground contact shadow
    c.shadow_rect(3, 27, 60, 30, pv[0], pv[1])

    # --- 1. Classic Japanese JIS Grey Steel Duty Desk Base (x=4..59, y=18..28) ---
    c.fill_rect(4, 18, 59, 28, sl[0])

    # Left 3-drawer steel pedestal (x=5..18, y=19..27)
    c.fill_rect(5, 19, 18, 27, sl[3])
    for dy_top, dy_bot in ((19, 21), (22, 24), (25, 27)):
        c.stroke_rect(6, dy_top, 17, dy_bot, sl[1])
        c.hline(7, 16, dy_top, cw[3])
        # Chrome recessed drawer handle
        c.hline(10, 13, dy_top + 1, sl[5])
        c.set(16, dy_top + 1, kr[1])  # lock cylinder on top drawer

    # Center kneehole & recessed modesty front panel (x=19..44, y=19..26)
    c.fill_rect(19, 19, 44, 26, sl[2])
    c.hline(19, 44, 19, sl[1])
    c.stroke_rect(21, 20, 42, 25, sl[1])
    c.fill_rect(22, 21, 41, 24, sl[3])
    # Golden Koban emblem & navy stripe on front reception modesty panel
    c.fill_rect(24, 22, 39, 23, nv[2])
    c.fill_rect(30, 21, 33, 24, nv[1])
    c.fill_rect(31, 22, 32, 23, yl[4])
    c.set(31, 21, yl[5])
    # Kneehole shadow gap at bottom center (y=27..28)
    c.fill_rect(19, 27, 44, 28, pv[0])

    # Right 2-drawer steel file pedestal (x=45..58, y=19..27)
    c.fill_rect(45, 19, 58, 27, sl[3])
    c.stroke_rect(46, 19, 57, 21, sl[1])
    c.hline(47, 56, 19, cw[3])
    c.hline(50, 53, 20, sl[5])
    c.stroke_rect(46, 22, 57, 27, sl[1])
    c.hline(47, 56, 22, cw[3])
    c.hline(50, 53, 23, sl[5])
    # White file label card on deep bottom file drawer
    c.fill_rect(49, 25, 54, 26, wh[5])

    # Steel desk leg glides
    for lx in (5, 17, 46, 57):
        c.fill_rect(lx, 28, lx + 1, 29, kr[1])
        c.set(lx, 28, sl[4])

    # --- 2. Deep 3/4 Orthographic Linoleum/Steel Desktop (x=3..60, y=8..18) ---
    # 9px top surface (y=8..16) + 1px aluminum front edge bevel (y=17) + 1px overhang shadow (y=18)
    _draw_top_plane(c, 3, 8, 60, 18, sl[0], cw[2], cw[3], cw[4], cw[5], sl[1])
    # Greenish-teal Japanese office desk mat pad in the center workspace (x=18..44, y=10..16)
    c.fill_rect(18, 10, 44, 16, md[1])
    c.fill_rect(19, 10, 43, 15, md[2])
    c.hline(19, 43, 10, md[3])

    # --- 3. Left: Police VHF Base Radio Transceiver, Whip Antenna & Handset (x=6..17, y=1..15) ---
    # Tall vertical metallic whip antenna rising cleanly on left
    c.vline(8, 1, 8, sl[4])
    c.vline(7, 2, 7, kr[0])
    c.set(8, 1, wh[6])
    # Radio transceiver box (3/4 mini top y=6..8, front dial face y=9..13)
    c.fill_rect(6, 6, 15, 13, kr[0])
    c.fill_rect(7, 7, 14, 8, kr[3])
    c.hline(7, 14, 7, sl[4])
    c.fill_rect(7, 9, 14, 12, kr[1])
    # Glowing frequency display + LEDs + tuning knob
    c.fill_rect(8, 10, 11, 11, gn[4])
    c.set(9, 10, yl[5])
    c.set(13, 10, rd[4])
    c.fill_rect(12, 11, 13, 12, sl[4])
    # Handheld push-to-talk radio mic & coiled cord resting beside unit (x=14..17, y=11..15)
    c.set(14, 13, kr[0])
    c.set(15, 14, kr[1])
    c.fill_rect(15, 11, 17, 13, kr[2])
    c.set(16, 11, sl[4])

    # --- 4. Center-Left: Unfolded Chome District Street Map (x=20..32, y=10..15) ---
    c.fill_rect(20, 10, 32, 15, wh[5])
    c.hline(20, 32, 10, wh[6])
    # Miniature Tokyo ward blocks, blue river diagonal, green park & red Koban pin
    c.fill_rect(21, 11, 24, 12, fl[4])
    c.line(25, 11, 29, 15, bl[4])
    c.hline(21, 31, 13, cw[3])
    c.vline(27, 11, 15, cw[3])
    c.set(24, 13, rd[4])  # Red Koban marker pin
    c.set(24, 12, rd[5])
    c.set(30, 12, yl[4])

    # --- 5. Center-Right: Open Patrol Duty Logbook & Reception Plaque (x=34..43, y=7..15) ---
    # Small blue-and-white standing triangular '受付' reception desk sign at back edge (x=35..41, y=6..9)
    c.fill_rect(35, 6, 41, 9, nv[0])
    c.fill_rect(36, 7, 40, 8, bl[3])
    c.set(37, 7, wh[6])
    c.set(39, 7, wh[6])
    # Open white duty logbook (nisshi) on desk mat (x=34..42, y=11..15)
    c.fill_rect(34, 11, 42, 15, cr[1])
    c.fill_rect(35, 11, 38, 14, wh[6])
    c.fill_rect(39, 11, 41, 14, cr[6])
    c.vline(38, 11, 14, cw[2])
    c.hline(35, 37, 12, cw[2])
    c.hline(35, 37, 13, cw[2])
    c.hline(39, 41, 12, rd[3])
    # Ballpoint pen resting beside logbook
    c.line(43, 12, 43, 15, kr[1])
    c.set(43, 12, sl[5])

    # --- 6. Right-Back: Classic Black Desk Telephone (x=45..52, y=5..12) ---
    c.fill_rect(45, 7, 52, 12, kr[0])
    c.fill_rect(46, 8, 51, 11, kr[2])
    # Cradled black telephone handset across top (x=45..52, y=6..7)
    c.fill_rect(45, 6, 46, 8, kr[1])
    c.fill_rect(51, 6, 52, 8, kr[1])
    c.hline(46, 51, 6, kr[3])
    c.hline(47, 50, 5, sl[3])
    # Silver push-button keypad grid
    for ky in (9, 10):
        for kx in (47, 49, 50):
            c.set(kx, ky, sl[5])

    # --- 7. Right-Front: Wooden Tea Tray with Green Kyusu Teapot & Teacup (x=51..58, y=11..16) ---
    c.fill_rect(51, 12, 58, 16, wd[1])
    c.fill_rect(52, 12, 57, 15, cd[4])
    # Ceramic green teapot (x=52..55, y=10..14)
    c.fill_rect(52, 11, 55, 14, md[2])
    c.fill_rect(53, 11, 54, 13, md[4])
    c.set(53, 10, yl[4])  # lid knob
    c.set(51, 12, md[2])  # side handle
    # White ceramic yunomi teacup with green tea (x=56..57, y=13..15)
    c.fill_rect(56, 13, 57, 15, wh[5])
    c.set(56, 13, fl[4])

    c.save("jp-j11-koban-desk-radio")


# ==============================================================================
# 3. jp-j11-koban-wanted-brd (48x32, 3x2, Class A) — 파출소 앞 수배·교통안전 게시판
# ==============================================================================
def gen_koban_wanted_brd() -> None:
    """
    Glass-enclosed Japanese police box outdoor noticeboard displaying traffic
    safety stats, local alert flyers and neighborhood map. NO living people.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    pv = P["pavement"]
    gl = P["glass"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    fl = P["foliage"]
    cr = P["cream"]
    pk = P["pink"]
    cd = P["cedar"]

    # Ground contact shadow
    c.shadow_rect(3, 27, 45, 30, pv[0], pv[1])

    # --- 1. Sturdy Aluminum Square Support Posts & Base Flanges (y=23..29) ---
    for lx in (5, 39):
        c.fill_rect(lx, 23, lx + 3, 28, sl[0])
        c.vline(lx + 1, 24, 28, sl[5])
        c.vline(lx + 2, 24, 28, sl[3])
        # Flanged footpad
        c.fill_rect(lx - 1, 28, lx + 4, 29, sl[1])
        c.hline(lx, lx + 3, 28, sl[4])

    # --- 2. Weatherproof Brushed-Aluminum Canopy Roof (Class A 5px 3/4 Top, x=2..45, y=2..8) ---
    _draw_top_plane(c, 2, 2, 45, 8, sl[0], sl[2], sl[4], sl[5], sl[6], sl[1])

    # --- 3. Enclosed Noticeboard Cabinet & Navy Koban Header Band (x=3..44, y=9..24) ---
    c.fill_rect(3, 9, 44, 24, sl[0])
    c.stroke_rect(4, 9, 43, 23, sl[4])

    # Royal-navy header fascia (x=5..42, y=9..11) with golden police crest & white text bars
    c.fill_rect(5, 9, 42, 11, nv[1])
    c.hline(5, 42, 10, nv[2])
    # Center gold police star crest
    c.fill_rect(23, 9, 24, 11, yl[4])
    c.set(23, 10, wh[6])
    c.set(22, 10, yl[3])
    c.set(25, 10, yl[3])
    # Crisp white header typography motifs on left & right of crest
    for tx in (8, 11, 14, 17, 29, 32, 35, 38):
        c.hline(tx, tx + 1, 10, wh[5])

    # Cork / cream interior backing inside glass cabinet (x=5..42, y=12..22)
    c.fill_rect(5, 12, 22, 22, gl[1])
    c.fill_rect(25, 12, 42, 22, cd[2])

    # --- 4. Left Pane: Japanese Traffic Safety Stats Board ('交通安全' + Accident Counter) ---
    c.fill_rect(6, 13, 21, 21, wh[5])
    c.hline(6, 21, 13, bl[3])
    c.hline(6, 21, 14, bl[2])
    # Green safety cross emblem on top-left
    c.set(8, 13, gn[4])
    c.set(7, 14, gn[4])
    c.set(8, 14, wh[6])
    c.set(9, 14, gn[4])
    c.hline(11, 19, 13, wh[6])
    # Digital/flip daily accident number boxes (Yesterday Fatalities: 0, Injuries: 3)
    c.fill_rect(7, 16, 12, 20, kr[1])
    _draw_glyphs_3x4(c, 8, 16, "0", gn[4])
    c.fill_rect(14, 16, 19, 20, kr[1])
    _draw_glyphs_3x4(c, 15, 16, "3", yl[5])

    # --- 5. Right Pane: Alert Flyers, Warning Posters & Local Evacuation Map ---
    # Flyer 1: Yellow/red crime-prevention warning notice (x=26..31, y=13..18)
    c.fill_rect(26, 13, 31, 18, yl[4])
    c.hline(26, 31, 13, rd[3])
    c.set(28, 15, rd[3])
    c.set(29, 15, rd[3])
    c.hline(27, 30, 17, kr[1])
    # Flyer 2: White/pink community alert leaflet (x=26..31, y=19..21)
    c.fill_rect(26, 19, 31, 21, cr[5])
    c.hline(27, 30, 20, pk[3])
    # Flyer 3: Neighborhood hazard & patrol map (x=33..41, y=13..21)
    c.fill_rect(33, 13, 41, 21, wh[6])
    c.hline(33, 41, 13, or_[3])
    c.fill_rect(34, 15, 36, 17, fl[4])
    c.fill_rect(38, 15, 40, 18, bl[4])
    c.hline(34, 40, 18, cw[3])
    c.vline(37, 14, 20, cw[3])
    c.set(36, 18, rd[4])  # red Koban pin
    c.hline(34, 39, 20, nv[2])

    # --- 6. Sliding Glass Door Mullion & Crisp Diagonal Glass Reflections ---
    c.vline(23, 12, 22, sl[4])
    c.vline(24, 12, 22, sl[2])
    # Subtle glass specular streaks across panes
    c.line(7, 15, 10, 12, wh[6])
    c.line(17, 21, 20, 18, gl[6])
    c.line(27, 16, 30, 13, wh[6])
    c.line(38, 21, 41, 18, gl[6])
    # Lower aluminum cabinet sill lip
    c.hline(4, 43, 23, sl[5])
    c.hline(3, 44, 24, sl[1])

    c.save("jp-j11-koban-wanted-brd")


# ==============================================================================
# 4. jp-j11-koban-patrol-bike (48x32, 3x2, Class B) — 교번 흰색 경찰 순찰 자전거
# ==============================================================================
def gen_koban_patrol_bike() -> None:
    """
    Classic white Japanese police patrol utility bicycle (mamachari) fitted with
    front wire basket and rear white storage lockbox. Facing left in 3/4 view.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    pv = P["pavement"]
    rd = P["red"]
    yl = P["yellow"]
    nv = P["navy"]

    # Ground contact shadow
    c.shadow_rect(6, 26, 43, 29, pv[0], pv[1])

    # --- 1. Wheels (Front cx=13, cy=21; Rear cx=35, cy=21, radius=6) ---
    for wcx in (13, 35):
        for y in range(15, 28):
            for x in range(wcx - 6, wcx + 7):
                dist = math.hypot(x - wcx, y - 21)
                if 4.6 <= dist <= 6.2:
                    # Dark rubber tire with top-left shading
                    c.set(x, y, kr[2] if (x < wcx and y < 21) else kr[0])
                elif 3.5 <= dist < 4.6:
                    c.set(x, y, sl[5] if y < 21 else sl[3])
        # Spoke hints & chrome hub
        c.hline(wcx - 3, wcx + 3, 21, sl[3])
        c.vline(wcx, 18, 24, sl[3])
        c.set(wcx - 2, 19, sl[4])
        c.set(wcx + 2, 23, sl[2])
        c.fill_rect(wcx - 1, 20, wcx + 1, 22, sl[5])
        c.set(wcx, 21, kr[1])

    # Rear heavy-duty dual-leg police kickstand (x=34..40, y=21..28)
    c.line(35, 21, 39, 28, sl[2])
    c.line(35, 22, 33, 28, sl[3])
    c.hline(33, 39, 28, kr[1])

    # Curved white mudguard fenders over front & rear wheels
    for x in range(8, 19):
        fy = 14 if 10 <= x <= 16 else 15
        c.set(x, fy, wh[6])
        c.set(x, fy + 1, cw[2])
    c.vline(18, 16, 21, wh[5])
    for x in range(30, 41):
        fy = 14 if 32 <= x <= 38 else 15
        c.set(x, fy, wh[6])
        c.set(x, fy + 1, cw[2])
    c.vline(41, 16, 20, wh[4])
    c.set(42, 18, rd[4])  # rear red tail reflector

    # --- 2. Classic White Step-Through Mamachari Frame & Chain Guard ---
    # Head tube & front fork (x=13..16, y=11..21)
    c.line(16, 11, 13, 21, wh[5])
    c.line(15, 11, 12, 21, cw[2])
    # Step-through curved down-tube (16,13 -> 23,21) & seat tube (26,13 -> 24,22)
    c.line(16, 13, 23, 21, wh[6])
    c.line(16, 14, 23, 22, cw[2])
    c.line(26, 13, 24, 22, wh[6])
    c.line(27, 13, 25, 22, cw[2])
    # Rear stays connecting seat tube to rear hub
    c.line(26, 15, 34, 17, wh[5])
    c.line(25, 21, 35, 21, wh[5])

    # Enclosed white Japanese mamachari chain-guard case (x=23..35, y=20..23)
    c.fill_rect(23, 20, 35, 22, cw[1])
    c.hline(24, 34, 20, wh[6])
    c.hline(23, 35, 21, wh[4])
    # Pedal crank & dark pedal
    c.fill_rect(23, 21, 25, 23, sl[4])
    c.line(24, 22, 22, 25, sl[3])
    c.hline(21, 23, 25, kr[1])

    # --- 3. Chrome Handlebars, Bell & Dynamo LED Headlight (x=11..19, y=6..14) ---
    c.vline(16, 8, 11, sl[5])
    c.line(15, 7, 18, 6, sl[5])  # rear swept grip
    c.hline(18, 19, 6, kr[1])
    c.line(15, 8, 18, 9, sl[6])  # front swept grip
    c.hline(18, 20, 9, kr[1])
    c.set(16, 7, yl[4])  # brass bell
    # Dynamo headlight beside head tube
    c.fill_rect(12, 12, 14, 13, sl[3])
    c.set(11, 12, yl[5])
    c.set(11, 13, wh[6])

    # --- 4. Front Wire Utility Basket with '警視庁' Patrol Plate (x=6..14, y=9..16) ---
    # 3/4 rectangular open wire rim at top (y=9..11) + mesh basket body (y=12..15)
    c.stroke_rect(6, 9, 14, 11, sl[2])
    c.hline(7, 13, 9, sl[5])
    for y in range(11, 16):
        for x in range(6, 15):
            if x in (6, 14) or y == 15:
                c.set(x, y, sl[2])
            elif (x + y) % 2 == 0:
                c.set(x, y, sl[4])
    # Crisp white & navy police badge plaque mounted on basket front-left (x=6..9, y=11..14)
    c.fill_rect(6, 11, 9, 14, wh[6])
    c.hline(6, 9, 12, nv[2])
    c.set(7, 11, yl[4])  # tiny golden police emblem dot

    # --- 5. Dark Padded Cruiser Saddle Seat (x=23..29, y=10..13) ---
    c.fill_rect(23, 11, 29, 12, kr[0])
    c.hline(24, 28, 10, kr[3])
    c.hline(24, 28, 11, kr[2])
    c.set(25, 10, sl[3])

    # --- 6. Iconic Rear White Police Storage Lockbox (Class B 3/4 Trunk, x=31..42, y=10..17) ---
    # Rear luggage rack frame under box
    c.hline(29, 42, 17, sl[3])
    # 4px 3/4 Top Lid of white metal police patrol box (y=10..13) + 1px bevel (y=14) + front side (y=15..17)
    _draw_top_plane(c, 31, 10, 42, 14, cw[0], cw[3], wh[4], wh[5], wh[6], cw[1])
    c.fill_rect(31, 15, 42, 17, cw[0])
    c.fill_rect(32, 15, 41, 16, wh[5])
    # Classic black/navy police band + silver key latch + red reflector corner
    c.hline(32, 41, 16, nv[1])
    c.set(36, 15, sl[4])
    c.set(37, 15, kr[1])
    c.set(41, 15, rd[4])

    c.save("jp-j11-koban-patrol-bike")


# ==============================================================================
# 5. jp-j11-police-tape-barr (64x32, 4x2, Class B) — 사건 현장 노란 폴리스라인
# ==============================================================================
def gen_police_tape_barr() -> None:
    """
    Pair of yellow-and-black Japanese police crime-scene folding barricades strung
    with bold yellow KEEP OUT tape and flashing red beacon.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadows under left & right stands + faint tape shadow
    c.shadow_rect(3, 25, 19, 29, pv[0], pv[1])
    c.shadow_rect(44, 25, 60, 29, pv[0], pv[1])
    c.hline(19, 44, 28, pv[1])

    # Helper to draw a crisp 3/4 yellow-and-black Japanese A-frame folding barricade stand
    def draw_barricade_stand(x0: int) -> None:
        # Rear legs & rear weighted foot bar (3/4 depth offset higher at y=24..25)
        c.fill_rect(x0 + 1, 24, x0 + 12, 25, kr[1])
        c.vline(x0 + 3, 13, 24, kr[2])
        c.vline(x0 + 10, 13, 24, kr[2])

        # Front weighted rubber/steel foot pads (lower at y=27..28)
        c.fill_rect(x0, 27, x0 + 4, 28, kr[0])
        c.hline(x0 + 1, x0 + 3, 27, sl[3])
        c.fill_rect(x0 + 9, 27, x0 + 13, 28, kr[0])
        c.hline(x0 + 10, x0 + 12, 27, sl[3])

        # Front tubular yellow steel legs (y=13..27)
        for lx in (x0 + 1, x0 + 10):
            c.vline(lx, 13, 27, kr[0])
            c.vline(lx + 1, 13, 27, yl[4])
            c.vline(lx + 2, 13, 27, yl[2])

        # Cross brace bar at y=22
        c.hline(x0 + 3, x0 + 9, 22, sl[2])
        c.hline(x0 + 3, x0 + 9, 21, sl[4])

        # Upper 3/4 Hazard Cross-Board (x0..x0+13, y=9..18)
        # 4px top rail thickness (y=9..12) + front diagonal yellow/black board (y=13..18)
        _draw_top_plane(c, x0, 9, x0 + 13, 12, kr[0], yl[2], yl[3], yl[4], yl[5], yl[1])
        c.fill_rect(x0, 13, x0 + 13, 18, kr[0])
        for y in range(13, 18):
            for x in range(x0 + 1, x0 + 13):
                stripe = ((x - x0) + (y - 13)) % 6
                if stripe < 3:
                    col = yl[4] if y < 16 else yl[3]
                else:
                    col = kr[1] if y < 16 else kr[0]
                c.set(x, y, col)

    draw_barricade_stand(4)
    draw_barricade_stand(46)

    # --- Left Post Topper: Flashing Crimson Police Beacon Lamp (x=8..13, y=3..9) ---
    c.fill_rect(8, 7, 13, 9, kr[1])
    c.hline(9, 12, 7, sl[4])
    # Glowing red dome strobe + bright gleam rays
    c.fill_rect(9, 3, 12, 6, rd[2])
    c.fill_rect(9, 4, 11, 6, rd[4])
    c.set(10, 4, wh[6])
    c.set(10, 5, yl[5])
    c.set(11, 5, or_[4])
    # Tiny flash tick rays around beacon
    c.set(7, 4, rd[4])
    c.set(14, 4, rd[4])
    c.set(10, 1, or_[4])

    # --- Right Post Topper: Blue & White '警察 / 立入禁止' Mini Shield Plaque (x=50..55, y=4..9) ---
    c.fill_rect(50, 4, 55, 9, nv[0])
    c.fill_rect(51, 5, 54, 8, wh[6])
    c.hline(51, 54, 5, bl[3])
    c.fill_rect(52, 6, 53, 7, rd[4])

    # --- Center Span: Double Strung Bold Yellow 'KEEP OUT' Crime-Scene Tape (x=16..47) ---
    # Upper wide yellow vinyl tape ribbon with 1px natural catenary sag in center (x=22..41)
    def tape_sag(x: int) -> int:
        return 1 if 22 <= x <= 41 else 0

    for x in range(16, 48):
        ty = 10 + tape_sag(x)
        c.set(x, ty, kr[0])
        c.set(x, ty + 1, yl[5])
        for ry in range(2, 7):
            # Subtle vertical sheen ripple along vinyl ribbon
            sh = yl[4] if ((x // 6) % 2 == 0) else yl[3]
            c.set(x, ty + ry, sh)
        c.set(x, ty + 7, kr[0])

    # Crisp 1x-readable dark pixel 'KEEP OUT' lettering following tape sag with 1px yellow margin top & bottom
    letter_specs = [
        (19, "K"),
        (23, "E"),
        (27, "E"),
        (31, "P"),
        (36, "O"),
        (40, "U"),
        (44, "T"),
    ]
    for lx, ch in letter_specs:
        _draw_glyphs_3x4(c, lx, 12 + tape_sag(lx + 1), ch, kr[0], spacing=1)

    # Tape knot wraps around inner post uprights
    for kx in (16, 17, 46, 47):
        c.vline(kx, 10, 17, yl[4])
        c.set(kx, 10, yl[5])
        c.set(kx, 17, yl[2])

    # Lower secondary yellow-and-black braided barrier cord / caution tape (y=21..23)
    for x in range(16, 48):
        sag = 1 if 25 <= x <= 38 else 0
        cy = 21 + sag
        is_yl = ((x // 3) % 2 == 0)
        c.set(x, cy, yl[5] if is_yl else kr[1])
        c.set(x, cy + 1, yl[3] if is_yl else kr[0])

    c.save("jp-j11-police-tape-barr")


# ==============================================================================
# 6. jp-j11-night-roadwork-lt (48x48, 3x3, Class A) — 야간 도로공사 이동식 투광 조명탑
# ==============================================================================
def gen_night_roadwork_lt() -> None:
    """
    Tall glowing white balloon/LED portable Japanese nighttime street construction
    floodlight tower on yellow wheeled generator cart.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gn = P["green"]

    # Ground contact shadow
    c.shadow_rect(8, 41, 40, 46, pv[0], pv[1])

    # --- 1. Stabilizer Outrigger Legs & Heavy Rubber Wheels (y=39..45) ---
    # Side outrigger stabilizer pads
    c.fill_rect(9, 41, 12, 43, kr[1])
    c.hline(9, 11, 41, sl[4])
    c.fill_rect(36, 41, 39, 43, kr[1])
    c.hline(37, 39, 41, sl[4])

    # Left & right pneumatic cart wheels (x=13..17 and x=31..35, y=40..45)
    for wx in (13, 31):
        c.fill_rect(wx, 40, wx + 4, 45, kr[0])
        c.fill_rect(wx + 1, 41, wx + 3, 44, kr[2])
        c.fill_rect(wx + 1, 42, wx + 2, 43, sl[5])

    # Tubular steel push-handle bar on left of generator cart (x=9..12, y=29..36)
    c.hline(9, 12, 29, kr[1])
    c.hline(9, 12, 30, sl[4])
    c.vline(9, 29, 35, kr[1])
    c.vline(10, 30, 35, sl[3])
    c.hline(9, 12, 35, kr[1])

    # --- 2. Yellow Soundproof Diesel Generator Cart (Class A 3/4 Box, x=12..35, y=26..42) ---
    # Deep 6px 3/4 Top Hood Plane (y=26..31) + 1px bevel (y=32) + 1px eave (y=33)
    _draw_top_plane(c, 12, 26, 35, 33, kr[0], yl[2], yl[3], yl[4], yl[5], yl[1])
    # Generator top details: black fuel cap, exhaust muffler & mast base flange
    c.fill_rect(15, 28, 17, 29, kr[1])
    c.set(16, 28, sl[4])
    c.fill_rect(30, 27, 32, 29, sl[2])
    c.set(31, 27, kr[0])
    c.fill_rect(21, 27, 26, 30, sl[1])
    c.fill_rect(22, 28, 25, 29, sl[4])

    # Vertical Front Body of Yellow Generator (x=12..35, y=34..42)
    c.fill_rect(12, 34, 35, 42, kr[0])
    for y in range(34, 41):
        for x in range(13, 35):
            c.set(x, y, yl[4] if x < 26 else yl[3])
    # Left dark louvered cooling intake grille (x=14..22, y=35..39)
    c.fill_rect(14, 35, 22, 39, kr[1])
    for ly in (36, 38):
        c.hline(15, 21, ly, sl[2])
    # Right recessed control panel with voltmeter dial & green/red switches (x=24..33, y=35..39)
    c.fill_rect(24, 35, 33, 39, sl[1])
    c.fill_rect(25, 36, 27, 38, wh[5])
    c.set(26, 37, rd[3])  # gauge needle
    c.set(29, 36, gn[4])  # power ON LED
    c.set(31, 36, rd[4])  # emergency stop button
    c.hline(29, 32, 38, sl[4])
    # Bottom black-and-yellow hazard bumper skirt (y=41)
    for x in range(13, 35):
        c.set(x, 41, yl[4] if ((x // 2) % 2 == 0) else kr[1])

    # --- 3. Telescopic Chrome Mast, Spiraling Power Cord & Side Spot Pods (y=15..28) ---
    # Mast column (x=22..25, y=16..28)
    for y in range(16, 29):
        c.set(22, y, sl[1])
        c.set(23, y, sl[6])
        c.set(24, y, sl[4])
        c.set(25, y, sl[1])
        # Coiled black power cable wrapping mast every 3px
        if y % 3 == 0:
            c.set(21, y, kr[0])
            c.hline(22, 25, y, kr[1])
            c.set(26, y + 1, kr[0])
    # Orange mast locking collar clamp at y=22
    c.fill_rect(21, 21, 26, 22, or_[3])
    c.set(27, 21, yl[4])

    # Horizontal crossbar & twin auxiliary downward LED spot pods (x=13..34, y=16..19)
    c.hline(14, 33, 16, sl[2])
    c.hline(14, 33, 17, sl[4])
    for px in (13, 31):
        c.fill_rect(px, 16, px + 3, 19, kr[1])
        c.hline(px + 1, px + 2, 18, yl[5])
        c.hline(px + 1, px + 2, 19, wh[6])

    # --- 4. Glowing White Balloon Floodlight Diffuser (cx=23.5, cy=9.0, rx=10.8, ry=6.5) ---
    cx, cy, rx, ry = 23.5, 9.0, 10.8, 6.5
    for y in range(2, 16):
        for x in range(12, 36):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.82:
                    col = cw[1] if (dx > 0.3 or dy > 0.35) else cw[2]
                else:
                    # Luminous warm-white inflated balloon diffuser with subtle vertical rib seams
                    ld2 = ((x - 22.8) / 8.5) ** 2 + ((y - 8.5) / 5.0) ** 2
                    if ld2 < 0.16:
                        col = wh[6]
                    elif ld2 < 0.36:
                        col = cr[6]
                    elif ld2 < 0.62:
                        col = yl[5] if (abs(y - 9) <= 1 and 19 <= x <= 28) else wh[5]
                    elif ld2 < 0.88:
                        col = cw[5]
                    else:
                        col = cw[4]
                    # Subtle vertical fabric gore seam ribs on balloon
                    if x in (17, 23, 29) and d2 > 0.28:
                        col = cw[4] if col in (wh[6], cr[6], wh[5]) else cw[3]
                c.set(x, y, col)

    # Dark weatherproof top cap & bottom socket plate on the balloon
    c.fill_rect(19, 2, 28, 3, kr[1])
    c.hline(20, 27, 2, sl[4])
    c.fill_rect(19, 15, 28, 16, kr[1])
    c.hline(20, 27, 15, sl[3])

    c.save("jp-j11-night-roadwork-lt")


# ==============================================================================
# 7. jp-j11-roadwork-cone-bar (48x32, 3x2, Class B) — 붉은 라바콘과 흑황 안전 바리케이드
# ==============================================================================
def gen_roadwork_cone_bar() -> None:
    """
    Two bright red Japanese reflective safety traffic cones connected by a bold
    yellow-and-black striped construction crossbar and hanging warning sign.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    nv = P["navy"]
    bl = P["blue"]

    # Ground contact shadows beneath both cones + faint bar shadow
    c.shadow_rect(3, 25, 18, 30, pv[0], pv[1])
    c.shadow_rect(29, 25, 44, 30, pv[0], pv[1])
    c.hline(18, 29, 28, pv[1])

    def draw_traffic_cone(cx: int) -> None:
        # 1. Square 3/4 Red Base Flange (cx-6..cx+6, y=23..28)
        _draw_top_plane(c, cx - 6, 23, cx + 6, 26, rd[0], rd[2], rd[3], rd[4], or_[4], rd[1])
        c.fill_rect(cx - 6, 27, cx + 6, 28, rd[0])
        c.hline(cx - 5, cx + 5, 27, rd[2])
        # Heavy black recycled-rubber cone weight ring resting on base (y=23..26)
        c.fill_rect(cx - 5, 24, cx + 5, 26, kr[0])
        c.hline(cx - 4, cx + 4, 24, kr[2])
        c.hline(cx - 4, cx + 4, 25, kr[1])

        # 2. Tapered Cylindrical Crimson Cone Body (y=8..25)
        for y in range(8, 26):
            t = (y - 8) / 17.0  # 0 at top -> 1 at bottom
            half_w = int(round(1.3 + t * 3.4))
            is_reflective = 14 <= y <= 18
            # Slight 1px 3/4 downward curve on reflective sleeve
            for dx in range(-half_w, half_w + 1):
                x = cx + dx
                curv_y = y + (1 if (abs(dx) <= 1 and is_reflective) else 0)
                if dx == -half_w or dx == half_w:
                    col = cw[1] if is_reflective else rd[0]
                elif dx < 0:
                    col = wh[6] if is_reflective else (rd[5] if dx == -half_w + 1 else rd[4])
                elif dx == 0:
                    col = wh[5] if is_reflective else rd[3]
                else:
                    col = cw[3] if is_reflective else rd[2]
                c.set(x, curv_y, col)
        # Rounded cone tip cap (y=8)
        c.hline(cx - 1, cx + 1, 8, rd[4])
        c.set(cx - 1, 8, or_[4])

    draw_traffic_cone(10)
    draw_traffic_cone(37)

    # --- Clip-on Red Solar Blinker Lamp atop Left Cone (x=9..11, y=5..8) ---
    c.fill_rect(9, 7, 11, 8, kr[1])
    c.fill_rect(9, 5, 11, 6, rd[4])
    c.set(10, 5, yl[5])
    c.set(9, 5, wh[6])

    # --- Bold Yellow-and-Black Striped Telescopic Cone-Bar (x=10..37, y=11..14) ---
    # Black plastic ring loops fitted around both cones (x=8..12 and x=35..39, y=11..14)
    for rcx in (10, 37):
        c.stroke_rect(rcx - 2, 11, rcx + 2, 14, kr[0])
        c.hline(rcx - 1, rcx + 1, 11, kr[3])

    # Cylindrical striped crossbar spanning x=12..35, y=11..14
    for y in range(11, 15):
        for x in range(12, 36):
            if y in (11, 14) and x in (12, 35):
                c.set(x, y, kr[0])
                continue
            stripe = ((x - 12) + (y - 11)) % 6
            if stripe < 3:
                if y == 11:
                    col = yl[5]
                elif y <= 12:
                    col = yl[4]
                elif y == 13:
                    col = yl[3]
                else:
                    col = yl[1]
            else:
                if y == 11:
                    col = kr[3]
                elif y <= 13:
                    col = kr[1]
                else:
                    col = kr[0]
            c.set(x, y, col)

    # --- Hanging Central Reflective '工事中' Warning Plaque (x=19..28, y=14..22) ---
    # Twin metal hanger rings clipping plaque to bar
    c.vline(21, 14, 15, sl[5])
    c.vline(26, 14, 15, sl[5])
    c.fill_rect(19, 16, 28, 22, nv[0])
    c.fill_rect(20, 17, 27, 21, yl[4])
    c.hline(20, 27, 17, rd[3])
    # Red exclamation / digger triangle motif & crisp pixel text stroke
    c.set(22, 19, rd[3])
    c.hline(21, 23, 20, rd[3])
    c.hline(25, 26, 19, kr[0])
    c.hline(25, 26, 20, kr[0])

    c.save("jp-j11-roadwork-cone-bar")


# ==============================================================================
# 8. jp-j11-traffic-arrow-led (48x48, 3x3, Class A) — 야간 공사 LED 화살표 안내판
# ==============================================================================
def gen_traffic_arrow_led() -> None:
    """
    Freestanding blue-and-yellow Japanese night roadwork signboard flashing a
    bright amber LED directional arrow, mounted on weighted steel skid stand.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    st = P["straw"]
    cr = P["cream"]

    # Ground contact shadow
    c.shadow_rect(6, 41, 42, 46, pv[0], pv[1])

    # --- 1. Galvanized Steel Skid Frame, Sandbags & Battery Box (x=8..39, y=32..44) ---
    # Rear horizontal steel cross-rail (3/4 higher depth at y=38..39)
    c.fill_rect(10, 38, 37, 39, sl[1])
    c.hline(11, 36, 38, sl[3])
    # Diagonal steel side skids connecting rear to front (3/4 depth)
    c.fill_rect(9, 39, 12, 44, sl[1])
    c.vline(10, 33, 43, sl[4])
    c.vline(11, 33, 43, sl[2])
    c.fill_rect(35, 39, 38, 44, sl[1])
    c.vline(36, 33, 43, sl[4])
    c.vline(37, 33, 43, sl[2])
    # Front horizontal steel skid base bar (y=43..44)
    c.fill_rect(8, 43, 39, 44, sl[0])
    c.hline(9, 38, 43, sl[4])

    # Orange/yellow 12V battery & flasher controller box inside lower frame (x=19..28, y=34..42)
    _draw_top_plane(c, 19, 34, 28, 37, kr[0], or_[2], or_[3], or_[4], yl[4], or_[1])
    c.fill_rect(19, 38, 28, 42, kr[0])
    c.fill_rect(20, 38, 27, 41, or_[3])
    c.set(22, 39, sl[5])
    c.set(25, 39, rd[4])

    # Woven tan/beige ballast sandbags resting across left & right skid rails (x=11..17 and x=30..36, y=39..43)
    for sx in (11, 30):
        c.fill_rect(sx, 40, sx + 6, 43, st[0])
        c.fill_rect(sx + 1, 39, sx + 5, 42, st[3])
        c.hline(sx + 1, sx + 5, 39, cr[4])
        c.set(sx + 3, 41, st[2])

    # --- 2. Main Blue-and-Yellow LED Signboard Cabinet (Class A Box, x=7..40, y=5..33) ---
    # Deep 5px 3/4 Steel Weatherproof Cabinet Top Roof (y=5..9) + 1px bevel (y=10) + 1px eave (y=11)
    _draw_top_plane(c, 7, 5, 40, 11, sl[0], sl[2], sl[4], sl[5], sl[6], sl[1])

    # Twin corner flashing crimson/amber warning beacons atop roof (x=9..12 and x=35..38, y=2..5)
    for bx in (9, 35):
        c.fill_rect(bx, 4, bx + 3, 5, kr[1])
        c.fill_rect(bx, 2, bx + 3, 3, rd[3])
        c.set(bx + 1, 2, wh[6])
        c.set(bx + 2, 2, yl[5])
        c.set(bx + 1, 3, or_[4])

    # Bold Yellow Hazard Cabinet Frame (x=7..40, y=12..33)
    c.fill_rect(7, 12, 40, 33, kr[0])
    c.fill_rect(8, 12, 39, 32, yl[4])
    c.hline(8, 39, 12, yl[5])
    # Black reinforced corner bumper brackets
    for cx0, cy0 in ((8, 12), (37, 12), (8, 30), (37, 30)):
        c.fill_rect(cx0, cy0, cx0 + 2, cy0 + 2, kr[1])

    # Deep Royal-Blue LED Matrix Display Face (x=10..37, y=14..30)
    c.stroke_rect(10, 14, 37, 30, nv[0])
    for y in range(15, 30):
        for x in range(11, 37):
            # Subtle dark unlit LED socket grid texture on royal-blue panel
            is_socket = ((x - 12) % 2 == 0) and ((y - 16) % 2 == 0)
            c.set(x, y, nv[1] if is_socket else bl[2])

    # --- 3. Dazzling Bright Amber/Yellow Dot-Matrix Directional Right Arrow ('> ->') ---
    # Helper to light up a crisp LED lamp cluster at grid col (0..11), row (0..6)
    def light_led(gx: int, gy: int, bright: bool = True) -> None:
        px = 12 + gx * 2
        py = 16 + gy * 2
        # Warm orange outer halo on adjacent pixels if still blue
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            cur = c.get(px + ox, py + oy)
            if cur in (nv[1], bl[2]):
                c.set(px + ox, py + oy, or_[3] if bright else or_[2])
        c.set(px, py, wh[6] if bright else yl[4])
        c.set(px + 1, py, yl[5] if bright else yl[3])
        c.set(px, py + 1, yl[5] if bright else yl[3])
        c.set(px + 1, py + 1, or_[4] if bright else or_[3])

    # Left trailing chevron '>' (cols 1..3, rows 1..5)
    chevron_leds = [(1, 1), (2, 2), (3, 3), (2, 4), (1, 5)]
    for gx, gy in chevron_leds:
        light_led(gx, gy, bright=False)

    # Main bold glowing directional right-arrow '-->' (cols 4..11, rows 0..6)
    arrow_leds = [
        # Horizontal double-row shaft
        (5, 3), (6, 3), (7, 3), (8, 3), (9, 3),
        (5, 2), (6, 2), (7, 2), (8, 2),
        (5, 4), (6, 4), (7, 4), (8, 4),
        # Pointed arrowhead wings
        (8, 0), (9, 1), (10, 2), (11, 3), (10, 4), (9, 5), (8, 6),
        (7, 0), (8, 1), (9, 2), (10, 3), (9, 4), (8, 5), (7, 6),
    ]
    for gx, gy in arrow_leds:
        is_core = (gy == 3) or (gx >= 9 and 2 <= gy <= 4)
        light_led(gx, gy, bright=is_core)

    c.save("jp-j11-traffic-arrow-led")


# ==============================================================================
# 9. jp-j11-fire-hydrant-box (32x48, 2x3, Class A) — 일본 붉은 옥외 소화전 기둥함
# ==============================================================================
def gen_fire_hydrant_box() -> None:
    """
    Tall bright crimson Japanese street fire-hydrant standpipe and emergency
    alarm box topped with a round red indicator lamp.
    """
    c = Canvas(32, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 28, 46, pv[0], pv[1])

    # --- 1. Concrete Sidewalk Mounting Pad & Anchor Bolts (x=6..25, y=40..45) ---
    _draw_top_plane(c, 6, 40, 25, 43, cn[0], cn[2], cn[3], cn[4], cn[5], cn[1])
    c.fill_rect(6, 44, 25, 45, cn[0])
    c.hline(7, 24, 44, cn[2])
    c.set(8, 41, sl[2])
    c.set(23, 41, sl[2])

    # --- 2. Brass Side Standpipe Hose-Coupling Valve on Left (x=4..8, y=31..36) ---
    c.fill_rect(5, 32, 8, 35, kr[0])
    c.fill_rect(5, 32, 7, 34, yl[4])
    c.set(5, 32, yl[5])
    c.vline(4, 31, 35, sl[4])  # hex nozzle cap
    c.set(4, 31, sl[6])
    # Tiny retention chain hanging below cap
    c.set(5, 36, sl[3])
    c.set(6, 37, sl[3])
    c.set(7, 36, sl[3])

    # --- 3. Main Crimson Steel Hydrant & Alarm Cabinet (Class A Box, x=8..23, y=13..41) ---
    # Deep 5px 3/4 Crimson Cabinet Roof Plane (y=13..17) + 1px bevel (y=18) + 1px eave (y=19)
    _draw_top_plane(c, 8, 13, 23, 19, rd[0], rd[2], rd[3], rd[4], or_[4], mp[1])
    # Warm glow on roof center from top indicator beacon
    c.hline(13, 18, 15, or_[4])
    c.hline(14, 17, 16, yl[5])

    # Vertical Front Crimson Body (x=8..23, y=20..41)
    c.fill_rect(8, 20, 23, 41, rd[0])
    for y in range(20, 41):
        for x in range(9, 23):
            if x == 9:
                col = rd[4]
            elif x <= 18:
                col = rd[3]
            elif x <= 20:
                col = rd[2]
            else:
                col = mp[2]
            c.set(x, y, col)
    c.hline(9, 22, 40, mp[1])

    # Upper manual fire-alarm push-button transmitter roundel ('発信機', x=13..18, y=21..25)
    c.fill_rect(13, 21, 18, 25, wh[5])
    c.set(13, 21, rd[3])
    c.set(18, 21, rd[3])
    c.set(13, 25, rd[2])
    c.set(18, 25, rd[2])
    c.fill_rect(14, 22, 17, 24, cw[2])
    c.fill_rect(15, 22, 16, 23, rd[4])  # red alarm push button behind clear cover
    c.set(14, 22, wh[6])

    # Crisp White '消火栓' (Fire Hydrant) Identification Band (x=10..21, y=27..30)
    c.fill_rect(10, 27, 21, 30, wh[6])
    c.hline(10, 21, 30, cw[3])
    # Crisp red pixel kanji/hose emblem strokes across white band
    for kx in (11, 12, 15, 16, 18, 20):
        c.vline(kx, 28, 29, rd[3])
    c.set(14, 28, rd[3])
    c.set(19, 28, rd[3])

    # Lower recessed hose-cabinet door & chrome T-handle latch (x=10..21, y=32..39)
    c.stroke_rect(10, 32, 21, 39, mp[1])
    c.hline(11, 20, 32, rd[4])
    # Chrome door handle on right
    c.fill_rect(19, 34, 20, 36, sl[5])
    c.set(19, 34, wh[6])
    # Coiled hose icon window on cabinet door
    c.fill_rect(12, 34, 16, 37, mp[1])
    c.stroke_rect(13, 35, 15, 36, wh[5])

    # --- 4. Chrome Neck & Glowing Round Red Indicator Lamp (cx=15.5, cy=8.0) ---
    # Chrome lamp pedestal flange (x=13..18, y=11..13)
    c.fill_rect(13, 11, 18, 13, sl[1])
    c.hline(14, 17, 11, sl[6])
    c.hline(14, 17, 12, sl[4])

    # Glowing crimson round alarm beacon globe (x=11..20, y=4..11)
    cx, cy, r = 15.5, 7.5, 4.2
    for y in range(3, 12):
        for x in range(11, 21):
            d2 = ((x - cx) / r) ** 2 + ((y - cy) / (r * 0.92)) ** 2
            if d2 <= 1.0:
                if d2 > 0.72:
                    col = rd[0] if (x > cx or y > cy) else rd[2]
                else:
                    ld2 = ((x - 14.6) / 3.0) ** 2 + ((y - 6.6) / 2.8) ** 2
                    if ld2 < 0.18:
                        col = wh[6]
                    elif ld2 < 0.45:
                        col = yl[5]
                    elif ld2 < 0.85:
                        col = or_[4]
                    else:
                        col = rd[4]
                c.set(x, y, col)

    c.save("jp-j11-fire-hydrant-box")


# ==============================================================================
# 10. jp-j11-emergency-phone-bx (32x48, 2x3, Class A) — 도심 녹색 공중전화 부스
# ==============================================================================
def gen_emergency_phone_bx() -> None:
    """
    Classic Tokyo glass-walled urban telephone booth housing an iconic
    emerald-green Japanese payphone and glowing roof sign. STRICTLY NO PEOPLE.
    """
    c = Canvas(32, 48)
    kr = P["kuro"]
    sl = P["steel"]
    pv = P["pavement"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    gn = P["green"]
    md = P["midori"]
    yl = P["yellow"]
    rd = P["red"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 28, 46, pv[0], pv[1])

    # --- 1. Upper Illuminated Booth Roof Cap (Class A 3/4 Box, x=5..26, y=2..14) ---
    # Deep 5px 3/4 Brushed-Aluminum Roof Top (y=2..6) + 1px bevel (y=7) + 1px eave (y=8)
    _draw_top_plane(c, 5, 2, 26, 8, sl[0], sl[2], sl[4], sl[5], sl[6], sl[1])

    # Glowing backlit emerald-green '公衆電話 / TEL' roof sign fascia with crisp white lettering (x=6..25, y=8..14)
    c.fill_rect(6, 8, 25, 14, md[0])
    c.fill_rect(7, 9, 24, 13, gn[3])
    c.hline(7, 24, 9, gn[4])
    c.hline(7, 24, 13, gn[2])
    # White handset icon on left (x=8..9, y=10..12) + crisp 3x3 white 'TEL' with 1px green margin above & below
    c.set(8, 10, wh[6])
    c.set(8, 11, wh[5])
    c.set(9, 12, wh[6])
    # T (12..14), E (16..18), L (20..22) at y=10..12
    c.hline(12, 14, 10, wh[6])
    c.vline(13, 10, 12, wh[6])
    c.vline(16, 10, 12, wh[6])
    c.set(17, 10, wh[6])
    c.set(17, 11, wh[5])
    c.set(17, 12, wh[6])
    c.set(18, 10, wh[6])
    c.set(18, 12, wh[6])
    c.vline(20, 10, 12, wh[6])
    c.hline(20, 22, 12, wh[6])

    # --- 2. Glass-Walled Urban Booth Interior & Frame (x=6..25, y=14..44) ---
    c.fill_rect(6, 14, 25, 44, sl[0])

    # Interior backlit ceiling glow & glass backdrop (x=8..23, y=14..39)
    for y in range(14, 40):
        for x in range(8, 24):
            if y == 14:
                col = wh[5]  # bright ceiling fluorescent diffuser tube
            elif y <= 16:
                col = gl[5]
            elif y <= 27:
                col = gl[3] if x < 18 else gl[2]
            else:
                col = gl[2] if x < 18 else gl[1]
            c.set(x, y, col)

    # Rear interior vertical aluminum corner mullions visible through glass (3/4 inner depth!)
    c.vline(9, 15, 39, gl[4])
    c.vline(22, 15, 39, gl[1])

    # --- 3. Inside Booth: Stainless Shelf, Yellow Directory & Iconic Emerald-Green Payphone ---
    # Stainless steel counter shelf spanning booth interior (x=9..22, y=27..28)
    c.hline(9, 22, 27, sl[6])
    c.hline(9, 22, 28, sl[3])
    # Yellow Tokyo phonebook directory tucked in lower wire rack (x=17..21, y=29..32)
    c.fill_rect(17, 29, 21, 32, yl[4])
    c.hline(17, 21, 29, yl[5])
    c.vline(17, 29, 32, rd[3])  # spine accent

    # Iconic NTT Emerald-Green Japanese Public Payphone (x=10..18, y=17..26)
    # 3/4 green top bezel of payphone (y=17..18) + angled front face (y=19..26)
    c.fill_rect(10, 17, 18, 26, md[0])
    c.hline(11, 17, 17, gn[5])
    c.fill_rect(11, 18, 17, 25, gn[3])
    c.vline(12, 18, 25, gn[4])
    # Black handset cradled vertically on left side (x=10..11, y=18..24) + coiled cord
    c.fill_rect(10, 18, 11, 19, kr[2])
    c.vline(10, 20, 22, kr[1])
    c.fill_rect(10, 23, 11, 24, kr[2])
    c.set(10, 25, kr[0])
    c.set(11, 26, kr[0])
    # Glowing LCD display, red emergency call button (110/119!), silver keypad & coin/card slots
    c.fill_rect(13, 19, 16, 20, gn[5])
    c.set(13, 21, rd[4])  # red emergency SOS free-call button!
    c.fill_rect(14, 21, 16, 23, sl[5])
    c.set(15, 22, cw[5])
    c.set(17, 20, yl[4])  # 10/100 yen coin slot
    c.hline(13, 15, 24, kr[1])  # green telephone card slot

    # --- 4. Foreground Glass Door Frame, Transom Rail, Handle & Specular Glints ---
    # Brushed aluminum vertical outer mullions (x=6..7 and x=24..25)
    for mx in (6, 24):
        c.vline(mx, 14, 43, sl[0])
        c.vline(mx + 1 if mx == 6 else mx, 14, 43, sl[5] if mx == 6 else sl[3])
    c.vline(7, 14, 43, sl[5])
    c.vline(24, 14, 43, sl[4])
    c.vline(25, 14, 43, sl[0])

    # Inner glass door stile & horizontal mid-rail (y=29) + red warning stripe decal
    c.hline(8, 23, 29, sl[5])
    c.hline(8, 23, 30, rd[3])  # classic red/white glass safety band on Japanese phone booths!
    # Vertical chrome door pull handle on right side of glass door (x=21..22, y=23..27)
    c.vline(21, 23, 27, sl[6])
    c.set(22, 23, sl[3])
    c.set(22, 27, sl[3])

    # Crisp diagonal glass door specular highlight streaks (over lower & upper glass)
    c.line(9, 18, 12, 15, wh[6])
    c.line(9, 36, 14, 31, gl[6])
    c.line(12, 38, 16, 34, gl[5])
    c.line(18, 38, 21, 35, gl[5])

    # Brushed-aluminum lower booth kickplate & threshold sill (x=6..25, y=40..44)
    c.fill_rect(7, 40, 24, 43, sl[4])
    c.hline(7, 24, 40, sl[6])
    c.hline(7, 24, 42, sl[3])
    c.hline(6, 25, 43, sl[2])
    c.hline(6, 25, 44, sl[0])

    c.save("jp-j11-emergency-phone-bx")


ITEMS = [
    ("jp-j11-koban-red-lamp", 2, 3, "A"),
    ("jp-j11-koban-desk-radio", 4, 2, "B"),
    ("jp-j11-koban-wanted-brd", 3, 2, "A"),
    ("jp-j11-koban-patrol-bike", 3, 2, "B"),
    ("jp-j11-police-tape-barr", 4, 2, "B"),
    ("jp-j11-night-roadwork-lt", 3, 3, "A"),
    ("jp-j11-roadwork-cone-bar", 3, 2, "B"),
    ("jp-j11-traffic-arrow-led", 3, 3, "A"),
    ("jp-j11-fire-hydrant-box", 2, 3, "A"),
    ("jp-j11-emergency-phone-bx", 2, 3, "A"),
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
        "J11 Tokyo Koban, Public Safety & Night Roadwork - Batch j11_b05 (4x QA + 1x | fable-city.json)",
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
    gen_koban_red_lamp()
    gen_koban_desk_radio()
    gen_koban_wanted_brd()
    gen_koban_patrol_bike()
    gen_police_tape_barr()
    gen_night_roadwork_lt()
    gen_roadwork_cone_bar()
    gen_traffic_arrow_led()
    gen_fire_hydrant_box()
    gen_emergency_phone_bx()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
