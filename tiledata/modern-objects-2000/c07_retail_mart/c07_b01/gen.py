#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 - Batch c07_b01
(편의점 냉장·냉동·즉석조리 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Perspective: Strict Class A 3/4 Orthographic (vertical sides, 5-8px+ top plane,
crisp front specular lip + eave shadow, colored outlines, zero #000000, binary alpha).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette: {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def outline_box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        out_col: tuple[int, int, int, int],
        fill_col: tuple[int, int, int, int] | None = None,
        round_top: bool = False,
    ) -> None:
        if fill_col is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill_col)
        self.hline(x0 + (1 if round_top else 0), x1 - (1 if round_top else 0), y0, out_col)
        self.hline(x0, x1, y1, out_col)
        self.vline(x0, y0 + (1 if round_top else 0), y1, out_col)
        self.vline(x1, y0 + (1 if round_top else 0), y1, out_col)
        if round_top:
            self.set(x0, y0, TRANSPARENT)
            self.set(x1, y0, TRANSPARENT)

    def verify_locked(self, name: str) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette {(r,g,b)} at ({x},{y})"


# ---------------------------------------------------------------------------
# 1. mo2k-c07-cvs-drink-cooler (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------
def gen_drink_cooler() -> Image.Image:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    teal = P["teal"]
    red = P["red"]
    grn = P["green"]
    fol = P["foliage"]
    org = P["orange"]
    yel = P["yellow"]
    blu = P["blue"]
    pnk = P["pink"]
    wd = P["wood"]
    crm = P["cream"]
    nav = P["navy"]

    # Ground contact shadow
    c.rect(2, 46, 46, 47, kuro[0])
    c.set(1, 46, kuro[1])

    # Main vertical cabinet silhouette x=1..46, y=1..46
    c.outline_box(1, 1, 46, 46, kuro[1], kuro[2], round_top=True)

    # 3/4 Orthographic Top Plane: y=2..7 (7px deep including top rim)
    c.rect(2, 2, 45, 6, cw[3])
    c.hline(2, 45, 2, cw[5])
    c.hline(2, 22, 3, cw[4])
    c.vline(2, 2, 6, cw[4])
    c.vline(45, 2, 6, cw[2])
    # Rooftop condenser housing & dual fan vents (clean 3/4 recessed grilles)
    c.rect(9, 2, 38, 5, steel[3])
    c.hline(9, 38, 2, steel[5])
    c.hline(9, 38, 5, steel[1])
    for fx in (12, 26):
        c.rect(fx, 3, fx + 7, 4, kuro[1])
        c.hline(fx + 1, fx + 6, 3, steel[2])
        c.set(fx + 3, 3, steel[4])
        c.set(fx + 4, 4, steel[3])
    # Side louver ticks on top deck
    for tx in (4, 6, 41, 43):
        c.vline(tx, 3, 5, cw[2])
    # Crisp 1px front lip bevel at y=7 + eave shadow at y=8
    c.hline(2, 45, 7, wh[6])
    c.set(2, 7, cw[5])
    c.set(45, 7, cw[3])
    c.hline(2, 45, 8, kuro[0])

    # Illuminated convenience-store beverage header fascia (y=9..12)
    c.rect(2, 9, 45, 12, teal[2])
    c.rect(3, 9, 44, 11, teal[4])
    c.hline(4, 43, 9, teal[5])
    c.rect(4, 10, 9, 11, blu[3])
    c.set(5, 10, wh[6])
    c.set(7, 10, yel[5])
    for bx in (13, 16, 19, 22, 25, 29, 32, 35):
        c.vline(bx, 10, 11, wh[6])
        if bx in (13, 19, 29):
            c.set(bx + 1, 10, wh[6])
    c.rect(39, 10, 43, 11, grn[4])
    c.set(40, 10, yel[5])
    c.set(42, 11, wh[6])
    c.hline(2, 45, 13, kuro[0])

    # 3 Glass Doors frame area (y=14..42)
    c.rect(2, 14, 45, 42, steel[3])
    doors = [(3, 15), (17, 30), (32, 44)]
    for mx in (2, 16, 31, 45):
        c.vline(mx, 14, 42, steel[4] if mx < 45 else steel[2])

    for di, (dx0, dx1) in enumerate(doors):
        c.rect(dx0, 14, dx1, 42, steel[2])
        c.hline(dx0, dx1, 14, steel[5])
        ix0, ix1 = dx0 + 1, dx1 - 1
        c.rect(ix0, 15, ix1, 41, gl[5])
        c.hline(ix0, ix1, 15, wh[6])  # Top LED tube inside door
        c.vline(ix0, 16, 41, gl[4])
        c.vline(ix1, 16, 41, gl[4])

        shelves_y = [21, 27, 34, 41]
        for sy in shelves_y:
            c.hline(ix0, ix1, sy, wh[5])
            for px_tag in range(ix0 + 1, ix1 - 1, 4):
                c.set(px_tag, sy, yel[4] if (px_tag + di) % 2 == 0 else red[4])

        if di == 0:
            # Door 1: Sodas & Sports Drinks
            for cx in range(ix0 + 1, ix1 - 1, 3):
                c.rect(cx, 17, cx + 1, 20, red[3])
                c.set(cx, 17, steel[5])
                c.set(cx + 1, 17, steel[4])
                c.set(cx, 18, red[4])
                c.set(cx, 19, wh[6])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                pal = grn if idx % 2 == 0 else fol
                c.rect(cx, 23, cx + 1, 26, pal[3])
                c.set(cx, 22, wh[6])
                c.set(cx, 24, pal[5])
                c.set(cx + 1, 25, pal[2])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                pal = org if idx < 2 else yel
                c.rect(cx, 30, cx + 1, 33, pal[3])
                c.set(cx, 29, pal[4])
                c.set(cx, 31, wh[5])
                c.set(cx + 1, 32, pal[2])
            for cx in range(ix0 + 1, ix1 - 1, 3):
                c.rect(cx, 36, cx + 1, 40, blu[3])
                c.set(cx, 35, wh[6])
                c.hline(cx, cx + 1, 38, wh[6])
                c.set(cx, 37, blu[4])

        elif di == 1:
            # Door 2: Teas, Iced Coffees, Juices
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                if idx % 2 == 0:
                    c.rect(cx, 17, cx + 1, 20, wd[3])
                    c.set(cx, 17, yel[4])
                    c.set(cx, 19, crm[5])
                else:
                    c.rect(cx, 17, cx + 1, 20, crm[4])
                    c.set(cx, 18, wd[2])
                    c.set(cx, 17, wh[6])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                pal = yel if idx < 2 else fol
                c.rect(cx, 23, cx + 1, 26, pal[3])
                c.set(cx, 22, org[3] if idx < 2 else grn[4])
                c.set(cx, 24, crm[5])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                pal = pnk if idx % 2 == 0 else P["maple"]
                c.rect(cx, 29, cx + 1, 33, pal[3])
                c.set(cx, 28, wh[6])
                c.set(cx, 31, pal[5])
                c.set(cx + 1, 32, pal[2])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 4)):
                pal = teal if idx % 2 == 0 else org
                c.rect(cx, 36, cx + 2, 40, pal[3])
                c.set(cx + 1, 35, blu[4] if idx % 2 == 0 else grn[3])
                c.vline(cx, 36, 40, pal[4])
                c.hline(cx, cx + 2, 38, wh[5])

        else:
            # Door 3: Korean Banana Milk, Milk Cartons, Energy Drinks
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                if idx < 2:
                    c.rect(cx, 18, cx + 1, 20, yel[4])
                    c.set(cx, 17, red[4])
                    c.set(cx + 1, 17, red[3])
                    c.set(cx, 19, yel[5])
                else:
                    c.rect(cx, 18, cx + 1, 20, pnk[4])
                    c.set(cx, 17, pnk[2])
                    c.set(cx + 1, 17, pnk[3])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                if idx % 2 == 0:
                    c.rect(cx, 23, cx + 1, 26, nav[1])
                    c.set(cx, 24, fol[5])
                    c.set(cx, 23, steel[5])
                else:
                    c.rect(cx, 23, cx + 1, 26, blu[3])
                    c.set(cx + 1, 24, red[4])
                    c.set(cx, 25, steel[6])
            accents = [blu[3], grn[3], pnk[3]]
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 3)):
                acc = accents[idx % 3]
                c.rect(cx, 30, cx + 1, 33, wh[6])
                c.hline(cx, cx + 1, 29, acc)
                c.set(cx + 1, 31, acc)
                c.set(cx + 1, 33, cw[3])
            for idx, cx in enumerate(range(ix0 + 1, ix1 - 1, 4)):
                acc = blu[3] if idx % 2 == 0 else grn[3]
                c.rect(cx, 36, cx + 2, 40, wh[6])
                c.hline(cx, cx + 2, 35, acc)
                c.rect(cx + 1, 38, cx + 2, 39, acc)
                c.vline(cx + 2, 36, 40, cw[3])

        # Subtle glass reflection glints
        c.set(ix0 + 1, 17, wh[6])
        c.set(ix0 + 2, 18, wh[6])
        c.set(ix0 + 1, 26, gl[6])
        c.set(ix0 + 2, 27, wh[6])

        # Chrome door handle
        hx = dx1 - 1 if di == 0 else dx0 + 1
        c.vline(hx, 25, 32, steel[6])
        c.set(hx, 25, wh[6])
        c.set(hx, 32, steel[2])

    # Lower kickplate & compressor grille (y=43..45)
    c.rect(2, 43, 45, 45, kuro[2])
    c.hline(2, 45, 43, steel[2])
    for gx in range(5, 42, 4):
        c.hline(gx, gx + 2, 44, kuro[0])
    c.rect(3, 45, 5, 46, kuro[1])
    c.rect(42, 45, 44, 46, kuro[1])

    c.verify_locked("mo2k-c07-cvs-drink-cooler")
    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c07-cvs-bento-open (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------
def gen_bento_open() -> Image.Image:
    c = Canvas(48, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    grn = P["green"]
    fol = P["foliage"]
    mid = P["midori"]
    red = P["red"]
    org = P["orange"]
    yel = P["yellow"]
    crm = P["cream"]
    pnk = P["pink"]
    wd = P["wood"]
    ced = P["cedar"]

    # Ground contact shadow
    c.rect(2, 46, 46, 47, kuro[0])

    # Outer Class A vertical side cheeks: x=1..46, y=1..46
    c.outline_box(1, 1, 46, 46, kuro[1], kuro[2], round_top=True)

    # 3/4 Orthographic Top Canopy: y=2..8 (7px deep!)
    # Side-cheek top caps (x=2..3 and x=44..45) frame the recessed center canopy!
    c.rect(4, 2, 43, 7, cw[4])
    c.hline(4, 43, 2, wh[6])
    c.rect(2, 2, 3, 7, kuro[3])
    c.set(2, 2, kuro[4])
    c.rect(44, 2, 45, 7, kuro[2])
    # Recessed air-curtain duct & top electrical box
    c.rect(7, 3, 40, 5, cw[2])
    c.hline(7, 40, 3, cw[1])
    for vx in range(9, 39, 4):
        c.hline(vx, vx + 1, 4, steel[2])
    # Crisp 1px front canopy edge bevel at y=8
    c.hline(2, 45, 8, wh[6])
    c.set(2, 8, steel[4])
    c.set(45, 8, steel[3])

    # Konbini Fresh Food Header Fascia (y=9..12): Iconic green + orange/white konbini stripe
    c.rect(2, 9, 45, 11, grn[3])
    c.hline(2, 45, 9, grn[4])
    c.hline(2, 45, 12, org[4])
    c.set(6, 9, wh[6])
    c.hline(5, 7, 10, wh[6])
    c.set(6, 10, fol[1])
    for lx in (11, 14, 17, 20, 24, 27, 30, 33, 36):
        c.set(lx, 10, wh[6])
        c.set(lx + 1, 10, crm[6])
    c.rect(40, 10, 43, 10, yel[5])

    # Vertical insulated side panels (x=2..3 and x=44..45)
    c.rect(2, 13, 3, 42, kuro[2])
    c.vline(3, 13, 42, cw[3])
    c.rect(44, 13, 45, 42, kuro[2])
    c.vline(44, 13, 42, cw[2])

    # Deep chilled open cavity (x=4..43, y=13..41)
    c.rect(4, 13, 43, 41, gl[1])
    c.hline(4, 43, 13, kuro[0])
    c.hline(4, 43, 14, crm[6])  # Under-canopy warm LED bar
    for by in (16, 23, 30, 37):
        c.hline(5, 42, by, gl[2])

    # --- Shelf 1 (y=15..20): Triangle Kimbap (삼각김밥) ---
    seals = [red[4], yel[4], org[4], grn[4], pnk[4], red[3], yel[5], org[3]]
    for idx, kx in enumerate(range(5, 42, 5)):
        if kx + 3 > 42:
            break
        c.hline(kx + 1, kx + 2, 16, wh[6])
        c.rect(kx, 17, kx + 3, 19, fol[0])
        c.set(kx, 17, mid[1])
        c.set(kx + 3, 19, kuro[0])
        c.set(kx, 19, wh[5])
        c.vline(kx + 1, 17, 19, seals[idx % len(seals)])
    c.hline(4, 43, 20, wh[5])
    c.hline(4, 43, 21, steel[2])
    for tx in range(6, 41, 6):
        c.hline(tx, tx + 1, 20, yel[4] if tx % 12 == 6 else wh[6])

    # --- Shelf 2 (y=22..27): Triangle Sandwiches & Clear-Box Kimbap Rolls ---
    fillings = [(red[4], fol[4]), (yel[4], pnk[3]), (org[4], fol[5]), (pnk[4], wh[6])]
    for idx, sx in enumerate(range(5, 25, 5)):
        f1, f2 = fillings[idx % len(fillings)]
        c.rect(sx, 23, sx + 3, 26, crm[6])
        c.vline(sx + 1, 23, 26, f1)
        c.vline(sx + 2, 23, 26, f2)
        c.set(sx, 23, wh[6])
    # Right half (x=26..42): Tall double-stacked kimbap rolls & egg-toast boxes!
    for idx, rx in enumerate(range(26, 41, 5)):
        c.rect(rx, 23, rx + 3, 26, kuro[1])
        c.hline(rx, rx + 3, 23, gl[5])      # Clear plastic pack top shine
        c.set(rx + 1, 24, yel[4])           # Sliced kimbap cross-section 1
        c.set(rx + 2, 24, org[4])
        c.set(rx + 1, 25, red[4])           # Sliced kimbap cross-section 2
        c.set(rx + 2, 25, fol[5])
    c.hline(4, 43, 27, wh[5])
    c.hline(4, 43, 28, steel[2])
    for tx in range(7, 42, 7):
        c.hline(tx, tx + 1, 27, red[4] if tx == 21 else yel[5])

    # --- Shelf 3 (y=29..34): Korean Dosirak Bento Trays (도시락) ---
    for idx, bx in enumerate(range(5, 41, 7)):
        tray_col = red[2] if idx % 2 == 0 else kuro[1]
        c.rect(bx, 30, bx + 5, 33, tray_col)
        c.rect(bx + 1, 31, bx + 2, 32, wh[6])
        c.set(bx + 1, 31, wh[5])
        if idx % 3 == 0:
            c.rect(bx + 3, 31, bx + 4, 31, org[4])
            c.rect(bx + 3, 32, bx + 4, 32, red[4])
        elif idx % 3 == 1:
            c.rect(bx + 3, 31, bx + 4, 31, yel[4])
            c.set(bx + 3, 32, fol[4])
            c.set(bx + 4, 32, wd[4])
        else:
            c.rect(bx + 3, 31, bx + 4, 32, org[3])
            c.set(bx + 4, 31, fol[5])
        c.set(bx + 1, 30, gl[6])
    c.hline(4, 43, 34, wh[5])
    c.hline(4, 43, 35, steel[2])
    for tx in range(6, 42, 8):
        c.hline(tx, tx + 2, 34, yel[4])

    # --- Shelf 4 / Deep Well (y=36..41): Salads, Pasta Bowls & Burger Packs ---
    items_w = [
        (5, 9, fol[4], red[4], fol[5]),
        (11, 15, fol[3], yel[4], fol[5]),
        (17, 22, org[4], crm[5], red[4]),
        (24, 29, crm[5], yel[4], fol[4]),
        (31, 36, ced[4], yel[4], red[3]),
        (38, 42, ced[5], fol[4], red[4]),
    ]
    for x0, x1, c_main, c_acc1, c_acc2 in items_w:
        c.rect(x0, 37, x1, 40, gl[4])
        c.rect(x0 + 1, 38, x1 - 1, 40, c_main)
        c.set(x0 + 1, 38, c_acc1)
        c.set(x1 - 1, 39, c_acc2)
        c.hline(x0 + 1, x1 - 1, 37, wh[6])

    # Lower chilled air-return bumper & base (y=42..45)
    c.hline(2, 45, 42, steel[5])
    c.hline(2, 45, 43, grn[3])
    c.rect(2, 44, 45, 45, kuro[2])
    for gx in range(5, 43, 4):
        c.hline(gx, gx + 1, 44, kuro[0])

    c.verify_locked("mo2k-c07-cvs-bento-open")
    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c07-cvs-icecream-frz (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------
def gen_icecream_frz() -> Image.Image:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    blu = P["blue"]
    fol = P["foliage"]
    pnk = P["pink"]
    org = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    wd = P["wood"]
    ced = P["cedar"]
    crm = P["cream"]
    teal = P["teal"]
    nav = P["navy"]

    # Ground contact shadow + caster wheels
    c.rect(2, 30, 46, 31, kuro[0])

    # Strictly vertical chest freezer body x=1..46, y=3..30
    c.outline_box(1, 3, 46, 30, blu[1], cw[4], round_top=True)

    # Deep 3/4 Orthographic Top Plane (y=4..17, 14px deep!) — Horizontal sliding glass top
    c.rect(2, 4, 45, 17, blu[3])
    c.hline(2, 45, 4, blu[5])
    c.vline(2, 4, 17, blu[4])
    c.vline(45, 4, 17, blu[2])

    c.rect(4, 5, 43, 15, cw[3])
    c.rect(5, 6, 42, 14, gl[1])

    # Basket 1 (x=6..13): Melona green melon bars & Strawberry pink bars on sticks
    for py, col, hi in [(7, fol[5], fol[6]), (9, fol[4], fol[5]), (11, pnk[4], pnk[5]), (13, pnk[3], pnk[4])]:
        c.hline(6, 11, py, col)
        c.set(6, py, hi)
        c.set(12, py, ced[5])

    # Basket 2 (x=15..22): Twin Orange/Yellow Popsicles & Soda Blue Ice Bars
    for bx, col1, col2 in [(15, org[4], org[5]), (17, yel[4], yel[5]), (19, gl[5], wh[6]), (21, blu[4], gl[6])]:
        c.vline(bx, 7, 12, col1)
        c.set(bx, 7, col2)
        c.set(bx, 13, ced[5])

    # Basket 3 (x=25..32): Choco Waffle Cones & Red-wrap Ice Cream Sandwiches
    for cy in (7, 10, 13):
        c.hline(26, 28, cy, ced[4])
        c.hline(29, 31, cy, crm[6] if cy != 10 else wd[3])
        if cy < 13:
            c.hline(26, 31, cy + 1, red[3] if cy == 7 else wd[2])

    # Basket 4 (x=34..41): Colorful Ice-Cream Pint Tubs
    pints = [
        (35, 7, red[3], wh[6]),
        (39, 7, teal[4], wd[2]),
        (35, 11, nav[3], yel[4]),
        (39, 11, pnk[3], crm[6]),
    ]
    for px0, py0, lid_c, rim_c in pints:
        c.rect(px0, py0, px0 + 2, py0 + 2, lid_c)
        c.set(px0 + 1, py0 + 1, rim_c)
        c.set(px0, py0, wh[5])

    # Wire basket dividers + Sliding Glass Door center overlap frame & handles
    for wx in (14, 33):
        c.vline(wx, 6, 14, gl[4])
    c.rect(23, 5, 24, 15, cw[4])
    c.vline(23, 5, 15, wh[6])
    c.vline(7, 8, 12, cw[4])
    c.vline(40, 8, 12, cw[4])
    for gx, gy in [(9, 7), (10, 8), (11, 9), (28, 7), (29, 8), (30, 9), (37, 12), (38, 13)]:
        c.set(gx, gy, wh[6])

    # Front rounded blue bumper lip at y=16..17 + eave shadow at y=18
    c.hline(2, 45, 16, blu[5])
    c.hline(3, 44, 16, wh[6])
    c.hline(2, 45, 17, blu[3])
    c.hline(2, 45, 18, cw[1])

    # Front vertical chest wall (y=19..29) with subtle form shading
    c.rect(2, 19, 45, 26, wh[5])
    c.rect(2, 27, 45, 29, cw[4])
    c.hline(2, 45, 19, wh[6])
    c.vline(2, 19, 29, wh[6])
    c.vline(45, 19, 29, cw[2])
    c.hline(2, 45, 29, cw[2])

    # Colorful Konbini Ice Cream Promo Decal Poster (x=13..34, y=20..27)
    c.rect(13, 20, 34, 27, blu[4])
    c.rect(14, 21, 33, 26, gl[6])
    # Cute pixel soft-serve cone on left of poster
    c.hline(17, 18, 22, pnk[4])
    c.hline(16, 19, 23, wh[6])
    c.hline(17, 18, 24, ced[4])
    c.set(17, 25, ced[3])
    # Pixel "ICE" lettering + promo star
    for lx in (22, 24, 25, 27, 28):
        c.vline(lx, 22, 25, blu[2])
    c.set(25, 23, gl[6])
    c.set(28, 23, gl[6])
    c.rect(30, 22, 32, 24, yel[4])
    c.set(31, 23, red[4])

    # Digital temperature LED readout & vent louvers
    c.rect(37, 24, 43, 27, kuro[1])
    c.set(38, 25, teal[5])
    c.set(40, 25, teal[5])
    c.set(41, 26, teal[5])
    for ly in (25, 27):
        c.hline(4, 9, ly, cw[2])

    c.verify_locked("mo2k-c07-cvs-icecream-frz")
    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c07-cvs-ramen-boiler (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------
def gen_ramen_boiler() -> Image.Image:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    red = P["red"]
    org = P["orange"]
    yel = P["yellow"]
    fol = P["foliage"]
    wd = P["wood"]
    ced = P["cedar"]
    teal = P["teal"]
    blu = P["blue"]

    # Ground contact shadow
    c.rect(2, 30, 30, 31, kuro[0])

    # Unified vertical Class A counter base x=1..30, y=9..30 + Rear dispenser tower x=1..22, y=2..10!
    c.outline_box(1, 9, 30, 30, kuro[1], cw[4], round_top=False)
    c.outline_box(1, 2, 22, 10, kuro[1], kuro[2], round_top=True)

    # Rear Dispenser Tower 3/4 Orthographic Top Plane: y=3..6 (5px deep including y=2 border!)
    c.rect(2, 3, 21, 5, steel[4])
    c.hline(2, 21, 3, steel[6])
    c.vline(2, 3, 5, steel[5])
    c.hline(5, 18, 4, steel[3])  # Top seam detail
    c.hline(2, 21, 6, wh[6])     # Crisp 1px front bevel of dispenser tower

    # Dispenser Front Controls & Water Nozzles (x=2..21, y=7..10)
    c.rect(2, 7, 21, 10, kuro[2])
    # Left cooker control module (x=3..10)
    c.rect(3, 7, 10, 9, kuro[1])
    c.set(4, 8, red[4])
    c.set(6, 8, blu[4])
    c.hline(8, 9, 8, teal[5])
    c.set(6, 10, steel[6])       # Chrome hot-water tap 1
    # Right cooker control module (x=12..20)
    c.rect(12, 7, 20, 9, kuro[1])
    c.set(13, 8, red[5])
    c.hline(15, 18, 8, org[4])   # Active orange timer LED
    c.set(16, 10, steel[6])      # Chrome hot-water tap 2

    # Main 3/4 Orthographic Stainless Countertop Plane: y=10..16 (7px deep!)
    c.rect(2, 10, 29, 15, steel[4])
    c.hline(22, 29, 10, steel[5])
    c.vline(2, 10, 15, steel[5])

    # Right Counter Zone (x=23..29): Stacked Foil Ramen Bowls & Wooden Chopstick Bin!
    # Foil/paper bowl stack (x=23..26, y=5..13) with crisp outline
    c.outline_box(22, 5, 26, 13, cw[1], wh[5], round_top=True)
    c.hline(23, 25, 6, wh[6])
    c.hline(23, 25, 8, red[4])
    c.hline(23, 25, 11, red[4])
    # Chopstick holder cup (x=27..29, y=8..14) with bamboo chopsticks!
    c.rect(27, 9, 29, 14, wd[2])
    c.vline(27, 9, 14, wd[4])
    c.vline(27, 5, 8, ced[5])
    c.vline(28, 4, 8, ced[6])
    c.vline(29, 6, 8, ced[4])

    # Left Induction Pad on Counter (x=3..10, y=11..14)
    c.rect(3, 11, 10, 14, kuro[0])
    c.hline(5, 8, 12, red[4])
    c.hline(5, 8, 13, red[3])
    c.set(6, 12, yel[4])

    # Center Induction Pad (x=12..20, y=11..15): Silver Square Foil Bowl Cooking Spicy Ramyun!
    c.rect(12, 11, 20, 15, steel[6])
    c.vline(20, 11, 15, steel[3])
    c.rect(13, 12, 19, 14, red[3])
    c.set(14, 12, yel[4])
    c.set(15, 13, yel[5])
    c.set(17, 12, org[4])
    c.set(16, 13, wh[6])  # Egg white
    c.set(17, 13, yel[4]) # Egg yolk
    c.set(14, 14, fol[5]) # Green onion
    c.set(18, 14, fol[4])

    # Crisp 1px front counter lip bevel at y=16 + overhang shadow at y=17
    c.hline(2, 29, 16, wh[6])
    c.hline(2, 29, 17, kuro[1])

    # Red/Orange Korean Ramyun Banner Fascia (y=18..20)
    c.rect(2, 18, 29, 20, red[3])
    c.hline(2, 29, 18, red[4])
    c.hline(5, 7, 19, yel[5])
    c.set(6, 18, wh[6])
    for tx in (10, 12, 15, 17, 20, 23, 25):
        c.set(tx, 19, wh[6])

    # Lower White Utility Cabinet Front (y=21..29)
    c.rect(2, 21, 29, 29, wh[5])
    c.vline(15, 21, 29, cw[2])
    c.rect(3, 22, 14, 28, cw[4])
    c.hline(3, 14, 22, wh[6])
    c.vline(13, 24, 26, steel[3])
    c.rect(16, 22, 28, 28, cw[4])
    c.hline(16, 28, 22, wh[6])
    c.rect(19, 23, 25, 26, steel[2])
    c.rect(20, 24, 24, 25, kuro[0])
    c.hline(20, 24, 23, steel[5])

    c.verify_locked("mo2k-c07-cvs-ramen-boiler")
    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c07-cvs-hot-steamer (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------
def gen_hot_steamer() -> Image.Image:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    red = P["red"]
    org = P["orange"]
    yel = P["yellow"]
    crm = P["cream"]
    kin = P["kinari"]
    mapl = P["maple"]
    ced = P["cedar"]
    asp = P["asphalt"]
    gl = P["glass"]
    pnk = P["pink"]
    grn = P["green"]

    # Ground contact shadow
    c.rect(3, 30, 29, 31, kuro[0])

    # Strictly vertical Class A winter steamer showcase + base counter: x=2..29, y=2..30
    c.outline_box(2, 2, 29, 30, red[0], red[3], round_top=True)

    # 3/4 Orthographic Crimson Enameled Steamer Roof: y=3..7 (6px deep including y=2!)
    c.rect(3, 3, 28, 6, red[3])
    c.hline(3, 28, 3, red[4])
    c.vline(3, 3, 6, red[4])
    # Sculpted elliptical stainless steam vent cap on roof (x=13..18, y=3..6)
    c.hline(14, 17, 3, steel[6])
    c.rect(13, 4, 18, 5, steel[4])
    c.hline(14, 17, 4, wh[6])
    c.hline(14, 17, 6, red[1])
    # Front 1px bright specular bevel at y=7
    c.hline(3, 28, 7, red[5])
    c.set(4, 7, wh[5])

    # Warm Header Plaque (y=8..9)
    c.rect(3, 8, 28, 9, red[2])
    c.rect(8, 8, 23, 9, yel[4])
    for lx in (10, 12, 15, 17, 19, 21):
        c.set(lx, 8, red[1])
        c.set(lx, 9, red[2])

    # Glowing Warm Amber Glass Steamer Chamber (x=4..27, y=10..21)
    c.vline(3, 10, 21, red[3])
    c.vline(28, 10, 21, red[2])
    c.rect(4, 10, 27, 21, org[3])
    c.hline(4, 27, 10, yel[5])

    # --- Rack 1 (y=11..14): Fluffy White & Golden Hoppang Steamed Buns (호빵) ---
    buns_r1 = [
        (5, wh[6], cw[4]),
        (10, wh[6], cw[4]),
        (16, yel[5], org[4]),
        (21, kin[5], pnk[4]),
    ]
    for bx, top_c, bot_c in buns_r1:
        c.hline(bx + 1, bx + 2, 11, top_c)
        c.rect(bx, 12, bx + 3, 13, top_c)
        c.hline(bx, bx + 3, 13, bot_c)
        if top_c == yel[5]:
            c.set(bx + 1, 11, red[4])
    c.hline(4, 27, 14, steel[5])

    # --- Rack 2 (y=15..17): Plump Steamed Hoppang Buns ---
    buns_r2 = [
        (5, wh[6], cw[4]),
        (10, crm[6], crm[4]),
        (16, wh[6], cw[4]),
        (21, yel[5], org[4]),
    ]
    for bx, top_c, bot_c in buns_r2:
        c.hline(bx + 1, bx + 2, 15, top_c)
        c.hline(bx, bx + 3, 16, bot_c)
        c.set(bx + 1, 16, top_c)
    c.hline(4, 27, 17, steel[5])

    # --- Bottom Stone Drawer (y=18..21): Roasted Sweet Potatoes (군고구마)! ---
    c.rect(4, 18, 27, 21, asp[1])
    for px_s in range(5, 26, 3):
        c.set(px_s, 21, asp[2])
        c.set(px_s + 1, 20, org[2])
    potatoes = [(5, 9), (10, 14), (17, 21), (22, 26)]
    for x0, x1 in potatoes:
        c.rect(x0, 19, x1, 20, mapl[3])
        c.set(x0, 20, mapl[1])
        c.hline(x0 + 1, x1 - 1, 19, yel[5])
        c.set(x0 + 1, 20, org[4])

    # Center glass sliding door seam, tiny handles & specular glints
    c.vline(15, 10, 21, steel[4])
    c.vline(14, 13, 15, wh[6])
    c.vline(16, 13, 15, wh[6])
    c.set(5, 11, wh[6])
    c.set(6, 12, wh[6])
    c.set(25, 15, wh[6])

    # Lower Stainless & Cream Base Counter (y=22..29)
    c.hline(2, 29, 22, steel[5])
    c.rect(3, 23, 28, 29, crm[5])
    c.hline(3, 28, 23, crm[6])
    c.vline(2, 22, 30, kuro[1])
    c.vline(29, 22, 30, kuro[1])
    c.hline(2, 29, 30, kuro[1])
    # Sight-glass water gauge + thermostat dial + cute red Hoppang sticker + kraft bag pocket!
    c.rect(4, 24, 6, 28, steel[2])
    c.vline(5, 25, 27, gl[5])
    c.rect(8, 25, 10, 27, red[3])
    c.set(9, 25, red[5])
    c.set(12, 26, grn[4])
    # Mini red/white hoppang badge (x=14..17, y=24..27)
    c.rect(14, 24, 17, 27, red[3])
    c.hline(15, 16, 25, wh[6])
    c.hline(15, 16, 26, crm[5])
    # Kraft paper pouch pocket (x=19..26, y=24..28)
    c.rect(19, 24, 26, 28, ced[4])
    c.hline(19, 26, 24, ced[6])
    c.hline(19, 26, 26, steel[3])

    c.verify_locked("mo2k-c07-cvs-hot-steamer")
    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c07-cvs-fried-case (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------
def gen_fried_case() -> Image.Image:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    wh = P["white"]
    org = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    ced = P["cedar"]
    wd = P["wood"]
    brk = P["brick"]

    # Ground contact shadow
    c.rect(2, 30, 30, 31, kuro[0])

    # Strictly vertical Class A hot-deli showcase + oak counter: x=1..30, y=3..30
    c.outline_box(1, 3, 30, 30, kuro[1], kuro[2], round_top=True)

    # 3/4 Orthographic Dark-Steel Top Plane: y=4..8 (6px deep including y=3 top border!)
    c.rect(2, 4, 29, 7, kuro[3])
    c.hline(2, 29, 4, steel[4])
    # Top props seated cleanly inside top deck: kraft fried-chicken paper bags + sauce tray!
    c.rect(4, 4, 12, 6, ced[5])
    c.hline(4, 12, 4, ced[6])
    c.hline(5, 10, 5, red[3])
    # Outlined condiment caddy holding red ketchup & yellow mustard bottles (x=19..27, y=2..7)
    c.rect(19, 4, 27, 7, kuro[1])
    c.rect(20, 2, 22, 6, red[2])
    c.vline(21, 3, 6, red[4])
    c.set(21, 2, wh[6])
    c.rect(24, 2, 26, 6, yel[2])
    c.vline(25, 3, 6, yel[5])
    # Crisp 1px front metal bevel at y=8
    c.hline(2, 29, 8, steel[5])

    # Panoramic Warm-Lit Hot-Food Glass Case (x=3..28, y=9..20)
    c.rect(3, 9, 28, 20, wd[1])
    c.hline(3, 28, 9, yel[5])   # Glowing overhead halogen heat lamp
    c.hline(4, 27, 10, org[3])

    # --- Upper Rack (y=11..14): Crispy Golden Fried Chicken Drumsticks & Skewers ---
    for dx in (4, 10, 16):
        c.rect(dx, 11, dx + 2, 13, org[4])
        c.set(dx, 11, yel[5])             # Crispy golden batter highlight
        c.set(dx + 1, 11, yel[4])
        c.set(dx + 2, 13, org[2])
        c.set(dx + 3, 12, org[3])         # Drumstick knuckle
        c.set(dx + 4, 12, wh[6])          # White bone tip / paper frill!
    for sy in (11, 13):
        c.hline(22, 26, sy, org[4])
        c.set(23, sy, red[4])
        c.set(25, sy, yel[5])
        c.set(27, sy, ced[6])
    c.hline(3, 28, 14, steel[4])
    for tx in (5, 12, 19, 24):
        c.hline(tx, tx + 1, 14, yel[4])

    # --- Lower Rack (y=15..19): Corn Dogs (핫도그) & Sausage Hot-Bars (핫바) ---
    for cx in (4, 10, 16):
        c.rect(cx, 16, cx + 3, 18, org[4])
        c.hline(cx, cx + 2, 16, yel[4])
        c.set(cx + 1, 17, red[4])         # Ketchup zigzag
        c.set(cx + 2, 17, yel[5])         # Mustard zigzag
        c.set(cx + 3, 18, org[2])
        c.set(cx + 4, 17, ced[6])         # Wooden stick
    c.rect(22, 16, 26, 17, brk[4])
    c.rect(22, 18, 26, 18, brk[3])
    c.set(23, 16, brk[5])
    c.set(27, 17, ced[6])
    c.hline(3, 28, 19, steel[4])
    for tx in (6, 14, 22):
        c.hline(tx, tx + 1, 19, red[4] if tx == 14 else yel[4])
    c.hline(2, 29, 20, kuro[2])

    # Glass corner specular glints
    c.set(4, 10, wh[6])
    c.set(5, 11, wh[6])
    c.set(26, 15, wh[6])

    # Lower Warm Oak & Matte-Black Counter Base (y=21..29)
    c.hline(2, 29, 21, ced[6])
    c.rect(2, 22, 29, 29, ced[4])
    for wx in range(6, 28, 4):
        c.vline(wx, 22, 29, ced[3])
        c.vline(wx + 1, 22, 29, ced[5])
    c.rect(3, 23, 8, 28, kuro[1])
    c.rect(4, 24, 6, 27, wh[6])
    c.vline(7, 24, 27, steel[5])
    c.rect(19, 24, 26, 27, red[3])
    c.hline(20, 25, 25, yel[5])
    c.hline(21, 24, 26, wh[6])

    c.verify_locked("mo2k-c07-cvs-fried-case")
    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c07-cvs-coffee-mach (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------
def gen_coffee_mach() -> Image.Image:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    wh = P["white"]
    gl = P["glass"]
    wd = P["wood"]
    dwd = P["darkwood"]
    ced = P["cedar"]
    org = P["orange"]
    yel = P["yellow"]
    grn = P["green"]
    nav = P["navy"]

    # Ground contact shadow
    c.rect(3, 30, 29, 31, kuro[0])

    # Unified vertical Class A espresso & cup station body: x=2..29, y=5..30
    c.outline_box(2, 5, 29, 30, kuro[0], kuro[2], round_top=True)

    # 3/4 Orthographic Matte-Black Top Deck: y=6..10 (6px deep including y=5 top border!)
    c.rect(3, 6, 28, 9, kuro[3])
    c.hline(3, 28, 6, kuro[4])
    c.hline(3, 28, 10, steel[5])  # Crisp brushed-steel front lip bevel at y=10

    # Two Clear Cylindrical Coffee Bean Hoppers rising from left/center top deck (y=1..8)
    for hx in (5, 12):
        c.hline(hx + 1, hx + 3, 1, kuro[1])
        c.hline(hx, hx + 4, 2, kuro[3])
        c.rect(hx, 3, hx + 4, 8, dwd[3])
        c.vline(hx, 3, 8, gl[5])
        c.vline(hx + 4, 3, 8, kuro[1])
        c.set(hx + 1, 4, gl[6])
        c.set(hx + 2, 5, wd[4])
        c.set(hx + 3, 6, wd[3])
        c.hline(hx, hx + 4, 8, steel[3])

    # Cup Turret Stacks rising from right side of top deck (x=20..27, y=2..9)
    c.outline_box(20, 2, 23, 9, kuro[1], wh[5], round_top=True)
    c.vline(21, 3, 8, wh[6])
    c.hline(21, 22, 5, ced[4])
    c.hline(21, 22, 7, ced[4])
    c.outline_box(24, 3, 27, 9, kuro[0], kuro[2], round_top=True)
    c.hline(25, 26, 4, yel[4])
    c.hline(25, 26, 7, yel[4])

    # Upper Espresso Machine Front + Organizer (y=11..21)
    c.rect(3, 11, 19, 21, kuro[1])
    c.vline(3, 11, 21, kuro[2])
    # Touchscreen Menu Panel (x=6..16, y=11..14)
    c.rect(6, 11, 16, 14, nav[1])
    c.hline(6, 16, 11, steel[3])
    c.rect(7, 12, 8, 13, org[4])
    c.rect(10, 12, 11, 13, ced[6])
    c.rect(13, 12, 14, 13, gl[5])
    # Recessed Dispensing Alcove (x=5..17, y=15..20)
    c.rect(5, 15, 17, 20, kuro[0])
    c.rect(9, 15, 13, 16, steel[5])
    c.set(10, 15, wh[6])
    # Dual espresso crema stream pouring into white cup!
    c.set(10, 17, org[4])
    c.set(12, 17, wd[4])
    c.set(7, 15, org[4])
    c.set(15, 15, org[4])
    c.rect(10, 18, 12, 20, wh[6])
    c.hline(10, 12, 19, ced[4])
    c.hline(4, 18, 21, steel[4])
    for gx in range(5, 18, 2):
        c.set(gx, 21, steel[2])

    # Right Side Built-in Lid / Straw / Napkin Organizer (x=20..28, y=11..21)
    c.rect(20, 11, 28, 21, wd[2])
    c.vline(20, 11, 21, wd[4])
    c.rect(21, 12, 24, 16, kuro[1])
    c.hline(21, 24, 13, kuro[3])
    c.hline(21, 24, 15, kuro[3])
    c.vline(25, 12, 16, grn[4])
    c.vline(26, 13, 16, grn[5])
    c.vline(27, 13, 16, ced[5])
    c.rect(21, 18, 27, 20, kuro[1])
    c.rect(22, 18, 24, 20, wh[5])
    c.rect(25, 19, 26, 20, yel[4])

    # Lower Walnut & Matte-Black Cabinet Base (y=22..29)
    c.hline(3, 28, 22, ced[5])
    c.rect(3, 23, 28, 29, kuro[1])
    c.rect(5, 24, 26, 28, wd[3])
    c.hline(5, 26, 24, wd[4])
    c.rect(8, 25, 15, 27, kuro[1])
    for lx in (9, 11, 13, 14):
        c.set(lx, 26, yel[4])
    c.rect(19, 25, 24, 27, steel[2])
    c.hline(20, 23, 26, kuro[0])

    c.verify_locked("mo2k-c07-cvs-coffee-mach")
    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c07-cvs-icecup-frz (16x48, 1x3, Class A)
# ---------------------------------------------------------------------------
def gen_icecup_frz() -> Image.Image:
    c = Canvas(16, 48)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    blu = P["blue"]
    teal = P["teal"]
    pnk = P["pink"]

    # Ground contact shadow
    c.rect(2, 46, 14, 47, kuro[0])

    # Strictly vertical slim freezer silhouette: x=1..14, y=2..46
    c.outline_box(1, 2, 14, 46, blu[1], cw[4], round_top=True)

    # 3/4 Orthographic Icy-White & Blue Roof: y=3..7 (6px deep including y=2!)
    c.rect(2, 3, 13, 6, cw[4])
    c.hline(2, 13, 3, wh[6])
    c.rect(4, 4, 11, 5, cw[2])
    c.hline(5, 10, 4, blu[2])
    c.hline(2, 13, 7, wh[6])

    # Glowing Icy-Blue "ICE CUP" Header Sign (y=8..11) + eave shadow y=12
    c.rect(2, 8, 13, 11, blu[3])
    c.hline(3, 12, 8, blu[4])
    c.rect(3, 9, 4, 10, gl[6])
    c.set(3, 9, wh[6])
    for lx in (6, 8, 9, 11, 12):
        c.vline(lx, 9, 10, wh[6])
    c.set(9, 10, blu[3])
    c.hline(2, 13, 12, blu[1])

    # Tall Slim Frosted-Glass Door (x=2..13, y=13..41) with crisp inner gasket contrast
    c.rect(2, 13, 13, 41, cw[4])
    c.vline(2, 13, 41, wh[5])
    c.rect(3, 14, 12, 40, gl[2])
    c.hline(3, 12, 14, wh[6])

    # 5 Stacked Wire Racks packed floor-to-ceiling with Clear Sealed Ice Cups (얼음컵)
    shelf_rows = [
        (15, blu[4], blu[4]),
        (20, teal[4], blu[4]),
        (25, blu[4], teal[4]),
        (30, pnk[4], pnk[4]),
        (35, blu[4], teal[4]),
    ]
    for y_top, lid_l, lid_r in shelf_rows:
        for cx, lid_col in [(4, lid_l), (8, lid_r)]:
            c.hline(cx, cx + 2, y_top, lid_col)
            c.set(cx, y_top, wh[6])
            c.rect(cx, y_top + 1, cx + 2, y_top + 3, gl[5])
            c.set(cx, y_top + 1, wh[6])
            c.set(cx + 1, y_top + 2, wh[6])
            c.set(cx + 2, y_top + 3, gl[4])  # 3D cup bottom-right ice shading
        c.hline(3, 12, y_top + 4, wh[5])

    # Chrome handle on right door frame
    c.vline(13, 24, 29, wh[6])
    c.set(13, 30, steel[3])

    # Lower Compressor Base Grille (y=42..45)
    c.rect(2, 42, 13, 45, cw[3])
    c.hline(2, 13, 42, wh[5])
    for gy in (43, 45):
        c.hline(4, 11, gy, blu[1])

    c.verify_locked("mo2k-c07-cvs-icecup-frz")
    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c07-cvs-micro-station (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------
def gen_micro_station() -> Image.Image:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    org = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    blu = P["blue"]
    grn = P["green"]
    teal = P["teal"]
    ced = P["cedar"]

    # Ground contact shadow
    c.rect(2, 30, 30, 31, kuro[0])

    # Strictly vertical Class A convenience-store heating & hot-water utility cabinet: x=1..30, y=2..30
    c.outline_box(1, 2, 30, 30, cw[0], cw[4], round_top=True)

    # 3/4 Orthographic White Laminate Top Deck: y=3..7 (6px deep including y=2!)
    c.rect(2, 3, 29, 6, cw[4])
    c.hline(2, 29, 3, wh[6])
    c.vline(2, 3, 6, wh[5])
    # Top utility props: crisp blue-trimmed tissue box (left) & kraft cup-sleeve caddy (right)
    c.rect(4, 4, 11, 5, blu[3])
    c.hline(5, 10, 4, blu[4])
    c.hline(6, 9, 3, wh[6])    # Popped white tissue
    c.rect(20, 3, 26, 5, ced[3])
    c.hline(21, 25, 3, ced[6])
    c.hline(21, 25, 4, ced[5])
    # Crisp 1px front bevel at y=7 + eave shadow at y=8
    c.hline(2, 29, 7, wh[6])
    c.hline(2, 29, 8, cw[1])

    # recessed dark cubby backing so both white microwaves & steel dispenser pop in 3D!
    c.rect(2, 9, 29, 21, cw[1])
    c.vline(19, 9, 21, cw[3])

    # --- Left Bay (x=3..18, y=9..21): Stacked Dual White Commercial Microwaves ---
    for mi, my0 in enumerate([9, 16]):
        c.rect(3, my0, 18, my0 + 5, wh[6])
        c.hline(3, 18, my0 + 5, cw[3])
        c.vline(18, my0, my0 + 5, cw[3])
        if mi == 0:
            c.rect(4, my0 + 1, 13, my0 + 4, kuro[1])
            c.rect(5, my0 + 2, 12, my0 + 3, org[4])
            c.hline(6, 10, my0 + 2, yel[5])
            c.set(8, my0 + 3, red[3])
        else:
            c.rect(4, my0 + 1, 13, my0 + 4, kuro[1])
            c.rect(5, my0 + 2, 12, my0 + 3, kuro[0])
            c.set(5, my0 + 2, gl[5])
            c.set(6, my0 + 3, gl[4])
        c.vline(14, my0 + 1, my0 + 4, steel[4])
        c.rect(15, my0 + 1, 17, my0 + 4, cw[3])
        c.hline(15, 17, my0 + 1, teal[5] if mi == 0 else grn[4])
        c.set(16, my0 + 3, wh[6])
        c.set(16, my0 + 4, org[4])
    c.hline(2, 18, 15, cw[2])

    # --- Right Bay (x=20..28, y=9..21): Stainless Hot-Water Dispenser (온수기) ---
    c.rect(20, 9, 28, 21, steel[4])
    c.vline(20, 9, 21, steel[5])
    c.rect(21, 10, 27, 12, kuro[1])
    c.hline(22, 24, 11, red[4])
    c.set(26, 11, grn[4])
    c.rect(21, 14, 27, 20, kuro[1])
    c.rect(22, 14, 23, 15, red[4])
    c.set(22, 16, steel[6])
    c.rect(25, 14, 26, 15, blu[4])
    c.set(25, 16, steel[6])
    c.rect(22, 18, 24, 20, wh[6])
    c.hline(22, 24, 19, red[4])
    c.hline(20, 28, 21, steel[5])
    c.hline(2, 29, 22, wh[6])

    # --- Lower Base (y=23..29): Integrated Recycling & Trash Chute Cabinet ---
    c.rect(2, 23, 29, 29, cw[3])
    c.hline(2, 29, 23, cw[4])
    c.vline(18, 23, 29, cw[1])
    c.rect(4, 24, 16, 27, kuro[1])
    c.hline(4, 16, 24, steel[4])
    c.rect(5, 25, 15, 26, kuro[0])
    c.hline(8, 12, 28, grn[3])
    c.rect(21, 24, 26, 26, kuro[1])
    c.hline(22, 25, 25, kuro[0])
    c.hline(22, 25, 28, org[4])

    c.verify_locked("mo2k-c07-cvs-micro-station")
    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c07-cvs-window-bar (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------
def gen_window_bar() -> Image.Image:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    ced = P["cedar"]
    fwd = P["floorwood"]
    wd = P["wood"]
    red = P["red"]
    org = P["orange"]
    yel = P["yellow"]
    fol = P["foliage"]
    grn = P["green"]

    # Ground contact shadow under left/right counter legs & under both stools
    c.rect(2, 29, 7, 30, kuro[0])
    c.rect(41, 29, 46, 30, kuro[0])
    c.rect(10, 30, 20, 31, kuro[0])
    c.rect(28, 30, 38, 31, kuro[0])
    c.hline(6, 42, 28, P["asphalt"][1])

    # 3/4 Orthographic Honey-Oak Countertop Plane: x=2..45, y=5..12 (8px deep!)
    c.outline_box(2, 5, 45, 13, wd[2], ced[5], round_top=True)
    c.hline(3, 44, 6, ced[6])
    c.vline(3, 6, 11, ced[6])
    for gy, gx0, gx1 in [(8, 5, 18), (8, 25, 41), (10, 10, 34)]:
        c.hline(gx0, gx1, gy, ced[4])
    c.hline(3, 44, 11, ced[4])
    c.hline(3, 44, 12, ced[6])   # Crisp 1px front tabletop bevel
    c.hline(2, 45, 13, fwd[2])   # Warm oak front thickness apron
    c.hline(3, 44, 14, kuro[1])  # Overhang eave shadow

    # White Modern Steel Vertical Side Leg Panels (x=2..5 and x=42..45, y=14..29)
    for lx0 in (2, 42):
        c.rect(lx0, 14, lx0 + 3, 29, cw[1])
        c.rect(lx0 + 1, 14, lx0 + 2, 28, wh[5])
        c.vline(lx0 + 1, 14, 28, wh[6])

    # White Modesty Front Panel & Green USB/AC Charging Bar under counter (x=6..41, y=15..24)
    c.rect(6, 15, 41, 24, cw[3])
    c.hline(6, 41, 15, cw[1])
    c.hline(6, 41, 24, cw[1])
    c.hline(8, 39, 16, grn[3])
    for ox in (12, 23, 34):
        c.hline(ox, ox + 1, 16, wh[6])
        c.set(ox, 17, kuro[1])

    # --- Convenience-Store Meal Props on the 3/4 Oak Tabletop (y=3..11) ---
    # Seat 1 Meal (Left, x=9..21): Cup Ramen + Chopsticks, Triangle Kimbap, Banana Milk!
    c.hline(9, 14, 4, ced[6])
    c.rect(10, 5, 13, 9, wh[6])
    c.hline(10, 13, 6, red[4])
    c.hline(10, 13, 7, red[3])
    c.set(11, 5, org[4])
    # Triangle Kimbap
    c.hline(16, 17, 7, wh[6])
    c.rect(15, 8, 18, 10, fol[0])
    c.vline(16, 8, 10, red[4])
    # Korean Yellow Banana Milk bottle
    c.set(21, 4, grn[4])
    c.hline(20, 21, 5, red[4])
    c.rect(20, 6, 21, 9, yel[4])
    c.set(20, 7, yel[5])

    # Seat 2 Meal (Right, x=29..42): Iced Coffee Cup, Smartphone, Napkin Dispenser
    c.set(31, 3, grn[4])
    c.set(31, 4, grn[5])
    c.hline(29, 32, 5, gl[6])
    c.rect(29, 6, 32, 9, wd[2])
    c.vline(29, 6, 9, gl[5])
    c.set(31, 7, ced[5])
    c.rect(34, 8, 36, 10, kuro[1])
    c.set(35, 9, gl[5])
    c.rect(39, 6, 42, 9, steel[4])
    c.hline(40, 41, 5, wh[6])
    c.vline(39, 6, 9, wh[5])

    # --- 2 High Bar Stools tucked in front (x=10..19 and x=28..37, y=16..30) ---
    # Proper 5px 3/4 honey-oak cushioned seat top (y=16..20) + 1px rim (y=21) + depth-offset legs!
    for sx0 in (10, 28):
        sx1 = sx0 + 9
        # Cast shadow of stool onto counter modesty panel behind it
        c.rect(sx0 + 1, 18, sx1 + 1, 24, cw[2])
        # 5px 3/4 seat top surface (y=16..20)
        c.hline(sx0 + 1, sx1 - 1, 16, wd[2])
        c.rect(sx0 + 1, 17, sx1 - 1, 19, ced[5])
        c.hline(sx0 + 1, sx1 - 1, 17, ced[6])
        c.vline(sx0, 17, 20, wd[1])
        c.vline(sx1, 17, 20, wd[1])
        c.hline(sx0 + 1, sx1 - 1, 20, fwd[3])  # Front bevel of wood seat
        c.hline(sx0 + 1, sx1 - 1, 21, kuro[1]) # Dark steel under-seat frame
        # Back legs (recessed & darker, reaching y=28)
        c.vline(sx0 + 3, 22, 28, kuro[2])
        c.vline(sx1 - 3, 22, 28, kuro[2])
        # Front legs (matte dark-steel with highlight, reaching y=30)
        c.vline(sx0 + 1, 22, 30, steel[2])
        c.vline(sx0 + 2, 22, 30, kuro[1])
        c.vline(sx1 - 2, 22, 30, steel[2])
        c.vline(sx1 - 1, 22, 30, kuro[1])
        # Chrome footrest bar at y=26
        c.hline(sx0 + 2, sx1 - 2, 26, steel[5])

    c.verify_locked("mo2k-c07-cvs-window-bar")
    return c.img


# ---------------------------------------------------------------------------
# Batch Builder & 4x Labeled QA Contact Sheet
# ---------------------------------------------------------------------------
SPECS = [
    ("mo2k-c07-cvs-drink-cooler", "3x3 (48x48) Drink Cooler", gen_drink_cooler),
    ("mo2k-c07-cvs-bento-open", "3x3 (48x48) Bento Open Case", gen_bento_open),
    ("mo2k-c07-cvs-icecream-frz", "3x2 (48x32) Ice Cream Freezer", gen_icecream_frz),
    ("mo2k-c07-cvs-ramen-boiler", "2x2 (32x32) Ramen Boiler", gen_ramen_boiler),
    ("mo2k-c07-cvs-hot-steamer", "2x2 (32x32) Hoppang Steamer", gen_hot_steamer),
    ("mo2k-c07-cvs-fried-case", "2x2 (32x32) Fried Warmer", gen_fried_case),
    ("mo2k-c07-cvs-coffee-mach", "2x2 (32x32) Coffee Machine", gen_coffee_mach),
    ("mo2k-c07-cvs-icecup-frz", "1x3 (16x48) Ice Cup Freezer", gen_icecup_frz),
    ("mo2k-c07-cvs-micro-station", "2x2 (32x32) Microwave Station", gen_micro_station),
    ("mo2k-c07-cvs-window-bar", "3x2 (48x32) Window Eating Bar", gen_window_bar),
]


def build_preview_4x(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 286
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 48, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c07_b01 (CVS Cold/Frozen/Hot-Food 10) | 4x + 1x QA Sheet | fable-city.json locked",
        fill=(240, 238, 232, 255),
        font=font,
    )

    for idx, (item_id, label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6], fill=(48, 50, 66, 255), outline=(84, 88, 110, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ox = cx + (cell_w - up.width) // 2
        oy = cy + 14 + (196 - up.height) // 2

        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                chk = (60, 63, 80, 255) if ((gx // 16) + (gy // 16)) % 2 == 0 else (52, 55, 70, 255)
                draw.rectangle([ox + gx, oy + gy, ox + min(up.width, gx + 16) - 1, oy + min(up.height, gy + 16) - 1], fill=chk)

        sheet.alpha_composite(up, (ox, oy))

        # Dedicated bottom footer strip with non-overlapping 1x preview box on right!
        tx1 = cx + cell_w - img.width - 14
        ty1 = cy + cell_h - max(48, img.height) - 10
        draw.rectangle([tx1 - 2, ty1 - 2, tx1 + img.width + 1, ty1 + img.height + 1], fill=(38, 40, 54, 255), outline=(72, 76, 96, 255))
        sheet.alpha_composite(img, (tx1, ty1))

        short_id = item_id.replace("mo2k-c07-", "")
        draw.text((cx + 12, cy + cell_h - 42), short_id, fill=(248, 236, 160, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 26), label, fill=(200, 208, 220, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for item_id, label, fn in SPECS:
        img = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, label, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
