#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b02
(신주쿠 가부키초·네온 골목·환락가 간판 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned street arches, storefronts, club boards & alley props!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B/C physical depth rules)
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

    def fill_ring(
        self,
        cx: float,
        cy: float,
        r_out: float,
        r_in: float,
        c: RGBA,
    ) -> None:
        x_min = int(cx - r_out - 1)
        x_max = int(cx + r_out + 1)
        y_min = int(cy - r_out - 1)
        y_max = int(cy + r_out + 1)
        ro2 = r_out * r_out
        ri2 = r_in * r_in
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = x - cx
                dy = y - cy
                d2 = dx * dx + dy * dy
                if ri2 <= d2 <= ro2:
                    self.set(x, y, c)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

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
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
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
# 1. jp-j11-kabuki-neon-arch (64x48, 4x3, Class A)
# Iconic glowing crimson-red illuminated Shinjuku entertainment-district overhead
# street archway with bright white glowing characters. Open walkthrough center, NO people!
# ==============================================================================
def gen_kabuki_neon_arch() -> None:
    c = Canvas(64, 48)
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    pk = P["pink"]

    # 1. Separate Ground Contact Shadows under Left & Right Pillars ONLY
    #    (keeps x=15..48, y=22..47 100% open walkthrough transparent!)
    c.shadow_rect(2, 43, 14, 46, pv[0], pv[1])
    c.shadow_rect(49, 43, 61, 46, pv[0], pv[1])

    # 2. Textbook Class A Stepped 3/4 Overhead Archway Roof Crown
    # Upper central crest housing top plane (x=13..50, y=1..6, 6px deep!)
    _draw_top_plane(c, 13, 1, 50, 6, mp[0], rd[2], rd[3], rd[4], or_[5], mp[0])
    # Dark-steel transformer / floodlight bar mounted along center of upper roof plane
    c.fill_rect(20, 2, 43, 4, kr[2])
    c.hline(21, 42, 2, st[4])
    for lx in (23, 31, 40):
        c.set(lx, 3, yl[5])

    # Left & Right Shoulder Wing Top Planes (x=3..13 and x=50..60, y=4..9, 6px deep!)
    _draw_top_plane(c, 3, 4, 14, 9, mp[0], rd[2], rd[3], rd[4], or_[5], mp[0])
    _draw_top_plane(c, 49, 4, 60, 9, mp[0], rd[1], rd[2], rd[3], rd[5], mp[0])

    # 3. Iconic Kabukicho Ichibangai Illuminated Crimson Neon Header Span
    # Main crimson steel lightbox body: stepped crown (x=13..50, y=7..20) + side wings (x=3..60, y=10..20)
    c.fill_rect(3, 10, 60, 20, mp[2])
    c.fill_rect(13, 7, 50, 20, mp[2])
    # Outer dark crimson-iron silhouette border
    c.hline(13, 50, 7, mp[0])
    c.vline(13, 7, 10, mp[0])
    c.vline(50, 7, 10, mp[0])
    c.vline(3, 10, 20, mp[0])
    c.vline(60, 10, 20, mp[0])

    # Double Glowing Neon Border Tubes (Outer bright crimson-orange + inner white-gold neon tube!)
    # Outer neon tube ring
    c.hline(14, 49, 8, rd[5])
    c.hline(4, 14, 10, rd[5])
    c.hline(49, 59, 10, rd[5])
    c.vline(4, 10, 19, rd[5])
    c.vline(59, 10, 19, rd[5])
    # Inner bright white/amber chasing neon border around central calligraphy bay
    c.stroke_rect(15, 9, 48, 18, yl[5])
    for bx in range(16, 48, 3):
        c.set(bx, 9, wh[6])
        c.set(bx, 18, wh[6])
    # Deep glowing crimson acrylic face inside calligraphy bay (x=16..47, y=10..17)
    c.fill_rect(16, 10, 47, 17, rd[2])
    c.hline(16, 47, 10, rd[3])

    # Side Wing Curved Neon Stripes (Left x=5..14, Right x=49..58, y=11..18)
    for wy, wcol in ((12, wh[6]), (14, yl[5]), (16, rd[5])):
        c.hline(6, 13, wy, wcol)
        c.hline(50, 57, wy, wcol)
    c.vline(6, 12, 16, wh[6])
    c.vline(57, 12, 16, wh[6])

    # 5 Bold Glowing White Pixel Kanji Characters ("歌舞伎町一" motif, x=18..45, y=11..16)
    # Warm red-orange neon halo behind characters first
    kanji_slots = [18, 24, 30, 36, 42]
    for kx in kanji_slots:
        c.fill_rect(kx, 11, kx + 4, 16, rd[4])
    # Character 1 (x=18..21): stylized "歌"
    c.hline(18, 21, 11, wh[6])
    c.fill_rect(18, 13, 19, 14, wh[6])
    c.vline(21, 11, 16, wh[6])
    c.set(20, 16, yl[5])
    # Character 2 (x=24..27): stylized "舞"
    c.hline(24, 27, 11, wh[6])
    c.hline(24, 27, 13, wh[6])
    c.vline(25, 11, 16, wh[6])
    c.vline(27, 12, 16, wh[6])
    c.hline(24, 27, 15, yl[5])
    # Character 3 (x=30..33): stylized "伎"
    c.vline(30, 11, 16, wh[6])
    c.hline(31, 33, 12, wh[6])
    c.vline(32, 11, 14, wh[6])
    c.set(31, 15, wh[6])
    c.set(33, 16, wh[6])
    # Character 4 (x=36..39): stylized "町"
    c.stroke_rect(36, 11, 37, 15, wh[6])
    c.hline(38, 39, 12, wh[6])
    c.vline(39, 12, 16, wh[6])
    # Character 5 (x=42..45): stylized "街" / "一"
    c.vline(42, 11, 16, wh[6])
    c.hline(43, 45, 12, wh[6])
    c.hline(43, 45, 14, yl[5])
    c.vline(44, 11, 16, wh[6])

    # Curved Arch Underside Span & Warm Downlights over Open Walkthrough (x=14..49, y=19..22)
    c.hline(14, 49, 19, rd[4])
    c.hline(14, 49, 20, mp[0])
    # Arched gusset corners connecting beam to pillars (x=14..17 and x=46..49)
    c.hline(14, 17, 21, mp[1])
    c.hline(14, 15, 22, mp[0])
    c.hline(46, 49, 21, mp[1])
    c.hline(48, 49, 22, mp[0])
    # Glowing warm ceiling downlight bulbs under arch soffit
    for dx in (20, 28, 35, 43):
        c.hline(dx, dx + 1, 20, yl[5])

    # 4. Twin Illuminated Crimson & Steel Vertical Street Pillars (Left x=4..13, Right x=50..59, y=20..44)
    for px1, px2, is_left in ((4, 13, True), (50, 59, False)):
        c.fill_rect(px1, 20, px2, 38, mp[2])
        c.vline(px1, 20, 38, mp[0])
        c.vline(px2, 20, 38, mp[0])
        # Sunlit left bevel & glowing vertical neon tubes down each pillar
        c.vline(px1 + 1, 20, 38, rd[4] if is_left else rd[3])
        c.vline(px1 + 2, 21, 37, wh[6])   # crisp white vertical neon tube
        c.vline(px2 - 2, 21, 37, rd[5])   # crimson-pink neon tube
        # Illuminated vertical district sub-sign plaque inside pillar (px1+4..px2-3, y=22..36)
        c.fill_rect(px1 + 3, 22, px2 - 3, 36, rd[3])
        c.stroke_rect(px1 + 3, 22, px2 - 3, 36, yl[4])
        for ty in (24, 27, 30, 33):
            c.hline(px1 + 4, px2 - 4, ty, wh[6] if ty != 30 else yl[5])

        # Heavy 3/4 Brushed Concrete & Dark-Steel Sidewalk Plinth Base (px1-1..px2+1, y=39..44)
        c.hline(px1 - 1, px2 + 1, 39, cn[5] if is_left else cn[4])  # 3/4 top plinth bevel
        c.hline(px1 - 1, px2 + 1, 40, cn[3])
        c.fill_rect(px1 - 1, 41, px2 + 1, 44, kr[2])
        c.stroke_rect(px1 - 1, 39, px2 + 1, 44, kr[0])
        c.hline(px1, px2, 39, st[5] if is_left else st[4])
        # Gold reflective bumper band on plinth
        c.hline(px1 + 1, px2 - 1, 42, yl[4])

    c.save("jp-j11-kabuki-neon-arch")


# ==============================================================================
# 2. jp-j11-neon-sign-tower-r (32x64, 2x4, Class A)
# Tall stacked vertical Shinjuku night-district projecting neon sign tower
# glowing crimson, amber and white with bold stylized typography.
# ==============================================================================
def gen_neon_sign_tower_r() -> None:
    c = Canvas(32, 64)
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cr = P["cream"]
    ink = P["ink"]

    # 1. Ground contact shadow under sidewalk sign pylon (x=3..28, y=59..62)
    c.shadow_rect(3, 59, 28, 62, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Dark-Steel Roof Cap & Neon Transformer Housing (x=5..26, y=2..8, 7px deep!)
    _draw_top_plane(c, 5, 2, 26, 8, kr[0], kr[1], kr[2], kr[3], st[4], kr[0])
    # Twin crimson/amber top beacon dome lamps mounted on roof plane
    c.fill_rect(8, 3, 11, 5, rd[4])
    c.hline(9, 10, 3, wh[6])
    c.fill_rect(20, 3, 23, 5, or_[4])
    c.hline(21, 22, 3, yl[5])

    # 3. Heavy Vertical Steel Pylon Frame & Glowing Red-Gold Side Fin Tubes (x=4..27, y=9..54)
    c.fill_rect(5, 9, 26, 54, kr[1])
    c.vline(5, 9, 54, kr[0])
    c.vline(26, 9, 54, kr[0])
    c.vline(6, 9, 54, kr[3])
    # Protruding neon-crimson & amber side bumper tubes on outer brackets (x=3..4 and x=27..28)
    for by in (12, 22, 32, 42, 50):
        c.hline(3, 4, by, st[3])
        c.hline(27, 28, by, st[2])
    c.vline(3, 11, 51, rd[5])
    c.vline(28, 11, 51, or_[4])
    for ny in range(13, 51, 6):
        c.set(3, ny, yl[5])
        c.set(28, ny, yl[5])

    # --- TIER 1 (y=10..20): Tall Vertical Crimson Marquee Sign ("新宿一番 / BAR") ---
    c.hline(7, 24, 10, yl[5])  # 3/4 top rim highlight
    c.fill_rect(7, 11, 24, 20, rd[3])
    c.stroke_rect(7, 11, 24, 20, yl[4])
    c.stroke_rect(8, 12, 23, 19, rd[2])
    # Glowing golden star crest on left + bold white vertical/block typography
    c.fill_rect(9, 13, 12, 16, yl[5])
    c.set(10, 14, wh[6])
    c.hline(9, 12, 18, or_[5])
    for tx in (14, 16, 18, 20, 22):
        c.vline(tx, 13, 18, wh[6] if tx in (14, 18, 22) else yl[5])
    c.hline(14, 22, 15, wh[6])

    # --- TIER 2 (y=22..29): Warm Amber-Gold Izakaya / Yakiniku Lightbox ---
    c.hline(7, 24, 22, wh[6])
    c.fill_rect(7, 23, 24, 29, yl[5])
    c.stroke_rect(7, 23, 24, 29, or_[3])
    # Crimson "5F" floor badge + dark crimson bold kanji strokes & flame icon
    c.fill_rect(8, 24, 10, 28, rd[3])
    c.set(9, 25, wh[6])
    c.set(9, 27, yl[5])
    # Flame / grill emblem (x=12..14)
    c.fill_rect(12, 25, 14, 27, rd[4])
    c.set(13, 24, or_[4])
    c.set(13, 26, yl[5])
    for tx in (16, 18, 20, 22):
        c.vline(tx, 24, 27, mp[1] if tx != 20 else rd[3])
    c.hline(16, 22, 26, mp[1])

    # --- TIER 3 (y=31..39): Deep Night Box with Glowing Crimson & White Neon Script ---
    c.hline(7, 24, 31, rd[5])
    c.fill_rect(7, 32, 24, 39, ink[0])
    c.stroke_rect(7, 32, 24, 39, rd[4])
    # Glowing amber goblet / crown icon on left (x=9..12, y=33..37)
    c.hline(9, 12, 34, yl[5])
    c.fill_rect(10, 35, 11, 36, or_[5])
    c.hline(9, 12, 37, yl[4])
    c.set(10, 33, wh[6])
    # Stylized neon tube script in bright white & hot red
    c.line(14, 37, 16, 33, rd[5])
    c.line(16, 33, 18, 37, wh[6])
    c.vline(20, 33, 37, yl[5])
    c.hline(20, 22, 33, wh[6])
    c.hline(20, 22, 35, rd[5])

    # --- TIER 4 (y=41..47): Crisp Cream-White Backlit Acrylic Ramen / Karaoke Sign ---
    c.hline(7, 24, 41, wh[6])
    c.fill_rect(7, 42, 24, 47, cr[6])
    c.stroke_rect(7, 42, 24, 47, rd[3])
    c.fill_rect(8, 43, 11, 46, or_[4])
    c.set(9, 44, wh[6])
    c.set(10, 45, yl[5])
    for tx in (13, 15, 17, 19, 22):
        c.vline(tx, 43, 45, rd[3] if tx != 19 else mp[1])
    c.hline(13, 21, 44, rd[4])

    # --- TIER 5 (y=49..53): Crimson & Gold Street Entry Arrow Sign ("1F ->") ---
    c.fill_rect(7, 49, 24, 53, mp[2])
    c.stroke_rect(7, 49, 24, 53, or_[4])
    c.hline(9, 15, 51, wh[6])
    c.set(10, 50, wh[6])
    c.set(13, 50, yl[5])
    # Bright yellow right-pointing arrow
    c.hline(18, 22, 51, yl[5])
    c.set(21, 50, yl[5])
    c.set(21, 52, yl[5])

    # 4. Heavy 3/4 Concrete & Brushed Steel Sidewalk Pylon Plinth Base (x=4..27, y=54..60)
    c.hline(4, 27, 54, cn[5])  # 3/4 sunlit plinth top bevel
    c.hline(4, 27, 55, cn[3])
    c.fill_rect(4, 56, 27, 60, kr[2])
    c.stroke_rect(4, 54, 27, 60, kr[0])
    c.vline(5, 55, 59, kr[4])
    # Steel power switch box & red warning lamp
    c.fill_rect(18, 56, 23, 59, st[3])
    c.stroke_rect(18, 56, 23, 59, kr[0])
    c.set(20, 57, rd[5])
    # Anchor bolt footplates
    c.fill_rect(6, 59, 8, 60, st[4])
    c.fill_rect(23, 59, 25, 60, st[3])

    c.save("jp-j11-neon-sign-tower-r")


# ==============================================================================
# 3. jp-j11-neon-sign-tower-b (32x64, 2x4, Class A)
# Tall stacked vertical Shinjuku night-district projecting neon sign tower
# glowing electric cyan, magenta and purple.
# ==============================================================================
def gen_neon_sign_tower_b() -> None:
    c = Canvas(32, 64)
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    pv = P["pavement"]
    tl = P["teal"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    ink = P["ink"]

    # 1. Ground contact shadow under projecting mast pylon (x=3..28, y=59..62)
    c.shadow_rect(3, 59, 28, 62, pv[0], pv[1])

    # 2. Asymmetric Shinjuku Projecting Mast Architecture!
    # Left heavy vertical steel structural column (x=4..8, y=3..55) with 3/4 top cap (y=2..6)
    _draw_top_plane(c, 4, 2, 9, 6, kr[0], kr[2], kr[3], st[4], st[6], kr[0])
    c.fill_rect(4, 7, 8, 55, kr[2])
    c.vline(4, 7, 55, kr[0])
    c.vline(5, 7, 55, st[4])  # sunlit cylindrical steel mast edge
    c.vline(7, 7, 55, kr[1])
    c.vline(8, 7, 55, kr[0])

    # Textbook Class A 3/4 Top Sign Rack Canopy Box (x=9..27, y=2..8, 7px deep!)
    _draw_top_plane(c, 9, 2, 27, 8, nv[0], nv[1], nv[2], nv[3], gl[5], nv[0])
    # Cyan & magenta LED power driver bar on top plane
    c.fill_rect(12, 3, 24, 5, kr[1])
    c.hline(13, 18, 4, tl[5])
    c.hline(19, 23, 4, pk[5])

    # Dark steel rear rack backing behind projecting neon boxes (x=9..26, y=9..54)
    c.fill_rect(9, 9, 26, 54, ink[0])
    # Right outer decorative electric-cyan & magenta neon fin tube (x=27..28, y=10..52)
    for by in (12, 23, 33, 43, 51):
        c.hline(26, 28, by, st[3])
    c.vline(28, 10, 31, tl[5])
    c.vline(28, 32, 52, pk[5])
    c.set(28, 10, wh[6])
    c.set(28, 32, wh[6])

    # --- BOX 1 (x=10..26, y=10..19): Cyber Night Lounge Sign (Cyan + Magenta Moon Emblem) ---
    c.hline(10, 26, 10, gl[6])  # 3/4 top rim highlight
    c.fill_rect(10, 11, 26, 19, nv[0])
    c.stroke_rect(10, 11, 26, 19, tl[4])
    c.hline(11, 25, 18, pk[4])
    # Glowing crescent moon & star emblem (x=12..15, y=13..17)
    c.vline(12, 13, 17, tl[5])
    c.set(13, 13, gl[6])
    c.set(13, 17, tl[5])
    c.set(15, 14, pk[5])
    # Bold glowing white & cyan katakana bars
    for tx in (17, 19, 21, 24):
        c.vline(tx, 13, 17, wh[6] if tx in (17, 21) else pk[5])
    c.hline(17, 24, 15, gl[5])

    # --- BOX 2 (x=10..26, y=21..28): Vivid Magenta-Pink Club Lightbox ---
    c.hline(10, 26, 21, pk[5])
    c.fill_rect(10, 22, 26, 28, pk[2])
    c.stroke_rect(10, 22, 26, 28, pk[5])
    # Cyan "4F" badge + glowing white cocktail/music note & script
    c.fill_rect(11, 23, 13, 27, nv[1])
    c.set(12, 24, tl[5])
    c.set(12, 26, wh[6])
    for tx in (15, 17, 20, 22, 24):
        c.vline(tx, 23, 26, wh[6] if tx % 2 == 1 else gl[6])
    c.hline(15, 18, 24, wh[6])

    # --- BOX 3 (x=10..26, y=30..38): Deep Royal Purple-Navy Vertical Neon Tube Sign ---
    c.hline(10, 26, 30, tl[5])
    c.fill_rect(10, 31, 26, 38, ink[1])
    c.stroke_rect(10, 31, 26, 38, nv[4])
    # Vertical electric cyan & hot pink neon equalizer / tube bars + white lettering
    c.vline(12, 32, 36, tl[5])
    c.vline(14, 33, 37, pk[5])
    c.vline(16, 32, 37, gl[6])
    for ty in (32, 34, 36):
        c.hline(18, 24, ty, wh[6] if ty != 34 else tl[5])

    # --- BOX 4 (x=10..26, y=40..46): Electric Cyan Backlit Acrylic Sign ---
    c.hline(10, 26, 40, wh[6])
    c.fill_rect(10, 41, 26, 46, gl[5])
    c.stroke_rect(10, 41, 26, 46, bl[3])
    # Deep navy diamond emblem + crisp navy/purple characters
    c.fill_rect(12, 43, 14, 44, nv[1])
    c.set(13, 42, pk[3])
    c.set(13, 45, nv[1])
    for tx in (16, 18, 20, 23, 24):
        c.vline(tx, 42, 45, nv[0] if tx != 20 else pk[2])

    # --- BOX 5 (x=10..26, y=48..53): B1F Underground Live/Bar Neon Sign ---
    c.fill_rect(10, 48, 26, 53, nv[1])
    c.stroke_rect(10, 48, 26, 53, pk[4])
    c.hline(12, 18, 50, gl[6])
    c.set(12, 51, wh[6])
    c.set(16, 51, pk[5])
    # Glowing cyan down-left arrow ("B1")
    c.vline(22, 49, 52, tl[5])
    c.hline(21, 23, 51, wh[6])

    # 4. Heavy 3/4 Dark-Steel & Concrete Street Pedestal Base (x=4..27, y=55..60)
    c.hline(4, 27, 55, cw[4])  # 3/4 top plinth bevel
    c.hline(4, 27, 56, st[3])
    c.fill_rect(4, 57, 27, 60, kr[1])
    c.stroke_rect(4, 55, 27, 60, kr[0])
    # Neon-blue status LED & steel conduit junction on base
    c.fill_rect(9, 57, 14, 59, st[3])
    c.set(11, 58, tl[5])
    c.fill_rect(21, 58, 24, 60, st[4])

    c.save("jp-j11-neon-sign-tower-b")


# ==============================================================================
# 4. jp-j11-golden-gai-facade (64x48, 4x3, Class A)
# Atmospheric Shinjuku Golden-Gai weathered dark-wood micro-bar storefront
# with glowing amber transom lamp, hand-painted menu and tiny door. NO people!
# ==============================================================================
def gen_golden_gai_facade() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ib = P["ibushi"]
    kr = P["kuro"]
    st = P["steel"]
    stn = P["stone"]
    pv = P["pavement"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cr = P["cream"]
    nv = P["navy"]
    tl = P["teal"]
    wh = P["white"]
    fl = P["foliage"]

    # 1. Ground contact shadow under micro-bar storefront threshold (x=2..61, y=43..46)
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Weathered Corrugated Tin & Dark-Timber Pent Awning Roof (x=2..61, y=2..10, 9px deep!)
    # Upper dark-wood wall beam behind pent roof (x=3..60, y=2..4)
    _draw_top_plane(c, 3, 1, 60, 5, dw[0], dw[2], wd[2], wd[3], cd[3], dw[0], grain=True)
    # Sloping 3/4 corrugated tin-and-wood pent awning (x=2..61, y=5..10)
    for y in range(5, 9):
        for x in range(2, 62):
            if x in (2, 61) or y == 5:
                c.set(x, y, kr[0])
            else:
                rib = (x - 3) % 4
                sunlit = (x + (y - 5) * 3) < 44
                if rib == 0:
                    col = ib[4] if sunlit else ib[3]
                elif rib == 2:
                    col = ib[1]
                else:
                    col = ib[3] if sunlit else ib[2]
                # Subtle rust patches on aged Golden-Gai tin awning
                if ((x * 7 + y * 11) % 23) == 0:
                    col = wd[3] if sunlit else wd[2]
                c.set(x, y, col)
    # 1px crisp front awning drip-edge highlight at y=9 + deep overhang shadow at y=10
    c.set(2, 9, kr[0])
    c.set(61, 9, kr[0])
    for x in range(3, 61):
        c.set(x, 9, ib[5] if (x - 3) % 4 == 0 else ib[3])
    c.hline(2, 61, 10, dw[0])

    # 3. Weathered Dark-Wood Micro-Bar Wall Cladding (x=3..60, y=11..42)
    c.fill_rect(3, 11, 60, 42, dw[2])
    c.vline(3, 11, 42, dw[0])
    c.vline(60, 11, 42, dw[0])
    # Vertical aged cedar board seams & subtle wood grain texture
    for bx in range(4, 60):
        if bx % 4 == 0:
            c.vline(bx, 11, 42, dw[1])
        elif bx % 4 == 1:
            c.vline(bx, 12, 41, dw[3] if bx < 42 else dw[2])
            if bx % 8 == 1:
                c.set(bx, 16 + (bx % 7), wd[2])
                c.set(bx, 29 + (bx % 5), wd[2])

    # Heavy left & right structural timber posts
    c.fill_rect(3, 11, 6, 42, dw[1])
    c.vline(4, 11, 42, dw[3])
    c.fill_rect(57, 11, 60, 42, dw[1])
    c.vline(58, 11, 42, dw[2])

    # --- LEFT BAY (x=7..22): Exposed Electric Meter, Conduit Pipes, Retro Posters & Hand-Painted Menu ---
    # Exposed steel electrical conduit pipe & vintage round glass watt-hour meter (x=7..11, y=11..26)
    c.vline(8, 11, 41, st[3])
    c.vline(9, 11, 41, kr[1])
    c.fill_rect(7, 14, 11, 19, st[2])
    c.stroke_rect(7, 14, 11, 19, kr[0])
    c.fill_rect(8, 15, 10, 17, ib[5])  # glass meter dial
    c.set(9, 16, kr[1])

    # Two nostalgic Showa tin beer/whisky posters (x=13..21, y=13..24)
    # Top retro amber/red beer poster
    c.fill_rect(13, 13, 21, 18, rd[3])
    c.stroke_rect(13, 13, 21, 18, cr[4])
    c.fill_rect(14, 14, 16, 17, yl[5])  # foamy beer mug motif
    c.hline(14, 16, 14, wh[6])
    c.hline(18, 20, 15, wh[6])
    c.hline(18, 20, 16, yl[4])
    # Lower vintage teal/cream highball poster
    c.fill_rect(14, 20, 21, 24, tl[2])
    c.stroke_rect(14, 20, 21, 24, yl[4])
    c.hline(15, 20, 21, yl[5])
    c.hline(15, 19, 22, wh[6])

    # Hand-Painted Wooden Daily Menu Plaque ("本日のおすすめ", x=11..21, y=26..38)
    c.fill_rect(11, 26, 21, 38, cd[2])
    c.stroke_rect(11, 26, 21, 38, dw[0])
    c.fill_rect(12, 27, 20, 37, cr[5])
    c.hline(13, 19, 28, rd[3])  # red header brush stroke
    # Vertical hand-brushed Japanese menu columns + red price dots
    for mx in (13, 15, 17, 19):
        c.vline(mx, 30, 34, dw[1])
        c.set(mx, 36, rd[3])

    # --- CENTER BAY (x=23..44): Glowing Amber Transom Signboard + Tiny Sliding Lattice Bar Door ---
    # Glowing Warm Amber Backlit Transom Signboard (x=21..45, y=11..17)
    c.fill_rect(21, 11, 45, 17, dw[0])
    c.fill_rect(22, 12, 44, 16, yl[4])
    c.fill_rect(23, 12, 43, 15, yl[5])  # bright warm backlit core
    c.hline(23, 43, 12, wh[6])
    c.hline(22, 44, 16, or_[4])
    # Nostalgic hand-lettered bar name strokes across glowing amber transom
    for sx in (25, 27, 30, 33, 36, 39, 41):
        c.vline(sx, 13, 15, dw[1] if sx != 25 else rd[3])
    c.hline(29, 31, 14, dw[1])
    c.hline(35, 37, 14, dw[1])

    # Tiny Low Wooden Sliding Lattice Micro-Bar Doorway (x=23..43, y=18..42 — Golden-Gai signature cramped door!)
    c.fill_rect(23, 18, 43, 42, dw[0])  # deep door frame
    c.fill_rect(24, 19, 42, 42, wd[2])  # cedar door leaf
    c.vline(24, 19, 42, wd[4])
    c.vline(33, 19, 42, dw[1])  # sliding double-panel center stile

    # Frosted Amber-Lit Glass Lattice Panes visible below noren (y=28..35 — warm interior glow, ZERO people!)
    for px1, px2 in ((26, 31), (35, 40)):
        c.fill_rect(px1, 28, px2, 35, or_[4])
        c.fill_rect(px1 + 1, 29, px2 - 1, 33, yl[5])
        # Wooden lattice muntin crossbars
        c.vline((px1 + px2) // 2, 28, 35, dw[1])
        c.hline(px1, px2, 31, dw[1])
    # Lower solid cedar kick panels (y=37..41)
    c.fill_rect(26, 37, 31, 41, dw[3])
    c.fill_rect(35, 37, 40, 41, dw[3])
    # Worn brass vertical sliding door pull handle on right stile (x=41, y=31..34)
    c.vline(41, 31, 34, yl[4])
    c.set(41, 31, wh[6])

    # Classic Indigo 3-Split Noren Curtain Hanging Across Upper Doorway (x=24..42, y=19..28)
    c.hline(24, 42, 19, cd[4])  # bamboo noren rod
    for nx1, nx2 in ((25, 29), (31, 35), (37, 41)):
        c.fill_rect(nx1, 20, nx2, 28, nv[2])
        c.vline(nx1, 20, 28, nv[3])
        c.hline(nx1, nx2, 28, nv[1])
        # Crisp white dyed bar crest / circle mon on each noren panel
        c.fill_rect(nx1 + 1, 22, nx1 + 3, 25, nv[1])
        c.hline(nx1 + 1, nx1 + 3, 23, wh[6])
        c.vline(nx1 + 2, 22, 25, wh[6])

    # --- RIGHT BAY (x=45..58): Glowing Akachochin Red Lantern, Small Barred Window & Sake Crate ---
    # Small high amber-lit barred bar window (x=47..56, y=14..22)
    c.fill_rect(47, 14, 56, 22, dw[0])
    c.fill_rect(48, 15, 55, 21, or_[3])
    c.fill_rect(49, 15, 53, 19, yl[4])
    for wx in (50, 52, 54):
        c.vline(wx, 15, 21, dw[1])

    # Hanging Warm Red Izakaya Akachochin Lantern on Hook (x=46..52, y=22..33)
    c.hline(45, 49, 22, kr[2])  # iron wall bracket arm
    c.hline(47, 51, 23, kr[1])  # 3/4 top lacquer lantern cap
    c.hline(48, 50, 23, kr[3])
    c.fill_ellipse(49.0, 27.5, 3.2, 4.0, rd[3])
    c.fill_rect(47, 25, 50, 29, rd[4])
    c.fill_rect(48, 26, 49, 28, yl[5])  # glowing inner candle core
    c.vline(49, 25, 29, dw[0])          # black kanji stroke on lantern
    c.hline(47, 51, 31, kr[1])          # bottom cap
    c.set(49, 32, yl[4])

    # Stacked Wooden Sake / Beer Bottle Crate & Tiny Potted Alley Shrub at Right Corner (x=46..57, y=34..43)
    _draw_top_plane(c, 46, 34, 56, 38, wd[0], wd[2], cd[3], cd[4], cd[5], wd[0])
    # Amber glass bottle tops peeking inside crate top plane
    for bx in (48, 51, 54):
        c.set(bx, 35, or_[4])
        c.set(bx, 34, yl[5])
    c.fill_rect(46, 39, 56, 43, cd[2])
    c.stroke_rect(46, 38, 56, 43, wd[0])
    c.hline(47, 55, 40, wd[1])  # slatted crate gap

    # Small ceramic pot with green alley fern on left doorstep (x=7..12, y=37..43)
    c.fill_rect(8, 36, 11, 39, fl[3])
    c.set(7, 37, fl[4])
    c.set(9, 35, fl[5])
    c.set(12, 37, fl[2])
    c.fill_rect(8, 40, 11, 43, P["brick"][3])
    c.hline(8, 11, 40, P["brick"][5])

    # 4. Weathered Flagstone Threshold Step Across Storefront Base (x=3..60, y=42..44)
    c.hline(3, 45, 42, stn[5])  # 3/4 top stone step highlight
    c.fill_rect(3, 43, 45, 44, stn[2])
    c.vline(23, 42, 44, stn[4])
    c.vline(43, 42, 44, stn[1])

    c.save("jp-j11-golden-gai-facade")


# ==============================================================================
# 5. jp-j11-host-club-board (48x48, 3x3, Class A)
# Glitzy gold-and-purple illuminated Shinjuku nightlife club signboard displaying
# stylized crown emblems, champagne icons and neon borders. NO people!
# ==============================================================================
def gen_host_club_board() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under glitzy freestanding club board (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Ornate Black-and-Gold Canopy Crown (x=3..44, y=3..9, 7px deep!)
    _draw_top_plane(c, 3, 3, 44, 9, kr[0], ink[1], nv[1], nv[2], yl[5], kr[0])
    # Gold filigree trim Frame on top plane + Raised 3D Golden Crown Crest Ornament (x=18..29, y=1..6)
    c.stroke_rect(5, 4, 42, 7, yl[3])
    c.fill_rect(19, 3, 28, 6, yl[4])
    c.set(19, 1, yl[5])
    c.set(23, 1, wh[6])
    c.set(24, 1, yl[5])
    c.set(28, 1, yl[5])
    c.hline(19, 28, 2, yl[5])
    c.set(21, 4, pk[4])  # ruby jewel in crown
    c.set(26, 4, tl[5])  # sapphire jewel in crown

    # 3. Lavish Gold & Neon-Purple Illuminated Showcase Cabinet (x=4..43, y=10..39)
    c.fill_rect(4, 10, 43, 39, ink[0])
    c.stroke_rect(4, 10, 43, 39, yl[3])
    c.vline(4, 10, 39, yl[4])

    # Chasing Marquee Bulb & Neon Magenta/Gold Inner Border (x=5..42, y=11..38)
    c.stroke_rect(5, 11, 42, 38, pk[4])
    for mx in range(6, 42, 3):
        c.set(mx, 11, wh[6] if (mx // 3) % 2 == 0 else yl[5])
        c.set(mx, 38, yl[5] if (mx // 3) % 2 == 0 else wh[6])
    for my in range(13, 38, 3):
        c.set(5, my, yl[5] if (my // 3) % 2 == 0 else pk[5])
        c.set(42, my, pk[5] if (my // 3) % 2 == 0 else yl[5])

    # Deep Velvet Purple-Navy Interior Backing (x=6..41, y=12..37)
    c.fill_rect(6, 12, 41, 37, nv[0])

    # --- Top Club Header Banner ("★ CLUB ROYALE RANKING ★", x=7..40, y=12..16) ---
    c.fill_rect(7, 12, 40, 16, mp[1])
    c.hline(7, 40, 12, yl[5])
    c.hline(7, 40, 16, pk[4])
    c.set(9, 14, yl[5])
    for hx in (12, 14, 16, 19, 21, 24, 26, 29, 31, 34, 36):
        c.vline(hx, 13, 15, wh[6] if hx in (12, 19, 29, 34) else yl[4])
    c.set(38, 14, yl[5])

    # --- FEATURED "No.1" GRAND GOLD EMBLEM FRAME (Left, x=7..24, y=18..36 — ZERO PEOPLE!) ---
    c.fill_rect(7, 18, 24, 36, ink[1])
    c.stroke_rect(7, 18, 24, 36, yl[4])
    c.hline(7, 24, 18, yl[5])
    # Top-left "No.1" bright gold ribbon badge (x=8..13, y=19..21)
    c.fill_rect(8, 19, 13, 21, yl[5])
    c.set(9, 20, rd[3])
    c.set(12, 20, rd[4])
    # Royal Golden Crown Floating Above Sparkling Champagne Bottle & Flute (NO human portrait!)
    c.hline(13, 19, 22, yl[5])
    c.set(13, 21, yl[5])
    c.set(16, 20, wh[6])
    c.set(19, 21, yl[5])
    # Luxury Golden Champagne Bottle (x=11..15, y=24..33)
    c.vline(13, 24, 26, yl[5])          # gold foil bottle neck
    c.set(13, 24, wh[6])
    c.fill_rect(11, 27, 15, 33, kr[1])  # dark luxury bottle body
    c.vline(12, 27, 33, kr[3])          # glossy bottle highlight
    c.fill_rect(12, 29, 14, 31, yl[5])  # gold shield label on bottle
    c.set(13, 30, rd[4])
    # Sparkling Crystal Champagne Flute Glass & Rising Gold Bubbles (x=17..21, y=26..33)
    c.fill_rect(18, 27, 20, 30, yl[4])  # golden bubbly champagne
    c.hline(18, 20, 27, wh[6])          # white foam rim
    c.vline(19, 31, 32, cw[5])          # crystal stem
    c.hline(18, 20, 33, cw[5])          # crystal base
    c.set(19, 25, wh[6])                # sparkle star
    c.set(21, 24, yl[5])                # floating bubble
    # Gold laurel / sales banner strip at bottom of No.1 card
    c.hline(9, 22, 35, yl[4])
    c.hline(11, 20, 34, pk[5])

    # --- "No.2" SILVER & ELECTRIC-CYAN EMBLEM CARD (Top-Right, x=26..40, y=18..26 — ZERO PEOPLE!) ---
    c.fill_rect(26, 18, 40, 26, nv[1])
    c.stroke_rect(26, 18, 40, 26, gl[5])
    c.fill_rect(27, 19, 29, 21, cw[5])  # "No.2" silver badge
    c.set(28, 20, nv[1])
    # Mini Pyramid Champagne Tower (3-tier glowing cyan/white crystal coupes, x=31..38, y=20..24)
    c.hline(34, 35, 20, wh[6])          # top glass
    c.hline(32, 37, 22, gl[6])          # middle 2 glasses
    c.hline(30, 39, 24, tl[5])          # bottom 3 glasses
    c.vline(34, 21, 24, cw[5])
    c.set(38, 19, wh[6])                # sparkle

    # --- "No.3" ROSE-GOLD & MAGENTA EMBLEM CARD (Bottom-Right, x=26..40, y=28..36 — ZERO PEOPLE!) ---
    c.fill_rect(26, 28, 40, 36, mp[0])
    c.stroke_rect(26, 28, 40, 36, pk[4])
    c.fill_rect(27, 29, 29, 31, or_[4])  # "No.3" bronze/rose badge
    c.set(28, 30, wh[6])
    # Winged Crimson Rose & Diamond Crest Emblem (x=30..39, y=30..34)
    c.hline(30, 32, 32, wh[6])           # left wing
    c.hline(37, 39, 32, wh[5])           # right wing
    c.fill_rect(33, 31, 36, 34, rd[4])   # crimson rose jewel
    c.set(34, 32, pk[5])
    c.set(35, 31, yl[5])

    # 4. Heavy 3/4 Glossy Black-Marble & Brass Street Plinth Base (x=3..44, y=40..44)
    c.hline(3, 44, 40, yl[5])  # 3/4 gleaming brass top rim
    c.hline(3, 44, 41, kr[3])
    c.fill_rect(3, 42, 44, 44, kr[1])
    c.stroke_rect(3, 40, 44, 44, kr[0])
    c.hline(5, 42, 40, yl[4])
    c.hline(12, 35, 42, pk[4])  # neon underglow strip on plinth

    c.save("jp-j11-host-club-board")


# ==============================================================================
# 6. jp-j11-velvet-rope-stanch (48x32, 3x2, Class B)
# Pair of gleaming gold-brass nightclub queue stanchions linked with draped
# crimson velvet rope beside a black VIP floor sign.
# ==============================================================================
def gen_velvet_rope_stanch() -> None:
    c = Canvas(48, 32)
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    pk = P["pink"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Ground contact shadows under both round stanchion bases & VIP floor sign
    c.shadow_oval(8.0, 27.5, 5.8, 2.5, pv[0], pv[1])
    c.shadow_oval(28.0, 27.5, 5.8, 2.5, pv[0], pv[1])
    c.shadow_rect(34, 26, 45, 29, pv[0], pv[1])

    # 2. Draped Plush Crimson Velvet Queue Rope Linking Left (x=8) & Right (x=28) Stanchions
    # Drawn before foreground post details so hooks connect cleanly at (x=10, y=11) and (x=26, y=11)
    for x in range(10, 27):
        t = (x - 18.0) / 8.0
        ry = int(round(18.2 - 6.8 * (t * t)))
        # 3px thick plush velvet cord: bright crimson-pink sheen on top, rich crimson middle, deep maple underside
        c.set(x, ry - 1, pk[4] if x < 19 else rd[5])
        c.set(x, ry, rd[3] if x < 21 else rd[2])
        c.set(x, ry + 1, mp[1])
    # Polished gold-brass snap hooks at both rope ends
    c.fill_rect(9, 11, 10, 12, yl[5])
    c.set(10, 13, yl[3])
    c.fill_rect(26, 11, 27, 12, yl[5])
    c.set(26, 13, yl[3])

    # 3. Pair of Gleaming Gold-Brass Queue Stanchions (cx=8 and cx=28, y=5..28)
    for sx in (8, 28):
        # 3/4 Domed Circular Weighted Brass Base Disc (rx=4.5, ry=2.2 around cy=26.2)
        c.fill_ellipse(float(sx), 26.5, 4.6, 2.2, yl[1])
        c.fill_ellipse(float(sx), 25.8, 4.2, 1.8, yl[3])
        c.fill_ellipse(float(sx) - 0.8, 25.4, 2.5, 1.1, yl[5])  # 3/4 sunlit brass dome top!
        c.set(sx - 2, 25, wh[6])  # crisp specular gleam
        c.hline(sx - 3, sx + 3, 28, yl[0])

        # Cylindrical Polished Brass Vertical Post (x=sx-1..sx+1, y=9..25)
        c.vline(sx - 1, 9, 25, yl[5])   # sunlit left cylinder highlight
        c.vline(sx, 9, 25, yl[3])       # warm gold core
        c.vline(sx + 1, 9, 25, or_[1])  # shaded right brass edge
        c.vline(sx - 1, 13, 18, wh[6])  # bright metallic reflection streak

        # Rope Ring Collar at y=10..11
        c.hline(sx - 2, sx + 2, 10, yl[4])
        c.set(sx - 2, 10, wh[6])
        c.hline(sx - 2, sx + 2, 11, or_[2])

        # Crowned 3D Spherical Brass Ball Finial (y=5..8)
        c.fill_rect(sx - 1, 5, sx + 1, 8, yl[3])
        c.hline(sx - 2, sx + 2, 6, yl[4])
        c.hline(sx - 2, sx + 2, 7, yl[3])
        c.set(sx - 1, 5, wh[6])  # specular top-left ball glint
        c.set(sx - 1, 6, yl[5])
        c.set(sx + 2, 7, or_[1])

    # 4. Sleek Black-and-Gold Nightclub "VIP" Pedestal Floor Sign on Right (x=34..45, y=5..28)
    # Weighted 3/4 dark-steel & brass rectangular base (x=35..44, y=24..28, 4px deep top + front)
    _draw_top_plane(c, 35, 24, 44, 27, kr[0], kr[1], kr[2], kr[3], yl[4], kr[0])
    c.hline(35, 44, 28, kr[0])
    # Short brass center stem (x=39..40, y=20..24)
    c.vline(39, 20, 24, yl[5])
    c.vline(40, 20, 24, yl[2])

    # Class B Slim Framed Glossy Black & Gold "VIP" Plaque (x=34..45, y=5..20)
    # 2px 3/4 top brass frame bevel (y=5..6)
    c.hline(34, 45, 5, yl[5])
    c.set(34, 5, yl[2])
    c.set(45, 5, yl[2])
    c.hline(34, 45, 6, yl[4])
    # Front glossy black plaque framed in gold
    c.fill_rect(34, 7, 45, 20, kr[0])
    c.stroke_rect(34, 6, 45, 20, yl[3])
    c.vline(34, 6, 20, yl[4])
    c.fill_rect(35, 7, 44, 19, kr[1])
    # Mini gold crown emblem at top of plaque (x=38..41, y=8..9)
    c.hline(38, 41, 9, yl[5])
    c.set(38, 8, yl[5])
    c.set(40, 8, wh[6])
    # Crisp readable 1x pixel "V I P" lettering (y=11..15)
    # 'V' (x=36..38)
    c.vline(36, 11, 14, wh[6])
    c.set(37, 15, wh[6])
    c.vline(38, 11, 14, yl[5])
    # 'I' (x=40)
    c.vline(40, 11, 15, wh[6])
    # 'P' (x=42..43)
    c.vline(42, 11, 15, yl[5])
    c.set(43, 11, wh[6])
    c.set(43, 12, yl[5])
    c.set(43, 13, yl[5])
    # Crimson velvet / neon accent underline at y=17
    c.hline(36, 43, 17, rd[4])

    c.save("jp-j11-velvet-rope-stanch")


# ==============================================================================
# 7. jp-j11-neon-alley-lantern (48x32, 3x2, Class A)
# Overhead wire strung with five warm glowing red-and-cream Japanese izakaya
# alley chochin paper lanterns.
# ==============================================================================
def gen_neon_alley_lantern() -> None:
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]

    # 1. Left & Right Weathered Dark-Timber Alley Eave Brackets (Class A 5px 3/4 top planes!)
    # Left timber beam bracket (x=1..6, y=2..14)
    _draw_top_plane(c, 1, 2, 6, 6, dw[0], dw[2], wd[2], wd[3], cd[4], dw[0])
    c.fill_rect(1, 7, 4, 15, dw[1])
    c.vline(1, 6, 15, dw[0])
    c.vline(2, 7, 14, wd[2])
    c.line(4, 12, 6, 7, dw[2])  # diagonal wood brace
    c.set(5, 5, st[5])          # iron bolt hook

    # Right timber beam bracket (x=41..46, y=2..14)
    _draw_top_plane(c, 41, 2, 46, 6, dw[0], dw[1], dw[2], wd[2], cd[3], dw[0])
    c.fill_rect(43, 7, 46, 15, dw[1])
    c.vline(46, 6, 15, dw[0])
    c.vline(44, 7, 14, dw[2])
    c.line(43, 12, 41, 7, dw[2])
    c.set(42, 5, st[4])

    # 2. Overhead Sagging Catenary Dark Electric Power Wire & Secondary Support Guide Wire
    wire_ys: dict[int, int] = {}
    for x in range(5, 43):
        t = (x - 23.5) / 18.5
        wy = int(round(8.2 - 3.2 * (t * t)))
        wire_ys[x] = wy
        c.set(x, wy, kr[1])
        if x % 2 == 0:
            c.set_if_empty(x, wy - 1, kr[3])  # upper cable specular edge

    # 3. Five Warm Glowing Cylindrical Izakaya Chochin Paper Lanterns (x centers: 8, 16, 24, 32, 40)
    # Alternating Omoide Yokocho Red -> Cream -> Red -> Cream -> Red
    lantern_specs = [
        (8, True),
        (16, False),
        (24, True),
        (32, False),
        (40, True),
    ]
    for idx, (cx, is_red) in enumerate(lantern_specs):
        wy = wire_ys[cx]
        # Brass/rubber weatherproof bulb socket drop from wire
        c.vline(cx, wy, wy + 2, kr[2])
        c.set(cx - 1, wy + 1, kr[3])

        top_y = wy + 3
        bot_y = top_y + 15  # 16px tall lush cylindrical lantern

        # Class A 3/4 Elliptical Black-Lacquer Top Collar (4px deep: top_y .. top_y+3!)
        # Clearly shows the 3/4 circular opening & warm glowing bulb core inside!
        c.hline(cx - 2, cx + 2, top_y, kr[2])
        c.hline(cx - 3, cx + 3, top_y + 1, kr[1])
        c.set(cx - 2, top_y + 1, st[4])     # sunlit left lacquer rim
        c.hline(cx - 1, cx + 1, top_y + 1, yl[5])  # glowing bulb inside top opening!
        c.set(cx, top_y + 1, wh[6])
        c.hline(cx - 3, cx + 3, top_y + 2, kr[0])
        c.hline(cx - 2, cx + 2, top_y + 2, kr[2])

        # Cylindrical Ribbed Paper Body (top_y+3 .. bot_y-2, width 7px: cx-3 .. cx+3)
        for y in range(top_y + 3, bot_y - 1):
            is_shoulder = y in (top_y + 3, bot_y - 2)
            x1 = cx - 2 if is_shoulder else cx - 3
            x2 = cx + 2 if is_shoulder else cx + 3
            is_rib = ((y - top_y) % 3 == 0)

            for x in range(x1, x2 + 1):
                dx = x - cx
                dy_mid = abs(y - (top_y + 8.5))
                if is_red:
                    # Rich glowing crimson lantern with bright amber-gold inner flame glow
                    if abs(dx) <= 1 and dy_mid <= 2.2:
                        col = yl[5] if (dx <= 0 and dy_mid <= 1.2) else or_[4]
                    elif dx <= -2:
                        col = rd[4] if not is_rib else rd[3]
                    elif dx >= 2:
                        col = mp[2] if not is_rib else mp[1]
                    else:
                        col = rd[4] if not is_rib else rd[3]
                else:
                    # Warm glowing cream-washi lantern with red upper/lower accent bands
                    if is_shoulder:
                        col = rd[4] if dx <= 0 else rd[2]
                    elif abs(dx) <= 1 and dy_mid <= 2.2:
                        col = wh[6] if (dx <= 0 and dy_mid <= 1.2) else yl[5]
                    elif dx <= -2:
                        col = cr[5] if not is_rib else cr[3]
                    elif dx >= 2:
                        col = cr[3] if not is_rib else cr[2]
                    else:
                        col = cr[5] if not is_rib else cr[4]
                c.set(x, y, col)

        # Crisp Traditional Vertical Izakaya Kanji Calligraphy on Lantern Front (cx, top_y+5..bot_y-4)
        ink_c = dw[0] if not is_red else mp[0]
        if idx == 0:  # "酒" motif
            c.vline(cx, top_y + 5, top_y + 10, ink_c)
            c.set(cx - 1, top_y + 6, ink_c)
            c.set(cx + 1, top_y + 8, ink_c)
        elif idx == 1:  # "焼鳥" motif + red hanko seal
            c.hline(cx - 1, cx + 1, top_y + 5, ink_c)
            c.vline(cx, top_y + 5, top_y + 9, ink_c)
            c.set(cx + 1, top_y + 10, rd[3])
        elif idx == 2:  # Center lantern: bold white-outlined "呑" / crest
            c.hline(cx - 1, cx + 1, top_y + 6, ink_c)
            c.set(cx, top_y + 7, ink_c)
            c.hline(cx - 1, cx + 1, top_y + 9, ink_c)
        elif idx == 3:  # "おでん" vertical kana + red seal
            c.set(cx, top_y + 5, ink_c)
            c.set(cx - 1, top_y + 7, ink_c)
            c.set(cx, top_y + 8, ink_c)
            c.set(cx + 1, top_y + 10, rd[3])
        else:  # "祭 / 肴" motif
            c.vline(cx, top_y + 5, top_y + 10, ink_c)
            c.hline(cx - 1, cx + 1, top_y + 7, ink_c)

        # Bottom 3/4 Black-Lacquer Collar & Gold/Crimson Hanging Tassel Knot
        c.hline(cx - 2, cx + 2, bot_y - 1, kr[1])
        c.set(cx - 2, bot_y - 1, kr[3])
        c.hline(cx - 1, cx + 1, bot_y, kr[0])
        c.set(cx, bot_y + 1, yl[4] if is_red else rd[4])
        c.set(cx, bot_y + 2, or_[4] if is_red else rd[3])

    c.save("jp-j11-neon-alley-lantern")


# ==============================================================================
# 8. jp-j11-night-alley-trash (48x32, 3x2, Class B)
# Authentic Tokyo back-alley collection pile of tied translucent/black garbage
# bags tucked beneath a bright blue anti-crow protective net.
# ==============================================================================
def gen_night_alley_trash() -> None:
    c = Canvas(48, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # 1. Ground contact shadow cluster under back-alley trash collection pile (x=3..44, y=24..29)
    c.shadow_oval(22.0, 26.5, 19.5, 3.2, pv[0], pv[1])

    def draw_garbage_bag(
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        is_black: bool,
        knot_x: int,
        knot_y: int,
    ) -> None:
        """Draws a plump 3/4 plastic garbage bag with glossy crinkle folds & bunny-ear tied knot."""
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                # Slightly flattened bottom so bag sits heavy on asphalt
                dy_scale = ry * (0.82 if y > cy else 1.05)
                dy = (y - cy) / max(dy_scale, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.82:
                        col = kr[0] if is_black else cw[1]
                    else:
                        sunlit = (dx + dy * 1.1) < -0.15
                        mid = (dx + dy * 1.1) < 0.35
                        if is_black:
                            col = kr[3] if sunlit else (kr[2] if mid else kr[1])
                        else:
                            col = wh[5] if sunlit else (cw[4] if mid else cw[2])
                    c.set(x, y, col)

        # Glossy plastic crinkle highlights & muted contents inside translucent white bags
        if is_black:
            c.line(int(cx - rx * 0.45), int(cy - ry * 0.45), int(cx - rx * 0.15), int(cy - ry * 0.15), kr[5])
            c.set(int(cx - rx * 0.35), int(cy - ry * 0.45), cw[4])
            c.line(int(cx + rx * 0.1), int(cy - ry * 0.2), int(cx - rx * 0.2), int(cy + ry * 0.2), kr[4])
        else:
            # Subtle muted shapes of cans/labels inside milky-translucent Tokyo 45L poly bag
            c.fill_rect(int(cx - 2), int(cy), int(cx - 1), int(cy + 1), rd[4])
            c.fill_rect(int(cx + 1), int(cy - 1), int(cx + 2), int(cy), tl[4])
            # Re-veil over label hint + crisp white plastic specular crinkles
            c.set(int(cx - 2), int(cy), cw[4])
            c.line(int(cx - rx * 0.5), int(cy - ry * 0.4), int(cx - rx * 0.1), int(cy - ry * 0.2), wh[6])
            c.set(int(cx - rx * 0.3), int(cy - ry * 0.5), wh[6])

        # Tied bunny-ear plastic knot at top of bag (connected 3/4 top gather, zero floating pixels)
        k_dk = kr[0] if is_black else cw[1]
        k_md = kr[3] if is_black else cw[4]
        k_hi = st[5] if is_black else wh[6]
        c.fill_rect(knot_x - 1, knot_y, knot_x + 1, knot_y + 1, k_dk)
        c.fill_rect(knot_x - 2, knot_y - 1, knot_x - 1, knot_y, k_md)
        c.fill_rect(knot_x + 1, knot_y - 1, knot_x + 2, knot_y, k_md)
        c.set(knot_x - 2, knot_y - 2, k_hi)
        c.set(knot_x - 1, knot_y - 2, k_md)
        c.set(knot_x + 2, knot_y - 2, k_md)
        c.set(knot_x, knot_y, k_hi)

    # 2. Flattened Tied Cardboard Box Stack Tucked at Rear-Right Behind Pile (x=31..43, y=13..25)
    _draw_top_plane(c, 32, 13, 42, 18, wd[1], cd[2], cd[3], cd[4], cd[5], wd[1])
    c.fill_rect(32, 19, 42, 24, cd[2])
    c.stroke_rect(32, 18, 42, 24, wd[1])
    c.vline(37, 13, 24, wh[5])  # white plastic bundling string around cardboard

    # 3. Five Plump Tied Tokyo Municipal & Night-Bar Garbage Bags (Back-to-Front layering!)
    # Rear-left large milky-translucent 45L bag
    draw_garbage_bag(14.5, 15.0, 6.8, 6.2, is_black=False, knot_x=14, knot_y=9)
    # Rear-center-right heavy black commercial kitchen/bar vinyl bag
    draw_garbage_bag(25.5, 15.5, 6.6, 6.0, is_black=True, knot_x=26, knot_y=9)
    # Front-left plump translucent poly bag
    draw_garbage_bag(10.5, 21.0, 6.0, 5.2, is_black=False, knot_x=10, knot_y=15)
    # Front-right-center glossy black vinyl bag
    draw_garbage_bag(31.5, 21.5, 5.8, 4.8, is_black=True, knot_x=32, knot_y=16)
    # Front-center medium milky-white bag
    draw_garbage_bag(21.0, 21.8, 6.2, 5.2, is_black=False, knot_x=21, knot_y=16)

    # 4. Iconic Bright Blue Tokyo Anti-Crow Protective Mesh Net ("カラスよけネット") Draped Over Pile!
    # Rendered with an organic saddle contour over the bags and crisp open diamond weave
    # so both the blue net AND the black/white bags underneath read clearly at 1x and 4x!
    def net_top_y(x: int) -> int:
        if x < 8 or x > 38:
            return 99
        if x <= 14:
            return 11 + max(0, (13 - x) * 2 // 3)
        if x <= 26:
            # Gentle dip in saddle between left & right rear bags around x=20
            saddle = 1 if 18 <= x <= 22 else 0
            return 11 + saddle
        return 11 + (x - 26) * 2 // 3

    for x in range(6, 39):
        yt = net_top_y(x)
        yb = 27 if 9 <= x <= 31 else (26 if 7 <= x <= 35 else 25)
        for y in range(yt, yb + 1):
            on_border = (y == yt) or (x in (6, 38)) or (y == net_top_y(x - 1) - 1) or (y == net_top_y(x + 1) - 1)
            on_mesh = ((x + y) % 3 == 0) or ((x - y) % 4 == 0 and y % 2 == 0)
            if on_border:
                c.set(x, y, bl[4] if x < 23 else bl[2])
            elif on_mesh:
                sunlit_net = (x + y) < 39
                ncol = bl[5] if (sunlit_net and (x + y) % 6 == 0) else (bl[4] if sunlit_net else bl[3])
                c.set(x, y, ncol)

    # Iconic Weighted Yellow Lead-Rope Hem Bordering Bottom of Tokyo Crow Net (y=26..28)
    hem_pts = [
        (5, 25), (6, 26), (7, 27), (8, 27), (9, 27), (10, 28), (11, 28), (12, 28),
        (13, 27), (14, 27), (15, 28), (16, 28), (17, 28), (18, 28), (19, 28), (20, 28),
        (21, 28), (22, 28), (23, 28), (24, 27), (25, 27), (26, 28), (27, 28), (28, 28),
        (29, 28), (30, 27), (31, 27), (32, 27), (33, 27), (34, 27), (35, 26), (36, 26),
        (37, 25), (38, 25),
    ]
    for hx, hy in hem_pts:
        c.set(hx, hy, yl[5] if hx % 2 == 0 else yl[3])
        if hx % 4 == 0:
            c.set(hx, hy + 1, or_[2])  # weighted rope underside shadow

    # Concrete Corner Brick Weight Holding Down Right Corner of Net (x=38..43, y=23..27)
    _draw_top_plane(c, 38, 23, 43, 26, kr[1], st[2], st[3], st[4], st[5], kr[1])
    c.hline(38, 43, 27, kr[0])

    c.save("jp-j11-night-alley-trash")


# ==============================================================================
# 9. jp-j11-ac-unit-alley-stk (32x48, 2x3, Class A)
# Rust-streaked stacked pair of beige Japanese building air-conditioner outdoor
# condenser units mounted on a steel rack with taped drainage pipes.
# ==============================================================================
def gen_ac_unit_alley_stk() -> None:
    c = Canvas(32, 48)
    cr = P["cream"]
    kn = P["kinari"]
    stn = P["stone"]
    st = P["steel"]
    kr = P["kuro"]
    br = P["brick"]
    rt = P["rooftile"]
    sl = P["soil"]
    bl = P["blue"]
    rd = P["red"]
    pv = P["pavement"]
    wh = P["white"]

    # 1. Ground contact shadow under 2-tier steel rack & drainage pipes (x=2..29, y=43..46)
    c.shadow_rect(2, 43, 29, 46, pv[0], pv[1])

    # 2. Heavy Angle-Iron 2-Tier Mounting Rack Frame (x=3..24, y=8..45)
    # Rear rack legs offset 1px inward & darker for 3/4 depth
    c.vline(5, 42, 44, kr[1])
    c.vline(22, 42, 44, kr[1])
    # Front-left & front-right galvanized angle-iron posts (x=3..4 and x=23..24)
    c.fill_rect(3, 8, 4, 45, st[3])
    c.vline(3, 8, 45, kr[1])
    c.vline(4, 9, 44, st[5])
    c.fill_rect(23, 8, 24, 45, st[2])
    c.vline(24, 8, 45, kr[0])
    # Black rubber anti-vibration foot pads at y=44..45
    c.fill_rect(2, 44, 5, 45, kr[0])
    c.fill_rect(22, 44, 25, 45, kr[0])

    def draw_condenser_face(y_top: int, y_bot: int, is_upper: bool) -> None:
        """Draws the front beige metal cabinet, dark circular 3-blade fan grille, panel & rust streaks."""
        c.fill_rect(4, y_top, 23, y_bot, cr[3] if is_upper else cr[2])
        c.stroke_rect(4, y_top, 23, y_bot, sl[1])
        c.vline(5, y_top + 1, y_bot - 1, cr[4] if is_upper else cr[3])
        # Vertical panel seam separating fan bay (x=5..17) and compressor service cover (x=18..22)
        c.vline(18, y_top + 1, y_bot - 1, sl[2])
        c.vline(19, y_top + 1, y_bot - 1, cr[4] if is_upper else cr[3])

        # Circular Dark Exhaust Fan Chamber (cx=11.0, cy=(y_top+y_bot)/2, r=5.2)
        fcy = (y_top + y_bot) / 2.0
        c.fill_ellipse(11.0, fcy, 5.3, 5.3, kr[0])
        c.fill_ellipse(11.0, fcy, 4.6, 4.6, kr[1])
        # 3-blade condenser propeller hinted inside dark housing
        c.fill_rect(9, int(fcy) - 3, 11, int(fcy) - 1, st[3])
        c.fill_rect(12, int(fcy) + 1, 14, int(fcy) + 2, st[2])
        c.fill_rect(7, int(fcy) + 1, 9, int(fcy) + 2, st[2])
        # Center fan motor hub
        c.fill_rect(10, int(fcy) - 1, 12, int(fcy) + 1, st[4])
        c.set(11, int(fcy), kr[1])
        # Protective horizontal wire grille bars across circular opening
        for gy in range(int(fcy) - 4, int(fcy) + 5, 2):
            for gx in range(7, 16):
                if (gx - 11) ** 2 + (gy - fcy) ** 2 <= 25:
                    c.set(gx, gy, cr[2] if gx < 13 else cr[1])

        # Right Compressor Panel: Japanese Brand Badge (blue/red) + Louvered Vents + Rust Streak
        c.fill_rect(19, y_top + 2, 22, y_top + 3, bl[3])
        c.set(19, y_top + 2, rd[4])
        c.set(21, y_top + 2, wh[5])
        for ly in range(y_top + 6, y_bot - 2, 2):
            c.hline(19, 21, ly, sl[2])
        # Authentic alley rust drip beneath panel screw & lower corner
        c.set(20, y_bot - 3, rt[3])
        c.vline(20, y_bot - 2, y_bot - 1, br[4])
        c.set(6, y_bot - 1, rt[4])

    # 3. UPPER AC CONDENSER UNIT (x=4..23, y=3..23)
    # Textbook Class A 6px Deep 3/4 Stamped Beige Metal Lid (y=3..8!)
    _draw_top_plane(c, 4, 3, 23, 8, sl[1], cr[2], cr[3], cr[4], cr[5], sl[1])
    # Stamped top reinforcement ribs & weathered rust fleck near bolt
    c.hline(7, 20, 5, cr[2])
    c.hline(7, 20, 6, cr[5])
    c.set(21, 5, rt[4])
    c.set(20, 6, br[4])
    # Upper front cabinet (y=9..23)
    draw_condenser_face(9, 23, is_upper=True)

    # Mid-Tier Galvanized Angle-Iron Rack Shelf Bar (x=3..24, y=24..25)
    c.hline(3, 24, 24, st[4])
    c.hline(3, 24, 25, kr[1])
    c.set(8, 24, rt[3])  # rust spot on steel bracket

    # 4. LOWER AC CONDENSER UNIT (x=4..23, y=26..43)
    # Visible 3px 3/4 recessed top shelf plane beneath upper rack overhang (y=26..28)
    c.fill_rect(4, 26, 23, 27, cr[1])
    c.hline(5, 22, 27, cr[3])
    c.hline(4, 23, 28, sl[1])
    # Lower front cabinet (y=29..42)
    draw_condenser_face(29, 42, is_upper=False)
    # Bottom steel rack rail at y=43
    c.hline(3, 24, 43, st[3])

    # 5. Vinyl-Taped Refrigerant Pipes & Corrugated Drainage Hose on Right (x=24..29, y=5..45)
    # Brass service valves protruding from right side of upper (y=15..18) & lower (y=35..38) units
    for vy in (15, 35):
        c.fill_rect(24, vy, 25, vy + 2, st[2])
        c.set(24, vy, rt[5])  # brass valve nut
    # Bundled ivory vinyl-taped insulated refrigerant conduit rising vertically along x=26..28
    c.fill_rect(26, 6, 28, 39, kn[3])
    c.vline(26, 6, 39, kn[4])   # sunlit left pipe edge
    c.vline(28, 6, 39, stn[2])  # shaded right pipe edge
    # Diagonal vinyl tape wrap bands every 3px + black foam elbow bends
    for ty in range(7, 39, 3):
        c.hline(26, 28, ty, stn[2])
        c.set(26, ty, kn[5])
    # Pipe branch elbows feeding upper & lower units
    c.fill_rect(25, 16, 27, 17, kr[2])  # black rubber insulation boot
    c.fill_rect(25, 36, 27, 38, kn[4])
    # Top wall conduit clamp & dark cable loop entering wall at top-right (x=25..29, y=5..7)
    c.hline(25, 29, 7, st[4])
    c.fill_rect(26, 5, 28, 6, kr[2])
    # Flexible corrugated grey PVC condensate drain hose trailing down to ground (x=27..29, y=38..45)
    for dy in range(39, 45):
        hx = 27 if dy < 43 else 28
        c.set(hx, dy, st[4] if dy % 2 == 0 else st[2])
        c.set(hx + 1, dy, kr[1])
    # Tiny wet water spot on pavement under drain tip
    c.hline(27, 29, 45, pv[0])

    c.save("jp-j11-ac-unit-alley-stk")


# ==============================================================================
# 10. jp-j11-wet-neon-puddle (48x32, 3x2, Class C)
# Walkable ground decal of a glossy rain-slicked dark asphalt street puddle
# shimmering with cyan and magenta neon reflections.
# ==============================================================================
def gen_wet_neon_puddle() -> None:
    c = Canvas(48, 32)
    asp = P["asphalt"]
    tm = P["tarmac"]
    nv = P["navy"]
    ink = P["ink"]
    tl = P["teal"]
    gl = P["glass"]
    pk = P["pink"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]

    # 1. Organic Multi-Lobe Rain Puddle Mask on Flat Walkable Ground (smooth surface-tension water lobes!)
    # Composed of 7 overlapping foreshortened horizontal lobes (wide X, shallow Y) so it reads 100% flat & liquid.
    lobes = [
        (23.0, 16.0, 16.5, 8.2),
        (11.5, 14.5, 8.2, 5.6),
        (34.5, 17.2, 9.5, 6.0),
        (18.5, 20.5, 10.2, 4.8),
        (28.5, 11.2, 8.8, 4.2),
        (8.0, 17.0, 4.8, 3.2),
        (39.0, 15.0, 4.8, 3.0),
    ]

    def puddle_field(x: int, y: int) -> float:
        best = 0.0
        for cx, cy, rx, ry in lobes:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 < 1.35:
                val = 1.35 - d2
                if val > best:
                    best = val
        return best

    # First pass: Damp dark-asphalt outer wet ring & deep night-mirror water basin
    inside: set[tuple[int, int]] = set()
    damp: set[tuple[int, int]] = set()
    for y in range(2, 30):
        for x in range(2, 46):
            v = puddle_field(x, y)
            if v >= 0.36:
                inside.add((x, y))
                # Deep dark mirror-water base (dark night sky + asphalt reflection)
                base_col = ink[0] if (x + y * 2) < 52 else nv[0]
                c.set(x, y, base_col)
            elif v >= 0.18:
                damp.add((x, y))
                # Wet rain-darkened asphalt edge transition
                c.set(x, y, asp[0] if (x + y) % 2 == 0 else tm[0])

    # Small detached rain-splash satellite puddle droplets on asphalt (top-left & bottom-right)
    for sx, sy in ((4, 11), (5, 11), (5, 12), (42, 22), (43, 22), (44, 22), (43, 23)):
        c.set(sx, sy, asp[0])
    c.set(5, 11, gl[3])
    c.set(43, 22, pk[2])

    # 2. Shimmering Foreshortened Neon Sign Reflections Broken by Horizontal Water Ripples!
    # Left-center column (x=10..23): Inverted Electric-Cyan Neon Tower Reflection
    # Right-center column (x=24..38): Inverted Vivid Magenta & Purple Neon Sign Reflection
    for (x, y) in sorted(inside):
        # Keep 1px dark meniscus margin inside shoreline before intense reflection
        if any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            continue

        # Cyan Neon Reflection Zone (x=10..23, y=9..22)
        if 10 <= x <= 23 and 9 <= y <= 22:
            # Horizontal ripple wave offset per row
            shift = (y % 3) - 1
            rx = x + shift
            dist_c = abs(rx - 16.5)
            if y % 3 == 1:
                # Dark ripple trough cutting horizontally through neon reflection -> unmistakable water!
                if dist_c <= 3.5:
                    c.set(x, y, tl[0] if (x + y) % 2 == 0 else gl[1])
            else:
                if dist_c <= 1.6:
                    c.set(x, y, gl[6] if y in (12, 15, 18) else tl[5])
                elif dist_c <= 3.6:
                    c.set(x, y, gl[4] if y % 2 == 0 else tl[3])
                elif dist_c <= 5.4 and (x + y) % 2 == 0:
                    c.set(x, y, gl[2])

        # Magenta-Pink & Royal-Purple Neon Reflection Zone (x=24..39, y=10..23)
        if 24 <= x <= 39 and 10 <= y <= 23:
            shift = ((y + 1) % 3) - 1
            rx = x + shift
            dist_m = abs(rx - 31.0)
            if (y + 1) % 3 == 1:
                # Horizontal dark purple ripple trough
                if dist_m <= 4.0:
                    c.set(x, y, mp[0] if x % 2 == 0 else nv[1])
            else:
                if dist_m <= 1.6:
                    c.set(x, y, pk[5] if y in (13, 16, 19) else pk[4])
                elif dist_m <= 3.8:
                    c.set(x, y, pk[3] if y % 2 == 0 else pk[2])
                elif dist_m <= 5.6 and (x + y) % 2 == 1:
                    c.set(x, y, nv[2])

    # Crisp Pinpoint Specular Neon Glints & Horizontal Water-Surface Ripple Lines
    c.hline(15, 18, 12, cw[5])
    c.set(16, 15, wh[6])
    c.hline(14, 17, 18, gl[5])
    c.hline(29, 32, 13, pk[5])
    c.set(31, 16, wh[6])
    c.hline(30, 33, 19, pk[4])
    # Subtle middle overlap violet-blue shimmer between the two neon reflections
    c.hline(22, 25, 14, nv[3])
    c.hline(21, 24, 17, nv[2])

    # 3. Crisp 1px Glossy Water Meniscus Rim Highlights along Selected Shoreline Edges
    for (x, y) in sorted(inside):
        # Upper-inner shoreline meniscus catchlight
        if (x, y - 1) not in inside and (x + y) % 3 != 0:
            c.set(x, y, asp[2] if x > 25 else gl[1])
        # Lower-inner shoreline glossy specular rim
        elif (x, y + 1) not in inside and (x % 3 == 0):
            if 11 <= x <= 22:
                c.set(x, y, gl[4])
            elif 26 <= x <= 37:
                c.set(x, y, pk[3])
            else:
                c.set(x, y, asp[3])

    c.save("jp-j11-wet-neon-puddle")


ITEMS = [
    ("jp-j11-kabuki-neon-arch", 4, 3, "A"),
    ("jp-j11-neon-sign-tower-r", 2, 4, "A"),
    ("jp-j11-neon-sign-tower-b", 2, 4, "A"),
    ("jp-j11-golden-gai-facade", 4, 3, "A"),
    ("jp-j11-host-club-board", 3, 3, "A"),
    ("jp-j11-velvet-rope-stanch", 3, 2, "B"),
    ("jp-j11-neon-alley-lantern", 3, 2, "A"),
    ("jp-j11-night-alley-trash", 3, 2, "B"),
    ("jp-j11-ac-unit-alley-stk", 2, 3, "A"),
    ("jp-j11-wet-neon-puddle", 3, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J11 Shinjuku Kabukicho, Golden Gai & Neon Nightlife Alley - Batch j11_b02 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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
    gen_kabuki_neon_arch()
    gen_neon_sign_tower_r()
    gen_neon_sign_tower_b()
    gen_golden_gai_facade()
    gen_host_club_board()
    gen_velvet_rope_stanch()
    gen_neon_alley_lantern()
    gen_night_alley_trash()
    gen_ac_unit_alley_stk()
    gen_wet_neon_puddle()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
