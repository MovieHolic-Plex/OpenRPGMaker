#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J11 Japanese Shibuya, Shinjuku, Livehouse, Koban & Nightlife — Batch j11_b08
(시부야·신주쿠 거리 상점·음반·약국·교통 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned studio chair, coffee bar, street bench, bike rack & bus shelter!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow, strict vertical sides;
    flat walkable Class C subway ventilation grate decal)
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


# ==============================================================================
# 1. jp-j11-record-vinyl-bin (64x32, 4x2, Class B) — 시부야 레코드샵 LP 바이닐 진열통
# ==============================================================================
def gen_record_vinyl_bin() -> None:
    """
    Warm wooden Shibuya record-shop browser bins packed with colorful 12-inch
    vinyl LP album jackets and bold yellow genre dividers.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 61, 30, pv[0], pv[1])

    # --- 1. Outer Warm Cedar & Oak 3-Bay LP Browser Cabinet Shell (x=3..60, y=5..28) ---
    c.fill_rect(3, 5, 60, 28, dw[0])
    # Top rear cedar rail (y=5..6)
    c.hline(4, 59, 5, cd[5])
    c.hline(4, 59, 6, wd[3])

    # 3/4 Side & Interior Wooden Divider Walls (2px wide top ledges showing clear 3/4 depth!)
    for wx in (4, 21, 41, 58):
        c.fill_rect(wx, 6, wx + 1, 14, cd[5])
        c.vline(wx, 6, 14, cd[6])
        c.vline(wx + 1, 7, 14, wd[4])
        c.set(wx, 14, cr[5])

    # --- 2. Three Deep 3/4 Flip-Through LP Browser Troughs (x=6..20, 23..40, 43..57, y=3..14) ---
    # Each bay has stacked 12-inch LP top sleeve edges in back + bold protruding yellow genre dividers
    # + rich front-facing 12-inch LP jacket cover art with Japanese Obi strip!
    bays = [
        # (bx1, bx2, back_sleeves, dividers, front_art_kind)
        (
            6,
            20,
            [tl[4], pk[4], wh[5], bl[4], or_[4]],
            [(7, 12, rd[4]), (14, 19, nv[2])],
            "citypop",
        ),
        (
            23,
            40,
            [rd[4], cr[5], gn[4], nv[3], pk[3]],
            [(24, 30, rd[4]), (33, 39, bl[3])],
            "indie",
        ),
        (
            43,
            57,
            [nv[3], yl[4], tl[3], rd[3], wh[5]],
            [(44, 49, kr[0]), (51, 56, rd[4])],
            "jazz",
        ),
    ]

    for bx1, bx2, sleeves, divs, art_kind in bays:
        # Dark recessed trough interior shadow
        c.fill_rect(bx1, 6, bx2, 14, dw[1])

        # Back-to-front layered 12-inch LP sleeve top edges (y=6..9)
        for idx, scol in enumerate(sleeves):
            sy = 6 + (idx % 4)
            c.hline(bx1 + 1, bx2 - 1, sy, scol)
            if idx % 2 == 0:
                c.set(bx1 + 2 + idx * 2, sy, wh[6])

        # Protruding Bold Yellow Shibuya Record-Shop Genre Divider Tabs (jutting up to y=3..6!)
        for dx1, dx2, tag_ink in divs:
            tab_y = 3 if (dx1 % 2 == 1) else 4
            c.fill_rect(dx1, tab_y, dx2, 7, dw[0])
            c.fill_rect(dx1 + 1, tab_y + 1, dx2 - 1, 6, yl[5])
            c.hline(dx1 + 1, dx2 - 1, tab_y + 1, yl[4])
            # Genre text ticks ("CITY POP" / "ROCK" / "JAZZ") on yellow plastic divider
            for tx in range(dx1 + 2, dx2 - 1, 2):
                c.set(tx, tab_y + 2, tag_ink)

        # Front-most 12-inch LP Album Jacket leaning forward in 3/4 view (y=8..14)
        jx1, jx2 = bx1 + 1, bx2 - 1
        c.fill_rect(jx1, 8, jx2, 14, kr[0])
        if art_kind == "citypop":
            # Bay 1: Iconic Shibuya City-Pop Sunset Beach & Palm / Neon Wave LP + Yellow Obi Strip
            c.fill_rect(jx1 + 1, 9, jx2 - 1, 14, bl[4])
            c.hline(jx1 + 1, jx2 - 1, 9, bl[5])  # top sleeve bevel
            # Pink/orange sunset horizon & glowing sun disc
            c.hline(jx1 + 3, jx2 - 1, 11, pk[4])
            c.hline(jx1 + 3, jx2 - 1, 12, or_[4])
            c.fill_rect(jx1 + 7, 10, jx1 + 9, 11, yl[5])
            c.hline(jx1 + 3, jx2 - 1, 13, tl[4])
            # Japanese Obi strip on left side of LP sleeve
            c.fill_rect(jx1 + 1, 9, jx1 + 2, 14, yl[5])
            c.set(jx1 + 1, 10, rd[4])
            c.set(jx1 + 1, 12, kr[0])
        elif art_kind == "indie":
            # Bay 2: Crisp Cream & Crimson Graphic Rock LP + Emerald Obi Strip + Vinyl Peeking
            c.fill_rect(jx1 + 1, 9, jx2 - 1, 14, cr[6])
            c.hline(jx1 + 1, jx2 - 1, 9, wh[6])
            # Bold crimson & black diagonal geometric cover art
            c.fill_ellipse(jx1 + 8, 11.5, 3.2, 2.2, rd[4])
            c.set(jx1 + 8, 11, wh[6])
            c.hline(jx1 + 11, jx2 - 2, 10, kr[1])
            c.hline(jx1 + 11, jx2 - 2, 12, rd[3])
            # Green Japanese Obi strip on left
            c.fill_rect(jx1 + 1, 9, jx1 + 2, 14, gn[4])
            c.set(jx1 + 1, 11, wh[6])
        else:
            # Bay 3: Deep Midnight Blue & Gold Tokyo Jazz LP + Red Obi Strip
            c.fill_rect(jx1 + 1, 9, jx2 - 1, 14, nv[1])
            c.hline(jx1 + 1, jx2 - 1, 9, nv[3])
            # Golden brass horn / vinyl groove motif
            c.fill_rect(jx1 + 5, 10, jx1 + 8, 13, yl[4])
            c.set(jx1 + 6, 11, yl[5])
            c.set(jx1 + 9, 12, or_[4])
            c.hline(jx1 + 4, jx2 - 2, 13, tl[4])
            # Crimson Obi strip on left
            c.fill_rect(jx1 + 1, 9, jx1 + 2, 14, rd[4])
            c.set(jx1 + 1, 10, yl[5])

    # --- 3. Front Cedar Rail Bevel & Shibuya Record-Store Promo Badges (y=15..19) ---
    c.hline(4, 59, 15, cr[5])   # Crisp 1px 3/4 front wooden ledge highlight
    c.hline(4, 59, 16, cd[4])   # Warm cedar lip face
    c.hline(4, 59, 17, dw[1])   # Under-lip shadow crease

    # Wooden front apron band (y=18..19) with wood grain & Tower-style yellow-red promo stickers!
    for y in range(18, 20):
        for x in range(4, 60):
            c.set(x, y, cd[3] if ((x + y * 3) % 5 != 0) else wd[3])
    # Iconic yellow/red "NO VINYL NO LIFE" & "NEW" shelf stickers
    c.fill_rect(8, 17, 15, 19, yl[5])
    c.hline(9, 14, 18, rd[4])
    c.fill_rect(28, 17, 35, 19, rd[4])
    c.hline(29, 34, 18, yl[5])
    c.fill_rect(48, 17, 54, 19, yl[5])
    c.hline(49, 53, 18, nv[1])

    # --- 4. Lower Recessed Vinyl Storage Cubbies Packed with Vertical LP Spines (y=20..27) ---
    for wx in (4, 21, 41, 58):
        c.fill_rect(wx, 18, wx + 1, 27, wd[4])
        c.vline(wx, 18, 27, cd[4])

    cubbies = [(6, 20), (23, 40), (43, 57)]
    spine_palette = [
        cr[5], rd[4], nv[2], yl[5], tl[4], wh[6], or_[4], bl[4], pk[4], gn[4], cd[5], kr[2]
    ]
    for c_idx, (cx1, cx2) in enumerate(cubbies):
        c.fill_rect(cx1, 20, cx2, 26, dw[0])
        if c_idx == 1:
            # Center cubby holds two pull-out wooden DJ 7-inch/12-inch crates with hand-hole cutouts!
            for kx1, kx2 in ((24, 31), (32, 39)):
                c.fill_rect(kx1, 21, kx2, 26, fw[4])
                c.hline(kx1, kx2, 21, cd[6])
                c.hline(kx1 + 2, kx2 - 2, 23, dw[1])  # hand-grip cutout
                c.hline(kx1, kx2, 26, wd[2])
        else:
            # Left & right cubbies tightly packed with colorful vertical 12" LP record spines!
            for sx in range(cx1 + 1, cx2):
                sc = spine_palette[(sx * 3 + c_idx * 5) % len(spine_palette)]
                top_off = 21 if (sx % 4 != 0) else 22
                c.vline(sx, top_off, 26, sc)
                c.set(sx, top_off, wh[5] if sc != wh[6] else cr[4])
                if sx % 3 == 0:
                    c.set(sx, 24, rd[4] if sc != rd[4] else yl[5])

    # Solid dark wood kickplate base (y=27..28)
    c.hline(4, 59, 27, wd[2])
    c.hline(3, 60, 28, dw[0])

    c.save("jp-j11-record-vinyl-bin")


# ==============================================================================
# 2. jp-j11-drugstore-shelf-j (64x48, 4x3, Class A) — 일본 드럭스토어 황적 할인 매대
# ==============================================================================
def gen_drugstore_shelf_j() -> None:
    """
    Brightly lit Japanese city drugstore gondola shelf crammed with colorful
    medicine boxes, cosmetics and bold yellow-and-red discount price cards.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 61, 46, pv[0], pv[1])

    # --- 1. Class A Deep 3/4 Bright Yellow-and-Red Illuminated Drugstore Canopy (x=3..60, y=3..12) ---
    # 6px deep 3/4 flat top roof in signature Matsukiyo/Tokyo-Drugstore bright yellow!
    _draw_top_plane(c, 3, 3, 60, 9, kr[0], yl[3], yl[4], yl[5], wh[6], rd[2])

    # Bold Crimson-Red & Yellow Illuminated Fascia Header Band (x=3..60, y=9..12)
    c.fill_rect(3, 9, 60, 12, kr[0])
    c.fill_rect(4, 9, 59, 11, rd[4])
    c.hline(4, 59, 9, yl[5])  # glowing top cornice trim
    # Left Green/White Japanese Pharmacy Cross Emblem (+, x=5..9, y=9..11)
    c.fill_rect(5, 9, 9, 11, wh[6])
    c.hline(6, 8, 10, gn[4])
    c.vline(7, 9, 11, gn[4])
    # Bold Yellow "薬 / DRUG / SALE" Header Lettering Blocks across Red Fascia (x=12..45)
    for lx in (13, 15, 18, 20, 24, 26, 29, 32, 35, 38, 41):
        c.set(lx, 10, yl[5])
        c.set(lx + 1, 10, wh[6] if lx % 2 == 0 else yl[4])
    # Right Blue/White "TAX FREE" Tourist Badge (x=47..58, y=9..11)
    c.fill_rect(47, 9, 58, 11, bl[3])
    c.hline(48, 57, 10, wh[6])
    c.set(50, 10, rd[4])
    c.set(54, 10, rd[4])

    # --- 2. Brightly Lit White Gondola Interior & 3 Crammed Pharmacy Shelves (x=4..59, y=13..36) ---
    c.fill_rect(4, 13, 59, 36, kr[0])
    # Bright fluorescent-lit cool-white pegboard interior backing
    c.fill_rect(5, 13, 58, 35, cw[5])
    c.hline(5, 58, 13, wh[6])  # under-canopy bright LED tube wash!
    # Vertical steel bay dividers (3 bays: x=6..21, x=23..40, x=42..57)
    for ux in (5, 22, 41, 58):
        c.vline(ux, 13, 35, sl[2])

    # Shelf Rails at y=19, y=27, y=35 with bright yellow price-channel strips!
    for sy in (19, 27, 35):
        c.hline(5, 58, sy, wh[6])
        c.hline(5, 58, sy + 1, yl[4])

    # --- Bay 1 (Left, x=6..21): Cold/Pain OTC Medicine Boxes & Eye-Drop Packs ---
    # Row 1 (y=14..18): Iconic Gold/Red Paburon boxes, Blue/White EVE painkiller boxes, Green stomach packs
    b1_r1 = [(6, 9, yl[4], rd[4]), (10, 13, wh[6], bl[4]), (14, 17, bl[4], wh[6]), (18, 21, gn[4], yl[5])]
    for ix1, ix2, cm, ca in b1_r1:
        c.fill_rect(ix1, 14, ix2, 18, cm)
        c.hline(ix1, ix2, 14, wh[6])
        c.hline(ix1, ix2, 16, ca)
    # Row 2 (y=21..26): Square metallic eye-drop boxes & red fever-patch boxes
    b1_r2 = [(6, 8, tl[4], wh[6]), (9, 11, bl[5], nv[2]), (12, 15, cw[5], bl[4]), (16, 18, rd[4], yl[5]), (19, 21, or_[4], wh[6])]
    for ix1, ix2, cm, ca in b1_r2:
        c.fill_rect(ix1, 22, ix2, 26, cm)
        c.hline(ix1, ix2, 22, ca)
        c.set(ix1 + 1, 24, wh[6] if cm != cw[5] else rd[4])
    # Row 3 (y=29..34): Boxed bandages, Salonpas green/blue pain patch boxes
    b1_r3 = [(6, 10, gn[4], wh[6]), (11, 15, bl[3], yl[5]), (16, 21, wh[6], rd[4])]
    for ix1, ix2, cm, ca in b1_r3:
        c.fill_rect(ix1, 29, ix2, 34, cm)
        c.hline(ix1 + 1, ix2 - 1, 30, ca)
        c.hline(ix1 + 1, ix2 - 1, 32, ca)

    # --- Bay 2 (Center, x=23..40): Japanese Cosmetics, Gold Sunscreens & Skincare Bottles ---
    # Row 1 (y=14..18): Anessa gold sunscreen bottles, Aqua blue UV gels, Pink sakura cleansers
    b2_r1 = [(23, 25, yl[5], or_[4]), (26, 28, tl[5], wh[6]), (29, 32, pk[4], wh[6]), (33, 36, pk[5], pk[3]), (37, 40, bl[4], yl[5])]
    for ix1, ix2, cm, ca in b2_r1:
        c.fill_rect(ix1, 15, ix2, 18, cm)
        c.hline(ix1, ix2, 14, wh[6])  # bottle pump/cap top
        c.set(ix1 + 1, 16, ca)
    # Row 2 (y=21..26): Hada-Labo lotion bottles (white/blue/red/gold) & sheet mask pouches
    b2_r2 = [(23, 25, wh[6], bl[4]), (26, 28, wh[6], rd[4]), (29, 31, yl[4], wh[6]), (32, 35, pk[4], yl[5]), (36, 40, tl[4], wh[6])]
    for ix1, ix2, cm, ca in b2_r2:
        c.fill_rect(ix1, 21, ix2, 26, cm)
        c.hline(ix1, ix2, 21, ca)
        c.hline(ix1, ix2, 24, ca)
    # Row 3 (y=29..34): Pink/White 30-pack facial mask boxes & foaming wash tubes
    b2_r3 = [(23, 28, pk[5], rd[4]), (29, 34, wh[6], tl[4]), (35, 40, yl[5], pk[4])]
    for ix1, ix2, cm, ca in b2_r3:
        c.fill_rect(ix1, 29, ix2, 34, cm)
        c.stroke_rect(ix1, 29, ix2, 34, ca)
        c.hline(ix1 + 1, ix2 - 1, 31, ca)

    # --- Bay 3 (Right, x=42..57): Vitamin Pouches, Energy Tonic Vials & Collagen Packs ---
    # Row 1 (y=14..18): Yellow Vitamin C pouches, Mint DHC supplement bags
    b3_r1 = [(42, 45, yl[5], or_[4]), (46, 49, tl[4], wh[6]), (50, 53, pk[4], wh[6]), (54, 57, gn[4], yl[5])]
    for ix1, ix2, cm, ca in b3_r1:
        c.fill_rect(ix1, 14, ix2, 18, cm)
        c.hline(ix1, ix2, 14, bl[3])  # DHC-style blue top header zip
        c.set(ix1 + 1, 16, ca)
    # Row 2 (y=21..26): Brown glass 10-pack stamina drink boxes (Lipovitan / Oronamin red-gold-blue)
    b3_r2 = [(42, 46, bl[3], yl[5]), (47, 51, rd[4], wh[6]), (52, 57, or_[4], yl[5])]
    for ix1, ix2, cm, ca in b3_r2:
        c.fill_rect(ix1, 21, ix2, 26, cm)
        c.hline(ix1, ix2, 21, yl[5])
        c.hline(ix1 + 1, ix2 - 1, 23, ca)
    # Row 3 (y=29..34): Matcha green enzyme boxes & bulk supplement cartons
    b3_r3 = [(42, 46, gn[4], yl[5]), (47, 52, or_[4], wh[6]), (53, 57, bl[4], yl[5])]
    for ix1, ix2, cm, ca in b3_r3:
        c.fill_rect(ix1, 29, ix2, 34, cm)
        c.hline(ix1 + 1, ix2 - 1, 31, ca)

    # --- 3. Protruding 3/4 Lower Base Platform with Bulk Mask & Tissue Multi-Packs (x=3..60, y=36..44) ---
    c.fill_rect(3, 36, 60, 44, kr[0])
    c.hline(4, 59, 36, sl[5])  # 3/4 protruding base shelf lip
    # Stacked white 60-mask value boxes, pastel tissue 5-packs, and red/yellow bargain cartons
    base_stacks = [
        (5, 13, wh[6], bl[4]),
        (14, 21, wh[6], pk[4]),
        (23, 31, pk[5], rd[4]),
        (32, 40, tl[5], bl[3]),
        (42, 50, yl[5], rd[4]),
        (51, 58, wh[6], gn[4]),
    ]
    for bx1, bx2, bc, ba in base_stacks:
        # 2px 3/4 box top (y=37..38) + 4px box front (y=39..42)
        c.fill_rect(bx1, 37, bx2, 38, wh[6] if bc != yl[5] else yl[5])
        c.fill_rect(bx1, 39, bx2, 42, bc)
        c.hline(bx1, bx2, 40, ba)
        c.vline(bx2, 37, 42, cw[3])
    # Red-and-yellow drugstore kickplate base (y=43)
    c.hline(4, 59, 43, rd[3])

    # --- 4. Bold Yellow-and-Red Drugstore Discount POP Price Cards ("特売" / "30%OFF" / "¥398") ---
    def draw_drug_pop(px: int, py: int, pw: int) -> None:
        c.fill_rect(px, py, px + pw - 1, py + 4, rd[4])
        c.fill_rect(px + 1, py + 1, px + pw - 2, py + 3, yl[5])
        c.hline(px + 1, px + pw - 2, py, rd[4])  # red "特売 / SALE" top bar
        # Crisp crimson price digits on bright yellow card
        for dx in range(px + 2, px + pw - 2, 2):
            c.set(dx, py + 2, rd[4])
        c.set(px + pw - 2, py + 3, kr[0])

    draw_drug_pop(7, 17, 7)
    draw_drug_pop(31, 17, 8)
    draw_drug_pop(49, 17, 7)
    draw_drug_pop(13, 25, 7)
    draw_drug_pop(24, 25, 8)
    draw_drug_pop(43, 25, 7)
    draw_drug_pop(16, 34, 7)
    draw_drug_pop(34, 34, 7)
    draw_drug_pop(51, 34, 7)

    c.save("jp-j11-drugstore-shelf-j")


# ==============================================================================
# 3. jp-j11-sneaker-wall-disp (48x48, 3x3, Class A) — 한정판 스니커즈 조명 진열 벽
# ==============================================================================
def gen_sneaker_wall_disp() -> None:
    """
    Sleek Shibuya boutique backlit sneaker display wall showcasing nine colorful
    high-top and retro running shoes on floating acrylic shelves.
    """
    c = Canvas(48, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    or_ = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 41, 45, 46, pv[0], pv[1])

    # --- 1. Class A 6px Deep 3/4 Matte-Charcoal & Brushed-Steel Boutique Canopy (x=3..44, y=3..9) ---
    _draw_top_plane(c, 3, 3, 44, 9, kr[0], kr[1], kr[2], kr[3], sl[5], kr[0])

    # Sleek Backlit Boutique Fascia Header (x=3..44, y=10..12)
    c.fill_rect(3, 10, 44, 12, kr[0])
    c.fill_rect(4, 10, 43, 11, kr[1])
    # Glowing ice-cyan & white minimalist Shibuya sneaker-lab emblem bar ("KICKS LAB" motif)
    c.hline(5, 13, 10, tl[4])
    c.hline(16, 31, 10, wh[6])
    c.set(19, 10, rd[4])
    c.set(28, 10, yl[5])
    c.hline(34, 42, 10, tl[4])

    # --- 2. Main Architectural Frame & Luminous Cool-White Backlit Wall (x=3..44, y=13..39) ---
    c.fill_rect(3, 13, 44, 39, kr[0])
    # Matte black steel side columns (x=4, x=43)
    c.vline(4, 13, 38, kr[2])
    c.vline(43, 13, 38, kr[1])

    # Recessed LED-backlit Frosted Acrylic Wall Panel (x=5..42, y=13..38)
    for y in range(13, 39):
        for x in range(5, 43):
            # Subtle top-down LED gradient + crisp vertical architectural panel seams at x=17, 30
            if x in (17, 30):
                c.set(x, y, cw[3])
            elif y in (13, 21, 30):
                c.set(x, y, wh[6])  # bright top LED halo in each bay
            elif (x + y) % 9 == 0:
                c.set(x, y, gl[6])
            else:
                c.set(x, y, cw[5])

    # --- 3. Nine Limited-Edition High-Tops & Retro Runners on 3x3 Floating Acrylic Shelves ---
    def draw_sneaker(
        sx: int,
        sy: int,
        upper: RGBA,
        panel: RGBA,
        swoosh: RGBA,
        sole: RGBA,
        outsole: RGBA,
        hightop: bool,
    ) -> None:
        """
        Draws a crisp 9px-wide right-facing collectible sneaker (sx..sx+8, sy-5..sy-1)
        resting on a glowing 10px floating clear-acrylic shelf at y=sy.
        """
        # Floating illuminated clear-acrylic shelf (sx-1..sx+8, y=sy) + subtle 1px wall shadow
        c.hline(sx - 1, sx + 8, sy, gl[5])
        c.set(sx - 1, sy, wh[6])
        c.set(sx + 8, sy, tl[4])
        c.hline(sx, sx + 7, sy + 1, cw[3])

        # Tiny black/gold collector spec tag on left under shelf edge
        c.set(sx - 1, sy - 1, kr[1])

        # Crisp Outsole & Midsole (y = sy - 1)
        c.hline(sx, sx + 7, sy - 1, sole)
        c.set(sx + 8, sy - 1, sole)       # upturned runner/dunk toe bumper
        c.set(sx, sy - 1, outsole)        # heel outsole accent
        c.set(sx + 4, sy - 1, outsole)    # midfoot shank accent
        c.set(sx + 7, sy - 1, outsole)

        # Lower Vamp, Mudguard & Toebox (y = sy - 2)
        c.hline(sx, sx + 7, sy - 2, upper)
        c.set(sx + 5, sy - 2, panel)      # perforated toebox
        c.set(sx + 6, sy - 2, panel)
        c.set(sx + 7, sy - 2, upper)      # mudguard wrap
        c.set(sx + 3, sy - 2, swoosh)     # iconic side swoosh / stripe tail
        c.set(sx + 4, sy - 2, swoosh)

        # Mid Quarter, Laces & Swoosh Check (y = sy - 3)
        c.hline(sx, sx + 5, sy - 3, panel)
        c.set(sx, sy - 3, upper)          # heel counter
        c.set(sx + 1, sy - 3, swoosh)     # swoosh wrap toward heel
        c.set(sx + 2, sy - 3, swoosh)
        c.set(sx + 4, sy - 3, wh[6])      # crisp white laces!
        c.set(sx + 5, sy - 3, wh[6])

        # Ankle Collar / High-Top Shaft (y = sy - 4 and sy - 5)
        if hightop:
            c.hline(sx, sx + 3, sy - 4, upper)
            c.set(sx + 1, sy - 4, panel)  # wing ankle flap
            c.set(sx + 3, sy - 4, wh[6])  # tongue top
            c.hline(sx, sx + 2, sy - 5, kr[0] if upper != kr[1] else rd[4])  # padded collar rim
            c.set(sx + 2, sy - 5, upper)
        else:
            # Sleek low-top / retro runner collar silhouette
            c.set(sx, sy - 4, upper)      # heel tab
            c.set(sx + 3, sy - 4, panel)  # tongue peak

    # 3x3 Curated Shibuya Sneaker Lineup:
    # Columns: Col 0 (sx=7), Col 1 (sx=20), Col 2 (sx=32)
    # Shelf Ys: Row 0 (sy=19), Row 1 (sy=28), Row 2 (sy=37)
    grid_shoes = [
        # Row 1 (y=19): Iconic High-Tops ("Chicago Red", "UNC Ice Blue", "Shibuya Gold/Black")
        (7, 19, rd[4], wh[6], kr[0], wh[6], rd[3], True),
        (20, 19, bl[4], wh[6], nv[2], wh[6], bl[3], True),
        (32, 19, kr[1], yl[5], yl[4], wh[6], yl[4], True),
        # Row 2 (y=28): Retro Runners ("Harajuku Mint", "Sakura Pink Dad-Shoe", "Shinjuku Blaze Orange")
        (7, 28, tl[4], cw[5], nv[2], wh[6], tl[3], False),
        (20, 28, pk[4], wh[6], rd[4], cr_col := P["cream"][5], pk[3], False),
        (32, 28, or_[4], wh[6], kr[1], wh[6], or_[3], False),
        # Row 3 (y=37): Collector Dunks & Collabs ("Michigan Navy/Gold", "Matcha Emerald High", "Neon Cyber Purple/Pink")
        (7, 37, nv[2], yl[5], yl[5], wh[6], nv[1], False),
        (20, 37, gn[4], wh[6], kr[1], cr_col, gn[3], True),
        (32, 37, pk[2], pk[5], tl[5], wh[6], pk[3], False),
    ]
    for args in grid_shoes:
        draw_sneaker(*args)

    # --- 4. Lower Walnut & Matte-Steel Boutique Storage Plinth with Cyan Toe-Kick LED (x=3..44, y=39..44) ---
    c.fill_rect(3, 39, 44, 44, kr[0])
    c.hline(4, 43, 39, sl[5])  # crisp metallic counter lip under display glass
    # Three warm walnut shoebox-storage drawers (y=40..42)
    for dx1, dx2 in ((5, 16), (18, 29), (31, 42)):
        c.fill_rect(dx1, 40, dx2, 42, wd[3])
        c.hline(dx1, dx2, 40, cd[4])
        c.hline(dx1 + 4, dx2 - 4, 41, sl[5])  # sleek recessed chrome pull
    # Recessed glowing ice-blue LED toe-kick strip at y=43
    for x in range(5, 43):
        c.set(x, 43, gl[5] if x % 2 == 0 else tl[4])

    c.save("jp-j11-sneaker-wall-disp")


# ==============================================================================
# 4. jp-j11-tattoo-neon-chair (48x32, 3x2, Class B) — 빈티지 바버·스튜디오 가죽 의자
# ==============================================================================
def gen_tattoo_neon_chair() -> None:
    """
    Classic retro chrome-and-oxblood leather reclining studio/barber chair
    beside a wheeled stainless instrument tray. NO people.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    mp = P["maple"]
    rd = P["red"]
    ak = P["aka"]
    tl = P["teal"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    pv = P["pavement"]

    # Ground contact shadows beneath hydraulic round base & wheeled tray
    c.shadow_rect(5, 24, 27, 30, pv[0], pv[1])
    c.shadow_rect(30, 24, 45, 29, pv[0], pv[1])

    # ==========================================================================
    # LEFT: Classic Chrome & Oxblood-Leather Hydraulic Studio/Barber Chair (3/4 Front-Angled View!)
    # ==========================================================================
    # 1. Wide Heavy Round Chrome Hydraulic Base Disc clearly visible on floor (x=7..25, y=24..29)
    c.fill_ellipse(16, 26.5, 8.6, 2.5, kr[0])
    c.fill_ellipse(16, 26.3, 7.6, 1.8, sl[4])
    c.hline(10, 19, 25, wh[6])  # bright top-left chrome specular arc
    c.hline(9, 14, 26, cw[5])
    c.hline(11, 21, 28, sl[2])
    # Central hydraulic chrome pump shaft + left foot-pump pedal
    c.fill_rect(14, 21, 18, 25, sl[3])
    c.vline(15, 21, 25, wh[6])
    c.vline(17, 21, 25, sl[5])
    c.hline(6, 12, 23, sl[4])   # hydraulic foot-pump pedal bar sticking out left
    c.fill_rect(5, 22, 7, 23, kr[1])

    # 2. Adjustable Padded Oxblood Headrest (x=11..21, y=2..7)
    c.fill_rect(11, 2, 21, 6, kr[0])
    # 2px 3/4 headrest top plane + 2px front cushion face
    c.hline(12, 20, 3, rd[4])
    c.set(12, 3, ak[6])
    c.fill_rect(12, 4, 20, 5, mp[4])
    c.hline(13, 19, 5, mp[2])
    # Twin chrome headrest stems down into backrest (x=14, 18, y=6..7)
    c.vline(14, 6, 7, wh[6])
    c.vline(18, 6, 7, sl[5])

    # 3. Deep 3/4 Tufted Oxblood Leather Reclining Backrest Framed in Chrome (x=7..25, y=7..16)
    c.fill_rect(7, 7, 25, 16, kr[0])
    # Polished chrome outer side trim arches
    c.vline(8, 8, 15, wh[6])
    c.vline(24, 8, 15, sl[4])
    # 3px 3/4 top shoulder bolster of reclining backrest (y=8..10)
    c.hline(9, 23, 8, rd[4])
    c.hline(9, 18, 8, ak[5])
    c.hline(9, 23, 9, mp[4])
    c.hline(9, 23, 10, mp[3])
    # Diamond-tufted oxblood leather front cushion (y=11..15)
    c.fill_rect(9, 11, 23, 15, mp[3])
    for ty in (11, 13, 15):
        for tx in (11, 15, 19, 21):
            if (tx + ty) % 4 == 0:
                c.set(tx, ty, mp[0])      # deep button tuft
                c.set(tx, ty - 1, rd[4])  # puff highlight above button

    # 4. Deep 3/4 Padded Oxblood Seat Cushion (x=8..24, y=15..21)
    c.fill_rect(8, 15, 24, 21, kr[0])
    # 4px flat 3/4 top seat plane (y=16..19) + 1px front leather roll highlight + 1px front apron
    c.fill_rect(9, 16, 23, 19, mp[4])
    c.hline(10, 20, 16, mp[2])  # crease under backrest
    c.hline(9, 23, 18, rd[4])   # plush front bolster top highlight
    c.hline(10, 18, 18, ak[5])
    c.hline(9, 23, 19, mp[3])
    c.hline(9, 23, 20, mp[1])   # front seat skirt

    # 5. Twin Vintage Chrome & Padded-Pad Armrests (Left x=4..8, Right x=24..28, y=12..20)
    for ax1, ax2, is_left in ((4, 8, True), (24, 28, False)):
        c.fill_rect(ax1, 12, ax2, 16, kr[0])
        # Oxblood padded top armrest strip (y=13..14) + gleaming front chrome knuckle (y=15)
        c.hline(ax1 + 1, ax2 - 1, 13, rd[4] if is_left else mp[4])
        c.hline(ax1 + 1, ax2 - 1, 14, mp[3])
        c.hline(ax1 + 1, ax2 - 1, 15, wh[6] if is_left else sl[5])
        # Curved chrome vertical support down to seat frame (y=16..20)
        sx = ax1 + 1 if is_left else ax2 - 1
        c.vline(sx, 16, 20, kr[0])
        c.vline(sx + (1 if is_left else -1), 16, 20, wh[6] if is_left else sl[4])

    # 6. Tapered Cast-Chrome Barber/Studio Footrest Ring & Tread Plate (x=11..21, y=21..27)
    # Narrower than the 17px round chrome base disc so the round base clearly flanks both sides!
    c.vline(12, 21, 24, sl[5])
    c.vline(20, 21, 24, sl[3])
    c.fill_rect(11, 24, 21, 27, kr[0])
    c.fill_rect(12, 25, 20, 26, sl[5])
    for gx in (13, 15, 17, 19):
        c.set(gx, 25, sl[2])  # vintage gridded cast-metal tread slots
    c.hline(12, 19, 26, wh[6])

    # ==========================================================================
    # RIGHT: Wheeled Stainless-Steel Studio Instrument Tray + Neon Studio Lamp Glow (x=31..45, y=8..28)
    # ==========================================================================
    # Class B Deep 3/4 Recessed Stainless Tray Top (x=31..44, y=10..16)
    _draw_top_plane(c, 31, 10, 44, 16, kr[0], sl[3], sl[4], cw[4], wh[6], sl[1])
    # Recessed interior tray bed (x=33..42, y=11..13)
    c.fill_rect(33, 11, 42, 13, sl[3])

    # Neat Studio Bottles, Pigment Cups & Blue Wash Squeeze Bottle on Top Tray (y=6..13)
    # Cyan/blue wash bottle (x=33..35, y=6..12)
    c.fill_rect(33, 8, 35, 12, kr[0])
    c.fill_rect(33, 8, 34, 12, gl[5])
    c.set(33, 7, wh[6])
    c.set(34, 6, tl[4])  # curved squeeze nozzle
    # Crimson & Gold pigment/tonic bottles (x=36..40, y=8..12)
    c.fill_rect(36, 8, 37, 12, rd[4])
    c.set(36, 7, wh[6])
    c.fill_rect(39, 9, 40, 12, yl[4])
    c.set(39, 8, kr[1])
    # Sterile stainless supply cup & cyan wrap pad (x=41..42, y=10..13)
    c.fill_rect(41, 10, 42, 12, wh[6])
    c.hline(34, 41, 13, tl[5])  # clean sterile cyan tray liner strip

    # Lower Open Shelf & Tubular Chrome Frame Legs on 4 Caster Wheels (y=17..28)
    # Rear depth-offset legs (darker, ending at y=26)
    c.vline(34, 17, 25, sl[2])
    c.vline(41, 17, 25, sl[2])
    # Lower stainless shelf (x=32..43, y=21..23) holding folded crisp white towels!
    c.fill_rect(32, 21, 43, 23, kr[0])
    c.hline(33, 42, 22, sl[4])
    c.fill_rect(34, 19, 39, 21, wh[6])  # clean folded white studio towels
    c.hline(34, 39, 20, cw[4])
    # Front chrome tubular legs (x=32, 43, y=17..26) + 4 dark caster wheels
    c.vline(32, 17, 26, wh[6])
    c.vline(43, 17, 26, sl[4])
    for wx, wy in ((32, 27), (34, 26), (41, 26), (43, 27)):
        c.set(wx, wy, kr[1])
        c.set(wx, wy + 1 if wy == 27 else wy, kr[0])

    c.save("jp-j11-tattoo-neon-chair")


# ==============================================================================
# 5. jp-j11-coffee-roast-bar (64x32, 4x2, Class B) — 시부야 스페셜티 드립 커피 바
# ==============================================================================
def gen_coffee_roast_bar() -> None:
    """
    Unmanned minimalist wood-and-tile Shibuya pour-over coffee bar counter
    with brass espresso machine, glass drippers and pastry dome. NO people.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    gl = P["glass"]
    tl = P["teal"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(2, 25, 61, 30, pv[0], pv[1])

    # --- 1. Class B Deep 3/4 Minimalist Blonde-Cedar & Oak Countertop Slab (x=3..60, y=10..16) ---
    # 5px top wood plane (y=10..14) + 1px front bevel highlight (y=15) + 1px overhang shadow (y=16)
    _draw_top_plane(c, 3, 10, 60, 16, dw[0], cd[4], cd[5], cd[6], cr[6], dw[1], grain=True)

    # --- 2. Minimalist Shibuya Glazed Ceramic Tile & Slatted Cedar Counter Front (x=4..59, y=17..28) ---
    c.fill_rect(4, 17, 59, 28, dw[0])

    # Left Two-Thirds (x=5..40, y=17..26): Crisp Artisanal Aqua-White Ceramic Mosaic Subway Tiles
    for y in range(17, 27):
        for x in range(5, 41):
            is_h_grout = (y in (20, 23, 26))
            is_v_grout = ((x + (0 if ((y - 17) // 3) % 2 == 0 else 2)) % 4 == 0)
            if is_h_grout or is_v_grout:
                c.set(x, y, cw[3])
            else:
                # Subtle ceramic glaze variation across cool-white & seafoam-glass tiles
                tcol = wh[6] if (x + y) % 5 == 0 else (gl[6] if (x * 3 + y) % 7 == 0 else cw[5])
                c.set(x, y, tcol)

    # Center Walnut Vertical Trim Pillar (x=41..42, y=17..26)
    c.vline(41, 17, 26, wd[3])
    c.vline(42, 17, 26, dw[2])

    # Right Third (x=43..58, y=17..26): Warm Vertical Japanese Cedar Wood Louver Slats
    for x in range(43, 59):
        if (x - 43) % 2 == 0:
            c.vline(x, 17, 26, cd[5])
            c.set(x, 17, cd[4])
        else:
            c.vline(x, 17, 26, wd[2])

    # Matte Charcoal Steel Toe-Kick Plinth (y=27..28)
    c.hline(5, 58, 27, kr[2])
    c.hline(4, 59, 28, kr[0])

    # --- 3. Specialty Coffee Equipment on the 3/4 Countertop (y=2..13) ---
    # A. Left (x=6..17, y=4..13): Gleaming Burnished-Brass & Chrome 2-Group Espresso Machine
    c.fill_rect(6, 5, 16, 13, dw[0])
    # 3/4 Stainless Cup-Warmer Top Deck (y=5..7) + Stacked White Ceramic Espresso Cups (y=3..5)!
    c.fill_rect(7, 5, 15, 7, sl[5])
    c.hline(7, 14, 5, wh[6])
    for cx in (8, 11, 13):
        c.fill_rect(cx, 3, cx + 1, 5, wh[6])
        c.set(cx + 1, 4, cw[4])
    # Burnished Brass Boiler & Grouphead Fascia (y=8..11)
    c.fill_rect(7, 8, 15, 11, or_[3])
    c.hline(7, 15, 8, yl[5])   # bright brass specular bar
    c.hline(7, 15, 9, yl[4])
    c.set(11, 9, wh[6])        # round pressure gauge dial
    # Twin Groupheads + Angled Black Portafilter Handles + Chrome Steam Wand (y=10..12)
    c.set(9, 10, sl[5])
    c.set(8, 11, kr[0])        # left portafilter handle
    c.set(13, 10, sl[5])
    c.set(14, 11, kr[0])       # right portafilter handle
    c.vline(7, 10, 12, wh[6])  # left steam wand
    # Stainless Steel Drip Tray Grate on Counter (y=12..13)
    c.hline(7, 15, 12, sl[4])
    c.hline(7, 15, 13, sl[2])

    # B. Espresso Bean Grinder beside Machine (x=18..21, y=2..13)
    # Clear glass bean hopper on top filled with dark-roast espresso beans!
    c.fill_rect(18, 2, 21, 6, kr[0])
    c.fill_rect(19, 3, 20, 4, gl[5])
    c.hline(19, 20, 5, dw[2])  # dark roasted coffee beans inside hopper
    c.fill_rect(18, 7, 21, 13, kr[1])
    c.vline(19, 7, 12, kr[3])
    c.set(19, 10, sl[5])       # dosing chute

    # C. Center (x=25..42, y=6..13): Minimalist Brass Pour-Over Stand with 3 Glass V60 Drippers & Kettle!
    # Brass dripper bridge rack (x=25..36, y=8..13)
    c.hline(25, 36, 9, yl[4])
    c.vline(25, 9, 13, yl[3])
    c.vline(36, 9, 13, yl[3])
    # Three Ribbed Clear-Glass V60 Pour-Over Cones (x=26..27, 30..31, 34..35, y=6..8)
    for vx in (26, 30, 34):
        c.hline(vx, vx + 1, 6, wh[6])    # white paper filter / glass rim
        c.set(vx, 7, gl[6])
        c.set(vx + 1, 7, gl[4])
        c.set(vx, 8, dw[2])              # blooming coffee grounds inside cone
        # Clear glass carafe server underneath filled with rich amber single-origin coffee (y=10..13)
        c.fill_rect(vx, 10, vx + 1, 13, dw[1])
        c.set(vx, 10, gl[5])
        c.set(vx, 11, or_[3])            # glowing amber brewed coffee!
        c.set(vx + 1, 12, wd[2])

    # Copper/Brass Gooseneck Pour-Over Kettle on Black Digital Brew Scale (x=38..43, y=7..13)
    c.hline(38, 43, 13, kr[1])           # slim black digital scale
    c.set(39, 13, tl[5])                 # glowing cyan timer digits on scale
    c.fill_rect(39, 8, 42, 12, or_[4])   # copper kettle body
    c.hline(39, 41, 8, yl[5])            # kettle lid highlight
    c.set(40, 7, kr[0])                  # wooden lid knob
    c.set(38, 9, yl[4])                  # slender curved gooseneck spout
    c.set(37, 8, yl[5])
    c.set(43, 9, kr[0])                  # angled kettle handle

    # D. Right (x=46..58, y=5..13): Clear Glass Pastry Dome Cloche with Croissants + Tabletop Menu
    # Wooden pedestal cake plate (x=46..54, y=12..13)
    c.hline(46, 54, 12, fw[5])
    c.hline(48, 52, 13, wd[3])
    # Curved clear glass cloche dome (x=46..54, y=5..11)
    c.fill_ellipse(50, 9.0, 4.2, 3.3, gl[4])
    c.set(50, 5, wh[6])                  # glass top ball handle
    c.hline(48, 50, 7, wh[6])            # crisp curved glass specular reflection
    c.set(47, 8, wh[6])
    # Golden baked croissants & canelés visible inside glass dome (y=9..11)
    c.fill_rect(48, 9, 50, 11, or_[4])
    c.set(49, 9, yl[5])
    c.fill_rect(51, 10, 52, 11, fw[3])
    c.set(51, 9, or_[3])

    # Minimalist Black & White Stand-Up Pour-Over Menu Card on Far Right (x=56..58, y=8..13)
    c.fill_rect(56, 8, 58, 13, kr[0])
    c.fill_rect(56, 8, 57, 12, wh[6])
    c.set(56, 9, kr[2])
    c.set(56, 11, or_[4])

    c.save("jp-j11-coffee-roast-bar")


# ==============================================================================
# 6. jp-j11-street-bench-mod (48x32, 3x2, Class B) — 도심 스틸·우드 가로수 벤치
# ==============================================================================
def gen_street_bench_mod() -> None:
    """
    Clean modern Tokyo boulevard slatted wood-and-dark-steel park bench
    paired with a sleek recycling bin. NO people.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    bl = P["blue"]
    gn = P["green"]
    tl = P["teal"]
    pv = P["pavement"]

    # Ground contact shadows beneath bench & recycling bin
    c.shadow_rect(3, 23, 31, 29, pv[0], pv[1])
    c.shadow_rect(33, 23, 45, 29, pv[0], pv[1])

    # ==========================================================================
    # LEFT: Modern Tokyo Boulevard Slatted Cedar & Dark-Steel Bench (x=3..31, y=8..28)
    # ==========================================================================
    # Rear depth-offset dark steel legs (tucked 2px higher & darker at y=22..25)
    for rlx in (6, 17, 28):
        c.vline(rlx, 22, 25, kr[1])

    # 1. Slatted Warm-Cedar Backrest on Matte Dark-Steel Uprights (x=4..30, y=8..15)
    for bx in (5, 17, 29):
        c.vline(bx, 8, 16, kr[0])
        c.vline(bx + (1 if bx < 29 else -1), 8, 16, kr[2])

    # Three crisp horizontal cedar backrest slats with 1px open air/steel gap between slats!
    # Top slat (y=8..10) shows a 2px 3/4 top edge + front edge
    c.fill_rect(4, 8, 30, 10, dw[0])
    c.hline(5, 29, 8, cd[6])   # top-lit cedar top edge
    c.hline(5, 29, 9, cd[4])   # front face of top slat
    # Lower backrest slat (y=12..14)
    c.fill_rect(4, 12, 30, 14, dw[0])
    c.hline(5, 29, 12, cd[5])
    c.hline(5, 29, 13, wd[4])

    # 2. Deep 3/4 Horizontal Slatted Wood Seat Plane (x=4..30, y=16..22)
    c.fill_rect(4, 16, 30, 22, dw[0])
    # 3 distinct front-to-back cedar seat planks across the 5px 3/4 seat top (y=16..20):
    c.hline(5, 29, 16, cd[4])  # rear seat plank
    c.hline(5, 29, 17, dw[1])  # plank gap
    c.hline(5, 29, 18, cd[5])  # middle seat plank
    c.hline(5, 29, 19, wd[3])  # plank seam
    c.hline(5, 29, 20, cd[6])  # bright 3/4 front plank highlight!
    c.hline(5, 29, 21, fw[3])  # 1px front plank thickness nose
    c.hline(4, 30, 22, kr[1])  # dark steel under-seat support beam

    # Modern Architectural Dark-Steel Loop Armrests (Left x=3..5, Center divider x=17, Right x=29..31)
    # Left armrest loop (3/4 top bar at y=14..15 + front vertical post down to y=28)
    c.fill_rect(3, 14, 5, 15, kr[3])
    c.hline(3, 5, 14, sl[4])
    c.vline(3, 15, 27, kr[0])
    c.vline(4, 15, 27, kr[2])
    c.hline(3, 5, 28, kr[1])   # sidewalk bolt footplate

    # Center anti-skate/architectural short steel armrest loop (x=16..18, y=15..18) + center front leg
    c.hline(16, 18, 15, sl[4])
    c.vline(17, 16, 20, kr[2])
    c.vline(17, 23, 27, kr[2])
    c.hline(16, 18, 28, kr[1])

    # Right armrest loop (x=29..31, y=14..28)
    c.fill_rect(29, 14, 31, 15, kr[3])
    c.hline(29, 31, 14, sl[4])
    c.vline(30, 15, 27, kr[2])
    c.vline(31, 15, 27, kr[0])
    c.hline(29, 31, 28, kr[1])

    # ==========================================================================
    # RIGHT: Sleek Tokyo Dual-Stream Brushed-Steel & Charcoal Recycling Bin (x=34..45, y=6..28)
    # ==========================================================================
    # 1. Class B 5px Deep 3/4 Brushed-Stainless Top Lid with Color-Coded Drop Slots (x=34..45, y=6..12)
    _draw_top_plane(c, 34, 6, 45, 12, kr[0], sl[3], sl[4], cw[4], wh[6], kr[1])
    # Left Blue Can/Bottle Circular Drop Aperture (x=36..38, y=8..9)
    c.fill_rect(36, 8, 38, 9, bl[3])
    c.set(37, 8, kr[0])
    # Right Green PET-Bottle Drop Slot (x=41..43, y=8..9)
    c.fill_rect(41, 8, 43, 9, gn[4])
    c.set(42, 8, kr[0])

    # 2. Front Dual-Compartment Body (x=34..45, y=13..28)
    c.fill_rect(34, 13, 45, 28, kr[0])
    c.fill_rect(35, 13, 44, 26, kr[2])
    # Brushed stainless outer bevels & center compartment seam (x=35, x=39..40, x=44)
    c.vline(35, 13, 26, sl[4])
    c.vline(39, 13, 26, kr[1])
    c.vline(40, 13, 26, sl[3])
    c.vline(44, 13, 26, kr[1])

    # Crisp Recycling Stream Badges on Front Doors (y=15..19)
    # Left door: Blue "CANS / BOTTLES" badge
    c.fill_rect(36, 15, 38, 18, bl[4])
    c.hline(36, 38, 15, wh[6])
    c.set(37, 17, wh[6])
    # Right door: Emerald Green "PET" badge
    c.fill_rect(41, 15, 43, 18, gn[4])
    c.hline(41, 43, 15, wh[6])
    c.set(42, 17, wh[6])

    # Subtle vertical stainless door trim lines & recessed plinth base (y=27..28)
    c.hline(36, 38, 22, sl[3])
    c.hline(41, 43, 22, sl[3])
    c.hline(35, 44, 27, sl[4])
    c.hline(34, 45, 28, kr[0])

    c.save("jp-j11-street-bench-mod")


# ==============================================================================
# 7. jp-j11-bicycle-park-rack (64x32, 4x2, Class B) — 역전 유료 자전거 주차 거치대
# ==============================================================================
def gen_bicycle_park_rack() -> None:
    """
    Japanese station-front coin-lock metal bicycle parking rack holding three
    neatly lined city bikes with a blue pay kiosk on the left.
    """
    c = Canvas(64, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow beneath kiosk & 3-bike steel parking base
    c.shadow_rect(2, 23, 61, 30, pv[0], pv[1])

    # ==========================================================================
    # LEFT: Blue Station-Front Automated Pay Kiosk ("24H 駐輪精算機", x=3..15, y=4..28)
    # ==========================================================================
    # Class B 5px Deep 3/4 Royal-Blue Weather Hood Top (x=3..15, y=4..9)
    _draw_top_plane(c, 3, 4, 15, 9, nv[0], bl[2], bl[3], bl[4], bl[5], nv[0])

    # Illuminated Blue & White "P 24H" Header Sign Band (x=4..14, y=10..12)
    c.fill_rect(3, 10, 15, 28, nv[0])
    c.fill_rect(4, 10, 14, 12, bl[4])
    c.fill_rect(5, 10, 7, 12, wh[6])
    c.set(6, 11, bl[3])        # crisp 'P' parking emblem
    c.hline(9, 13, 11, yl[5])  # yellow '24H' lettering

    # Cool-White Kiosk Control Face (x=4..14, y=13..22)
    c.fill_rect(4, 13, 14, 22, cw[5])
    c.vline(4, 13, 22, wh[6])
    # Glowing cyan LCD touch screen (x=5..9, y=14..17)
    c.fill_rect(5, 14, 9, 17, nv[1])
    c.fill_rect(6, 15, 8, 16, tl[5])
    # Yellow rack-number keypad & green IC-card reader pad (x=11..13, y=14..19)
    c.fill_rect(11, 14, 13, 16, yl[4])
    c.set(11, 14, yl[5])
    c.fill_rect(11, 18, 13, 19, gn[4])  # Suica/PASMO IC tap pad
    # Coin slot & dark change/receipt tray (y=19..21)
    c.set(6, 19, rd[4])
    c.hline(5, 9, 21, kr[1])

    # Sturdy Blue Lower Steel Pedestal Base (x=4..14, y=23..27)
    c.fill_rect(4, 23, 14, 27, bl[2])
    c.hline(4, 14, 23, bl[4])
    c.hline(5, 13, 25, yl[4])  # yellow safety stripe

    # ==========================================================================
    # RIGHT: Galvanized Steel Angled Coin-Lock Rack & 3 Parked 3/4 City Bikes (x=17..61)
    # ==========================================================================
    # 1. Galvanized Steel Station-Front Wheel-Track Base Rail (x=17..60, y=23..27)
    # Rear steel anchor bar (y=22..24) + front lock rail (y=25..27)
    c.fill_rect(17, 23, 60, 27, kr[0])
    c.hline(18, 59, 24, sl[4])
    c.hline(18, 59, 25, sl[3])
    c.hline(18, 59, 26, sl[2])

    # 2. Helper to draw an unmistakable 3/4 Diagonal-Parked Japanese City Bicycle ("Mamachari")
    # showing BOTH round spoked wheels, step-through frame, handlebars, front wire basket & saddle!
    def draw_angled_parked_bike(
        bx: int,
        frame_hi: RGBA,
        frame_dk: RGBA,
        saddle_col: RGBA,
        basket_col: RGBA,
    ) -> None:
        """
        Draws one crisp 13px-wide 3/4 angled bicycle (bx..bx+12, y=6..28) slotted neatly
        into an angled Japanese station-front electromagnetic coin-lock chock:
          - Rear spoked wheel & fender in back-right (bx+7..bx+12, y=14..23)
          - Rear luggage carrier & brown/black leather saddle (bx+6..bx+11, y=10..14)
          - Diagonal step-through painted frame & chaincase (bx+3..bx+9, y=13..21)
          - Front spoked wheel locked inside numbered blue/yellow coin-lock unit (bx..bx+5, y=17..28)
          - 3/4 open rectangular wire front basket & swept chrome handlebars (bx..bx+5, y=6..15)
        """
        # A. Rear Spoked Bicycle Wheel + Painted Fender in Back-Right (bx+7..bx+12, y=14..23)
        c.fill_ellipse(bx + 9.5, 19.0, 2.8, 4.2, kr[0])
        # Silver inner wheel rim & spokes
        c.fill_ellipse(bx + 9.5, 19.0, 1.6, 2.7, sl[3])
        c.set(bx + 9, 18, cw[5])
        c.set(bx + 10, 20, sl[5])
        c.set(bx + 9, 19, kr[2])  # rear hub
        # Curved rear fender over top of rear tire + red rear reflector!
        c.hline(bx + 8, bx + 11, 14, frame_hi)
        c.set(bx + 12, 16, rd[4])

        # B. Rear Steel Carrier Rack & 3/4 Padded Saddle (bx+6..bx+11, y=9..14)
        c.hline(bx + 9, bx + 12, 13, sl[4])  # rear parcel rack over rear fender
        # Padded saddle top (bx+6..bx+9, y=10..11) + chrome seatpost (y=12..13)
        c.hline(bx + 6, bx + 9, 10, kr[0])
        c.hline(bx + 6, bx + 8, 11, saddle_col)
        c.set(bx + 7, 10, saddle_col)
        c.set(bx + 7, 12, sl[5])

        # C. Step-Through Mamachari Diagonal Frame & Chain-Guard (bx+3..bx+9, y=12..21)
        c.line(bx + 3, 14, bx + 6, 20, frame_hi)  # down-tube to crank
        c.line(bx + 7, 13, bx + 6, 20, frame_dk)  # seat-tube to crank
        c.hline(bx + 6, bx + 9, 20, frame_hi)     # chaincase / chainstay to rear hub!
        c.hline(bx + 6, bx + 9, 21, frame_dk)
        c.set(bx + 6, 20, sl[5])                  # silver crank/pedal glint

        # D. Electromagnetic Coin-Lock Front-Wheel Chock Post (bx-1..bx+2, y=19..27)
        c.fill_rect(bx - 1, 19, bx + 1, 26, nv[0])
        c.vline(bx, 19, 25, bl[3])
        c.set(bx, 19, yl[5])                      # yellow numbered slot tag (#1, #2, #3)
        c.set(bx, 21, rd[4])                      # glowing red coin-lock LED

        # E. Front Spoked Bicycle Wheel Locked in Front Chock (bx+1..bx+6, y=17..27)
        c.fill_ellipse(bx + 3.5, 22.2, 2.8, 4.5, kr[0])
        c.fill_ellipse(bx + 3.5, 22.2, 1.6, 2.9, sl[4])
        c.set(bx + 3, 21, wh[6])                  # bright front rim/spoke highlight
        c.set(bx + 4, 23, cw[5])
        c.set(bx + 3, 22, kr[1])                  # front axle hub
        # Curved front fender & fork blades (bx+2..bx+5, y=15..21)
        c.hline(bx + 2, bx + 5, 17, frame_hi)
        c.vline(bx + 3, 15, 21, frame_hi)
        # Yellow electromagnetic wheel clamp arm locking front tire!
        c.hline(bx + 1, bx + 3, 24, yl[4])

        # F. 3/4 Open Wire Front Basket & Swept Chrome Handlebars (bx..bx+6, y=6..15)
        # Headtube & chrome stem (bx+3..bx+4, y=8..13)
        c.vline(bx + 3, 8, 14, sl[5])
        # Swept chrome handlebars angled in 3/4 view (bx+1..bx+6, y=6..9)
        c.hline(bx + 2, bx + 5, 7, wh[6])
        c.set(bx + 1, 8, kr[0])                   # left handlebar rubber grip
        c.set(bx + 2, 8, kr[2])
        c.set(bx + 5, 6, sl[5])
        c.set(bx + 6, 6, kr[0])                   # right handlebar rubber grip
        # 3/4 Rectangular Front Wire Basket mounted ahead of handlebars (bx-1..bx+4, y=10..15)
        c.fill_rect(bx - 1, 10, bx + 4, 15, kr[0])
        c.hline(bx - 1, bx + 4, 10, basket_col)   # top basket wire rim
        c.fill_rect(bx, 11, bx + 3, 12, pv[1])    # open 3/4 basket interior
        c.hline(bx - 1, bx + 4, 13, wh[6] if basket_col == sl[5] else basket_col)
        c.set(bx, 14, basket_col)
        c.set(bx + 2, 14, basket_col)
        c.set(bx + 4, 16, yl[5])                  # tiny front dynamo headlamp

    # Bike 1 (bx=18..30): Classic Cream/Ivory Tokyo Mamachari with brown saddle & chrome basket
    draw_angled_parked_bike(18, cr[6], cr[4], wd[4], sl[5])
    # Bike 2 (bx=32..44): Mint-Teal Shibuya Commuter Bike with tan leather saddle
    draw_angled_parked_bike(32, tl[5], tl[3], cd[5], sl[4])
    # Bike 3 (bx=46..58): Bright Crimson Urban City Bike with dark saddle & silver basket
    draw_angled_parked_bike(46, rd[4], rd[2], kr[2], sl[5])

    c.save("jp-j11-bicycle-park-rack")


# ==============================================================================
# 8. jp-j11-taxi-stand-sign (32x48, 2x3, Class A) — 신주쿠 역전 택시 승강장 표지판
# ==============================================================================
def gen_taxi_stand_sign() -> None:
    """
    Illuminated Tokyo station plaza blue-and-yellow TAXI stand totem pole
    with glowing taxi roof-lantern icon.
    """
    c = Canvas(32, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cn = P["concrete"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    gn = P["green"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 40, 26, 46, pv[0], pv[1])

    # --- 1. Iconic Glowing Japanese Taxi Roof-Lantern Crown ("行灯", x=10..21, y=2..7) ---
    # Classic trapezoid-stepped glowing amber-yellow Tokyo taxi roof lantern mounted atop the totem!
    c.fill_rect(11, 2, 20, 6, kr[0])
    c.fill_rect(10, 3, 21, 6, kr[0])
    # 3/4 Glowing Yellow Lantern Top & Front Face
    c.hline(12, 19, 2, wh[6])
    c.hline(11, 20, 3, yl[5])
    c.fill_rect(11, 4, 20, 5, yl[4])
    c.hline(12, 18, 4, yl[5])
    # Red Tokyo taxi guild star/emblem glowing in center of roof lantern
    c.fill_rect(15, 4, 16, 5, rd[4])
    # Dark steel mounting neck collar (x=13..18, y=7)
    c.fill_rect(13, 7, 18, 7, kr[1])
    c.hline(14, 17, 7, sl[4])

    # --- 2. Class A 5px Deep 3/4 Royal-Blue & Brushed-Steel Totem Cap (x=7..24, y=8..13) ---
    _draw_top_plane(c, 7, 8, 24, 13, nv[0], bl[2], bl[3], bl[4], cw[5], nv[0])

    # --- 3. Main Illuminated Blue-and-Yellow Station Totem Body (x=7..24, y=14..40) ---
    c.fill_rect(7, 14, 24, 40, nv[0])
    # Brushed metallic aluminum side extrusions (x=8, x=23)
    c.vline(8, 14, 39, sl[5])
    c.vline(23, 14, 39, sl[3])

    # A. Upper Glowing Yellow Pictogram Panel (x=9..22, y=14..18): Front-view Taxi Sedan Icon!
    c.fill_rect(9, 14, 22, 18, yl[5])
    c.hline(9, 22, 18, or_[4])
    # Crisp dark-navy front taxi silhouette icon inside yellow panel (x=13..18, y=15..17)
    c.hline(15, 16, 14, rd[4])        # tiny red roof light on icon
    c.hline(14, 17, 15, nv[0])        # taxi cabin windshield
    c.hline(13, 18, 16, nv[0])        # taxi body + headlights
    c.set(13, 16, wh[6])
    c.set(18, 16, wh[6])
    c.set(13, 17, kr[0])              # left tire
    c.set(18, 17, kr[0])              # right tire

    # B. Bold Royal-Blue Backlit "TAXI" Banner (x=9..22, y=19..25)
    c.fill_rect(9, 19, 22, 25, bl[3])
    c.hline(9, 22, 19, bl[2])
    # Pixel-crisp 4px-tall white/yellow glowing "TAXI" letters (y=20..23):
    # 'T' (x=10..12)
    c.hline(10, 12, 20, wh[6])
    c.vline(11, 20, 23, wh[6])
    # 'A' (x=14..16)
    c.hline(14, 16, 20, wh[6])
    c.vline(14, 20, 23, wh[6])
    c.vline(16, 20, 23, wh[6])
    c.set(15, 22, wh[6])
    # 'X' (x=18..20)
    c.set(18, 20, wh[6])
    c.set(20, 20, wh[6])
    c.set(19, 21, wh[6])
    c.set(19, 22, wh[6])
    c.set(18, 23, wh[6])
    c.set(20, 23, wh[6])
    # 'I' (x=22)
    c.vline(22, 20, 23, yl[5])
    # Glowing yellow Japanese subtitle underline ("のりば", y=24)
    c.hline(11, 20, 24, yl[5])

    # C. Backlit Fare-Zone Map & Green Queue Direction Panel (x=9..22, y=26..34)
    c.fill_rect(9, 26, 22, 34, wh[6])
    c.hline(9, 22, 26, cw[4])
    # Shinjuku district zone map box (x=10..16, y=27..31)
    c.fill_rect(10, 27, 16, 31, cw[5])
    c.hline(11, 15, 28, bl[4])
    c.vline(13, 27, 31, tl[4])
    c.set(13, 29, rd[4])              # red "YOU ARE HERE" dot
    # Emerald-green & yellow Taxi Queue Directional Arrow Badge (x=18..21, y=27..31)
    c.fill_rect(18, 27, 21, 31, gn[4])
    c.hline(19, 20, 29, yl[5])
    c.set(20, 28, yl[5])
    c.set(20, 30, yl[5])
    # Night-fare info strip at bottom of glass (y=33)
    c.hline(10, 21, 33, nv[2])

    # D. Dark-Steel Lower Skirt & Yellow-Black Reflective Hazard Band (y=35..40)
    c.fill_rect(9, 35, 22, 40, kr[2])
    c.hline(9, 22, 35, sl[4])
    for hx in range(9, 23):
        c.set(hx, 38, yl[5] if (hx % 2 == 0) else kr[0])

    # --- 4. Stepped 3/4 Granite Station-Plaza Plinth Base (x=6..25, y=41..44) ---
    c.fill_rect(6, 41, 25, 44, kr[0])
    c.hline(7, 24, 41, cn[6])         # 3/4 granite top bevel
    c.hline(7, 24, 42, cn[4])
    c.hline(7, 24, 43, cn[2])         # granite front riser

    c.save("jp-j11-taxi-stand-sign")


# ==============================================================================
# 9. jp-j11-bus-shelter-tokyo (64x48, 4x3, Class A) — 도영버스 유리 정류장 셸터
# ==============================================================================
def gen_bus_shelter_tokyo() -> None:
    """
    Modern dark-framed Tokyo metropolitan glass bus stop shelter with backlit
    route map, small bench and green Toei bus sign. NO people.
    """
    c = Canvas(64, 48)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cn = P["concrete"]
    gl = P["glass"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    fl = P["foliage"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadow beneath shelter & Toei bus signpost
    c.shadow_rect(2, 39, 61, 46, pv[0], pv[1])

    # ==========================================================================
    # LEFT/MAIN: Modern Dark-Steel & Tempered-Glass Tokyo Bus Shelter (x=3..49, y=4..44)
    # ==========================================================================
    # 1. Concrete Shelter Curb Pad along Base (x=4..48, y=40..44)
    c.fill_rect(4, 40, 48, 44, kr[0])
    c.hline(5, 47, 40, cn[5])
    c.fill_rect(5, 41, 47, 42, cn[3])
    c.hline(5, 47, 43, pv[2])
    # Yellow tactile paving strip along front curb edge (y=43, iconic Tokyo bus stop detail!)
    for tx in range(7, 46, 2):
        c.set(tx, 43, yl[4])

    # 2. Class A 7px Deep 3/4 Overhanging Dark-Steel & Smoked-Skylight Canopy Roof (x=3..49, y=4..11)
    _draw_top_plane(c, 3, 4, 49, 11, kr[0], kr[1], kr[2], kr[3], sl[4], kr[0])
    # Three recessed smoked-glass roof skylight panels across the 3/4 roof top (y=5..8)
    for sx1, sx2 in ((6, 17), (20, 31), (34, 46)):
        c.fill_rect(sx1, 5, sx2, 8, gl[1])
        c.hline(sx1, sx2, 5, kr[1])
        c.line(sx1 + 2, 8, sx1 + 5, 5, gl[4])  # diagonal roof skylight sheen
        c.line(sx1 + 6, 8, sx1 + 9, 5, gl[3])
    # Green Toei-accent fascia stripe + Glowing Warm-White Under-Canopy LED Bar (y=10..12)
    c.hline(4, 48, 10, gn[4])
    c.hline(5, 47, 12, wh[6])

    # 3. Structural Dark-Steel Columns & Back Wall Bays (x=5..47, y=12..41)
    # Four dark-charcoal I-beam uprights (x=5..6, x=19..20, x=33, x=46..47)
    c.fill_rect(5, 12, 6, 41, kr[0])
    c.vline(6, 12, 41, kr[2])
    c.fill_rect(19, 12, 20, 41, kr[0])
    c.vline(20, 12, 41, kr[2])
    c.vline(33, 12, 40, kr[1])
    c.fill_rect(46, 12, 47, 41, kr[0])
    c.vline(46, 12, 41, kr[2])

    # --- Bay 1 (x=7..18, y=13..38): Backlit Tokyo Bus Route Map & Timetable Lightbox ---
    c.fill_rect(7, 13, 18, 38, kr[0])
    c.fill_rect(8, 14, 17, 37, wh[6])
    # Green Toei Bus header bar inside lightbox (y=14..15)
    c.fill_rect(8, 14, 17, 15, gn[4])
    c.set(9, 14, wh[6])
    c.hline(11, 15, 14, yl[5])
    # Upper network route map (y=17..25): branching green, blue & orange transit lines!
    c.fill_rect(8, 16, 17, 25, cw[5])
    c.hline(9, 16, 19, gn[4])         # green Toei bus trunk line
    c.vline(12, 17, 24, bl[4])        # blue Yamanote/Metro transfer line
    c.line(9, 23, 15, 17, or_[4])     # orange express branch
    c.set(12, 19, rd[4])              # red transfer hub dot
    c.set(15, 19, wh[6])
    # Lower gridded departure timetable & digital arrival strip (y=27..36)
    c.hline(8, 17, 26, sl[3])
    for ty in range(28, 36, 2):
        c.hline(9, 12, ty, bl[3] if ty == 28 else cw[3])
        c.hline(14, 16, ty, rd[3] if ty == 28 else cw[3])

    # --- Bays 2 & 3 (x=21..32 and x=34..45, y=13..38): Clear Tempered Glass Windscreen Panels ---
    for gx1, gx2 in ((21, 32), (34, 45)):
        c.fill_rect(gx1, 13, gx2, 37, gl[2])
        c.hline(gx1, gx2, 13, gl[4])
        c.hline(gx1, gx2, 37, kr[1])
        # Crisp diagonal sky/neon glass reflection streaks
        c.line(gx1 + 2, 21, gx1 + 8, 15, gl[5])
        c.line(gx1 + 3, 22, gx1 + 9, 16, gl[6])
        c.line(gx1 + 5, 31, gx1 + 10, 26, gl[4])
        # Horizontal frosted safety manifest band across mid-glass (y=24) with green Toei dots
        for mx in range(gx1, gx2 + 1):
            c.set(mx, 24, gn[4] if (mx % 4 == 0) else cw[4])

    # 4. Unmanned Compact Slatted Wood & Dark-Steel Shelter Waiting Bench (x=22..44, y=31..41)
    # Positioned cleanly inside shelter in front of glass panels — ZERO people!
    c.fill_rect(22, 31, 44, 36, dw[0])
    # 4px deep 3/4 warm cedar bench seat plane (y=32..35)
    c.hline(23, 43, 32, cd[4])
    c.hline(23, 43, 33, cd[5])
    c.hline(23, 43, 34, cd[6])        # bright front plank bevel
    c.hline(23, 43, 35, wd[3])        # 1px front plank nose
    # Dark steel bench dividers/arm loops & pedestal legs (y=36..41)
    for lx in (25, 33, 41):
        c.hline(lx - 1, lx + 1, 31, sl[4])  # small steel anti-slide divider loop
        if lx in (25, 41):
            c.fill_rect(lx, 37, lx + 1, 41, kr[1])
            c.vline(lx, 37, 41, sl[3])

    # ==========================================================================
    # RIGHT: Iconic Green-and-Orange Toei Bus Stop Totem Sign ("都営バス", x=51..60, y=4..44)
    # ==========================================================================
    # 1. Round Green-and-White Toei Ginkgo Emblem Disc Header (x=52..59, y=4..11)
    c.fill_ellipse(55.5, 7.5, 4.2, 3.8, kr[0])
    c.fill_ellipse(55.5, 7.5, 3.3, 3.0, wh[6])
    # Bright Toei green ginkgo leaf fan emblem inside white disc
    c.fill_rect(54, 6, 57, 8, gn[4])
    c.set(55, 6, fl[5])
    c.set(56, 6, fl[5])
    c.hline(54, 57, 9, or_[4])        # iconic Toei Bus orange underline band!

    # 2. Rectangular Route Number, Destination & Approach-LED Board (x=52..59, y=12..33)
    c.fill_rect(52, 12, 59, 33, kr[0])
    # Green route header ("都01" Shibuya-Roppongi-Shinjuku shuttle style, y=13..16)
    c.fill_rect(53, 13, 58, 16, gn[4])
    c.hline(54, 57, 14, wh[6])
    c.set(54, 15, yl[5])
    # Orange destination banner (y=17..18)
    c.fill_rect(53, 17, 58, 18, or_[4])
    # White route stop sequence diagram (y=19..27)
    c.fill_rect(53, 19, 58, 27, wh[6])
    c.vline(54, 20, 26, gn[4])        # vertical bus line
    c.set(54, 21, rd[4])              # current stop dot
    c.set(54, 24, bl[4])
    for sy in (21, 23, 25):
        c.hline(56, 57, sy, nv[2])
    # Dark Bus-Approach LED Indicator Box ("バス接近", y=28..32)
    c.fill_rect(53, 28, 58, 32, kr[1])
    c.set(54, 30, or_[4])             # glowing amber bus-approaching LED!
    c.set(56, 30, gn[4])

    # 3. Galvanized Steel Post & Heavy Cast-Concrete Base (x=52..59, y=34..44)
    c.fill_rect(55, 34, 56, 40, sl[4])
    c.vline(55, 34, 40, wh[6])
    # 3/4 Cylindrical/Beveled Concrete Anchor Block (x=52..59, y=40..44)
    c.fill_rect(52, 40, 59, 44, kr[0])
    c.hline(53, 58, 40, cn[5])
    c.fill_rect(53, 41, 58, 42, cn[3])
    c.hline(53, 58, 43, or_[4])       # orange reflective base collar

    c.save("jp-j11-bus-shelter-tokyo")


# ==============================================================================
# 10. jp-j11-subway-vent-grate (48x32, 3x2, Class C) — 도심 보도 지하철 환풍구 그레이팅
# ==============================================================================
def gen_subway_vent_grate() -> None:
    """
    Walkable ground decal of a heavy galvanized steel slatted Tokyo sidewalk
    subway ventilation grate framed in concrete.
    """
    c = Canvas(48, 32)
    kr = P["kuro"]
    sl = P["steel"]
    cw = P["coolwhite"]
    cn = P["concrete"]
    pv = P["pavement"]
    tm = P["tarmac"]
    nv = P["navy"]
    yl = P["yellow"]

    # --- 1. Flush Walkable Precast Concrete Sidewalk Coping Frame (x=2..45, y=2..29) ---
    # Low-contrast outer sidewalk chamfer border (no contact drop-shadow since flush walkable decal!)
    c.fill_rect(2, 2, 45, 29, pv[1])
    c.set(2, 2, TRANSPARENT)
    c.set(45, 2, TRANSPARENT)
    c.set(2, 29, TRANSPARENT)
    c.set(45, 29, TRANSPARENT)

    # 3px Precast Concrete Curb Frame (x=3..44, y=3..28) with subtle top-left lit bevel
    for y in range(3, 29):
        for x in range(3, 45):
            if 6 <= x <= 41 and 6 <= y <= 25:
                continue
            # Top & left concrete curb slabs slightly brighter than bottom & right
            if y <= 5 or x <= 5:
                col = cn[4] if ((x + y * 3) % 7 != 0) else cn[3]
                if y == 3 or x == 3:
                    col = cn[5]
            else:
                col = cn[3] if ((x + y * 5) % 7 != 0) else pv[3]
                if y == 28 or x == 44:
                    col = pv[2]
            c.set(x, y, col)

    # Precast Concrete Expansion-Joint Seams & 4 Recessed Corner Anchor Bolts
    c.vline(23, 3, 5, pv[2])
    c.vline(23, 26, 28, pv[2])
    c.hline(3, 5, 15, pv[2])
    c.hline(42, 44, 15, pv[2])
    for bx, by in ((4, 4), (43, 4), (4, 27), (43, 27)):
        c.set(bx, by, sl[2])

    # Tiny Flush Yellow/Dark Tokyo Metro "注意 (No High-Heels / Vent)" Plaque on Lower-Right Curb
    c.fill_rect(38, 26, 41, 27, yl[4])
    c.set(39, 27, kr[1])
    c.set(40, 26, kr[1])

    # --- 2. Recessed Galvanized Steel Outer Angle-Iron Collar & Shaft Depth Lip (x=5..42, y=5..26) ---
    c.stroke_rect(5, 5, 42, 26, kr[1])
    c.hline(6, 41, 5, sl[3])
    c.vline(5, 6, 25, sl[3])
    c.hline(6, 41, 26, sl[4])
    c.vline(42, 6, 25, sl[4])

    # Deep dark subterranean Tokyo Metro ventilation shaft void (x=6..41, y=6..25)
    c.fill_rect(6, 6, 41, 25, kr[0])
    # Subtle 1px top/left inner concrete shaft wall glimpse under top grate bars (y=6)
    c.hline(6, 41, 6, tm[0])
    # Faint cool underground station fluorescent bounce deep inside central shaft void
    for sy in (11, 13, 19, 21):
        c.hline(19, 28, sy, nv[0])

    # --- 3. Six Modular Heavy Galvanized-Steel Slatted Grate Panels (3x2 Grid) ---
    # Panel X spans: (6..16), (19..28), (31..41) | Panel Y spans: (6..14), (17..25)
    panel_xs = [(6, 16), (19, 28), (31, 41)]
    panel_ys = [(6, 14), (17, 25)]

    # Heavy Structural Galvanized Steel Cross-Beams dividing the 3x2 grate modules:
    # Vertical I-beam dividers at x=17..18 and x=29..30
    for vx in (17, 29):
        c.vline(vx, 6, 25, sl[4])
        c.vline(vx + 1, 6, 25, sl[2])
    # Horizontal center support beam at y=15..16
    c.hline(6, 41, 15, sl[5])
    c.hline(6, 41, 16, sl[2])
    # Hex lock-bolts at module intersections
    for ix in (17, 29):
        c.set(ix, 6, cw[4])
        c.set(ix, 15, cw[5])
        c.set(ix, 25, sl[5])

    # Horizontal Galvanized Louver Bars & Vertical Tie-Rods inside each Grate Panel!
    for py1, py2 in panel_ys:
        for px1, px2 in panel_xs:
            # Vertical welded tie-rod stiffeners (2 per panel, recessed slightly darker than top louvers)
            rod1 = px1 + 3
            rod2 = px2 - 3
            for ry in range(py1, py2 + 1):
                if (ry - py1) % 2 == 1:
                    # Subtle vertical rod visible across the dark ventilation gaps!
                    c.set(rod1, ry, kr[2])
                    c.set(rod2, ry, kr[2])

            # Horizontal galvanized steel louver slats every 2px (ry = py1, py1+2, py1+4, py1+6, py1+8)
            for ry in range(py1, py2 + 1, 2):
                for rx in range(px1, px2 + 1):
                    # Soft diagonal brushed-zinc sheen across galvanized steel bars
                    d_sheen = rx + ry
                    if d_sheen in (20, 21, 36, 37, 52):
                        bcol = cw[4]
                    elif (rx == rod1 or rx == rod2):
                        bcol = sl[5]  # weld bead highlight over tie-rod
                    elif rx in (px1, px2):
                        bcol = sl[2]  # end-weld shadow against frame
                    else:
                        bcol = sl[4] if (ry < 16) else sl[3]
                    c.set(rx, ry, bcol)

    c.save("jp-j11-subway-vent-grate")


ITEMS = [
    ("jp-j11-record-vinyl-bin", 4, 2, "B"),
    ("jp-j11-drugstore-shelf-j", 4, 3, "A"),
    ("jp-j11-sneaker-wall-disp", 3, 3, "A"),
    ("jp-j11-tattoo-neon-chair", 3, 2, "B"),
    ("jp-j11-coffee-roast-bar", 4, 2, "B"),
    ("jp-j11-street-bench-mod", 3, 2, "B"),
    ("jp-j11-bicycle-park-rack", 4, 2, "B"),
    ("jp-j11-taxi-stand-sign", 2, 3, "A"),
    ("jp-j11-bus-shelter-tokyo", 4, 3, "A"),
    ("jp-j11-subway-vent-grate", 3, 2, "C"),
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
        "J11 Shibuya/Shinjuku Street Shops, Vinyl, Drugstore & Transit - Batch j11_b08 (4x QA + 1x | fable-city.json)",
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
    gen_record_vinyl_bin()
    gen_drugstore_shelf_j()
    gen_sneaker_wall_disp()
    gen_tattoo_neon_chair()
    gen_coffee_roast_bar()
    gen_street_bench_mod()
    gen_bicycle_park_rack()
    gen_taxi_stand_sign()
    gen_bus_shelter_tokyo()
    gen_subway_vent_grate()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
