#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b07
(체육대회(운도카이)·응원단·시상대 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow; Class C flat decals)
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
# 1. jp-j09-sports-day-tent (64x48, 4x3, Class A)
# 체육대회 본부 흰 천막 (홍백막 두른 본부석 긴 테이블, 마이크, 우승 트로피, 확성기, NO people!)
# ==============================================================================
def gen_sports_day_tent() -> None:
    c = Canvas(64, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    cc = P["concrete"]
    pv = P["pavement"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    nv = P["navy"]
    kr = P["kuro"]
    wd = P["wood"]

    # Wide canopy shade footprint on schoolyard dirt/ground (x=4..59, y=34..45)
    c.shadow_rect(4, 34, 59, 45, pv[0], pv[1])

    # --- 1. Recessed Rear Galvanized Tent Legs & Empty Folding Chairs Behind Table ---
    for rlx in (10, 53):
        c.vline(rlx, 18, 38, sl[2])
        c.vline(rlx + 1, 18, 38, sl[1])
        c.fill_rect(rlx - 1, 36, rlx + 2, 38, cc[2])
        c.hline(rlx - 1, rlx + 2, 36, cc[4])

    # Two unmanned dark steel folding chairs tucked behind the headquarters table (NO people!)
    for chx in (18, 38):
        c.fill_rect(chx, 23, chx + 7, 27, kr[1])
        c.hline(chx + 1, chx + 6, 23, sl[4])
        c.fill_rect(chx + 1, 24, chx + 6, 26, nv[1])
        c.vline(chx, 23, 28, sl[2])
        c.vline(chx + 7, 23, 28, sl[1])

    # --- 2. Long Cloth-Draped Headquarters Folding Table (x=12..51, y=27..42) ---
    # Parallel vertical sides (x=12..51), 6px 3/4 white cloth tabletop (y=27..32), front kohaku skirt (y=33..41)
    # Dark steel table legs peeking slightly under skirt hem at y=41..42
    for lx in (14, 49):
        c.vline(lx, 41, 42, kr[0])
        c.vline(lx + 1, 41, 42, sl[3])

    # 3/4 White tablecloth top surface (x=12..51, y=27..32)
    c.fill_rect(12, 27, 51, 32, cw[0])
    for y in range(28, 32):
        for x in range(13, 51):
            col = wh[6] if (x + y < 68) else wh[5]
            if y == 28:
                col = wh[5]
            c.set(x, y, col)
    # Crisp bright front edge lip of white tablecloth at y=32
    c.hline(13, 50, 32, wh[6])

    # Festive Kohaku-maku (red-and-white vertical striped) ceremonial front table skirt (x=12..51, y=33..41)
    c.fill_rect(12, 33, 51, 41, mp[0])
    c.hline(13, 50, 33, rd[1])  # under-lip shadow beneath overhanging white cloth top
    for x in range(13, 51):
        band = ((x - 13) // 3) % 2
        fold_shade = ((x - 13) % 3) == 2
        for y in range(34, 41):
            if band == 0:
                # Crimson stripe
                col = rd[2] if (fold_shade or y == 40) else (rd[4] if y < 37 else rd[3])
            else:
                # Crisp white stripe
                col = cw[2] if (fold_shade or y == 40) else (wh[6] if y < 37 else wh[5])
            c.set(x, y, col)
    # Gold braided trim cord along top of kohaku skirt (y=33..34 transition)
    for x in range(13, 51, 2):
        c.set(x, 33, yl[3])

    # Centered "本部" (Headquarters) white ceremonial plaque pinned to front skirt (x=28..35, y=34..39)
    c.fill_rect(28, 34, 35, 39, wh[6])
    c.stroke_rect(28, 34, 35, 39, yl[2])
    # Bold miniature dark kanji strokes inside plaque
    c.vline(30, 35, 38, kr[0])
    c.hline(29, 31, 36, kr[0])
    c.vline(33, 35, 38, kr[0])
    c.hline(32, 34, 36, rd[2])

    # --- 3. Props on the Headquarters Tabletop (Megaphone, Program, Mic+PA, Golden Trophy) ---
    # (a) Left: Bright Red-and-White Cone Megaphone (x=14..20, y=25..30) + Program Clipboard (x=21..25, y=28..31)
    # Megaphone mouth pointing left-front
    c.vline(14, 26, 29, wh[6])
    c.vline(15, 26, 29, rd[4])
    c.vline(16, 26, 29, rd[3])
    c.vline(17, 27, 29, rd[4])
    c.vline(18, 27, 28, wh[6])
    c.set(19, 28, wh[5])
    c.set(17, 30, kr[1])  # pistol grip handle resting on cloth
    c.hline(14, 16, 25, mp[1])
    c.hline(14, 16, 30, mp[1])

    # Open event program sheet / clipboard (x=21..25, y=28..30)
    c.fill_rect(21, 28, 25, 30, wd[3])
    c.fill_rect(22, 28, 24, 30, wh[6])
    c.set(22, 29, rd[3])
    c.set(24, 29, nv[2])

    # (b) Center: Broadcast Gooseneck Microphone (x=29..32, y=22..30) & Compact PA Amp Box (x=34..39, y=26..30)
    # Heavy dark cast-iron mic stand base (x=29..32, y=29..30)
    c.fill_rect(29, 29, 32, 30, kr[1])
    c.hline(29, 31, 29, sl[3])
    c.set(32, 30, rd[4])  # glowing red "ON AIR" power dot
    # Slender gooseneck stem + silver mesh mic capsule
    c.vline(30, 25, 28, sl[2])
    c.set(31, 24, sl[4])
    c.fill_rect(31, 22, 32, 23, sl[6])
    c.set(31, 22, wh[6])

    # Compact grey PA mixer/amp box (x=34..39, y=26..30)
    c.fill_rect(34, 26, 39, 30, kr[1])
    c.hline(35, 38, 26, sl[5])  # 3/4 top lid
    c.hline(35, 38, 27, sl[4])
    c.fill_rect(35, 28, 38, 29, kr[2])  # front control panel
    c.set(35, 28, wh[6])  # dial 1
    c.set(37, 28, yl[4])  # VU meter glow

    # (c) Right: Gleaming Golden Championship Trophy Cup with Red Winner Ribbons (x=42..49, y=21..30)
    # Dark mahogany trophy pedestal base (x=44..47, y=29..30)
    c.fill_rect(44, 29, 47, 30, wd[1])
    c.set(45, 29, yl[4])  # tiny brass nameplate
    c.set(46, 29, yl[3])
    # Golden stem (x=45..46, y=27..28)
    c.fill_rect(45, 27, 46, 28, yl[3])
    # Golden chalice cup bowl (x=43..48, y=22..26)
    c.fill_rect(44, 22, 47, 26, yl[3])
    c.vline(44, 22, 25, yl[5])
    c.set(45, 22, wh[6])  # bright gold rim specular glint
    c.vline(47, 22, 26, yl[2])
    c.hline(44, 47, 21, yl[4])
    # Curved golden handles on left & right + fluttering red winner ribbons!
    c.set(43, 23, yl[5])
    c.set(43, 24, yl[4])
    c.set(48, 23, yl[3])
    c.set(48, 24, yl[2])
    # Crimson winner ribbons dangling from handles
    c.vline(42, 24, 27, rd[4])
    c.set(42, 28, rd[3])
    c.vline(49, 24, 27, rd[3])
    c.set(49, 28, rd[2])

    # --- 4. Under-Canopy Steel Truss Frame & Front Tent Poles (y=19..44) ---
    c.hline(7, 56, 20, sl[1])
    c.hline(7, 56, 21, sl[2])
    c.line(7, 24, 11, 20, sl[2])
    c.line(56, 24, 52, 20, sl[2])

    # Front left & right galvanized steel legs wrapped with festive red-white spiral tape!
    for flx in (5, 57):
        c.vline(flx - 1 if flx == 5 else flx + 2, 19, 43, sl[1])
        for y in range(19, 41):
            stripe_red = ((y - 19) // 3) % 2 == 0
            if stripe_red and 22 <= y <= 36:
                c.set(flx, y, rd[4] if flx == 5 else rd[3])
                c.set(flx + 1, y, rd[3] if flx == 5 else rd[2])
            else:
                c.set(flx, y, wh[6] if flx == 5 else sl[5])
                c.set(flx + 1, y, sl[3])
        c.vline(flx + 2 if flx == 5 else flx - 1, 19, 43, sl[1])
        # Heavy concrete/iron foot weight block (y=41..44)
        c.fill_rect(flx - 1, 41, flx + 2, 44, sl[1])
        c.hline(flx, flx + 1, 41, cc[5])
        c.fill_rect(flx, 42, flx + 1, 43, cc[3])

    # --- 5. Peaked White Canvas Canopy Roof & Valance Skirt (x=3..60, y=2..19) ---
    for y in range(3, 15):
        t = (y - 3) / 11.0
        lx = int(round(20 - 17 * t))
        rx = int(round(43 + 17 * t))
        hip_l = int(round(20 - 4 * t))
        hip_r = int(round(43 + 4 * t))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 3:
                c.set(x, y, cw[0])
            elif x < hip_l:
                c.set(x, y, wh[6] if y < 11 else wh[5])
            elif x > hip_r:
                c.set(x, y, cw[3] if x < rx - 2 else cw[2])
            else:
                col = wh[6] if (x + y * 2 < 47) else wh[5]
                if x in (hip_l, hip_r, 31):
                    col = cw[4]
                if y == 4:
                    col = wh[6]
                c.set(x, y, col)

    # Galvanized ridge finials at (20, 2) & (43, 2)
    c.set(20, 2, sl[4])
    c.set(43, 2, sl[4])

    # Hanging vertical canvas valance skirt (x=3..60, y=15..19)
    c.hline(3, 60, 15, cw[1])
    for y in range(16, 19):
        for x in range(4, 60):
            if x in (17, 31, 46):
                c.set(x, y, cw[3])
            elif x >= 47:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, wh[6] if y == 16 else (wh[5] if y == 17 else cw[4]))
        c.set(3, y, cw[0])
        c.set(60, y, cw[0])

    # Classic red school crest + navy school stencil lettering on valance (x=25..38, y=16..18)
    c.fill_rect(25, 16, 27, 18, rd[3])
    c.set(26, 17, wh[6])
    for sx in (33, 35, 37, 39):
        c.set(sx, 17, nv[2])
    c.hline(3, 60, 19, cw[0])

    c.save("jp-j09-sports-day-tent")


# ==============================================================================
# 2. jp-j09-tamaire-basket-rw (48x64, 3x4, Class A)
# 운동회 공 넣기 타마이레 바구니 (홍팀·백팀 키 큰 장대 그물 바구니 한 쌍과 바닥에 흩어진 빨강·하양 오테다마 콩주머니)
# ==============================================================================
def gen_tamaire_basket_rw() -> None:
    c = Canvas(48, 64)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    sl = P["steel"]
    pv = P["pavement"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    nv = P["navy"]
    kr = P["kuro"]

    def draw_beanbag(bx: int, by: int, is_red: bool) -> None:
        """Draw a plump 4x3 otedama Sports Day beanbag on the ground with contact shadow."""
        c.shadow_oval(bx + 1.5, by + 2.0, 2.3, 1.3, pv[0])
        if is_red:
            c.hline(bx + 1, bx + 2, by, rd[4])
            c.set(bx, by + 1, rd[3])
            c.set(bx + 1, by + 1, rd[5])
            c.set(bx + 2, by + 1, rd[3])
            c.set(bx + 3, by + 1, mp[2])
            c.hline(bx + 1, bx + 2, by + 2, mp[1])
        else:
            c.hline(bx + 1, bx + 2, by, wh[6])
            c.set(bx, by + 1, cw[4])
            c.set(bx + 1, by + 1, wh[6])
            c.set(bx + 2, by + 1, wh[5])
            c.set(bx + 3, by + 1, cw[2])
            c.hline(bx + 1, bx + 2, by + 2, cw[0])

    def draw_tamaire_pole(cx: int, is_red: bool) -> None:
        # 1. Ground contact shadow under heavy splayed steel tripod/cross stand
        c.shadow_oval(cx, 55.5, 8.5, 3.5, pv[0], pv[1])

        # Rear stabilizer legs (3/4 depth: higher & darker)
        c.line(cx, 50, cx - 5, 53, sl[1])
        c.line(cx, 50, cx + 5, 53, sl[1])
        c.hline(cx - 6, cx - 4, 53, kr[1])
        c.hline(cx + 4, cx + 6, 53, kr[1])

        # Heavy circular cast-iron weight collar at base (cx-3..cx+3, y=52..55)
        c.fill_ellipse(cx, 54, 3.6, 1.8, sl[2])
        c.hline(cx - 2, cx + 2, 53, sl[4])

        # Front splayed steel legs (3/4 depth: lower & brighter)
        c.line(cx - 1, 52, cx - 7, 57, sl[1])
        c.line(cx - 1, 53, cx - 6, 57, sl[5])
        c.line(cx + 1, 52, cx + 7, 57, sl[1])
        c.line(cx + 1, 53, cx + 6, 57, sl[3])
        # Rubber safety end-caps on front feet
        c.fill_rect(cx - 8, 57, cx - 6, 58, kr[1])
        c.set(cx - 7, 57, sl[4])
        c.fill_rect(cx + 6, 57, cx + 8, 58, kr[1])
        c.set(cx + 7, 57, sl[3])

        # Diagonal strut braces from pole y=46 down to legs
        c.line(cx - 1, 46, cx - 4, 53, sl[3])
        c.line(cx + 1, 46, cx + 4, 53, sl[2])

        # 2. Tall Vertical Cylindrical Pole (cx-1..cx+1, y=19..53)
        for y in range(19, 54):
            c.set(cx - 2, y, sl[1])
            c.set(cx + 2, y, sl[1])
            # Team spiral ribbon wrap mid-pole (y=26..42)
            band_on = (26 <= y <= 42) and (((y - 26) // 3) % 2 == 0)
            if band_on:
                if is_red:
                    c.set(cx - 1, y, rd[5])
                    c.set(cx, y, rd[3])
                    c.set(cx + 1, y, mp[2])
                else:
                    c.set(cx - 1, y, wh[6])
                    c.set(cx, y, cw[4])
                    c.set(cx + 1, y, nv[3])
            else:
                c.set(cx - 1, y, wh[6])
                c.set(cx, y, cr[5] if not is_red else wh[5])
                c.set(cx + 1, y, cw[2])

        # Telescoping height-adjustment clamp knob at y=35..36
        c.fill_rect(cx - 2, 35, cx + 2, 36, sl[2])
        c.set(cx - 1, 35, sl[5])
        c.set(cx + 3, 35, yl[4])  # brass lock thumbscrew
        c.set(cx + 3, 36, yl[2])

        # Steel support fork brackets cradling basket bottom ring (y=18..21)
        c.line(cx - 1, 22, cx - 4, 18, sl[2])
        c.line(cx + 1, 22, cx + 4, 18, sl[2])
        c.hline(cx - 4, cx + 4, 18, sl[4])
        c.hline(cx - 4, cx + 4, 19, sl[1])

        # 3. Tapered Open-Mesh Woven Cord Basket & Packed Beanbags Inside (y=9..18)
        for y in range(9, 18):
            t = (y - 9) / 8.0
            hw = int(round(7.0 - 3.0 * t))  # tapers from half-width 7 (15px) to 4 (9px)
            lx = cx - hw
            rx = cx + hw
            for x in range(lx, rx + 1):
                if x in (lx, rx):
                    c.set(x, y, sl[1])
                    continue
                # Diamond white rope mesh pattern every 3px
                is_mesh = ((x - cx + y) % 3 == 0) or ((x - cx - y) % 3 == 0)
                # Beanbags piled inside up to y=10..17!
                if is_mesh:
                    c.set(x, y, wh[6] if x < cx + 2 else cr[4])
                else:
                    if is_red:
                        col = rd[4] if (x < cx and (x + y) % 2 == 0) else (rd[3] if x <= cx + 2 else mp[2])
                    else:
                        col = wh[5] if (x < cx and (x + y) % 2 == 0) else (cw[3] if x <= cx + 2 else cw[1])
                    c.set(x, y, col)

        # 4. 3/4 Elliptical Padded Basket Top Rim Hoop & Overflowing Beanbag Mound (y=4..10)
        # Back arc of rim hoop (y=5..7, x=cx-7..cx+7)
        rim_dark = mp[1] if is_red else cw[0]
        rim_mid = rd[3] if is_red else cw[4]
        rim_hi = rd[5] if is_red else wh[6]

        for x in range(cx - 6, cx + 7):
            ry_off = 0 if abs(x - cx) <= 4 else 1
            c.set(x, 5 + ry_off, rim_dark)
            c.set(x, 6 + ry_off, rim_mid)

        # Heaped beanbags brimming inside & peeking slightly above the 3/4 oval mouth (y=4..8)
        bag_blobs = [(-3, 6), (0, 5), (3, 6), (-4, 7), (-1, 7), (2, 7), (4, 7), (-2, 8), (1, 8)]
        for dx, by in bag_blobs:
            bx = cx + dx
            if is_red:
                c.fill_rect(bx - 1, by, bx + 1, by + 1, rd[3])
                c.set(bx - 1, by, rd[5])
                c.set(bx, by, rd[4])
                c.set(bx + 1, by + 1, mp[2])
            else:
                c.fill_rect(bx - 1, by, bx + 1, by + 1, wh[5])
                c.set(bx - 1, by, wh[6])
                c.set(bx, by, cr[6])
                c.set(bx + 1, by + 1, cw[2])

        # Front 3/4 arc of padded rim hoop overlapping bottom of mound (y=8..10)
        c.set(cx - 7, 7, rim_dark)
        c.set(cx - 7, 8, rim_hi)
        c.set(cx + 7, 7, rim_dark)
        c.set(cx + 7, 8, rim_mid)
        for x in range(cx - 6, cx + 7):
            fy = 9 if abs(x - cx) <= 4 else 8
            c.set(x, fy, rim_hi if x <= cx + 1 else rim_mid)
            c.set(x, fy + 1, rim_dark)

    # Draw back-ground scattered beanbags first, then poles, then foreground scattered beanbags!
    # Background beanbags (y=48..52)
    draw_beanbag(3, 49, True)
    draw_beanbag(18, 48, True)
    draw_beanbag(25, 49, False)
    draw_beanbag(41, 49, False)

    # Left = Crimson Team Pole (cx=13), Right = White Team Pole (cx=35)
    draw_tamaire_pole(13, True)
    draw_tamaire_pole(35, False)

    # Foreground scattered red & white beanbags around bases (y=55..60)
    draw_beanbag(2, 55, True)
    draw_beanbag(9, 59, True)
    draw_beanbag(16, 58, True)
    draw_beanbag(21, 55, False)  # stray white bag near center!
    draw_beanbag(23, 59, True)   # stray red bag near center!
    draw_beanbag(29, 58, False)
    draw_beanbag(36, 59, False)
    draw_beanbag(41, 56, False)

    c.save("jp-j09-tamaire-basket-rw")


# ==============================================================================
# 3. jp-j09-tug-of-war-rope (64x16, 4x1, Class C)
# 줄다리기 굵은 밧줄 (수평으로 길게 뻗은 굵은 삼베 꼬임 운동회 줄다리기 밧줄과 선명한 빨간 중앙 리본 데칼)
# ==============================================================================
def gen_tug_of_war_rope() -> None:
    c = Canvas(64, 16)
    st = P["straw"]
    cd = P["cedar"]
    cr = P["cream"]
    wd = P["wood"]
    pv = P["pavement"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Subtle natural ground wave along 64px span (slight tension tautness in middle, relaxed ends)
    def rope_y(x: int) -> int:
        if x < 7 or x > 56:
            return 8
        if 20 <= x <= 43:
            return 7
        return 7 if (x % 9 != 0) else 8

    # 1. Ground contact shadow directly beneath braided hawser rope (walkable decal, zero grass halo!)
    for x in range(2, 62):
        ry = rope_y(x)
        c.set_if_empty(x, ry + 4, pv[0])
        if x % 2 == 0:
            c.set_if_empty(x, ry + 5, pv[1])

    # 2. Frayed Hemp Tassel Ends + Whipped Binding Twine at Left (x=1..5) & Right (x=58..62)
    # Left frayed tassel (x=1..4)
    c.set(1, 7, st[4])
    c.set(2, 7, cr[5])
    c.set(1, 9, cd[4])
    c.set(2, 9, st[3])
    c.set(1, 11, st[2])
    c.set(2, 10, cd[3])
    c.hline(3, 4, 8, st[4])
    c.hline(3, 4, 9, cd[3])
    c.hline(3, 4, 10, wd[2])
    # Left white whipping binding collar (x=5..6)
    c.fill_rect(5, 7, 6, 11, wd[1])
    c.fill_rect(5, 8, 6, 10, wh[5])
    c.set(5, 8, wh[6])

    # Right frayed tassel (x=59..62)
    c.hline(59, 60, 8, st[4])
    c.hline(59, 60, 9, cd[3])
    c.hline(59, 60, 10, wd[2])
    c.set(61, 7, cr[5])
    c.set(62, 7, st[3])
    c.set(61, 9, st[4])
    c.set(62, 9, cd[3])
    c.set(61, 10, cd[2])
    c.set(62, 11, st[2])
    # Right white whipping binding collar (x=57..58)
    c.fill_rect(57, 7, 58, 11, wd[1])
    c.fill_rect(57, 8, 58, 10, wh[5])
    c.set(57, 8, wh[6])

    # 3. Heavy 3-Strand Twisted Manila Hemp Rope Body (x=7..56, 5px thick: ry..ry+4)
    for x in range(7, 57):
        ry = rope_y(x)
        # Diagonal braid twist phase (4px period per lay strand)
        twist = x % 4
        # Scalloped braided upper/lower contour + deep diagonal strand grooves
        c.set(x, ry, wd[2] if twist == 0 else st[2])
        if twist == 0:
            # Diagonal crease between thick hemp strands
            c.set(x, ry + 1, cd[3])
            c.set(x, ry + 2, cd[2])
            c.set(x, ry + 3, wd[2])
        elif twist == 1:
            # Sunlit top-left crest of hemp strand
            c.set(x, ry, st[4])
            c.set(x, ry + 1, cr[5])
            c.set(x, ry + 2, st[4])
            c.set(x, ry + 3, cd[3])
        elif twist == 2:
            # Full golden hemp belly
            c.set(x, ry, st[3])
            c.set(x, ry + 1, st[5])
            c.set(x, ry + 2, st[3])
            c.set(x, ry + 3, cd[2])
        else:
            # Trailing side of strand dipping into next twist groove
            c.set(x, ry + 1, st[3])
            c.set(x, ry + 2, cd[3])
            c.set(x, ry + 3, st[1])
        c.set(x, ry + 4, wd[1])

    # 4. Regulation Team-Side Marker Tape Bands (Red Team at x=19..20, White Team at x=43..44)
    for tx in (19, 20):
        ry = rope_y(tx)
        c.set(tx, ry, mp[1])
        c.set(tx, ry + 1, rd[4])
        c.set(tx, ry + 2, rd[3])
        c.set(tx, ry + 3, mp[2])
        c.set(tx, ry + 4, mp[0])

    for tx in (43, 44):
        ry = rope_y(tx)
        c.set(tx, ry, cw[1])
        c.set(tx, ry + 1, wh[6])
        c.set(tx, ry + 2, wh[5])
        c.set(tx, ry + 3, cw[3])
        c.set(tx, ry + 4, cw[0])

    # 5. Bright Red Center Judge Ribbon Tied Around Middle (x=29..34, y=4..14)
    # Shadow under fluttering ribbon tails on ground
    c.shadow_oval(31.5, 13.0, 3.2, 1.5, pv[0])

    # Top knot ears peeking above rope (y=4..6)
    c.set(30, 5, rd[4])
    c.set(31, 4, rd[5])
    c.set(31, 5, rd[4])
    c.set(33, 5, rd[4])
    c.set(32, 6, mp[1])

    # Snug crimson center knot wrapped around rope (x=30..33, y=6..11)
    c.fill_rect(30, 6, 33, 11, mp[1])
    c.fill_rect(31, 7, 32, 10, rd[4])
    c.set(31, 7, rd[5])
    c.set(32, 9, rd[3])

    # Twin bright crimson ribbon tails resting forward on ground (y=11..14)
    # Left tail
    c.set(30, 11, rd[4])
    c.set(29, 12, rd[5])
    c.set(30, 12, rd[3])
    c.set(29, 13, rd[4])
    c.set(30, 13, mp[2])
    c.set(28, 14, rd[3])
    # Right tail
    c.set(33, 11, rd[3])
    c.set(33, 12, rd[4])
    c.set(34, 12, mp[2])
    c.set(34, 13, rd[3])
    c.set(35, 14, mp[2])

    c.save("jp-j09-tug-of-war-rope")


# ==============================================================================
# 4. jp-j09-bunting-flags-sch (64x32, 4x2, Class A)
# 운동장 만국기 깃발 줄 (흰 양쪽 기둥 사이에 우아한 현수선으로 걸린 다채로운 만국기 깃발 줄)
# ==============================================================================
def gen_bunting_flags_sch() -> None:
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    cc = P["concrete"]
    pv = P["pavement"]
    rd = P["red"]
    mp = P["maple"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    gr = P["green"]
    og = P["orange"]
    kr = P["kuro"]

    # 1. Twin White Schoolyard Poles & Weighted Concrete Drum Bases (Left cx=5, Right cx=58)
    for px in (5, 58):
        # Contact shadow under heavy cylindrical concrete base
        c.shadow_oval(px, 28.0, 4.5, 2.2, pv[0], pv[1])

        # Cylindrical concrete/steel portable pole weight drum in 3/4 view (px-3..px+3, y=23..29)
        c.fill_rect(px - 3, 24, px + 3, 28, cc[1])
        # Front vertical cylindrical face (y=25..28)
        for y in range(25, 29):
            for x in range(px - 3, px + 4):
                if x in (px - 3, px + 3) or y == 28:
                    c.set(x, y, cc[0])
                elif x <= px - 1:
                    c.set(x, y, cc[4])
                elif x == px:
                    c.set(x, y, cc[3])
                else:
                    c.set(x, y, cc[2])
        # 3/4 Oval Top Cap of Concrete Weight Base (y=23..25)
        c.hline(px - 2, px + 2, 23, cc[1])
        c.hline(px - 2, px + 2, 24, cc[6])
        c.hline(px - 2, px + 2, 25, cc[5])

        # Tall White Steel Pole (px-1..px+1, y=4..24) with festive red spiral ribbon!
        for y in range(4, 25):
            c.set(px - 1, y, sl[1])
            c.set(px + 1, y, sl[1])
            if 13 <= y <= 21 and ((y - 13) // 2) % 2 == 0:
                c.set(px, y, rd[4])
            else:
                c.set(px, y, wh[6])

        # Golden Spherical Brass Finial on Top of Pole (y=2..4)
        c.fill_rect(px - 1, 2, px + 1, 3, yl[3])
        c.set(px - 1, 2, yl[5])
        c.set(px, 2, wh[6])
        c.set(px + 1, 3, yl[1])

    # 2. Secondary Back Festive Pennant Streamer Line (higher shallow arc for rich Undokai festival depth!)
    def back_cord_y(x: int) -> int:
        u = (x - 31.5) / 25.5
        return int(round(8.2 - 3.2 * (u * u)))

    prev_by = back_cord_y(7)
    for x in range(7, 57):
        by = back_cord_y(x)
        c.set(x, by, cw[3])
        if abs(by - prev_by) > 1:
            c.set(x, (by + prev_by) // 2, cw[3])
        prev_by = by

    # Small colorful triangular pennants along back upper cord (alternating between front world flags)
    pennant_colors = [og, bl, yl, gr, rd, og, bl, yl]
    pennant_xs = [12, 17, 23, 28, 35, 40, 46, 51]
    for idx_p, gx in enumerate(pennant_xs):
        by = back_cord_y(gx)
        pr = pennant_colors[idx_p]
        c.hline(gx - 1, gx + 1, by + 1, pr[4])
        c.hline(gx - 1, gx, by + 2, pr[3])
        c.set(gx, by + 3, pr[2])

    # 3. Main Foreground Catenary Rope & 9 Crisp International Bankokuki Flags (x=7..56)
    def main_cord_y(x: int) -> int:
        u = (x - 31.5) / 25.5
        return int(round(12.6 - 6.6 * (u * u)))

    # Festive Red-and-White Kohaku Bows tied at left (x=6..7) & right (x=56..57) pole rings
    for bx in (6, 56):
        c.fill_rect(bx, 5, bx + 1, 7, rd[4])
        c.set(bx, 5, rd[5])
        c.set(bx, 8, wh[6])
        c.set(bx + 1, 8, rd[3])

    # Draw taut white suspension rope across x=7..56
    for x in range(7, 57):
        cy = main_cord_y(x)
        c.set(x, cy, wh[6] if x < 34 else cw[4])
        c.set_if_empty(x, cy + 1, cw[1])

    # 9 Crisp 4x6 Miniature International Flags (bankokuki) Hanging Gracefully Along Main Rope
    # Each flag is 4px wide (fx..fx+3) x 6px tall (fy..fy+5) framed by subtle material-toned border/shadow
    flag_specs = [
        (8, "jp"),    # 1. Japan (White with red hinomaru disc)
        (14, "se"),   # 2. Nordic Blue + Yellow Cross
        (19, "fr"),   # 3. Blue-White-Red Vertical Tricolor
        (25, "br"),   # 4. Green + Yellow Diamond + Blue center
        (30, "us"),   # 5. Navy canton + Red/White stripes (center lowest point)
        (35, "ch"),   # 6. Crimson + Crisp White Cross
        (41, "de"),   # 7. Dark-Red-Gold Horizontal Tricolor
        (46, "it"),   # 8. Green-White-Red Vertical Tricolor
        (52, "uk"),   # 9. Royal Blue + White/Red Cross
    ]

    for fx, kind in flag_specs:
        fy = main_cord_y(fx + 1) + 1
        # Crisp dark attachment clips on cord
        c.set(fx, fy - 1, wh[6])
        c.set(fx + 3, fy - 1, cw[4])

        if kind == "jp":
            c.fill_rect(fx, fy, fx + 3, fy + 5, wh[6])
            c.vline(fx + 3, fy, fy + 5, cw[3])
            c.hline(fx, fx + 3, fy + 5, cw[2])
            c.fill_rect(fx + 1, fy + 2, fx + 2, fy + 3, rd[3])
            c.set(fx + 1, fy + 2, rd[4])
        elif kind == "se":
            c.fill_rect(fx, fy, fx + 3, fy + 5, bl[3])
            c.vline(fx + 1, fy, fy + 5, yl[4])
            c.hline(fx, fx + 3, fy + 2, yl[5])
            c.hline(fx, fx + 3, fy + 5, nv[1])
        elif kind == "fr":
            c.vline(fx, fy, fy + 5, bl[3])
            c.vline(fx + 1, fy, fy + 5, wh[6])
            c.vline(fx + 2, fy, fy + 5, wh[5])
            c.vline(fx + 3, fy, fy + 5, rd[3])
            c.hline(fx, fx + 3, fy + 5, nv[1])
        elif kind == "br":
            c.fill_rect(fx, fy, fx + 3, fy + 5, gr[3])
            c.hline(fx + 1, fx + 2, fy + 2, yl[5])
            c.hline(fx + 1, fx + 2, fy + 3, yl[4])
            c.set(fx + 2, fy + 2, bl[3])
            c.hline(fx, fx + 3, fy + 5, gr[1])
        elif kind == "us":
            for r_i in range(6):
                c.hline(fx, fx + 3, fy + r_i, rd[3] if r_i % 2 == 0 else wh[6])
            c.fill_rect(fx, fy, fx + 1, fy + 2, nv[3])
            c.set(fx, fy, wh[6])
            c.hline(fx, fx + 3, fy + 5, mp[1])
        elif kind == "ch":
            c.fill_rect(fx, fy, fx + 3, fy + 5, rd[3])
            c.hline(fx + 1, fx + 2, fy + 2, wh[6])
            c.hline(fx + 1, fx + 2, fy + 3, wh[6])
            c.set(fx + 1, fy + 1, wh[6])
            c.set(fx + 2, fy + 4, wh[5])
            c.hline(fx, fx + 3, fy + 5, mp[1])
        elif kind == "de":
            c.fill_rect(fx, fy, fx + 3, fy + 1, kr[1])
            c.fill_rect(fx, fy + 2, fx + 3, fy + 3, rd[3])
            c.fill_rect(fx, fy + 4, fx + 3, fy + 5, yl[4])
            c.hline(fx, fx + 3, fy + 5, yl[2])
        elif kind == "it":
            c.vline(fx, fy, fy + 5, gr[3])
            c.vline(fx + 1, fy, fy + 5, wh[6])
            c.vline(fx + 2, fy, fy + 5, wh[5])
            c.vline(fx + 3, fy, fy + 5, rd[3])
            c.hline(fx, fx + 3, fy + 5, mp[1])
        elif kind == "uk":
            c.fill_rect(fx, fy, fx + 3, fy + 5, nv[3])
            c.set(fx, fy, wh[6])
            c.set(fx + 3, fy, wh[6])
            c.set(fx, fy + 4, wh[5])
            c.set(fx + 3, fy + 4, wh[5])
            c.vline(fx + 1, fy, fy + 5, rd[4])
            c.hline(fx, fx + 3, fy + 2, rd[4])
            c.hline(fx, fx + 3, fy + 5, nv[1])

    c.save("jp-j09-bunting-flags-sch")


# ==============================================================================
# 5. jp-j09-sports-scoreboard (48x48, 3x3, Class A)
# 체육대회 홍팀·백팀 점수판 (홍팀·백팀 대형 뒤집기 숫자판이 걸린 자립형 목재 학교 운동회 점수판)
# ==============================================================================
def gen_sports_scoreboard() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    nv = P["navy"]
    md = P["midori"]
    fl = P["foliage"]
    sl = P["steel"]
    yl = P["yellow"]
    pv = P["pavement"]
    kr = P["kuro"]

    # 1. Ground Contact Shadow & Sturdy 3/4 Trestle Timber Feet (y=35..45)
    c.shadow_rect(4, 40, 43, 45, pv[0], pv[1])

    # Recessed rear support struts (3/4 depth: higher & darker)
    for rpx in (10, 36):
        c.fill_rect(rpx, 35, rpx + 1, 41, wd[1])
        c.hline(rpx - 1, rpx + 2, 41, wd[0])

    # Front timber trestle legs & horizontal skid feet (x=6..9 & x=38..41, y=35..44)
    for lpx in (6, 38):
        c.fill_rect(lpx, 35, lpx + 3, 43, wd[1])
        c.vline(lpx + 1, 35, 42, cd[5])
        c.vline(lpx + 2, 35, 42, cd[3])
        # Front projecting timber foot skid (y=42..44)
        c.fill_rect(lpx - 1, 42, lpx + 4, 44, wd[0])
        c.hline(lpx, lpx + 3, 42, cd[6])
        c.hline(lpx, lpx + 3, 43, cd[4])

    # Lower wooden cross-shelf holding spare white number plaques & chalk box (x=10..37, y=36..39)
    c.fill_rect(10, 36, 37, 39, wd[1])
    c.hline(10, 37, 37, cd[5])
    c.hline(10, 37, 38, cd[3])
    # Stack of spare white reversible number cards lying flat on lower shelf
    c.fill_rect(14, 35, 20, 36, wh[6])
    c.hline(14, 20, 36, cw[3])
    c.fill_rect(23, 35, 29, 36, wh[5])
    c.fill_rect(31, 35, 34, 36, rd[4])  # red chalk eraser / rosette box

    # 2. Main Wooden Scoreboard Frame & 6px 3/4 Wooden Roof Cap (x=4..43, y=3..35)
    # Parallel vertical sides: x=4..43 (NO trapezoid!)
    # 3/4 Top Roof Ledge (y=3..8 -> 6px deep top surface + front edge + eave shadow at y=9)
    c.fill_rect(4, 3, 43, 8, wd[0])
    for y in range(4, 8):
        for x in range(5, 43):
            col = cd[5] if (x + y < 38) else cd[4]
            if y == 4:
                col = cd[4]
            if x in (17, 30):
                col = cd[3]  # subtle wood plank join
            c.set(x, y, col)
    # Bright front edge highlight of wooden roof cap at y=8
    c.hline(5, 42, 8, cd[6])

    # Scoreboard Cabinet Body (x=5..42, y=9..35)
    c.fill_rect(5, 9, 42, 35, wd[0])
    # Outer vertical cedar frame posts (x=6..7 & x=40..41) + center divider mullion (x=23..24) + bottom sill (y=33..34)
    for fx in (6, 23, 40):
        c.vline(fx, 9, 34, cd[5] if fx != 40 else cd[4])
        c.vline(fx + 1, 9, 34, cd[3])
    c.hline(6, 41, 33, cd[5])
    c.hline(6, 41, 34, cd[3])
    # 1px eave overhang shadow right below roof cap at y=9
    c.hline(6, 41, 9, wd[1])

    # Classic dark-green school chalkboard slate panels inside left (x=8..22) & right (x=25..39) bays (y=10..32)
    for bx1, bx2 in ((8, 22), (25, 39)):
        for y in range(10, 33):
            for x in range(bx1, bx2 + 1):
                col = md[2] if (x + y < 44) else md[1]
                if y == 10 or x == bx1:
                    col = fl[0]
                c.set(x, y, col)

    # 3. Team Header Plaques at Top of Bays (y=11..16)
    # Left Bay: Crimson Team ("紅組") Header Banner (x=8..22, y=11..16)
    c.fill_rect(8, 11, 22, 16, mp[1])
    c.fill_rect(9, 12, 21, 15, rd[3])
    c.hline(9, 21, 12, rd[4])
    # Crisp white pixel calligraphy strokes for "紅組" + tiny flower rosette
    c.set(10, 13, yl[5])  # gold corner pin
    c.vline(13, 12, 15, wh[6])
    c.hline(12, 14, 13, wh[6])
    c.set(12, 15, wh[5])
    c.stroke_rect(17, 12, 19, 15, wh[6])
    c.hline(17, 19, 14, wh[5])

    # Right Bay: White Team ("白組") Header Banner (x=25..39, y=11..16)
    c.fill_rect(25, 11, 39, 16, cw[1])
    c.fill_rect(26, 12, 38, 15, wh[6])
    c.hline(26, 38, 15, cw[4])
    # Crisp dark-navy pixel calligraphy strokes for "白組"
    c.set(27, 13, yl[4])
    c.stroke_rect(29, 12, 31, 15, nv[1])
    c.hline(29, 31, 14, nv[2])
    c.stroke_rect(34, 12, 36, 15, nv[1])
    c.hline(34, 36, 14, nv[2])

    # Horizontal wooden rail separating headers from hanging score cards (y=17)
    c.hline(8, 22, 17, cd[4])
    c.hline(25, 39, 17, cd[4])

    # 4. Big Reversible Hanging Number Plaques (y=18..31) — Crimson "28" vs White "25"!
    DIGITS_4X7 = {
        "2": [
            "1111",
            "0001",
            "0001",
            "1111",
            "1000",
            "1000",
            "1111",
        ],
        "5": [
            "1111",
            "1000",
            "1000",
            "1111",
            "0001",
            "0001",
            "1111",
        ],
        "8": [
            "1111",
            "1001",
            "1001",
            "1111",
            "1001",
            "1001",
            "1111",
        ],
    }

    def draw_score_plaque(px: int, digit: str, num_col: RGBA) -> None:
        # Plaque width 6px (px..px+5), height 11px (y=20..30), hung on twin steel hooks at y=18..19
        c.set(px + 1, 18, sl[5])
        c.set(px + 4, 18, sl[5])
        c.set(px + 1, 19, kr[1])
        c.set(px + 4, 19, kr[1])
        # Drop shadow on chalkboard behind hanging card
        c.vline(px + 6, 21, 31, fl[0])
        c.hline(px + 1, px + 6, 31, fl[0])
        # Crisp white reversible card body
        c.fill_rect(px, 20, px + 5, 30, wh[6])
        c.hline(px, px + 5, 30, cw[3])
        c.vline(px + 5, 20, 30, cw[4])
        # Subtle flip-card center crease at y=25
        c.hline(px, px + 5, 25, cw[4])
        # Bold 4x7 digit centered at (px+1..px+4, y=22..28)
        pat = DIGITS_4X7[digit]
        for ry_i, row_s in enumerate(pat):
            for rx_i, bit in enumerate(row_s):
                if bit == "1":
                    c.set(px + 1 + rx_i, 22 + ry_i, num_col)

    # Crimson Team Score: "2" (x=9..14) & "8" (x=16..21) in bold crimson ink
    draw_score_plaque(9, "2", rd[2])
    draw_score_plaque(16, "8", rd[2])

    # White Team Score: "2" (x=26..31) & "5" (x=33..38) in bold navy ink
    draw_score_plaque(26, "2", nv[1])
    draw_score_plaque(33, "5", nv[1])

    c.save("jp-j09-sports-scoreboard")


# ==============================================================================
# 6. jp-j09-victory-podium-123 (48x32, 3x2, Class B)
# 1·2·3등 시상대 단상 (정면에 1·2·3 번호판이 또렷이 붙은 남색·흰색 3단 계단형 학교 시상대)
# ==============================================================================
def gen_victory_podium_123() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    yl = P["yellow"]
    rd = P["red"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Ground contact shadow beneath entire 3-tier podium (x=2..45, y=26..30)
    c.shadow_rect(2, 26, 45, 30, pv[0], pv[1])

    def draw_podium_tier(x1: int, x2: int, top_y: int, rank: int) -> None:
        """
        Draw one orthogonal 3/4 podium box (parallel vertical sides x1..x2, bottom y=28):
          - 6px deep 3/4 top tread (top_y .. top_y+5) with navy non-slip mat & crisp white border
          - 1px bright white front lip at top_y+6
          - 1px under-lip eave shadow at top_y+7
          - Crisp white vertical front face (top_y+7 .. 26) + navy baseboard strip (y=27..28)
        """
        # Outer dark frame
        c.fill_rect(x1, top_y, x2, 28, nv[0])

        # 1. 3/4 Top Surface (top_y+1 .. top_y+5 -> 5px interior + 1px back rim + 1px front lip = 7px total top!)
        for y in range(top_y + 1, top_y + 6):
            for x in range(x1 + 1, x2):
                if x in (x1 + 1, x2 - 1):
                    # Crisp white wooden rim along left/right edges of top tread
                    c.set(x, y, wh[6] if x == x1 + 1 else cw[4])
                else:
                    # Deep navy non-slip rubberized/carpeted top step mat
                    col = nv[3] if (x + y < x1 + top_y + 11) else nv[2]
                    if y == top_y + 1:
                        col = nv[4]
                    elif (x + y) % 4 == 0:
                        col = bl[2]  # subtle non-slip grip texture
                    c.set(x, y, col)

        # Bright white front edge highlight lip at top_y + 6
        c.hline(x1 + 1, x2 - 1, top_y + 6, wh[6])

        # 2. Front Vertical Painted White Plywood Face (top_y + 7 .. 26)
        for y in range(top_y + 7, 27):
            for x in range(x1 + 1, x2):
                if y == top_y + 7:
                    c.set(x, y, cw[1])  # crisp 1px overhang shadow beneath top tread lip
                elif x == x1 + 1:
                    c.set(x, y, wh[6])
                elif x >= x2 - 2:
                    c.set(x, y, cw[3])
                else:
                    c.set(x, y, wh[5] if x < (x1 + x2) // 2 + 2 else cw[4])

        # Navy blue protective bottom kick-plate baseboard (y=27)
        c.hline(x1 + 1, x2 - 1, 27, nv[2])

        # Recessed dark hand-grip carry slot near outer lower side of 2nd & 3rd tiers
        if rank == 2:
            c.hline(x1 + 2, x1 + 3, 25, cw[1])
        elif rank == 3:
            c.hline(x2 - 3, x2 - 2, 25, cw[1])

    # Draw outer lower tiers first, then tallest center 1st-place tier!
    # Left Tier: 2nd Place (x=3..16, top_y=8 -> top 8..14, front 15..28)
    draw_podium_tier(3, 16, 8, 2)
    # Right Tier: 3rd Place (x=31..44, top_y=11 -> top 11..17, front 18..28)
    draw_podium_tier(31, 44, 11, 3)
    # Center Tier: 1st Place (x=17..30, top_y=3 -> top 3..9, front 10..28)
    draw_podium_tier(17, 30, 3, 1)

    # Subtle cast shadow thrown by taller center 1st-place box onto adjacent 2nd/3rd faces
    c.vline(31, 11, 17, nv[0])
    c.vline(32, 18, 26, cw[2])

    # --- Crisp Framed Rank Plaques ("1", "2", "3") on Front Faces ---
    # Center "1" Plaque (x=20..27, y=12..23) — Gold/Navy Championship Trim!
    c.fill_rect(20, 12, 27, 23, yl[3])
    c.fill_rect(21, 13, 26, 22, wh[6])
    c.hline(20, 27, 12, yl[5])
    # Bold navy-and-crimson "1" numeral (x=22..25, y=14..21)
    c.set(22, 15, nv[2])
    c.vline(23, 14, 21, nv[1])
    c.vline(24, 14, 21, nv[2])
    c.hline(22, 25, 21, nv[1])
    # Tiny crimson-gold laurel dot accent above/beside
    c.set(21, 13, rd[4])
    c.set(26, 13, rd[4])

    # Left "2" Plaque (x=6..13, y=16..25) — Navy Trim!
    c.fill_rect(6, 16, 13, 25, nv[2])
    c.fill_rect(7, 17, 12, 24, wh[6])
    # Bold "2" numeral (x=8..11, y=18..23)
    c.hline(8, 11, 18, nv[1])
    c.vline(11, 18, 20, nv[1])
    c.hline(8, 11, 20, nv[1])
    c.vline(8, 20, 23, nv[1])
    c.hline(8, 11, 23, nv[1])

    # Right "3" Plaque (x=34..41, y=19..26) — Navy Trim!
    c.fill_rect(34, 19, 41, 26, nv[2])
    c.fill_rect(35, 20, 40, 25, wh[6])
    # Bold "3" numeral (x=36..39, y=20..25)
    c.hline(36, 39, 20, nv[1])
    c.set(39, 21, nv[1])
    c.hline(37, 39, 22, nv[1])
    c.set(39, 23, nv[1])
    c.hline(36, 39, 24, nv[1])

    c.save("jp-j09-victory-podium-123")


# ==============================================================================
# 7. jp-j09-cheering-taiko-flg (48x48, 3x3, Class A)
# 응원단 대형 북과 붉은 깃발 (경사 받침대 위의 웅장한 응원단 오다이코 큰북과 펄럭이는 진홍색 응원 단기)
# ==============================================================================
def gen_cheering_taiko_flg() -> None:
    c = Canvas(48, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    br = P["brick"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    pv = P["pavement"]
    kr = P["kuro"]

    # 1. Ground Contact Shadows under Odaiko Stand (left) & Flagpole Base (right)
    c.shadow_oval(15.5, 42.5, 12.5, 3.5, pv[0], pv[1])
    c.shadow_oval(31.5, 43.0, 5.5, 2.5, pv[0], pv[1])

    # 2. Heavy Steel Cross-Stand & Tall Oendan Flagpole + Billowing Crimson Team Flag (x=27..45, y=2..45)
    # Flagpole tripod/cross iron base (x=27..36, y=40..44)
    c.line(31, 39, 27, 43, sl[1])
    c.line(31, 40, 28, 43, sl[4])
    c.line(31, 39, 36, 43, sl[1])
    c.line(31, 40, 35, 43, sl[3])
    c.fill_rect(30, 38, 32, 44, sl[2])
    c.vline(31, 38, 43, sl[5])

    # Billowing Crimson Oendan Spirit Flag ("必勝" / Team Banner, x=32..45, y=6..34)
    # Dynamic wind wave offset by column dx = x - 32
    for x in range(32, 46):
        dx = x - 32
        wave = int(round(1.4 * math.sin(dx * 0.55)))
        top_f = 6 + wave + (1 if dx > 9 else 0)
        bot_f = 31 + wave + (1 if dx > 8 else 0)

        for y in range(top_f, bot_f + 1):
            # Golden fringe border along top, bottom, and outer fly edge (x == 45)!
            is_fringe = (y == top_f) or (y == bot_f) or (x == 45 and (y % 2 == 0))
            if is_fringe:
                c.set(x, y, yl[5] if (x + y) % 2 == 0 else yl[3])
            elif y in (top_f + 1, bot_f - 1) or x == 44:
                # Inner gold brocade trim line
                c.set(x, y, yl[4] if dx % 3 != 2 else yl[2])
            else:
                # Rich rippling crimson silk/cotton banner folds
                fold = dx % 5
                if fold in (0, 1):
                    col = rd[4] if y < top_f + 12 else rd[3]
                elif fold == 2:
                    col = rd[3]
                elif fold == 3:
                    col = mp[3]
                else:
                    col = mp[1]
                c.set(x, y, col)

    # Bold white cheering kanji / emblem strokes ("必勝" spirit motif) across crimson banner (x=35..42, y=12..26)
    # Upper character motif (y=12..17)
    c.line(36, 13, 41, 17, wh[6])
    c.line(41, 13, 36, 17, wh[6])
    c.vline(38, 12, 16, wh[6])
    c.set(35, 15, wh[5])
    c.set(42, 15, wh[5])
    # Lower character motif (y=20..26)
    c.vline(36, 20, 26, wh[6])
    c.vline(38, 20, 26, wh[5])
    c.hline(36, 38, 20, wh[6])
    c.hline(36, 38, 23, wh[6])
    c.hline(39, 42, 21, wh[6])
    c.hline(39, 42, 24, wh[6])
    c.vline(41, 20, 26, wh[6])

    # Tall Bamboo/Lacquer Oendan Flagpole Shaft (x=30..31, y=5..39)
    for y in range(5, 39):
        c.set(30, y, cd[6] if y % 6 != 0 else wd[2])  # bamboo node rings every 6px!
        c.set(31, y, cd[3] if y % 6 != 0 else wd[1])
        # White cloth flag ties binding banner hoist to pole
        if y in (7, 15, 23, 31):
            c.hline(30, 32, y, wh[6])

    # Gleaming Golden 3-Pronged Spear Finial & Red Tassel Crown at Top of Flagpole (y=1..6)
    c.vline(30, 1, 4, yl[5])
    c.vline(31, 2, 4, yl[3])
    c.set(29, 3, yl[4])
    c.set(32, 3, yl[4])
    c.fill_rect(28, 5, 29, 7, rd[4])  # fluttering red pole-top tassel

    # 3. Massive Wooden Odaiko Drum on Tilted Yagura Wooden Frame (x=3..28, y=15..44)
    # Rear wooden stand legs (y=32..41)
    c.line(18, 33, 25, 41, wd[1])
    c.line(19, 33, 26, 41, wd[2])

    # Bulging Lacquered Keyaki Red-Brown Barrel Body extending back-right in 3/4 view (x=11..27, y=15..36)
    for y in range(15, 37):
        for x in range(11, 28):
            # Tilted 3/4 barrel envelope centered around (19.5, 25.0)
            dx = (x - 19.0) / 8.2
            dy = (y - 25.0) / 9.8
            if dx * dx + dy * dy <= 1.0:
                # Cylindrical barrel stave lighting (top-left bright, bottom-right deep mahogany)
                if dx * dx + dy * dy >= 0.84:
                    c.set(x, y, dw[1])
                else:
                    light = -dx * 0.4 + -dy * 0.7
                    if light > 0.35:
                        col = br[5]
                    elif light > 0.05:
                        col = br[4]
                    elif light > -0.25:
                        col = br[3]
                    else:
                        col = wd[2]
                    # Wood stave grain lines along barrel
                    if (y - (x // 4)) % 3 == 0 and col in (br[4], br[3]):
                        col = wd[4] if col == br[4] else wd[3]
                    c.set(x, y, col)

    # Golden brass carry-ring boss centered cleanly on upper barrel body (x=19..21, y=18..20)
    c.fill_rect(19, 18, 21, 20, dw[1])
    c.set(20, 18, yl[5])
    c.set(19, 19, yl[4])
    c.set(21, 19, yl[3])
    # Festive red-and-white twisted hachimaki spirit cord tied cleanly across lower stand crossbar!

    # Large Circular/Elliptical Taut Cream Cowhide Front Drumhead Face (cx=13.0, cy=27.5, rx=8.5, ry=9.0)
    cx_d, cy_d, rx_d, ry_d = 13.0, 27.5, 8.4, 8.8
    for y in range(18, 38):
        for x in range(4, 23):
            dx = (x - cx_d) / rx_d
            dy = (y - cy_d) / ry_d
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.80:
                    # Outer dark wood/hide rim + ring of black iron byo studs!
                    is_stud = ((x + y) % 2 == 0) and d2 < 0.95
                    c.set(x, y, kr[0] if is_stud else wd[2])
                elif d2 >= 0.66:
                    c.set(x, y, cr[4] if (x + y < 40) else cr[3])
                else:
                    # Taut sunlit cream cowhide drum skin with subtle center strike patina
                    if d2 <= 0.14:
                        c.set(x, y, kn[4] if (x + y) % 2 == 0 else cr[5])
                    else:
                        c.set(x, y, cr[6] if (x + y < 40) else cr[5])

    # Bold painted 3-comma Mitsudomoe / crimson spirit crest in center of taiko drumhead (x=11..15, y=26..29)
    c.set(12, 26, rd[3])
    c.set(13, 26, rd[4])
    c.set(14, 27, rd[3])
    c.set(13, 29, rd[3])
    c.set(11, 28, rd[3])

    # Front Tilted Cedar Yagura Frame Legs Cradling the Drum (y=32..44)
    # Front-left A-leg (x=5..9, y=34..43)
    c.line(8, 34, 5, 43, wd[1])
    c.line(9, 34, 6, 43, cd[5])
    c.line(10, 35, 7, 43, cd[3])
    # Front-right A-leg (x=17..22, y=34..43)
    c.line(18, 35, 21, 43, wd[1])
    c.line(17, 35, 20, 43, cd[5])
    c.line(16, 35, 19, 43, cd[3])
    # Horizontal timber crossbeam connecting front legs (x=6..20, y=39..40)
    c.hline(6, 20, 39, cd[5])
    c.hline(6, 20, 40, wd[2])

    # Pair of thick pale-wood Taiko Bachi drumsticks resting cleanly across lower stand shelf (x=9..17, y=41..43)
    c.line(9, 43, 16, 41, cr[6])
    c.line(10, 44, 17, 42, kn[4])

    c.save("jp-j09-cheering-taiko-flg")


# ==============================================================================
# 8. jp-j09-water-jug-cooler-s (48x32, 3x2, Class B)
# 운동부 대형 보온 물통 테이블 (파랑·빨강 대형 스포츠 보온 물통 2개, 종이컵 더미, 꿀절임 레몬 통이 놓인 사이드라인 접이식 테이블)
# ==============================================================================
def gen_water_jug_cooler_s() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    pv = P["pavement"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    gl = P["glass"]
    kr = P["kuro"]

    # 1. Ground Contact Shadow & Sideline Folding Table (x=4..43, y=14..28)
    c.shadow_rect(3, 25, 44, 29, pv[0], pv[1])

    # Recessed rear steel table legs (x=9, 38, y=20..26)
    for rlx in (9, 38):
        c.vline(rlx, 20, 26, sl[2])
        c.vline(rlx + 1, 20, 26, sl[1])

    # Blue plastic icebox / used-cup bin tucked beneath center of table (x=18..28, y=22..27)
    c.fill_rect(18, 22, 28, 27, nv[1])
    c.hline(18, 28, 22, wh[5])  # white bin rim
    c.fill_rect(19, 23, 27, 26, bl[3])
    c.vline(19, 23, 26, bl[4])

    # Front tubular steel folding legs + diagonal struts (x=6..7 & x=40..41, y=20..28)
    for flx in (6, 40):
        c.vline(flx, 20, 28, sl[1])
        c.vline(flx + 1, 20, 28, sl[5])
        c.set(flx, 28, kr[1])
        c.set(flx + 1, 28, kr[1])
    c.line(8, 23, 11, 20, sl[3])
    c.line(39, 23, 36, 20, sl[3])

    # Parallel vertical-sided 3/4 Folding Tabletop (x=4..43, y=14..20 -> 6px top + 1px steel apron!)
    c.fill_rect(4, 14, 43, 20, sl[1])
    for y in range(15, 19):
        for x in range(5, 43):
            c.set(x, y, wh[6] if (x + y < 44) else cw[4])
    # Bright front tabletop edge highlight at y=19 + steel apron at y=20
    c.hline(5, 42, 19, wh[6])
    c.hline(5, 42, 20, sl[3])

    # 2. Twin Large Insulated Cylindrical Sports Water Cooler Jugs (Blue Left, Red Center)
    def draw_water_jug(jx: int, is_blue: bool) -> None:
        """Draw an 11px-wide (jx..jx+10) x 14px-tall (y=3..17) 3/4 cylindrical sports cooler jug."""
        body_ramp = bl if is_blue else rd
        dark_col = nv[0] if is_blue else mp[0]
        deep_col = nv[2] if is_blue else mp[2]

        # Subtle tabletop contact shadow right around base of jug (y=17)
        c.hline(jx + 1, jx + 9, 17, cw[2])

        # Side moulded white plastic carry handles at (jx-1, y=8..10) & (jx+11, y=8..10)
        c.vline(jx - 1, 8, 10, sl[2])
        c.set(jx - 1, 8, wh[6])
        c.vline(jx + 11, 8, 10, sl[2])
        c.set(jx + 11, 8, cw[3])

        # Cylindrical insulated body (jx..jx+10, y=6..16)
        for y in range(6, 17):
            # Bottom rounded contour at y=16
            inset = 1 if y == 16 else 0
            for x in range(jx + inset, jx + 11 - inset):
                if x in (jx + inset, jx + 10 - inset) or y == 16:
                    c.set(x, y, dark_col)
                elif y in (10, 11):
                    # Crisp white horizontal sports-brand wrap band around middle!
                    if x <= jx + 3:
                        c.set(x, y, wh[6])
                    elif x <= jx + 7:
                        c.set(x, y, wh[5])
                    else:
                        c.set(x, y, cw[3])
                else:
                    # Smooth 3/4 cylindrical shading (top-left bright highlight -> deep right shadow)
                    dx = x - jx
                    if dx <= 2:
                        col = body_ramp[4]
                    elif dx == 3:
                        col = body_ramp[5]  # specular cylindrical highlight band!
                    elif dx <= 6:
                        col = body_ramp[3]
                    elif dx <= 8:
                        col = body_ramp[2]
                    else:
                        col = deep_col
                    c.set(x, y, col)

        # Tiny colored logo pixels on the white middle label band (y=10..11)
        c.hline(jx + 4, jx + 6, 10, body_ramp[3])

        # 3/4 Elliptical Insulated Screw-Top White Lid Cap (jx..jx+10, y=3..6)
        c.hline(jx + 2, jx + 8, 2, sl[1])
        c.hline(jx + 1, jx + 9, 3, wh[6])
        c.set(jx, 4, sl[1])
        c.set(jx + 10, 4, sl[1])
        c.hline(jx + 1, jx + 9, 4, wh[6])
        c.hline(jx + 1, jx + 9, 5, cw[4])
        c.hline(jx + 2, jx + 8, 6, sl[2])  # lid rim seam
        # Top recessed bail handle grip on center of lid (jx+4..jx+6, y=3..4)
        c.hline(jx + 4, jx + 6, 3, body_ramp[3])
        c.set(jx + 5, 4, sl[2])

        # Front bottom push-button dispenser spigot tap protruding over table (jx+4..jx+6, y=14..17)
        c.fill_rect(jx + 4, 14, jx + 6, 16, wh[6])
        c.set(jx + 5, 14, rd[4] if is_blue else yl[4])  # push button on top of spigot
        c.set(jx + 5, 17, gl[5])  # tiny cold water droplet glint at nozzle

    # Left: Blue Sports Cooler Jug (x=6..16)
    draw_water_jug(6, True)
    # Center: Red Sports Cooler Jug (x=19..29)
    draw_water_jug(19, False)

    # 3. Right Side of Tabletop: Twin Inverted Stacks of Paper Cups & Honey-Lemon Slices Box (x=31..42)
    # Tall stack of white paper cups (x=31..33, y=8..16)
    c.fill_rect(31, 8, 33, 16, cw[1])
    for cy in range(8, 17):
        if cy % 2 == 0:
            c.set(31, cy, wh[6])
            c.set(32, cy, wh[6])
            c.set(33, cy, cw[4])
        else:
            c.set(31, cy, cw[4])
            c.set(32, cy, wh[5])
            c.set(33, cy, cw[2])

    # Shorter second stack of paper cups (x=34..36, y=11..16)
    for cy in range(11, 17):
        c.set(34, cy, wh[6] if cy % 2 == 0 else cw[4])
        c.set(35, cy, wh[5] if cy % 2 == 0 else cw[3])
        c.set(36, cy, cw[2])

    # Clear plastic Tupperware container filled with bright yellow sliced honey-lemons! (x=35..41, y=13..17)
    c.fill_rect(35, 13, 41, 17, gl[3])
    c.stroke_rect(35, 13, 41, 17, wh[6])
    c.hline(35, 41, 17, gl[2])
    # Sunny yellow lemon slices packed inside container (x=36..40, y=14..16)
    c.fill_rect(36, 14, 40, 16, yl[4])
    c.set(36, 14, yl[5])
    c.set(37, 15, wh[6])  # lemon pith highlight
    c.set(39, 14, yl[5])
    c.set(39, 15, yl[3])
    c.set(40, 16, yl[2])

    c.save("jp-j09-water-jug-cooler-s")


# ==============================================================================
# 9. jp-j09-start-pistol-table (32x32, 2x2, Class B)
# 출발 신호총·릴레이 바통 테이블 (은색 출발 신호총, 컬러 알루미늄 릴레이 바통, 호루라기, 클립보드가 놓인 심판용 소형 테이블)
# ==============================================================================
def gen_start_pistol_table() -> None:
    c = Canvas(32, 32)
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    pv = P["pavement"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    gr = P["green"]
    kr = P["kuro"]

    # 1. Ground Contact Shadow & Small Folding Referee Table (x=3..28, y=10..28)
    c.shadow_rect(3, 25, 28, 29, pv[0], pv[1])

    # Recessed rear folding steel legs (x=7, 24, y=19..25)
    for rlx in (7, 24):
        c.vline(rlx, 19, 25, sl[2])
        c.set(rlx, 25, kr[1])

    # Lower wire shelf under table holding rolled Red & White referee signal flags! (x=7..24, y=23..25)
    c.hline(6, 25, 24, sl[2])
    # Rolled red signal flag + white signal flag onwooden sticks
    c.hline(8, 16, 23, rd[4])
    c.hline(17, 19, 23, cd[5])
    c.hline(12, 20, 24, wh[6])
    c.hline(21, 23, 24, cd[4])

    # Front tubular steel legs (x=4..5 & x=26..27, y=19..28)
    for flx in (4, 26):
        c.vline(flx, 19, 28, sl[1])
        c.vline(flx + 1, 19, 28, sl[5])
        c.hline(flx, flx + 1, 28, kr[1])

    # Parallel vertical-sided 3/4 Wooden Referee Tabletop (x=3..28, y=10..19 -> deep 8px 3/4 top + front lip + apron!)
    c.fill_rect(3, 10, 28, 19, wd[1])
    for y in range(11, 18):
        for x in range(4, 28):
            col = cd[5] if (x + y < 34) else cd[4]
            if y == 11:
                col = cd[4]
            c.set(x, y, col)
    # Bright front wooden lip highlight at y=18 + steel/wood apron at y=19
    c.hline(4, 27, 18, cd[6])
    c.hline(4, 27, 19, wd[2])

    # 2. Referee Gear Arranged Clearly on the 3/4 Tabletop
    # (a) Left: Dark Navy Protective Mat + Gleaming Silver Starter Pistol (x=5..11, y=11..16)
    c.fill_rect(5, 12, 11, 16, nv[1])
    c.hline(5, 11, 12, nv[2])
    # Silver revolver barrel & cylinder pointing left (x=5..9, y=12..13)
    c.hline(5, 9, 12, wh[6])
    c.hline(6, 9, 13, sl[4])
    c.fill_rect(8, 12, 9, 14, sl[5])  # revolver cylinder
    c.set(8, 12, wh[6])
    c.set(10, 12, sl[6])  # hammer spur
    # Brown walnut pistol grip angling down-right (x=9..10, y=14..15)
    c.set(9, 14, wd[4])
    c.set(10, 14, wd[3])
    c.set(10, 15, wd[2])
    # Tiny brass cap-shell box at (6, 15)
    c.fill_rect(6, 15, 7, 16, yl[4])
    c.set(6, 15, yl[5])

    # (b) Center: Four Anodized Colored Aluminum Relay Batons Lined Side-by-Side (x=13..19, y=11..15)
    # Each baton is a crisp 1x5 vertical/slightly angled metallic cylinder (Red, Blue, Gold, Green)
    batons = [
        (13, rd[4], rd[5], rd[2]),
        (15, bl[4], bl[5], bl[2]),
        (17, yl[4], yl[5], yl[2]),
        (19, gr[4], gr[5], gr[2]),
    ]
    for bx, b_mid, b_hi, b_sh in batons:
        c.set(bx, 11, wh[6])   # gleaming metallic top rim glint
        c.set(bx, 12, b_hi)
        c.set(bx, 13, b_mid)
        c.set(bx, 14, b_mid)
        c.set(bx, 15, b_sh)

    # (c) Front-Center: Silver Referee Pea Whistle on Red Neck Lanyard (x=13..18, y=16..19)
    c.hline(14, 17, 17, rd[4])
    c.set(13, 16, rd[3])
    c.set(18, 16, rd[3])
    # Gleaming silver whistle hanging slightly at front lip (x=15..16, y=16..17)
    c.fill_rect(15, 16, 16, 17, wh[6])
    c.set(16, 17, sl[4])

    # (d) Right: Referee Race-Order Clipboard & Pen (x=21..27, y=11..17)
    c.fill_rect(21, 11, 26, 17, wd[3])
    c.fill_rect(22, 12, 25, 16, wh[6])
    c.hline(23, 24, 11, sl[6])  # silver spring clip at top
    # Tiny score/lane rows written on sheet
    c.hline(22, 24, 13, nv[2])
    c.hline(22, 25, 15, rd[3])
    # Pen resting beside clipboard at x=27
    c.vline(27, 12, 15, kr[1])
    c.set(27, 12, rd[4])

    c.save("jp-j09-start-pistol-table")


# ==============================================================================
# 10. jp-j09-tire-jump-row (64x32, 4x2, Class B)
# 운동장 컬러 폐타이어 놀이 열 (빨강·노랑·파랑·초록·하양 5색으로 칠해진 반쯤 땅에 묻힌 학교 운동장 타이어 뛰어넘기 열)
# ==============================================================================
def gen_tire_jump_row() -> None:
    c = Canvas(64, 32)
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    er = P["earth"]
    so = P["soil"]
    ap = P["asphalt"]
    pv = P["pavement"]
    kr = P["kuro"]

    # Continuous compacted schoolyard earth mounting strip & contact shadows (zero grass halo!)
    for tx_c in (8, 20, 32, 44, 56):
        c.shadow_oval(tx_c, 25.5, 6.2, 2.8, pv[0], pv[1])

    # Compacted packed-earth anchor mounds around buried base of the 5-tire row (y=23..26)
    for tx_c in (8, 20, 32, 44, 56):
        for y in range(23, 27):
            hw = 5 if y in (24, 25) else 4
            for x in range(tx_c - hw, tx_c + hw + 1):
                if y == 23:
                    c.set(x, y, er[3] if x < tx_c + 2 else er[2])
                elif y == 26:
                    c.set(x, y, so[1])
                else:
                    c.set(x, y, er[2] if (x + y) % 3 != 0 else er[1])

    # 5 Half-Buried Painted Schoolyard Tires in Crisp 3/4 Perspective:
    # Each tire (width 11px: cx-5..cx+5, height above ground y=7..24) shows BOTH:
    #   1) Thick 4px curved 3/4 top/rear rubber tread thickness (y=7..11) with transverse tire tread lug grooves!
    #   2) Glossy painted front sidewall arch (y=10..24) framing the hollow dark inner arch cavity (y=16..24)!
    tire_specs = [
        # (cx, dark_outline, shade, mid, bright, spec_hi)
        (8,  mp[0], mp[2], rd[3], rd[4], rd[5]),   # 1. Bright Red
        (20, yl[0], yl[2], yl[3], yl[4], yl[5]),   # 2. Sunny Yellow
        (32, nv[0], nv[2], bl[3], bl[4], bl[5]),   # 3. Primary Blue
        (44, gr[0], gr[1], gr[3], gr[4], gr[5]),   # 4. Emerald Green
        (56, cw[0], cw[2], cw[4], wh[5], wh[6]),   # 5. Crisp White
    ]

    for cx, c_out, c_sh, c_mid, c_br, c_hi in tire_specs:
        # Step A: Draw Rear/Top 3/4 Tire Tread Thickness Arch (shifted up by 3px: center (cx, 20), rx=5.3, ry=13.0)
        for y in range(7, 24):
            for x in range(cx - 5, cx + 6):
                dx = (x - cx) / 5.3
                dy = (y - 20.5) / 13.2
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.78:
                        c.set(x, y, c_out)
                    else:
                        # Transverse rubber tire tread lug ribs across top crown!
                        is_tread_groove = ((x - cx) % 2 == 0) and (y <= 12)
                        # Slight dark rubber sneaker-scuff wear right on top vaulting crown (cx-1..cx+1, y=8)
                        if y == 8 and abs(x - cx) <= 1 and (x == cx):
                            c.set(x, y, ap[2])
                        elif is_tread_groove:
                            c.set(x, y, c_sh)
                        else:
                            c.set(x, y, c_hi if x <= cx else c_br)

        # Step B: Draw Painted Front Sidewall Arch Face (center (cx, 23.5), rx=5.3, ry=12.5)
        for y in range(11, 25):
            for x in range(cx - 5, cx + 6):
                dx = (x - cx) / 5.3
                dy = (y - 23.5) / 12.5
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.80:
                        # Crisp 1px boundary crease separating 3/4 top tread crown from front sidewall arch!
                        c.set(x, y, c_sh if y <= 14 else c_out)
                    elif d2 >= 0.30:
                        # Painted front rubber sidewall ring with molded bead highlight
                        if 0.30 <= d2 <= 0.42:
                            c.set(x, y, c_out if x > cx else c_sh)
                        elif x < cx:
                            c.set(x, y, c_hi if y < 17 else c_br)
                        elif x == cx:
                            c.set(x, y, c_br)
                        else:
                            c.set(x, y, c_mid if y < 19 else c_sh)
                    else:
                        # Hollow inner arch tunnel opening (y=17..24): deep shaded inner tire cavity & earth floor
                        if y <= 19:
                            c.set(x, y, kr[0])  # deep inner rubber ceiling shadow
                        elif y <= 22:
                            c.set(x, y, ap[1] if x <= cx else kr[0])
                        else:
                            c.set(x, y, so[0])  # shaded earth inside tire arch

        # Crisp buried base contact line where painted rubber meets packed schoolyard earth (y=24..25)
        c.hline(cx - 4, cx - 2, 24, c_out)
        c.hline(cx + 2, cx + 4, 24, c_out)
        c.hline(cx - 1, cx + 1, 24, so[1])

    c.save("jp-j09-tire-jump-row")


ITEMS = [
    ("jp-j09-sports-day-tent", 4, 3, "A"),
    ("jp-j09-tamaire-basket-rw", 3, 4, "A"),
    ("jp-j09-tug-of-war-rope", 4, 1, "C"),
    ("jp-j09-bunting-flags-sch", 4, 2, "A"),
    ("jp-j09-sports-scoreboard", 3, 3, "A"),
    ("jp-j09-victory-podium-123", 3, 2, "B"),
    ("jp-j09-cheering-taiko-flg", 3, 3, "A"),
    ("jp-j09-water-jug-cooler-s", 3, 2, "B"),
    ("jp-j09-start-pistol-table", 2, 2, "B"),
    ("jp-j09-tire-jump-row", 4, 2, "B"),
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
        "J09 Japanese School Sports Day (Undokai), Oendan & Podium - Batch j09_b07 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j09-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_sports_day_tent()
    gen_tamaire_basket_rw()
    gen_tug_of_war_rope()
    gen_bunting_flags_sch()
    gen_sports_scoreboard()
    gen_victory_podium_123()
    gen_cheering_taiko_flg()
    gen_water_jug_cooler_s()
    gen_start_pistol_table()
    gen_tire_jump_row()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
