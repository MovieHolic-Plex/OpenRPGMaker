#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b04
(마츠리 제등 提灯·깃발·홍백막·야간 조명 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Strict Form-Class Physical-Depth 3/4 top-down orthographic (Classes A & C).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-chochin-str-h", 4, 1, "C"),
    ("jp-j04-chochin-str-v", 1, 3, "C"),
    ("jp-j04-chochin-wall-lg", 4, 3, "A"),
    ("jp-j04-kohaku-curtain-h", 4, 2, "A"),
    ("jp-j04-nobori-matsuri-r", 2, 3, "C"),
    ("jp-j04-nobori-natsu-b", 2, 3, "C"),
    ("jp-j04-bulb-pole-fest", 1, 3, "C"),
    ("jp-j04-paper-lantern-tr", 1, 2, "A"),
    ("jp-j04-toro-nagashi-boat", 3, 1, "C"),
    ("jp-j04-generator-fest", 2, 2, "A"),
]


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = CLEAR
            else:
                assert c[:3] in ALLOWED_RGB, f"Illegal color {c}"
                assert c[:3] != (0, 0, 0), "Pure black forbidden"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def bitmap(self, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Reusable Festival Lantern & Prop Drawing Helpers
# ---------------------------------------------------------------------------

def draw_small_chochin(
    cv: Canvas,
    cx: int,
    top_y: int,
    style: str = "kohaku_h",
) -> None:
    """
    Draw a plump 9x11 glowing matsuri chochin centered at cx, starting at top_y.
    top_y+0: top cap (5px wide: cx-2..cx+2)
    top_y+1..top_y+8: paper lantern body (7px -> 9px -> 9px -> 7px rounded oval)
    top_y+9: bottom cap (5px wide)
    top_y+10: bottom gold tassel dot
    """
    k0, k1, k2 = P["kuro"][0], P["kuro"][1], P["kuro"][2]
    r0, r1, r2, r3, r4, r5 = P["red"]
    o3, o4, o5 = P["orange"][3], P["orange"][4], P["orange"][5]
    y3, y4, y5 = P["yellow"][3], P["yellow"][4], P["yellow"][5]
    c3, c4, c5, c6 = P["cream"][3], P["cream"][4], P["cream"][5], P["cream"][6]
    m0 = P["maple"][0]

    # Top lacquer collar (3/4 oval rim)
    cv.hline(cx - 2, cx + 2, top_y, k1)
    cv.set(cx - 1, top_y, k2)
    cv.set(cx, top_y, y3)
    cv.set(cx + 2, top_y, k0)

    # Body spans dy = 1..8
    row_spans = {
        1: (-3, 3),
        2: (-4, 4),
        3: (-4, 4),
        4: (-4, 4),
        5: (-4, 4),
        6: (-4, 4),
        7: (-4, 4),
        8: (-3, 3),
    }

    for dy in range(1, 9):
        dx0, dx1 = row_spans[dy]
        is_rib = (dy in (3, 6))
        for dx in range(dx0, dx1 + 1):
            # Determine whether pixel belongs to red or white/cream paper zone
            if style == "kohaku_h":
                is_red = dy <= 4
            elif style == "kohaku_v":
                is_red = dx in (-4, -3, 0, 1, 4)
            elif style == "crimson_band":
                is_red = dy in (1, 2, 7, 8)
            else:  # warm_red
                is_red = dy not in (4, 5)

            is_left_edge = dx == dx0
            is_right_edge = dx == dx1

            if is_red:
                if is_right_edge:
                    col = m0 if dy >= 6 else r1
                elif is_left_edge:
                    col = r2 if dy >= 6 else r3
                elif dx in (-1, 0) and dy in (3, 4, 5):
                    col = o5 if not is_rib else o4
                elif dx <= 1 and dy <= 6:
                    col = r4 if not is_rib else r3
                else:
                    col = r3 if not is_rib else r2
            else:
                if is_right_edge:
                    col = c3 if dy < 7 else P["cream"][2]
                elif is_left_edge:
                    col = c5
                elif dx in (-1, 0, 1) and dy in (3, 4, 5, 6):
                    col = y5 if (dx in (-1, 0) and not is_rib) else c6
                elif dx <= 1:
                    col = c6 if not is_rib else c5
                else:
                    col = c5 if not is_rib else c4

            cv.set(cx + dx, top_y + dy, col)

    # Brush crest / kanji stroke accent in middle so lantern reads authentically Japanese
    if style == "crimson_band":
        cv.set(cx, top_y + 3, r2)
        cv.hline(cx - 1, cx + 1, top_y + 4, k1)
        cv.set(cx, top_y + 5, k1)
        cv.set(cx, top_y + 6, r2)
    elif style == "kohaku_h":
        # Crisp glowing core highlight + subtle dark kamon dot on lower cream half
        cv.set(cx - 1, top_y + 3, o5)
        cv.set(cx, top_y + 6, r2)
        cv.set(cx + 1, top_y + 6, r3)

    # Bottom lacquer collar & warm gold tassel
    cv.hline(cx - 2, cx + 2, top_y + 9, k0)
    cv.set(cx - 1, top_y + 9, k1)
    cv.set(cx, top_y + 9, y3)
    if top_y + 10 < cv.h:
        cv.set(cx, top_y + 10, y4)


# ---------------------------------------------------------------------------
# 1. jp-j04-chochin-str-h (64x16, 4x1, Class C)
# ---------------------------------------------------------------------------

def gen_chochin_str_h() -> None:
    cv = Canvas(64, 16)
    k0, k1, k2 = P["kuro"][0], P["kuro"][1], P["kuro"][2]
    y3, y4, y5 = P["yellow"][3], P["yellow"][4], P["yellow"][5]
    o4 = P["orange"][4]
    r3, r4 = P["red"][3], P["red"][4]
    w5 = P["white"][5]

    # Catenary overhead power/rope cord spanning x=0..63 seamlessly
    def cord_y(x: int) -> int:
        if x < 5 or x > 58:
            return 1
        if x < 16 or x > 47:
            return 2
        return 3

    for x in range(64):
        cy = cord_y(x)
        cv.set(x, cy, k1 if (x % 3 != 0) else k2)
        # Subtle red-white festive twine wrap intervals between lanterns
        if x in (12, 25, 38, 51):
            cv.set(x, cy, r4)
            cv.set(x + 1, cord_y(x + 1), w5)

    # End tie-knots & small glowing pilot bulbs between chochin
    cv.rect(0, 0, 1, 2, k0)
    cv.set(1, 1, r3)
    cv.rect(62, 0, 63, 2, k0)
    cv.set(62, 1, r3)

    for bx in (13, 26, 39, 52):
        by = cord_y(bx)
        cv.set(bx, by + 1, y5)
        cv.set(bx, by + 2, o4)

    # Five warmly glowing chochin lanterns across the 64px span
    specs = [
        (6, 3, "kohaku_h"),
        (19, 4, "crimson_band"),
        (32, 4, "kohaku_v"),
        (45, 4, "crimson_band"),
        (58, 3, "kohaku_h"),
    ]
    for cx, ly, st in specs:
        cy = cord_y(cx)
        cv.vline(cx, cy + 1, ly, k0)
        cv.set(cx, ly - 1, y3)
        draw_small_chochin(cv, cx, ly, style=st)

    cv.save("jp-j04-chochin-str-h")


# ---------------------------------------------------------------------------
# 2. jp-j04-chochin-str-v (16x48, 1x3, Class C)
# ---------------------------------------------------------------------------

def gen_chochin_str_v() -> None:
    cv = Canvas(16, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    f1, f2, f3, f4, f5 = P["foliage"][1], P["foliage"][2], P["foliage"][3], P["foliage"][4], P["foliage"][5]
    st2, st3, st4, st5 = P["straw"][2], P["straw"][3], P["straw"][4], P["straw"][5]
    w1, w2, w3, w4, w5 = P["wood"][1], P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    k0, k1, k2 = P["kuro"][0], P["kuro"][1], P["kuro"][2]
    r3, r4 = P["red"][3], P["red"][4]
    wh5 = P["white"][5]
    o4 = P["orange"][4]
    y4 = P["yellow"][4]

    # 3/4 Bottom-right contact shadow
    cv.rect(4, 45, 14, 46, sh0)
    cv.hline(5, 13, 47, sh1)

    # Wooden crossed post stand & sandbag weight at base (y=41..46, x=1..8)
    cv.rect(1, 42, 8, 43, w4)   # 3/4 top surface of base block
    cv.hline(1, 8, 41, w5)
    cv.rect(1, 44, 8, 45, w2)   # front face of wooden base
    cv.set(1, 45, w1)
    cv.set(8, 45, w1)
    # Woven straw sandbag stabilizing base
    cv.rect(5, 42, 9, 44, st3)
    cv.hline(5, 8, 42, st4)
    cv.set(9, 44, st2)

    # Vertical green bamboo pole (x=2..4, y=2..43)
    for y in range(2, 43):
        if y in (9, 19, 29, 39):
            # Bamboo node ring
            cv.set(2, y, st4)
            cv.set(3, y, st5)
            cv.set(4, y, f2)
        else:
            cv.set(2, y, f5)
            cv.set(3, y, f4)
            cv.set(4, y, f2)
            # Warm lantern light spill onto right side of bamboo pole!
            if (6 <= y <= 13) or (16 <= y <= 23) or (26 <= y <= 33) or (36 <= y <= 42):
                cv.set(4, y, o4 if (y % 2 == 0) else f3)

    # Top bamboo finial & horizontal wooden/bamboo hanger arm (y=1..4)
    cv.rect(2, 1, 4, 2, st4)
    cv.hline(4, 13, 2, w4)
    cv.hline(4, 13, 3, w2)
    cv.set(13, 2, y4)
    # Diagonal strut brace
    cv.set(5, 4, w3)
    cv.set(6, 3, w3)
    # Festive red-white cord tie at pole top
    cv.set(2, 4, r4)
    cv.set(3, 4, wh5)
    cv.set(4, 4, r3)

    # Vertical hanging electric cord at cx=10
    cv.vline(10, 3, 43, k1)

    # Column of four glowing crimson-and-cream lanterns (each 9px wide x 9px tall)
    lantern_ys = [4, 14, 24, 34]
    styles = ["crimson_band", "kohaku_h", "crimson_band", "kohaku_h"]
    for idx, ly in enumerate(lantern_ys):
        # Horizontal tie wire stabilizing lantern collar to bamboo pole
        cv.hline(5, 8, ly, k2)
        # Draw compact 9x9 chochin centered at cx=10 (x=6..14)
        st = styles[idx]
        cv.hline(8, 12, ly, k1)
        cv.set(10, ly, y4)
        for dy in range(1, 8):
            dx0, dx1 = (-3, 3) if dy in (1, 7) else (-4, 4)
            is_rib = (dy in (3, 5))
            for dx in range(dx0, dx1 + 1):
                if st == "crimson_band":
                    is_red = dy in (1, 2, 6, 7)
                else:
                    is_red = dy <= 3
                if is_red:
                    if dx == dx1:
                        col = P["maple"][0]
                    elif dx == dx0:
                        col = P["red"][3]
                    elif dx in (-1, 0) and dy in (3, 4):
                        col = P["orange"][5]
                    else:
                        col = P["red"][4] if (dx <= 1 and not is_rib) else P["red"][2]
                else:
                    if dx == dx1:
                        col = P["cream"][3]
                    elif dx in (-1, 0, 1) and dy in (3, 4, 5):
                        col = P["yellow"][5] if not is_rib else P["cream"][6]
                    else:
                        col = P["cream"][6] if dx <= 1 else P["cream"][4]
                cv.set(10 + dx, ly + dy, col)
        if st == "crimson_band":
            cv.vline(10, ly + 3, ly + 5, k1)
            cv.set(9, ly + 4, P["red"][2])
        else:
            cv.set(10, ly + 5, P["red"][3])
        cv.hline(8, 12, ly + 8, k0)
        cv.set(10, ly + 8, y4)

    # Bottom tassel under 4th lantern
    cv.set(10, 43, P["red"][4])
    cv.set(10, 44, y4)

    cv.save("jp-j04-chochin-str-v")


# ---------------------------------------------------------------------------
# 3. jp-j04-chochin-wall-lg (64x48, 4x3, Class A)
# ---------------------------------------------------------------------------

def gen_chochin_wall_lg() -> None:
    cv = Canvas(64, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    kw = P["kawara"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    st = P["stone"]
    k0, k1, k2 = P["kuro"][0], P["kuro"][1], P["kuro"][2]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]

    # Ground contact shadow (bottom-right offset)
    cv.rect(5, 45, 62, 46, sh0)
    cv.hline(6, 61, 47, sh1)
    cv.vline(62, 12, 45, sh0)

    # --- Class A 3/4 Pent Roof Canopy (y=1..8, 8px deep rectangular top!) ---
    # Ridge timber cap (y=1..2, x=2..61)
    cv.hline(2, 61, 1, cd[5])
    cv.hline(2, 61, 2, cd[3])
    cv.set(2, 1, wd[2])
    cv.set(61, 1, wd[1])

    # Dark kawara / copper-shingle sloped 3/4 roof plane (y=3..7, x=2..61)
    for y in range(3, 8):
        base_c = kw[4] if y <= 4 else (kw[3] if y <= 6 else kw[2])
        cv.hline(2, 61, y, base_c)
        # Vertical kawara tile ribs every 4px for crisp architectural texture
        for rx in range(4, 60, 4):
            cv.set(rx, y, kw[5] if y <= 5 else kw[4])
            cv.set(rx + 1, y, kw[1])
    # Left & right vertical gable bargeboards (strictly vertical parallel!)
    cv.vline(2, 2, 8, dw[2])
    cv.vline(3, 2, 7, cd[4])
    cv.vline(60, 2, 7, cd[2])
    cv.vline(61, 2, 8, dw[1])

    # Bright front cedar fascia lip (y=8) + deep eave shadow (y=9)
    cv.hline(2, 61, 8, cd[6])
    cv.hline(3, 60, 9, dw[0])

    # Decorative small red-white kohaku valance & central wooden votive plaque (奉納)
    for vx in range(6, 58):
        is_r = ((vx - 6) // 3) % 2 == 0
        cv.set(vx, 9, rd[3] if is_r else wh[4])
        cv.set(vx, 10, rd[4] if is_r else wh[6])
    # Central cedar plaque (x=27..36, y=7..11)
    cv.rect(27, 7, 36, 11, cd[5])
    cv.frame(27, 7, 36, 11, dw[2])
    cv.set(29, 9, k1)
    cv.set(30, 9, k1)
    cv.set(33, 9, k1)
    cv.set(34, 9, k1)

    # --- Timber Wall Frame & Warm Glowing Interior Backdrop (y=10..41) ---
    cv.rect(4, 11, 59, 41, dw[1])
    # Warm golden ambient glow on back slats behind lanterns
    cv.rect(6, 12, 57, 40, wd[2])

    # Left & right main cedar pillars (x=3..5 and x=58..60)
    for px in (3, 58):
        cv.vline(px, 9, 43, dw[1])
        cv.vline(px + 1, 9, 43, cd[4] if px == 3 else cd[3])
        cv.vline(px + 2, 9, 43, og[3] if px == 3 else wd[2])  # inner edge catches lantern glow!

    # Horizontal tier cross-rails (3 tiers)
    for ry in (11, 21, 31, 41):
        cv.hline(5, 58, ry, cd[3] if ry != 41 else cd[4])
        if ry in (21, 31):
            cv.hline(6, 57, ry, og[3])  # warm amber light hitting horizontal wood bars

    # --- 3 Tiers x 6 Columns = 18 Sponsor Chochin Lanterns ---
    # Columns at cx = 10, 19, 28, 36, 45, 54 (each 7px wide x 9px tall)
    col_cxs = [10, 19, 27, 36, 44, 53]
    tier_ys = [12, 22, 32]

    # Distinct calligraphy stroke templates (3x4 inner pixel region)
    glyphs = [
        [(0, 0), (1, 0), (1, 1), (0, 2), (2, 2), (1, 3)],
        [(1, 0), (0, 1), (1, 1), (2, 1), (0, 3), (2, 3)],
        [(0, 0), (2, 0), (1, 1), (1, 2), (0, 3), (1, 3), (2, 3)],
        [(1, 0), (1, 1), (0, 2), (1, 2), (2, 2), (1, 3)],
        [(0, 0), (1, 0), (2, 0), (1, 1), (0, 2), (2, 3)],
        [(0, 1), (2, 1), (1, 2), (0, 3), (2, 3)],
    ]

    for t_idx, ty in enumerate(tier_ys):
        for c_idx, cx in enumerate(col_cxs):
            # Top & bottom lacquer caps (5px wide: cx-2..cx+2)
            cv.hline(cx - 2, cx + 2, ty, k1)
            cv.set(cx, ty, yl[3])
            cv.hline(cx - 2, cx + 2, ty + 8, k0)
            cv.set(cx, ty + 8, yl[3])

            # Alternate sponsor lantern header designs (vermilion shoulders vs red crest)
            alt = (t_idx + c_idx) % 3
            for dy in range(1, 8):
                dx0, dx1 = (-2, 2) if dy in (1, 7) else (-3, 3)
                for dx in range(dx0, dx1 + 1):
                    is_red_band = (dy == 1) or (dy == 7 and alt != 2) or (alt == 1 and dy == 2)
                    if is_red_band:
                        if dx == dx1:
                            c = rd[1]
                        elif dx <= 0:
                            c = rd[4] if dx in (-1, 0) else rd[3]
                        else:
                            c = rd[3]
                    else:
                        # Glowing golden-white paper body
                        if dx == dx1:
                            c = cr[4]
                        elif dx == dx0:
                            c = cr[5]
                        elif dx in (-1, 0) and dy in (3, 4, 5):
                            c = yl[5]
                        elif abs(dx) <= 1:
                            c = cr[6]
                        else:
                            c = yl[4] if dy in (3, 5) else cr[5]
                    cv.set(cx + dx, ty + dy, c)

            # Vertical sponsor kanji brush strokes in center (cx-1..cx+1, ty+2..ty+5)
            g = glyphs[(t_idx * 2 + c_idx) % len(glyphs)]
            ink_c = k1 if (alt != 2) else rd[2]
            for gx, gy in g:
                cv.set(cx - 1 + gx, ty + 2 + gy, ink_c)

    # --- Class A 3/4 Timber Plinth & Stone Anchor Blocks at Base (y=41..46) ---
    # 3px deep top plane of lower sill beam (y=41..43)
    cv.hline(2, 61, 41, cd[5])
    cv.hline(2, 61, 42, og[4])  # golden lantern light reflected on top of wooden sill!
    cv.hline(2, 61, 43, cd[4])
    # Front face of sill beam (y=44..45)
    cv.hline(2, 61, 44, wd[3])
    cv.hline(2, 61, 45, dw[1])

    # Three stone anchor footings (left, center, right) with 3/4 top + front
    for sx in (2, 29, 56):
        cv.rect(sx, 42, sx + 5, 43, st[5])
        cv.rect(sx, 44, sx + 5, 45, st[3])
        cv.hline(sx, sx + 5, 46, st[1])

    cv.save("jp-j04-chochin-wall-lg")


# ---------------------------------------------------------------------------
# 4. jp-j04-kohaku-curtain-h (64x32, 4x2, Class A)
# ---------------------------------------------------------------------------

def gen_kohaku_curtain_h() -> None:
    cv = Canvas(64, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    st = P["straw"]

    # Ground contact shadow beneath curtain & post feet
    cv.rect(4, 28, 62, 29, sh0)
    cv.hline(5, 61, 30, sh1)

    # --- 3/4 Wooden Cross-Foot Bases extending forward/back at Left, Center, Right ---
    post_xs = [2, 30, 57]
    for px in post_xs:
        # Rear foot stub (higher & darker for 3/4 depth)
        cv.rect(px, 23, px + 4, 24, wd[2])
        # Front projecting foot block (y=26..29) with 2px top + 2px front
        cv.rect(px - 1, 26, px + 5, 27, cd[4])
        cv.rect(px - 1, 28, px + 5, 29, wd[2])
        cv.hline(px - 1, px + 5, 29, dw[1])
        # Straw sandbag weight beside post
        if px in (2, 57):
            bx = px + 5 if px == 2 else px - 4
            cv.rect(bx, 26, bx + 3, 27, st[4])
            cv.rect(bx, 28, bx + 3, 28, st[2])

    # --- Class A 3/4 Top Beam & Pleated Fabric Over-Drape (y=5..10, 5-6px top plane!) ---
    # Rear top edge of horizontal timber rail wrapped in pleated kohaku cloth
    for x in range(5, 59):
        stripe_idx = (x - 5) // 5
        sub_x = (x - 5) % 5
        is_red = (stripe_idx % 2 == 0)
        # Subtle 1px pleat wave along rear/front edge for rich cloth volume
        wave = 0 if sub_x in (1, 2, 3) else 1

        # 3/4 Top horizontal thickness of draped curtain beam (y=5..9)
        if is_red:
            c_top_back = rd[2]
            c_top_mid = rd[4] if sub_x in (1, 2) else rd[3]
            c_top_lip = rd[5] if sub_x in (1, 2, 3) else rd[4]
            c_eave = rd[1]
        else:
            c_top_back = wh[3]
            c_top_mid = wh[6] if sub_x in (1, 2) else wh[5]
            c_top_lip = cr[6] if sub_x in (1, 2, 3) else wh[5]
            c_eave = wh[2]

        cv.set(x, 5 + wave, c_top_back)
        for ty in range(6 + wave, 9):
            cv.set(x, ty, c_top_mid)
        cv.set(x, 9, c_top_lip)   # 1px crisp front top-edge highlight
        cv.set(x, 10, c_eave)     # 1px under-fold lip shadow

        # Vertical pleated curtain front face (y=11..26)
        for y in range(11, 27):
            if is_red:
                if sub_x == 0:
                    col = rd[1]
                elif sub_x in (1, 2):
                    col = rd[4] if y < 22 else rd[3]
                elif sub_x == 3:
                    col = rd[3]
                else:
                    col = rd[2]
            else:
                if sub_x == 0:
                    col = wh[2]
                elif sub_x in (1, 2):
                    col = wh[6] if y < 22 else wh[5]
                elif sub_x == 3:
                    col = wh[5]
                else:
                    col = wh[3]
            cv.set(x, y, col)

        # Undulating pleated bottom hem (y=26..27)
        hem_y = 27 if sub_x in (1, 2, 3) else 26
        cv.set(x, hem_y, rd[1] if is_red else wh[2])
        if hem_y == 26:
            cv.set(x, 27, sh0)

    # Braided red-white ceremonial kohaku cord (紅白紐) & decorative bow tassels (y=12..15)
    for x in range(6, 58):
        stripe_is_red = (((x - 5) // 5) % 2 == 0)
        cy = 12 if (x % 13 in (0, 1, 12)) else 13
        c_cord = rd[4] if ((x // 2) % 2 == 0) else wh[6]
        cv.set(x, cy, c_cord)
        cv.set(x, cy + 1, rd[1] if stripe_is_red else wh[2])

    # Festive tied bow knots & golden tassel tips at x=18 and x=45
    for kx in (18, 45):
        cv.rect(kx - 1, 11, kx + 1, 13, rd[4])
        cv.set(kx, 12, wh[6])
        cv.vline(kx - 1, 14, 16, rd[3])
        cv.vline(kx + 1, 14, 16, wh[5])
        cv.set(kx - 1, 17, yl[4])
        cv.set(kx + 1, 17, yl[4])

    # --- Three Sturdy Square Cedar Posts with 5x4 3/4 Top Caps ---
    for px in post_xs:
        # 4px deep 3/4 square post cap (y=3..6)
        cv.rect(px, 3, px + 4, 6, cd[5])
        cv.hline(px, px + 4, 3, wd[2])
        cv.hline(px, px + 4, 6, cd[6])
        cv.vline(px, 3, 6, wd[2])
        cv.vline(px + 4, 3, 6, wd[1])
        # Vertical post shaft (y=7..27)
        for y in range(7, 28):
            cv.set(px, y, wd[1])
            cv.set(px + 1, y, cd[5])
            cv.set(px + 2, y, cd[4])
            cv.set(px + 3, y, cd[3])
            cv.set(px + 4, y, wd[1])
        # Red-white cloth tie band around each post at y=11..12
        cv.hline(px + 1, px + 3, 11, rd[4])
        cv.hline(px + 1, px + 3, 12, wh[6])

    cv.save("jp-j04-kohaku-curtain-h")


# ---------------------------------------------------------------------------
# 5. jp-j04-nobori-matsuri-r (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def draw_nobori_stand(cv: Canvas, bx: int, by: int, tint: str = "stone") -> None:
    """Draw a heavy 3/4 water-tank / concrete square nobori stand (8x6px) with contact shadow."""
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    ramp = P["stone"] if tint == "stone" else P["tile"]
    # Contact shadow
    cv.rect(bx + 1, by + 4, bx + 8, by + 5, sh0)
    cv.hline(bx + 2, bx + 7, by + 6, sh1)
    # 3px 3/4 top face of stand
    cv.rect(bx, by, bx + 7, by + 2, ramp[5])
    cv.hline(bx, bx + 7, by, ramp[3])
    cv.hline(bx + 1, bx + 6, by + 2, ramp[6])
    # Center collar sleeve
    cv.rect(bx + 3, by + 1, bx + 4, by + 2, P["kuro"][2])
    # 2px front vertical face
    cv.rect(bx, by + 3, bx + 7, by + 4, ramp[3])
    cv.hline(bx, bx + 7, by + 4, ramp[1])


def gen_nobori_matsuri_r() -> None:
    cv = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]

    def draw_one_matsuri_flag(pole_x: int, top_y: int, is_front: bool) -> None:
        # Stand at bottom (top_y + 37)
        draw_nobori_stand(cv, pole_x - 3, top_y + 37, tint="stone")

        # Vertical white bamboo/coated pole (2px wide: pole_x, pole_x+1)
        for y in range(top_y + 1, top_y + 39):
            cv.set(pole_x, y, wh[6] if is_front else wh[5])
            cv.set(pole_x + 1, y, cw[2] if is_front else cw[1])

        # Golden top finial ball + horizontal top arm extending LEFT (pole on right edge of cloth, or pole on left edge)
        # Classic nobori: pole on left, cross-arm extending right!
        cv.rect(pole_x, top_y - 1, pole_x + 1, top_y, yl[4])
        cv.set(pole_x, top_y - 1, yl[5])
        cv.hline(pole_x + 1, pole_x + 12, top_y + 1, wh[6] if is_front else wh[5])
        cv.set(pole_x + 12, top_y + 1, yl[4])

        # White chichi loops along top arm and vertical pole
        for cx_loop in (pole_x + 3, pole_x + 6, pole_x + 9, pole_x + 11):
            cv.set(cx_loop, top_y + 2, wh[6])
        for cy_loop in (top_y + 5, top_y + 11, top_y + 17, top_y + 23, top_y + 29):
            cv.set(pole_x + 2, cy_loop, wh[6])

        # Fluttering crimson-and-gold cloth banner (10px wide x 29px tall: y = top_y+3 .. top_y+31)
        bx0 = pole_x + 3
        for dy in range(29):
            y = top_y + 3 + dy
            # Gentle wind wave shift (0 or +1 px)
            shift = 1 if (6 <= dy <= 13 or 21 <= dy <= 26) else 0
            x_start = bx0
            x_end = bx0 + 9 + shift
            for dx_rel in range(x_start - bx0, x_end - bx0 + 1):
                x = bx0 + dx_rel
                # Gold decorative wave/brocade border at top (dy<=2) and bottom (dy>=25)
                if dy in (0, 28):
                    c = yl[4] if dx_rel < 7 else yl[3]
                elif dy in (1, 27):
                    c = cr[6] if (dx_rel % 2 == 0) else yl[4]
                elif dy == 26:
                    c = og[4]
                else:
                    # Vivid crimson cloth shaded with vertical wind ripple folds
                    if dx_rel == (x_end - bx0):
                        c = mp[1] if not is_front else rd[1]
                    elif dx_rel in (2, 3, 7):
                        c = rd[4] if is_front else rd[3]
                    elif dx_rel in (0, 5):
                        c = rd[2] if is_front else mp[2]
                    else:
                        c = rd[3] if is_front else mp[3]
                cv.set(x, y, c)

        # Bold white-and-gold circular medallion in upper-middle banner (dy=5..15)
        mcx = bx0 + 5
        mcy = top_y + 13
        for py in range(mcy - 5, mcy + 6):
            for px in range(mcx - 4, mcx + 5):
                dist2 = (px - mcx) ** 2 + (py - mcy) ** 2
                if dist2 <= 14:
                    cv.set(px, py, cr[6] if is_front else cr[5])
                elif dist2 <= 21:
                    cv.set(px, py, yl[4] if is_front else yl[3])

        # Bold crimson/dark-ink '祭' pixel-art kanji inside medallion (5x6 crisp strokes around mcx, mcy)
        kanji_rows = [
            "##.##",
            ".###.",
            "#####",
            "..#..",
            "#.#.#",
        ]
        kc = mp[0] if is_front else rd[1]
        for ky, row in enumerate(kanji_rows):
            for kx, ch in enumerate(row):
                if ch == "#":
                    cv.set(mcx - 2 + kx, mcy - 2 + ky, kc)

        # Lower decorative vertical festival stripes / gold Edo crest bars (dy=18..24)
        cv.vline(mcx - 2, top_y + 21, top_y + 26, cr[6])
        cv.vline(mcx, top_y + 20, top_y + 27, yl[5] if is_front else yl[4])
        cv.vline(mcx + 2, top_y + 21, top_y + 26, cr[6])

    # Rear-left flag (y=2) first, then Front-right flag (y=5) for authentic 3/4 depth!
    draw_one_matsuri_flag(pole_x=3, top_y=2, is_front=False)
    draw_one_matsuri_flag(pole_x=17, top_y=5, is_front=True)

    cv.save("jp-j04-nobori-matsuri-r")


# ---------------------------------------------------------------------------
# 6. jp-j04-nobori-natsu-b (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def gen_nobori_natsu_b() -> None:
    cv = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]

    def draw_one_natsu_flag(pole_x: int, top_y: int, variant: str, is_front: bool) -> None:
        draw_nobori_stand(cv, pole_x - 3, top_y + 37, tint="tile")

        # Crisp pale bamboo / white festival pole
        for y in range(top_y + 1, top_y + 39):
            cv.set(pole_x, y, wh[6] if is_front else wh[5])
            cv.set(pole_x + 1, y, cw[2] if is_front else cw[1])

        cv.rect(pole_x, top_y - 1, pole_x + 1, top_y, bl[4])
        cv.set(pole_x, top_y - 1, gl[6])
        cv.hline(pole_x + 1, pole_x + 12, top_y + 1, wh[6] if is_front else wh[5])
        cv.set(pole_x + 12, top_y + 1, bl[4])

        # White chichi loops
        for cx_loop in (pole_x + 3, pole_x + 6, pole_x + 9, pole_x + 11):
            cv.set(cx_loop, top_y + 2, wh[6])
        for cy_loop in (top_y + 5, top_y + 11, top_y + 17, top_y + 23, top_y + 29):
            cv.set(pole_x + 2, cy_loop, wh[6])

        bx0 = pole_x + 3
        for dy in range(29):
            y = top_y + 3 + dy
            shift = 1 if (5 <= dy <= 12 or 20 <= dy <= 26) else 0
            x_end = bx0 + 9 + shift
            for dx_rel in range(0, x_end - bx0 + 1):
                x = bx0 + dx_rel
                is_edge = dx_rel == (x_end - bx0)

                # Top sky-blue wave header (dy <= 4)
                if dy <= 3:
                    c = bl[3] if is_edge else (bl[5] if dx_rel in (2, 3, 6) else bl[4])
                elif dy == 4:
                    c = gl[5] if (dx_rel % 3 != 0) else wh[6]
                # Bottom Seigaiha / foaming summer wave border (dy >= 20)
                elif dy >= 20:
                    wave_h = 20 + ((dx_rel + dy) % 3)
                    if dy == 20 and (dx_rel % 4 in (1, 2)):
                        c = wh[6]  # white wave foam crest
                    elif dy <= 22:
                        c = gl[5] if (dx_rel % 2 == 0) else bl[4]
                    elif dy <= 25:
                        c = bl[4] if (wave_h % 2 == 0) else wh[6]
                    else:
                        c = bl[2] if is_edge else bl[3]
                else:
                    # Crisp refreshing white middle field (or sky-blue on rear flag)
                    if variant == "koori_front":
                        if is_edge:
                            c = cw[3]
                        elif dx_rel in (2, 3, 7):
                            c = wh[6]
                        else:
                            c = cw[5]
                    else:
                        if is_edge:
                            c = bl[2]
                        elif dx_rel in (2, 3, 7):
                            c = gl[5]
                        else:
                            c = bl[4]
                cv.set(x, y, c)

        mcx = bx0 + 5
        mcy = top_y + 14
        if variant == "koori_front":
            # Iconic crimson '氷' (Koori / Shaved Ice) crest on crisp white summer field!
            koori_rows = [
                "...#...",
                ".#.#..#",
                "..###.#",
                "###.###",
                "..###..",
                ".#.#.#.",
                "#..#..#",
            ]
            for ky, row in enumerate(koori_rows):
                for kx, ch in enumerate(row):
                    if ch == "#":
                        cv.set(mcx - 3 + kx, mcy - 3 + ky, rd[3] if kx < 5 else rd[2])
            # Cute sky-blue arched wave eyebrow above '氷'
            cv.hline(mcx - 3, mcx + 3, mcy - 5, bl[4])
            cv.set(mcx - 4, mcy - 4, gl[5])
            cv.set(mcx + 4, mcy - 4, gl[5])
        else:
            # Rear sky-blue summer festival flag: crisp white circle crest + '夏' / firework burst
            for py in range(mcy - 4, mcy + 5):
                for px in range(mcx - 3, mcx + 4):
                    if (px - mcx) ** 2 + (py - mcy) ** 2 <= 12:
                        cv.set(px, py, wh[6])
            # Crimson & gold summer firework / '氷' emblem inside white crest
            cv.vline(mcx, mcy - 3, mcy + 3, rd[3])
            cv.hline(mcx - 2, mcx + 2, mcy, rd[3])
            cv.set(mcx - 2, mcy - 2, yl[4])
            cv.set(mcx + 2, mcy - 2, yl[4])
            cv.set(mcx - 2, mcy + 2, bl[4])
            cv.set(mcx + 2, mcy + 2, bl[4])

    draw_one_natsu_flag(pole_x=3, top_y=2, variant="natsu_rear", is_front=False)
    draw_one_natsu_flag(pole_x=17, top_y=5, variant="koori_front", is_front=True)

    cv.save("jp-j04-nobori-natsu-b")


# ---------------------------------------------------------------------------
# 7. jp-j04-bulb-pole-fest (16x48, 1x3, Class C)
# ---------------------------------------------------------------------------

def gen_bulb_pole_fest() -> None:
    cv = Canvas(16, 48)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    fl = P["foliage"]
    wd = P["wood"]
    st = P["straw"]
    rd = P["red"]
    wh = P["white"]
    k0, k1, k2 = P["kuro"][0], P["kuro"][1], P["kuro"][2]
    yl = P["yellow"]
    og = P["orange"]

    # 3/4 Ground contact shadow
    cv.rect(6, 45, 14, 46, sh0)
    cv.hline(7, 13, 47, sh1)

    # Wooden stake & sandbag base (y=40..45, x=4..11)
    cv.rect(4, 41, 11, 42, wd[5])
    cv.hline(4, 11, 40, wd[3])
    cv.rect(4, 43, 11, 45, wd[2])
    cv.set(4, 45, wd[1])
    cv.set(11, 45, wd[1])
    # Diagonal wooden side braces
    cv.set(5, 39, wd[4])
    cv.set(5, 40, wd[3])
    cv.set(10, 39, wd[3])
    cv.set(10, 40, wd[2])
    # Sandbag weight
    cv.rect(9, 41, 12, 43, st[4])
    cv.hline(9, 12, 44, st[2])

    # Tall green bamboo pole (x=6..9, 4px wide cylinder, y=3..41)
    for y in range(3, 41):
        # Middle section (y=19..37) wrapped in spiral red-white kohaku festival tape!
        if 19 <= y <= 37:
            band = ((y - 19) // 2) % 2
            # Diagonal spiral shift across x=6..9
            for dx in range(4):
                spiral_band = ((y - 19 + dx) // 3) % 2
                if spiral_band == 0:
                    # Red tape with cylindrical shading
                    c = rd[4] if dx == 0 else (rd[5] if dx == 1 else (rd[3] if dx == 2 else rd[1]))
                else:
                    # White tape with cylindrical shading
                    c = wh[5] if dx == 0 else (wh[6] if dx == 1 else (wh[4] if dx == 2 else wh[2]))
                cv.set(6 + dx, y, c)
        else:
            # Natural green bamboo segments with node rings at y=7, 14
            if y in (7, 14):
                cv.set(6, y, st[4])
                cv.set(7, y, st[5])
                cv.set(8, y, fl[3])
                cv.set(9, y, fl[1])
            else:
                cv.set(6, y, fl[5])
                cv.set(7, y, fl[4])
                cv.set(8, y, fl[3])
                cv.set(9, y, fl[1])

    # Top bamboo crown node & small festive green bamboo leaf clusters
    cv.rect(6, 2, 9, 3, st[4])
    # Left leaf sprig
    cv.set(4, 2, fl[5])
    cv.set(5, 3, fl[4])
    cv.set(3, 3, fl[6])
    # Right leaf sprig
    cv.set(10, 2, fl[4])
    cv.set(11, 1, fl[5])
    cv.set(12, 2, fl[3])

    # Horizontal wooden cross-arm T-bar at top (x=1..14, y=5..6) for stringing bulbs
    cv.hline(1, 14, 5, wd[5])
    cv.hline(1, 14, 6, wd[2])
    cv.vline(1, 4, 6, k1)
    cv.vline(14, 4, 6, k1)

    # Draped black electric cables looping out left & right + hanging loop below cross-arm
    cable_pts = [
        (0, 6), (1, 7), (2, 8), (3, 9), (4, 9), (5, 8),
        (10, 8), (11, 9), (12, 9), (13, 8), (14, 7), (15, 6),
        # Lower double festoon loop across y=13..16
        (2, 9), (3, 12), (4, 14), (5, 15), (10, 15), (11, 14), (12, 12), (13, 9),
    ]
    for cx, cy in cable_pts:
        cv.set(cx, cy, k1)

    # Warmly glowing bare filament string bulbs (socket + glowing yellow core + warm amber halo!)
    def draw_filament_bulb(bx: int, by: int) -> None:
        cv.set(bx, by, k0)            # dark socket
        cv.set(bx, by + 1, yl[5])     # white-hot filament core
        cv.set(bx, by + 2, yl[4])     # lower glass bulb
        cv.set(bx - 1, by + 1, og[5]) # warm amber side glow
        cv.set(bx + 1, by + 1, og[4])
        cv.set(bx, by + 3, og[3])     # bottom glass tip

    bulb_coords = [
        (2, 8),
        (5, 8),
        (10, 8),
        (13, 8),
        (4, 14),
        (8, 15),
        (11, 14),
    ]
    for bx, by in bulb_coords:
        draw_filament_bulb(bx, by)

    cv.save("jp-j04-bulb-pole-fest")


# ---------------------------------------------------------------------------
# 8. jp-j04-paper-lantern-tr (16x32, 1x2, Class A)
# ---------------------------------------------------------------------------

def gen_paper_lantern_tr() -> None:
    cv = Canvas(16, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    nv = P["navy"]

    # Ground contact shadow (bottom-right offset)
    cv.rect(4, 28, 14, 29, sh0)
    cv.hline(5, 13, 30, sh1)
    cv.vline(14, 25, 28, sh0)

    # Top carry handle arch above roof (x=6..9, y=1..2)
    cv.hline(6, 9, 1, dw[3])
    cv.set(6, 2, dw[2])
    cv.set(9, 2, dw[1])

    # --- Class A 3/4 Rectangular Wooden Andon Hood Roof (y=2..7, 6px top plane!) ---
    # Outer bounds x=2..13 (width 12px, strictly vertical side edges!)
    cv.hline(2, 13, 2, dw[2])
    for y in range(3, 7):
        row_c = cd[5] if y <= 4 else cd[4]
        cv.hline(3, 12, y, row_c)
        cv.set(2, y, dw[2])
        cv.set(13, y, dw[1])
    # Subtle inner recessed vent/frame on top lid
    cv.frame(5, 4, 10, 5, wd[3])
    # 1px crisp front eave edge (y=7) + 1px eave shadow (y=8)
    cv.hline(2, 13, 7, cd[6])
    cv.hline(3, 12, 8, dw[0])

    # --- Glowing Cream-Paper Wooden Box Body (x=3..12, y=9..23) ---
    # Vertical dark-wood corner posts (x=3 and x=12)
    cv.vline(3, 8, 24, dw[2])
    cv.vline(12, 8, 24, dw[1])

    # Fill glowing warm cream washi paper interior (x=4..11, y=9..23)
    for y in range(9, 24):
        for x in range(4, 12):
            # Inner candle/bulb warmth radiates strongest around (7..8, 15..19)
            dist = abs(x - 7.5) + abs(y - 16.5) * 0.7
            if dist < 2.4:
                c = yl[5]
            elif dist < 4.2:
                c = cr[6]
            elif x == 11 or y == 9:
                c = cr[4]
            else:
                c = cr[5]
            cv.set(x, y, c)

    # Delicate horizontal kumiko lattice bar near top (y=10) and bottom (y=22)
    cv.hline(4, 11, 10, cd[4])
    cv.hline(4, 11, 22, cd[3])

    # Bold painted Red Sun-and-Wave Festival Crest on front paper panel (y=12..21, x=4..11)
    # Rising festival crimson sun disc (4x4 rounded at x=6..9, y=12..15)
    sun_pts = [
        (7, 12, rd[4]), (8, 12, rd[3]),
        (6, 13, rd[4]), (7, 13, rd[4]), (8, 13, rd[3]), (9, 13, rd[2]),
        (6, 14, rd[3]), (7, 14, og[4]), (8, 14, rd[3]), (9, 14, rd[2]),
        (7, 15, rd[3]), (8, 15, rd[2]),
    ]
    for sx, sy, sc in sun_pts:
        cv.set(sx, sy, sc)

    # Golden sun-ray / cloud wisps flanking sun
    cv.set(4, 13, og[4])
    cv.set(5, 13, og[5])
    cv.set(10, 14, og[4])
    cv.set(11, 14, og[3])

    # Stylised rolling festival wave crests below sun (y=17..20, x=4..11)
    wave_rows = [
        "..rr...r",
        ".r..rrr.",
        "nn..n..n",
        ".nnnnnn.",
    ]
    wmap = {
        "r": rd[3],
        "n": nv[3],
    }
    cv.bitmap(4, 17, wave_rows, wmap)

    # --- Class A 3/4 Flared Wooden Pedestal Plinth & Feet (x=2..13, y=24..29) ---
    # 2px visible top step ledge catching warm downward paper glow
    cv.hline(2, 13, 24, cd[5])
    cv.hline(3, 12, 24, og[4])
    cv.hline(2, 13, 25, cd[4])
    # Front wooden apron skirt (y=26..27)
    cv.hline(2, 13, 26, wd[3])
    cv.hline(2, 13, 27, dw[1])
    # Corner stub feet (y=28..29)
    cv.rect(2, 28, 4, 29, dw[2])
    cv.rect(11, 28, 13, 29, dw[1])

    cv.save("jp-j04-paper-lantern-tr")


# ---------------------------------------------------------------------------
# 9. jp-j04-toro-nagashi-boat (48x16, 3x1, Class C)
# ---------------------------------------------------------------------------

def gen_toro_nagashi_boat() -> None:
    cv = Canvas(48, 16)
    gl = P["glass"]
    tl = P["teal"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    yl = P["yellow"]
    og = P["orange"]
    cr = P["cream"]
    rd = P["red"]

    def draw_floating_toro(cx: int, top_y: int, crest_variant: int) -> None:
        """
        Draw one poetic Obon floating river lantern (14px wide dark water ripple + 10px wooden float
        + 7x7 3/4 glowing amber paper box) centered at cx, starting at top_y (total height 12px).
        """
        # 1. Elliptical dark water ripple ring & shimmering amber reflection around float base
        ry = top_y + 8
        cv.hline(cx - 6, cx + 6, ry - 1, gl[1])
        cv.hline(cx - 7, cx + 7, ry, gl[1])
        cv.set(cx - 7, ry, gl[3])
        cv.set(cx + 7, ry, tl[2])
        cv.hline(cx - 7, cx + 7, ry + 1, gl[0])
        cv.set(cx - 6, ry + 1, gl[2])
        cv.set(cx + 6, ry + 1, gl[2])
        cv.hline(cx - 6, cx + 6, ry + 2, gl[1])
        cv.hline(cx - 4, cx + 4, ry + 3, gl[2])
        # Shimmering warm golden water reflections directly beneath lantern!
        cv.hline(cx - 3, cx + 3, ry + 2, og[3])
        cv.set(cx - 1, ry + 2, yl[4])
        cv.set(cx + 1, ry + 2, og[4])
        cv.set(cx - 2, ry + 3, og[2])
        cv.set(cx, ry + 3, yl[4])
        cv.set(cx + 2, ry + 3, og[2])

        # 2. Small cedar/pine wooden boat raft base (top_y+7..top_y+9, width 10px: cx-5..cx+4)
        # Upturned wooden prow & stern tips
        cv.set(cx - 5, top_y + 7, cd[5])
        cv.set(cx + 5, top_y + 7, cd[4])
        cv.hline(cx - 4, cx + 4, top_y + 8, cd[4])
        cv.hline(cx - 4, cx + 4, top_y + 9, wd[2])
        cv.set(cx - 4, top_y + 8, cd[5])
        cv.set(cx + 4, top_y + 9, dw[1])

        # 3. 3/4 Square Glowing Amber Paper Lantern Box (cx-3..cx+3, width 7px, top_y..top_y+7)
        # 3px 3/4 top rim & glowing open inner top!
        cv.hline(cx - 3, cx + 3, top_y, dw[2])
        cv.set(cx - 3, top_y + 1, dw[2])
        cv.hline(cx - 2, cx + 2, top_y + 1, yl[5])   # bright candle glow visible through open top!
        cv.set(cx, top_y + 1, cr[6])
        cv.set(cx + 3, top_y + 1, dw[1])
        cv.hline(cx - 3, cx + 3, top_y + 2, cd[5])   # front upper wooden frame bar

        # Front glowing amber paper panels (top_y+3..top_y+7)
        for dy in range(3, 8):
            y = top_y + dy
            cv.set(cx - 3, y, wd[2])  # left wooden rib
            cv.set(cx + 3, y, dw[1])  # right wooden rib
            for dx in range(-2, 3):
                # Warm candle flame core brightest at bottom-center (dx=0, dy=5..6)
                if dx == 0 and dy in (5, 6):
                    c = cr[6]
                elif abs(dx) <= 1 and dy in (4, 5, 6):
                    c = yl[5]
                elif dy == 3 or dx == 2:
                    c = og[4]
                else:
                    c = og[5]
                cv.set(cx + dx, y, c)

        # Delicate red lotus / Obon crest dot on front paper
        if crest_variant == 0:
            cv.set(cx, top_y + 4, rd[3])
            cv.set(cx - 1, top_y + 5, rd[4])
            cv.set(cx + 1, top_y + 5, rd[3])
        elif crest_variant == 1:
            cv.vline(cx, top_y + 4, top_y + 5, rd[3])
        else:
            cv.set(cx - 1, top_y + 4, rd[3])
            cv.set(cx + 1, top_y + 4, rd[3])
            cv.set(cx, top_y + 5, rd[4])

    # Three gently drifting lanterns at staggered 3/4 river depths + subtle trailing water ripples
    draw_floating_toro(cx=24, top_y=1, crest_variant=1)  # middle-rear
    draw_floating_toro(cx=9, top_y=3, crest_variant=0)   # left-mid
    draw_floating_toro(cx=39, top_y=4, crest_variant=2)  # right-front

    # Subtle connecting water ripple glints between the three drifting boats
    for wx, wy, wc in [
        (16, 10, gl[3]), (17, 10, gl[2]),
        (31, 9, gl[2]), (32, 9, tl[2]),
        (2, 12, gl[2]), (46, 13, gl[2]),
    ]:
        cv.set(wx, wy, wc)

    cv.save("jp-j04-toro-nagashi-boat")


# ---------------------------------------------------------------------------
# 10. jp-j04-generator-fest (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_generator_fest() -> None:
    cv = Canvas(32, 32)
    sh0, sh1 = P["asphalt"][0], P["asphalt"][1]
    rd = P["red"]
    mp = P["maple"]
    st = P["steel"]
    k0, k1, k2, k3 = P["kuro"][0], P["kuro"][1], P["kuro"][2], P["kuro"][3]
    wh = P["white"]
    yl = P["yellow"]
    og = P["orange"]
    gr = P["green"]
    bl = P["blue"]

    # Unified 3/4 bottom-right ground contact shadow under generator & cord drum
    cv.rect(4, 27, 20, 29, sh0)
    cv.hline(5, 19, 30, sh1)
    cv.rect(20, 27, 30, 29, sh0)
    cv.hline(21, 29, 30, sh1)

    # =======================================================================
    # Left Unit: Compact Bright-Red Portable Inverter Gas Generator (Class A)
    # Bounds: x=2..18 (width 17px), y=6..27 (height 22px)
    # =======================================================================
    # Rubber anti-vibration feet at base (y=27)
    cv.rect(3, 27, 5, 28, k1)
    cv.rect(15, 27, 17, 28, k0)

    # --- 3/4 Rectangular Top Plane (y=6..12, 7px deep!) ---
    cv.rect(2, 6, 18, 12, rd[4])
    cv.hline(2, 18, 6, rd[2])          # rear top edge
    cv.hline(3, 17, 7, rd[5])          # top-left light catch
    cv.vline(2, 6, 26, rd[2])          # strictly vertical left outline
    cv.vline(18, 6, 26, mp[0])         # strictly vertical right outline

    # Molded top carry handle arch rising cleanly at y=4..6 (leaving 6px flat 3/4 top deck y=7..12!)
    cv.hline(6, 14, 4, og[5])
    cv.hline(6, 14, 5, rd[4])
    cv.set(6, 6, mp[1])
    cv.set(14, 6, mp[1])
    cv.hline(8, 12, 6, k1)             # handle pass-through slot

    # Round black fuel cap on left-top plane (x=4..6, y=8..10)
    cv.rect(4, 8, 6, 10, k1)
    cv.set(4, 8, st[4])
    cv.set(5, 9, k2)

    # Top exhaust/cooling louver slots on right-top (x=12..16, y=9..10)
    for lx in (12, 14, 16):
        cv.vline(lx, 9, 10, mp[1])

    # 1px crisp front edge highlight (y=13) + 1px under-bevel (y=14)
    cv.hline(3, 17, 13, og[5])
    cv.hline(3, 17, 14, rd[3])

    # --- Front Vertical Engine & Control Face (y=15..26, x=3..17) ---
    cv.rect(3, 15, 17, 26, rd[3])
    cv.hline(3, 17, 26, mp[1])

    # Dark slate control panel inset on left half (x=4..11, y=15..24)
    cv.rect(4, 15, 11, 24, k1)
    cv.frame(4, 15, 11, 24, st[2])
    # Green power pilot LED + red overload LED + eco switch
    cv.set(5, 16, gr[4])
    cv.set(7, 16, rd[4])
    cv.rect(9, 16, 10, 17, st[4])
    # Twin covered 100V AC outlet sockets (y=19..22)
    cv.rect(5, 19, 7, 21, st[3])
    cv.set(6, 20, k0)
    cv.rect(8, 19, 10, 21, st[2])
    cv.set(9, 20, k0)
    # Ground terminal brass screw
    cv.set(5, 23, yl[4])

    # Crimson engine cover on right half (x=12..17, y=15..25) with crisp white brand badge & recoil pull handle
    cv.rect(13, 16, 16, 17, wh[6])     # crisp white inverter brand badge stripe
    cv.hline(13, 16, 18, rd[2])
    # Recoil starter black T-handle & louver vents
    cv.rect(13, 20, 15, 21, k0)
    cv.set(14, 20, st[4])
    cv.hline(13, 16, 23, mp[1])
    cv.hline(13, 16, 24, mp[1])

    # =======================================================================
    # Right Unit: Coiled Yellow Extension-Cord Drum (電工ドラム)
    # Bounds: x=20..30, y=11..28
    # =======================================================================
    # Tubular steel A-frame legs & top carry handle
    cv.hline(23, 27, 11, bl[4])        # blue rubber grip on top handle
    cv.vline(22, 12, 14, st[4])
    cv.vline(28, 12, 14, st[2])
    # Front base stand feet (y=27..28)
    cv.hline(20, 30, 27, st[3])
    cv.set(20, 28, st[4])
    cv.set(30, 28, st[2])

    # Cylindrical coiled yellow heavy-duty cord spool (3/4 top thickness y=14..17 + side coils x=21..29)
    for y in range(14, 26):
        for x in range(21, 30):
            dist2 = (x - 25) ** 2 + (y - 20.5) ** 2
            if dist2 <= 22:
                # Coiled yellow cord texture around outer rim & 3/4 top arch
                c = yl[5] if (x + y) % 2 == 0 else yl[3]
                if x >= 28 or y >= 24:
                    c = yl[2]
                cv.set(x, y, c)
    # Extra 3/4 top coil arch thickness at y=14..16 so cylinder top reads clearly
    for cx_coil in range(22, 29):
        cv.set(cx_coil, 14, yl[5] if cx_coil % 2 == 0 else yl[4])
        cv.set(cx_coil, 15, yl[4] if cx_coil % 2 == 0 else yl[3])

    # Front circular metal/blue drum face plate (center (25, 21), radius ~3.5px)
    for y in range(18, 25):
        for x in range(22, 29):
            d2 = (x - 25) ** 2 + (y - 21) ** 2
            if d2 <= 10:
                cv.set(x, y, bl[3] if (x <= 25 and y <= 21) else bl[2])
            elif d2 <= 14:
                cv.set(x, y, st[5] if x <= 25 else st[3])
    # Center winding crank knob & twin AC sockets on drum face
    cv.set(23, 20, wh[5])              # winding knob
    cv.rect(24, 21, 25, 22, k0)        # socket 1
    cv.set(26, 20, k0)                 # socket 2
    cv.set(26, 22, rd[4])              # thermal breaker button

    # Heavy yellow & black power cord plugged into generator socket (6,20) snaking across floor to drum!
    cord_path = [
        (6, 21, k0),
        (6, 23, yl[4]),
        (6, 25, yl[4]),
        (7, 27, yl[3]),
        (8, 28, yl[4]),
        (9, 29, yl[4]),
        (10, 29, yl[3]),
        (11, 29, yl[4]),
        (12, 28, yl[4]),
        (13, 28, yl[3]),
        (14, 29, yl[4]),
        (15, 29, yl[3]),
        (16, 29, yl[4]),
        (17, 29, yl[4]),
        (18, 28, yl[3]),
        (19, 27, yl[4]),
        (20, 26, yl[3]),
        (21, 25, yl[4]),
    ]
    for px, py, pc in cord_path:
        cv.set(px, py, pc)

    # Extra coiled yellow cord tail heading out right side toward yatai stalls
    for px, py, pc in [(29, 25, yl[3]), (30, 26, yl[4]), (31, 26, yl[3])]:
        cv.set(px, py, pc)

    cv.save("jp-j04-generator-fest")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------

def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 280
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b04 - Matsuri Chochin, Nobori, Kohaku & Night Lights 10x 4x QA Sheet",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 16 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_chochin_str_h()
    gen_chochin_str_v()
    gen_chochin_wall_lg()
    gen_kohaku_curtain_h()
    gen_nobori_matsuri_r()
    gen_nobori_natsu_b()
    gen_bulb_pole_fest()
    gen_paper_lantern_tr()
    gen_toro_nagashi_boat()
    gen_generator_fest()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
