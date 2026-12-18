#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J13 Ramen, Izakaya, Sushi, Yakitori & Okonomiyaki — Batch j13_b09
(먹자골목(요코초)·하카타 야타이·배달 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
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
    sheen: bool = False,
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
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.66) else md
                if sheen and ((x - x1) + (y - y1) * 2) % 13 in (3, 4):
                    col = hi if col == lt else lt
                elif grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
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
# 1. jp-j13-hakata-ramen-yti (64x48, 4x3, Class A)
# Unmanned iconic Fukuoka Hakata riverside wooden mobile ramen yatai stall
# with glowing warm bulbs, billowing red noren, steaming pot and wooden bench.
# ==============================================================================
def gen_hakata_ramen_yti() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    kw = P["kawara"]
    ib = P["ibushi"]
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    kn = P["kinari"]
    rd = P["red"]
    ak = P["aka"]
    or_ = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadows (cart base + front wooden customer bench)
    c.shadow_rect(6, 38, 59, 44, pv[0], pv[1])
    c.shadow_rect(12, 43, 52, 46, pv[0], pv[1])

    # 2. Yatai Canopy Roof (x=4..59, y=2..12) — Deep 11px 3/4 Orthographic Sloped Roof
    # Top ridge timber & waterproof canvas/sheet-metal batten roof
    c.hline(5, 58, 2, kw[0])
    c.hline(5, 58, 3, cd[4])  # wooden ridge pole
    c.set(5, 3, wd[0])
    c.set(58, 3, wd[0])
    for y in range(4, 11):
        for x in range(4, 60):
            if x in (4, 59):
                c.set(x, y, kw[0])
            else:
                # Subtle sun-top-left gradient across dark slate-blue yatai tarpaulin roof
                base = kw[3] if (x + (y - 4) * 3 < 46) else kw[2]
                if y == 4:
                    base = kw[4] if x < 44 else kw[3]
                # Vertical wooden batten strips every 7px on the yatai roof
                if (x - 5) % 9 == 0:
                    base = cd[3] if y < 9 else cd[2]
                elif (x - 5) % 9 == 1:
                    base = kw[1]
                c.set(x, y, base)
    # Front cedar drip fascia & eave overhang shadow
    c.hline(4, 59, 11, cd[5])
    c.set(4, 11, wd[0])
    c.set(59, 11, wd[0])
    c.hline(4, 59, 12, dw[0])

    # Rolled-up clear/cream weather tarpaulin bundle tied neatly under front eave (y=13)
    c.hline(8, 55, 13, kn[3])
    for tx in (13, 25, 38, 50):
        c.set(tx, 13, wd[2])  # tie straps

    # 3. Left Hanging Red Akachochin Lantern on Eave Hook (x=1..6, y=13..25)
    c.set(3, 12, kr[1])
    c.set(3, 13, kr[2])
    c.hline(2, 5, 14, kr[1])  # top lantern rim
    for ly in range(15, 23):
        lx1 = 1 if 16 <= ly <= 21 else 2
        lx2 = 6 if 16 <= ly <= 21 else 5
        for lx in range(lx1, lx2 + 1):
            if lx == lx1:
                col = rd[3]
            elif lx == lx2:
                col = rd[1]
            else:
                col = or_[4] if 17 <= ly <= 20 else rd[4]
            if ly in (17, 20) and lx1 < lx < lx2:
                col = rd[2]  # horizontal rib
            c.set(lx, ly, col)
    # Tiny brush stroke on lantern
    c.vline(3, 17, 20, wh[6])
    c.set(4, 18, kr[0])
    c.hline(2, 5, 23, kr[1])  # bottom lantern rim
    c.set(3, 24, yl[4])       # warm tassel

    # 4. Yatai Interior Cavity & Timber Corner Posts (x=6..57, y=14..28)
    c.fill_rect(8, 14, 55, 28, dw[1])
    # Warm timber corner posts (left x=6..8, right x=55..57)
    for px in (6, 55):
        c.vline(px, 13, 33, wd[0])
        c.vline(px + 1, 13, 33, cd[4])
        c.vline(px + 2, 13, 33, wd[3])

    # Back wooden prep shelf & vertical tanzaku menu strips inside stall (y=19..27)
    c.hline(9, 54, 23, wd[3])
    # Stacked white-and-red ramen bowls on left interior shelf (x=10..17, y=20..23)
    for bx in (10, 14):
        c.fill_rect(bx, 20, bx + 2, 22, wh[5])
        c.hline(bx, bx + 2, 21, rd[3])
    # Handwritten vertical tanzaku menu slips on right back wall (x=45..53, y=20..25)
    for mx, mcol in ((45, cr[5]), (47, yl[4]), (49, cr[6]), (51, cr[4]), (53, or_[5])):
        c.vline(mx, 20, 24, mcol)
        c.set(mx, 21, kr[1])
        c.set(mx, 23, rd[2])

    # Glowing Warm Bare Filament Bulbs hanging inside stall (visible between noren slits!)
    for bx in (18, 32, 44):
        c.set(bx, 14, kr[2])
        c.fill_rect(bx - 1, 15, bx + 1, 17, yl[4])
        c.set(bx, 16, cr[6])
        c.set(bx - 2, 16, or_[3])
        c.set(bx + 2, 16, or_[3])

    # 5. Billowing Crimson 4-Panel Noren Curtain under Front Eave (x=9..54, y=14..21)
    # 4 split panels with 2px gaps so glowing warm bulbs peek between panels!
    panels = (
        (9, 17, 0),   # slight billow offset
        (20, 29, 1),
        (34, 42, 0),
        (45, 54, 1),
    )
    c.hline(9, 54, 14, cd[3])  # bamboo noren rod
    for idx, (nx1, nx2, wave) in enumerate(panels):
        for ny in range(15, 21 + wave):
            # Subtle wind-billow shift (+1px on lower rows)
            shift = 1 if (ny >= 19 and wave == 1) else 0
            for nx in range(nx1 + shift, nx2 + shift + 1):
                if nx == nx1 + shift:
                    col = rd[3]
                elif nx == nx2 + shift:
                    col = rd[0]
                elif ny == 15:
                    col = rd[3]
                elif ny >= 19 + wave:
                    col = ak[5] if (nx + ny) % 2 == 0 else rd[3]
                else:
                    col = rd[2] if (nx - nx1) < (nx2 - nx1) // 2 + 1 else rd[1]
                c.set(nx, ny, col)

        # Crisp white calligraphy / Hakata ramen motifs on each noren flap
        cx_m = (nx1 + nx2) // 2
        if idx == 0:
            # '博' stylized pixel kanji
            c.hline(cx_m - 2, cx_m + 2, 16, wh[6])
            c.vline(cx_m, 16, 19, wh[6])
            c.set(cx_m - 2, 18, wh[5])
            c.set(cx_m + 2, 18, wh[5])
        elif idx == 1:
            # '多' / ramen swirl crest circle
            c.stroke_rect(cx_m - 2, 16, cx_m + 2, 19, wh[6])
            c.set(cx_m, 17, rd[3])
            c.set(cx_m, 18, wh[5])
        elif idx == 2:
            # 'ラ' katakana
            c.hline(cx_m - 2, cx_m + 1, 16, wh[6])
            c.hline(cx_m - 2, cx_m + 2, 18, wh[6])
            c.set(cx_m + 1, 19, wh[6])
            c.set(cx_m, 20, wh[5])
        else:
            # '麺' / vertical brush strokes
            c.vline(cx_m - 1, 16, 20, wh[6])
            c.hline(cx_m - 1, cx_m + 2, 17, wh[6])
            c.vline(cx_m + 2, 17, 20, wh[5])

    # 6. Simmering Stainless Tonkotsu Broth Stockpot & Rising White Steam (x=25..36, y=20..28)
    # 4px elliptical pot top opening showing creamy bubbling pork-bone broth!
    c.fill_ellipse(30.5, 22.0, 5.5, 2.0, st[1])
    c.fill_ellipse(30.5, 22.0, 4.6, 1.5, st[5])
    c.fill_ellipse(30.5, 22.2, 3.8, 1.1, cr[5])  # rich creamy tonkotsu soup
    c.set(29, 22, wh[6])  # broth bubble
    c.set(32, 22, cr[6])
    # Cylindrical pot body (y=23..28)
    for py in range(23, 28):
        for px in range(26, 36):
            if px == 26:
                col = st[2]
            elif px in (27, 28):
                col = cw[5]
            elif px in (29, 30, 31):
                col = st[5]
            elif px in (32, 33):
                col = st[3]
            else:
                col = st[1]
            c.set(px, py, col)
    # Pot loop handles & wooden ladle handle resting out
    c.set(25, 24, st[4])
    c.set(36, 24, st[2])
    c.line(33, 21, 36, 19, cd[5])  # ladle handle
    # Delicate rising steam wisps (opaque light cream/white pixel wisps)
    for sx, sy in ((28, 19), (27, 17), (31, 18), (32, 16), (30, 15)):
        c.set(sx, sy, wh[6] if sy % 2 == 0 else cw[4])

    # 7. Front & Side Hinoki Wood Serving Counter (x=5..58, y=28..33) — 5px 3/4 Top Plane
    _draw_top_plane(
        c, 5, 28, 58, 33,
        out=wd[0], dk=cd[3], md=cd[4], lt=cd[5], hi=cd[6], eave=dw[1],
        grain=True,
    )
    # Countertop details: steaming customer ramen bowl (x=14..19), chopstick box (x=22..25),
    # red-top condiments (x=40..44), chilled water pitcher (x=48..51)
    c.hline(15, 18, 27, wh[6])
    c.hline(14, 19, 28, rd[3])
    c.hline(15, 18, 28, cr[5])  # soup + egg/green onion
    c.set(16, 28, gr[4])
    c.hline(15, 18, 29, wh[5])
    c.set(16, 25, wh[6])        # tiny steam dot above served bowl
    # Wooden chopstick holder box
    c.fill_rect(22, 27, 25, 29, wd[3])
    c.hline(23, 24, 26, cr[5])  # chopstick tips
    # Red-cap rayu & soy bottles + pickled ginger jar
    c.vline(40, 27, 29, wh[5])
    c.set(40, 26, rd[3])
    c.vline(42, 27, 29, dw[3])
    c.set(42, 26, rd[4])
    c.fill_rect(44, 27, 45, 29, rd[2])  # beni-shoga jar
    # Clear water pitcher
    c.fill_rect(49, 26, 51, 29, P["glass"][5])
    c.hline(49, 51, 26, wh[6])

    # 8. Lower Wooden Cart Skirt & Mobile Yatai Cart Wheels (x=6..57, y=34..42)
    for y in range(34, 41):
        for x in range(6, 58):
            if x in (6, 57) or y == 40:
                c.set(x, y, wd[0])
            else:
                plank = (x - 7) % 4
                if plank == 0:
                    col = wd[2]
                elif plank == 1:
                    col = cd[4] if y < 38 else cd[3]
                elif plank == 2:
                    col = cd[3] if y < 38 else wd[4]
                else:
                    col = wd[3]
                c.set(x, y, col)
    # Horizontal timber trim rail on cart skirt
    c.hline(7, 56, 36, wd[2])
    # Cart wheels & wooden chock blocks at left (x=8..13) and right (x=50..55)
    for wx in (8, 50):
        c.fill_rect(wx, 40, wx + 4, 43, kr[1])
        c.stroke_rect(wx, 40, wx + 4, 43, kr[0])
        c.fill_rect(wx + 1, 41, wx + 3, 42, st[4])
        c.set(wx + 2, 41, cw[5])

    # 9. Unmanned Foreground Wooden Customer Bench (x=13..50, y=38..45)
    # 4px 3/4 plank seat (y=38..41) + overhang shadow (y=42) + 3 sturdy A-legs (y=43..45)
    _draw_top_plane(
        c, 13, 38, 50, 42,
        out=wd[0], dk=fw[2], md=cd[3], lt=cd[4], hi=cd[5], eave=dw[0],
        grain=True,
    )
    for lx in (16, 31, 45):
        c.vline(lx, 42, 45, wd[0])
        c.vline(lx + 1, 42, 45, cd[3])
        c.vline(lx + 2, 42, 45, wd[2])

    c.save("jp-j13-hakata-ramen-yti")


# ==============================================================================
# 2. jp-j13-yokocho-arch-sign (64x48, 4x3, Class A)
# Nostalgic warm-lit Japanese drinking-alley yokocho wooden-and-metal entrance arch
# topped with glowing red-and-amber signboard and hanging lanterns.
# Open walkthrough, NO people!
# ==============================================================================
def gen_yokocho_arch_sign() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    ib = P["ibushi"]
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    rd = P["red"]
    ak = P["aka"]
    or_ = P["orange"]
    yl = P["yellow"]
    md_ = P["midori"]
    bl = P["blue"]
    cn = P["concrete"]
    pv = P["pavement"]

    # 1. Ground contact shadows ONLY under left & right pillar bases (center x=14..49 stays 100% open!)
    c.shadow_rect(3, 43, 14, 46, pv[0], pv[1])
    c.shadow_rect(49, 43, 60, 46, pv[0], pv[1])

    # 2. Class A Deep 3/4 Metal-and-Timber Arch Roof Housing (x=3..60, y=2..8)
    _draw_top_plane(
        c, 3, 2, 60, 8,
        out=kr[0], dk=md_[1], md=md_[2], lt=md_[3], hi=md_[5], eave=kr[0],
        sheen=True,
    )
    # Standing-seam roof ribs on top plane (y=3..5)
    for rx in range(9, 57, 8):
        c.vline(rx, 3, 5, md_[4])
        c.vline(rx + 1, 3, 5, md_[1])
    # Row of glowing vintage marquee bulbs mounted along top front brow (y=6)
    for bx in range(7, 58, 5):
        c.set(bx, 6, yl[5])
        c.set(bx + 1, 6, or_[4])

    # 3. Illuminated Retro Red-and-Amber Yokocho Signboard Box (x=4..59, y=9..18)
    c.fill_rect(4, 9, 59, 18, kr[0])
    c.stroke_rect(5, 9, 58, 18, rd[1])
    # Outer glowing crimson neon/acrylic field
    c.fill_rect(6, 10, 57, 17, rd[2])
    # Left & right retro round amber emblem medallions (x=8..12, x=51..55, y=11..16)
    for ex in (8, 51):
        c.fill_rect(ex, 11, ex + 4, 16, or_[3])
        c.fill_rect(ex + 1, 12, ex + 3, 15, yl[5])
        c.set(ex + 2, 13, rd[2])
        c.set(ex + 2, 14, rd[1])

    # Central warm-amber & cream backlit marquee signboard (x=15..48, y=10..17)
    c.fill_rect(15, 10, 48, 17, or_[3])
    c.fill_rect(16, 11, 47, 16, cr[5])
    c.hline(17, 46, 11, cr[6])
    c.hline(17, 46, 16, yl[4])
    # Decorative corner rivets / bulb dots
    for cx_d in (16, 47):
        c.set(cx_d, 11, yl[5])
        c.set(cx_d, 16, yl[5])

    # Bold pixel calligraphy inside central signboard: nostalgic 4-character yokocho sign (e.g. 呑兵衛横丁 / 昭和横丁)
    # Glyph 1 (x=19..23, y=12..15)
    c.stroke_rect(19, 12, 21, 15, rd[1])
    c.hline(22, 23, 12, kr[0])
    c.hline(22, 23, 14, kr[0])
    c.vline(23, 12, 15, kr[0])
    # Glyph 2 (x=26..30, y=12..15)
    c.hline(26, 30, 12, kr[0])
    c.vline(28, 12, 15, kr[0])
    c.stroke_rect(26, 14, 30, 15, rd[1])
    # Glyph 3 '横' (x=33..37, y=12..15)
    c.vline(33, 12, 15, kr[0])
    c.set(34, 13, kr[0])
    c.hline(35, 37, 12, kr[0])
    c.stroke_rect(35, 13, 37, 14, kr[0])
    c.set(35, 15, rd[1])
    c.set(37, 15, rd[1])
    # Glyph 4 '丁' (x=40..44, y=12..15)
    c.hline(40, 44, 12, kr[0])
    c.vline(42, 12, 15, kr[0])
    c.set(41, 15, kr[0])

    # 4. Steel-and-Timber Crossbeam & Curved Iron Arch Gussets (y=19..25)
    c.fill_rect(4, 19, 59, 20, dw[2])
    c.hline(5, 58, 19, cd[3])
    c.hline(4, 59, 20, kr[0])
    # Decorative curved iron bracket gussets at inner top corners (x=12..16 and x=47..51)
    for step in range(4):
        c.hline(12, 15 - step, 21 + step, ib[2])
        c.set(15 - step, 21 + step, ib[4])
        c.hline(48 + step, 51, 21 + step, ib[2])
        c.set(48 + step, 21 + step, ib[4])

    # 5. Row of 4 Glowing Hanging Chochin Lanterns across Arch Span (y=21..27)
    # Entire space below y=27 (x=13..50, y=28..47) remains 100% open transparent walkthrough!
    lantern_specs = (
        (17, True),   # crimson lantern
        (25, False),  # warm cream-amber lantern
        (34, True),   # crimson lantern
        (42, False),  # warm cream-amber lantern
    )
    for lx, is_red in lantern_specs:
        c.set(lx + 2, 20, kr[2])        # hanging hook
        c.hline(lx + 1, lx + 3, 21, kr[0])  # top cap
        for ly in range(22, 26):
            for px in range(lx, lx + 5):
                if is_red:
                    if px == lx:
                        col = rd[3]
                    elif px == lx + 4:
                        col = rd[1]
                    else:
                        col = or_[4] if ly in (23, 24) else rd[4]
                else:
                    if px == lx:
                        col = cr[5]
                    elif px == lx + 4:
                        col = yl[2]
                    else:
                        col = cr[6] if ly in (23, 24) else yl[4]
                c.set(px, ly, col)
        # Tiny vertical brush mark on each lantern
        c.vline(lx + 2, 23, 24, wh[6] if is_red else kr[0])
        c.hline(lx + 1, lx + 3, 26, kr[0])  # bottom cap
        c.set(lx + 2, 27, yl[4])            # warm glow tassel

    # 6. Left & Right Timber-and-Iron Support Pillars with Backlit Mini Tenant Signs (y=21..45)
    for side, px1, px2 in (("L", 4, 12), ("R", 51, 59)):
        # Main vertical iron-framed aged cedar column (y=21..40)
        for y in range(21, 41):
            c.set(px1, y, kr[0])
            c.set(px1 + 1, y, ib[3])
            for x in range(px1 + 2, px2 - 1):
                c.set(x, y, cd[3] if x < (px1 + px2) // 2 else wd[3])
            c.set(px2 - 1, y, ib[1])
            c.set(px2, y, kr[0])

        # Mini stacked glowing alley-bar directory lightboxes mounted on each pillar!
        bar_signs = (
            (23, 26, cr[6], rd[2]),
            (28, 31, yl[5], kr[0]),
            (33, 36, rd[3], wh[6]),
            (37, 39, bl[2], wh[6]),
        ) if side == "L" else (
            (23, 26, yl[5], rd[1]),
            (28, 31, md_[3], wh[6]),
            (33, 36, cr[6], kr[0]),
            (37, 39, or_[4], wh[6]),
        )
        for sy1, sy2, bg, fg in bar_signs:
            c.fill_rect(px1 + 2, sy1, px2 - 2, sy2, bg)
            c.hline(px1 + 3, px2 - 3, sy1 + 1, fg)
            if sy2 - sy1 >= 3:
                c.set(px1 + 3, sy2 - 1, fg)
                c.set(px2 - 3, sy2 - 1, fg)

        # Stone/concrete 3/4 pillar plinth base (x=px1-1..px2+1, y=40..45)
        bx1 = px1 - 1
        bx2 = px2 + 1
        _draw_top_plane(
            c, bx1, 40, bx2, 43,
            out=cn[0], dk=cn[3], md=cn[4], lt=cn[5], hi=cn[6], eave=cn[1],
        )
        c.fill_rect(bx1, 43, bx2, 45, cn[3])
        c.stroke_rect(bx1, 43, bx2, 45, cn[0])
        c.hline(bx1 + 1, bx2 - 1, 43, cn[4])

    c.save("jp-j13-yokocho-arch-sign")


# ==============================================================================
# 3. jp-j13-delivery-cub-box (48x32, 3x2, Class B)
# Classic green-and-cream Japanese Super-Cub delivery moped fitted with
# a rear chrome spring-suspended aluminum okamochi noodle delivery box.
# ==============================================================================
def gen_delivery_cub_box() -> None:
    c = Canvas(48, 32)
    md = P["midori"]
    gr = P["foliage"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    ib = P["ibushi"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    cd = P["cedar"]
    pv = P["pavement"]

    # 1. Ground contact shadow under parked Super-Cub delivery scooter (facing left)
    c.shadow_oval(23.5, 28.0, 19.5, 2.6, pv[0], pv[1])

    # 2. Front & Rear Spoked Moped Wheels (Front: cx=10, cy=23; Rear: cx=34, cy=23)
    for wcx in (10, 34):
        # Outer dark rubber tire (rx=4.5, ry=4.5)
        c.fill_ellipse(wcx, 23.5, 4.6, 4.6, kr[0])
        c.fill_ellipse(wcx, 23.5, 3.8, 3.8, kr[2])
        # Alloy rim & bright silver hub
        c.fill_ellipse(wcx, 23.5, 2.7, 2.7, st[4])
        c.fill_ellipse(wcx, 23.5, 1.8, 1.8, st[2])
        c.set(wcx, 23, cw[5])
        c.set(wcx - 1, 22, st[6])
        c.set(wcx + 1, 25, st[5])

    # Parked center steel kickstand (x=22..25, y=25..29)
    c.line(23, 24, 21, 29, kr[1])
    c.line(24, 24, 23, 29, st[2])
    c.hline(20, 23, 29, kr[0])

    # 3. Classic Green-and-Cream Super-Cub Body, Step-Through Frame & Muffler
    # Front curved green mudguard fender over front wheel (x=5..13, y=18..21) — 3/4 top visible!
    c.hline(6, 11, 18, md[5])
    c.hline(5, 12, 19, md[3])
    c.hline(5, 8, 20, md[2])
    c.set(12, 20, md[1])
    # Front fork suspension leg angled down to front axle
    c.line(12, 14, 10, 23, md[3])
    c.line(13, 14, 11, 23, st[4])

    # Iconic Cream Leg-Shield Apron (x=11..17, y=11..23) showing 3/4 front-left curve + inner apron
    for ly in range(11, 24):
        lx1 = 11 if ly >= 14 else 12
        lx2 = 16 if ly <= 18 else 17
        for lx in range(lx1, lx2 + 1):
            if lx == lx1:
                col = cr[6]
            elif lx == lx1 + 1:
                col = cr[5]
            elif lx == lx2:
                col = cr[2]
            else:
                col = cr[4]
            c.set(lx, ly, col)
    c.vline(10, 14, 20, cr[1])  # outer front edge outline

    # Step-through low frame & engine crankcase + chrome exhaust muffler
    # Step-through green frame spine (x=15..28, y=18..23)
    c.fill_rect(15, 20, 26, 23, md[2])
    c.hline(15, 22, 19, cr[3])  # step-through floorboard trim
    # Silver horizontal 50cc engine cylinder & crankcase (x=17..24, y=22..25)
    c.fill_rect(17, 22, 24, 24, st[4])
    c.hline(17, 23, 22, cw[4])
    c.hline(17, 24, 25, st[1])
    c.set(20, 23, kr[1])  # footpeg / kickstarter hub

    # Rear green body fender & cream side battery cover (x=21..37, y=16..22)
    c.fill_rect(21, 16, 35, 21, md[3])
    c.hline(21, 34, 16, md[5])  # 3/4 upper body ridge highlight
    c.hline(32, 37, 18, md[4])  # rear fender arch
    c.hline(34, 38, 19, md[2])
    c.set(38, 18, rd[3])        # rear red taillight lens
    c.set(38, 17, or_[4])       # rear amber winker
    # Cream oval side-cover panel with red Cub emblem dot (x=23..27, y=18..20)
    c.fill_rect(23, 18, 27, 20, cr[5])
    c.set(25, 19, rd[3])

    # Long gleaming chrome exhaust muffler pipe (x=20..38, y=24..25)
    c.hline(21, 38, 24, cw[5])
    c.hline(20, 38, 25, st[2])
    c.set(39, 24, st[1])

    # 4. Handlebars, Headlight Cowl & 3/4 Padded Saddle Seat
    # Far right-side mirror & grip (3/4 depth offset higher at y=5..8)
    c.set(14, 5, st[5])
    c.set(14, 6, st[3])
    c.hline(14, 15, 7, kr[1])   # far black grip
    # Headlight green nacelle cowl + round glowing glass headlamp + amber front blinker (x=10..15, y=8..11)
    c.fill_rect(11, 8, 15, 10, md[4])
    c.hline(12, 14, 8, md[6])   # 3/4 top surface of headlight cowl
    c.vline(10, 9, 10, yl[5])   # round headlamp lens facing left
    c.set(10, 8, st[5])         # chrome headlight bezel
    c.set(12, 11, or_[4])       # amber front turn signal
    # Near left-side handlebar grip & round chrome mirror (offset lower at y=9..11 for 3/4 perspective!)
    c.hline(15, 16, 10, kr[0])  # near handlebar grip
    c.set(16, 7, cw[5])         # near mirror head
    c.vline(16, 8, 9, st[4])
    # Front wire utility basket mounted ahead of leg shield (x=7..10, y=11..15)
    c.stroke_rect(7, 11, 10, 15, st[3])
    c.hline(7, 10, 11, cw[4])
    c.set(8, 13, st[5])

    # Single black vinyl delivery rider saddle seat — 4px 3/4 top surface! (x=20..27, y=12..15)
    c.fill_rect(20, 12, 27, 15, kr[2])
    c.hline(21, 26, 12, kr[4])  # 3/4 seat top highlight
    c.hline(21, 26, 13, kr[3])
    c.hline(20, 27, 15, kr[0])

    # 5. Rear Chrome Demae-ki Spring Suspension Cradle & Aluminum Okamochi Box (x=29..43, y=3..18)
    # Heavy rear steel carrier platform (x=28..42, y=16..17)
    c.hline(28, 42, 16, st[4])
    c.hline(28, 42, 17, st[1])
    # Tall tubular chrome Demae-ki suspension frame & overhead coil spring!
    c.vline(30, 5, 15, st[2])   # front upright post of carrier frame
    c.vline(43, 4, 16, st[3])   # rear upright post of Demae-ki
    c.vline(42, 4, 16, cw[5])   # chrome highlight on rear post
    # Overhead cantilever arm + central coil spring (x=34..43, y=3..6)
    c.hline(34, 42, 3, cw[5])
    c.hline(34, 42, 4, st[2])
    # Hanging central steel spring above okamochi lid (x=36..37, y=4..6)
    c.set(36, 5, st[5])
    c.set(37, 5, st[1])
    c.set(36, 6, st[2])
    c.set(37, 6, cw[5])

    # Brushed-Aluminum Okamochi Noodle Delivery Box suspended in cradle (x=31..41, y=7..16)
    # 4px 3/4 top lid plane (y=7..10) + front/side aluminum body (y=11..15)
    _draw_top_plane(
        c, 31, 7, 41, 11,
        out=st[1], dk=st[3], md=st[4], lt=st[5], hi=cw[5], eave=st[2],
        sheen=True,
    )
    # Wooden/metal top handle bar under spring hook
    c.hline(34, 38, 6, cd[4])
    # Brushed aluminum box front/side body with horizontal shelf ribs & red ramen emblem
    for by in range(11, 16):
        for bx in range(31, 42):
            if bx in (31, 41) or by == 15:
                c.set(bx, by, st[1])
            elif by == 13:
                c.set(bx, by, st[3])  # horizontal shelf rib
            else:
                c.set(bx, by, cw[4] if (bx + by) % 4 == 0 else st[5])
    # Red shop crest sticker on aluminum okamochi side
    c.fill_rect(34, 11, 37, 12, rd[3])
    c.set(35, 11, wh[6])

    c.save("jp-j13-delivery-cub-box")


# ==============================================================================
# 4. jp-j13-okamochi-stack (32x32, 2x2, Class B)
# Silver brushed-aluminum Japanese noodle delivery box okamochi resting beside
# neatly stacked empty ceramic ramen bowls wrapped for pickup.
# ==============================================================================
def gen_okamochi_stack() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    cd = P["cedar"]
    wd = P["wood"]
    rd = P["red"]
    bl = P["blue"]
    gl = P["glass"]
    cr = P["cream"]
    pv = P["pavement"]

    # 1. Ground contact shadows under okamochi box and bowl pickup bundle
    c.shadow_rect(2, 24, 17, 29, pv[0], pv[1])
    c.shadow_oval(23.5, 26.5, 6.8, 2.6, pv[0], pv[1])

    # 2. Left: Brushed-Aluminum Okamochi Noodle Delivery Box (x=3..16, y=3..27)
    # Arched aluminum & cedar top carry handle (x=6..13, y=3..6)
    c.vline(6, 4, 6, st[2])
    c.vline(13, 4, 6, st[1])
    c.hline(7, 12, 3, cd[5])
    c.hline(7, 12, 4, wd[3])

    # 5px 3/4 Orthographic Brushed Aluminum Top Plane (x=3..16, y=6..11)
    _draw_top_plane(
        c, 3, 6, 16, 11,
        out=st[0], dk=st[3], md=st[4], lt=st[5], hi=cw[5], eave=st[1],
        sheen=True,
    )
    # Corner aluminum rivets on top cap
    c.set(4, 7, cw[5])
    c.set(15, 7, st[3])

    # Vertical Front Body with Recessed Sliding Aluminum Shutter Door (x=3..16, y=12..27)
    for y in range(12, 28):
        for x in range(3, 17):
            if x in (3, 16) or y == 27:
                c.set(x, y, st[0])
            elif x == 4:
                c.set(x, y, cw[5])  # left L-angle trim highlight
            elif x == 15:
                c.set(x, y, st[2])  # right L-angle trim shadow
            else:
                # Recessed sliding front panel (x=5..14) with 3 shelf grooves & brushed diagonal sheen
                if y in (17, 22):
                    col = st[2]
                elif y in (18, 23):
                    col = cw[4]
                else:
                    diag = (x + y * 2) % 9
                    col = cw[5] if diag in (1, 2) else (st[5] if x < 12 else st[4])
                c.set(x, y, col)

    # Top pull-knob latch on sliding shutter (x=9..10, y=12..13)
    c.fill_rect(9, 12, 10, 13, st[1])
    c.set(9, 12, cw[5])
    # Classic crimson shop name decal on shutter (x=6..13, y=14..16)
    c.fill_rect(6, 14, 13, 16, rd[2])
    c.hline(7, 12, 15, wh[6])
    c.set(8, 14, wh[5])
    c.set(11, 16, wh[5])
    # Corner rivets along aluminum angle frame
    for ry in (13, 19, 25):
        c.set(4, ry, st[3])
        c.set(15, ry, st[1])

    # 3. Right: Neatly Stacked Empty Ceramic Ramen Bowls Wrapped for Pickup (x=17..30, y=13..28)
    # Dark lacquered / cedar round return tray underneath the bowl stack (x=17..30, y=24..28)
    c.fill_ellipse(23.5, 26.2, 6.2, 2.0, wd[0])
    c.fill_ellipse(23.5, 25.8, 5.5, 1.5, cd[3])
    c.hline(19, 28, 27, cd[5])

    # 3 Nested Flared Ceramic Ramen Donburi Bowls (bottom y=22..25, middle y=19..22, top y=14..19)
    # Bottom bowl: flared rim at y=23 (x=19..28), tapered porcelain waist at y=24..25 (x=20..27)
    c.hline(20, 27, 25, wh[3])
    c.hline(19, 28, 24, wh[5])
    c.set(20, 24, wh[6])
    c.set(28, 24, wh[2])
    c.hline(19, 28, 23, rd[3])  # red rim band of bottom bowl
    c.set(19, 23, wh[5])
    c.set(28, 23, rd[1])

    # Middle nested bowl: flared rim at y=20 (x=19..28), tapered porcelain body at y=21..22 (x=20..27)
    c.hline(20, 27, 22, wh[3])
    c.hline(19, 28, 21, wh[5])
    c.set(20, 21, wh[6])
    c.set(28, 21, wh[2])
    c.hline(19, 28, 20, rd[3])  # red rim band of middle bowl
    c.set(19, 20, wh[5])
    c.set(28, 20, rd[1])

    # Top nested bowl: tapered white porcelain belly (y=18..19) + 5px deep 3/4 elliptical bowl mouth (y=14..18)!
    c.hline(20, 27, 19, wh[3])
    c.hline(19, 28, 18, wh[5])
    c.set(20, 18, wh[6])
    c.set(28, 18, wh[2])
    # 5px 3/4 elliptical empty ceramic ramen bowl opening (x=18..29, y=14..18)
    c.fill_ellipse(23.5, 16.0, 5.2, 2.2, wh[6])     # crisp white porcelain lip
    c.fill_ellipse(23.5, 16.0, 4.3, 1.6, rd[3])     # classic crimson inner rim pattern
    c.fill_ellipse(23.5, 16.3, 3.3, 1.1, wh[4])     # clean empty white ceramic interior
    c.hline(22, 25, 17, wh[2])                      # inner well depth shadow

    # Translucent clear/cool-blue vinyl pickup wrap sling & neat top knot ears (without hiding bowl curves!)
    c.vline(18, 17, 24, gl[5])   # left sling edge hugging outer bowl stack
    c.vline(29, 17, 24, gl[4])   # right sling edge hugging outer bowl stack
    c.set(23, 15, cw[5])         # thin tied cross-knot resting over rim
    c.set(24, 15, wh[6])
    c.set(22, 13, cw[5])         # left tied wrap ear
    c.set(23, 14, bl[5])         # center knot pinch
    c.set(25, 13, wh[6])         # right tied wrap ear

    # Returned wooden chopsticks resting neatly across top of bowl rim (x=19..28, y=15)
    c.hline(20, 27, 15, cr[5])

    c.save("jp-j13-okamochi-stack")


# ==============================================================================
# 5. jp-j13-chalkboard-lunch (32x48, 2x3, Class A)
# Wooden A-frame Japanese cafe/bistro sidewalk chalkboard signboard decorated
# with colorful chalk illustrations of lunch specials and prices.
# ==============================================================================
def gen_chalkboard_lunch() -> None:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    md = P["midori"]
    kr = P["kuro"]
    st = P["steel"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    bl = P["blue"]
    pv = P["pavement"]

    # 1. Ground contact shadow spanning both front and rear A-frame feet (3/4 depth!)
    c.shadow_rect(4, 39, 28, 45, pv[0], pv[1])

    # 2. Rear A-Frame Support Legs & Folding Steel Stay Bars (offset 4px higher/deeper in 3/4 view!)
    # Rear crossbar & two darker wooden rear legs (x=7..9 and x=22..24, y=35..41)
    c.hline(8, 23, 37, dw[3])
    for rlx in (7, 22):
        c.vline(rlx, 35, 41, dw[0])
        c.vline(rlx + 1, 35, 41, wd[2])
        c.vline(rlx + 2, 35, 41, dw[2])
    # Metal folding spreader hinge bars linking front & rear legs
    c.hline(6, 8, 39, st[3])
    c.hline(23, 25, 39, st[3])

    # 3. Main Wooden A-Frame Top Hinge Bar (Class A 5px 3/4 Top Plane: x=4..27, y=5..9)
    _draw_top_plane(
        c, 4, 5, 27, 9,
        out=wd[0], dk=cd[3], md=cd[4], lt=cd[5], hi=cd[6], eave=wd[1],
        grain=True,
    )
    # Brass top hinges at x=8..9 and x=22..23
    for hx in (8, 22):
        c.hline(hx, hx + 1, 6, yl[4])
        c.hline(hx, hx + 1, 8, yl[3])

    # Pinned white header card ("LUNCH" / daily special tag clipped on top-left corner x=6..13, y=3..6)
    c.fill_rect(6, 3, 13, 6, cr[6])
    c.stroke_rect(6, 3, 13, 6, wd[1])
    c.hline(8, 11, 4, rd[3])  # red stamp header line
    c.set(9, 2, rd[2])        # red bulldog clip

    # 4. Honey-Cedar Chalkboard Frame & Dark Slate-Green Chalkboard Surface (x=4..27, y=9..37)
    for y in range(9, 37):
        for x in range(4, 28):
            if x in (4, 27):
                c.set(x, y, wd[0])
            elif x == 5:
                c.set(x, y, cd[5])
            elif x == 26:
                c.set(x, y, cd[2])
            elif y == 36:
                c.set(x, y, wd[2])
            else:
                # Matte dark green-slate chalkboard interior (x=6..25, y=9..35)
                col = md[0] if (x + y * 2) % 7 != 0 else md[1]
                if x == 6 or y == 9:
                    col = kr[0]  # recessed inner frame shadow
                c.set(x, y, col)

    # 5. Colorful Hand-Drawn Chalk Illustrations & Lunch Menu Prices on Slate (x=7..24, y=10..34)
    # Top decorative yellow & pink chalk banner ribbon ("本日ランチ" / LUNCH)
    c.hline(8, 23, 11, yl[4])
    c.set(7, 12, pk[4])
    c.set(24, 12, pk[4])
    for tx in (9, 11, 14, 16, 19, 21):
        c.vline(tx, 12, 13, wh[6])
    c.hline(8, 23, 14, gr[4])  # dotted/wavy chalk underline
    for gx in range(9, 23, 2):
        c.set(gx, 14, md[1])

    # Special #1 (y=16..23): Chalk illustration of steaming Ramen/Donburi bowl (left) + ¥850 price (right)
    # Steaming ramen bowl illustration (x=8..14, y=17..22)
    c.set(10, 16, wh[5])  # chalk steam curl
    c.set(12, 16, wh[5])
    c.hline(9, 13, 18, yl[4])     # noodles & egg topping
    c.set(11, 18, rd[4])          # naruto / chashu dot
    c.set(13, 18, gr[5])          # green onion dot
    c.hline(8, 14, 19, wh[6])     # white bowl rim
    c.fill_rect(9, 20, 13, 21, rd[3])  # red ramen bowl body
    c.hline(10, 12, 22, wh[5])    # bowl foot
    # Chalk dish label & yellow price "850" (x=16..24, y=17..22)
    c.hline(16, 23, 17, wh[6])
    c.hline(16, 21, 19, cr[5])
    # Yellow chalk price tags
    c.set(16, 21, yl[5])
    c.hline(18, 19, 21, yl[5])
    c.hline(18, 19, 22, yl[4])
    c.hline(21, 22, 21, yl[5])
    c.hline(21, 22, 22, yl[4])
    c.set(24, 21, yl[5])

    # Dashed chalk separator line (y=24)
    for dx in range(8, 24, 2):
        c.set(dx, 24, bl[5])

    # Special #2 (y=26..33): Fluffy Omurice / Curry plate + Iced Coffee/Beer cup + price
    # Golden omurice oval with red ketchup drizzle on white plate (x=8..14, y=27..31)
    c.hline(8, 14, 30, wh[6])
    c.hline(9, 13, 31, wh[4])
    c.fill_rect(9, 28, 13, 29, yl[4])
    c.hline(10, 12, 27, yl[5])
    c.set(10, 28, rd[3])          # red ketchup squiggle
    c.set(11, 29, rd[4])
    c.set(12, 28, rd[3])
    # Tiny chalk drink glass & price on right (x=16..24, y=26..32)
    c.vline(16, 27, 30, bl[5])
    c.vline(17, 27, 30, wh[6])
    c.set(17, 26, pk[4])          # straw
    c.hline(19, 23, 27, wh[6])
    c.hline(19, 24, 30, or_[5])   # chalk price
    c.hline(20, 23, 31, yl[5])

    # Bottom chalk accents (pink heart & yellow star at y=33..34)
    c.set(9, 33, pk[4])
    c.set(10, 33, pk[5])
    c.hline(13, 20, 33, gr[5])
    c.set(23, 33, yl[5])

    # 6. Protruding Lower Chalk Ledge Tray (Class A 3px 3/4 Ledge: x=4..27, y=35..38)
    c.hline(4, 27, 35, cd[6])
    c.hline(4, 27, 36, cd[4])
    c.hline(4, 27, 37, wd[1])
    c.set(4, 35, wd[0])
    c.set(27, 35, wd[0])
    # Colored chalk sticks & tiny eraser sitting on ledge!
    c.hline(8, 9, 34, wh[6])
    c.set(11, 34, pk[4])
    c.set(12, 34, yl[5])
    c.fill_rect(21, 34, 23, 35, bl[3])  # mini chalkboard eraser

    # 7. Front Wooden A-Frame Legs extending down to y=44 (x=4..7 and x=24..27)
    for flx in (4, 24):
        c.vline(flx, 38, 44, wd[0])
        c.vline(flx + 1, 38, 44, cd[5])
        c.vline(flx + 2, 38, 44, cd[3])
        c.vline(flx + 3, 38, 44, wd[0])
        c.hline(flx, flx + 3, 44, wd[0])

    c.save("jp-j13-chalkboard-lunch")


# ==============================================================================
# 6. jp-j13-restaurant-flag-n (32x48, 2x3, Class A)
# Pair of crisp vertical Japanese restaurant street nobori banner flags:
# one crimson ('営業中/ラーメン'), one amber-white ('生ビール') standing on
# weighted plastic water bases.
# ==============================================================================
def gen_restaurant_flag_n() -> None:
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    tl = P["tile"]
    bl = P["blue"]
    rd = P["red"]
    ak = P["aka"]
    or_ = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadows under the two staggered weighted plastic water bases
    c.shadow_rect(2, 42, 15, 46, pv[0], pv[1])
    c.shadow_rect(17, 40, 30, 44, pv[0], pv[1])

    # 2. Two Weighted Molded Plastic Water-Tank Bases (Class A 3/4 rectangular molded blocks!)
    # Left base (forward: x=2..13, y=37..44) & Right base (2px deeper: x=18..29, y=35..42)
    bases = (
        (2, 13, 37, 44, 4),    # (x1, x2, y1, y2, pole_x)
        (18, 29, 35, 42, 27),
    )
    for bx1, bx2, by1, by2, pole_x in bases:
        # 5px 3/4 molded plastic top plane (by1..by1+4)
        _draw_top_plane(
            c, bx1, by1, bx2, by1 + 4,
            out=tl[1], dk=cw[2], md=cw[3], lt=cw[4], hi=cw[5], eave=tl[2],
        )
        # Front vertical tank wall with molded rib indentation (by1+5..by2)
        for y in range(by1 + 5, by2 + 1):
            for x in range(bx1, bx2 + 1):
                if x in (bx1, bx2) or y == by2:
                    c.set(x, y, tl[1])
                elif y == by1 + 5:
                    c.set(x, y, cw[3])
                else:
                    c.set(x, y, cw[2] if x > (bx1 + bx2) // 2 else cw[3])
        # Blue screw-on water fill cap on top surface + central collar clamp sleeve
        cap_x = bx2 - 3 if pole_x < (bx1 + bx2) // 2 else bx1 + 2
        c.fill_rect(cap_x, by1 + 1, cap_x + 1, by1 + 2, bl[3])
        c.set(cap_x, by1 + 1, bl[5])
        # Center/pole screw collar cylinder
        c.fill_rect(pole_x - 1, by1 - 1, pole_x + 1, by1 + 2, st[2])
        c.set(pole_x, by1 - 1, cw[5])

    # 3. Coated White Steel Nobori Poles & Top Horizontal Cantilever Arms (yoko-bou)
    # Left pole at x=4 (y=5..38), cantilever arm extending right x=4..14 at y=5
    c.vline(4, 5, 38, cw[5])
    c.vline(3, 5, 38, st[2])
    c.hline(4, 14, 5, cw[5])
    c.set(3, 4, wh[6])   # top round finial ball
    c.set(14, 5, wh[6])  # arm tip cap

    # Right pole at x=27 (y=3..36), cantilever arm extending left x=17..27 at y=3
    c.vline(27, 3, 36, cw[5])
    c.vline(28, 3, 36, st[2])
    c.hline(17, 27, 3, cw[5])
    c.set(27, 2, wh[6])  # top round finial ball
    c.set(17, 3, wh[6])  # arm tip cap

    # 4. Left Nobori Banner: Crimson 'ラーメン / 営業中' Flag (x=6..14, y=7..34)
    # White chigiri fabric loops attaching banner to top arm & side pole
    for tx in (7, 10, 13):
        c.set(tx, 6, wh[6])
    for ty in (9, 15, 21, 27, 32):
        c.set(5, ty, wh[6])

    for y in range(7, 35):
        # Gentle cloth wave at bottom right
        flutter = 1 if (y >= 32 and y % 2 == 0) else 0
        for x in range(6, 15):
            if y == 34 and x >= 12:
                continue  # slight diagonal bottom flutter
            xx = x + (1 if (y >= 30 and x == 14 and flutter) else 0)
            if xx > 15:
                continue
            # Vertical fabric ripple shading
            if x in (6, 11):
                col = rd[3]
            elif x in (7, 8):
                col = rd[4] if y < 14 else rd[3]
            elif x == 14:
                col = rd[1]
            else:
                col = rd[2]
            c.set(x, y, col)

    # Top golden crest bar & bold crisp white vertical calligraphy on crimson banner
    c.hline(7, 13, 8, yl[4])
    c.hline(8, 12, 9, yl[5])
    # Character 1: '営' / 'ラ' (y=11..15)
    c.hline(8, 12, 11, wh[6])
    c.hline(8, 12, 13, wh[6])
    c.vline(11, 13, 15, wh[6])
    c.set(10, 15, wh[5])
    # Vertical 'ー' dash (y=17..19)
    c.vline(10, 17, 19, wh[6])
    # Character 2: 'メ' (y=21..24)
    c.line(12, 21, 8, 24, wh[6])
    c.line(9, 22, 12, 24, wh[5])
    # Character 3: 'ン' (y=26..29)
    c.hline(8, 9, 26, wh[6])
    c.line(8, 29, 12, 27, wh[6])
    # Bottom white border stripe
    c.hline(7, 12, 32, yl[4])

    # 5. Right Nobori Banner: Frothy White & Golden-Amber '生ビール' Draft Beer Flag (x=17..25, y=5..32)
    # White chigiri fabric loops attaching banner to top arm (y=4) & right pole (x=26)
    for tx in (18, 21, 24):
        c.set(tx, 4, wh[6])
    for ty in (7, 13, 19, 25, 30):
        c.set(26, ty, wh[6])

    for y in range(5, 33):
        if y == 32:
            xs = range(18, 26)
        else:
            xs = range(17, 26)
        for x in xs:
            # Top creamy beer-foam header (y=5..10) scalloped into golden draft-beer amber body (y=11..32)!
            foam_line = 10 + (1 if x in (18, 19, 22, 23) else 0)
            if y <= foam_line:
                col = wh[6] if x < 23 else cr[5]
                if y == foam_line:
                    col = cr[6]
            else:
                if x in (17, 22):
                    col = yl[4]
                elif x in (18, 19):
                    col = yl[5] if y < 20 else yl[4]
                elif x == 25:
                    col = or_[3]
                else:
                    col = or_[4] if y > 24 else yl[3]
            c.set(x, y, col)

    # Bold crimson/dark calligraphy on amber-white '生ビール' banner
    # Top red circle seal '生' in the white foam area (x=19..23, y=6..9)
    c.fill_rect(19, 6, 23, 9, rd[2])
    c.hline(20, 22, 7, wh[6])
    c.vline(21, 6, 9, wh[6])
    c.hline(20, 22, 9, wh[5])
    # Bold dark vertical 'ビ ー ル' lettering on amber field (y=13..26)
    # 'ビ' (y=13..16)
    c.vline(19, 13, 16, kr[0])
    c.hline(19, 22, 14, kr[0])
    c.hline(19, 22, 16, kr[0])
    c.set(23, 13, rd[1])
    # 'ー' (y=18..20)
    c.vline(21, 18, 20, kr[0])
    # 'ル' (y=22..25)
    c.vline(19, 22, 25, kr[0])
    c.vline(21, 22, 25, kr[0])
    c.hline(21, 23, 24, kr[0])
    # Mini white-and-gold beer mug icon at bottom of banner (x=19..23, y=27..30)
    c.fill_rect(19, 28, 22, 30, wh[6])
    c.fill_rect(20, 29, 21, 30, yl[5])
    c.vline(23, 28, 29, wh[6])  # mug handle

    c.save("jp-j13-restaurant-flag-n")


# ==============================================================================
# 7. jp-j13-umbrella-stand-r (32x32, 2x2, Class B)
# Compact stainless-steel Japanese diner entrance umbrella rack holding
# four clear vinyl umbrellas and one red folded umbrella.
# ==============================================================================
def gen_umbrella_stand_r() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    kr = P["kuro"]
    rd = P["red"]
    ak = P["aka"]
    wd = P["wood"]
    cd = P["cedar"]
    pv = P["pavement"]

    # 1. Ground contact shadow under rectangular stainless umbrella stand
    c.shadow_rect(4, 25, 28, 30, pv[0], pv[1])

    # 2. Rear Rim of Stainless Umbrella Rack & Interior Back Shadow (x=6..25, y=13..26)
    c.fill_rect(6, 13, 25, 26, st[1])
    c.hline(5, 26, 12, st[3])  # rear top stainless bar
    c.set(5, 12, st[0])
    c.set(26, 12, st[0])
    # Left & right side top bars of 3/4 open top grid (y=13..16)
    for ry in range(13, 17):
        c.set(5, ry, st[0])
        c.set(6, ry, cw[4])
        c.set(25, ry, st[3])
        c.set(26, ry, st[0])

    # 3. Five Umbrellas Standing Inside the Grid Slots (4 Clear Vinyl + 1 Vivid Red!)
    # Helper for clear vinyl Japanese konbini/diner umbrella (white curved J-handle + icy glass canopy)
    vinyl_umbrellas = (
        (8, 5, -1),    # slot 1: left-front clear vinyl
        (12, 3, 1),    # slot 2: back-left clear vinyl (taller)
        (16, 6, -1),   # slot 3: center clear vinyl
        (23, 4, 1),    # slot 5: right clear vinyl
    )
    for ux, top_y, hook_dir in vinyl_umbrellas:
        # Curved white plastic J-hook handle (top_y .. top_y+4)
        hx = ux + hook_dir
        c.hline(min(ux, hx), max(ux, hx), top_y, wh[6])
        c.set(hx + hook_dir, top_y + 1, cw[4])
        c.set(hx + hook_dir, top_y + 2, cw[3])
        c.vline(ux, top_y + 1, top_y + 4, wh[5])
        # Folded clear translucent-look vinyl canopy (top_y+5 .. 25)
        for uy in range(top_y + 5, 26):
            c.set(ux - 1, uy, cw[5] if uy % 3 != 0 else gl[6])
            c.set(ux, uy, gl[5] if uy % 2 == 0 else cw[4])
            c.set(ux + 1, uy, gl[3])
        # Crisp white snap-strap band around middle of folded vinyl umbrella
        c.hline(ux - 1, ux + 1, top_y + 10, wh[6])

    # 5th Umbrella: Bright Crimson Folded Umbrella with Curved Dark-Wood J-Handle (x=19..21, y=4..25)
    # Curved polished wood J-handle (y=4..8)
    c.hline(19, 20, 4, cd[5])
    c.set(18, 5, cd[4])
    c.set(18, 6, wd[3])
    c.vline(20, 5, 8, wd[3])
    c.set(20, 8, st[5])  # silver ferrule ring
    # Vivid crimson folded fabric canopy (x=19..21, y=9..25)
    for uy in range(9, 26):
        c.set(19, uy, rd[4] if uy < 17 else rd[3])
        c.set(20, uy, rd[2])
        c.set(21, uy, rd[1])
    # Gold/red snap tie band at y=14
    c.hline(19, 21, 14, ak[6])

    # 4. Foreground 3/4 Stainless Top Grid Dividers & Front Stainless Rail (y=14..17)
    # Internal horizontal grid bar (y=14) & vertical slot dividers reaching front rail
    c.hline(7, 24, 14, st[3])
    for dx in (10, 14, 18, 22):
        c.vline(dx, 13, 16, st[4])
    # Bright front top stainless frame rail at y=17 (completing 6px deep 3/4 top opening y=12..17!)
    c.hline(5, 26, 16, cw[5])
    c.set(5, 16, st[0])
    c.set(26, 16, st[0])
    c.hline(5, 26, 17, st[2])
    c.set(5, 17, st[0])
    c.set(26, 17, st[0])

    # 5. Front Perforated Stainless Frame Apron & Removable Bottom Drip Pan (y=18..28)
    # Left, center, and right vertical stainless corner legs + mid horizontal retaining band
    for lx in (5, 26):
        c.vline(lx, 18, 28, st[0])
    c.vline(6, 18, 26, cw[5])
    c.vline(15, 18, 25, st[4])
    c.vline(16, 18, 25, st[2])
    c.vline(25, 18, 26, st[3])

    # Brushed stainless mid-band plate across front (x=6..25, y=20..22) with small umbrella icon plaque
    c.fill_rect(6, 20, 25, 22, st[4])
    c.hline(6, 25, 20, cw[5])
    c.hline(6, 25, 22, st[1])
    c.fill_rect(14, 20, 17, 22, st[2])
    c.hline(15, 16, 21, cw[5])  # tiny metallic badge

    # Lower removable dark-steel drip pan tray catching rainwater (x=5..26, y=25..28)
    c.hline(6, 25, 25, st[5])
    c.fill_rect(6, 26, 25, 27, st[2])
    c.hline(5, 26, 28, kr[0])
    # Non-slip rubber corner feet (y=29)
    c.hline(6, 7, 29, kr[0])
    c.hline(24, 25, 29, kr[0])

    c.save("jp-j13-umbrella-stand-r")


# ==============================================================================
# 8. jp-j13-salt-mound-ent (32x32, 2x2, Class B)
# Traditional Japanese restaurant doorway purification white salt cone morijio
# on a tiny white saucer beside a neat welcome coir doormat.
# ==============================================================================
def gen_salt_mound_ent() -> None:
    c = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    tl = P["tile"]
    st = P["steel"]
    kr = P["kuro"]
    sw = P["straw"]
    cd = P["cedar"]
    wd = P["wood"]
    sl = P["soil"]
    rd = P["red"]
    pv = P["pavement"]

    # 1. Ground contact shadows under thick coir doormat & morijio saucer
    c.shadow_rect(2, 24, 21, 28, pv[0], pv[1])
    c.shadow_oval(25.5, 25.5, 4.8, 2.2, pv[0], pv[1])

    # 2. Left: Neat Woven Natural Coir Welcome Doormat with 3/4 Molded Rubber Base (x=2..20, y=10..27)
    # Dark molded rubber outer border + 2px physical front thickness (y=25..27) so it reads 3/4, never flat!
    c.fill_rect(2, 10, 20, 25, kr[1])
    c.stroke_rect(2, 10, 20, 25, kr[0])
    # Front 3/4 rubber bevel & vertical front edge (y=25..27)
    c.hline(3, 19, 25, kr[3])
    c.hline(2, 20, 26, kr[1])
    c.hline(2, 20, 27, kr[0])

    # Woven golden-tan coconut coir bristle top pad (x=3..19, y=11..24)
    for y in range(11, 25):
        for x in range(3, 20):
            if y == 11 or x == 3:
                col = sw[4]  # top-left lit coir edge
            elif y == 24:
                col = cd[5]  # crisp 1px front coir bristle edge bevel!
            elif x == 19:
                col = sl[2]
            else:
                # Subtle woven coir tweed texture
                weave = (x * 3 + y * 5) % 7
                if weave in (0, 1):
                    col = sw[3]
                elif weave in (2, 3):
                    col = cd[4]
                else:
                    col = cd[3]
            c.set(x, y, col)

    # Neat dark-brown & crimson inner woven border + Japanese restaurant crest / welcome motif (x=5..17, y=13..22)
    c.stroke_rect(5, 13, 17, 22, wd[1])
    # Crisp dark woven geometric / kanji-inspired welcome centerpiece (x=8..14, y=16..19)
    c.hline(8, 14, 16, wd[0])
    c.hline(8, 14, 19, wd[0])
    c.vline(9, 16, 19, wd[0])
    c.vline(11, 16, 19, rd[2])
    c.vline(13, 16, 19, wd[0])
    # Corner accent squares
    for cx_m, cy_m in ((6, 14), (16, 14), (6, 21), (16, 21)):
        c.set(cx_m, cy_m, rd[2])

    # 3. Right: Traditional Doorway Purification White Salt Cone (Morijio, 盛り塩) on Tiny White Saucer (x=21..30, y=13..26)
    # Small glazed white porcelain saucer dish with delicate cobalt-blue rim (cx=25.5, cy=23.5)
    # Ceramic foot ring & front thickness (y=24..26)
    c.fill_ellipse(25.5, 24.5, 4.2, 1.8, cw[1])
    c.hline(23, 28, 26, tl[2])
    # Elliptical glazed white dish top surface (y=21..25)
    c.fill_ellipse(25.5, 23.2, 4.5, 2.1, wh[5])
    c.fill_ellipse(25.5, 23.2, 3.8, 1.5, wh[3])
    # Delicate cobalt-blue porcelain rim ticks around saucer edge
    for bx, by in ((21, 23), (23, 21), (28, 21), (30, 23), (24, 25), (27, 25)):
        c.set(bx, by, bl[3])
    c.hline(23, 28, 24, wh[6])  # front porcelain rim specular highlight

    # Crisp 3D Octagonal/Conical White Purification Salt Mound (盛り塩) rising from saucer center (x=22..29, y=13..23)!
    # Left facet sunlit pure-white (wh[6]), center ridge crisp bright-white (wh[6]/wh[5]),
    # right facet cool-shaded crystalline salt (cw[4] -> cw[2]) so the 3D cone pops unmistakably!
    cone_rows = (
        (13, 25, 26),  # sharp top apex
        (14, 25, 26),
        (15, 24, 27),
        (16, 24, 27),
        (17, 23, 28),
        (18, 23, 28),
        (19, 23, 28),
        (20, 22, 29),
        (21, 22, 29),
        (22, 22, 29),
        (23, 23, 28),  # curved base resting in saucer well
    )
    for cy_s, sx1, sx2 in cone_rows:
        mid = 25
        for sx in range(sx1, sx2 + 1):
            if sx <= mid:
                # Sunlit left slope + subtle crystalline sparkle
                col = wh[6] if (sx + cy_s) % 4 != 0 else wh[5]
            elif sx == mid + 1:
                # Central facet ridge transition
                col = wh[5] if cy_s < 19 else wh[4]
            elif sx == sx2:
                # Crisp right contour edge of white salt cone
                col = cw[2]
            else:
                # Shaded right facet
                col = cw[4] if (sx + cy_s) % 3 == 0 else cw[3]
            c.set(sx, cy_s, col)

    # Loose tiny salt grains around base of cone inside saucer
    c.set(22, 23, wh[6])
    c.set(28, 23, cw[4])

    c.save("jp-j13-salt-mound-ent")


# ==============================================================================
# 9. jp-j13-grease-trap-back (48x32, 3x2, Class B)
# Pair of chained grey-white Japanese commercial LP propane gas cylinders
# standing against a concrete service wall with copper pressure regulator.
# ==============================================================================
def gen_grease_trap_back() -> None:
    c = Canvas(48, 32)
    cn = P["concrete"]
    pv = P["pavement"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    ib = P["ibushi"]
    or_ = P["orange"]
    rt = P["rooftile"]
    yl = P["yellow"]
    rd = P["red"]
    md = P["midori"]

    # 1. Ground contact shadow under concrete utility wall & cylinder pad
    c.shadow_rect(3, 26, 45, 30, pv[0], pv[1])

    # 2. Concrete Service Wall Backdrop with 5px 3/4 Top Coping Ledge (x=3..44, y=2..26)
    _draw_top_plane(
        c, 3, 2, 44, 7,
        out=cn[0], dk=cn[3], md=cn[4], lt=cn[5], hi=cn[6], eave=cn[1],
    )
    # Concrete wall vertical face (y=8..25)
    for y in range(8, 26):
        for x in range(3, 45):
            if x in (3, 44):
                c.set(x, y, cn[0])
            elif y == 16:
                c.set(x, y, cn[2])  # horizontal formwork seam
            elif x == 29:
                c.set(x, y, cn[2])  # vertical expansion seam
            else:
                col = cn[4] if x < 31 else cn[3]
                if (x * 5 + y * 3) % 19 == 0:
                    col = cn[2]
                c.set(x, y, col)
    # Formwork tie-hole dots
    for tx, ty in ((6, 11), (26, 11), (32, 11), (41, 11), (6, 20), (41, 20)):
        c.set(tx, ty, cn[1])

    # Red-and-white "火気厳禁" (No Open Flame) safety sign plaque on right wall (x=34..42, y=8..11)
    c.fill_rect(34, 8, 42, 11, wh[6])
    c.stroke_rect(34, 8, 42, 11, rd[2])
    c.hline(35, 41, 9, rd[3])
    c.set(36, 10, rd[2])
    c.set(38, 10, rd[2])
    c.set(40, 10, rd[2])

    # Lower concrete cylinder pad plinth extending forward under LP tanks (x=4..30, y=25..29)
    _draw_top_plane(
        c, 4, 25, 30, 28,
        out=cn[0], dk=pv[3], md=cn[3], lt=cn[4], hi=cn[5], eave=cn[1],
    )
    c.hline(4, 30, 29, cn[0])
    c.hline(31, 44, 26, cn[0])

    # 3. Copper Twin-Cylinder Changeover Pressure Regulator & Wall Gas Meter (x=27..42, y=10..26)
    # Rigid galvanized gas supply pipe running along wall & down into kitchen feed
    c.vline(37, 11, 26, st[4])
    c.vline(38, 11, 26, st[2])
    c.hline(30, 37, 12, st[4])
    c.hline(30, 37, 13, st[2])

    # Copper / Orange Automatic Pressure Regulator Valve (x=27..32, y=10..14)
    c.fill_rect(28, 10, 31, 14, or_[3])
    c.stroke_rect(28, 10, 31, 14, or_[1])
    c.hline(29, 30, 11, or_[5])  # bright copper dome cap
    c.set(29, 12, wh[6])         # status indicator gauge window
    c.set(30, 12, rd[3])         # pressure needle dot
    c.set(29, 9, yl[4])          # brass top fitting

    # Die-cast pale grey-green Japanese commercial Gas Meter (ガスメーター) (x=33..42, y=14..22)
    _draw_top_plane(
        c, 33, 14, 42, 17,
        out=st[1], dk=md[5], md=cw[3], lt=cw[4], hi=cw[5], eave=st[2],
    )
    c.fill_rect(33, 17, 42, 22, cw[3])
    c.stroke_rect(33, 17, 42, 22, st[1])
    # Black digital consumption counter window + red safety shutoff button
    c.fill_rect(35, 18, 40, 19, kr[0])
    c.set(36, 18, wh[6])
    c.set(38, 18, wh[5])
    c.set(39, 18, rd[4])
    c.set(35, 20, rd[3])         # red reset button
    # Twin meter union pipes below gas meter
    c.vline(35, 22, 26, st[3])
    c.vline(40, 22, 26, st[4])

    # Black high-pressure rubber pigtail hoses curving from both tank valves to copper regulator!
    c.line(12, 9, 27, 11, kr[1])
    c.line(22, 9, 28, 12, kr[0])

    # 4. Pair of Chained 50kg Grey-White Commercial LP Propane Cylinders (x=6..15 and x=17..26, y=7..27)
    for tx in (6, 17):
        cx_t = tx + 4.5
        # Slotted circular steel valve-guard collar ring on top (x=tx+2..tx+7, y=7..10)
        c.fill_rect(tx + 2, 7, tx + 7, 10, st[2])
        c.hline(tx + 2, tx + 7, 7, cw[4])
        c.vline(tx + 2, 7, 10, st[4])
        c.vline(tx + 7, 7, 10, st[0])
        # Brass cylinder shutoff handwheel inside collar
        c.hline(tx + 4, tx + 5, 8, yl[4])
        c.set(tx + 4, 9, yl[3])
        c.set(tx + 5, 9, rd[3])

        # Elliptical 3/4 domed tank shoulder cap (5px deep ellipse: y=10..14!)
        c.fill_ellipse(cx_t, 12.2, 4.8, 2.4, st[0])
        c.fill_ellipse(cx_t, 12.2, 4.0, 1.9, cw[4])
        c.fill_ellipse(cx_t - 0.8, 11.8, 2.5, 1.1, cw[5])

        # Cylindrical grey-white painted steel tank body (y=13..25)
        for ty in range(13, 26):
            for px in range(tx, tx + 10):
                dx = px - tx
                if dx == 0:
                    col = st[1]
                elif dx == 1:
                    col = cw[3]
                elif dx in (2, 3):
                    col = cw[5]  # sunlit left-front highlight band
                elif dx in (4, 5):
                    col = cw[4]
                elif dx in (6, 7):
                    col = cw[2]
                elif dx == 8:
                    col = st[3]
                else:
                    col = st[0]
                # Welded center seam ring around waist of LP cylinder (y=19)
                if ty == 19 and 0 < dx < 9:
                    col = st[3] if dx < 6 else st[2]
                c.set(px, ty, col)

        # Red vertical "LPガス" stencil characters painted on front of each cylinder (y=15..22)
        c.vline(tx + 4, 15, 17, rd[2])
        c.set(tx + 5, 17, rd[2])
        c.stroke_rect(tx + 4, 20, tx + 5, 22, rd[3])

        # Bottom steel foot-ring skirt resting on concrete pad (y=26..27)
        c.hline(tx + 1, tx + 8, 26, st[2])
        c.hline(tx + 2, tx + 7, 27, st[0])
        c.set(tx + 3, 26, cw[3])

    # 5. Galvanized Steel Earthquake Restraint Chain Across Both Cylinders (x=5..28, y=17..19)
    c.set(5, 17, st[1])   # left wall anchor eye-bolt
    c.set(28, 17, st[1])  # right wall anchor eye-bolt
    for cx_c in range(6, 28):
        cy_c = 18 if 8 <= cx_c <= 25 else 17
        if cx_c in (15, 16):
            cy_c = 17  # center hook pin between cylinders
        col = cw[5] if cx_c % 2 == 0 else st[1]
        c.set(cx_c, cy_c, col)

    c.save("jp-j13-grease-trap-back")


# ==============================================================================
# 10. jp-j13-menu-ticket-wall (48x32, 3x2, Class A)
# Beloved local Japanese ramen/izakaya wood wall proudly displaying a grid
# of gold-edged white celebrity autograph shikishi boards.
# ==============================================================================
def gen_menu_ticket_wall() -> None:
    c = Canvas(48, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    cr = P["cream"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    sw = P["straw"]
    rd = P["red"]
    bl = P["blue"]
    pk = P["pink"]
    gr = P["green"]
    pv = P["pavement"]

    # 1. Ground contact shadow under wooden restaurant wall section
    c.shadow_rect(3, 27, 45, 30, pv[0], pv[1])

    # 2. Class A 6px 3/4 Aged Cedar Wall Crown / Top Beam (x=2..45, y=2..8)
    _draw_top_plane(
        c, 2, 2, 45, 8,
        out=wd[0], dk=cd[3], md=cd[4], lt=cd[5], hi=cd[6], eave=dw[0],
        grain=True,
    )

    # 3. Warm Weathered Cedar Plank Interior Wall & Timber Pillars (x=2..45, y=9..28)
    for y in range(9, 29):
        for x in range(2, 46):
            if x in (2, 45) or y == 28:
                c.set(x, y, dw[0])
            elif x in (3, 4):
                # Left timber post
                c.set(x, y, cd[4] if x == 3 else wd[3])
            elif x in (43, 44):
                # Right timber post
                c.set(x, y, cd[3] if x == 43 else wd[2])
            elif y >= 26:
                # Lower wainscot baseboard molding
                c.set(x, y, cd[3] if y == 26 else wd[2])
            else:
                # Vertical dark-warm cedar wall planks behind shikishi boards
                plank = (x - 5) % 4
                if plank == 0:
                    col = dw[2]
                elif plank == 1:
                    col = wd[3]
                elif plank == 2:
                    col = wd[2]
                else:
                    col = dw[3]
                c.set(x, y, col)

    # 4. 2x4 Grid of Gold-Edged White Celebrity Autograph Shikishi Boards (色紙, 8 boards!)
    # Columns: (6..13), (15..22), (24..31), (33..40) — each 8x8 square board!
    # Rows: Row 1 (y=9..16), Row 2 (y=18..25)
    cols_x = (6, 15, 24, 33)
    rows_y = (9, 18)

    for r_idx, sy in enumerate(rows_y):
        for c_idx, sx in enumerate(cols_x):
            idx = r_idx * 4 + c_idx
            # 1px gleaming metallic gold-foil border around each 8x8 shikishi board!
            for bx in range(sx, sx + 8):
                for by in range(sy, sy + 8):
                    is_border = bx in (sx, sx + 7) or by in (sy, sy + 7)
                    if is_border:
                        # Top/left bright gold foil, right/bottom rich antique gold
                        if by == sy or bx == sx:
                            gcol = yl[5] if (bx + by) % 3 != 0 else yl[4]
                        else:
                            gcol = yl[3] if (bx + by) % 2 == 0 else or_[3]
                        c.set(bx, by, gcol)
                    else:
                        # Crisp white/cream shikishi paper field (6x6 interior: sx+1..sx+6, sy+1..sy+6)
                        pcol = wh[6] if (bx + by) % 5 != 0 else cr[6]
                        if idx == 5:
                            pcol = cr[5]  # slightly aged vintage shikishi from a classic star!
                        c.set(bx, by, pcol)

            # Tiny brass push-pin at top center of gold border
            c.set(sx + 3, sy, sw[5])

            # Unique black brush-ink celebrity autograph flourish + vermilion hanko stamp on each board!
            ix = sx + 1
            iy = sy + 1
            if idx == 0:
                # Dynamic diagonal idol/actor signature loop + bottom-right red hanko
                c.line(ix + 1, iy + 1, ix + 4, iy + 3, kr[0])
                c.set(ix + 2, iy + 3, kr[1])
                c.set(ix + 1, iy + 4, kr[2])
                c.set(ix + 4, iy + 1, kr[1])
                c.set(ix + 4, iy + 4, rd[3])  # red hanko seal
            elif idx == 1:
                # Mangaka sketch + autograph! Tiny cute doodle face + ink flourish + clipped TV photo
                c.hline(ix + 1, ix + 2, iy + 1, kr[0])
                c.set(ix + 1, iy + 2, kr[1])
                c.set(ix + 3, iy + 2, kr[0])
                c.line(ix + 4, iy + 1, ix + 4, iy + 4, kr[0])
                c.set(ix + 1, iy + 4, rd[3])  # red hanko
                # Tiny clipped-on TV reporter snapshot photo at bottom-right corner!
                c.fill_rect(sx + 5, sy + 5, sx + 7, sy + 7, wh[6])
                c.set(sx + 6, sy + 6, bl[4])
                c.set(sx + 5, sy + 6, pk[4])
            elif idx == 2:
                # Bold calligraphy master brush strokes + hanko
                c.vline(ix + 4, iy + 1, iy + 4, kr[0])
                c.vline(ix + 2, iy + 1, iy + 3, kr[0])
                c.set(ix + 1, iy + 2, kr[1])
                c.set(ix + 1, iy + 4, kr[2])
                c.set(ix + 4, iy + 5, rd[3])
            elif idx == 3:
                # Baseball/sumo athlete bold star flourish
                c.line(ix + 1, iy + 3, ix + 4, iy + 1, kr[0])
                c.line(ix + 1, iy + 1, ix + 4, iy + 4, kr[1])
                c.set(ix + 2, iy + 4, kr[0])
                c.set(ix + 5, iy + 4, rd[3])
            elif idx == 4:
                # Comedian trio multi-signature squiggles + red heart/stamp
                c.hline(ix + 1, ix + 3, iy + 1, kr[0])
                c.hline(ix + 2, ix + 4, iy + 3, kr[1])
                c.set(ix + 1, iy + 4, kr[0])
                c.set(ix + 3, iy + 4, pk[3])
                c.set(ix + 5, iy + 5, rd[3])
            elif idx == 5:
                # Vintage classic actor vertical brush signature on warm aged cream board
                c.vline(ix + 3, iy + 1, iy + 4, kr[0])
                c.set(ix + 4, iy + 2, kr[1])
                c.vline(ix + 1, iy + 2, iy + 4, kr[1])
                c.set(ix + 1, iy + 5, rd[2])
            elif idx == 6:
                # Food-show host signature + cute ramen bowl doodle + corner snapshot photo!
                c.hline(ix + 1, ix + 3, iy + 2, kr[0])
                c.set(ix + 2, iy + 3, rd[3])
                c.vline(ix + 4, iy + 1, iy + 3, kr[0])
                c.fill_rect(sx + 5, sy + 5, sx + 7, sy + 7, wh[6])
                c.set(sx + 6, sy + 6, gr[4])
                c.set(sx + 6, sy + 5, or_[4])
            else:
                # Latest celebrity signature with date ticks & bright vermilion stamp
                c.line(ix + 1, iy + 2, ix + 4, iy + 1, kr[0])
                c.line(ix + 2, iy + 4, ix + 4, iy + 3, kr[0])
                c.set(ix + 1, iy + 1, kr[2])
                c.set(ix + 4, iy + 5, rd[3])

    c.save("jp-j13-menu-ticket-wall")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j13-hakata-ramen-yti", 4, 3, "A"),
    ("jp-j13-yokocho-arch-sign", 4, 3, "A"),
    ("jp-j13-delivery-cub-box", 3, 2, "B"),
    ("jp-j13-okamochi-stack", 2, 2, "B"),
    ("jp-j13-chalkboard-lunch", 2, 3, "A"),
    ("jp-j13-restaurant-flag-n", 2, 3, "A"),
    ("jp-j13-umbrella-stand-r", 2, 2, "B"),
    ("jp-j13-salt-mound-ent", 2, 2, "B"),
    ("jp-j13-grease-trap-back", 3, 2, "B"),
    ("jp-j13-menu-ticket-wall", 3, 2, "A"),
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
        "J13 Yokocho Alley, Hakata Ramen Yatai & Delivery - Batch j13_b09 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j13-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_hakata_ramen_yti()
    gen_yokocho_arch_sign()
    gen_delivery_cub_box()
    gen_okamochi_stack()
    gen_chalkboard_lunch()
    gen_restaurant_flag_n()
    gen_umbrella_stand_r()
    gen_salt_mound_ent()
    gen_grease_trap_back()
    gen_menu_ticket_wall()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
