#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b08
(강당·체육관 무대·졸업식·입학식 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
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


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash noise in [0, 999]."""
    n = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0x7FFFFFFF) % 1000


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


# ==============================================================================
# Shared 3/4 Top-Plane & Material Helpers
# ==============================================================================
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
    # Front bevel edge
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    # Overhang eave shadow
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_sakura_rosette(c: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """Draws a crisp 3x3 / 4x4 pink-white sakura paper flower blossom."""
    pk = P["pink"]
    wh = P["white"]
    rd = P["red"]
    c.set(cx, cy, wh[6] if bright else pk[5])
    c.set(cx - 1, cy, pk[5] if bright else pk[4])
    c.set(cx + 1, cy, pk[4] if bright else pk[3])
    c.set(cx, cy - 1, pk[5] if bright else pk[4])
    c.set(cx, cy + 1, pk[3] if bright else pk[2])
    c.set(cx, cy, rd[3] if not bright else pk[3])
    if bright:
        c.set(cx - 1, cy - 1, wh[5])


# ==============================================================================
# 1. jp-j08-gym-stage-podium (64x48, 4x3, Class A)
# 체육관 강당 무대 연단 (진홍 벨벳 커튼·원목 연단과 마이크·축하 화분·학교 교기, NO people)
# ==============================================================================
def gen_gym_stage_podium() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    mp = P["maple"]
    rd = P["red"]
    yl = P["yellow"]
    cr = P["cream"]
    kn = P["kinari"]
    nv = P["navy"]
    bl = P["blue"]
    fl = P["foliage"]
    pk = P["pink"]
    wh = P["white"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 62, 46, pv[0], pv[1])

    # --- 1. Proscenium Upper Wood Arch Beam (x=2..61, y=2..9, Class A 6px top plane) ---
    _draw_top_plane(c, 2, 2, 61, 9, dw[0], wd[2], wd[4], cd[4], cd[5], dw[1], grain=True)

    # --- 2. Back Acoustic Cream Stage Wall (x=13..50, y=10..32) ---
    for y in range(10, 33):
        for x in range(13, 51):
            base = cr[4] if (x + y * 2 < 74) else cr[3]
            if y in (10, 11):
                base = cr[2]
            # Vertical acoustic wood-batten groove every 6px
            if (x - 14) % 6 == 0:
                base = kn[2] if y > 12 else kn[1]
            c.set(x, y, base)

    # Back wall wooden baseboard
    c.hline(13, 50, 31, wd[3])
    c.hline(13, 50, 32, dw[1])

    # --- 3. Hanging Ceremonial School Crest Banner (x=23..40, y=13..22) ---
    # Gold hanging rod + cord
    c.hline(22, 41, 13, yl[4])
    c.set(22, 13, yl[5])
    c.set(41, 13, yl[3])
    # Deep crimson-navy ceremonial school crest flag with gold fringe
    c.fill_rect(24, 14, 39, 21, nv[1])
    c.stroke_rect(24, 14, 39, 21, nv[0])
    c.stroke_rect(25, 15, 38, 20, yl[3])
    # Gold school sakura-crest emblem in center (x=30..33, y=16..19)
    c.fill_rect(30, 16, 33, 19, yl[4])
    c.set(31, 16, yl[5])
    c.set(32, 16, yl[5])
    c.set(31, 17, nv[2])
    c.set(32, 18, yl[5])
    # Side gold honor lines on flag
    c.hline(27, 28, 17, yl[4])
    c.hline(35, 36, 17, yl[4])
    # Gold bottom fringe tassels
    for fx in range(24, 40):
        c.set(fx, 22, yl[4] if fx % 2 == 0 else yl[2])

    # --- 4. Raised Gymnasium Stage Deck & Front Apron (x=2..61, y=32..44) ---
    # 3/4 Polished Hinoki/Oak Stage Floor Top Plane (y=32..39)
    for y in range(32, 40):
        for x in range(2, 62):
            if x in (2, 61):
                c.set(x, y, dw[0])
                continue
            plank_row = (y - 32) // 2
            col = cd[5] if (x + (y - 32) * 3 < 52) else cd[4]
            if (y - 32) % 2 == 1:
                col = fw[4] if col == cd[4] else cd[4]
            if (x + plank_row * 7) % 11 == 0:
                col = cd[3]
            c.set(x, y, col)
    # Red ceremonial runner carpet in center of stage floor (x=23..40, y=33..39)
    for y in range(33, 40):
        for x in range(23, 41):
            if x in (23, 40):
                c.set(x, y, yl[3])
            else:
                c.set(x, y, rd[3] if (x + y) % 5 != 0 else rd[2])
    # Stage deck front nosing bevel (y=40) & apron front face (y=41..44)
    c.hline(3, 60, 40, cd[6])
    c.hline(23, 40, 40, rd[4])
    c.set(2, 40, dw[0])
    c.set(61, 40, dw[0])
    for y in range(41, 45):
        for x in range(2, 62):
            if x in (2, 61) or y == 44:
                c.set(x, y, dw[0])
            elif y == 41:
                c.set(x, y, dw[1])
            else:
                # Recessed stage front wood panels & brass air vents
                in_vent = (y == 42) and (x in range(9, 16) or x in range(48, 55))
                c.set(x, y, dw[1] if in_vent else (wd[3] if x < 38 else wd[2]))

    # Small center front step block (x=25..38, y=42..45)
    c.hline(25, 38, 42, cd[5])
    c.hline(26, 37, 42, rd[4])
    c.fill_rect(25, 43, 38, 44, wd[2])
    c.hline(26, 37, 43, rd[2])
    c.stroke_rect(25, 42, 38, 45, dw[0])
    c.hline(26, 37, 42, rd[4])

    # --- 5. Left & Right Parted Crimson Velvet Stage Curtains & Top Valance ---
    # Upper pleated crimson velvet valance (x=3..60, y=9..13)
    for x in range(3, 61):
        pleat = (x - 3) % 4
        if pleat == 0:
            v_hi, v_md, v_dk = rd[3], mp[3], mp[1]
        elif pleat in (1, 2):
            v_hi, v_md, v_dk = rd[4], rd[2], mp[2]
        else:
            v_hi, v_md, v_dk = mp[2], mp[1], mp[0]
        c.set(x, 9, mp[1])
        c.set(x, 10, v_hi)
        c.set(x, 11, v_md)
        c.set(x, 12, v_dk)
        # Scalloped golden fringe along bottom of valance
        fy = 13 if ((x // 3) % 2 == 0) else 12
        c.set(x, fy, yl[4] if pleat in (1, 2) else yl[3])

    # Left parted crimson velvet drape (x=3..15, y=12..38)
    for y in range(12, 39):
        # Gathered inward at tie-back waist y=25
        waist_pull = 2 if 22 <= y <= 27 else (1 if 18 <= y <= 31 else 0)
        x_end = 15 - waist_pull
        for x in range(3, x_end + 1):
            if x == 3 or y == 38:
                c.set(x, y, mp[0])
                continue
            if x == x_end:
                c.set(x, y, mp[1])
                continue
            fold = (x - 3 + (1 if y > 25 else 0)) % 3
            if fold == 0:
                col = mp[1]
            elif fold == 1:
                col = rd[3] if x < 10 else rd[2]
            else:
                col = mp[3]
            c.set(x, y, col)
        if y == 37:
            for fx in range(4, x_end):
                c.set(fx, y, yl[4] if fx % 2 == 0 else yl[2])
    # Gold braided tie-back cord on left curtain (y=24..26)
    c.hline(4, 13, 25, yl[4])
    c.hline(5, 12, 24, yl[5])
    c.vline(12, 26, 28, yl[3])

    # Right parted crimson velvet drape (x=48..60, y=12..38)
    for y in range(12, 39):
        waist_pull = 2 if 22 <= y <= 27 else (1 if 18 <= y <= 31 else 0)
        x_start = 48 + waist_pull
        for x in range(x_start, 61):
            if x == 60 or y == 38:
                c.set(x, y, mp[0])
                continue
            if x == x_start:
                c.set(x, y, mp[1])
                continue
            fold = (x - x_start) % 3
            if fold == 0:
                col = rd[3] if x < 55 else mp[4]
            elif fold == 1:
                col = mp[3]
            else:
                col = mp[1]
            c.set(x, y, col)
        if y == 37:
            for fx in range(x_start + 1, 60):
                c.set(fx, y, yl[4] if fx % 2 == 0 else yl[2])
    # Gold braided tie-back cord on right curtain
    c.hline(50, 59, 25, yl[4])
    c.hline(51, 58, 24, yl[5])
    c.vline(51, 26, 28, yl[3])

    # --- 6. Flanking Ceremonial Potted Bonsai Pine (left) & Floral Stand (right) ---
    # Left: Formal pine bonsai on crimson-draped pedestal stand (x=16..22, y=24..37)
    _draw_top_plane(c, 16, 30, 22, 33, dw[0], wd[2], wd[3], cd[4], cd[5], dw[1])
    c.fill_rect(17, 34, 21, 37, wd[2])
    c.stroke_rect(17, 34, 21, 37, dw[0])
    c.fill_rect(18, 34, 20, 36, rd[2])  # red cloth runner on plant stand
    # Blue-glazed ceramic bonsai pot (x=17..21, y=28..30)
    c.fill_rect(17, 28, 21, 29, bl[3])
    c.hline(17, 21, 28, bl[5])
    c.hline(17, 21, 30, nv[1])
    # Pine trunk & lush layered green needles (y=22..27)
    c.vline(19, 25, 27, wd[2])
    c.fill_ellipse(19, 24.5, 3.2, 2.2, fl[2])
    c.fill_ellipse(18.5, 24.0, 2.4, 1.6, fl[4])
    c.set(17, 23, fl[5])
    c.set(19, 23, fl[5])
    c.set(21, 24, fl[3])
    c.set(16, 25, fl[1])

    # Right: Festive Graduation Floral Urn on White Pedestal (x=41..47, y=23..37)
    _draw_top_plane(c, 41, 30, 47, 33, wh[0], wh[2], wh[4], wh[5], wh[6], wh[1])
    c.fill_rect(42, 34, 46, 37, wh[4])
    c.stroke_rect(42, 34, 46, 37, wh[0])
    c.vline(43, 34, 36, wh[6])
    # White urn cup & lush bouquet of pink sakura, red/yellow blooms & foliage
    c.fill_rect(42, 28, 46, 29, wh[5])
    c.hline(43, 45, 30, wh[2])
    c.fill_ellipse(44, 25.0, 3.3, 2.6, fl[3])
    _draw_sakura_rosette(c, 43, 24, bright=True)
    _draw_sakura_rosette(c, 45, 25, bright=False)
    c.set(44, 23, wh[6])
    c.set(42, 26, yl[5])
    c.set(46, 24, rd[4])
    c.set(44, 26, pk[5])

    # --- 7. Center Wooden Ceremonial Lectern & Gooseneck Microphones (x=26..37, y=20..39) ---
    # 3/4 Top Slanted Reading Surface of Lectern (x=25..38, y=23..28 -> 6px deep!)
    _draw_top_plane(c, 25, 23, 38, 28, dw[0], wd[2], wd[4], cd[4], cd[5], dw[1], grain=True)
    # White ceremonial speech scroll / binder resting on lectern top (x=28..35, y=24..26)
    c.fill_rect(28, 24, 35, 26, wh[6])
    c.hline(29, 34, 25, sl[4])
    c.set(28, 25, rd[3])  # red ceremonial ribbon bookmark

    # Twin gooseneck microphones rising from upper corners of lectern (x=29, x=34, y=20..23)
    c.vline(29, 21, 23, sl[4])
    c.set(30, 20, kr[1])
    c.set(29, 20, sl[5])
    c.vline(34, 21, 23, sl[4])
    c.set(33, 20, kr[1])
    c.set(34, 20, sl[5])

    # Sculpted Front Body of Wooden Lectern (x=26..37, y=29..38)
    for y in range(29, 38):
        for x in range(26, 38):
            if x in (26, 37):
                c.set(x, y, dw[0])
            elif x in (27, 36):
                c.set(x, y, cd[4] if x == 27 else wd[2])
            else:
                c.set(x, y, wd[3] if x < 33 else wd[2])
    # Recessed front molding & embossed golden school crest on lectern front
    c.stroke_rect(28, 30, 35, 36, dw[1])
    c.fill_rect(31, 31, 32, 33, yl[4])
    c.set(31, 31, yl[5])
    # Stepped wooden lectern plinth base (x=25..38, y=38..39)
    c.hline(25, 38, 38, cd[4])
    c.set(25, 38, dw[0])
    c.set(38, 38, dw[0])
    c.hline(25, 38, 39, dw[0])

    # Small water pitcher/glass side table beside lectern? Keep clean & crisp!
    c.save("jp-j08-gym-stage-podium")


# ==============================================================================
# 2. jp-j08-grand-piano-school (48x48, 3x3, Class A)
# 강당 검은 그랜드 피아노 (짙은 슬레이트/흑단·열린 덮개 속 금색 향판·흑백 건반·피아노 의자)
# ==============================================================================
def gen_grand_piano_school() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    kw = P["kawara"]
    sl = P["steel"]
    yl = P["yellow"]
    og = P["orange"]
    cd = P["cedar"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadows under grand piano & piano bench
    c.shadow_oval(23, 39, 16, 4.5, pv[0], pv[1])
    c.shadow_rect(12, 43, 27, 46, pv[0], pv[1])

    # --- 1. Rear Tapered Piano Leg (x=24..26, y=31..38) ---
    c.fill_rect(24, 31, 26, 37, kr[1])
    c.vline(24, 31, 36, kr[2])
    c.hline(24, 26, 38, yl[3])  # brass caster

    # --- 2. Brass Pedal Lyre Box in Center (x=18..22, y=33..41) ---
    c.vline(19, 33, 39, kr[1])
    c.vline(21, 33, 39, kr[1])
    c.hline(18, 22, 39, kr[0])
    c.set(18, 40, yl[4])
    c.set(20, 40, yl[5])
    c.set(22, 40, yl[4])

    # --- 3. Grand Piano Curved Rim Body & Golden Soundboard (x=6..40, y=14..34) ---
    # S-curved grand piano body width per row y=14..26 (wider bass left, graceful S-curve treble right)
    def rim_right(y: int) -> int:
        if y <= 16:
            return 32 + (y - 14) * 2
        if y <= 20:
            return 37
        if y <= 23:
            return 39
        return 40

    # Top open interior plane: Golden Cast-Iron Harp & Spruce Soundboard (y=15..26)
    for y in range(14, 27):
        rx2 = rim_right(y)
        rx1 = 7 if y >= 16 else 9
        for x in range(rx1, rx2 + 1):
            is_border = (x in (rx1, rx2)) or (y == 14) or (x == rx2 - 1)
            if is_border:
                c.set(x, y, kr[0] if (x == rx2 or y == 14) else kr[3])
            elif x == rx1 + 1:
                c.set(x, y, kr[2])
            else:
                # Golden harp plate + warm soundboard + diagonal silver/bronze strings
                str_mod = (x + y * 2) % 4
                if y in (16, 25) or x in (rx1 + 2, rx2 - 2):
                    col = yl[4]  # golden cast-iron perimeter frame
                elif (x - y) in (6, 14):
                    col = yl[5]  # gleaming gold harp over-struts
                elif str_mod == 0:
                    col = sl[5]  # treble steel strings
                elif str_mod == 2 and x < 22:
                    col = og[4]  # copper-wound bass strings
                else:
                    col = yl[3] if (x + y) % 2 == 0 else cd[5]
                c.set(x, y, col)

    # Red felt damper ribbon across front of strings
    c.hline(9, 34, 24, rd[3])

    # --- 4. Raised Glossy Ebony Grand Piano Wing Lid (x=7..37, y=3..17) ---
    # Tilted open toward the viewer-right, propped by gleaming brass stick!
    for y in range(3, 18):
        # Asymmetric S-wing lid silhouette
        lx1 = 8 if y >= 6 else (11 - (y - 3))
        if y <= 7:
            lx2 = 24 + (y - 3) * 2
        elif y <= 12:
            lx2 = 33 + (y - 7) // 2
        else:
            lx2 = 36 - (y - 13)
        for x in range(lx1, lx2 + 1):
            on_edge = (x in (lx1, lx2)) or (y == 3) or (y == 17)
            if on_edge:
                c.set(x, y, kr[0])
            elif y == 4 or x == lx1 + 1:
                c.set(x, y, kr[4])  # crisp top-left glossy rim highlight
            elif x >= lx2 - 2:
                # Open underside bevel of the raised lid catching warm gold reflection
                c.set(x, y, kw[2] if x == lx2 - 2 else cd[3])
            else:
                # Sleek diagonal glossy piano lacquer reflection band
                diag = (x * 2 + y * 3)
                if 48 <= diag <= 55:
                    col = kw[4]
                elif 56 <= diag <= 62:
                    col = kr[3]
                elif diag < 48:
                    col = kr[2]
                else:
                    col = kr[1]
                c.set(x, y, col)

    # Brass lid prop stick holding the raised lid open (x=33..38, y=11..22) with crisp dark contrast edge
    c.line(36, 12, 38, 22, kr[0])
    c.line(35, 11, 37, 22, yl[5])
    c.line(34, 12, 36, 22, og[3])

    # --- 5. Front Curved Case Wall, Music Desk & Black-and-White Keyboard (y=21..34) ---
    # Right treble cheek curved ebony side wall (x=33..40, y=24..32)
    for y in range(25, 33):
        for x in range(33, 41):
            if x == 40 or y == 32:
                c.set(x, y, kr[0])
            elif y == 25:
                c.set(x, y, kr[4])
            else:
                c.set(x, y, kr[2] if x < 37 else kr[1])

    # Open music desk & white 2-page sheet music score (x=14..26, y=20..25)
    c.fill_rect(13, 20, 27, 25, kr[1])
    c.stroke_rect(13, 20, 27, 25, kr[0])
    c.hline(14, 26, 20, kr[3])
    # Left & right open sheet music pages
    c.fill_rect(15, 21, 19, 24, wh[6])
    c.fill_rect(21, 21, 25, 24, wh[5])
    c.vline(20, 21, 24, cw[2])
    c.hline(16, 18, 22, sl[3])
    c.hline(16, 18, 23, sl[4])
    c.hline(22, 24, 22, sl[3])
    c.hline(22, 24, 23, sl[4])

    # Keyboard cheeks & keybed (x=6..34, y=26..34)
    c.fill_rect(6, 26, 34, 34, kr[1])
    c.stroke_rect(6, 26, 34, 34, kr[0])
    # Left & right glossy ebony cheek blocks (x=6..8, x=32..34)
    c.fill_rect(7, 26, 8, 30, kr[3])
    c.fill_rect(32, 26, 33, 30, kr[2])
    # Fallboard lip behind keys (y=26)
    c.hline(9, 31, 26, kr[3])
    c.set(19, 26, yl[4])  # tiny golden maker logo ("YAMAHA"-style brass dot)

    # Crisp 88-key Piano Keyboard (x=9..31, y=27..30)
    for x in range(9, 32):
        # Upper row y=27..28 has black keys in 2-3 octave pattern!
        k_mod = (x - 9) % 7
        is_black_key = k_mod in (1, 2, 4, 5, 6) and (x < 31)
        if is_black_key:
            c.set(x, 27, kr[0])
            c.set(x, 28, kr[1])
        else:
            c.set(x, 27, wh[5])
            c.set(x, 28, wh[6])
        # Front white natural key tips (y=29..30)
        c.set(x, 29, wh[6] if x % 2 == 0 else cw[4])
        c.set(x, 30, wh[4] if x % 2 == 0 else cw[3])

    # Keybed front rail bevel & shadow (y=31..34)
    c.hline(7, 33, 31, kr[4])
    c.hline(7, 33, 32, kr[2])
    c.hline(7, 33, 33, kr[1])
    c.set(20, 32, yl[4])  # brass keyhole lock

    # Left & Right Front Tapered Grand Piano Legs + Brass Caster Cups
    # Front-left leg (x=7..9, y=34..42)
    c.fill_rect(7, 34, 9, 41, kr[1])
    c.vline(7, 34, 41, kr[0])
    c.vline(8, 34, 40, kr[3])
    c.hline(7, 9, 42, yl[4])
    # Front-right treble leg (x=35..37, y=33..40)
    c.fill_rect(35, 33, 37, 39, kr[1])
    c.vline(35, 33, 39, kr[0])
    c.vline(36, 33, 38, kr[2])
    c.hline(35, 37, 40, yl[4])

    # --- 6. Cushioned Glossy Ebony Piano Bench in Front (x=13..26, y=37..45, NO people) ---
    # 5px deep 3/4 tufted dark-slate leather seat top (y=37..41)
    _draw_top_plane(c, 13, 37, 26, 42, kr[0], kr[1], kr[2], kr[3], kw[3], kr[0])
    # Tufted leather button dimples on seat top
    for bx in (16, 19, 23):
        c.set(bx, 39, kr[1])
    # Brass height adjustment knobs on left & right ends
    c.set(12, 41, yl[4])
    c.set(27, 41, yl[4])
    # Bench legs (y=42..45)
    c.fill_rect(14, 42, 15, 45, kr[1])
    c.vline(14, 42, 45, kr[0])
    c.fill_rect(24, 42, 25, 45, kr[1])
    c.vline(25, 42, 45, kr[0])

    c.save("jp-j08-grand-piano-school")


# ==============================================================================
# 3. jp-j08-folding-chairs-row (64x32, 4x2, Class B)
# 강당 파란 접이식 의자 열 (일본 학교 체육관 파란 비닐 접이식 파이프 의자 4개)
# ==============================================================================
def gen_folding_chairs_row() -> None:
    c = Canvas(64, 32)
    bl = P["blue"]
    nv = P["navy"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    pv = P["pavement"]

    chair_xs = [3, 18, 33, 48]  # 4 neatly aligned chairs, each 13px wide (x0..x0+12)

    # Continuous subtle gym floor alignment shadow
    for x0 in chair_xs:
        c.shadow_rect(x0, 25, x0 + 13, 29, pv[0], pv[1])

    # Optional subtle gym coupling bar connecting chair frames at y=22
    for gap_x in (16, 31, 46):
        c.hline(gap_x, gap_x + 1, 21, sl[2])

    for idx, x0 in enumerate(chair_xs):
        x2 = x0 + 12

        # 1. Curved silver-grey tubular steel outer backrest hoop (y=4..16)
        c.hline(x0 + 2, x2 - 2, 4, sl[1])
        c.hline(x0 + 2, x2 - 2, 5, sl[5])
        c.set(x0 + 1, 5, sl[1])
        c.set(x2 - 1, 5, sl[1])
        c.set(x0 + 1, 6, sl[5])
        c.set(x2 - 1, 6, sl[3])
        # Left & right steel side tubes going all the way down to front legs!
        for y in range(6, 27):
            c.set(x0, y, sl[1])
            c.set(x0 + 1, y, sl[5] if y < 22 else sl[4])
            c.set(x2 - 1, y, sl[3] if y < 22 else sl[2])
            c.set(x2, y, sl[0])

        # 2. Padded Blue Vinyl Curved Backrest Pad (x0+2..x2-2, y=6..11)
        for y in range(6, 12):
            for x in range(x0 + 2, x2 - 1):
                if y == 6:
                    col = nv[1]
                elif y == 7:
                    col = bl[5] if x < x0 + 8 else bl[4]
                elif y == 11:
                    col = nv[1]
                else:
                    col = bl[4] if (x + y < x0 + 16) else bl[3]
                c.set(x, y, col)
        # Tiny white school asset number sticker on upper right of backrest
        c.set(x2 - 3, 7, wh[6])
        c.set(x2 - 2, 7, cw[4])

        # Open gap between backrest and seat cushion (y=12..13) stays transparent!

        # 3. 5px Deep 3/4 Blue Vinyl Padded Seat Cushion (x0+1..x2-1, y=14..20)
        for y in range(14, 19):
            for x in range(x0 + 1, x2):
                if x in (x0 + 1, x2 - 1) or y == 14:
                    c.set(x, y, nv[1])
                else:
                    col = bl[4] if (x + (y - 14) * 2 < x0 + 11) else bl[3]
                    if y == 15 and x0 + 2 <= x <= x2 - 3:
                        col = bl[5]
                    c.set(x, y, col)
        # Seat front rounded vinyl roll bevel (y=19) & dark steel seat pan underside (y=20)
        c.hline(x0 + 2, x2 - 2, 19, bl[5])
        c.set(x2 - 2, 19, bl[3])
        c.hline(x0 + 1, x2 - 1, 20, nv[0])

        # 4. Rear Folding Pipe Legs (set inward & higher y=21..25 for crisp 3/4 depth)
        c.vline(x0 + 3, 21, 24, sl[2])
        c.vline(x0 + 4, 21, 24, sl[1])
        c.set(x0 + 3, 25, kr[1])

        c.vline(x2 - 4, 21, 24, sl[2])
        c.vline(x2 - 3, 21, 24, sl[1])
        c.set(x2 - 3, 25, kr[1])

        # Front horizontal cross-stretcher tube (y=23) & dark rubber foot caps (y=27..28)
        c.hline(x0 + 2, x2 - 2, 23, sl[3])
        c.hline(x0 + 2, x2 - 2, 24, sl[1])

        c.fill_rect(x0, 27, x0 + 1, 28, kr[1])
        c.set(x0, 28, kr[0])
        c.fill_rect(x2 - 1, 27, x2, 28, kr[1])
        c.set(x2, 28, kr[0])

    c.save("jp-j08-folding-chairs-row")


# ==============================================================================
# 4. jp-j08-gym-vault-box (32x32, 2x2, Class B)
# 체육관 나무 뜀틀 토비바코 (6단 사다리꼴 원목 뜀틀·흰 캔버스 상단 쿠션·앞 빨간 구름판)
# ==============================================================================
def gen_gym_vault_box() -> None:
    c = Canvas(32, 32)
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    mp = P["maple"]
    nv = P["navy"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows for vaulting box & front springboard
    c.shadow_rect(4, 19, 27, 23, pv[0], pv[1])
    c.shadow_rect(7, 27, 24, 30, pv[0], pv[1])

    # --- 1. Top White Canvas Padded Vault Cushion (x=8..23, y=2..9, 6px 3/4 top plane!) ---
    for y in range(2, 8):
        for x in range(8, 24):
            is_corner = (x in (8, 23)) and (y == 2)
            if is_corner:
                continue
            if x in (8, 23) or y == 2 or (y == 3 and x in (8, 23)):
                c.set(x, y, kn[0])
            else:
                col = wh[6] if (x + (y - 2) * 2 < 22) else cr[5]
                if x in (10, 21):
                    # Red/crimson stitched canvas end bands typical of Japanese tobibako
                    col = rd[3] if y > 4 else rd[4]
                c.set(x, y, col)
    # Padded canvas front skirt overhang (y=8..9)
    c.hline(8, 23, 8, wh[5])
    c.set(8, 8, kn[0])
    c.set(23, 8, kn[0])
    c.set(10, 8, rd[4])
    c.set(21, 8, rd[4])
    c.hline(8, 23, 9, kn[1])
    c.set(8, 9, dw[0])
    c.set(23, 9, dw[0])

    # --- 2. 6-Tier Stacked Wooden Tobibako Body (y=10..21, 2px per tier = 6 tiers!) ---
    # Authentic Japanese tobibako flares slightly wider toward the base (x=8..23 -> x=5..26)
    tier_bounds = [
        (8, 23),  # Tier 1 (y=10..11)
        (7, 24),  # Tier 2 (y=12..13)
        (7, 24),  # Tier 3 (y=14..15)
        (6, 25),  # Tier 4 (y=16..17)
        (6, 25),  # Tier 5 (y=18..19)
        (5, 26),  # Tier 6 (y=20..21)
    ]
    for t_idx, (tx1, tx2) in enumerate(tier_bounds):
        ty1 = 10 + t_idx * 2
        ty2 = ty1 + 1
        # Top row of wooden tier
        for x in range(tx1, tx2 + 1):
            if x in (tx1, tx2):
                c.set(x, ty1, dw[0])
            elif x == tx1 + 1:
                c.set(x, ty1, cd[6])
            else:
                c.set(x, ty1, cd[5] if x < 19 else cd[4])
        # Bottom row of wooden tier + joint seam
        for x in range(tx1, tx2 + 1):
            if x in (tx1, tx2):
                c.set(x, ty2, dw[0])
            else:
                c.set(x, ty2, fw[3] if t_idx < 5 else dw[1])

        # Recessed dark finger-grip slots near left & right ends
        c.hline(tx1 + 2, tx1 + 3, ty1, wd[2])
        c.hline(tx2 - 3, tx2 - 2, ty1, wd[1])

        # Stenciled navy tier numbers down center column (x=15..16)
        c.set(15 + (t_idx % 2), ty1, nv[1])
        c.set(15, ty1, nv[2] if t_idx % 2 == 1 else nv[1])

    c.hline(5, 26, 21, dw[0])

    # --- 3. Red Carpeted Vault Takeoff Springboard (踏切板) in Front (x=8..23, y=23..29) ---
    # 5px deep 3/4 sloped crimson non-slip carpet top plane (y=23..27)
    for y in range(23, 28):
        for x in range(8, 24):
            if x in (8, 23) or y == 23:
                c.set(x, y, mp[0])
            elif y == 24:
                # White front-edge takeoff line on springboard!
                c.set(x, y, wh[6] if 10 <= x <= 21 else rd[4])
            else:
                col = rd[4] if (x + (y - 23) * 2 < 21) else rd[3]
                if (x + y) % 4 == 0:
                    col = rd[2]
                c.set(x, y, col)
    # Wooden spring wedge front edge (y=28..29) showing curved steel/wood spring gap
    c.hline(8, 23, 28, cd[5])
    c.set(8, 28, dw[0])
    c.set(23, 28, dw[0])
    c.hline(8, 23, 29, dw[0])
    # Dark spring slot cavity under middle of board
    c.hline(11, 20, 29, kr[1])
    c.set(10, 28, cd[3])
    c.set(21, 28, cd[3])

    c.save("jp-j08-gym-vault-box")


# ==============================================================================
# 5. jp-j08-gym-mat-stack (48x32, 3x2, Class B)
# 체육관 캔버스 매트 적재 (빨간 손잡이 달린 두꺼운 베이지 캔버스 체육 매트 3겹 적재)
# ==============================================================================
def gen_gym_mat_stack() -> None:
    c = Canvas(48, 32)
    cr = P["cream"]
    kn = P["kinari"]
    st = P["straw"]
    rd = P["red"]
    mp = P["maple"]
    nv = P["navy"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 24, 45, 28, pv[0], pv[1])

    # --- 1. Top Mat 12px Deep 3/4 Cream-Beige Duck Canvas Top Surface (x=4..42, y=5..16) ---
    for y in range(5, 17):
        for x in range(4, 43):
            if x in (4, 42) or y == 5:
                c.set(x, y, cr[0])
                continue
            # Corner leather/canvas reinforcement triangles
            in_corner_patch = (
                (x <= 7 and y <= 8)
                or (x >= 39 and y <= 8)
                or (x <= 7 and y >= 14)
                or (x >= 39 and y >= 14)
            )
            if in_corner_patch:
                c.set(x, y, kn[3] if x < 24 else kn[2])
                continue
            # Stitched inner perimeter border at inset 2px
            if x in (6, 40) or y in (7, 15):
                col = cr[4] if (x + y) % 2 == 0 else cr[5]
                c.set(x, y, col)
                continue
            # Rich warm cream-beige heavy canvas top weave
            lit = (x + (y - 5) * 2) < 42
            col = cr[6] if (y == 6 and x < 36) else (cr[5] if lit else cr[4])
            if hnoise(x, y, 51) < 130:
                col = cr[4] if col == cr[5] else cr[3]
            c.set(x, y, col)

    # Small stenciled navy-blue school PE asset patch on top-right of mat (x=33..37, y=12..14)
    c.fill_rect(33, 12, 37, 14, wh[6])
    c.hline(34, 36, 13, nv[2])

    # --- 2. Three Stacked Thick Canvas Mat Front Edges (y=17..25) ---
    # Mat 1 (top): x=4..42, y=17..19
    c.hline(5, 41, 17, cr[6])
    c.set(4, 17, cr[0])
    c.set(42, 17, cr[0])
    for x in range(4, 43):
        c.set(x, 18, cr[0] if x in (4, 42) else (cr[3] if x < 30 else cr[2]))
    c.hline(4, 42, 19, cr[0])

    # Mat 2 (middle, shifted 1px right x=5..43 for realistic gym stack): y=20..22
    c.set(43, 18, cr[0])
    c.set(43, 19, cr[4])
    c.hline(6, 42, 20, cr[5])
    c.set(5, 20, cr[0])
    c.set(43, 20, cr[0])
    for x in range(5, 44):
        c.set(x, 21, cr[0] if x in (5, 43) else (kn[2] if x < 30 else kn[1]))
    c.hline(5, 43, 22, cr[0])

    # Mat 3 (bottom, x=4..42): y=23..25
    c.hline(5, 41, 23, cr[4])
    c.set(4, 23, cr[0])
    c.set(42, 23, cr[0])
    for x in range(4, 43):
        c.set(x, 24, cr[0] if x in (4, 42) else (cr[2] if x < 28 else cr[1]))
    c.hline(4, 42, 25, cr[0])

    # --- 3. Iconic Red Nylon Carry Handles Along Front & Ends of All 3 Mats ---
    def draw_front_strap(sx: int, sy: int) -> None:
        # Box-stitched white/cream anchor tabs at sx and sx+5, drooping red handle between
        c.set(sx, sy, wh[5])
        c.set(sx + 5, sy, wh[5])
        c.set(sx + 1, sy, rd[4])
        c.set(sx + 4, sy, rd[3])
        c.hline(sx + 1, sx + 4, sy + 1, rd[3])
        c.set(sx + 2, sy + 1, rd[4])
        c.hline(sx + 2, sx + 3, sy + 2, mp[1])

    # Top mat straps (y=18)
    draw_front_strap(11, 18)
    draw_front_strap(28, 18)
    # Middle mat straps (y=21, shifted +1px)
    draw_front_strap(12, 21)
    draw_front_strap(29, 21)
    # Bottom mat straps (y=24)
    draw_front_strap(11, 24)
    draw_front_strap(28, 24)

    # Side end red carry loops peeking on left (x=2..3) & right (x=43..45)
    for ey in (13, 18, 23):
        c.set(3, ey, rd[3])
        c.set(3, ey + 1, mp[2])
    for ey in (14, 20, 24):
        c.set(43 + (1 if ey == 20 else 0), ey, rd[3])
        c.set(43 + (1 if ey == 20 else 0), ey + 1, mp[1])

    c.save("jp-j08-gym-mat-stack")


# ==============================================================================
# 6. jp-j08-ball-cage-gym (32x32, 2x2, Class B)
# 체육관 이동식 공 바구니 (바퀴 달린 파란 철망 공 수레·주황 농구공과 흰·파랑 배구공 가득)
# ==============================================================================
def gen_ball_cage_gym() -> None:
    c = Canvas(32, 32)
    bl = P["blue"]
    nv = P["navy"]
    og = P["orange"]
    br = P["brick"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 26, 27, 30, pv[0], pv[1])

    def draw_basketball(cx: int, cy: int, shaded: bool = False) -> None:
        """Crisp 6x6 pixel orange basketball with dark rim outline, seam curve & highlight."""
        for dy in range(-2, 4):
            for dx in range(-2, 4):
                dist2 = (dx - 0.5) ** 2 + (dy - 0.5) ** 2
                if dist2 > 7.2:
                    continue
                if dist2 > 4.6:
                    col = br[0] if shaded else br[1]
                elif dx <= 0 and dy <= 0:
                    col = og[4] if shaded else og[5]
                elif dx + dy <= 2:
                    col = og[3] if shaded else og[4]
                else:
                    col = og[2] if shaded else og[3]
                # Characteristic basketball cross seam inside inner core
                if dist2 <= 4.6 and ((dx == 1 and -1 <= dy <= 2) or (dy == 1 and -1 <= dx <= 2)):
                    col = br[1] if shaded else og[1]
                c.set(cx + dx, cy + dy, col)
        if not shaded:
            c.set(cx - 1, cy - 1, yl[5])

    def draw_volleyball(cx: int, cy: int, shaded: bool = False) -> None:
        """Crisp Japanese Mikasa-style white/blue/yellow panel volleyball with distinct rim."""
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                on_rim = abs(dx) == 2 or abs(dy) == 2
                if on_rim:
                    col = nv[1] if (dx == 2 or dy == 2) else (cw[2] if shaded else cw[3])
                else:
                    col = cw[4] if shaded else wh[6]
                    if (dx + dy) == 0 and dx >= 0:
                        col = bl[3] if shaded else bl[4]
                    elif dx == -1 and dy >= 0:
                        col = yl[3] if shaded else yl[4]
                c.set(cx + dx, cy + dy, col)
        if not shaded:
            c.set(cx, cy - 1, wh[6])

    # --- 1. Back Upper Blue Steel Rim & Rear Wire Mesh (x=5..26, y=5..13) ---
    c.hline(5, 26, 5, nv[1])
    c.hline(5, 26, 6, bl[4])
    # Dark interior cavity behind lower balls
    c.fill_rect(6, 7, 25, 23, nv[0])

    # --- 2. Lower Layer of Sports Balls Inside Cage (y=14..22, slightly shaded) ---
    draw_basketball(9, 19, shaded=True)
    draw_volleyball(15, 20, shaded=True)
    draw_basketball(21, 19, shaded=True)
    draw_volleyball(12, 15, shaded=True)
    draw_basketball(19, 15, shaded=True)

    # --- 3. Crowning Upper Mound of Sports Balls Overflowing Top Rim (y=4..13) ---
    draw_basketball(9, 9, shaded=False)
    draw_volleyball(15, 7, shaded=False)
    draw_basketball(21, 8, shaded=False)
    draw_volleyball(12, 11, shaded=False)
    draw_basketball(17, 11, shaded=False)
    draw_volleyball(23, 11, shaded=False)

    # --- 4. Front 3/4 Blue Steel Rim Bar (y=12..13) & Corner Posts (x=4..5, x=26..27) ---
    # Side rim bars connecting back y=5 to front y=12 (orthographic rectangular top opening!)
    for y in range(5, 25):
        c.set(4, y, nv[0])
        c.set(5, y, bl[4] if y < 14 else bl[3])
        c.set(26, y, bl[3] if y < 14 else bl[2])
        c.set(27, y, nv[0])

    # Front Wire Grid Mesh (x=6..25, y=14..23) — crisp silver steel lattice over the balls!
    for gx in range(8, 25, 3):
        for gy in range(14, 24):
            c.set(gx, gy, sl[5] if gy < 19 else sl[4])
    for gy in (16, 19, 22):
        for gx in range(6, 26):
            c.set(gx, gy, sl[5] if (gx % 3 == 0) else sl[4])

    # Front horizontal blue steel top & bottom cage rails (drawn OVER balls & mesh!)
    c.hline(4, 27, 12, nv[1])
    c.hline(5, 26, 13, bl[5])
    c.set(26, 13, bl[3])

    # White rectangular school label plate on front center mesh ("体育" tag, x=13..18, y=16..18)
    c.fill_rect(13, 16, 18, 18, wh[6])
    c.stroke_rect(13, 16, 18, 18, bl[2])
    c.hline(14, 17, 17, nv[2])

    # Bottom blue tubular frame rail (y=24..25)
    c.hline(5, 26, 24, bl[4])
    c.hline(4, 27, 25, nv[1])

    # --- 5. Four Swiveling Caster Wheels (rear inset y=26..27, front y=26..29) ---
    # Rear casters (3/4 depth)
    for rx in (8, 23):
        c.set(rx, 26, sl[3])
        c.set(rx, 27, kr[1])
    # Front casters
    for fx in (5, 25):
        c.hline(fx, fx + 1, 26, sl[4])
        c.fill_rect(fx, 27, fx + 1, 29, kr[1])
        c.set(fx, 28, kr[3])
        c.set(fx + 1, 29, kr[0])

    c.save("jp-j08-ball-cage-gym")


# ==============================================================================
# 7. jp-j08-basketball-hoop-g (48x64, 3x4, Class A)
# 체육관 이동식 농구 골대 (네이비 패딩 지지대·흰 테두리 유리 백보드·주황 림과 흰 그물망)
# ==============================================================================
def gen_basketball_hoop_g() -> None:
    c = Canvas(48, 64)
    nv = P["navy"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    sl = P["steel"]
    og = P["orange"]
    rd = P["red"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(9, 57, 39, 62, pv[0], pv[1])

    # --- 1. Heavy Portable Stanchion Base Wrapped in Navy Safety Padding (x=11..36, y=42..60) ---
    # 7px deep 3/4 padded ballast deck top plane (y=42..48)
    _draw_top_plane(c, 11, 42, 36, 48, nv[0], nv[2], nv[3], nv[4], bl[4], nv[1])

    # Rear diagonal steel truss struts anchoring into the ballast deck (x=16..31, y=35..45)
    c.line(17, 45, 21, 35, sl[4])
    c.line(18, 45, 22, 35, cw[4])
    c.line(30, 45, 26, 35, sl[3])
    c.line(29, 45, 25, 35, sl[2])

    # Quilted Navy Vinyl Safety Padding Front Box (x=11..36, y=49..58)
    for y in range(49, 59):
        for x in range(11, 37):
            if x in (11, 36) or y == 58:
                c.set(x, y, nv[0])
                continue
            # Vertical stitched cushion channels every 5px
            if (x - 11) % 5 == 0:
                col = nv[1]
            elif (x - 11) % 5 == 1:
                col = bl[3] if y < 55 else nv[3]
            else:
                col = nv[3] if x < 27 else nv[2]
            c.set(x, y, col)

    # Crisp white safety warning / brand plate on front pad (x=21..26, y=52..54)
    c.fill_rect(21, 52, 26, 54, wh[6])
    c.hline(22, 25, 53, nv[2])

    # Steel undercarriage & heavy-duty gym floor wheels peeking underneath (y=59..60)
    c.hline(12, 35, 59, sl[2])
    for wx in (13, 33):
        c.fill_rect(wx, 59, wx + 2, 60, kr[1])
        c.set(wx + 1, 59, sl[4])

    # --- 2. Upright Mast & Navy Pole Safety Pad (x=20..27, y=24..46) ---
    # Upper white-painted heavy steel mast behind net (x=22..25, y=23..33)
    c.fill_rect(22, 23, 25, 33, cw[3])
    c.vline(22, 23, 33, sl[2])
    c.vline(23, 23, 33, wh[6])
    c.vline(25, 23, 33, sl[1])

    # Thick Navy Foam Pole Pad wrapping the mast (x=20..27, y=33..46)
    _draw_top_plane(c, 20, 33, 27, 36, nv[0], nv[2], nv[3], bl[4], bl[5], nv[1])
    for y in range(37, 47):
        c.set(20, y, nv[0])
        c.set(21, y, bl[3])
        c.set(22, y, nv[4])
        c.set(23, y, nv[3])
        c.set(24, y, nv[3])
        c.set(25, y, nv[2])
        c.set(26, y, nv[1])
        c.set(27, y, nv[0])
    c.hline(21, 26, 46, nv[1])

    # --- 3. Tempered-Glass Backboard with Crisp White Frame (x=6..41, y=3..24) ---
    # 3px 3/4 top frame thickness cap (y=3..5) so backboard reads cleanly in 3/4 view
    c.hline(7, 40, 3, sl[2])
    c.hline(6, 41, 4, wh[6])
    c.set(6, 4, sl[1])
    c.set(41, 4, sl[1])

    # Main backboard face (x=6..41, y=5..24)
    c.stroke_rect(6, 5, 41, 24, sl[1])
    c.stroke_rect(7, 5, 40, 23, wh[6])
    c.hline(7, 40, 23, cw[4])

    # Translucent sky-tinted tempered glass interior (x=8..39, y=6..22)
    for y in range(6, 23):
        for x in range(8, 40):
            # Subtle steel rear H-frame visible through the glass!
            in_rear_strut = (x in (15, 32)) or (y in (9, 19) and 15 <= x <= 32)
            diag = x + y * 2
            if 30 <= diag <= 35 or 42 <= diag <= 44:
                col = gl[6]  # crisp diagonal glass sheen
            elif in_rear_strut:
                col = gl[3]
            else:
                col = gl[5] if x < 26 else gl[4]
            c.set(x, y, col)

    # Crisp white inner shooter's target square (x=18..29, y=13..21)
    c.stroke_rect(18, 13, 29, 21, wh[6])

    # --- 4. Orange Breakaway Rim & Woven White Cord Net (x=18..29, y=20..35) ---
    # Orange steel mounting plate bolted to lower center of backboard (x=22..25, y=20..22)
    c.fill_rect(22, 20, 25, 22, og[3])
    c.hline(22, 25, 20, og[5])

    # Woven White Diamond-Mesh Basketball Net (drawn just behind front rim arc, y=24..34)
    for ny in range(24, 35):
        taper = (ny - 24) // 4  # tapers from x=19..28 down to x=21..26
        nx1 = 19 + taper
        nx2 = 28 - taper
        for nx in range(nx1, nx2 + 1):
            # Diamond cord weave pattern
            if nx in (nx1, nx2):
                c.set(nx, ny, wh[5] if (ny % 2 == 0) else cw[3])
            elif ((nx + ny) % 3 == 0) or ((nx - ny) % 3 == 0):
                c.set(nx, ny, wh[6] if ny < 31 else wh[5])
        if ny == 34:
            # Fringed bottom loops of net
            for nx in range(nx1, nx2 + 1, 2):
                c.set(nx, 34, wh[6])

    # 3/4 Elliptical Orange Steel Hoop Rim (x=18..29, y=21..25)
    # Back arc of rim (y=21..22)
    c.hline(19, 28, 21, og[3])
    c.set(18, 22, og[4])
    c.set(29, 22, og[3])
    c.set(18, 23, og[4])
    c.set(29, 23, og[2])
    # Front arc of rim projecting toward viewer (y=24..25)
    c.set(19, 24, og[5])
    c.set(28, 24, og[3])
    c.hline(20, 27, 24, og[5])
    c.hline(20, 27, 25, og[3])
    # Crisp white net cord hooks hanging directly from front orange rim at y=25..26
    for hx in (20, 22, 25, 27):
        c.set(hx, 26, wh[6])

    c.save("jp-j08-basketball-hoop-g")


# ==============================================================================
# 8. jp-j08-graduation-banner (64x32, 4x2, Class A)
# 졸업 축하 입간판과 꽃장식 (교문 앞 흰 졸업식 축하 포토 입간판·분홍 벚꽃 종이꽃과 리본 장식)
# ==============================================================================
def gen_graduation_banner() -> None:
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pk = P["pink"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    fl = P["foliage"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows for center signboard stand & flanking kohaku floral pedestals
    c.shadow_rect(14, 26, 49, 30, pv[0], pv[1])
    c.shadow_rect(3, 25, 14, 29, pv[0], pv[1])
    c.shadow_rect(49, 25, 60, 29, pv[0], pv[1])

    # --- 1. Center Ceremonial White Photo Signboard with Cedar Canopy & Heavy Plinth (x=15..48) ---
    # Class A 5px deep 3/4 Cedar Wood Canopy Roof Cap (x=15..48, y=2..7)
    _draw_top_plane(c, 15, 2, 48, 7, dw[0], wd[2], cd[4], cd[5], cd[6], dw[1], grain=True)

    # Sturdy Cedar Timber Frame & Crisp White Signboard Face (x=16..47, y=8..23)
    c.fill_rect(16, 8, 47, 23, wd[3])
    c.stroke_rect(16, 8, 47, 23, dw[0])
    c.vline(17, 8, 22, cd[5])
    c.vline(46, 8, 22, wd[2])

    # Bright white lacquered graduation ceremony board face (x=18..45, y=9..21)
    for y in range(9, 22):
        for x in range(18, 46):
            col = wh[6] if (x + y < 56) else wh[5]
            if y == 9:
                col = cw[3]  # subtle eave shadow under cedar hood
            c.set(x, y, col)
    # Thin golden ceremonial inner border inside signboard
    c.stroke_rect(19, 10, 44, 20, yl[4])

    # Bold Calligraphic Ceremonial Text: Red Seal [祝] + Ink Characters [卒] [業] [式]
    # 1) Red Festive Diamond/Square Seal [祝] (x=21..24, y=13..17)
    c.fill_rect(21, 13, 24, 17, rd[3])
    c.set(22, 14, wh[6])
    c.set(23, 15, wh[6])
    c.set(22, 16, wh[6])

    # 2) Crisp readable pixel kanji strokes in dark ink (kr[0] #14121f, zero #000000!)
    # [卒] at x=27..30, y=12..18
    c.set(28, 12, kr[0])
    c.hline(27, 30, 13, kr[0])
    c.set(27, 15, kr[0])
    c.set(30, 15, kr[0])
    c.hline(27, 30, 16, kr[0])
    c.vline(29, 14, 18, kr[0])

    # [業] at x=33..37, y=12..18
    c.set(34, 12, kr[0])
    c.set(36, 12, kr[0])
    c.hline(33, 37, 13, kr[0])
    c.hline(34, 36, 15, kr[0])
    c.hline(33, 37, 16, kr[0])
    c.vline(35, 13, 18, kr[0])
    c.set(33, 18, kr[0])
    c.set(37, 18, kr[0])

    # [式] at x=39..43, y=12..18
    c.hline(39, 43, 13, kr[0])
    c.hline(39, 40, 16, kr[0])
    c.vline(39, 15, 18, kr[0])
    c.hline(39, 41, 18, kr[0])
    c.vline(42, 12, 17, kr[0])
    c.set(43, 18, kr[0])
    c.set(43, 12, kr[1])

    # Heavy 3/4 Stepped Wooden Trestle Plinth Base (x=15..48, y=23..28, 5px deep!)
    _draw_top_plane(c, 15, 23, 48, 27, dw[0], wd[2], wd[3], cd[4], cd[5], dw[1], grain=True)
    # Kohaku red-and-white ceremonial bunting wrap along plinth front (y=27..28)
    for x in range(16, 48):
        stripe_red = ((x - 16) // 2) % 2 == 0
        c.set(x, 27, rd[3] if stripe_red else wh[6])
        c.set(x, 28, dw[0])
    c.set(15, 27, dw[0])
    c.set(48, 27, dw[0])
    c.set(15, 28, dw[0])
    c.set(48, 28, dw[0])

    # --- 2. Sakura Paper Flowers & Ribbon Rosettes Decorating Signboard Corners ---
    # Top-left & top-right festive sakura paper-flower clusters on canopy corners
    for sx, sy, brt in [(16, 7, True), (19, 8, False), (17, 10, True), (47, 7, True), (44, 8, False), (46, 10, True)]:
        _draw_sakura_rosette(c, sx, sy, bright=brt)

    # Crimson & gold ceremonial ribbon rosette (徽章) pinned at upper-left (x=17..19, y=11..16)
    c.fill_rect(17, 11, 19, 13, rd[3])
    c.set(18, 12, yl[5])
    c.vline(17, 14, 16, rd[4])
    c.vline(19, 14, 16, wh[6])
    # Matching ribbon rosette pinned at upper-right (x=44..46, y=11..16)
    c.fill_rect(44, 11, 46, 13, rd[3])
    c.set(45, 12, yl[5])
    c.vline(44, 14, 16, wh[6])
    c.vline(46, 14, 16, rd[4])

    # --- 3. Flanking Left & Right Graduation Sakura Floral Tubs (x=4..13 & x=50..59) ---
    for bx1, bx2 in [(4, 13), (50, 59)]:
        # Kohaku red-white draped 3/4 wooden planter stand (y=18..27)
        _draw_top_plane(c, bx1, 18, bx2, 22, dw[0], wd[2], cd[3], cd[4], cd[5], dw[1])
        for y in range(23, 27):
            for x in range(bx1, bx2 + 1):
                if x in (bx1, bx2):
                    c.set(x, y, dw[0])
                else:
                    is_red = ((x - bx1) // 2) % 2 == 0
                    c.set(x, y, (rd[3] if y < 26 else rd[2]) if is_red else (wh[6] if y < 26 else wh[4]))
        c.hline(bx1, bx2, 27, dw[0])

        # Lush dome of green foliage, pink sakura paper blossoms & yellow/red spring blooms (y=11..19)
        cx = (bx1 + bx2) / 2.0
        c.fill_ellipse(cx, 15.5, 4.8, 3.6, fl[2])
        c.fill_ellipse(cx - 0.5, 14.8, 3.8, 2.8, fl[4])
        _draw_sakura_rosette(c, bx1 + 3, 14, bright=True)
        _draw_sakura_rosette(c, bx1 + 6, 15, bright=False)
        _draw_sakura_rosette(c, bx1 + 5, 12, bright=True)
        c.set(bx1 + 2, 16, yl[5])
        c.set(bx1 + 7, 13, wh[6])
        c.set(bx1 + 4, 17, rd[4])
        # Fallen pink sakura petals on ground around base
        c.set(bx1 + 1, 29, pk[5])
        c.set(bx2 - 2, 29, pk[4])

    c.set(26, 29, pk[5])
    c.set(38, 29, wh[6])

    c.save("jp-j08-graduation-banner")


# ==============================================================================
# 9. jp-j08-scoreboard-flip-g (32x32, 2x2, Class B)
# 체육관 탁상용 넘김 점수판 (작은 접이식 테이블 위 빨강·파랑 숫자 넘김 점수판과 세트 카운터)
# ==============================================================================
def gen_scoreboard_flip_g() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    sl = P["steel"]
    kr = P["kuro"]
    nv = P["navy"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    yl = P["yellow"]
    wh = P["white"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 26, 28, 30, pv[0], pv[1])

    # --- 1. Small Gym Folding Scorer Table (x=3..28, y=14..28) ---
    # 6px deep 3/4 warm teak/oak laminated tabletop (y=14..20)
    _draw_top_plane(c, 3, 14, 28, 20, dw[0], wd[2], cd[4], cd[5], cd[6], sl[1], grain=True)

    # Folding silver tubular steel legs (rear inset y=21..25, front y=21..28)
    for rx in (7, 24):
        c.vline(rx, 21, 24, sl[2])
        c.set(rx, 25, kr[1])
    c.hline(6, 25, 22, sl[2])
    for fx in (4, 26):
        c.vline(fx, 21, 27, sl[1])
        c.vline(fx + 1, 21, 27, sl[5] if fx == 4 else sl[4])
        c.hline(fx, fx + 1, 28, kr[1])

    # Small scorer accessories on tabletop: white match sheet & brass whistle
    c.fill_rect(4, 16, 5, 17, wh[6])
    c.set(27, 17, yl[5])

    # --- 2. Portable A-Frame Flip Scoreboard on Tabletop (x=5..26, y=4..17) ---
    c.fill_rect(5, 5, 26, 16, kr[1])
    c.stroke_rect(5, 5, 26, 16, kr[0])
    c.hline(6, 25, 5, kr[3])
    c.hline(6, 25, 6, kr[2])
    for rx in (7, 11, 14, 17, 20, 24):
        c.set(rx, 4, sl[5])
        c.set(rx, 5, wh[6])
    c.hline(6, 25, 17, wd[2])

    # Red Tens ("2") at x=6..8, y=7..14
    c.fill_rect(6, 7, 8, 14, rd[3])
    c.hline(6, 8, 7, rd[4])
    c.hline(6, 8, 14, mp[1])
    c.hline(6, 8, 8, wh[6])
    c.set(8, 9, wh[6])
    c.hline(6, 8, 10, wh[6])
    c.set(6, 11, wh[6])
    c.hline(6, 8, 12, wh[6])

    # Red Ones ("5") at x=10..12, y=7..14
    c.fill_rect(10, 7, 12, 14, rd[3])
    c.hline(10, 12, 7, rd[4])
    c.hline(10, 12, 14, mp[1])
    c.hline(10, 12, 8, wh[6])
    c.set(10, 9, wh[6])
    c.hline(10, 12, 10, wh[6])
    c.set(12, 11, wh[6])
    c.hline(10, 12, 12, wh[6])

    # Center Small Set Counter Cards (x=14..17, y=8..13: yellow & cream set cards)
    c.fill_rect(14, 8, 15, 13, yl[4])
    c.set(14, 8, yl[5])
    c.vline(15, 9, 12, kr[0])
    c.vline(16, 8, 13, kr[1])
    c.fill_rect(17, 8, 17, 13, cr[5])
    c.vline(17, 10, 12, rd[3])

    # Blue Tens ("2") at x=19..21, y=7..14
    c.fill_rect(19, 7, 21, 14, bl[3])
    c.hline(19, 21, 7, bl[4])
    c.hline(19, 21, 14, nv[1])
    c.hline(19, 21, 8, wh[6])
    c.set(21, 9, wh[6])
    c.hline(19, 21, 10, wh[6])
    c.set(19, 11, wh[6])
    c.hline(19, 21, 12, wh[6])

    # Blue Ones ("3") at x=23..25, y=7..14
    c.fill_rect(23, 7, 25, 14, bl[3])
    c.hline(23, 25, 7, bl[4])
    c.hline(23, 25, 14, nv[1])
    c.hline(23, 25, 8, wh[6])
    c.set(25, 9, wh[6])
    c.hline(23, 25, 10, wh[6])
    c.set(25, 11, wh[6])
    c.hline(23, 25, 12, wh[6])

    c.save("jp-j08-scoreboard-flip-g")


# ==============================================================================
# 10. jp-j08-gym-storage-door (48x48, 3x3, Class A)
# 체육창고 미닫이문 (반쯤 열린 나무 살창 양개 문·안쪽 주황 라바콘·구름판·말린 매트 살짝 보임)
# ==============================================================================
def gen_gym_storage_door() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    kn = P["kinari"]
    sl = P["steel"]
    kr = P["kuro"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    md = P["midori"]
    bl = P["blue"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # --- 1. Class A 6px Deep 3/4 Gymnasium Wall Header Beam (x=2..45, y=3..10) ---
    _draw_top_plane(c, 2, 3, 45, 10, dw[0], wd[2], cd[4], cd[5], cd[6], dw[1], grain=True)

    # --- 2. Upper Gym Wall Frieze, Sign Plate & Sliding Door Track (x=2..45, y=11..16) ---
    for y in range(11, 16):
        for x in range(2, 46):
            if x in (2, 45):
                c.set(x, y, dw[0])
            else:
                col = cr[4] if x < 30 else cr[3]
                if y == 11:
                    col = kn[2]
                c.set(x, y, col)

    # Green/white Japanese gym room sign plate "器具庫" centered above door (x=18..29, y=11..14)
    c.fill_rect(18, 11, 29, 14, md[2])
    c.stroke_rect(18, 11, 29, 14, dw[1])
    c.hline(19, 28, 12, wh[6])
    c.set(21, 12, md[2])
    c.set(24, 12, md[2])
    c.set(27, 12, md[2])
    c.hline(19, 28, 13, wh[5])
    c.set(22, 13, md[2])
    c.set(26, 13, md[2])

    # Heavy wooden & steel overhead sliding door track rail (y=15..16)
    c.hline(3, 44, 15, wd[3])
    c.hline(3, 44, 16, dw[0])

    # Left & Right Outer Timber Doorway Jamb Pilasters (x=2..4 & x=43..45, y=16..44)
    for y in range(16, 45):
        c.set(2, y, dw[0])
        c.set(3, y, cd[4])
        c.set(4, y, wd[2])
        c.set(43, y, wd[3])
        c.set(44, y, wd[2])
        c.set(45, y, dw[0])

    # --- 3. Shadowed Storeroom Interior Opening (x=17..30, y=17..41) ---
    # Deep storeroom background wall & shadowed floor
    c.fill_rect(17, 17, 30, 34, dw[0])
    c.fill_rect(18, 18, 29, 33, kr[0])
    # Dim background storage shelf at y=22..23 holding blue ball box
    c.hline(18, 26, 23, wd[2])
    c.fill_rect(19, 19, 23, 22, bl[2])
    c.hline(19, 23, 19, bl[3])

    # Interior storeroom wooden floor near threshold (y=34..41)
    for y in range(34, 42):
        for x in range(17, 31):
            c.set(x, y, dw[2] if (y % 2 == 0) else dw[1])

    # Interior Item A: Upright Rolled Cream-Beige Gym Mats at back-right (x=26..30, y=21..38)
    # Roll 1 (taller rear roll x=28..30, y=20..37)
    c.fill_ellipse(29, 21, 1.5, 1.0, cr[4])
    for ry in range(22, 38):
        c.set(28, ry, cr[3])
        c.set(29, ry, cr[2])
        c.set(30, ry, cr[1])
    c.hline(28, 30, 29, rd[2])  # red tie strap around rolled mat
    # Roll 2 (front roll x=25..28, y=23..39)
    c.fill_ellipse(26.5, 24, 1.8, 1.2, cr[5])
    c.set(26, 24, cr[2])  # spiral roll core!
    for ry in range(25, 40):
        c.set(25, ry, cr[4])
        c.set(26, ry, cr[3])
        c.set(27, ry, cr[2])
        c.set(28, ry, kn[0])
    c.hline(25, 27, 32, rd[3])  # red strap

    # Interior Item B: Stacked Bright Orange Traffic Cones (カラーコーン) at front-left (x=18..22, y=31..40)
    # Square orange base at y=39..40
    c.fill_rect(18, 39, 22, 40, og[3])
    c.hline(18, 22, 40, og[1])
    # Tapered orange cone body (y=31..38) with white reflective collar band (y=34..35)
    c.set(20, 31, og[5])
    c.hline(19, 21, 32, og[4])
    c.set(21, 32, og[3])
    c.hline(19, 21, 33, og[4])
    c.hline(19, 21, 34, wh[6])  # reflective white collar!
    c.set(21, 34, wh[4])
    c.hline(19, 21, 35, wh[5])
    c.hline(18, 22, 36, og[4])
    c.set(22, 36, og[2])
    c.hline(18, 22, 37, og[3])
    c.hline(18, 22, 38, og[3])

    # Interior Item C: Red-Topped Vaulting Springboard (踏切板) peeking at front-center (x=22..27, y=36..41)
    for y in range(36, 40):
        for x in range(22, 28):
            c.set(x, y, wh[5] if y == 36 else (rd[3] if x < 26 else rd[2]))
    c.hline(22, 27, 40, cd[4])
    c.hline(22, 27, 41, dw[1])

    # --- 4. Left & Right Slatted Wooden Sliding Doors (x=5..17 & x=31..42, y=17..42) ---
    def draw_slatted_gym_door(dx1: int, dx2: int, handle_x: int) -> None:
        # Outer solid cedar stiles & top/mid/bottom rails
        for y in range(17, 43):
            for x in range(dx1, dx2 + 1):
                if x in (dx1, dx2) or y in (17, 42):
                    c.set(x, y, dw[0])
                elif x in (dx1 + 1, dx2 - 1) or y in (18, 29, 30, 40, 41):
                    col = cd[5] if (x == dx1 + 1 or y in (18, 29)) else (cd[4] if x < (dx1 + dx2) // 2 + 2 else cd[3])
                    c.set(x, y, col)
                else:
                    # Vertical slatted wooden bars inside upper (y=19..28) & lower (y=31..39) panels!
                    slat_mod = (x - (dx1 + 2)) % 2
                    if slat_mod == 0:
                        c.set(x, y, cd[4] if y < 30 else fw[4])
                    else:
                        c.set(x, y, wd[1] if y < 29 else dw[1])
        # Recessed brass/steel oval sliding finger-pull cup on inner stile (y=28..31)
        c.fill_rect(handle_x, 28, handle_x + 1, 31, dw[1])
        c.vline(handle_x, 29, 30, sl[4])

    # Left door slid partway left (x=5..17, handle near inner right edge x=15)
    draw_slatted_gym_door(5, 17, 15)
    # Cast shadow from left door edge onto interior floor/wall (x=18)
    for sy in range(17, 42):
        if c.get(18, sy) in (dw[2], dw[1]):
            c.set(18, sy, dw[0])

    # Right door slid partway right (x=31..42, handle near inner left edge x=32)
    draw_slatted_gym_door(31, 42, 32)

    # --- 5. Recessed Aluminum/Steel Floor Track & Gym Wood Sill (x=2..45, y=42..44) ---
    c.hline(5, 42, 42, sl[3])
    c.hline(5, 42, 43, sl[2])
    # Subtle track groove line
    for gx in range(6, 42, 2):
        c.set(gx, 42, sl[4])
    c.hline(3, 44, 44, cd[3])
    c.hline(2, 45, 44, dw[0])

    c.save("jp-j08-gym-storage-door")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-gym-stage-podium", 4, 3, "A"),
    ("jp-j08-grand-piano-school", 3, 3, "A"),
    ("jp-j08-folding-chairs-row", 4, 2, "B"),
    ("jp-j08-gym-vault-box", 2, 2, "B"),
    ("jp-j08-gym-mat-stack", 3, 2, "B"),
    ("jp-j08-ball-cage-gym", 2, 2, "B"),
    ("jp-j08-basketball-hoop-g", 3, 4, "A"),
    ("jp-j08-graduation-banner", 4, 2, "A"),
    ("jp-j08-scoreboard-flip-g", 2, 2, "B"),
    ("jp-j08-gym-storage-door", 3, 3, "A"),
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
        "J08 Japanese School Gymnasium Stage, Grand Piano, PE Gear & Graduation - Batch j08_b08 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j08-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_gym_stage_podium()
    gen_grand_piano_school()
    gen_folding_chairs_row()
    gen_gym_vault_box()
    gen_gym_mat_stack()
    gen_ball_cage_gym()
    gen_basketball_hoop_g()
    gen_graduation_banner()
    gen_scoreboard_flip_g()
    gen_gym_storage_door()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
