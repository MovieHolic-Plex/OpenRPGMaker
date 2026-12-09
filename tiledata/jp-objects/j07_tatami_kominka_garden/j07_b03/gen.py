#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J07 Tatami, Kominka & Japanese Garden — Batch j07_b03
(도코노마·서예·다도·화과자 10종)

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

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    out = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / max(rx, 0.5)
                        ndy = (ny - cy) / max(ry, 0.5)
                        if ndx * ndx + ndy * ndy > 1.0:
                            out = True
                            break
                    if out:
                        self.set(x, y, c)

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


def _draw_wood_top_plane(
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
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.65) else md
                if (y - y1) % 2 == 1 and ((x + y * 5) % 7 in (0, 1)):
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
# 1. jp-j07-tokonoma-alcove (64x48, 4x3, Class A)
# Raised polished dark-wood tokonoma alcove frame with natural cedar pillar,
# landscape ink hanging scroll on plaster back wall, bronze ikebana vase with
# red camellia and wooden incense box.
# ==============================================================================
def gen_tokonoma_alcove() -> None:
    c = Canvas(64, 48)
    sh = P["kuro"][1]

    # Floor contact shadow below raised tokonoma dais
    c.fill_rect(4, 44, 61, 46, sh)
    c.hline(5, 60, 47, sh)

    dw_out = P["darkwood"][0]
    dw_1 = P["darkwood"][1]
    dw_2 = P["darkwood"][2]
    dw_3 = P["darkwood"][3]
    dw_4 = P["darkwood"][4]
    dw_5 = P["darkwood"][5]

    # --- 1. Upper Tokonoma Timber Header / Ceiling Crown (x=2..61, y=2..9, Class A 6px top) ---
    _draw_wood_top_plane(
        c, 2, 2, 61, 9,
        dw_out, dw_2, dw_4, dw_5, P["wood"][5], dw_1,
    )

    # --- 2. Juraku Earth-Plaster Recessed Back Wall (x=10..56, y=10..32) ---
    pl_sh = P["stone"][3]
    pl_dk = P["cream"][2]
    pl_md = P["cream"][3]
    pl_lt = P["cream"][4]
    pl_hi = P["cream"][5]

    for y in range(10, 33):
        for x in range(10, 57):
            if y == 10 or y == 11 or x == 10 or x == 11:
                col = pl_sh if (y == 10 or x == 10) else pl_dk
            else:
                col = pl_hi if (x + y < 52) else pl_lt
                # Subtle textured sand-plaster stippling
                if (x * 7 + y * 13) % 17 == 0:
                    col = pl_md
                elif (x * 11 + y * 5) % 19 == 0 and col == pl_lt:
                    col = pl_hi
            c.set(x, y, col)

    # Upper recessed otoshigake transom beam spanning between left & right posts (x=10..56, y=9..11)
    c.hline(10, 56, 9, dw_out)
    c.hline(10, 56, 10, dw_4)
    c.hline(10, 56, 11, dw_out)
    c.hline(11, 56, 12, pl_dk)  # cast shadow of transom beam onto plaster wall

    # Right square architectural frame pillar (x=56..60, y=9..44)
    for y in range(9, 45):
        c.set(56, y, dw_out)
        c.set(57, y, dw_4 if y % 6 != 0 else dw_3)
        c.set(58, y, dw_3)
        c.set(59, y, dw_2)
        c.set(60, y, dw_out)

    # --- 3. Raised Polished Dark-Wood Tokonoma Dais (Toko-Ita & Toko-Gamachi, x=3..60, y=32..44) ---
    # Deep 8px 3/4 glossy urushi-mahogany platform floor (x=10..56, y=32..39)
    lac_dk = P["darkwood"][1]
    lac_md = P["darkwood"][2]
    lac_warm = P["cha"][2]
    lac_lt = P["cha"][3]
    lac_hi = P["cha"][4]
    lac_gleam = P["cha"][5]

    c.hline(10, 56, 32, dw_out)
    for y in range(33, 40):
        for x in range(10, 56):
            # Smooth glossy diagonal mirror-lacquer sheen across the tokonoma deck
            diag = (x - 10) + (y - 33) * 3
            if diag in (10, 11, 12, 26, 27):
                col = lac_hi
            elif diag in (13, 14, 24, 25, 28):
                col = lac_lt
            elif x < 13 or y == 33:
                col = lac_dk
            elif (x + y * 2) % 9 == 0:
                col = lac_warm
            else:
                col = lac_md
            c.set(x, y, col)
    # Bright specular highlight streak on polished wood deck
    c.hline(19, 23, 35, lac_gleam)
    c.hline(16, 19, 36, lac_gleam)

    # Heavy Front Toko-Gamachi Beam (x=9..60, y=40..44, 5px thick structural front sill)
    c.hline(9, 60, 40, lac_gleam)  # crisp 1px front bevel highlight
    c.set(9, 40, dw_out)
    c.set(60, 40, dw_out)
    for y in range(41, 44):
        for x in range(10, 60):
            col = dw_3 if y == 41 else (dw_2 if y == 42 else dw_1)
            if (x + y * 3) % 8 == 0 and y == 42:
                col = lac_warm
            c.set(x, y, col)
        c.set(9, y, dw_out)
        c.set(60, y, dw_out)
    c.hline(3, 60, 44, dw_out)

    # --- 4. Iconic Natural Gnarled Peeled Cedar Pillar (Toko-Bashira, x=3..9, y=9..44) ---
    cd_out = P["cedar"][0]
    cd_dk = P["cedar"][1]
    cd_md = P["cedar"][3]
    cd_lt = P["cedar"][4]
    cd_hi = P["cedar"][5]
    cd_gleam = P["cedar"][6]

    for y in range(9, 44):
        # Slight organic wave in peeled log contour (subtle knot bulges at y=17..19 and y=30..32)
        wobble = 1 if y in (18, 31) else 0
        x_left = 3
        x_right = 9 + wobble
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                c.set(x, y, cd_out)
            elif x == x_left + 1:
                c.set(x, y, cd_hi if y % 7 != 0 else cd_gleam)
            elif x == x_left + 2:
                c.set(x, y, cd_gleam if y % 5 != 0 else cd_hi)
            elif x == x_left + 3:
                c.set(x, y, cd_lt)
            elif x == x_left + 4:
                c.set(x, y, cd_md)
            else:
                c.set(x, y, cd_dk)

    # Natural cedar wood knots & vertical grain grooves on toko-bashira
    for kx, ky in ((6, 16), (5, 25), (7, 34), (6, 40)):
        c.set(kx, ky, cd_dk)
        c.set(kx, ky + 1, cd_md)
        c.set(kx - 1, ky, cd_hi)

    # --- 5. Landscape Sumi-e Hanging Scroll (Kakejiku) on Back Plaster Wall (x=16..34, y=12..31) ---
    # Wall cast shadow right/below scroll
    c.vline(35, 14, 31, pl_sh)
    c.hline(17, 35, 31, pl_sh)

    # Hanging nail & V-cord at top center (x=25, y=12..13)
    c.set(25, 12, P["yellow"][4])
    c.set(23, 13, P["straw"][2])
    c.set(24, 12, P["straw"][2])
    c.set(26, 12, P["straw"][2])
    c.set(27, 13, P["straw"][2])

    # Top wooden suspension rod (x=16..34, y=13)
    c.hline(16, 34, 13, dw_2)
    c.set(15, 13, P["cream"][6])
    c.set(35, 13, P["cream"][6])

    # Celadon-sage silk brocade mounting (x=17..33, y=14..29)
    mt_dk = P["midori"][3]
    mt_md = P["midori"][4]
    mt_lt = P["midori"][5]
    c.fill_rect(17, 14, 33, 29, mt_lt)
    c.vline(17, 14, 29, mt_dk)
    c.vline(33, 14, 29, mt_dk)
    # Gold ichimonji trim bars above and below painting
    c.hline(18, 32, 15, P["yellow"][3])
    c.hline(18, 32, 28, P["yellow"][3])

    # Inner cream washi landscape painting (x=19..31, y=16..27)
    c.fill_rect(19, 16, 31, 27, P["cream"][6])
    c.hline(19, 31, 16, P["cream"][5])

    # Distant misty blue-grey mountain peak (x=23..30, y=17..22)
    c.hline(26, 27, 17, P["ibushi"][4])
    c.hline(25, 28, 18, P["ibushi"][4])
    c.hline(24, 29, 19, P["ibushi"][5])
    c.hline(23, 30, 20, P["ibushi"][5])
    c.hline(20, 30, 21, P["cream"][5])  # floating valley mist band!

    # Craggy dark sumi-ink foreground mountain & cascading white waterfall (x=19..28, y=20..27)
    c.hline(21, 22, 20, P["kuro"][2])
    c.hline(20, 24, 21, P["kuro"][2])
    c.hline(19, 25, 22, P["kuro"][1])
    c.hline(19, 26, 23, P["kuro"][2])
    c.hline(19, 24, 24, P["kuro"][3])
    # Cascading narrow white waterfall thread down cliff
    c.vline(23, 21, 25, P["white"][6])
    c.hline(22, 25, 26, P["coolwhite"][5])
    # Tiny dark ink pine silhouette jutting right at (26..29, 23..25)
    c.hline(26, 28, 23, P["ink"][0])
    c.hline(27, 29, 24, P["kuro"][1])
    c.set(26, 25, dw_2)
    # Tiny red vermilion artist hanko seal in lower-right of canvas
    c.set(30, 25, P["red"][3])
    c.set(30, 26, P["red"][4])

    # Bottom heavy wooden jiku roller bar & ivory end-knobs (x=15..35, y=30)
    c.hline(16, 34, 30, dw_out)
    c.hline(17, 33, 29, dw_3)
    c.set(15, 30, P["cream"][5])
    c.set(16, 30, P["white"][6])
    c.set(34, 30, P["cream"][5])
    c.set(35, 30, P["cream"][3])

    # --- 6. Bronze Ikebana Vase with Red Camellia on Wooden Kaita Board (x=38..49, y=20..38) ---
    # Thin wooden kaita flower base-board on the polished dais (x=38..49, y=36..38)
    c.hline(38, 49, 36, P["cedar"][4])
    c.hline(38, 49, 37, dw_3)
    c.hline(38, 49, 38, dw_out)
    c.set(38, 36, dw_out)
    c.set(49, 36, dw_out)

    # Patinated dark-bronze bulbous vase (x=41..46, y=27..36)
    bz_out = P["kuro"][0]
    bz_dk = P["cha"][1]
    bz_md = P["cha"][2]
    bz_lt = P["cha"][4]
    bz_pat = P["midori"][2]  # subtle antique bronze patina undertone

    # Slender neck & 3/4 flared bronze rim (x=42..45, y=27..29)
    c.hline(42, 45, 27, bz_lt)
    c.set(43, 27, P["yellow"][3])
    c.hline(42, 45, 28, bz_md)
    c.hline(42, 45, 29, bz_dk)
    # Bulbous bronze body (x=41..46, y=30..35) + foot y=36
    for y in range(30, 36):
        inset = 1 if y == 35 else 0
        for x in range(41 + inset, 47 - inset):
            if x == 41 + inset or x == 46 - inset:
                c.set(x, y, bz_out)
            elif x == 42:
                c.set(x, y, bz_lt if y <= 32 else bz_md)
            elif x == 43 and y in (31, 32):
                c.set(x, y, P["cha"][5])  # warm bronze specular gleam
            elif x == 44 and y == 33:
                c.set(x, y, bz_pat)
            else:
                c.set(x, y, bz_dk)
    c.hline(42, 45, 36, bz_out)

    # Graceful Ikebana Camellia (Tsubaki) Branch & Red Blossoms (x=38..49, y=19..27)
    # Woody dark stem arching up-right and left
    c.line(43, 27, 45, 21, dw_2)
    c.line(43, 26, 40, 23, dw_2)

    # Glossy dark-green camellia leaves
    leaves = [
        (39, 24, P["foliage"][2]), (40, 24, P["foliage"][3]), (38, 25, P["foliage"][1]),
        (41, 25, P["foliage"][4]), (45, 25, P["foliage"][2]), (46, 25, P["foliage"][3]),
        (47, 24, P["foliage"][1]), (44, 21, P["foliage"][3]), (43, 20, P["foliage"][4]),
        (47, 21, P["foliage"][2]),
    ]
    for lx, ly, lcol in leaves:
        c.set(lx, ly, lcol)

    # Main blooming crimson camellia flower (x=40..43, y=21..24)
    c.fill_rect(40, 22, 43, 24, P["red"][3])
    c.hline(41, 42, 21, P["red"][4])
    c.set(40, 22, P["red"][4])
    c.set(43, 24, P["red"][1])
    c.set(41, 23, P["yellow"][4])  # bright golden stamen heart!
    c.set(42, 23, P["red"][2])

    # Upper-right half-open red camellia bud (x=45..47, y=19..21)
    c.fill_rect(45, 19, 46, 20, P["red"][3])
    c.set(45, 19, P["red"][4])
    c.set(46, 20, P["red"][2])

    # --- 7. Carved Wooden/Lacquer Incense Box (Kogo) on Right of Dais (x=50..54, y=33..37) ---
    # Contact shadow on deck
    c.hline(50, 55, 38, dw_out)
    # 3/4 Top lid (y=33..35) with golden maki-e floral dot + front face (y=36..37)
    c.fill_rect(50, 33, 54, 35, P["cedar"][4])
    c.stroke_rect(50, 33, 54, 37, dw_out)
    c.hline(51, 53, 34, P["cedar"][5])
    c.set(52, 34, P["yellow"][4])  # gold maki-e crest on kogo lid
    c.hline(51, 53, 35, P["cedar"][6])  # 1px lid bevel
    c.hline(51, 53, 36, P["wood"][3])   # box front face

    c.save("jp-j07-tokonoma-alcove")


# ==============================================================================
# 2. jp-j07-kakejiku-tiger (32x48, 2x3, Class A)
# Traditional vertical silk-mounted kakejiku hanging scroll with ink bamboo
# stalks and golden-ochre tiger motif, wooden roller weights at bottom.
# ==============================================================================
def gen_kakejiku_tiger() -> None:
    c = Canvas(32, 48)

    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][5]

    # --- 1. Upper Tokonoma Picture-Rail Timber Lintel (Nageshi, x=3..28, y=1..6, Class A 3/4 top) ---
    _draw_wood_top_plane(c, 3, 1, 28, 6, w_out, w_dk, w_lt, w_hi, P["cedar"][6], P["darkwood"][1])

    # Brass hanging hook at (15..16, 6) + braided silk hanging cord triangle (y=6..9)
    c.hline(15, 16, 6, P["yellow"][4])
    c.line(15, 6, 11, 9, P["straw"][2])
    c.line(16, 6, 20, 9, P["straw"][2])

    # Wall drop shadow cast behind & below hanging scroll and roller weights
    sh = P["kuro"][1]
    c.vline(26, 11, 42, sh)
    c.fill_rect(5, 44, 28, 46, sh)

    # --- 2. Top Semi-Cylindrical Wooden Mounting Rod (Hassou, x=5..26, y=9..10) ---
    c.hline(6, 25, 9, w_hi)
    c.hline(6, 25, 10, w_out)
    c.set(5, 9, P["cream"][5])
    c.set(5, 10, w_out)
    c.set(26, 9, P["cream"][4])
    c.set(26, 10, w_out)

    # --- 3. Silk Brocade Scroll Mounting (Hyogu, x=6..25, y=11..40) ---
    sl_out = P["straw"][0]
    sl_dk = P["straw"][1]
    sl_md = P["straw"][2]
    sl_lt = P["straw"][3]
    gd_bar = P["yellow"][3]
    gd_hi = P["yellow"][4]

    for y in range(11, 41):
        for x in range(6, 26):
            if x == 6 or x == 25:
                c.set(x, y, sl_out)
            else:
                # Subtle woven silk brocade diamond shimmer
                col = sl_lt if ((x + y) % 3 != 0) else sl_md
                if x == 7:
                    col = P["straw"][4]
                elif x == 24:
                    col = sl_dk
                c.set(x, y, col)

    # Gold-brocade ichimonji horizontal borders above (y=15) and below (y=37) artwork
    c.hline(7, 24, 15, gd_bar)
    c.hline(8, 20, 15, gd_hi)
    c.hline(7, 24, 37, gd_bar)
    c.hline(8, 20, 37, gd_hi)

    # Decorative hanging futai silk wind-ribbons from top rod (x=11 and x=20, y=10..15)
    for fx in (11, 20):
        c.vline(fx, 10, 14, P["red"][2])
        c.set(fx, 14, gd_hi)

    # --- 4. Central Washi Painting: Ink Bamboo & Golden-Ochre Tiger (x=8..23, y=16..36) ---
    # Aged warm cream washi paper canvas
    for y in range(16, 37):
        for x in range(8, 24):
            col = P["cream"][6] if (x + y < 41) else P["cream"][5]
            if x == 8 or y == 16:
                col = P["cream"][4]
            c.set(x, y, col)

    # Foreground rocky ink cliff/ground ledge at bottom of painting (y=34..36)
    c.hline(8, 21, 35, P["stone"][3])
    c.hline(8, 23, 36, P["stone"][2])
    c.hline(10, 18, 34, P["cream"][4])

    # Sumi-e Ink Bamboo Stalks & Sweeping Leaves (left stalk x=9..10, upper-right stalk x=21..22)
    ink_0 = P["ink"][0]
    ink_1 = P["kuro"][2]
    ink_2 = P["midori"][2]
    ink_3 = P["midori"][4]

    # Left segmented bamboo culm (x=9, y=16..34)
    for by in range(16, 35):
        c.set(9, by, ink_0 if by % 5 == 0 else ink_2)
    c.set(10, 20, ink_1)
    c.set(10, 25, ink_1)

    # Upper-right distant ink-wash bamboo culm (x=21, y=16..27)
    for by in range(16, 27):
        c.set(21, by, ink_1 if by % 4 == 0 else ink_3)

    # Crisp diagonal bamboo leaf clusters sweeping into upper sky (y=16..23)
    bamboo_leaves = [
        (10, 17, ink_0), (11, 17, ink_0), (12, 18, ink_2),
        (11, 19, ink_0), (12, 19, ink_1), (13, 20, ink_2), (14, 20, ink_3),
        (10, 21, ink_2), (11, 22, ink_3),
        (18, 17, ink_2), (19, 17, ink_1), (20, 16, ink_1),
        (19, 19, ink_2), (20, 18, ink_1), (22, 18, ink_2), (23, 19, ink_3),
        (17, 18, ink_3),
    ]
    for lx, ly, lcol in bamboo_leaves:
        c.set(lx, ly, lcol)

    # --- Golden-Ochre Prowling Edo Tiger Motif (x=10..22, y=22..35) ---
    tg_dk = P["orange"][1]
    tg_md = P["orange"][3]
    tg_gd = P["yellow"][3]
    tg_lt = P["yellow"][4]
    tg_wh = P["white"][6]
    tg_st = P["kuro"][0]

    # Sinuous whipping striped tiger tail curling up on right (x=19..22, y=21..28)
    tail_pts = [
        (19, 28, tg_gd), (20, 27, tg_st), (21, 26, tg_lt),
        (22, 25, tg_st), (22, 24, tg_lt), (21, 23, tg_st),
        (20, 22, tg_lt), (19, 21, tg_st),
    ]
    for tx, ty, tcol in tail_pts:
        c.set(tx, ty, tcol)

    # Powerful arched tiger back & haunches (x=14..20, y=26..33)
    c.fill_rect(14, 26, 19, 31, tg_gd)
    c.fill_rect(15, 25, 18, 26, tg_lt)
    c.fill_rect(18, 28, 20, 33, tg_md)

    # Muscular golden shoulders & crouching forelegs (x=11..16, y=25..34)
    c.fill_rect(11, 26, 15, 31, tg_lt)
    # Left extended foreleg & white paw (x=10..12, y=31..34)
    c.fill_rect(11, 31, 12, 33, tg_gd)
    c.hline(10, 11, 34, tg_wh)
    # Right planted foreleg & white paw (x=14..15, y=31..34)
    c.fill_rect(14, 31, 15, 33, tg_md)
    c.hline(14, 15, 34, tg_wh)
    # Hind paw on right (x=18..19, y=33..34)
    c.hline(18, 19, 34, tg_wh)

    # White chest ruff & belly highlight
    c.fill_rect(12, 29, 13, 31, tg_wh)
    c.hline(15, 17, 31, P["cream"][6])

    # Fierce Tiger Head gazing forward-left (x=10..15, y=23..28)
    c.fill_rect(11, 24, 14, 27, tg_lt)
    c.set(11, 23, tg_gd)   # left ear
    c.set(10, 23, tg_st)   # black ear tip
    c.set(14, 23, tg_gd)   # right ear
    c.set(15, 23, tg_st)   # black ear tip
    # White cheek ruffs & muzzle
    c.set(10, 26, tg_wh)
    c.set(10, 27, tg_wh)
    c.set(14, 26, tg_wh)
    c.hline(11, 13, 27, tg_wh)
    # Glowing amber-gold eyes & pink/dark nose
    c.set(11, 25, P["yellow"][5])
    c.set(13, 25, P["yellow"][5])
    c.set(12, 25, tg_st)   # brow stripe between eyes
    c.set(12, 26, P["red"][3])  # nose/snout

    # Crisp Sumi-Ink Tiger Stripes across shoulders, spine, and haunches
    stripes = [
        (12, 24), (15, 25), (16, 26), (15, 27),
        (17, 26), (18, 27), (17, 29),
        (19, 29), (20, 30), (19, 32),
        (14, 28), (11, 32), (15, 32),
    ]
    for sx, sy in stripes:
        c.set(sx, sy, tg_st)

    # Tiny 2x2 red vermilion artist hanko seal in bottom-right of canvas (x=22, y=31..32)
    c.set(22, 31, P["red"][3])
    c.set(22, 32, P["red"][4])

    # --- 5. Heavy Bottom Cylindrical Wooden Roller Shaft & Turned Weights (Jiku, x=3..28, y=41..44) ---
    # Central scroll-wrapped cylinder (x=6..25, y=41..44)
    c.hline(6, 25, 41, sl_lt)
    c.hline(6, 25, 42, P["straw"][4])
    c.hline(6, 25, 43, sl_dk)
    c.hline(6, 25, 44, w_out)

    # Left & right protruding turned dark-ebony roller knob weights (jikusaki, x=3..5 and x=26..28)
    for kx1, kx2 in ((3, 5), (26, 28)):
        c.hline(kx1, kx2, 41, P["darkwood"][4])
        c.hline(kx1, kx2, 42, P["cedar"][5])  # glossy cylindrical highlight!
        c.hline(kx1, kx2, 43, P["darkwood"][2])
        c.hline(kx1, kx2, 44, w_out)
    # Brass ferrule rings where roller weights meet silk scroll
    c.vline(6, 41, 43, gd_hi)
    c.vline(25, 41, 43, gd_bar)

    c.save("jp-j07-kakejiku-tiger")


# ==============================================================================
# 3. jp-j07-bonsai-pine-stand (32x32, 2x2, Class B)
# Sculpted miniature Japanese black pine bonsai in unglazed brown ceramic pot
# resting on a carved low dark ebony display stand.
# ==============================================================================
def gen_bonsai_pine_stand() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow beneath ebony stand
    c.fill_ellipse(15.5, 28.5, 12.0, 2.2, sh)
    c.hline(4, 27, 29, sh)

    # --- 1. Carved Low Dark Ebony Display Stand (Kaita / Shoku, x=4..27, y=21..29) ---
    eb_out = P["kuro"][0]
    eb_dk = P["darkwood"][1]
    eb_md = P["darkwood"][2]
    eb_lt = P["darkwood"][4]
    eb_hi = P["darkwood"][5]

    # 5px-deep 3/4 ebony tabletop (y=21..25) + 1px front bevel highlight y=25
    for y in range(21, 26):
        inset = 1 if y == 21 else 0
        x1, x2 = 4 + inset, 27 - inset
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 21:
                c.set(x, y, eb_out)
            elif y == 25:
                c.set(x, y, eb_hi if x < 20 else eb_lt)  # crisp 1px front bevel
            else:
                c.set(x, y, eb_lt if (x + y < 38) else eb_md)

    # Carved openwork scrollwork apron (y=26..27) & curved cabriole corner feet (y=26..29)
    c.hline(4, 27, 26, eb_out)
    c.hline(6, 25, 27, eb_dk)
    # Openwork scroll windows under stand apron
    for wx in (10, 11, 15, 16, 20, 21):
        c.set(wx, 27, sh)
    # Left & right carved cabriole legs (x=4..6 and x=25..27, y=26..29)
    for lx in (4, 25):
        c.fill_rect(lx, 26, lx + 2, 28, eb_md)
        c.vline(lx, 26, 29, eb_out)
        c.vline(lx + 2, 26, 29, eb_out)
        c.set(lx + 1, 27, eb_lt)
        c.set(lx + 1, 29, eb_out)
    # Rear depth-offset feet peeking inside
    c.set(8, 28, eb_out)
    c.set(23, 28, eb_out)

    # --- 2. Unglazed Brown Tokoname Ceramic Bonsai Pot (x=8..23, y=15..23) ---
    pt_out = P["cha"][0]
    pt_dk = P["cha"][2]
    pt_md = P["cha"][3]
    pt_lt = P["cha"][4]
    pt_hi = P["cha"][5]

    # Contact shadow of pot on ebony stand
    c.hline(8, 23, 23, eb_out)

    # 3/4 Pot Top Rim & Lush Green Moss Soil Bed (x=8..23, y=15..18)
    c.stroke_rect(8, 15, 23, 18, pt_out)
    c.hline(9, 22, 15, pt_lt)
    # Velvety green moss mound & dark bonsai soil inside pot rim (x=9..22, y=16..17)
    for y in range(16, 18):
        for x in range(9, 23):
            if x < 17:
                mcol = P["moss"][4] if (x + y) % 2 == 0 else P["foliage"][3]
            else:
                mcol = P["moss"][3] if x < 20 else P["soil"][2]
            c.set(x, y, mcol)
    # Crisp flared front ceramic rim highlight at y=18
    c.hline(8, 23, 18, pt_hi)
    c.set(8, 18, pt_out)
    c.set(23, 18, pt_out)
    c.set(22, 18, pt_lt)

    # Tapered unglazed brown ceramic pot front wall (x=9..22, y=19..22) + tiny pot feet
    for y in range(19, 23):
        for x in range(9, 23):
            if x == 9 or x == 22 or y == 22:
                c.set(x, y, pt_out)
            elif y == 19:
                c.set(x, y, pt_dk)  # overhang shadow below flared rim
            else:
                # Recessed rectangular Tokoname pot panel detail
                if 11 <= x <= 20 and y == 20:
                    c.set(x, y, pt_lt if x < 17 else pt_md)
                else:
                    c.set(x, y, pt_md if x < 16 else pt_dk)
    # Tiny pot corner feet on stand
    c.fill_rect(9, 22, 11, 23, pt_dk)
    c.set(9, 23, pt_out)
    c.fill_rect(20, 22, 22, 23, pt_dk)
    c.set(22, 23, pt_out)

    # --- 3. Sculpted Sinuous Japanese Black Pine Trunk & Nebari Roots (y=6..17) ---
    bk_out = P["wood"][0]
    bk_dk = P["stone"][1]
    bk_md = P["stone"][3]
    bk_lt = P["stone"][4]
    bk_hi = P["stone"][5]

    # Flared nebari surface roots gripping the moss (x=12..18, y=15..17)
    c.hline(12, 18, 17, bk_md)
    c.set(12, 17, bk_lt)
    c.set(18, 17, bk_dk)
    c.hline(13, 17, 16, bk_lt)
    c.set(16, 16, bk_md)

    # Sinuous S-curved scaly grey-brown pine trunk curving left (x=12..15, y=11..15) then right (x=14..17, y=6..11)
    trunk_pixels = [
        # Lower sweep left
        (13, 15, bk_hi), (14, 15, bk_lt), (15, 15, bk_md), (16, 15, bk_dk),
        (12, 14, bk_lt), (13, 14, bk_hi), (14, 14, bk_md), (15, 14, bk_dk),
        (12, 13, bk_out), (13, 13, bk_lt), (14, 13, bk_md), (15, 13, bk_dk),
        (13, 12, bk_hi), (14, 12, bk_md), (15, 12, bk_dk),
        # Mid sweep right + branch forks
        (14, 11, bk_lt), (15, 11, bk_md), (16, 11, bk_dk),
        (15, 10, bk_hi), (16, 10, bk_md), (17, 10, bk_dk),
        (15, 9, bk_lt), (16, 9, bk_md),
        (15, 8, bk_lt), (16, 8, bk_dk),
    ]
    for tx, ty, tcol in trunk_pixels:
        c.set(tx, ty, tcol)

    # Left lower branch extending to cascade pad (x=9..12, y=12..13)
    c.hline(9, 12, 12, bk_md)
    c.hline(9, 11, 13, bk_out)
    # Right mid branch extending to right pad (x=17..21, y=10..11)
    c.hline(17, 21, 10, bk_lt)
    c.hline(18, 21, 11, bk_out)
    # Pale bleached Jin deadwood stub jutting delicately at (18..19, 13)
    c.set(17, 13, P["cream"][4])
    c.set(18, 13, P["cream"][6])
    c.set(19, 12, P["white"][6])

    # --- 4. Four Layered Cloud-Pruned Emerald Pine Needle Pads (Kuromatsu) ---
    p_0 = P["foliage"][0]
    p_1 = P["foliage"][1]
    p_2 = P["foliage"][2]
    p_3 = P["foliage"][3]
    p_4 = P["foliage"][4]
    p_5 = P["foliage"][5]

    def draw_pine_pad(cx_i: int, cy_i: int, rw: int, rh: int) -> None:
        """Sculpts a crisp flat-bottomed, domed cloud-pruned pine needle pad with pixel needle tufts."""
        for dy in range(-rh, 2):
            y = cy_i + dy
            # Wider flat sheared bottom, rounded cloud top
            span = rw if dy >= 0 else max(2, int(round(rw * math.sqrt(max(0.15, 1.0 - (dy / (rh + 0.6)) ** 2)))))
            for dx in range(-span, span + 1):
                x = cx_i + dx
                # Organic jagged pine-needle edge notches
                if abs(dx) == span and ((x + y) % 2 == 0) and dy < 1:
                    continue
                if dy == 1:
                    col = p_0 if dx > -2 else p_1
                elif dy == 0:
                    col = p_1 if (dx > 1 or (x + y) % 3 == 0) else p_2
                elif dy == -rh:
                    col = p_5 if dx <= 1 else p_4
                else:
                    # Sunlit upper-left needle clusters vs mid/deep green pockets
                    if dx < -span // 3 and dy < 0:
                        col = p_5 if (x * 3 + y) % 3 != 0 else p_4
                    elif dx <= span // 3:
                        col = p_4 if (x + y) % 2 == 0 else p_3
                    else:
                        col = p_3 if (x + y) % 2 == 0 else p_2
                c.set(x, y, col)

    # Pad 1: Lower-left sweeping cascade pad (center 7, 12)
    draw_pine_pad(7, 12, 5, 3)
    # Pad 2: Mid-right horizontal balance pad (center 23, 10)
    draw_pine_pad(23, 10, 5, 3)
    # Pad 3: Upper-left secondary cloud pad (center 10, 7)
    draw_pine_pad(10, 7, 4, 2)
    # Pad 4: Sculpted apex crown dome pad (center 16, 5)
    draw_pine_pad(16, 5, 6, 3)

    # Re-expose key trunk glimpse pixels between cloud pads for unmistakable bonsai Negative Space!
    c.set(15, 7, bk_lt)
    c.set(16, 7, bk_dk)
    c.set(14, 9, bk_lt)
    c.set(15, 9, bk_md)

    c.save("jp-j07-bonsai-pine-stand")


# ==============================================================================
# 4. jp-j07-tea-ceremony-set (32x32, 2x2, Class B)
# Black lacquer tray with frothy green matcha in dark raku chawan bowl,
# bamboo chasen whisk, red natsume tea caddy, bamboo ladle and wagashi sweet
# on white kaishi paper.
# ==============================================================================
def gen_tea_ceremony_set() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Contact shadow under tray
    c.fill_rect(3, 26, 29, 28, sh)
    c.hline(4, 28, 29, sh)

    lac_0 = P["kuro"][0]
    lac_1 = P["kuro"][1]
    lac_2 = P["kuro"][2]
    lac_3 = P["kuro"][3]
    lac_4 = P["kuro"][4]
    vermilion = P["red"][2]

    # --- 1. Glossy Black Urushi Lacquer Tray (Bon, x=2..29, y=9..27) ---
    # 3/4 Raised tray borders + glossy recessed black tray bed (y=9..24) + front wall (y=25..27)
    for y in range(9, 28):
        for x in range(2, 30):
            if (x in (2, 29)) and (y in (9, 27)):
                continue
            if x == 2 or x == 29 or y == 9 or y == 27:
                c.set(x, y, lac_0)
            elif y == 10 or x == 3 or x == 28:
                # Inner vermilion-lacquer rim pinstripe!
                c.set(x, y, vermilion if y < 25 else lac_2)
            elif y == 25:
                # 1px crisp front rim top bevel highlight
                c.set(x, y, lac_4 if x < 21 else lac_3)
            elif y == 26:
                # Front vertical tray wall
                c.set(x, y, lac_2 if x < 18 else lac_1)
            else:
                # Recessed glossy black lacquer tray surface with diagonal mirror sheen
                diag = x + y * 2
                col = lac_2 if diag in (32, 33, 34, 46, 47) else lac_1
                c.set(x, y, col)

    # --- 2. Red Urushi Natsume Tea Caddy (upper-left on tray, x=5..11, y=5..13) ---
    c.hline(5, 11, 13, lac_0)  # contact shadow on tray
    nt_out = P["red"][0]
    nt_dk = P["red"][1]
    nt_md = P["red"][2]
    nt_lt = P["red"][3]
    nt_hi = P["red"][4]

    # Rounded domed 3/4 lid & sleek cylindrical-tapered caddy body
    for y in range(5, 13):
        inset = 1 if y in (5, 12) else 0
        for x in range(5 + inset, 12 - inset):
            if x == 5 + inset or x == 11 - inset or y == 5:
                c.set(x, y, nt_out)
            elif y <= 7:
                c.set(x, y, nt_hi if x <= 8 else nt_lt)
            elif y == 8:
                # Golden maki-e lid seam band!
                c.set(x, y, P["yellow"][4] if x <= 8 else P["yellow"][3])
            else:
                c.set(x, y, nt_lt if x <= 7 else (nt_md if x <= 9 else nt_dk))
    c.set(7, 6, P["red"][5])  # bright lacquer specular dot on natsume dome

    # --- 3. Bamboo Chasen Tea Whisk Standing Upright (upper-center, x=14..18, y=5..13) ---
    c.hline(14, 18, 13, lac_0)
    # Lower carved bamboo handle grip (x=15..17, y=10..12)
    c.fill_rect(15, 10, 17, 12, P["straw"][3])
    c.vline(15, 10, 12, P["straw"][4])
    c.hline(15, 17, 10, lac_0)  # iconic black silk binding thread (ami-ito)!
    # Flaring fine golden-bamboo whisk tines forming crowned dome (x=14..18, y=5..9)
    for y in range(6, 10):
        for x in range(14, 19):
            if y == 6 and x in (14, 18):
                continue
            col = P["cream"][6] if (x % 2 == 0) else P["straw"][3]
            if x == 18:
                col = P["straw"][2]
            c.set(x, y, col)
    c.hline(15, 17, 5, P["cream"][5])

    # --- 4. Dark Raku Chawan Bowl Brimming with Frothy Green Matcha (front-left, x=5..15, y=14..23) ---
    c.hline(6, 14, 23, lac_0)
    # 3/4 Circular dark Raku ceramic rim & vibrant frothy jade matcha surface (y=14..18)
    c.fill_ellipse(10.0, 16.5, 5.2, 2.6, lac_0)
    c.fill_ellipse(10.0, 16.5, 4.4, 2.0, P["cha"][2])  # warm rustic raku rim lip
    # Vibrant frothy emerald-lime matcha tea inside bowl (cx=10.0, cy=16.7, rx=3.7, ry=1.5)
    c.fill_ellipse(10.0, 16.7, 3.7, 1.5, P["foliage"][4])
    c.fill_ellipse(9.6, 16.5, 2.6, 1.0, P["foliage"][5])
    # Creamy micro-foam bubbles on matcha surface!
    c.set(9, 16, P["foliage"][6])
    c.set(10, 16, P["green"][5])
    c.set(8, 17, P["foliage"][6])
    c.set(11, 17, P["foliage"][5])

    # Hand-sculpted dark charcoal-iron Raku chawan lower body (x=5..15, y=18..22)
    for y in range(18, 23):
        inset = 2 if y == 22 else (1 if y == 21 else 0)
        for x in range(5 + inset, 16 - inset):
            if y == 18 and 6 < x < 14:
                continue  # keep front rim lip intact
            if x == 5 + inset or x == 15 - inset or y == 22:
                c.set(x, y, lac_0)
            elif x <= 8:
                c.set(x, y, lac_3 if (x + y) % 2 == 0 else P["cha"][2])
            elif x <= 11:
                c.set(x, y, lac_2)
            else:
                c.set(x, y, lac_1)
    # Front rim highlight on chawan lip
    c.hline(7, 12, 18, lac_3)
    c.set(8, 18, P["cha"][4])

    # --- 5. Pink Sakura Wagashi Sweet on White Kaishi Paper (right side, x=18..27, y=12..20) ---
    # Crisp folded white kaishi paper diamond/square (x=18..27, y=13..20)
    for y in range(13, 21):
        for x in range(18, 28):
            if (x == 18 and y in (13, 20)) or (x == 27 and y in (13, 14)):
                continue
            if y == 20 or x == 27:
                c.set(x, y, P["coolwhite"][3])
            else:
                c.set(x, y, P["white"][6] if (x + y < 39) else P["white"][5])
    # Diagonal corner fold detail on white kaishi paper
    c.set(26, 19, P["white"][6])
    c.set(19, 19, P["coolwhite"][4])

    # Sculpted Pink Sakura Nerikiri Wagashi Confection (x=20..25, y=13..17)
    c.hline(21, 25, 18, P["coolwhite"][3])  # soft shadow on paper
    c.fill_rect(20, 14, 25, 17, P["pink"][4])
    c.hline(21, 24, 13, P["pink"][5])
    c.set(20, 14, P["pink"][5])
    c.set(21, 14, P["pink"][5])
    c.set(25, 17, P["pink"][2])
    c.hline(21, 24, 17, P["pink"][3])
    # Golden stamen center dot + tiny green sweet-bean leaf accent!
    c.set(22, 15, P["yellow"][4])
    c.set(23, 15, P["pink"][2])
    c.set(25, 15, P["foliage"][4])
    c.set(26, 16, P["foliage"][3])

    # --- 6. Slender Bamboo Chashaku Tea Scoop / Ladle Resting Across Front-Right (x=15..26, y=22..23) ---
    c.hline(16, 26, 23, lac_0)  # shadow on tray
    c.hline(17, 26, 22, P["straw"][4])
    c.set(21, 22, P["straw"][2])   # characteristic central bamboo node!
    # Curved scoop tip on left (x=15..16, y=21..22)
    c.set(16, 22, P["cream"][5])
    c.set(15, 21, P["cream"][6])
    c.set(15, 22, P["straw"][3])

    c.save("jp-j07-tea-ceremony-set")


# ==============================================================================
# 5. jp-j07-kabuto-display (32x32, 2x2, Class B)
# Children's Day samurai kabuto helmet ornament with sweeping golden crescent
# horns on black lacquer chest box with mini gold folding screen behind.
# ==============================================================================
def gen_kabuto_display() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_rect(3, 28, 28, 30, sh)

    lac_0 = P["kuro"][0]
    lac_1 = P["kuro"][1]
    lac_2 = P["kuro"][2]
    lac_3 = P["kuro"][3]
    lac_4 = P["kuro"][4]

    gd_1 = P["yellow"][1]
    gd_2 = P["yellow"][2]
    gd_3 = P["yellow"][3]
    gd_4 = P["yellow"][4]
    gd_5 = P["yellow"][5]

    # Ceremonial green/crimson display mat (felt Mosen cloth) under everything (x=2..29, y=25..29)
    c.fill_rect(2, 26, 29, 28, P["foliage"][2])
    c.hline(2, 29, 25, P["foliage"][3])
    c.hline(2, 29, 29, P["foliage"][0])
    # Red brocade front trim strip on display mat
    c.hline(3, 28, 28, P["red"][2])

    # --- 1. Mini 2-Panel Gold-Leaf Folding Screen Behind (Byobu, x=3..28, y=2..19) ---
    # Warm antique gold-foil tones (straw/amber-gold) + dark sumi-ink pine & cloud wash
    # so the gleaming bright-gold crescent Kuwagata horns in front pop with razor-sharp contrast!
    sc_dk = P["straw"][2]
    sc_md = P["straw"][3]
    sc_lt = P["yellow"][2]
    sc_hi = P["yellow"][3]
    for x in range(3, 29):
        top_y = 2 if 11 <= x <= 20 else 3
        for y in range(top_y, 20):
            if x in (3, 28, 15, 16) or y == top_y or y == 19:
                col = lac_0 if x != 15 else lac_2
            else:
                if x < 15:
                    col = sc_hi if (x + y < 19) else sc_lt
                else:
                    col = sc_lt if (x + y < 30) else sc_md
                if y % 5 == 0 and x not in (4, 14, 17, 27):
                    col = sc_md if col == sc_lt else sc_dk
            c.set(x, y, col)

    # Painted dark-ink pine boughs on the gold screen panels behind the horns
    for px, py in (
        (5, 6), (6, 6), (7, 7), (8, 7), (5, 8), (6, 8),
        (23, 7), (24, 7), (25, 6), (26, 6), (25, 8), (26, 8),
    ):
        c.set(px, py, P["foliage"][1])
    c.set(6, 5, P["foliage"][2])
    c.set(25, 5, P["foliage"][2])

    # --- 2. Black Lacquer Armor Storage Chest Box (Hitsu, x=6..25, y=18..28) ---
    # 4px-deep 3/4 overhanging black lacquer lid (x=6..25, y=18..21)
    c.fill_rect(6, 18, 25, 21, lac_2)
    c.stroke_rect(6, 18, 25, 21, lac_0)
    c.hline(7, 24, 20, lac_4)  # crisp 1px front lid bevel highlight!
    c.set(7, 20, gd_4)
    c.set(24, 20, gd_4)

    # Crimson ceremonial fukusa silk cloth draped over lid center under helmet (x=9..22, y=18..22)
    c.fill_rect(9, 18, 22, 21, P["maple"][2])
    c.hline(10, 21, 21, P["red"][3])
    c.set(9, 22, gd_4)
    c.set(22, 22, gd_4)

    # Chest Box Front Face (x=7..24, y=22..28)
    c.fill_rect(7, 22, 24, 28, lac_1)
    c.stroke_rect(7, 22, 24, 28, lac_0)
    c.vline(8, 22, 27, lac_2)

    # Golden circular family crest (Mon) medallion on center of black chest (x=14..17, y=23..26)
    c.fill_rect(14, 23, 17, 26, gd_3)
    c.set(14, 23, lac_1)
    c.set(17, 26, lac_1)
    c.set(15, 24, gd_5)
    c.set(16, 25, gd_1)

    # Braided vermilion-orange silk agemaki bow knot & gilt corner brackets on chest front
    c.set(11, 24, P["orange"][4])
    c.set(20, 24, P["orange"][4])
    for gx, gy in ((8, 27), (23, 27)):
        c.set(gx, gy, gd_3)

    # --- 3. Samurai Kabuto Helmet Ornament Mounted Atop Chest (x=5..26, y=4..20) ---
    # Layered Shikoro Neck-Guard Plates flaring right & left (x=7..24, y=15..19)
    for row_i, sy in enumerate(range(15, 20)):
        spread = row_i // 2
        x1, x2 = 8 - spread, 23 + spread
        lcol = P["red"][3] if row_i % 2 == 0 else (P["navy"][3] if row_i == 1 else lac_1)
        c.hline(x1, x2, sy, lcol)
        c.set(x1, sy, gd_4 if row_i % 2 == 1 else lac_0)
        c.set(x2, sy, gd_3 if row_i % 2 == 1 else lac_0)

    # Ornate lateral ear-guards (Fukigaeshi, x=8..10 and x=21..23, y=13..16)
    for fx in (8, 21):
        c.fill_rect(fx, 13, fx + 2, 16, lac_1)
        c.stroke_rect(fx, 13, fx + 2, 16, lac_0)
        c.set(fx + 1, 14, gd_4)
        c.set(fx + 1, 15, P["red"][3])

    # Ribbed Black-Iron Helmet Dome (Suji-bachi, x=11..20, y=9..15)
    for y in range(9, 15):
        inset = 2 if y == 9 else (1 if y == 10 else 0)
        for x in range(11 + inset, 21 - inset):
            if x == 11 + inset or x == 20 - inset or y == 9:
                c.set(x, y, lac_0)
            elif x in (13, 18):
                c.set(x, y, gd_3 if y >= 11 else lac_3)
            else:
                c.set(x, y, lac_2 if x < 16 else lac_1)
    # Visor brim (Mabisashi, x=11..20, y=14)
    c.hline(11, 20, 14, gd_4)
    c.set(11, 14, lac_0)
    c.set(20, 14, lac_0)
    c.hline(14, 17, 8, lac_0)

    # Sweeping Dramatic Golden Crescent Kuwagata Horns with Crisp Dark Silhouette Contour!
    horn_core = [
        (13, 12), (12, 12), (11, 11), (10, 11), (10, 10),
        (9, 10), (9, 9), (8, 9), (8, 8), (7, 8), (7, 7),
        (6, 7), (6, 6), (6, 5), (7, 4),
    ]
    # First stamp 1px dark bronze/lacquer outline behind horns so they stand out sharply from screen
    for hx, hy in horn_core:
        for ox, oy in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
            if 4 <= ox <= 27 and 3 <= oy <= 13:
                c.set(ox, oy, P["darkwood"][1])
            rx = 31 - ox
            if 4 <= rx <= 27 and 3 <= oy <= 13:
                c.set(rx, oy, P["darkwood"][1])

    # Now paint gleaming bright gold & ivory-specular crescent horn blades on top!
    for hx, hy in horn_core:
        lcol = P["white"][6] if hy <= 5 else (gd_5 if hy <= 9 else gd_4)
        rcol = gd_5 if hy <= 6 else (gd_4 if hy <= 10 else gd_3)
        c.set(hx, hy, lcol)
        c.set(31 - hx, hy, rcol)

    # Central Golden Maedate Fore-Crest Jewel between horns (x=14..17, y=10..13)
    c.stroke_rect(14, 10, 17, 13, lac_0)
    c.fill_rect(15, 11, 16, 12, P["red"][3])
    c.set(15, 10, gd_5)
    c.set(16, 10, gd_4)

    c.save("jp-j07-kabuto-display")


# ==============================================================================
# 6. jp-j07-kokeshi-shelf (32x32, 2x2, Class B)
# Stepped wooden curio shelf displaying a bright red daruma doll, white
# beckoning maneki-neko lucky cat, and two painted wooden kokeshi dolls.
# ==============================================================================
def gen_kokeshi_shelf() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow
    c.fill_rect(3, 28, 29, 30, sh)

    w_out = P["darkwood"][0]
    w_dk = P["wood"][2]
    w_md = P["wood"][3]
    w_lt = P["wood"][4]
    w_hi = P["cedar"][4]
    w_top = P["cedar"][5]

    # --- 1. Stepped Wooden Chigaidana Curio Shelf Structure (x=3..28, y=11..29) ---
    # Open dark wood back/interior shadow for lower cubbies
    c.fill_rect(4, 15, 14, 23, P["darkwood"][1])
    c.fill_rect(15, 19, 27, 23, P["darkwood"][1])

    # Upper-left stepped shelf deck (x=3..15, y=11..15: 4px 3/4 top + front bevel)
    _draw_wood_top_plane(c, 3, 11, 15, 15, w_out, w_dk, w_lt, w_hi, w_top, w_dk)

    # Mid-right stepped shelf deck (x=14..28, y=15..19: 4px 3/4 top + front bevel)
    _draw_wood_top_plane(c, 14, 15, 28, 19, w_out, w_dk, w_lt, w_hi, w_top, w_dk)

    # Vertical wooden frame struts & center step divider
    c.vline(3, 15, 27, w_out)
    c.vline(4, 15, 23, w_lt)
    c.vline(14, 15, 23, w_out)
    c.vline(15, 15, 23, w_lt)
    c.vline(27, 19, 23, w_md)
    c.vline(28, 19, 27, w_out)

    # Full-width Lower Display Plinth Deck (x=3..28, y=22..28)
    _draw_wood_top_plane(c, 3, 22, 28, 27, w_out, w_dk, w_lt, w_hi, w_top, w_dk)
    c.hline(3, 28, 28, w_out)
    # Short wooden bracket feet at left, center, right (y=28..29)
    for fx in (4, 15, 26):
        c.fill_rect(fx, 28, fx + 1, 29, w_dk)
        c.set(fx, 29, w_out)

    # Tiny storage drawer tucked into bottom-right cubby under mid-right shelf (x=16..26, y=20..22)
    c.stroke_rect(16, 19, 26, 22, w_out)
    c.hline(17, 25, 20, w_md)
    c.hline(17, 25, 21, w_dk)
    c.set(21, 20, P["yellow"][4])  # tiny brass drawer ring

    # --- 2. Bright Red Daruma Doll (perched on upper-left tier, x=5..13, y=3..12) ---
    dr_out = P["red"][0]
    dr_dk = P["red"][1]
    dr_md = P["red"][2]
    dr_lt = P["red"][3]
    dr_hi = P["red"][4]

    c.hline(6, 12, 12, w_dk)  # contact shadow on upper shelf
    # Plump egg-shaped crimson daruma body (x=5..13, y=3..11)
    for y in range(3, 12):
        inset = 2 if y == 3 else (1 if y in (4, 11) else 0)
        for x in range(5 + inset, 14 - inset):
            if x == 5 + inset or x == 13 - inset or y in (3, 11):
                c.set(x, y, dr_out)
            else:
                c.set(x, y, dr_hi if (x + y < 14) else (dr_lt if x < 11 else dr_md))

    # Cream face window (x=7..11, y=5..8)
    c.fill_rect(7, 5, 11, 8, P["cream"][6])
    c.hline(7, 11, 8, P["cream"][4])
    # Bold crane-eyebrows + one painted dark pupil (left) + one blank white wish-eye (right)!
    c.set(7, 5, P["kuro"][0])
    c.set(11, 5, P["kuro"][0])
    c.set(8, 6, P["kuro"][0])   # painted wish eye!
    c.set(10, 6, P["white"][6]) # unpainted white eye awaiting fulfillment!
    c.set(9, 7, dr_lt)          # fierce little nose/mustache cue
    c.set(8, 7, P["kuro"][1])
    c.set(10, 7, P["kuro"][1])
    # Golden belly wish-stripes (fuku-iri gold brushwork at y=9..10)
    c.set(8, 9, P["yellow"][4])
    c.set(10, 9, P["yellow"][4])
    c.hline(8, 10, 10, P["yellow"][3])

    # --- 3. Two Painted Wooden Kokeshi Dolls (on mid-right tier, x=17..26, y=4..17) ---
    # Kokeshi A (taller red-plum floral kimono, x=17..20, y=4..16)
    c.hline(17, 20, 16, w_dk)
    # Smooth round bobbed wooden head (x=17..20, y=4..8)
    c.fill_rect(17, 5, 20, 7, P["cream"][5])
    c.hline(18, 19, 4, P["kuro"][0])  # glossy black okappa bangs crown
    c.set(17, 5, P["kuro"][0])
    c.set(20, 5, P["kuro"][0])
    c.set(18, 6, P["kuro"][1])  # gentle smiling eyes
    c.set(19, 6, P["kuro"][1])
    c.hline(18, 19, 7, P["cream"][6])
    # Slender cylindrical lathe-turned body (x=18..19, y=8..16, with shoulder flare)
    c.fill_rect(17, 9, 20, 15, P["cedar"][5])
    c.vline(17, 9, 15, w_out)
    c.vline(20, 9, 15, w_dk)
    # Hand-painted crimson & emerald plum blossom bands on wooden trunk
    c.hline(18, 19, 9, P["red"][3])
    c.hline(18, 19, 11, P["red"][4])
    c.set(18, 12, P["foliage"][3])
    c.set(19, 12, P["red"][3])
    c.hline(18, 19, 14, P["red"][2])

    # Kokeshi B (shorter companion mustard-indigo kimono, x=22..25, y=7..17)
    c.hline(22, 25, 17, w_dk)
    # Round head with topknot mizuhiki dot (x=22..25, y=7..10)
    c.set(23, 6, P["red"][3])  # cute red hair ribbon
    c.fill_rect(22, 7, 25, 10, P["cream"][5])
    c.hline(23, 24, 7, P["kuro"][0])
    c.set(22, 8, P["kuro"][0])
    c.set(25, 8, P["kuro"][0])
    c.set(23, 9, P["kuro"][1])
    c.set(24, 9, P["kuro"][1])
    # Cylindrical painted trunk (x=22..25, y=11..16)
    c.fill_rect(22, 11, 25, 16, P["yellow"][3])
    c.vline(22, 11, 16, w_out)
    c.vline(25, 11, 16, w_dk)
    c.hline(23, 24, 12, P["navy"][3])
    c.hline(23, 24, 14, P["red"][3])
    c.hline(23, 24, 15, P["navy"][2])

    # --- 4. White Beckoning Maneki-Neko Lucky Cat (front-left on lower plinth, x=6..14, y=15..25) ---
    # Tiny crimson silk zabuton cushion under lucky cat (x=5..14, y=23..25)
    c.fill_rect(5, 24, 14, 25, P["red"][2])
    c.hline(6, 13, 23, P["red"][3])
    c.set(5, 25, P["yellow"][4])
    c.set(14, 25, P["yellow"][4])

    # Seated plump white ceramic cat body & head (x=6..13, y=15..24)
    wh_sh = P["coolwhite"][2]
    wh_md = P["coolwhite"][4]
    wh_lt = P["white"][5]
    wh_hi = P["white"][6]

    # Pointed cat ears with bright red inner-ear triangles (y=15..16)
    c.set(7, 15, wh_sh)
    c.set(8, 15, wh_hi)
    c.set(7, 16, P["red"][3])
    c.set(11, 15, wh_hi)
    c.set(12, 15, wh_sh)
    c.set(12, 16, P["red"][3])

    # Round white cat head (x=7..12, y=16..19)
    c.fill_rect(7, 17, 12, 19, wh_hi)
    c.vline(6, 17, 19, wh_sh)
    c.vline(13, 17, 19, wh_sh)
    # Happy dark cat eyes & cute pink/red nose
    c.set(8, 18, P["kuro"][0])
    c.set(11, 18, P["kuro"][0])
    c.set(9, 19, P["red"][4])
    # Calico black spot accent on crown
    c.set(10, 16, P["kuro"][1])

    # Red collar & goldensuzu bell at neck (y=20)
    c.hline(7, 12, 20, P["red"][3])
    c.set(9, 20, P["yellow"][4])

    # Plump white torso + raised left beckoning paw (x=6..7, y=18..20) + golden Koban coin!
    c.fill_rect(7, 21, 12, 23, wh_lt)
    c.vline(7, 21, 23, wh_hi)
    c.vline(12, 21, 23, wh_md)
    # Raised beckoning paw on viewer's left (x=5..6, y=18..20)
    c.fill_rect(5, 18, 6, 20, wh_hi)
    c.set(5, 18, wh_md)
    # Gleaming oval gold Koban coin held at chest (x=9..10, y=21..23)
    c.fill_rect(9, 21, 10, 23, P["yellow"][4])
    c.set(9, 21, P["yellow"][5])
    c.set(10, 22, P["orange"][2])

    # Small celadon decorative lucky dish/incense cup on lower-right deck (x=19..23, y=23..25)
    c.fill_rect(19, 23, 23, 24, P["midori"][5])
    c.hline(20, 22, 23, P["midori"][6])
    c.hline(19, 23, 25, w_dk)

    c.save("jp-j07-kokeshi-shelf")


# ==============================================================================
# 7. jp-j07-calligraphy-desk (48x32, 3x2, Class B)
# Low Japanese calligraphy table with black inkstone suzuri, hanging wooden
# brush rack with bamboo fude brushes, white washi paper weighted by iron
# paperweight and ink calligraphy strokes.
# ==============================================================================
def gen_calligraphy_desk() -> None:
    c = Canvas(48, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under low table legs
    c.fill_rect(3, 27, 45, 29, sh)
    c.hline(5, 43, 30, sh)

    w_out = P["darkwood"][0]
    w_dk = P["darkwood"][2]
    w_md = P["wood"][2]
    w_lt = P["wood"][3]
    w_hi = P["wood"][4]
    w_top = P["cedar"][4]

    # --- 1. Low Polished Walnut Fumizukue Writing Table (x=3..44, y=10..29) ---
    # Rear depth-offset floor feet peeking under apron (x=8..10 and x=37..39, y=25..27)
    c.fill_rect(8, 25, 10, 27, P["darkwood"][1])
    c.fill_rect(37, 25, 39, 27, P["darkwood"][1])

    # Front sled-style low wooden legs (x=4..7 and x=40..43, y=24..29)
    for lx in (4, 40):
        c.fill_rect(lx, 24, lx + 3, 28, w_md)
        c.vline(lx, 24, 29, w_out)
        c.vline(lx + 3, 24, 29, w_out)
        c.vline(lx + 1, 25, 28, w_hi)
        c.hline(lx, lx + 3, 29, w_out)

    # Front apron & subtle side drawer under right side of desk (x=3..44, y=23..25)
    c.fill_rect(3, 23, 44, 24, w_dk)
    c.hline(3, 44, 23, w_out)
    c.hline(7, 40, 25, w_out)
    # Small pull-drawer on right apron (x=30..39, y=23..24)
    c.hline(31, 38, 24, w_lt)
    c.set(34, 24, P["yellow"][4])
    c.set(35, 24, P["yellow"][3])

    # Expansive 12px-deep 3/4 Wooden Tabletop (x=3..44, y=10..22: top y=10..20, bevel y=21, eave y=22)
    for y in range(10, 21):
        for x in range(3, 45):
            if x == 3 or x == 44 or y == 10:
                c.set(x, y, w_out)
            else:
                col = w_hi if (x + (y - 10) * 2 < 32) else w_lt
                if (y % 3 == 0) and ((x + y * 5) % 8 in (0, 1)):
                    col = w_md
                c.set(x, y, col)
    c.hline(4, 42, 11, w_top)
    c.vline(4, 11, 20, w_top)
    # 1px Front tabletop bevel highlight (y=21) & overhang shadow (y=22)
    c.hline(4, 43, 21, w_top)
    c.set(3, 21, w_out)
    c.set(44, 21, w_out)
    c.hline(3, 44, 22, w_out)

    # --- 2. Dark Felt Calligraphy Under-Mat (Shitajiki, x=14..32, y=12..20) ---
    c.fill_rect(14, 12, 32, 20, P["navy"][0])
    c.hline(14, 32, 12, P["kuro"][0])
    c.hline(14, 32, 20, P["kuro"][0])

    # --- 3. Crisp White Washi Paper with Ink Calligraphy & Iron Paperweight (x=16..30, y=12..20) ---
    for y in range(12, 20):
        for x in range(16, 31):
            col = P["white"][6] if (x + y < 42) else P["white"][5]
            if x == 30 or y == 19:
                col = P["coolwhite"][4]
            c.set(x, y, col)
    # Slightly curled lower-right paper corner nuance
    c.set(30, 19, P["white"][6])

    # Heavy Cast-Iron Bar Paperweight (Bunchin) across top of paper (x=17..29, y=12..13)
    c.hline(17, 29, 12, P["kuro"][2])
    c.hline(17, 29, 13, P["kuro"][0])
    c.hline(18, 24, 12, P["steel"][4])  # metallic sheen
    c.set(23, 12, P["yellow"][4])       # brass center lifting knob!

    # Bold Sumi-Ink Kanji Brushstrokes Arranged in 2 Vertical Columns (right-to-left traditional order)
    ink_blk = P["kuro"][0]
    ink_gry = P["kuro"][2]
    # Right column characters (x=25..28, y=14..18)
    c.hline(25, 28, 14, ink_blk)
    c.vline(27, 14, 16, ink_blk)
    c.set(25, 15, ink_gry)
    c.set(28, 16, ink_blk)
    c.hline(25, 27, 17, ink_blk)
    c.set(26, 18, ink_gry)
    # Left column characters (x=20..23, y=14..18)
    c.hline(20, 22, 14, ink_blk)
    c.set(21, 15, ink_blk)
    c.hline(20, 23, 16, ink_blk)
    c.set(22, 17, ink_blk)
    c.set(20, 17, ink_gry)
    # Tiny bright red vermilion artist seal (Rakkan) in lower-left of sheet!
    c.set(18, 18, P["red"][3])

    # --- 4. Black Slate Inkstone (Suzuri), Inkstick & Porcelain Water Dropper (x=34..42, y=11..20) ---
    # Tiny round blue-and-white ceramic water dropper (Suiteki, x=35..37, y=11..13)
    c.fill_rect(35, 11, 37, 12, P["white"][6])
    c.set(36, 12, P["blue"][3])
    c.set(35, 12, P["blue"][4])
    c.hline(35, 37, 13, w_out)

    # Carved Black Slate Suzuri Inkstone (x=34..40, y=14..20)
    c.fill_rect(34, 14, 40, 19, P["kuro"][2])
    c.stroke_rect(34, 14, 40, 20, P["kuro"][0])
    # Recessed wet ink pool (Umi) at upper end of inkstone (x=35..39, y=15..16)
    c.fill_rect(35, 15, 39, 16, P["kuro"][0])
    c.set(36, 15, P["steel"][5])  # wet liquid ink reflection glint!
    # Grinding slope (Oka, y=17..18) + angled black Sumi inkstick resting across lower-right corner
    c.fill_rect(35, 17, 39, 18, P["kuro"][1])
    # Solid sumi inkstick with tiny gold-leaf maker stamp (x=38..41, y=17..19)
    c.line(38, 17, 41, 19, P["kuro"][0])
    c.line(39, 17, 41, 18, P["kuro"][3])
    c.set(39, 18, P["yellow"][4])

    # --- 5. Hanging Wooden Brush Rack (Fudekake) with 3 Bamboo Fude Brushes (left side, x=5..13, y=2..18) ---
    # Solid wooden base feet resting on left end of tabletop (x=5..13, y=16..18)
    c.hline(5, 13, 17, w_dk)
    c.hline(5, 13, 18, w_out)
    c.set(6, 16, w_top)
    c.set(12, 16, w_top)

    # Twin slender dark-wood upright posts (x=5 and x=13, y=3..17)
    c.vline(5, 3, 17, w_out)
    c.vline(6, 4, 17, P["wood"][3])
    c.vline(13, 3, 17, w_out)

    # Ornate carved top crossbar with upturned ends (x=4..14, y=2..4)
    c.hline(4, 14, 2, w_top)
    c.hline(5, 13, 3, w_out)
    c.set(4, 2, w_out)
    c.set(14, 2, w_out)

    # 3 Hanging Bamboo Calligraphy Brushes (x=7, x=9, x=11) suspended vertically from hooks!
    brushes = [
        # (bx, shaft_y1, shaft_y2, tip_color, inked_tip)
        (8, 4, 11, P["white"][6], True),    # Large horse/goat-hair brush dipped in ink
        (10, 4, 10, P["cream"][4], False),  # Medium weasel-hair brown/gold brush
        (12, 4, 9, P["white"][6], False),   # Fine detail kanafude brush
    ]
    for bx, sy1, sy2, tcol, dipped in brushes:
        c.set(bx, 3, P["yellow"][4])  # tiny brass hanging loop
        for by in range(sy1, sy2 + 1):
            c.set(bx, by, P["straw"][4] if by % 3 != 0 else P["straw"][2])
        c.set(bx, sy2 + 1, P["kuro"][0])    # dark horn ferrule collar
        c.set(bx, sy2 + 2, tcol)            # brush hair belly
        c.set(bx, sy2 + 3, P["kuro"][0] if dipped else tcol)  # tapered brush tip!

    c.save("jp-j07-calligraphy-desk")


# ==============================================================================
# 8. jp-j07-shogi-board-floor (32x32, 2x2, Class B)
# Thick golden kaya-wood floor shogi board on four carved feet with pentagonal
# wooden shogi pieces mid-game and side piece stands (komadai).
# ==============================================================================
def gen_shogi_board_floor() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under shogi-ban feet and twin komadai stands
    c.fill_ellipse(15.5, 27.5, 10.5, 2.2, sh)
    c.fill_rect(1, 15, 6, 17, sh)
    c.fill_rect(25, 25, 30, 27, sh)

    ky_out = P["wood"][1]
    ky_dk = P["cedar"][2]
    ky_md = P["yellow"][2]
    ky_gd = P["yellow"][3]
    ky_lt = P["straw"][5]
    ky_hi = P["yellow"][4]
    ky_top = P["cream"][5]

    # --- 1. Upper-Left Opponent's Komadai Side Piece Stand (x=1..5, y=7..16) ---
    # 4px-deep 3/4 square golden top (x=1..5, y=7..10)
    c.fill_rect(1, 7, 5, 10, ky_lt)
    c.stroke_rect(1, 7, 5, 11, ky_out)
    c.hline(2, 4, 10, ky_hi)
    # Two captured shogi pieces sitting on opponent's komadai
    c.set(2, 8, P["cream"][6])
    c.set(4, 9, P["cream"][6])
    # Turned central wooden pillar & square base foot (y=11..16)
    c.vline(3, 11, 14, ky_gd)
    c.vline(2, 12, 14, ky_out)
    c.vline(4, 12, 14, ky_out)
    c.hline(1, 5, 15, ky_gd)
    c.hline(1, 5, 16, ky_out)

    # --- 2. Thick Golden Kaya-Wood Shogi Board (Shogi-ban, x=7..24, y=5..28) ---
    # Four Carved Octagonal Kuchinashi (Gardenia-Pod) Feet underneath board (y=24..28)
    # Rear feet hints (x=9..10 and x=21..22, y=24..25)
    c.fill_rect(9, 24, 10, 25, ky_out)
    c.fill_rect(21, 24, 22, 25, ky_out)
    # Front bulbous carved feet (x=7..10 and x=21..24, y=24..28)
    for fx in (7, 21):
        c.fill_rect(fx, 25, fx + 3, 27, ky_gd)
        c.vline(fx, 25, 27, ky_out)
        c.vline(fx + 3, 25, 27, ky_out)
        c.set(fx + 1, 26, ky_hi)
        c.hline(fx + 1, fx + 2, 28, ky_out)

    # 3/4 Top Playing Surface (x=7..24, y=5..17, 13px deep!)
    for y in range(5, 18):
        for x in range(7, 25):
            if x == 7 or x == 24 or y == 5:
                c.set(x, y, ky_out)
            else:
                # Luminous honey-gold kaya wood top with fine 9x9 dark-lacquer grid lines
                is_vline = (x in (10, 13, 16, 19, 22))
                is_hline = (y in (8, 11, 14))
                if is_vline or is_hline:
                    col = P["cedar"][3]
                else:
                    col = ky_top if (x + y < 27) else ky_lt
                c.set(x, y, col)

    # Pentagonal Wooden Shogi Pieces (Koma) Mid-Game!
    # Rendered as crisp pale-ivory/boxwood pentagon tiles with dark/red ink calligraphy accents
    koma_body = P["cream"][6]
    koma_edge = P["cedar"][3]
    koma_ink = P["darkwood"][1]
    koma_prom = P["red"][3]  # promoted dragon/tokin red kanji!

    # Top side army (pointing downward, y=6..10)
    top_pieces = [
        (9, 6, False), (12, 6, False), (15, 6, False), (18, 7, False), (21, 6, False),
        (11, 9, False), (15, 9, True), (19, 10, False), (22, 9, False),
    ]
    for px, py, prom in top_pieces:
        c.set(px, py, koma_body)
        c.set(px + 1, py, koma_ink if not prom else koma_prom)
        c.set(px, py + 1, koma_edge)

    # Bottom side army (pointing upward, y=12..16)
    bot_pieces = [
        (9, 13, False), (13, 12, True), (17, 13, False), (20, 12, False),
        (9, 15, False), (12, 16, False), (15, 15, False), (18, 16, False), (21, 15, False),
    ]
    for px, py, prom in bot_pieces:
        c.set(px, py, koma_body)
        c.set(px + 1, py, koma_ink if not prom else koma_prom)
        c.set(px + 1, py - 1, koma_body)

    # Crisp 1px Front Edge Bevel Highlight (y=18)
    c.hline(7, 24, 18, P["yellow"][5])
    c.set(7, 18, ky_out)
    c.set(24, 18, ky_out)
    c.set(23, 18, ky_hi)

    # Massive Solid 6px Thick Kaya Timber Front Block Face (x=7..24, y=19..24)
    for y in range(19, 25):
        for x in range(7, 25):
            if x == 7 or x == 24 or y == 24:
                c.set(x, y, ky_out)
            else:
                # Subtle vertical end-grain kaya wood rings on thick front block
                if x < 16:
                    col = ky_hi if (x % 3 != 0 and y < 23) else ky_gd
                else:
                    col = ky_gd if (x % 3 != 0 and y < 23) else ky_md
                if y == 23:
                    col = ky_md if x < 16 else ky_dk
                c.set(x, y, col)

    # --- 3. Lower-Right Player's Komadai Side Piece Stand (x=26..30, y=16..26) ---
    c.fill_rect(26, 16, 30, 19, ky_lt)
    c.stroke_rect(26, 16, 30, 20, ky_out)
    c.hline(27, 29, 19, ky_hi)
    # 3 captured shogi pieces arranged neatly on player's komadai
    c.set(27, 17, koma_body)
    c.set(29, 17, koma_body)
    c.set(28, 18, koma_body)
    # Pedestal post & base foot (y=21..26)
    c.vline(28, 21, 24, ky_gd)
    c.vline(27, 21, 24, ky_out)
    c.vline(29, 21, 24, ky_out)
    c.hline(26, 30, 25, ky_gd)
    c.hline(26, 30, 26, ky_out)

    c.save("jp-j07-shogi-board-floor")


# ==============================================================================
# 9. jp-j07-go-board-floor (32x32, 2x2, Class B)
# Thick golden-wood traditional floor goban Go board on four feet with black
# and white stones arranged in crisp pattern and two round wooden stone bowls
# alongside.
# ==============================================================================
def gen_go_board_floor() -> None:
    c = Canvas(32, 32)
    sh = P["kuro"][1]

    # Floor contact shadow under Goban feet and two round Goke bowls
    c.fill_ellipse(12.5, 27.5, 10.5, 2.2, sh)
    c.fill_ellipse(27.0, 15.5, 3.8, 2.0, sh)
    c.fill_ellipse(27.0, 25.0, 4.0, 2.2, sh)

    gb_out = P["darkwood"][0]
    gb_dk = P["floorwood"][2]
    gb_md = P["floorwood"][3]
    gb_lt = P["floorwood"][4]
    gb_hi = P["floorwood"][5]
    gb_top = P["cedar"][6]

    # --- 1. Thick Golden-Amber Katsura/Kaya Floor Goban (x=3..22, y=5..28) ---
    # Four Carved Gardenia Feet under Goban (x=4..7 and x=18..21, y=24..28)
    c.fill_rect(6, 24, 7, 25, gb_out)
    c.fill_rect(18, 24, 19, 25, gb_out)
    for fx in (4, 18):
        c.fill_rect(fx, 25, fx + 3, 27, gb_lt)
        c.vline(fx, 25, 27, gb_out)
        c.vline(fx + 3, 25, 27, gb_out)
        c.set(fx + 1, 26, gb_hi)
        c.hline(fx + 1, fx + 2, 28, gb_out)

    # 3/4 Square Top Playing Grid (x=3..22, y=5..17, 20x13 px)
    for y in range(5, 18):
        for x in range(3, 23):
            if x == 3 or x == 22 or y == 5:
                c.set(x, y, gb_out)
            else:
                # Fine 19x19 Goban grid ruling cue
                is_grid = (x in (6, 9, 12, 15, 18, 20)) or (y in (7, 10, 13, 15))
                if is_grid:
                    col = P["cedar"][3]
                else:
                    col = P["cream"][5] if (x + y < 23) else gb_top
                c.set(x, y, col)

    # Crisp Black (Nachiguro Slate) and White (Hyuga Clamshell) Go Stones in Joseki Territory Pattern!
    st_blk = P["kuro"][0]
    st_blk_hi = P["kuro"][3]
    st_wht = P["white"][6]
    st_wht_sh = P["coolwhite"][4]

    black_stones = [
        (6, 7), (8, 7), (7, 9), (9, 8), (11, 8),
        (14, 11), (16, 10), (15, 12), (17, 12), (19, 11),
        (7, 14), (9, 15), (12, 14), (18, 15),
    ]
    white_stones = [
        (15, 7), (17, 7), (16, 9), (19, 8), (13, 9),
        (6, 11), (8, 12), (10, 11), (11, 13), (9, 13),
        (14, 14), (16, 15), (15, 16), (19, 14),
    ]
    for bx, by in black_stones:
        c.set(bx, by, st_blk)
    # Subtle tiny top-left sheen on a couple prominent black clusters
    c.set(14, 11, st_blk_hi)
    c.set(6, 7, st_blk_hi)

    for wx, wy in white_stones:
        c.set(wx, wy, st_wht)
    c.set(17, 7, st_wht_sh)
    c.set(19, 14, st_wht_sh)

    # 1px Sunlit Front Edge Bevel (y=18)
    c.hline(3, 22, 18, P["cream"][5])
    c.set(3, 18, gb_out)
    c.set(22, 18, gb_out)

    # Solid 6px Thick Amber-Wood Goban Front Block Face (x=3..22, y=19..24)
    for y in range(19, 25):
        for x in range(3, 23):
            if x == 3 or x == 22 or y == 24:
                c.set(x, y, gb_out)
            else:
                if x < 13:
                    col = gb_hi if (y < 22 and x % 4 != 0) else gb_lt
                else:
                    col = gb_lt if (y < 22 and x % 4 != 0) else gb_md
                if y == 23:
                    col = gb_dk
                c.set(x, y, col)

    # --- 2. Two Round Turned-Chestnut Wooden Stone Bowls (Goke) Alongside (x=24..30) ---
    bw_out = P["darkwood"][0]
    bw_dk = P["cha"][2]
    bw_md = P["cha"][3]
    bw_lt = P["cha"][4]
    bw_hi = P["cha"][5]

    def draw_goke_bowl(cx_i: int, top_y: int, white_stones_inside: bool) -> None:
        """Draws a plump lathe-turned round wooden Go stone bowl (7x7 px) brimming with stones."""
        # 3/4 Open circular rim (y = top_y .. top_y+2)
        c.hline(cx_i - 2, cx_i + 2, top_y, bw_out)
        c.hline(cx_i - 3, cx_i + 3, top_y + 1, bw_lt)
        c.set(cx_i - 3, top_y + 1, bw_out)
        c.set(cx_i + 3, top_y + 1, bw_out)
        # Stones heaped inside bowl mouth!
        if white_stones_inside:
            c.hline(cx_i - 2, cx_i + 2, top_y + 1, st_wht)
            c.set(cx_i + 2, top_y + 1, st_wht_sh)
            c.hline(cx_i - 2, cx_i + 2, top_y + 2, st_wht_sh)
            c.set(cx_i - 1, top_y + 2, st_wht)
        else:
            c.hline(cx_i - 2, cx_i + 2, top_y + 1, st_blk)
            c.set(cx_i - 1, top_y + 1, st_blk_hi)
            c.hline(cx_i - 2, cx_i + 2, top_y + 2, st_blk)
            c.set(cx_i + 1, top_y + 2, P["kuro"][2])
        c.set(cx_i - 3, top_y + 2, bw_out)
        c.set(cx_i + 3, top_y + 2, bw_out)

        # Plump curved lathe-turned wooden belly (y = top_y+3 .. top_y+6)
        c.hline(cx_i - 2, cx_i + 2, top_y + 3, bw_hi)
        c.set(cx_i - 3, top_y + 3, bw_out)
        c.set(cx_i + 3, top_y + 3, bw_out)
        for dy, inset in ((4, 0), (5, 0), (6, 1)):
            yy = top_y + dy
            for x in range(cx_i - 3 + inset, cx_i + 4 - inset):
                if x == cx_i - 3 + inset or x == cx_i + 3 - inset or dy == 6:
                    c.set(x, yy, bw_out)
                elif x < cx_i:
                    c.set(x, yy, bw_hi if dy == 4 else bw_lt)
                elif x == cx_i:
                    c.set(x, yy, bw_md)
                else:
                    c.set(x, yy, bw_dk)

    # Upper Goke Bowl (x=24..30, y=9..15): Black stones
    draw_goke_bowl(27, 9, white_stones_inside=False)
    # Lower Goke Bowl (x=24..30, y=18..24): White stones
    draw_goke_bowl(27, 18, white_stones_inside=True)

    c.save("jp-j07-go-board-floor")


# ==============================================================================
# 10. jp-j07-koto-harp-stand (64x32, 4x2, Class B)
# Long curved paulownia wood 13-string Japanese koto zither resting horizontally
# on crimson silk cushions with white ivory movable bridges (ji) lined along
# the strings.
# ==============================================================================
def gen_koto_harp_stand() -> None:
    c = Canvas(64, 32)
    sh = P["kuro"][1]

    # Floor contact shadow spanning beneath cushions & arched koto soundbox
    c.fill_rect(3, 24, 60, 26, sh)
    c.hline(5, 16, 27, sh)
    c.hline(47, 59, 27, sh)

    rd_out = P["red"][0]
    rd_dk = P["red"][1]
    rd_md = P["red"][2]
    rd_lt = P["red"][3]
    rd_hi = P["red"][4]
    gd_lt = P["yellow"][3]
    gd_hi = P["yellow"][4]

    # --- 1. Crimson Silk Brocade Cushions / Supports at Tail (Left) & Head (Right) ---
    # Left crimson silk tail pillow (x=4..14, y=18..26)
    for y in range(18, 27):
        for x in range(4, 15):
            if (x in (4, 14)) and (y in (18, 26)):
                continue
            if x == 4 or x == 14 or y == 26:
                c.set(x, y, rd_out)
            elif y <= 22:
                c.set(x, y, rd_hi if (x + y < 29) else rd_lt)
            elif y == 23:
                c.set(x, y, rd_hi)  # plump cushion seam ridge
            else:
                c.set(x, y, rd_md if x < 10 else rd_dk)
    # Golden silk corner tassels & brocade dots on left cushion
    c.set(4, 25, gd_hi)
    c.set(14, 25, gd_lt)
    c.set(7, 24, gd_hi)
    c.set(11, 24, gd_lt)

    # Right crimson-and-gold brocade head stand cushion (Nekomashi / Makura-dai, x=48..59, y=16..26)
    for y in range(16, 27):
        for x in range(48, 60):
            if (x in (48, 59)) and (y in (16, 26)):
                continue
            if x == 48 or x == 59 or y == 26:
                c.set(x, y, rd_out)
            elif y <= 21:
                c.set(x, y, rd_hi if x < 54 else rd_lt)
            elif y == 22:
                c.set(x, y, gd_hi if x % 2 == 0 else rd_hi)  # gold brocade piping!
            else:
                c.set(x, y, rd_md if x < 55 else rd_dk)
    c.set(48, 25, gd_hi)
    c.set(59, 25, gd_lt)
    c.set(51, 24, gd_hi)
    c.set(55, 24, gd_lt)

    # --- 2. Long Gently-Arched Paulownia Wood (Kiri) 13-String Koto Body (x=2..61) ---
    kr_out = P["darkwood"][0]
    kr_dk = P["wood"][2]
    kr_md = P["cedar"][3]
    kr_lt = P["cedar"][4]
    kr_hi = P["cedar"][5]
    kr_top = P["cedar"][6]

    def arch_top_y(x: int) -> int:
        """Gentle traditional longitudinal camber of the 6-foot koto soundboard."""
        # Rises 2px higher across center (x=18..45 -> y=8), tapering down to y=10 at ends
        t = (x - 31.5) / 29.5
        return 8 + int(round(2.1 * (t * t)))

    # Paint 3/4 arched soundboard top (9px deep: top_y .. top_y+8),
    # 1px front bevel (top_y+9), and 3px front hollow-box side wall (top_y+10 .. top_y+12)
    for x in range(2, 62):
        ty = arch_top_y(x)
        by = ty + 12
        for y in range(ty, by + 1):
            dy = y - ty
            if x in (2, 61) or dy in (0, 12):
                c.set(x, y, kr_out)
            elif dy <= 8:
                # Warm scorched paulownia (yakigiri) wood soundboard with subtle swirling mokume rings
                wave = math.sin(x * 0.24) + math.cos((dy - 4) * 0.75)
                if wave > 1.0:
                    col = kr_hi
                elif wave > -0.45:
                    col = kr_lt
                else:
                    col = kr_md
                c.set(x, y, col)
            elif dy == 9:
                # Crisp 1px front rosewood/paulownia edge bevel highlight
                c.set(x, y, kr_top if x < 46 else kr_hi)
            elif dy == 10:
                c.set(x, y, kr_md if x < 46 else kr_dk)
            else:
                c.set(x, y, kr_dk)

    # --- 3. Ornate Right Head Cover (Kuchimae Silk Brocade, x=53..60) & Ryukaku Saddle ---
    for x in range(53, 61):
        ty = arch_top_y(x)
        for dy in range(1, 10):
            y = ty + dy
            if x == 53:
                c.set(x, y, gd_hi)  # gold brocade border band
            elif dy in (1, 9) or x == 60:
                c.set(x, y, rd_md)
            else:
                c.set(x, y, gd_hi if (x + dy) % 4 == 0 else (rd_hi if dy < 6 else rd_lt))

    # Dark rosewood Ryukaku (Dragon Horn) fixed right bridge at x=51..52
    for x in (51, 52):
        ty = arch_top_y(x)
        c.vline(x, ty + 1, ty + 8, P["darkwood"][1] if x == 52 else P["darkwood"][3])
        c.set(x, ty + 1, P["cream"][5])

    # --- 4. Left Tail Nut (Unokubi, x=9..10) & Gathered Crimson Silk String Cords (x=3..8) ---
    for x in (9, 10):
        ty = arch_top_y(x)
        c.vline(x, ty + 1, ty + 8, P["darkwood"][1] if x == 9 else P["darkwood"][3])
        c.set(x, ty + 1, P["cream"][5])

    # Bound crimson & gold tail strings converging left + decorative silk tail-cord knot
    for x in range(3, 9):
        ty = arch_top_y(x)
        for dy in (2, 4, 6, 8):
            c.set(x, ty + dy, rd_lt if dy < 6 else rd_md)
    c.vline(7, 17, 22, rd_hi)
    c.set(6, 21, gd_hi)
    c.set(8, 22, gd_hi)

    # --- 5. Smooth Taut Horizontal Golden-Silk Strings Across Soundboard (x=11..50) ---
    # Continuous warm golden-tan string courses (dy = 2, 4, 6, 8) without checkerboard noise
    for x in range(11, 51):
        ty = arch_top_y(x)
        for dy in (2, 4, 6, 8):
            c.set(x, ty + dy, P["cedar"][6] if dy <= 4 else P["straw"][4])

    # --- 6. Iconic Diagonal Cascade of 13 White Ivory Movable Bridges (Koto-Ji)! ---
    # Bright pure-white inverted-V ivory bridges popping cleanly against warm amber paulownia wood!
    ji_positions = [
        (47, 1), (44, 2), (41, 3), (38, 4), (35, 5), (32, 6), (29, 7), (26, 8),
        (23, 2), (20, 4), (17, 5), (14, 7),
    ]
    for jx, jdy in ji_positions:
        jy = arch_top_y(jx) + jdy
        c.set(jx + 1, jy + 1, P["darkwood"][1])  # crisp 1px contact shadow on wood
        c.set(jx, jy, P["white"][6])             # ivory bridge apex
        c.set(jx, jy + 1, P["white"][5])         # right leg
        c.set(jx - 1, jy + 1, P["coolwhite"][4]) # left leg

    # --- 7. Small Crimson Velvet Plectrum Tray with 3 White Ivory Finger Picks (Tsume) in Front ---
    # Placed cleanly on floor at front-center (x=27..35, y=24..28) for unmistakable koto storytelling!
    c.fill_rect(27, 25, 35, 28, sh)
    c.fill_rect(27, 24, 34, 27, P["maple"][1])
    c.stroke_rect(27, 24, 34, 27, kr_out)
    # Three tiny square white ivory koto-tsume finger picks with red leather rings!
    for px in (29, 31, 33):
        c.set(px, 25, P["white"][6])
        c.set(px, 26, P["red"][3])

    c.save("jp-j07-koto-harp-stand")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-tokonoma-alcove", 4, 3, "A"),
    ("jp-j07-kakejiku-tiger", 2, 3, "A"),
    ("jp-j07-bonsai-pine-stand", 2, 2, "B"),
    ("jp-j07-tea-ceremony-set", 2, 2, "B"),
    ("jp-j07-kabuto-display", 2, 2, "B"),
    ("jp-j07-kokeshi-shelf", 2, 2, "B"),
    ("jp-j07-calligraphy-desk", 3, 2, "B"),
    ("jp-j07-shogi-board-floor", 2, 2, "B"),
    ("jp-j07-go-board-floor", 2, 2, "B"),
    ("jp-j07-koto-harp-stand", 4, 2, "B"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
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
        "J07 Tatami, Kominka & Garden - Batch j07_b03 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j07-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_tokonoma_alcove()
    gen_kakejiku_tiger()
    gen_bonsai_pine_stand()
    gen_tea_ceremony_set()
    gen_kabuto_display()
    gen_kokeshi_shelf()
    gen_calligraphy_desk()
    gen_shogi_board_floor()
    gen_go_board_floor()
    gen_koto_harp_stand()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
