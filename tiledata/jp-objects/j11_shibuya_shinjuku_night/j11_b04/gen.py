#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b04
(가라오케 박스·재즈바·스낵바·라운지 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned karaoke rooms, counters, bars, piano & booths!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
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
# 1. jp-j11-karaoke-sofa-tbl (64x32, 4x2, Class B)
# Plush burgundy-and-black Japanese karaoke box booth sofa facing a low glass
# table with songbook tablet, tambourine and soda glasses. NO people!
# ==============================================================================
def gen_karaoke_sofa_tbl() -> None:
    c = Canvas(64, 32)
    kr = P["kuro"]
    st = P["steel"]
    mp = P["maple"]
    rd = P["red"]
    pk = P["pink"]
    gl = P["glass"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground contact shadows (offset slightly bottom-right for top-left lighting)
    c.shadow_rect(3, 21, 61, 26, pv[0], pv[1])
    c.shadow_rect(14, 27, 51, 30, pv[0], pv[1])

    # 2. Rear U-Booth Karaoke Sofa Backrest & Black Faux-Leather Side Wings
    # Top 5px deep padded burgundy backrest crown (x=3..60, y=1..6)
    _draw_top_plane(c, 3, 1, 60, 6, mp[0], mp[2], mp[3], mp[4], pk[3], mp[1])
    # Channeled seam indentations along backrest top
    for sx in (11, 20, 29, 34, 43, 52):
        c.vline(sx, 2, 4, mp[1])

    # Front vertical tufted burgundy backrest cushion face (x=11..52, y=7..12)
    c.fill_rect(11, 7, 52, 12, mp[2])
    for ch0, ch1 in ((12, 19), (21, 28), (30, 33), (35, 42), (44, 51)):
        c.fill_rect(ch0, 7, ch1, 11, mp[3])
        c.hline(ch0 + 1, ch1 - 1, 7, mp[4])
        c.vline(ch0, 7, 11, mp[4])
        c.hline(ch0, ch1, 12, mp[1])
        # Button tuft dimple in center of wide panels
        if ch1 - ch0 >= 6:
            mx = (ch0 + ch1) // 2
            c.set(mx, 9, mp[0])
            c.set(mx + 1, 10, pk[3])

    # Plush Burgundy-and-Black Two-Tone Seat Cushion (x=11..52, y=12..21)
    # 5px deep seat top plane (y=12..16) + 1px piping (y=17) + black vinyl base (y=18..21)
    for y in range(12, 17):
        for x in range(11, 53):
            col = mp[4] if (x < 38 and y <= 14) else mp[3]
            if x in (20, 31, 43):
                col = mp[1]
            c.set(x, y, col)
    c.hline(12, 36, 13, pk[3])  # plush leather sheen
    c.hline(11, 52, 17, kr[4])  # dark piping trim
    c.fill_rect(11, 18, 52, 21, kr[1])
    c.hline(11, 52, 18, kr[2])
    c.hline(11, 52, 21, kr[0])

    # Left & Right Wrap-Around Black Faux-Leather Armrest Wings (x=3..11 & x=52..60, y=5..24)
    # Left wing: 6px top surface (y=5..10) + front armrest face (y=11..24)
    _draw_top_plane(c, 3, 5, 11, 10, kr[0], kr[1], kr[2], kr[3], kr[5], kr[0])
    c.fill_rect(3, 11, 11, 24, kr[1])
    c.stroke_rect(3, 11, 11, 24, kr[0])
    c.fill_rect(5, 12, 9, 20, mp[2])  # burgundy inset bolster panel on front
    c.vline(5, 12, 19, mp[4])
    c.hline(4, 10, 23, st[3])  # chrome toe kick strip

    # Right wing: 6px top surface (y=5..10) + front armrest face (y=11..24)
    _draw_top_plane(c, 52, 5, 60, 10, kr[0], kr[1], kr[2], kr[3], kr[4], kr[0])
    c.fill_rect(52, 11, 60, 24, kr[1])
    c.stroke_rect(52, 11, 60, 24, kr[0])
    c.fill_rect(54, 12, 58, 20, mp[2])
    c.vline(54, 12, 19, mp[3])
    c.hline(53, 59, 23, st[3])

    # 3. Foreground Low Smoked-Glass Karaoke Table (x=14..49, y=16..29)
    # Rear dark table legs (tucked slightly higher at y=22..26)
    c.fill_rect(17, 23, 18, 26, kr[0])
    c.fill_rect(45, 23, 46, 26, kr[0])
    # Lower magazine/songbook shelf under glass top (x=17..46, y=24..26)
    c.fill_rect(17, 24, 46, 25, kr[2])
    c.hline(17, 46, 26, kr[0])
    # Thick laminated songbook binder peeking on lower shelf
    c.fill_rect(21, 24, 28, 25, yl[3])
    c.fill_rect(31, 24, 37, 25, gl[4])

    # Sleek 6px deep smoked-glass tabletop (x=14..49, y=16..21) + chrome bezel (y=22) + dark frame (y=23)
    c.fill_rect(14, 16, 49, 21, gl[1])
    c.stroke_rect(14, 16, 49, 21, kr[0])
    c.hline(15, 48, 17, gl[2])
    # Crisp diagonal glass reflection streaks
    for gx in (16, 17, 26, 27, 28, 39, 40):
        c.line(gx, 20, gx + 3, 17, gl[3])
    c.line(27, 20, 30, 17, gl[5])
    # Chrome front bezel edge & dark steel apron
    c.hline(15, 48, 22, st[5])
    c.set(14, 22, kr[0])
    c.set(49, 22, kr[0])
    c.hline(14, 49, 23, kr[1])

    # Front Left & Right Chrome-and-Black Legs (y=23..29)
    for lx in (15, 47):
        c.fill_rect(lx, 23, lx + 1, 29, kr[1])
        c.vline(lx, 23, 28, st[4])
        c.hline(lx, lx + 1, 29, kr[0])

    # 4. Tabletop Props on the Glass Table (NO people!)
    # (a) Left: DAM/JOYSOUND Touchscreen Songbook Tablet ("Denmoku") on stand (x=17..24, y=14..20)
    c.fill_rect(17, 15, 24, 20, kr[0])
    c.fill_rect(18, 15, 23, 18, gl[5])  # glowing screen
    c.hline(18, 23, 15, wh[6])
    c.set(19, 17, pk[4])
    c.set(21, 17, yl[5])
    c.set(22, 17, tl[4])
    c.hline(18, 23, 19, kr[2])  # dock cradle

    # (b) Center: Half-moon Red Karaoke Tambourine with silver jingles (x=28..35, y=16..20)
    c.hline(29, 34, 16, rd[4])
    c.hline(28, 35, 17, rd[3])
    c.set(28, 18, rd[3])
    c.set(35, 18, rd[3])
    c.hline(29, 34, 19, rd[1])
    # Gleaming silver jingle pairs around rim
    for jx, jy in ((29, 16), (32, 16), (34, 16), (28, 18), (35, 18)):
        c.set(jx, jy, wh[6])

    # (c) Right: Two Drink-Bar Glasses — Melon Cream Soda & Cola with Straws (x=39..46, y=13..20)
    # Glass 1: Emerald Melon Soda with Vanilla Ice-Cream Top & Red Straw (x=39..41, y=13..20)
    c.set(41, 13, rd[4])  # bent red straw
    c.set(40, 14, rd[4])
    c.fill_rect(39, 15, 41, 19, gr[4])
    c.hline(39, 40, 15, wh[6])  # scoop of vanilla ice cream foam
    c.vline(39, 16, 19, gr[5])
    c.hline(39, 41, 20, gl[5])  # glass base
    # Glass 2: Iced Cola with Lemon Slice & Yellow Straw (x=44..46, y=14..20)
    c.set(46, 14, yl[5])
    c.fill_rect(44, 15, 46, 19, or_[1])
    c.set(44, 15, yl[5])  # lemon rim garnish
    c.set(45, 16, cw[5])  # ice cube glint
    c.vline(44, 16, 19, or_[3])
    c.hline(44, 46, 20, gl[5])

    c.save("jp-j11-karaoke-sofa-tbl")


# ==============================================================================
# 2. jp-j11-karaoke-tv-rack (48x48, 3x3, Class A)
# Japanese karaoke room widescreen TV cabinet glowing with lyrics display,
# DAM-style song receiver amp, glowing disco ball and twin charging mics.
# ==============================================================================
def gen_karaoke_tv_rack() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow
    c.shadow_rect(3, 43, 45, 46, pv[0], pv[1])

    # 2. Upper Class-A Karaoke AV Wall-Cabinet & Speaker Header (x=4..43, y=2..26)
    # 6px deep 3/4 cabinet top crown (x=4..43, y=2..7)
    _draw_top_plane(c, 4, 2, 43, 7, kr[0], kr[1], kr[2], kr[3], kr[5], kr[0])

    # Glowing Mirrored Mini Disco Ball Dome Mounted Center-Top (cx=23.5, cy=5.5)
    # Chrome pedestal ring on cabinet top
    c.fill_rect(21, 5, 26, 7, st[2])
    c.hline(22, 25, 6, st[4])
    # Faceted sparkling mirror sphere (r=3.6, y=1..7)
    c.fill_ellipse(23.5, 4.0, 3.8, 3.4, st[1])
    c.fill_ellipse(23.5, 4.0, 3.0, 2.6, gl[4])
    # Sparkling mirror tiles (cyan, pink, gold & pure white glints)
    c.set(22, 2, wh[6])
    c.set(24, 2, gl[6])
    c.set(21, 4, pk[4])
    c.set(23, 4, wh[6])
    c.set(25, 4, yl[5])
    c.set(22, 5, tl[5])
    c.set(24, 5, pk[5])
    # Tiny colored disco light rays cast onto left/right top deck
    c.set(16, 4, pk[4])
    c.set(18, 5, gl[5])
    c.set(29, 5, yl[5])
    c.set(31, 4, tl[4])

    # Upper Cabinet Main Frame & Side Karaoke Speakers (x=4..43, y=8..26)
    c.fill_rect(4, 8, 43, 26, kr[1])
    c.stroke_rect(4, 8, 43, 26, kr[0])

    # Left & Right Mounted Karaoke Wall Speakers inside side bays (x=5..9 & x=38..42, y=9..24)
    for sx in (5, 38):
        c.fill_rect(sx, 9, sx + 4, 24, kr[2])
        c.stroke_rect(sx, 9, sx + 4, 24, kr[0])
        # Mesh woofer & tweeter cones
        c.fill_rect(sx + 1, 11, sx + 3, 13, kr[4])
        c.set(sx + 2, 12, st[5])
        c.fill_rect(sx + 1, 16, sx + 3, 21, kr[3])
        c.fill_rect(sx + 1, 17, sx + 3, 19, kr[4])
        c.set(sx + 2, 18, st[5])
        c.set(sx + 2, 23, rd[4])  # red BMB/DAM speaker badge

    # Widescreen Glowing Karaoke TV Screen (x=10..37, y=9..25)
    c.stroke_rect(10, 9, 37, 25, kr[0])
    # Nighttime Tokyo MV background inside screen (x=11..36, y=10..24)
    c.fill_rect(11, 10, 36, 24, nv[1])
    c.fill_rect(11, 10, 36, 15, nv[2])
    # Stylized glowing city skyline silhouettes & neon bokeh lights on MV
    for bx, bh, bcol in ((12, 13, nv[0]), (16, 12, nv[0]), (21, 14, nv[0]), (27, 11, nv[0]), (32, 13, nv[0])):
        c.fill_rect(bx, bh, bx + 3, 17, bcol)
    c.set(14, 13, pk[4])
    c.set(18, 14, gl[5])
    c.set(28, 12, yl[5])
    c.set(33, 14, tl[4])
    # Top-right "予約 03" song reservation pill badge
    c.fill_rect(30, 11, 35, 12, yl[4])
    c.set(31, 11, kr[0])
    c.set(34, 11, wh[6])

    # Iconic Two-Line Japanese Karaoke Lyrics Wipe Overlay at bottom of screen (y=18..23)
    # Line 1 (y=18..19): Active wipe — left half glowing cyan-white (sung), right half crisp white/amber
    for lx in (13, 16, 19):
        c.fill_rect(lx, 18, lx + 1, 19, gl[6])
        c.set(lx, 18, wh[6])
    c.fill_rect(22, 18, 23, 19, tl[4])
    for lx in (26, 29, 32):
        c.fill_rect(lx, 18, lx + 1, 19, wh[5])
    # Line 2 (y=21..22): Upcoming lyrics line in warm gold-amber
    for lx in (15, 18, 21, 25, 28, 31):
        c.fill_rect(lx, 21, lx + 1, 22, yl[4])
        c.set(lx, 21, yl[5])

    # 3. Protruding Lower Class-A AV Console Rack Cabinet (x=3..44, y=26..44)
    # 6px deep 3/4 console counter top (x=3..44, y=26..31)
    _draw_top_plane(c, 3, 26, 44, 31, kr[0], kr[2], kr[3], kr[4], st[4], kr[0])

    # Props perched on the console counter top:
    # Left: Glowing Denmoku remote tablet in dock (x=6..12, y=25..29)
    c.fill_rect(6, 25, 12, 29, kr[0])
    c.fill_rect(7, 25, 11, 27, pk[4])
    c.hline(7, 10, 25, wh[6])
    # Right: Twin Cordless Microphones standing upright in Dual Charging Cradle (x=32..41, y=22..29)
    c.fill_rect(32, 27, 41, 29, kr[1])
    c.stroke_rect(32, 27, 41, 29, kr[0])
    c.set(34, 28, rd[5])  # left charge LED
    c.set(39, 28, rd[5])  # right charge LED
    for mx in (34, 39):
        c.fill_rect(mx, 24, mx + 1, 27, kr[1])  # mic body
        c.fill_rect(mx, 22, mx + 1, 23, st[5])  # silver mesh grille head
        c.set(mx, 22, wh[6])

    # Lower Rack Bays (x=3..44, y=32..44)
    c.fill_rect(3, 32, 44, 44, kr[1])
    c.stroke_rect(3, 32, 44, 44, kr[0])
    c.vline(28, 32, 43, kr[0])  # vertical bay divider

    # Left Main Rack Bay (x=5..26, y=33..42): DAM-style Karaoke Receiver Amplifier + Power Amp
    # Upper unit: DAM Karaoke Receiver (x=5..26, y=33..37)
    c.fill_rect(5, 33, 26, 37, kr[0])
    c.hline(5, 26, 33, kr[3])
    # Glowing cyan VFD track display & rainbow spectrum meter
    c.fill_rect(7, 34, 15, 36, nv[1])
    c.hline(8, 12, 35, gl[6])
    c.set(14, 35, pk[4])
    # Level meter LEDs
    c.set(17, 35, gr[5])
    c.set(18, 35, yl[5])
    c.set(19, 35, rd[5])
    # Dual gold rotary echo/mic volume knobs
    c.fill_rect(21, 34, 22, 35, yl[4])
    c.fill_rect(24, 34, 25, 35, yl[4])

    # Lower unit: Heavy Power Amplifier (x=5..26, y=39..42)
    c.fill_rect(5, 39, 26, 42, kr[2])
    c.hline(5, 26, 39, kr[0])
    c.set(7, 40, or_[5])  # amber power switch
    for gx in range(10, 22, 2):
        c.vline(gx, 40, 41, kr[0])  # cooling vents
    c.fill_rect(23, 40, 24, 41, st[4])

    # Right Compartment (x=30..42, y=33..42): Upright Songbook Binders & Tambourine Slot
    c.fill_rect(30, 33, 42, 42, kr[0])
    # Colorful thick karaoke song catalog spines
    for bx, bcol in ((31, rd[4]), (33, yl[4]), (35, bl[4]), (37, gr[4]), (39, pk[4])):
        c.fill_rect(bx, 34, bx + 1, 41, bcol)
        c.set(bx, 35, wh[6])

    # Base plinth strip & rubber feet
    c.hline(4, 43, 43, kr[2])
    c.fill_rect(5, 44, 9, 45, kr[0])
    c.fill_rect(38, 44, 42, 45, kr[0])

    c.save("jp-j11-karaoke-tv-rack")


# ==============================================================================
# 3. jp-j11-karaoke-front-dsk (64x32, 4x2, Class B)
# Unmanned bright neon-trimmed Japanese karaoke reception counter with room
# status monitor, rate chart and mic basket. NO people!
# ==============================================================================
def gen_karaoke_front_dsk() -> None:
    c = Canvas(64, 32)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow
    c.shadow_rect(3, 27, 61, 30, pv[0], pv[1])

    # 2. Main Karaoke Reception Counter Body (x=3..60, y=9..28)
    # Textbook Class B lower counter: 7px deep glossy laminate 3/4 top plane (x=3..60, y=9..15)
    _draw_top_plane(c, 3, 9, 60, 15, nv[0], cw[2], cw[4], cw[5], wh[6], nv[0])
    # Glowing neon magenta under-lip accent directly beneath counter overhang (y=16)
    c.hline(4, 59, 16, pk[4])
    c.set(3, 16, nv[0])
    c.set(60, 16, nv[0])

    # Front Reception Facade (x=3..60, y=17..28)
    c.fill_rect(3, 17, 60, 28, nv[1])
    c.stroke_rect(3, 17, 60, 28, nv[0])

    # Electric Cyan Neon Frame Tubes on Left, Right & Bottom of Facade
    c.hline(5, 58, 26, gl[5])
    c.vline(5, 18, 26, gl[6])
    c.vline(58, 18, 26, gl[5])
    # Inner dark acrylic sign panel (x=7..56, y=18..25)
    c.fill_rect(7, 18, 56, 25, nv[0])

    # Left & Right decorative neon equalizer bars on counter front
    for bx, bh, bcol in (
        (9, 22, tl[4]),
        (11, 20, gl[5]),
        (13, 19, pk[4]),
        (15, 21, yl[5]),
        (48, 21, yl[5]),
        (50, 19, pk[4]),
        (52, 20, gl[5]),
        (54, 22, tl[4]),
    ):
        c.fill_rect(bx, bh, bx + 1, 24, bcol)

    # Central Illuminated Karaoke Emblem Box ("KARAOKE" mic & star neon badge, x=20..43, y=18..25)
    c.stroke_rect(20, 18, 43, 25, pk[3])
    c.fill_rect(21, 19, 42, 24, nv[1])
    # Mini neon microphone icon on left of badge (x=23..25, y=20..23)
    c.fill_rect(23, 20, 24, 21, wh[6])
    c.set(24, 22, yl[5])
    c.set(25, 23, yl[4])
    # Bold glowing neon typography bars ("UTA / BOX", x=28..40, y=20..23)
    c.vline(28, 20, 23, wh[6])
    c.hline(28, 30, 23, wh[6])
    c.vline(30, 20, 23, gl[6])
    c.hline(32, 35, 20, yl[5])
    c.vline(33, 20, 23, wh[6])
    c.stroke_rect(37, 20, 40, 23, pk[5])
    c.hline(38, 39, 21, wh[6])

    # Recessed dark steel kickplate at counter base (y=27..28)
    c.fill_rect(4, 27, 59, 28, kr[0])
    c.hline(6, 57, 27, kr[2])

    # 3. Class-B Slim Desktop Reception Equipment on Counter Top (NO people!)
    # (a) Left: Slim Room-Status Vacancy LCD Monitor (1-2px slim bezel! x=7..20, y=2..12)
    # Monitor stand base on counter top (y=11..12)
    c.fill_rect(11, 11, 16, 12, kr[1])
    c.hline(12, 15, 11, st[4])
    c.fill_rect(13, 10, 14, 11, kr[2])
    # Slim flat panel screen (x=7..20, y=2..9 — 1px top bezel, NO 5px CRT forehead!)
    c.fill_rect(7, 2, 20, 9, kr[0])
    c.hline(7, 20, 2, kr[3])  # 1px slim top edge catchlight
    c.fill_rect(8, 3, 19, 8, nv[1])
    # 4x2 Grid of Room Vacancy Status Tiles (Green=Open, Pink/Red=In Use, Yellow=Cleaning)
    room_grid = [
        (9, 4, gr[5]),
        (12, 4, pk[4]),
        (15, 4, gr[5]),
        (17, 4, rd[4]),
        (9, 6, pk[4]),
        (12, 6, yl[5]),
        (15, 6, gr[5]),
        (17, 6, gr[5]),
    ]
    for rx, ry, rcol in room_grid:
        c.fill_rect(rx, ry, rx + 1, ry + 1, rcol)

    # (b) Center: Acrylic Tabletop Price / Rate Chart Menu Stand (x=25..36, y=4..12)
    c.fill_rect(25, 11, 36, 12, nv[2])  # blue acrylic stand base
    c.fill_rect(25, 4, 36, 10, wh[6])
    c.stroke_rect(25, 4, 36, 10, bl[3])
    # Header banner (red/yellow "30分 / FREE")
    c.fill_rect(26, 5, 35, 6, rd[4])
    c.hline(27, 30, 5, yl[5])
    c.set(33, 5, wh[6])
    # Day & Night rate rows
    c.hline(27, 34, 7, bl[4])
    c.hline(27, 31, 8, pk[4])
    c.hline(33, 34, 8, yl[4])
    c.hline(27, 34, 9, tl[3])

    # (c) Right: Red Sanitized Cordless Microphone Basket & Bell (x=41..56, y=5..13)
    # Small silver reception call bell at x=40..42, y=10..12
    c.fill_rect(40, 11, 42, 12, kr[1])
    c.hline(40, 42, 10, yl[5])
    c.set(41, 9, wh[6])

    # Woven plastic/mesh red mic basket on counter (x=45..56, y=8..13)
    c.fill_rect(45, 9, 56, 13, rd[2])
    c.stroke_rect(45, 9, 56, 13, rd[0])
    c.hline(46, 55, 9, rd[4])  # basket rim highlight
    # 3 Cordless Karaoke Microphones peeking out diagonally with white sanitary paper bands!
    for mx in (47, 50, 53):
        c.fill_rect(mx, 5, mx + 1, 6, st[5])  # mesh head
        c.set(mx, 5, wh[6])
        c.hline(mx, mx + 1, 7, wh[5])  # white sanitary cover band
        c.fill_rect(mx, 8, mx + 1, 10, kr[1])  # black mic handle tucked into basket

    c.save("jp-j11-karaoke-front-dsk")


# ==============================================================================
# 4. jp-j11-cocktail-bar-back (64x48, 4x3, Class A)
# Warm backlit mahogany Tokyo jazz-bar liquor wall shelving lined with amber
# whisky bottles, colorful liqueurs and hanging wineglasses.
# ==============================================================================
def gen_cocktail_bar_back() -> None:
    c = Canvas(64, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Textbook Class A 6px Deep 3/4 Mahogany Crown Top (x=3..60, y=2..7)
    _draw_top_plane(c, 3, 2, 60, 7, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)

    # 3. Upper 3-Bay Mahogany Backbar Shelving Frame (x=3..60, y=8..33)
    c.fill_rect(3, 8, 60, 33, dw[2])
    c.stroke_rect(3, 8, 60, 33, dw[0])
    # Cornice molding trim along y=8..9
    c.hline(4, 59, 8, wd[4])
    c.hline(4, 59, 9, dw[1])

    # 3 Recessed Warm-Backlit Liquor Alcoves: Left (6..21), Center (24..39), Right (42..57)
    bays = [(6, 21), (24, 39), (42, 57)]
    for bx1, bx2 in bays:
        # Warm golden LED cove backlighting gradient (y=10..32)
        for y in range(10, 33):
            if y == 10:
                bg = yl[5]  # hidden warm LED strip glow at top of cove
            elif y <= 13:
                bg = or_[4]
            elif y <= 18:
                bg = fw[3]
            elif y <= 25:
                bg = fw[2]
            else:
                bg = wd[2]
            c.hline(bx1, bx2, y, bg)
        # Inner shadow along left & top frame edges of bay for 3/4 recessed depth
        c.vline(bx1, 10, 32, dw[1])
        c.vline(bx2, 10, 32, wd[3])

        # Row 1 (y=10..14): Hanging Crystal Wineglasses & Coupe Stems under Brass Rack
        c.hline(bx1 + 1, bx2 - 1, 10, yl[4])  # brass stemware rail
        for gx in range(bx1 + 2, bx2 - 1, 4):
            c.set(gx, 11, cw[4])  # glass foot
            c.set(gx, 12, gl[5])  # stem
            c.fill_rect(gx - 1, 13, gx + 1, 14, gl[5])  # inverted crystal bowl
            c.set(gx - 1, 13, wh[6])  # specular highlight

        # Middle Mahogany Shelf Plank (y=22..23) & Stepped Lower Bottle Riser (y=31..32)
        c.hline(bx1, bx2, 22, cd[4])  # 3/4 lit top edge of shelf
        c.hline(bx1, bx2, 23, dw[0])  # shelf front shadow

        c.hline(bx1, bx2, 31, wd[5])  # stepped glowing bottle riser
        c.hline(bx1, bx2, 32, dw[1])

    # Vertical Mahogany Mullion Pillars between Bays (x=22..23 & x=40..41, y=9..33)
    for px in (4, 22, 40, 58):
        c.fill_rect(px, 9, px + 1, 33, dw[3])
        c.vline(px, 9, 33, wd[4])
        # Tiny warm brass sconce accent on middle pillars
        if px in (22, 40):
            c.set(px, 15, yl[5])
            c.set(px + 1, 16, or_[4])

    # Helper to draw crisp recognizable bottles on backbar shelves
    def draw_bottle(x: int, base_y: int, w: int, h: int, body: RGBA, hi: RGBA, cap: RGBA, label: RGBA | None = None) -> None:
        top_y = base_y - h + 1
        # Bottle neck & cap
        neck_x = x + (w - 1) // 2
        c.set(neck_x, top_y, cap)
        c.set(neck_x, top_y + 1, body)
        # Bottle body
        c.fill_rect(x, top_y + 2, x + w - 1, base_y, body)
        c.vline(x, top_y + 2, base_y, hi)
        if label is not None and h >= 5:
            ly = top_y + 3
            c.hline(x, x + w - 1, ly, label)
            if h >= 6:
                c.hline(x, x + w - 1, ly + 1, label)

    # Populate Upper Liquor Shelf (resting at base_y = 21) across the 3 bays:
    # Bay 1 (6..21): Japanese Single Malt Whiskies (Yamazaki/Hibiki amber decanters)
    draw_bottle(8, 21, 3, 6, or_[3], yl[5], yl[4], wh[5])
    draw_bottle(12, 21, 2, 6, fw[2], or_[4], dw[0], cr[5])
    draw_bottle(15, 21, 3, 5, or_[4], yl[5], dw[1], wh[6])
    draw_bottle(19, 21, 2, 6, rd[2], rd[4], yl[4], cr[4])

    # Bay 2 (24..39): Emerald Chartreuse/Midori, Blue Gin, Ruby Campari & Reserve Bourbon
    draw_bottle(26, 21, 2, 6, gr[3], gr[5], wh[5], yl[5])
    draw_bottle(29, 21, 3, 6, gl[3], gl[5], st_c := cw[5], wh[6])
    draw_bottle(33, 21, 2, 6, rd[3], rd[5], yl[4], wh[5])
    draw_bottle(36, 21, 3, 5, or_[3], yl[4], dw[0], cr[5])

    # Bay 3 (42..57): Cobalt Curacao, Aged Rum, Amaro & Tall Vodka/Sake bottles
    draw_bottle(44, 21, 2, 6, bl[3], bl[5], wh[6], cw[5])
    draw_bottle(47, 21, 3, 6, fw[1], or_[3], yl[5], cr[5])
    draw_bottle(51, 21, 2, 5, tl[3], tl[5], yl[4], wh[5])
    draw_bottle(54, 21, 3, 6, or_[2], or_[4], rd[4], cr[5])

    # Populate Lower Liquor Shelf (resting at base_y = 30) across the 3 bays:
    # Bay 1
    draw_bottle(7, 30, 2, 6, dw[1], wd[4], yl[4], cr[5])
    draw_bottle(10, 30, 3, 6, or_[3], yl[5], dw[0], wh[6])
    draw_bottle(14, 30, 2, 7, gr[2], gr[4], yl[5], cr[4])
    draw_bottle(17, 30, 3, 5, rd[3], or_[4], wh[5], yl[5])
    # Bay 2
    draw_bottle(25, 30, 3, 6, or_[4], yl[5], yl[4], wh[6])
    draw_bottle(29, 30, 2, 7, dw[1], rd[3], rd[4], cr[5])
    draw_bottle(32, 30, 3, 6, tl[2], tl[4], cw[5], wh[5])
    draw_bottle(36, 30, 2, 6, bl[2], bl[4], yl[4], wh[6])
    # Bay 3
    draw_bottle(43, 30, 3, 5, or_[3], yl[5], dw[0], cr[5])
    draw_bottle(47, 30, 2, 7, gr[3], gr[5], wh[6], wh[5])
    draw_bottle(50, 30, 3, 6, rd[2], rd[4], yl[4], cr[4])
    draw_bottle(54, 30, 3, 6, fw[2], or_[4], yl[5], wh[6])

    # 4. Protruding Lower Mahogany Backbar Credenza Cabinet (x=2..61, y=33..44)
    # 4px protruding 3/4 mahogany service counter ledge (y=33..36)
    _draw_top_plane(c, 2, 33, 61, 36, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)

    # Lower 4-Door Coffered Mahogany Cabinet Front (x=3..60, y=37..44)
    c.fill_rect(3, 37, 60, 44, dw[2])
    c.stroke_rect(3, 37, 60, 44, dw[0])
    for dx1, dx2 in ((5, 17), (19, 30), (33, 44), (46, 58)):
        c.stroke_rect(dx1, 38, dx2, 42, dw[1])
        c.fill_rect(dx1 + 1, 39, dx2 - 1, 41, wd[2])
        c.hline(dx1 + 1, dx2 - 1, 39, wd[3])
    # Gleaming brass door knobs
    for kx in (16, 20, 43, 47):
        c.set(kx, 40, yl[5])
    # Base plinth
    c.hline(4, 59, 43, dw[1])

    c.save("jp-j11-cocktail-bar-back")


# ==============================================================================
# 5. jp-j11-cocktail-bar-cnt (64x32, 4x2, Class B)
# Unmanned polished dark-wood cocktail bar counter lined with three leather
# barstools, brass rail, crystal glasses and cocktail shaker. NO people!
# ==============================================================================
def gen_cocktail_bar_cnt() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]
    mp = P["maple"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    cr = P["cream"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow under Counter & 3 Barstools
    c.shadow_rect(3, 22, 60, 26, pv[0], pv[1])
    for scx in (15, 32, 49):
        c.shadow_oval(scx + 0.5, 29.0, 5.2, 2.0, pv[0], pv[1])

    # 2. Polished Dark-Mahogany Cocktail Bar Counter (x=3..60, y=4..25)
    # Textbook Class B 7px deep 3/4 varnished mahogany slab top (x=3..60, y=4..10)
    _draw_top_plane(c, 3, 4, 60, 10, dw[0], dw[3], wd[3], wd[4], cd[5], dw[0], grain=True)
    # Glossy lacquer reflection sheen bands across bar top
    c.hline(8, 22, 6, wd[5])
    c.hline(36, 48, 6, wd[5])

    # Coffered Dark-Wood Bar Front Facade (x=4..59, y=11..25)
    c.fill_rect(4, 11, 59, 25, dw[1])
    c.stroke_rect(4, 11, 59, 25, dw[0])
    # Warm subtle amber under-bar LED wash at y=11
    c.hline(5, 58, 11, fw[2])
    # 4 recessed mahogany wainscoting panels
    for px1, px2 in ((6, 17), (19, 30), (33, 44), (46, 57)):
        c.stroke_rect(px1, 13, px2, 21, dw[0])
        c.fill_rect(px1 + 1, 14, px2 - 1, 20, dw[3])
        c.hline(px1 + 1, px2 - 1, 14, wd[3])
        c.vline(px1 + 1, 14, 20, wd[3])
    # Dark stone/wood toe-kick plinth (y=24..25)
    c.fill_rect(4, 24, 59, 25, dw[0])

    # Gleaming Horizontal Brass Footrail running across the lower counter front (y=22..23)
    for bx in (7, 23, 40, 56):
        c.set(bx, 23, yl[2])  # brass mounting brackets
    c.hline(5, 58, 22, yl[4])
    for hx in range(6, 57, 4):
        c.set(hx, 22, yl[5])  # polished brass specular highlights

    # 3. Bartending Tabletop Props on the Mahogany Bar Top (NO people!)
    # (a) Left (x=9..19, y=1..8): Black Bar Spill Mat + Chrome Cocktail Shaker + Brass Jigger
    c.fill_rect(9, 6, 19, 8, kr[1])
    c.hline(9, 19, 6, kr[2])
    # Chrome 3-piece Cobbler Cocktail Shaker (x=11..13, y=1..7)
    c.set(12, 1, wh[6])  # cap tip
    c.hline(11, 13, 2, st[5])
    c.fill_rect(11, 3, 13, 7, st[4])
    c.vline(11, 3, 7, st[6])
    c.vline(13, 3, 7, st[2])
    # Tiny double-cone brass jigger beside shaker (x=16..17, y=5..7)
    c.fill_rect(16, 5, 17, 7, yl[4])
    c.set(16, 5, yl[5])

    # (b) Center (x=26..37, y=2..8): Cut-Crystal Whisky Rocks Glass & Martini Coupe on Coasters
    # Coaster 1 + Amber Old-Fashioned Rocks Glass (x=27..29, y=4..8)
    c.hline(27, 29, 8, cr[4])
    c.fill_rect(27, 5, 29, 7, or_[4])
    c.hline(27, 29, 4, gl[6])
    c.set(28, 5, wh[6])  # crystal ice sphere glint
    # Coaster 2 + Ruby Manhattan / Martini Glass (x=33..37, y=2..8)
    c.hline(34, 36, 8, cr[4])
    c.set(35, 7, gl[5])
    c.set(35, 6, gl[6])
    c.hline(34, 36, 5, rd[4])
    c.hline(33, 37, 4, gl[6])
    c.set(36, 3, yl[5])  # lemon twist garnish

    # (c) Right (x=46..54, y=3..8): Warm Brass Table Candle Lamp & Leather Menu Folder
    c.fill_rect(46, 5, 48, 8, yl[3])
    c.fill_rect(46, 3, 48, 5, or_[4])
    c.set(47, 4, yl[5])
    c.set(47, 3, wh[6])  # warm candlelight core
    # Small upright dark-leather cocktail menu stand (x=51..54, y=4..8)
    c.fill_rect(51, 4, 54, 8, dw[0])
    c.fill_rect(52, 5, 53, 7, cr[5])

    # 4. Three Unmanned Oxblood-Leather High Barstools in Front (cx = 15, 32, 49)
    for scx in (15, 32, 49):
        # Flared circular chrome floor base (y=28..29)
        c.hline(scx - 3, scx + 3, 29, st[2])
        c.hline(scx - 2, scx + 2, 28, st[4])
        c.set(scx - 1, 28, st[6])
        # Central chrome pedestal column (y=19..27)
        c.fill_rect(scx - 1, 19, scx + 1, 27, st[3])
        c.vline(scx - 1, 19, 27, st[5])
        c.vline(scx + 1, 19, 27, st[1])
        # Chrome circular footrest ring around pedestal (y=23..24)
        c.hline(scx - 3, scx + 3, 23, st[4])
        c.set(scx - 3, 23, st[2])
        c.set(scx + 3, 23, st[2])
        c.set(scx - 1, 23, wh[6])

        # Plump 5px tall elliptical oxblood-leather seat cushion cap (y=14..18, rx=5)
        c.fill_ellipse(scx, 16.2, 5.0, 2.5, mp[0])  # leather outline & lower rim
        c.fill_ellipse(scx, 15.6, 4.3, 1.9, mp[3])  # crimson-oxblood top plane
        c.hline(scx - 2, scx + 1, 15, mp[4])
        c.hline(scx - 2, scx, 14, pk[3])  # top-left leather specular sheen
        # Tiny brass upholstery studs along lower cushion band (y=17)
        for tx in (scx - 3, scx, scx + 3):
            c.set(tx, 17, yl[4])

    c.save("jp-j11-cocktail-bar-cnt")


# ==============================================================================
# 6. jp-j11-jazz-upright-piano (48x48, 3x3, Class A)
# Glossy dark upright jazz-club piano with warm brass banker lamp, open sheet
# music and padded wooden piano bench. NO people!
# ==============================================================================
def gen_jazz_upright_piano() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    tl = P["tile"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    mp = P["maple"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground Contact Shadows under Upright Piano & Foreground Bench
    c.shadow_rect(4, 37, 44, 41, pv[0], pv[1])
    c.shadow_rect(13, 42, 35, 46, pv[0], pv[1])

    # 2. Glossy Black Ebony Upright Piano Body (x=5..42, y=5..40)
    # Textbook Class A 6px deep 3/4 lacquered piano top lid (x=5..42, y=5..10)
    _draw_top_plane(c, 5, 5, 42, 10, kr[0], kr[1], kr[2], kr[3], kr[5], kr[0])
    # Glossy black piano lacquer diagonal reflection & warm lamp glow pool on lid
    c.line(9, 8, 12, 6, tl[3])
    c.line(10, 8, 13, 6, kr[5])
    c.fill_rect(20, 6, 27, 8, dw[3])  # warm amber light bounce around lamp base

    # Warm Polished-Brass Jazz Banker's Lamp perched on Top Lid (x=20..27, y=1..7)
    c.fill_rect(22, 6, 25, 7, yl[3])  # heavy brass base on piano top
    c.vline(23, 4, 6, yl[4])  # brass neck
    c.vline(24, 4, 6, yl[2])
    # Iconic horizontal cylindrical brass banker shade (x=20..27, y=1..3)
    c.fill_rect(20, 1, 27, 3, yl[4])
    c.hline(21, 26, 1, yl[5])
    c.set(22, 1, wh[6])  # polished brass glint
    c.hline(20, 27, 3, or_[4])
    c.hline(21, 26, 4, yl[5])  # warm downward incandescent glow slit!

    # Upper Front Acoustic Panel of Upright Piano (x=6..41, y=11..20)
    c.fill_rect(6, 11, 41, 20, kr[1])
    c.stroke_rect(6, 11, 41, 20, kr[0])
    # Left & Right recessed glossy ebony frames with brass hinge accents
    for fx1, fx2 in ((8, 15), (32, 39)):
        c.stroke_rect(fx1, 12, fx2, 19, kr[0])
        c.fill_rect(fx1 + 1, 13, fx2 - 1, 18, kr[2])
        c.line(fx1 + 1, 17, fx1 + 4, 14, kr[4])  # glossy lacquer highlight
    c.set(8, 11, yl[4])
    c.set(39, 11, yl[4])

    # Open 2-Page Jazz Sheet Music Booklet on Brass Music Desk (x=17..30, y=12..20)
    c.hline(16, 31, 20, yl[3])  # brass sheet-music ledge
    # Left page (x=17..23, y=12..19) & Right page (x=24..30, y=12..19)
    c.fill_rect(17, 12, 23, 19, cr[6])
    c.fill_rect(24, 12, 30, 19, cr[5])
    c.vline(23, 12, 19, cr[2])  # center spine crease
    # Warm golden top illumination from the banker lamp above
    c.hline(18, 29, 12, yl[5])
    # Pixel musical staff lines & jazz eighth-note clusters
    for sy in (14, 16, 18):
        c.hline(18, 22, sy, cr[2])
        c.hline(25, 29, sy, cr[2])
    for nx, ny in ((19, 14), (21, 16), (20, 18), (26, 14), (28, 15), (27, 18)):
        c.set(nx, ny, kr[1])

    # Protruding 3/4 Piano Keybed & Ebony Cheek Blocks (x=4..43, y=20..27)
    # Left & Right side cheek arms (x=4..7 & x=40..43, y=19..27, 5px top depth)
    _draw_top_plane(c, 4, 19, 7, 23, kr[0], kr[1], kr[2], kr[3], kr[5], kr[0])
    c.fill_rect(4, 24, 7, 27, kr[1])
    c.stroke_rect(4, 24, 7, 27, kr[0])

    _draw_top_plane(c, 40, 19, 43, 23, kr[0], kr[1], kr[2], kr[3], kr[4], kr[0])
    c.fill_rect(40, 24, 43, 27, kr[1])
    c.stroke_rect(40, 24, 43, 27, kr[0])

    # Red velvet keyrail felt strip at back of keys (x=8..39, y=21)
    c.hline(8, 39, 21, rd[3])
    # Crisp 88-Key Ivory & Ebony Keyboard Plane (x=8..39, y=22..25)
    for kx in range(8, 40):
        c.vline(kx, 22, 25, wh[6] if kx % 2 == 0 else cw[4])
    # Grouped 2-3 ebony black sharp/flat keys along upper half (y=22..23)
    for kx in range(9, 39):
        if (kx - 8) % 7 in (1, 2, 4, 5, 6):
            c.vline(kx, 22, 23, kr[0])
    # Keybed front rail & brass lock keyhole (y=26..27)
    c.hline(8, 39, 26, kr[3])
    c.hline(8, 39, 27, kr[0])
    c.set(23, 26, yl[4])

    # Lower Upright Piano Soundboard, Toe-Legs & 3 Brass Pedals (x=5..42, y=28..39)
    c.fill_rect(6, 28, 41, 38, kr[1])
    c.stroke_rect(6, 28, 41, 38, kr[0])
    c.stroke_rect(10, 29, 37, 35, kr[0])
    c.fill_rect(11, 30, 36, 34, kr[2])
    # Left & Right piano support toe blocks with brass casters (x=5..8 & x=39..42, y=28..39)
    for lx in (5, 39):
        c.fill_rect(lx, 28, lx + 3, 39, kr[1])
        c.stroke_rect(lx, 28, lx + 3, 39, kr[0])
        c.vline(lx + 1, 28, 38, kr[3])
        c.hline(lx + 1, lx + 2, 39, yl[3])
    # 3 Gleaming Brass Foot Pedals at bottom center (y=37..39)
    for px in (21, 23, 26):
        c.vline(px, 37, 38, yl[5])

    # 3. Unmanned Padded Wooden Jazz Piano Bench in Front (x=14..33, y=31..45)
    # Textbook view34-guide.png seat: 5px deep tufted cushion top (y=31..35) + wood apron + 4 legs!
    _draw_top_plane(c, 14, 31, 33, 36, dw[0], mp[1], mp[2], mp[3], mp[4], dw[0])
    # Tufted leather button dimples on bench cushion
    for bx in (18, 23, 29):
        c.set(bx, 33, mp[0])
    # Mahogany bench apron (y=36..37)
    c.fill_rect(14, 36, 33, 37, wd[2])
    c.hline(15, 32, 36, wd[4])
    c.hline(14, 33, 37, dw[0])
    # Brass height-adjustment knobs on bench sides
    c.set(14, 36, yl[4])
    c.set(33, 36, yl[4])

    # Rear legs (tucked 2px higher & darker for 3/4 depth: y=38..42)
    c.fill_rect(17, 38, 18, 42, dw[1])
    c.fill_rect(29, 38, 30, 42, dw[1])
    # Front legs (brighter mahogany down to y=45)
    for flx in (15, 31):
        c.fill_rect(flx, 38, flx + 1, 45, wd[3])
        c.vline(flx, 38, 44, wd[4])
        c.hline(flx, flx + 1, 45, dw[0])

    c.save("jp-j11-jazz-upright-piano")


# ==============================================================================
# 7. jp-j11-darts-arcade-cab (32x48, 2x3, Class A)
# Sleek black-and-cyan Japanese darts-bar electronic soft-tip dartboard cabinet
# with glowing target ring and top score monitor.
# ==============================================================================
def gen_darts_arcade_cab() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    gr = P["green"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Ground Contact Shadow
    c.shadow_rect(4, 43, 28, 46, pv[0], pv[1])

    # 2. Top Score-Monitor Header Box (x=5..26, y=2..14)
    # Textbook Class A 5px deep 3/4 top housing plane (x=5..26, y=2..6)
    _draw_top_plane(c, 5, 2, 26, 6, kr[0], kr[1], kr[2], kr[3], kr[5], kr[0])
    # Glowing cyan LED marquee bar across top crown edge
    c.hline(8, 23, 4, gl[5])
    c.hline(10, 21, 4, wh[6])

    # Widescreen Top Score LCD Monitor (x=5..26, y=7..14)
    c.fill_rect(5, 7, 26, 14, kr[0])
    c.fill_rect(6, 8, 25, 13, nv[1])
    # DARTSLIVE / PHOENIX style split scoreboard graphics (NO human faces — pure score UI!)
    c.hline(6, 25, 8, bl[4])
    c.fill_rect(7, 10, 11, 12, gl[5])  # P1 cyan score block "501"
    c.set(8, 11, wh[6])
    c.set(10, 11, wh[6])
    # Center cricket marks
    c.vline(15, 9, 13, yl[5])
    c.vline(16, 9, 13, yl[4])
    c.fill_rect(20, 10, 24, 12, pk[4])  # P2 magenta score block "501"
    c.set(21, 11, wh[6])
    c.set(23, 11, wh[6])

    # 3. Main Sleek Black-and-Cyan Dartboard Cabinet Body (x=4..27, y=15..44)
    c.fill_rect(4, 15, 27, 44, kr[1])
    c.stroke_rect(4, 15, 27, 44, kr[0])
    # Vertical glowing electric-cyan LED side wing strips (x=5 & x=26, y=16..42)
    for lx in (5, 26):
        c.vline(lx, 16, 42, tl[4])
        for gy in range(17, 41, 4):
            c.set(lx, gy, gl[6])
            c.set(lx, gy + 1, wh[6])

    # Recessed matte dark target backboard (x=6..25, y=15..33)
    c.fill_rect(6, 15, 25, 33, kr[2])
    c.hline(6, 25, 15, kr[0])

    # Iconic Circular Electronic Soft-Tip Dartboard with Glowing Cyan Halo Ring (cx=15.5, cy=24.0)
    # Outer black number catch ring (r=7.8)
    c.fill_ellipse(15.5, 24.0, 7.8, 7.8, kr[0])
    # Glowing electric cyan LED target ring (r=5.8..6.9)
    c.fill_ring(15.5, 24.0, 6.9, 5.6, gl[5])
    for ax, ay in ((15, 17), (16, 17), (9, 24), (22, 24), (15, 31), (16, 31)):
        c.set(ax, ay, wh[6])  # intense LED ring hotspots

    # Inner soft-tip spider segments (clean 8-sector radial red/blue & black/white dartboard!)
    import math

    for y in range(19, 30):
        for x in range(10, 22):
            dx = x - 15.5
            dy = y - 24.0
            d2 = dx * dx + dy * dy
            if d2 <= 30.0:
                ang = math.atan2(dy, dx)  # -pi..pi
                sector = int(((ang + math.pi) / (2.0 * math.pi)) * 8.0) % 8
                even_sec = (sector % 2 == 0)
                if d2 <= 2.0:
                    col = rd[5]  # inner bullseye
                elif d2 <= 5.2:
                    col = tl[4]  # outer bull ring
                elif 18.5 <= d2 <= 30.0:
                    # Outer double ring: alternating red & blue
                    col = rd[4] if even_sec else bl[4]
                elif 9.0 <= d2 <= 13.5:
                    # Inner triple ring: alternating red & blue
                    col = rd[4] if even_sec else bl[4]
                else:
                    # Single scoring wedges: alternating crisp white & dark charcoal
                    col = wh[5] if even_sec else kr[1]
                c.set(x, y, col)
    # Clean crisp bullseye center pixel pair
    c.fill_rect(15, 23, 16, 24, rd[5])
    c.set(15, 23, wh[6])

    # 4. Protruding 3/4 Control Deck & Lower Coin/Card Cabinet (x=5..26, y=34..44)
    # 4px protruding control shelf (y=34..37)
    _draw_top_plane(c, 5, 34, 26, 37, kr[0], kr[2], kr[3], kr[4], st[4], kr[0])
    # Glowing IC card reader pad (left), round green/yellow buttons (center), 3 house darts (right)
    c.fill_rect(7, 35, 10, 36, gl[5])  # DARTSLIVE IC card reader
    c.set(13, 35, gr[5])  # start button
    c.set(15, 35, yl[5])  # select button
    c.set(19, 35, rd[4])  # resting red/cyan house darts
    c.set(21, 35, gl[6])
    c.set(23, 35, pk[4])

    # Lower steel service door, speaker grille & coin acceptor (x=6..25, y=38..43)
    c.fill_rect(6, 38, 25, 43, kr[1])
    c.stroke_rect(7, 38, 16, 42, kr[0])
    for sy in (39, 41):
        c.hline(9, 14, sy, kr[3])  # woofer speaker vents
    # Chrome coin mech & glowing red coin slot on right (x=18..23, y=38..42)
    c.fill_rect(18, 38, 23, 42, kr[2])
    c.stroke_rect(18, 38, 23, 42, kr[0])
    c.set(20, 39, rd[5])  # glowing 100-yen coin entry
    c.fill_rect(20, 41, 21, 41, st[4])  # coin return cup

    # Sturdy leveler feet
    c.fill_rect(5, 44, 8, 45, kr[0])
    c.fill_rect(23, 44, 26, 45, kr[0])

    c.save("jp-j11-darts-arcade-cab")


# ==============================================================================
# 8. jp-j11-pool-billiard-tbl (64x32, 4x2, Class B)
# Classic emerald-felt bar billiard pool table with wooden rails, racked
# colored balls, white cue ball and two resting cues.
# ==============================================================================
def gen_pool_billiard_tbl() -> None:
    c = Canvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    kr = P["kuro"]
    st = P["steel"]
    gr = P["green"]
    fl = P["foliage"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    bl = P["blue"]
    pk = P["pink"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground Contact Shadows under Heavy Turned Legs & Table Undercarriage
    c.shadow_rect(5, 24, 59, 28, pv[0], pv[1])
    for lx in (7, 31, 56):
        c.shadow_oval(lx + 0.5, 29.0, 4.0, 1.8, pv[0], pv[1])

    # 2. Orthographic 3/4 Pool Table Top Frame & Mahogany Rails (x=3..60, y=3..19)
    # Outer mahogany rail frame
    c.fill_rect(3, 3, 60, 19, wd[3])
    c.stroke_rect(3, 3, 60, 19, dw[0])
    # Top-left lit rail sheen
    c.hline(4, 59, 4, wd[5])
    c.vline(4, 4, 17, wd[5])
    c.hline(4, 59, 18, cd[4])  # 1px crisp front mahogany rail bevel highlight
    c.hline(4, 59, 19, dw[0])  # 1px overhang seam

    # Tiny ivory diamond rail sights spaced cleanly along top & bottom mahogany rails
    for sx in (12, 19, 25, 38, 44, 51):
        c.set(sx, 4, cr[5])
        c.set(sx, 18, cr[5])
    for sy in (9, 13):
        c.set(4, sy, cr[5])
        c.set(59, sy, cr[5])

    # Gleaming Brushed-Chrome Corner Castings (4 corners of the rail frame)
    for cx1, cy1 in ((3, 3), (57, 3), (3, 16), (57, 16)):
        c.fill_rect(cx1, cy1, cx1 + 3, cy1 + 2, st[4])
        c.set(cx1 + 1, cy1, wh[6])
        c.set(cx1, cy1, kr[0])

    # 3. Recessed Emerald-Green Wool Baize Playing Bed (x=6..57, y=6..16)
    c.fill_rect(6, 6, 57, 16, gr[3])
    # Raised rubber cushion inner banking (1px vibrant bevel + 1px sunken bed shadow on top & left)
    c.hline(6, 57, 6, gr[1])
    c.hline(7, 56, 7, gr[2])  # top cushion cast shadow onto baize
    c.vline(6, 6, 16, gr[1])
    c.vline(7, 7, 15, gr[2])  # left cushion cast shadow onto baize
    c.hline(7, 56, 16, gr[4])  # bottom cushion catching top-left light
    c.vline(57, 7, 16, gr[4])
    # Subtle brushed felt sheen in center-left baize
    c.fill_rect(11, 8, 28, 13, gr[3])
    for fx, fy in ((13, 9), (18, 10), (23, 9), (34, 10)):
        c.set(fx, fy, fl[4])
    # Subtle baize head-string line at x=19
    for hy in range(8, 16, 2):
        c.set(19, hy, tl[3])

    # 6 Dark Leather & Pocket Openings (4 corners + 2 center side pockets)
    pockets = [(6, 6), (31, 5), (56, 6), (6, 15), (31, 16), (56, 15)]
    for px, py in pockets:
        c.fill_rect(px, py, px + 1, py + 1, kr[0])

    # 4. Billiard Balls & Resting Maple Cues on the Emerald Felt
    # (a) Crisp White Cue Ball on left head spot (x=16..17, y=10..11)
    c.set(17, 12, gr[1])  # contact shadow on felt
    c.fill_rect(16, 10, 17, 11, cw[4])
    c.set(16, 10, wh[6])  # crisp highlight

    # (b) Tight Triangular Rack of Colorful Numbered Pool Balls on right foot spot (x=41..48, y=8..14)
    # Drop shadow under ball rack
    c.fill_rect(42, 9, 49, 15, gr[1])
    # Apex ball (x=41, y=11): 1-Yellow
    rack_balls = [
        # col 1 (apex)
        (41, 11, yl[5]),
        # col 2
        (43, 10, bl[4]),
        (43, 12, rd[4]),
        # col 3 (center 8-ball black!)
        (45, 9, pk[3]),
        (45, 11, kr[0]),
        (45, 13, gr[5]),
        # col 4
        (47, 8, or_[4]),
        (47, 10, rd[2]),
        (47, 12, yl[4]),
        (47, 14, bl[5]),
    ]
    for bx, by, bcol in rack_balls:
        c.fill_rect(bx, by, bx + 1, by + 1, bcol)
        # Pinpoint specular dot on top-left pixel (white stripe/glint; subtle grey on 8-ball)
        if bcol == kr[0]:
            c.set(bx, by, wh[5])
        elif bcol != yl[5]:
            c.set(bx, by, wh[6] if (bx + by) % 3 == 0 else bcol)

    # (c) Two Resting Maple & Darkwood Billiard Cues lying across Left/Center Table (NO people!)
    # Cue 1: angled slightly from bottom-left rail across green felt (x=9..30, y=15..13)
    c.line(9, 16, 15, 15, dw[1])   # darkwood butt wrap
    c.line(16, 15, 29, 13, cr[5])  # smooth maple shaft
    c.set(30, 13, bl[4])           # blue chalked cue tip!
    # Cue 2: resting nearly parallel just below (x=11..32, y=18..15)
    c.line(11, 18, 17, 17, wd[1])
    c.line(18, 17, 31, 15, cr[4])
    c.set(32, 15, bl[4])

    # 5. Thick 3/4 Front Mahogany Cabinet Apron, Leather Pocket Drops & Heavy Turned Legs (y=20..29)
    # Sculpted mahogany front skirt/apron (x=4..59, y=20..23)
    c.fill_rect(4, 20, 59, 23, dw[2])
    c.hline(5, 58, 20, wd[3])
    c.hline(4, 59, 23, dw[0])
    # Recessed decorative panels & central brass maker nameplate on front apron
    c.stroke_rect(11, 21, 28, 22, dw[1])
    c.stroke_rect(35, 21, 52, 22, dw[1])
    c.fill_rect(30, 21, 33, 22, yl[4])  # brass maker plaque

    # Dark leather pocket net drops peeking beneath front corners & center side pocket
    for net_x in (5, 31, 57):
        c.fill_rect(net_x, 20, net_x + 1, 23, kr[1])
        c.set(net_x, 22, kr[3])

    # Rear legs peeking slightly behind & higher in dark shadow (y=24..26)
    for rlx in (10, 52):
        c.fill_rect(rlx, 24, rlx + 2, 26, dw[0])

    # 3 Heavy Turned Mahogany Front Legs (Left x=5..9, Center x=30..33, Right x=54..58, y=24..29)
    for lx1, lx2 in ((5, 9), (30, 33), (54, 58)):
        c.fill_rect(lx1, 24, lx2, 27, dw[3])
        c.vline(lx1 + 1, 24, 27, wd[4])
        c.vline(lx1, 24, 27, dw[0])
        c.vline(lx2, 24, 27, dw[0])
        # Tapered turned ankle & gleaming brass leveling foot (y=28..29)
        c.fill_rect(lx1 + 1, 28, lx2 - 1, 28, dw[2])
        c.hline(lx1 + 1, lx2 - 1, 29, yl[4])
        c.set(lx1 + 1, 29, yl[5])

    c.save("jp-j11-pool-billiard-tbl")


# ==============================================================================
# 9. jp-j11-snackbar-velvet-st (48x32, 3x2, Class B)
# Retro Showa Japanese snack-bar crimson velvet booth seat and small table
# topped with kept shochu bottle, silver ice bucket and glass. NO people!
# ==============================================================================
def gen_snackbar_velvet_st() -> None:
    c = Canvas(48, 32)
    mp = P["maple"]
    rd = P["red"]
    pk = P["pink"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    fl = P["foliage"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground Contact Shadows under Velvet Booth & Cocktail Table
    c.shadow_rect(3, 21, 42, 25, pv[0], pv[1])
    c.shadow_rect(15, 27, 45, 30, pv[0], pv[1])

    # 2. Retro Showa Crimson-Velvet Corner Booth Banquette (x=3..41, y=2..23)
    # 5px deep plush crimson velvet top bolster with vintage gold piping (x=3..41, y=2..6)
    _draw_top_plane(c, 3, 2, 41, 6, mp[0], rd[1], rd[2], rd[3], pk[3], mp[0])
    c.hline(4, 40, 5, yl[4])  # retro Showa gold-piped bolster seam!

    # Scalloped / Diamond-Tufted Crimson Velvet Backrest (x=10..41, y=7..13)
    c.fill_rect(10, 7, 41, 13, rd[2])
    c.vline(41, 7, 13, mp[0])
    # Plush vertical velvet pleats & gold button tufts
    for vx in range(12, 40, 5):
        c.vline(vx, 7, 12, rd[3])
        c.vline(vx + 1, 7, 11, pk[3])  # crushed-velvet vertical sheen
        c.vline(vx + 3, 7, 13, mp[1])  # deep pleat shadow
        c.set(vx + 3, 9, yl[4])        # vintage brass button tuft!
        c.set(vx + 1, 11, mp[0])

    # Plush 5px Deep Crimson Velvet Seat Cushion (x=10..41, y=13..17) + Dark Walnut Base (y=18..22)
    for y in range(13, 18):
        for x in range(10, 42):
            col = rd[3] if (y <= 15 and x < 34) else rd[2]
            if (x - 10) % 7 == 0:
                col = mp[1]
            c.set(x, y, col)
    c.hline(11, 32, 14, pk[3])  # velvet seat catchlight
    c.hline(10, 41, 17, yl[3])  # gold seat piping edge
    c.fill_rect(10, 18, 41, 22, dw[1])
    c.hline(10, 41, 18, dw[3])
    c.hline(10, 41, 22, dw[0])

    # Left Wrap-Around Corner Velvet Armrest Wing (x=3..10, y=6..24)
    _draw_top_plane(c, 3, 6, 10, 11, mp[0], rd[1], rd[2], rd[3], pk[3], mp[0])
    c.fill_rect(3, 12, 10, 24, rd[2])
    c.stroke_rect(3, 12, 10, 24, mp[0])
    c.fill_rect(5, 13, 8, 20, rd[3])
    c.vline(5, 13, 19, pk[3])
    c.fill_rect(3, 21, 10, 24, dw[1])
    c.stroke_rect(3, 21, 10, 24, dw[0])
    c.hline(4, 9, 23, yl[3])  # brass kick trim

    # 3. Foreground Retro Walnut & Brass Snack-Bar Table (x=15..44, y=15..29)
    # 6px deep glossy dark-walnut 3/4 tabletop (x=15..44, y=15..20) + gold brass trim edge (y=21)
    _draw_top_plane(c, 15, 15, 44, 20, dw[0], dw[3], wd[3], wd[4], cd[4], dw[0], grain=True)
    c.hline(16, 43, 20, yl[4])  # gleaming Showa gold-brass table moulding!
    c.set(20, 20, yl[5])
    c.set(34, 20, yl[5])
    c.hline(15, 44, 21, dw[0])

    # Twin Retro Black-and-Brass Pedestal Table Legs (x=21..23 & x=36..38, y=22..29)
    for px in (21, 36):
        c.fill_rect(px, 22, px + 2, 27, kr[1])
        c.vline(px + 1, 22, 27, yl[3])  # brass column flute
        c.hline(px - 2, px + 4, 28, kr[1])
        c.hline(px - 1, px + 3, 28, yl[4])  # brass pedestal foot cap
        c.hline(px - 2, px + 4, 29, kr[0])

    # 4. Iconic Showa "Bottle-Keep" Set on the Tabletop (NO people!)
    # (a) Left: Kept Glass Shochu Bottle with White Name-Tag Necklace (x=18..22, y=9..18)
    c.set(20, 9, yl[4])  # gold screw cap
    c.set(20, 10, gl[4])  # bottle neck
    c.fill_rect(19, 11, 21, 18, gl[3])  # bottle body
    c.vline(19, 11, 18, gl[5])
    c.fill_rect(19, 14, 21, 17, or_[3])  # amber barley shochu / whisky fill level
    # Hanging white "Bottle-Keep" customer name tag!
    c.fill_rect(20, 12, 22, 14, wh[6])
    c.set(21, 13, rd[4])  # red hanko seal / name stroke

    # (b) Center: Brushed Silver Insulated Ice Bucket with Ice Cubes & Tongs (x=26..32, y=11..18)
    # Bucket cylinder body (y=13..18)
    c.fill_rect(26, 13, 32, 18, st[3])
    c.vline(26, 13, 18, kr[0])
    c.vline(32, 13, 18, kr[0])
    c.hline(27, 31, 18, kr[0])
    c.vline(27, 13, 17, st[6])  # bright brushed chrome highlight
    c.vline(31, 13, 17, st[1])
    # Elliptical 3/4 open top rim brimming with crystal ice cubes (y=11..13)
    c.hline(27, 31, 11, st[4])
    c.hline(27, 31, 12, cw[5])
    c.set(28, 12, wh[6])
    c.set(30, 12, gl[6])
    c.hline(27, 31, 13, st[5])
    # Arched silver bail handle / ice tongs resting on rim
    c.set(33, 13, st[5])
    c.set(33, 14, st[4])

    # (c) Right: Cut-Crystal Mizuwari Highball Glass & Small Snack Dish (x=35..42, y=13..18)
    # Highball glass (x=35..37, y=13..18)
    c.fill_rect(35, 13, 37, 18, gl[5])
    c.fill_rect(35, 15, 37, 17, cw[4])
    c.set(35, 13, wh[6])
    c.set(36, 15, wh[6])  # floating ice cube
    # Tiny cream ceramic otsumami snack saucer (x=39..42, y=17..18)
    c.hline(39, 42, 18, cr[4])
    c.hline(40, 41, 17, fl[4])  # salted edamame / pistachio snack

    c.save("jp-j11-snackbar-velvet-st")


# ==============================================================================
# 10. jp-j11-neon-cocktail-sgn (48x32, 3x2, Class A)
# Glowing cyan-and-pink bar wall neon tube sign shaped like a martini cocktail
# glass with olive and 'BAR' lettering.
# ==============================================================================
def gen_neon_cocktail_sgn() -> None:
    c = Canvas(48, 32)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    pk = P["pink"]
    mp = P["maple"]
    rd = P["red"]
    yl = P["yellow"]
    fl = P["foliage"]
    cr = P["cream"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Wall-Mount Drop Shadow beneath Cabinet Frame
    c.shadow_rect(4, 28, 44, 30, pv[0], pv[1])

    # 2. Textbook Class A 5px Deep 3/4 Dark-Steel Lightbox Sign Cabinet Housing (x=4..43, y=2..28)
    # 5px deep top housing plane (x=4..43, y=2..6) with transformer module & wall brackets
    _draw_top_plane(c, 4, 2, 43, 6, kr[0], kr[1], kr[2], kr[3], kr[5], kr[0])
    # Steel mounting brackets & high-voltage neon transformer box on top plane
    c.fill_rect(9, 1, 11, 3, st[3])
    c.set(10, 1, st[5])
    c.fill_rect(36, 1, 38, 3, st[3])
    c.set(37, 1, st[5])
    c.fill_rect(19, 3, 28, 4, kr[2])
    c.hline(20, 27, 3, st[4])

    # Front Matte-Dark Neon Backing Board & Steel Bezel (x=4..43, y=7..28)
    c.fill_rect(4, 7, 43, 28, kr[1])
    c.stroke_rect(4, 7, 43, 28, kr[0])
    c.fill_rect(5, 8, 42, 27, nv[0])  # deep midnight indigo-black acrylic face

    # 3. Dual-Color Glowing Rounded Outer Neon Border Tube (x=6..41, y=9..26)
    # Atmospheric neon halo inside board first
    c.stroke_rect(7, 10, 40, 25, nv[1])
    # Top & Left border tube: Electric Cyan
    c.hline(7, 39, 9, gl[5])
    c.hline(8, 22, 9, gl[6])
    c.vline(6, 10, 25, gl[5])
    c.vline(6, 11, 20, gl[6])
    # Bottom & Right border tube: Hot Neon Pink
    c.hline(8, 40, 26, pk[4])
    c.hline(24, 39, 26, pk[5])
    c.vline(41, 10, 25, pk[4])
    c.vline(41, 14, 24, pk[5])
    # Black insulated tube tie-backs at corners
    for cx0, cy0 in ((6, 9), (41, 9), (6, 26), (41, 26)):
        c.set(cx0, cy0, kr[2])

    # 4. Left Motif: Glowing Cyan-and-Pink Martini Cocktail Glass with Olive (x=8..22, y=10..24)
    # Soft teal/magenta neon glow aura on dark backing behind glass
    c.fill_rect(10, 12, 20, 17, nv[1])
    c.fill_rect(14, 18, 16, 23, nv[1])

    # Pink neon cocktail liquid surface line inside the V-bowl (x=11..19, y=14)
    c.hline(11, 19, 14, pk[4])
    c.hline(13, 17, 14, pk[5])

    # Diagonal cocktail pick & glowing lime-green neon olive (x=15..19, y=10..13)
    c.line(15, 14, 19, 10, cr[5])  # toothpick skewer
    c.fill_rect(16, 11, 17, 12, fl[5])  # glowing green neon olive
    c.set(16, 11, fl[6])
    c.set(17, 12, rd[4])  # red pimento dot!
    # Tiny floating neon bubbles above rim
    c.set(12, 11, pk[5])
    c.set(14, 10, wh[6])

    # Crisp Conical Martini Bowl in Electric Cyan + White Hot Core (top rim x=9..21, y=12 -> vertex x=15, y=18)
    c.hline(9, 21, 12, gl[6])
    c.set(10, 12, wh[6])
    c.set(20, 12, wh[6])
    c.line(9, 12, 15, 18, gl[6])
    c.line(21, 12, 15, 18, gl[5])
    c.set(11, 14, wh[6])
    c.set(15, 18, wh[6])
    # Vertical Stem (x=15, y=18..23) & Flat Base (x=12..18, y=24)
    c.vline(15, 19, 23, gl[6])
    c.vline(14, 19, 23, tl[2])  # cyan glow halo
    c.vline(16, 19, 23, tl[2])
    c.hline(12, 18, 24, gl[6])
    c.hline(14, 16, 24, wh[6])

    # 5. Right Motif: Bold Glowing Hot-Pink Neon 'BAR' Typography (x=23..39, y=12..24)
    # Soft crimson-magenta glow aura behind 'BAR' letters
    c.fill_rect(23, 12, 39, 21, mp[1])

    # Letter 'B' (x=24..27, y=13..20)
    c.vline(24, 13, 20, wh[6])
    c.hline(25, 26, 13, pk[5])
    c.hline(25, 26, 16, pk[5])
    c.hline(25, 26, 20, pk[5])
    c.vline(27, 14, 15, pk[4])
    c.vline(27, 17, 19, pk[5])

    # Letter 'A' (x=29..33, y=13..20)
    c.vline(29, 14, 20, pk[5])
    c.vline(33, 14, 20, pk[4])
    c.hline(30, 32, 13, wh[6])
    c.hline(30, 32, 17, pk[5])
    c.set(29, 15, wh[6])

    # Letter 'R' (x=35..38, y=13..20)
    c.vline(35, 13, 20, wh[6])
    c.hline(36, 37, 13, pk[5])
    c.vline(38, 14, 16, pk[4])
    c.hline(36, 37, 17, pk[5])
    c.set(37, 18, pk[5])
    c.vline(38, 19, 20, pk[5])

    # Double Neon Underline Flourish beneath 'BAR' (y=22..24: amber star + electric cyan bar)
    c.hline(24, 38, 23, gl[6])
    c.hline(27, 35, 23, wh[6])
    c.set(24, 22, yl[5])
    c.set(38, 22, yl[5])

    c.save("jp-j11-neon-cocktail-sgn")


ITEMS = [
    ("jp-j11-karaoke-sofa-tbl", 4, 2, "B"),
    ("jp-j11-karaoke-tv-rack", 3, 3, "A"),
    ("jp-j11-karaoke-front-dsk", 4, 2, "B"),
    ("jp-j11-cocktail-bar-back", 4, 3, "A"),
    ("jp-j11-cocktail-bar-cnt", 4, 2, "B"),
    ("jp-j11-jazz-upright-piano", 3, 3, "A"),
    ("jp-j11-darts-arcade-cab", 2, 3, "A"),
    ("jp-j11-pool-billiard-tbl", 4, 2, "B"),
    ("jp-j11-snackbar-velvet-st", 3, 2, "B"),
    ("jp-j11-neon-cocktail-sgn", 3, 2, "A"),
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
        "J11 Karaoke Box, Jazz Bar, Showa Snack Bar & Lounge - Batch j11_b04 (4x QA + 1x | fable-city.json)",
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
    gen_karaoke_sofa_tbl()
    gen_karaoke_tv_rack()
    gen_karaoke_front_dsk()
    gen_cocktail_bar_back()
    gen_cocktail_bar_cnt()
    gen_jazz_upright_piano()
    gen_darts_arcade_cab()
    gen_pool_billiard_tbl()
    gen_snackbar_velvet_st()
    gen_neon_cocktail_sgn()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
