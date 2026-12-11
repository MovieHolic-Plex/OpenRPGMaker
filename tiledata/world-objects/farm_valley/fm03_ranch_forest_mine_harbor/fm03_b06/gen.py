#!/usr/bin/env python3
"""1-Pass generator for farm_valley / fm03_ranch_forest_mine_harbor / fm03_b06.

Produces 10 3/4 top-down pixel-art cellar & farm storage objects with strict
locked palette compliance (pv=0, av=0, pure_black=0) plus preview_4x.png.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"

Color = tuple[int, int, int]


def _hex_to_rgb(h: str) -> Color:
    s = h.strip()
    return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))


def load_ramps() -> tuple[dict[str, list[Color]], set[Color]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    allowed: set[Color] = set()
    for name, hexes in data["ramps"].items():
        cols = [_hex_to_rgb(x) for x in hexes]
        ramps[name] = cols
        allowed.update(cols)
    assert (0, 0, 0) not in allowed, "Pure black must never be in palette"
    return ramps, allowed


R, ALLOWED = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[tuple[int, int, int, int]] = [(0, 0, 0, 0)] * (w * h)

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c not in ALLOWED or c == (0, 0, 0):
                raise ValueError(f"Illegal color {c}")
            self.buf[y * self.w + x] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y * self.w + x]
        return (0, 0, 0, 0)

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def erase(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y * self.w + x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: Color | None = None,
        outline: Color | None = None,
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.px(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def ellipse_Lit(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        ramp: list[Color],
        outline_tl: Color | None = None,
        outline_br: Color | None = None,
        lx: float = -0.42,
        ly: float = -0.45,
    ) -> None:
        """Draw directional top-left lit oval (zero pillow shading)."""
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        inside: set[tuple[int, int]] = set()
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                nx = (x - cx) / max(0.5, rx + 0.32)
                ny = (y - cy) / max(0.5, ry + 0.32)
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
        n = len(ramp)
        for x, y in inside:
            is_edge = any(
                (x + dx, y + dy) not in inside
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            nx = (x - cx) / max(0.6, rx)
            ny = (y - cy) / max(0.6, ry)
            if is_edge and (outline_tl is not None or outline_br is not None):
                if nx + ny < -0.15 and outline_tl is not None:
                    self.px(x, y, outline_tl)
                else:
                    self.px(x, y, outline_br or outline_tl or ramp[0])
            else:
                # Directional Lambertian normal on ellipsoid
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = (-nx * (-lx) - ny * (-ly) + nz * 0.78)
                # Normalize dot roughly from [-0.3..1.15] -> [0..1]
                t = max(0.0, min(0.999, (dot + 0.22) / 1.28))
                idx = int(t * n)
                self.px(x, y, ramp[idx])

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata(self.buf)
        im.save(path)


# ---------------------------------------------------------------------------
# 1. fm-w03-cel-rack.png — 48x48 (3x3) 지하 저장고 대형 와인·꿀병 랙
# ---------------------------------------------------------------------------
def gen_cel_rack() -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    gr = R["green"]
    md = R["midori"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    gl = R["glass"]

    # Main recessed back wall (x=3..44, y=9..43)
    c.rect(3, 9, 44, 43, fill=dw[0], outline=dw[1])

    # 3/4 Top Plank Deck (x=2..45, y=3..9)
    c.rect(2, 3, 45, 9, fill=fw[4])
    c.hline(3, 44, 3, wd[2])
    c.vline(2, 4, 8, wd[2])
    c.vline(45, 4, 8, dw[1])
    # Top surface lit planes & plank joinery
    c.hline(3, 38, 4, fw[5])
    c.hline(3, 44, 6, fw[2])  # horizontal plank seam
    c.hline(3, 36, 7, fw[4])
    for gx in (9, 15, 24, 31, 39):
        c.px(gx, 5, fw[3])
        c.px(gx + 2, 7, fw[5])
    # Front cornice overhang face (y=8..9)
    c.hline(3, 32, 8, fw[3])
    c.hline(33, 44, 8, wd[4])
    c.hline(2, 45, 9, dw[1])
    c.hline(4, 43, 10, dw[0])  # cast shadow under overhang

    # Accessories on top 3/4 deck:
    # (a) Reserve wine & honey bottles lying horizontally on top-left (x=6..19, y=1..6)
    c.rect(7, 2, 14, 5, fill=gr[2], outline=gr[0])
    c.hline(8, 13, 3, gr[4])
    c.px(9, 3, gl[6])
    c.rect(15, 3, 16, 4, fill=gr[1])
    c.px(17, 3, mp[3])  # red wax cork
    c.px(17, 4, mp[2])

    c.rect(11, 4, 18, 7, fill=ch[4], outline=ch[1])
    c.hline(12, 17, 5, ch[6])
    c.px(13, 5, yl[5])
    c.px(19, 5, cd[5])  # cork
    c.px(19, 6, cd[3])

    # (b) Small cedar cork/wax supply box on top-right (x=33..42, y=1..6)
    c.rect(33, 1, 42, 6, fill=cd[4], outline=wd[1])
    c.rect(34, 2, 41, 3, fill=cd[6])  # box 3/4 top lid
    c.hline(34, 41, 4, wd[2])
    c.hline(34, 41, 5, cd[3])  # box front face
    c.px(37, 4, yl[4])  # brass clasp
    c.px(38, 4, yl[3])

    # Vertical heavy timber posts (x=3..5, 16..17, 30..31, 42..44)
    posts = [(3, 5), (16, 17), (30, 31), (42, 44)]
    for x0, x1 in posts:
        for y in range(10, 43):
            c.px(x0, y, fw[3] if y > 10 else dw[1])
            if x1 - x0 == 2:
                c.px(x0 + 1, y, wd[4])
            c.px(x1, y, wd[2])
    c.vline(3, 10, 44, dw[1])
    c.vline(44, 10, 44, dw[1])

    # Center sub-dividers in the 3 bays (x=10, x=23..24, x=36) -> 6 bottle columns!
    for sx in (10, 23, 24, 36):
        c.vline(sx, 11, 41, wd[2] if sx in (24,) else wd[3])

    # 4 horizontal shelf tiers (y=17..18, 25..26, 33..34, 41..42)
    shelf_ys = [17, 25, 33, 41]
    for sy in shelf_ys:
        c.hline(4, 43, sy, fw[4])      # 3/4 shelf top lip
        c.hline(4, 43, sy + 1, wd[3])  # shelf front face
        # Re-overlap main post highlights cleanly
        for x0, x1 in posts:
            c.px(x0, sy, fw[4])
            c.px(x1, sy + 1, wd[2])

    # 6 columns x 4 rows of cellar cubbies
    col_spans = [(6, 9), (11, 15), (18, 22), (25, 29), (32, 35), (37, 41)]
    row_spans = [(11, 16), (19, 24), (27, 32), (35, 40)]

    # Vintage styles: (body_dark, body_mid, body_lit, spec, seal_col)
    vintages = [
        (gr[0], gr[2], gr[4], gl[6], cd[5]),   # green white-wine + natural cork
        (rd[0], rd[2], rd[4], gl[6], mp[4]),   # burgundy + crimson wax
        (ch[2], ch[5], ch[7], yl[5], yl[4]),   # golden honey mead + gold wax
        (md[1], md[3], md[5], gl[6], cd[6]),   # herb bottle + pale cork
        (mp[1], mp[3], mp[5], R["pink"][4], cd[5]),  # ruby port
    ]
    empty_slots = {(0, 3), (2, 1), (4, 4)}  # (row, col) left empty for 3D rack depth

    for r_idx, (ry0, ry1) in enumerate(row_spans):
        for c_idx, (cx0, cx1) in enumerate(col_spans):
            # Subtle interior side-wall depth inside each cubby
            c.vline(cx0, ry0, ry1, dw[2])
            c.hline(cx0, cx1, ry0, dw[1])
            if (r_idx, c_idx) in empty_slots:
                # Visible empty wooden bottle cradle notch on the shelf lip
                midx = (cx0 + cx1) // 2
                c.hline(cx0 + 1, cx1 - 1, ry1, wd[1])
                c.px(midx, ry1 + 1, wd[2])
                continue

            b_dark, b_mid, b_lit, b_spec, seal = vintages[(r_idx * 7 + c_idx * 3) % len(vintages)]
            bx0 = cx0 + (1 if (cx1 - cx0) >= 4 else 0)
            bx1 = bx0 + 3
            by0 = ry0 + 1
            by1 = ry1 - 1
            # Recessed bottle body sloping forward in 3/4
            c.rect(bx0, by0, bx1, by1, fill=b_mid)
            c.hline(bx0, bx1, by0, b_dark)
            c.vline(bx1, by0, by1, b_dark)
            c.px(bx0, by0 + 1, b_lit)
            c.px(bx0 + 1, by0 + 1, b_spec)
            c.px(bx0, by0 + 2, b_lit)
            # Protruding bottle neck + cork jutting slightly over the notched shelf rail
            nx = bx0 + 1
            c.px(nx, ry1, b_dark)
            c.px(nx + 1, ry1, b_mid)
            c.px(nx, ry1 + 1, seal)
            c.px(nx + 1, ry1 + 1, cd[4] if seal == cd[5] else seal)

    # Heavy Base Apron & 4 Sturdy Block Feet (y=42..46)
    c.hline(3, 44, 42, fw[3])
    c.hline(3, 44, 43, wd[2])
    feet = [(3, 7), (15, 18), (29, 32), (40, 44)]
    for fx0, fx1 in feet:
        c.rect(fx0, 44, fx1, 45, fill=wd[3])
        c.px(fx0 + 1, 44, fw[3])
        c.vline(fx0, 44, 45, dw[1])
        c.vline(fx1, 44, 45, dw[1])
        c.hline(fx0, fx1, 46, dw[0])
    # Grounded shadow bar under apron
    c.hline(8, 14, 44, dw[0])
    c.hline(19, 28, 44, dw[0])
    c.hline(33, 39, 44, dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. fm-w03-cel-crock.png — 48x32 (3x2) 김치·피클 발효 도자기 항아리 3종
# ---------------------------------------------------------------------------
def gen_cel_crock() -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    ak = R["aka"]
    st = R["stone"]
    cr = R["cream"]
    yl = R["yellow"]

    # 3/4 Slatted Wooden Cellar Duckboard Pallet (x=2..45, y=21..30)
    c.rect(2, 21, 45, 29, fill=cd[4], outline=dw[1])
    c.hline(3, 44, 21, cd[5])
    c.hline(3, 44, 22, cd[4])
    c.hline(3, 44, 23, wd[1])  # slat gap 1
    c.hline(3, 44, 24, cd[5])
    c.hline(3, 44, 25, wd[1])  # slat gap 2
    c.hline(3, 44, 26, cd[4])
    c.hline(3, 44, 27, cd[3])
    c.hline(3, 44, 28, wd[3])  # front thickness
    c.hline(3, 44, 29, wd[1])
    for bx in (5, 16, 31, 42):
        c.px(bx, 28, wd[4])
        c.hline(bx - 1, bx + 1, 30, dw[0])
    c.hline(4, 43, 30, dw[0])

    # --- CROCK 2 (Back-Center): Tall Cylindrical Glazed Pickle Crock (x=18..32, y=2..24) ---
    # Cylindrical body
    for y in range(6, 24):
        x0, x1 = 18, 32
        if y in (6, 23):
            x0, x1 = 19, 31
        for x in range(x0, x1 + 1):
            if x == x0:
                col = ch[1]
            elif x == x1:
                col = ch[0]
            else:
                t = (x - x0) / max(1, (x1 - x0))
                if t < 0.22:
                    col = ch[5]
                elif t < 0.42:
                    col = ch[6]
                elif t < 0.68:
                    col = ch[4]
                elif t < 0.86:
                    col = ch[3]
                else:
                    col = ch[2]
            c.px(x, y, col)
    # Glossy vertical highlight & decorative heritage cream/ochre band
    c.vline(21, 9, 19, ch[7])
    c.px(21, 10, ak[7])
    c.hline(19, 31, 14, ch[7])
    c.hline(20, 30, 15, ch[2])
    for wx in range(20, 31, 2):
        c.px(wx, 15, ch[6])
    c.hline(19, 31, 24, dw[1])

    # 3/4 Top Rim + Heavy Round Stone Lid (x=18..32, y=2..7)
    c.ellipse_Lit(25.0, 5.0, 7.0, 2.6, [ch[2], ch[3], ch[5], ch[6]], ch[1], ch[0])
    c.ellipse_Lit(25.0, 4.3, 5.2, 1.9, [st[2], st[3], st[5], st[6]], st[1], st[0])
    # Central stone lid grip stone
    c.rect(24, 2, 26, 3, fill=st[5])
    c.px(24, 2, st[6])
    c.px(26, 3, st[2])

    # --- CROCK 1 (Front-Left): Plump Glossy Onggi Kimchi Jar (x=3..20, y=5..27) ---
    profile_left = [
        (9, 7, 16),
        (10, 7, 16),
        (11, 6, 17),
        (12, 5, 18),
        (13, 4, 19),
        (14, 3, 20),
        (15, 3, 20),
        (16, 3, 20),
        (17, 3, 20),
        (18, 4, 19),
        (19, 4, 19),
        (20, 4, 19),
        (21, 5, 18),
        (22, 5, 18),
        (23, 6, 17),
        (24, 6, 17),
        (25, 7, 16),
        (26, 8, 15),
    ]
    for y, x0, x1 in profile_left:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = ch[1] if x < 10 else ch[0]
            elif x == x1:
                col = dw[0]
            else:
                nx = (x - 11.5) / 8.5
                ny = (y - 16.5) / 9.0
                d = -nx * 0.65 - ny * 0.45 + 0.55
                if d > 0.88:
                    col = ch[7]
                elif d > 0.68:
                    col = ch[6]
                elif d > 0.46:
                    col = ch[5]
                elif d > 0.25:
                    col = ch[4]
                elif d > 0.05:
                    col = ch[3]
                else:
                    col = ch[2]
            c.px(x, y, col)
    c.hline(8, 15, 27, dw[0])
    # Glossy ceramic window highlight on upper-left belly
    c.px(7, 13, ak[7])
    c.px(7, 14, ak[7])
    c.px(8, 13, ch[7])
    c.px(6, 15, ch[7])
    # Folk wave motif around belly (y=17..18)
    for x in range(5, 19):
        wy = 17 if (x % 3 != 0) else 18
        c.px(x, wy, ch[6] if x < 14 else ch[5])
    # Cream fermentation cloth skirt & straw twine around neck (y=10..11)
    c.hline(6, 17, 10, cr[5])
    c.hline(6, 17, 11, yl[3])
    c.px(8, 11, yl[5])
    c.px(12, 11, yl[4])
    c.px(11, 12, cr[4])
    c.px(13, 12, cr[3])
    # 3/4 Fitted Stone Lid on Onggi (y=5..9)
    c.ellipse_Lit(11.5, 7.5, 5.6, 2.2, [st[1], st[3], st[4], st[6]], st[1], st[0])
    c.rect(10, 5, 13, 6, fill=st[5])
    c.hline(10, 12, 5, st[6])
    c.px(13, 6, st[2])

    # --- CROCK 3 (Front-Right): Squat Red-Brown Glazed Crock with Stone Lid (x=29..44, y=8..27) ---
    profile_right = [
        (12, 32, 41),
        (13, 31, 42),
        (14, 30, 43),
        (15, 30, 43),
        (16, 30, 43),
        (17, 30, 43),
        (18, 30, 43),
        (19, 30, 43),
        (20, 30, 43),
        (21, 31, 42),
        (22, 31, 42),
        (23, 31, 42),
        (24, 32, 41),
        (25, 32, 41),
        (26, 33, 40),
    ]
    for y, x0, x1 in profile_right:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = ak[1]
            elif x == x1:
                col = ak[0]
            else:
                nx = (x - 36.5) / 6.8
                ny = (y - 18.5) / 7.5
                d = -nx * 0.65 - ny * 0.45 + 0.55
                if d > 0.86:
                    col = ak[6]
                elif d > 0.64:
                    col = ak[5]
                elif d > 0.40:
                    col = ak[4]
                elif d > 0.18:
                    col = ak[3]
                else:
                    col = ak[2]
            c.px(x, y, col)
    c.hline(33, 40, 27, dw[0])
    # Ear handles on sides
    c.rect(29, 15, 30, 17, fill=ak[4])
    c.px(29, 15, ak[1])
    c.px(29, 17, ak[1])
    c.rect(43, 15, 44, 17, fill=ak[2])
    c.px(44, 16, ak[0])
    # Specular glaze gleam
    c.px(33, 15, ak[7])
    c.px(33, 16, ak[7])
    c.px(34, 15, ak[6])
    # Dark glazed collar + 3/4 Stone Lid (y=8..13)
    c.ellipse_Lit(36.5, 11.2, 5.5, 2.1, [ak[1], ak[2], ak[4], ak[5]], ak[1], ak[0])
    c.ellipse_Lit(36.5, 10.3, 4.4, 1.7, [st[2], st[3], st[5], st[6]], st[1], st[0])
    c.rect(36, 8, 37, 9, fill=st[5])
    c.px(36, 8, st[6])
    return c


# ---------------------------------------------------------------------------
# 3. fm-w03-cel-ham.png — 48x32 (3x2) 저장고 천장 매달린 훈제 햄·소시지 랙
# ---------------------------------------------------------------------------
def gen_cel_ham() -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    ak = R["aka"]
    mp = R["maple"]
    rd = R["red"]
    pk = R["pink"]
    cr = R["cream"]
    st = R["straw"]
    sl = R["steel"]
    gr = R["green"]

    # Lower 3/4 Slatted Drip Tray & Trestle Skid Feet (y=23..30)
    # Left & Right 3/4 Trestle Skid Feet
    for fx0, fx1 in ((2, 8), (39, 45)):
        c.rect(fx0, 24, fx1, 29, fill=wd[3], outline=dw[1])
        c.rect(fx0 + 1, 25, fx1 - 1, 26, fill=fw[4])  # 3/4 top skid surface
        c.hline(fx0 + 1, fx1 - 1, 25, fw[5])
        c.hline(fx0 + 1, fx1 - 1, 28, wd[2])
        c.hline(fx0, fx1, 30, dw[0])

    # Lower Slatted Cedar Shelf between posts (x=8..39, y=24..28)
    c.rect(8, 24, 39, 28, fill=cd[4], outline=dw[1])
    c.hline(9, 38, 25, cd[5])  # 3/4 shelf top surface
    c.hline(9, 38, 26, wd[2])  # slat groove
    c.hline(9, 38, 27, cd[3])  # front rail
    c.hline(9, 38, 29, dw[0])

    # Left & Right Vertical Timber Uprights (x=4..7, x=40..43, y=5..28)
    for px0 in (4, 40):
        c.rect(px0, 5, px0 + 3, 27, fill=wd[3])
        c.vline(px0, 5, 27, dw[1])
        c.vline(px0 + 1, 5, 27, fw[4])
        c.vline(px0 + 2, 5, 27, wd[3])
        c.vline(px0 + 3, 5, 27, dw[1])
    # Diagonal knee braces
    c.line(8, 10, 11, 7, wd[3])
    c.line(8, 11, 12, 7, wd[2])
    c.line(39, 10, 36, 7, wd[3])
    c.line(39, 11, 35, 7, wd[2])

    # Top Heavy Timber Crossbeam with 3/4 Top Plane (x=2..45, y=1..7)
    c.rect(2, 1, 45, 7, fill=fw[4], outline=dw[1])
    c.hline(3, 44, 2, fw[5])  # bright top plane
    c.hline(3, 44, 3, fw[4])
    c.hline(3, 44, 4, fw[2])  # top-to-front edge crease
    c.hline(3, 44, 5, wd[4])  # front beam face
    c.hline(3, 44, 6, wd[2])
    # Forged iron hooks along beam underside (y=6..8)
    hook_xs = [10, 17, 25, 32, 37]
    for hx in hook_xs:
        c.px(hx, 6, sl[5])
        c.px(hx, 7, sl[4])
        c.px(hx, 8, sl[2])

    # 1) Braided White Garlic Strand (x=8..12, y=8..21)
    c.vline(10, 8, 10, st[3])
    bulbs = [(9, 11), (11, 12), (9, 14), (11, 15), (9, 17), (11, 18), (10, 20)]
    for bx, by in bulbs:
        c.rect(bx - 1, by - 1, bx + 1, by + 1, fill=cr[4], outline=cr[1])
        c.px(bx - 1, by - 1, cr[6])
        c.px(bx, by, cr[5])
    c.px(10, 22, st[2])  # root tuft

    # Helper for plump smoked country ham
    def draw_ham(cx: int, y_top: int) -> None:
        # Twine loop + bone hock tip
        c.px(cx, y_top, st[4])
        c.rect(cx - 1, y_top + 1, cx, y_top + 2, fill=cr[5])
        c.px(cx + 1, y_top + 2, ch[2])
        rows = [
            (3, -1, 1),
            (4, -2, 2),
            (5, -2, 2),
            (6, -3, 3),
            (7, -3, 3),
            (8, -4, 3),
            (9, -4, 4),
            (10, -4, 4),
            (11, -4, 4),
            (12, -4, 4),
            (13, -3, 3),
            (14, -2, 2),
        ]
        for dy, dx0, dx1 in rows:
            y = y_top + dy
            for dx in range(dx0, dx1 + 1):
                x = cx + dx
                if dx == dx0:
                    col = ak[1]
                elif dx == dx1 or dy == 14:
                    col = ch[0]
                else:
                    if dx <= -1 and dy <= 9:
                        col = ak[6]
                    elif dx <= 0 and dy <= 11:
                        col = ak[5]
                    elif dx <= 2:
                        col = ak[4]
                    else:
                        col = ch[3]
                c.px(x, y, col)
        # Specular smoky sheen + curing twine netting
        c.px(cx - 2, y_top + 7, ak[7])
        c.px(cx - 2, y_top + 8, ak[7])
        for ty in (y_top + 7, y_top + 10):
            for tx in range(cx - 3, cx + 3):
                if (tx + ty) % 2 == 0:
                    c.px(tx, ty, st[4])

    # 2) Two Cured Country Hams (cx=17, cx=25)
    draw_ham(17, 8)
    draw_ham(25, 9)

    # 3) Linked Smoked Sausage U-Loop (x=30..35, y=8..21)
    c.px(32, 8, st[4])
    for sy0, sy1 in ((9, 13), (15, 19)):
        # Left link & right link
        c.rect(30, sy0, 32, sy1, fill=mp[3], outline=mp[1])
        c.px(31, sy0 + 1, rd[4])
        c.px(31, sy0 + 2, pk[4])
        c.rect(33, sy0 + 1, 35, sy1 + 1, fill=mp[2], outline=mp[0])
        c.px(34, sy0 + 2, mp[4])
    c.px(31, 14, st[3])
    c.px(34, 15, st[3])
    c.hline(31, 34, 20, mp[2])

    # 4) Dried Red Chili String (x=36..39, y=8..22)
    c.px(37, 8, gr[2])
    chilies = [(36, 10, 38), (38, 12, 36), (36, 14, 39), (38, 16, 36), (37, 18, 39), (37, 20, 36)]
    for x_base, cy, x_tip in chilies:
        c.px(37, cy - 1, gr[3])
        c.line(x_base, cy, x_tip, cy + 1, rd[3])
        c.px(x_base, cy, rd[4])
        c.px(x_tip, cy + 1, mp[2])
    return c


# ---------------------------------------------------------------------------
# 4. fm-w03-cel-potato.png — 48x32 (3x2) 지하 저장고 감자·양파 통풍 나무통
# ---------------------------------------------------------------------------
def gen_cel_potato() -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    pk = R["pink"]
    cr = R["cream"]
    gr = R["green"]
    md = R["midori"]
    ak = R["aka"]
    sl = R["steel"]

    # Back Frame & 3/4 Open Top Bin Box (x=2..45, y=3..30)
    c.rect(2, 4, 45, 28, fill=dw[1])
    # Top Back Cedar Rim (y=3..5, visible 3/4 top edge)
    c.rect(2, 3, 45, 5, fill=cd[5], outline=dw[1])
    c.hline(3, 44, 4, cd[6])

    # Dark interior cavities for the 3 produce bays (y=6..17)
    c.rect(4, 6, 15, 17, fill=wd[1])
    c.rect(18, 6, 29, 17, fill=wd[1])
    c.rect(32, 6, 43, 17, fill=wd[1])

    # Bay 1 (x=5..15, y=6..17): Overflowing Russet & Golden Potatoes
    potatoes = [
        (7.5, 8.0, 2.6, 1.8),
        (12.5, 8.2, 2.5, 1.8),
        (10.0, 10.2, 2.8, 2.0),
        (6.8, 11.8, 2.5, 1.9),
        (13.2, 11.6, 2.5, 1.9),
        (9.8, 13.8, 2.9, 2.0),
        (6.5, 15.2, 2.4, 1.7),
        (13.0, 15.0, 2.6, 1.8),
        (10.2, 16.0, 2.5, 1.6),
    ]
    pot_ramp = [ch[2], yl[1], yl[2], yl[3], yl[4], yl[5]]
    for px_c, py_c, rx, ry in potatoes:
        c.ellipse_Lit(px_c, py_c, rx, ry, pot_ramp, wd[2], wd[1])
        c.px(int(px_c + 1), int(py_c), ch[3])  # potato eye speckle

    # Bay 2 (x=18..29, y=6..17): Purple-Top Turnips & Copper Onions
    turnips = [
        (20.5, 8.8, True),
        (26.2, 8.6, False),
        (23.5, 10.8, True),
        (20.0, 13.0, False),
        (26.8, 12.8, True),
        (23.2, 14.8, True),
        (20.2, 15.8, True),
        (26.5, 15.8, False),
    ]
    for tx, ty, is_turnip in turnips:
        if is_turnip:
            # Green sprout tuft
            ix, iy = int(tx), int(ty)
            c.px(ix, iy - 3, gr[3])
            c.px(ix - 1, iy - 2, gr[4])
            c.px(ix + 1, iy - 2, gr[2])
            # Cream lower bulb + purple-pink crown
            c.ellipse_Lit(tx, ty + 0.4, 2.4, 1.9, [cr[1], cr[3], cr[5], cr[6]], wd[2], wd[1])
            c.ellipse_Lit(tx, ty - 0.5, 2.1, 1.1, [pk[1], pk[2], pk[3], pk[4]], pk[1], pk[0])
        else:
            # Golden-copper onion
            c.ellipse_Lit(tx, ty, 2.3, 1.8, [og[1], og[2], og[3], og[4], og[5]], og[0], wd[1])
            c.px(int(tx), int(ty - 2), yl[4])

    # Bay 3 (x=32..43, y=6..17): Winter Squash & Green Kabocha
    squashes = [
        (35.2, 8.8, 3.0, 2.2, True),
        (40.5, 9.2, 2.8, 2.1, False),
        (37.8, 12.2, 3.2, 2.3, True),
        (34.5, 14.8, 2.8, 2.0, False),
        (40.6, 14.6, 2.9, 2.1, True),
    ]
    for sx, sy, rx, ry, is_orange in squashes:
        if is_orange:
            c.ellipse_Lit(sx, sy, rx, ry, [ak[2], og[1], og[2], og[3], og[4], og[5]], og[0], dw[1])
            c.vline(int(sx), int(sy - 1), int(sy + 1), og[2])  # pumpkin rib
        else:
            c.ellipse_Lit(sx, sy, rx, ry, [md[1], md[2], md[3], md[4], md[5]], md[0], dw[1])
            c.vline(int(sx), int(sy - 1), int(sy + 1), md[2])
        c.px(int(sx), int(sy - 2), R["straw"][4])  # woody stem

    # Sloped 3/4 Cedar Side & Divider Walls (x=2..4, 16..17, 30..31, 43..45)
    dividers = [(2, 4), (16, 17), (30, 31), (43, 45)]
    for dx0, dx1 in dividers:
        c.rect(dx0, 4, dx1, 29, fill=cd[4])
        c.vline(dx0, 4, 29, dw[1] if dx0 == 2 else cd[5])
        c.vline(dx1, 4, 29, dw[1] if dx1 == 45 else wd[2])
        if dx1 - dx0 == 2:
            c.vline(dx0 + 1, 4, 17, cd[6])  # bright 3/4 top bevel of side wall
            c.vline(dx0 + 1, 18, 28, cd[4])

    # Slatted Cedar Front Apron (y=17..28) with ventilation gaps peeking produce!
    c.hline(3, 44, 17, cd[6])  # front rim top bevel
    c.hline(3, 44, 18, cd[4])
    for slat_y in (20, 23, 26):
        c.hline(3, 44, slat_y, cd[5])
        c.hline(3, 44, slat_y + 1, cd[3])
    # 1px dark ventilation gaps at y=19, 22, 25 with produce color glimpses
    for gy in (19, 22, 25):
        c.hline(5, 15, gy, dw[1])
        c.hline(18, 29, gy, dw[1])
        c.hline(32, 42, gy, dw[1])
        for gx in (7, 10, 13):
            c.px(gx, gy, yl[2])
        for gx in (20, 24, 27):
            c.px(gx, gy, cr[3] if gx != 24 else pk[2])
        for gx in (34, 38, 41):
            c.px(gx, gy, og[2] if gx != 38 else md[2])
        # Nail heads on posts
        for nx in (3, 16, 30, 44):
            c.px(nx, gy + 1, sl[3])

    # Short Cedar Block Feet & Ground Contact Shadow (y=28..30)
    c.hline(2, 45, 28, wd[2])
    for fx0, fx1 in ((2, 6), (15, 18), (29, 32), (41, 45)):
        c.rect(fx0, 28, fx1, 29, fill=cd[3], outline=dw[1])
        c.px(fx0 + 1, 28, cd[5])
        c.hline(fx0, fx1, 30, dw[0])
    c.hline(7, 14, 29, dw[0])
    c.hline(19, 28, 29, dw[0])
    c.hline(33, 40, 29, dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. fm-w03-cel-shelf.png — 48x48 (3x3) 저장고 유리 병조림·과일청 선반
# ---------------------------------------------------------------------------
def gen_cel_shelf() -> Canvas:
    c = Canvas(48, 48)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    gr = R["green"]
    md = R["midori"]
    pk = R["pink"]
    cr = R["cream"]
    gl = R["glass"]
    sl = R["steel"]
    wh = R["white"]

    # Recessed Tongue-and-Groove Wooden Backboard (x=3..44, y=9..43)
    c.rect(3, 9, 44, 43, fill=wd[1], outline=dw[1])
    for bx in range(7, 43, 5):
        c.vline(bx, 10, 42, dw[1])
        c.vline(bx + 1, 10, 42, wd[2])

    # 3/4 Top Plank Deck (x=2..45, y=4..9)
    c.rect(2, 4, 45, 9, fill=fw[4], outline=dw[1])
    c.hline(3, 40, 5, fw[5])
    c.hline(3, 44, 6, fw[2])  # plank seam
    c.hline(3, 38, 7, fw[4])
    c.hline(3, 44, 8, wd[3])  # front lip

    # Top-of-shelf cozy cellar props (y=1..7)
    # Left: Honey pot with cloth cover (x=6..12, y=1..7)
    c.rect(6, 3, 12, 6, fill=ch[5], outline=ch[1])
    c.px(7, 4, ch[7])
    c.px(8, 4, ch[6])
    c.hline(6, 12, 2, cr[5])
    c.hline(7, 11, 1, cr[6])
    c.hline(6, 12, 3, mp[3])  # red string tie
    # Center: Extra jam jar pair on top (x=20..28, y=1..7)
    c.rect(20, 2, 23, 6, fill=rd[3], outline=rd[0])
    c.px(21, 3, wh[6])
    c.hline(20, 23, 1, sl[5])
    c.rect(25, 3, 28, 6, fill=yl[3], outline=yl[0])
    c.px(26, 4, wh[6])
    c.hline(25, 28, 2, sl[5])
    # Right: Shallow wooden apple/fruit tray (x=33..42, y=2..7)
    c.rect(33, 4, 42, 6, fill=cd[4], outline=wd[1])
    c.hline(34, 41, 4, cd[6])
    for ax, acol in ((35, rd[3]), (38, rd[4]), (40, gr[3])):
        c.rect(ax, 2, ax + 1, 3, fill=acol)
        c.px(ax, 2, wh[5] if acol != gr[3] else gr[5])

    # Side Uprights & Center Stile (x=3..5, x=23..24, x=42..44)
    for x0, x1 in ((3, 5), (23, 24), (42, 44)):
        c.rect(x0, 9, x1, 43, fill=wd[3])
        c.vline(x0, 9, 43, dw[1] if x0 == 3 else fw[3])
        if x1 - x0 == 2:
            c.vline(x0 + 1, 9, 43, fw[4] if x0 == 3 else wd[4])
        c.vline(x1, 9, 43, dw[1] if x1 == 44 else wd[2])

    # 3 Deep 3/4 Shelves (y=19..21, y=30..32, y=41..43)
    for sy in (19, 30, 41):
        c.hline(5, 42, sy, fw[3])      # back 3/4 shelf floor
        c.hline(4, 43, sy + 1, fw[4])  # front lit 3/4 shelf lip
        c.hline(4, 43, sy + 2, wd[3])  # front face thickness
        c.vline(3, sy, sy + 2, dw[1])
        c.vline(44, sy, sy + 2, dw[1])

    def draw_jar(x0: int, y_base: int, w: int, h: int, ramp: list[Color], brass_lid: bool, labeled: bool) -> None:
        y0 = y_base - h + 1
        x1 = x0 + w - 1
        # Jar body with warm dark outline & top-left glass reflection
        for y in range(y0 + 2, y_base + 1):
            for x in range(x0, x1 + 1):
                if x == x0:
                    col = ramp[1]
                elif x == x1 or y == y_base:
                    col = ramp[0]
                elif x == x0 + 1:
                    col = ramp[min(len(ramp) - 1, 4)]
                elif x == x1 - 1:
                    col = ramp[2]
                else:
                    col = ramp[3]
                c.px(x, y, col)
        # Shoulder taper + 3/4 Lid (2px tall: top oval + rim band)
        lid_hi = yl[5] if brass_lid else sl[6]
        lid_mid = yl[4] if brass_lid else sl[4]
        lid_sh = yl[1] if brass_lid else sl[2]
        c.hline(x0 + 1, x1 - 1, y0, lid_hi)
        c.hline(x0, x1, y0 + 1, lid_mid)
        c.px(x0, y0 + 1, lid_hi)
        c.px(x1, y0 + 1, lid_sh)
        # Crisp vertical glass gleam
        c.px(x0 + 1, y0 + 2, wh[6])
        c.px(x0 + 1, y0 + 3, gl[6])
        if h >= 8:
            c.px(x0 + 1, y0 + 4, ramp[min(len(ramp) - 1, 5)])
        # Optional paper label
        if labeled and w >= 5:
            ly = y_base - 3
            c.rect(x0 + 1, ly, x1 - 1, ly + 1, fill=cr[5])
            c.px(x0 + 2, ly, wd[3])

    # Shelf 1 Jars (y_base = 19): Jams, Berry Preserves & Honey
    draw_jar(6, 19, 5, 8, rd, False, True)     # Strawberry jam
    draw_jar(12, 19, 5, 7, og, True, False)    # Apricot preserve
    draw_jar(18, 19, 4, 8, mp, False, False)   # Cherry syrup
    draw_jar(26, 19, 5, 8, yl, True, True)     # Wildflower honey
    draw_jar(32, 19, 4, 7, pk, False, False)   # Raspberry jelly
    draw_jar(37, 19, 5, 8, ch, True, True)     # Apple butter

    # Shelf 2 Jars (y_base = 30): Pickles, Marmalade & Spiced Fruits
    draw_jar(6, 30, 5, 8, gr, False, True)     # Dill pickles
    draw_jar(12, 30, 5, 8, md, False, False)   # Brined olives
    draw_jar(18, 30, 4, 7, og, True, True)     # Marmalade
    draw_jar(26, 30, 5, 8, R["aka"], True, False)  # Spiced peaches
    draw_jar(32, 30, 5, 8, gr, False, True)    # Cucumber spears
    draw_jar(38, 30, 4, 7, yl, True, False)    # Lemon curd

    # Shelf 3 Jars (y_base = 41): Large Quart Jars of Beets, Cider & Peppers
    draw_jar(6, 41, 6, 9, rd, False, True)     # Pickled beets
    draw_jar(13, 41, 5, 8, cr, False, False)   # Pickled garlic cloves
    draw_jar(19, 41, 4, 8, ch, True, False)    # Dark molasses
    draw_jar(26, 41, 5, 9, gr, False, True)    # Pickled peppers
    c.px(28, 37, rd[4])                        # Red chili visible inside green brine!
    draw_jar(32, 41, 5, 8, yl, True, True)     # Canned pears
    draw_jar(38, 41, 4, 9, pk, False, False)   # Plum wine

    # Base Apron & 4 Sturdy Block Feet (y=44..46)
    feet = [(3, 7), (15, 18), (29, 32), (40, 44)]
    for fx0, fx1 in feet:
        c.rect(fx0, 44, fx1, 45, fill=wd[3], outline=dw[1])
        c.px(fx0 + 1, 44, fw[3])
        c.hline(fx0, fx1, 46, dw[0])
    c.hline(8, 14, 44, dw[0])
    c.hline(19, 28, 44, dw[0])
    c.hline(33, 39, 44, dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. fm-w03-cel-cask.png — 48x32 (3x2) 지하 저장고 대형 눕힌 숙성 오크통
# ---------------------------------------------------------------------------
def gen_cel_cask() -> Canvas:
    c = Canvas(48, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    mp = R["maple"]
    sl = R["steel"]

    # Heavy Notched Timber Chock Cradles underneath (y=20..30)
    # Stretcher cross-bar
    c.rect(17, 25, 34, 27, fill=wd[2], outline=dw[1])
    c.hline(18, 33, 25, wd[4])
    for cx0, cx1 in ((12, 18), (33, 39)):
        # 3/4 projecting timber chock block
        c.rect(cx0, 21, cx1, 29, fill=wd[3], outline=dw[1])
        c.rect(cx0 + 1, 22, cx1 - 1, 24, fill=fw[4])  # lit 3/4 front-top chamfer
        c.hline(cx0 + 1, cx1 - 1, 22, fw[5])
        c.hline(cx0 + 1, cx1 - 1, 28, wd[2])
        c.hline(cx0, cx1, 30, dw[0])
    c.hline(19, 32, 29, dw[0])

    # Horizontal Bulging Oak Stave Body (x=10..44, y=2..24)
    hoop_cols = {16, 17, 23, 24, 33, 34, 40, 41}
    for x in range(10, 45):
        # Smooth barrel bilge curve peaking around x=27
        u = (x - 27.0) / 17.5
        bulge = max(0.0, 1.0 - u * u)
        y_top = int(round(5.2 - 3.0 * bulge))
        y_bot = int(round(21.8 + 2.4 * bulge))
        is_hoop = x in hoop_cols

        for y in range(y_top, y_bot + 1):
            v = (y - y_top) / max(1, (y_bot - y_top))
            if y == y_top:
                col = sl[2] if is_hoop else wd[2]
            elif y == y_bot or x == 44:
                col = sl[0] if is_hoop else dw[1]
            elif is_hoop:
                if v < 0.22:
                    col = sl[5]
                elif v < 0.45:
                    col = sl[4]
                elif v < 0.72:
                    col = sl[3]
                else:
                    col = sl[1]
            else:
                # 3/4 Oak stave cylindrical shading + stave seams
                stave_seam = y in (y_top + 3, y_top + 7, y_top + 11, y_top + 15)
                if stave_seam:
                    col = fw[2] if v < 0.5 else wd[2]
                elif v < 0.18:
                    col = fw[5]
                elif v < 0.36:
                    col = ch[6]
                elif v < 0.56:
                    col = fw[4]
                elif v < 0.76:
                    col = ch[4]
                else:
                    col = wd[3]
            c.px(x, y, col)

        # Metallic rivets on upper 3/4 surface of iron hoops
        if x in (16, 23, 33, 40):
            c.px(x, y_top + 3, sl[6])
            c.px(x, y_top + 9, sl[5])

    # Left-Front 3/4 Elliptical Recessed Oak Barrel Head (cx=10.5, cy=13.5, rx=4.8, ry=8.5)
    c.ellipse_Lit(10.5, 13.5, 4.8, 8.5, [wd[2], wd[3], fw[4], fw[5]], wd[2], dw[1])
    # Recessed inner head planks
    for y in range(7, 21):
        for x in range(7, 14):
            nx = (x - 10.5) / 3.4
            ny = (y - 13.5) / 6.6
            if nx * nx + ny * ny <= 1.0:
                if nx < -0.35 or ny < -0.55:
                    col = dw[2]  # cast shadow from outer chime rim
                elif x in (9, 11):
                    col = wd[3]
                else:
                    col = fw[3] if y < 14 else wd[4]
                c.px(x, y, col)
    # Horizontal oak head cross-brace
    c.rect(7, 12, 13, 14, fill=fw[4])
    c.hline(7, 13, 14, wd[2])

    # Top Wooden Bung Plug & Wax Ring (x=26..29, y=2..5) -> unmistakable 3/4 top cue!
    c.rect(26, 3, 29, 5, fill=mp[3])
    c.rect(27, 2, 28, 4, fill=cd[6])
    c.px(26, 2, cd[4])
    c.px(29, 2, cd[3])

    # Brass Tap Spigot protruding from lower-front barrel head (x=4..9, y=16..20)
    c.rect(6, 17, 9, 18, fill=yl[4])
    c.hline(6, 8, 16, yl[5])  # T-valve handle
    c.px(7, 15, yl[5])
    c.rect(5, 18, 6, 20, fill=ch[6])  # spout nozzle
    c.px(5, 20, ch[3])

    # Small Cedar Drip Catch Tub under Spigot (x=2..10, y=24..30)
    c.rect(2, 25, 10, 29, fill=cd[4], outline=dw[1])
    c.hline(3, 9, 24, cd[5])       # 3/4 tub back rim
    c.hline(3, 9, 25, mp[2])       # dark ruby wine inside tub!
    c.px(5, 25, mp[4])             # wine gleam
    c.hline(3, 9, 26, cd[5])       # front tub rim
    c.hline(3, 9, 27, sl[3])       # mini iron hoop
    c.hline(3, 9, 28, cd[3])
    c.hline(2, 10, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. fm-w03-cel-scale.png — 32x32 (2x2) 창고 곡물 계량 주철 대저울
# ---------------------------------------------------------------------------
def gen_cel_scale() -> Canvas:
    c = Canvas(32, 32)
    dw = R["darkwood"]
    sl = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    ch = R["cha"]
    cr = R["cream"]
    mp = R["maple"]
    st = R["straw"]

    # 3/4 Cast-Iron Platform Base (x=3..28, y=20..30)
    c.rect(3, 20, 28, 28, fill=sl[3], outline=sl[0])
    # Visible 3/4 flat top deck (y=21..25)
    c.rect(4, 21, 27, 25, fill=sl[4])
    c.hline(4, 26, 21, sl[5])
    c.vline(4, 21, 25, sl[5])
    for tx in range(6, 26, 3):
        c.px(tx, 23, sl[3])
        c.px(tx + 1, 24, sl[2])
    # Front heavy cast-iron skirt (y=26..28)
    c.hline(4, 27, 26, sl[2])
    c.hline(4, 27, 27, sl[1])
    # 4 short iron corner wheels/feet (y=28..30)
    for fx in (4, 10, 21, 26):
        c.rect(fx, 28, fx + 1, 29, fill=kr[2])
        c.px(fx, 28, sl[4])
        c.hline(fx, fx + 1, 30, kr[0])
    c.hline(6, 25, 29, kr[0])

    # Vintage Cast-Iron Upright Pillar at Back-Left (x=6..9, y=11..22)
    c.rect(6, 11, 9, 22, fill=sl[2], outline=sl[0])
    c.vline(7, 11, 21, sl[4])
    c.px(7, 15, sl[5])
    c.rect(5, 21, 10, 22, fill=sl[3], outline=sl[0])

    # Brass Steelyard Balance Beam extending right (x=12..24, y=4..10)
    c.hline(11, 24, 5, yl[4])
    c.hline(11, 23, 4, yl[5])
    c.px(24, 5, ch[3])
    # Sliding brass poise weight
    c.rect(16, 3, 18, 6, fill=ch[6], outline=ch[2])
    c.px(17, 4, yl[5])
    # Hanging counter-weight disc stack (x=21..24, y=6..10)
    c.vline(22, 6, 8, sl[4])
    c.rect(21, 8, 24, 10, fill=yl[4], outline=ch[1])
    c.hline(21, 23, 8, yl[5])

    # Round Brass-Trimmed Vintage Scale Dial Head (cx=7.5, cy=6.5, r=4.5)
    c.ellipse_Lit(7.5, 6.5, 4.6, 4.6, [ch[2], yl[2], yl[4], yl[5]], ch[2], ch[0])
    c.ellipse_Lit(7.5, 6.5, 3.2, 3.2, [cr[3], cr[4], cr[5], cr[6]], sl[2], sl[2])
    # Dial ticks & red indicator needle
    for dx, dy in ((0, -2), (2, 0), (-2, 0), (-1, -2), (1, -2)):
        c.px(7 + dx, 6 + dy, sl[2])
    c.line(7, 7, 9, 5, mp[4])
    c.px(7, 7, sl[1])

    # Plump Tied Burlap Sack of Oats on the Platform (x=11..27, y=8..25)
    # Cast shadow on iron deck
    c.hline(11, 26, 25, sl[1])
    # Sack rounded body (y=12..24)
    sack_rows = [
        (12, 14, 24),
        (13, 13, 25),
        (14, 12, 26),
        (15, 11, 27),
        (16, 11, 27),
        (17, 11, 27),
        (18, 11, 27),
        (19, 11, 27),
        (20, 11, 27),
        (21, 11, 27),
        (22, 12, 26),
        (23, 12, 26),
        (24, 13, 25),
    ]
    for y, x0, x1 in sack_rows:
        for x in range(x0, x1 + 1):
            if x == x0:
                col = st[1]
            elif x == x1 or y == 24:
                col = st[0]
            else:
                nx = (x - 19.0) / 8.0
                ny = (y - 18.0) / 6.5
                d = -nx * 0.6 - ny * 0.5 + 0.52
                weave = ((x + y) % 3 == 0)
                if d > 0.78:
                    col = st[5] if not weave else st[4]
                elif d > 0.50:
                    col = st[4] if not weave else yl[3]
                elif d > 0.22:
                    col = st[3] if not weave else st[2]
                else:
                    col = st[2]
            c.px(x, y, col)

    # Stenciled red/brown farm grain stripe across sack belly (y=17..19)
    c.hline(14, 24, 18, mp[3])
    c.px(17, 17, mp[4])
    c.px(18, 17, mp[3])
    c.px(20, 17, mp[3])
    c.px(19, 19, ch[3])

    # Cinch-tied neck + ruffled open top brimming with golden oats (x=14..24, y=8..12)
    c.rect(14, 8, 23, 10, fill=st[3], outline=st[0])
    # Golden oats visible inside the 3/4 open sack mouth!
    c.hline(16, 21, 8, st[4])
    c.hline(16, 21, 9, yl[5])
    c.px(17, 9, ch[6])
    c.px(20, 9, ch[7])
    c.px(15, 8, st[5])  # left ruffled ear
    c.px(22, 8, st[4])  # right ruffled ear
    # Red twine tie around neck (y=11)
    c.hline(15, 23, 11, mp[3])
    c.px(16, 11, mp[4])
    c.px(19, 12, mp[3])
    return c


# ---------------------------------------------------------------------------
# 8. fm-w03-cel-dolly.png — 32x32 (2x2) 창고 자루 운반 2륜 철제 핸드트럭
# ---------------------------------------------------------------------------
def gen_cel_dolly() -> Canvas:
    c = Canvas(32, 32)
    mp = R["maple"]
    rd = R["red"]
    sl = R["steel"]
    kr = R["kuro"]
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    cd = R["cedar"]
    og = R["orange"]
    bl = R["blue"]

    # Red-Painted Tubular Steel Hand-Truck Frame (x=4..19, y=2..25)
    # Curved top handle loop in 3/4 perspective
    c.hline(6, 14, 2, mp[4])
    c.hline(7, 13, 2, rd[4])  # top-left bright red paint gleam
    c.hline(5, 15, 3, mp[3])
    c.px(5, 3, mp[4])
    c.px(15, 3, mp[1])
    # Left & Right inclined red steel side rails
    for i in range(18):
        y = 4 + i
        lx = 5 + (i // 5)
        rx = 15 + (i // 5)
        c.px(lx - 1, y, mp[1])
        c.px(lx, y, rd[4] if i < 10 else mp[4])
        c.px(lx + 1, y, mp[2])

        c.px(rx - 1, y, mp[1])
        c.px(rx, y, mp[3])
        c.px(rx + 1, y, mp[0])

    # Curved red steel cross-straps at y=6 and y=11
    c.hline(6, 15, 6, mp[3])
    c.hline(6, 14, 5, mp[4])
    c.hline(7, 16, 10, mp[2])

    # Far Right Wheel peeking under axle (x=19..23, y=24..29)
    c.ellipse_Lit(21.0, 26.5, 2.5, 2.5, [kr[1], kr[2], kr[3]], kr[0], kr[0])
    c.px(21, 26, sl[4])

    # 3/4 Heavy Steel Nose-Plate / Toe Blade jutting forward (x=10..29, y=24..29)
    c.rect(10, 24, 28, 28, fill=sl[3], outline=sl[0])
    c.hline(11, 27, 25, sl[5])
    c.hline(11, 27, 26, sl[4])
    c.hline(11, 27, 27, sl[2])
    c.hline(11, 28, 29, kr[0])
    # Red steel side gusset brackets linking rails to nose-plate
    c.rect(9, 23, 12, 26, fill=mp[3], outline=mp[0])
    c.px(10, 24, mp[4])

    # --- 3 Stacked Flour & Sugar Bags on the Hand-Truck (x=9..27, y=8..26) ---
    # 1) Bottom Bag: Plump Cream Flour Sack (x=10..27, y=18..26)
    c.rect(10, 18, 27, 25, fill=cr[4], outline=cr[0])
    c.hline(11, 26, 19, cr[6])
    c.hline(11, 25, 20, cr[5])
    c.hline(11, 26, 24, cr[2])
    c.vline(26, 19, 24, cr[2])
    c.px(10, 18, cr[5])  # tied corner ear
    c.px(27, 25, cr[1])
    # Blue & red flour mill badge on front edge
    c.rect(17, 21, 21, 23, fill=cr[5])
    c.hline(18, 20, 22, bl[3])
    c.px(19, 21, mp[4])

    # 2) Middle Bag: Golden-Tan Cane Sugar Sack (x=9..25, y=13..19)
    c.rect(9, 13, 25, 18, fill=cd[5], outline=cd[1])
    c.hline(10, 24, 14, cd[6])
    c.hline(10, 23, 15, og[5])
    c.hline(11, 23, 16, mp[3])  # red sugar sack stripe
    c.hline(10, 24, 17, cd[4])
    c.px(9, 14, cd[6])

    # 3) Top Bag: Crisp White Refined Sugar Bag with wide 3/4 Top Face (x=9..23, y=8..14)
    c.rect(9, 8, 23, 13, fill=cw[4], outline=cw[0])
    # Wide bright 3/4 top plane (y=9..11)
    c.rect(10, 9, 22, 11, fill=wh[6])
    c.hline(10, 22, 11, cw[5])
    # Front thickness & corner ear folds (y=12..13)
    c.hline(10, 22, 12, cw[3])
    c.px(9, 8, cw[4])   # top-left ear corner
    c.px(23, 9, cw[3])  # top-right ear corner
    # Blue diamond sugar emblem on the 3/4 top surface!
    c.hline(15, 17, 10, bl[4])
    c.px(16, 9, bl[3])

    # Foreground Left Rubber & Red-Hub Wheel (cx=6.0, cy=23.5, rx=3.5, ry=4.0)
    c.ellipse_Lit(6.0, 23.5, 3.4, 3.8, [kr[1], kr[2], kr[3], kr[4]], kr[1], kr[0])
    c.rect(5, 22, 7, 25, fill=mp[3])
    c.px(5, 22, rd[4])
    c.px(6, 23, sl[6])  # bright steel axle bolt
    c.hline(4, 8, 28, kr[0])
    return c


# ---------------------------------------------------------------------------
# 9. fm-w03-cel-lamp.png — 16x32 (1x2) 지하 창고 벽면 매달림 황동 등유램프
# ---------------------------------------------------------------------------
def gen_cel_lamp() -> Canvas:
    c = Canvas(16, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]
    gl = R["glass"]
    sl = R["steel"]

    # 3/4 Rustic Oak Wall Plaque & Projecting Peg (x=4..11, y=2..9)
    c.rect(4, 2, 11, 9, fill=wd[3], outline=dw[1])
    c.hline(5, 10, 3, fw[4])  # top bevel
    c.vline(5, 3, 8, fw[3])
    c.px(5, 3, sl[4])         # top screw
    c.px(10, 3, sl[3])
    # Projecting 3/4 wooden peg arm jutting forward (x=6..9, y=4..7)
    c.rect(6, 4, 9, 6, fill=fw[5])
    c.hline(6, 9, 5, cd[5])
    c.hline(6, 9, 6, wd[4])
    c.px(7, 4, cd[6])         # peg notch tip

    # Brass Bail Hanging Ring (x=6..9, y=7..9)
    c.px(6, 7, yl[4])
    c.px(9, 7, ch[5])
    c.px(5, 8, yl[5])
    c.px(10, 8, ch[4])
    c.hline(6, 9, 9, yl[4])

    # Tiered Brass Chimney Vent Dome (x=4..11, y=10..13)
    c.hline(6, 9, 10, yl[5])  # 3/4 dome crown
    c.hline(5, 10, 11, yl[4])
    c.px(5, 11, yl[5])
    c.px(10, 11, ch[4])
    c.hline(4, 11, 12, ch[6])
    c.px(4, 12, yl[5])
    c.px(11, 12, ch[2])
    c.hline(4, 11, 13, ch[3])  # vent slots shadow line
    c.px(6, 13, ch[6])
    c.px(8, 13, ch[5])

    # Curved Brass Side Guard Tubes (x=2..3 and x=12..13, y=12..23)
    c.px(3, 12, yl[4])
    c.vline(2, 13, 21, yl[3])
    c.px(2, 14, yl[5])
    c.px(3, 22, ch[5])

    c.px(12, 12, ch[4])
    c.vline(13, 13, 21, ch[3])
    c.px(13, 20, ch[2])
    c.px(12, 22, ch[3])

    # Warm Glowing Glass Hurricane Chimney Globe (x=4..11, y=14..22)
    for y in range(14, 23):
        x0 = 4 if 15 <= y <= 21 else 5
        x1 = 11 if 15 <= y <= 21 else 10
        for x in range(x0, x1 + 1):
            if x == x0:
                col = ch[4]
            elif x == x1:
                col = ch[2]
            else:
                # Warm radiant glow around central flame (7.5, 18.5)
                dist = math.hypot(x - 7.5, (y - 18.5) * 0.85)
                if dist < 1.1:
                    col = wh[6]
                elif dist < 1.9:
                    col = yl[5]
                elif dist < 2.8:
                    col = ch[7]
                else:
                    col = og[4]
            c.px(x, y, col)
    # Crisp cyan-white glass reflection streak on upper-left globe curve
    c.px(5, 15, gl[6])
    c.px(5, 16, wh[6])
    c.px(5, 17, gl[5])

    # 3/4 Brass Fuel Reservoir Base / Fount (x=3..12, y=22..28)
    c.hline(5, 10, 22, yl[4])   # brass burner collar
    c.px(6, 22, yl[5])
    c.px(12, 22, yl[4])         # wick adjuster thumbwheel
    # Wide 3/4 elliptical upper tank shoulder (y=23..25)
    c.hline(4, 11, 23, yl[4])
    c.hline(5, 8, 23, yl[5])
    c.hline(3, 12, 24, ch[6])
    c.px(3, 24, ch[3])
    c.px(4, 24, yl[5])
    c.px(5, 24, yl[5])
    c.px(12, 24, ch[1])
    # Rounded brass tank belly & base rim (y=25..28)
    c.hline(3, 12, 25, ch[5])
    c.px(3, 25, ch[2])
    c.px(4, 25, ch[7])
    c.px(11, 25, ch[3])
    c.px(12, 25, ch[1])

    c.hline(3, 12, 26, ch[4])
    c.px(3, 26, ch[1])
    c.px(4, 26, ch[6])
    c.px(11, 26, ch[2])
    c.px(12, 26, ch[0])

    c.hline(4, 11, 27, ch[2])
    c.px(5, 27, ch[4])
    c.px(6, 27, ch[5])
    c.hline(4, 11, 28, ch[0])   # warm dark outline bottom
    return c


# ---------------------------------------------------------------------------
# 10. fm-w03-cel-crate.png — 32x32 (2x2) 창고 구석 빈 나무 상자·짚더미
# ---------------------------------------------------------------------------
def gen_cel_crate() -> Canvas:
    c = Canvas(32, 32)
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    st = R["straw"]
    mp = R["maple"]
    sl = R["steel"]

    # Golden Corner Straw Pile & Loose Hay Base (left x=1..8, y=16..29 & floor y=26..30)
    straw_blobs = [
        (4.5, 21.0, 3.2, 4.5),
        (6.0, 25.5, 4.5, 3.0),
        (15.0, 28.0, 7.0, 1.8),
    ]
    for sx, sy, rx, ry in straw_blobs:
        c.ellipse_Lit(sx, sy, rx, ry, [st[1], yl[1], yl[2], yl[4], yl[5]], yl[1], dw[1])
    # Crisp straw stalk wisps
    wisps = [
        (1, 23, 4, 21, yl[4]),
        (2, 18, 5, 20, yl[5]),
        (1, 26, 5, 25, st[4]),
        (2, 28, 7, 29, yl[3]),
        (8, 29, 13, 30, yl[4]),
        (14, 29, 18, 30, st[4]),
    ]
    for x0, y0, x1, y1, col in wisps:
        c.line(x0, y0, x1, y1, col)

    # --- Bottom-Left Large Empty Slatted Wooden Crate (x=3..20, y=12..28) ---
    # 3/4 Open Top Rim + Hollow Recessed Interior (x=3..20, y=12..18)
    c.rect(3, 12, 20, 18, fill=fw[4], outline=dw[1])
    c.hline(4, 19, 13, fw[5])
    # Hollow dark interior (x=5..18, y=14..17)
    c.rect(5, 14, 18, 17, fill=wd[1])
    c.hline(5, 18, 15, dw[2])  # interior back slat gap
    c.vline(17, 14, 17, wd[3])  # lit right inner wall
    c.vline(18, 14, 17, wd[4])
    # Loose golden packing straw inside the empty crate!
    c.line(6, 17, 9, 16, yl[4])
    c.line(8, 17, 12, 17, yl[5])
    c.px(14, 17, yl[3])
    # Front top rim rail at y=18
    c.hline(4, 19, 18, fw[5])

    # Slatted Front Elevation (x=3..20, y=19..28)
    c.rect(3, 19, 20, 28, fill=fw[3], outline=dw[1])
    for sy in (19, 22, 25):
        c.hline(4, 19, sy, fw[4])
        c.hline(4, 19, sy + 1, cd[4])
    # Slat ventilation gaps at y=21, 24
    c.hline(5, 18, 21, dw[1])
    c.hline(5, 18, 24, dw[1])
    # Vertical corner stile posts (x=4..5, x=18..19)
    for px0, col_post in ((4, fw[4]), (18, cd[3])):
        c.vline(px0, 19, 27, col_post)
        c.px(px0, 20, sl[2])
        c.px(px0, 23, sl[2])
        c.px(px0, 26, sl[2])
    c.hline(3, 20, 29, dw[0])

    # --- Top-Right Stacked Smaller Empty Crate (x=11..27, y=2..17) ---
    # 3/4 Open Top Rim + Hollow Interior (x=11..27, y=2..8)
    c.rect(11, 2, 27, 8, fill=cd[5], outline=dw[1])
    c.hline(12, 26, 3, cd[6])
    c.rect(13, 4, 25, 7, fill=wd[1])
    c.hline(13, 25, 5, dw[1])   # interior back slat gap
    c.vline(24, 4, 7, cd[3])    # lit inner right wall
    c.vline(25, 4, 7, cd[4])
    c.px(15, 7, yl[4])          # wisp of straw inside top crate
    c.px(16, 7, yl[3])
    c.hline(12, 26, 8, cd[6])   # front top rim

    # Left 3/4 Side Plane (x=11..13, y=5..16) + Front Slatted Face (x=13..27, y=9..17)
    c.rect(11, 8, 13, 16, fill=cd[5], outline=dw[1])
    c.vline(12, 6, 15, cd[6])
    c.rect(13, 9, 27, 17, fill=cd[4], outline=dw[1])
    c.hline(14, 26, 9, cd[5])
    c.hline(14, 26, 13, dw[1])  # horizontal slat gap
    c.hline(14, 26, 14, cd[5])
    # Cut-out handhold slot on front face
    c.rect(18, 10, 22, 11, fill=dw[1])
    c.hline(18, 22, 12, cd[5])
    # Cast shadow onto lower crate
    c.hline(12, 19, 18, wd[2])

    # --- Two Rolled Burlap Sacks Tied with Twine in Front-Right (x=16..30, y=17..29) ---
    def draw_rolled_sack(x0: int, y0: int, x1: int, y1: int) -> None:
        c.rect(x0, y0, x1, y1, fill=st[3], outline=dw[1])
        c.hline(x0 + 1, x1 - 2, y0 + 1, st[5])
        c.hline(x0 + 1, x1 - 2, y0 + 2, st[4])
        c.hline(x0 + 1, x1 - 2, y1 - 1, st[2])
        # Burlap weave texture
        for bx in range(x0 + 2, x1 - 3, 2):
            c.px(bx, y0 + 2, yl[3])
            c.px(bx + 1, y0 + 3, st[2])
        # Two crimson/hemp twine ties
        for tx in (x0 + 3, x1 - 5):
            c.vline(tx, y0 + 1, y1 - 1, mp[3])
            c.px(tx, y0 + 1, mp[4])
        # 3/4 Spiral rolled end face on right (x1-2..x1)
        c.rect(x1 - 3, y0 + 1, x1 - 1, y1 - 1, fill=st[4])
        c.px(x1 - 2, y0 + 2, st[1])
        c.px(x1 - 2, y0 + 3, st[5])
        c.px(x1 - 1, y0 + 2, st[3])

    draw_rolled_sack(16, 17, 28, 23)
    draw_rolled_sack(18, 22, 30, 29)
    c.hline(18, 30, 30, dw[0])
    return c


# ---------------------------------------------------------------------------
# Batch Orchestration & 5x2 preview_4x.png Contact Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, callable]] = [
    ("fm-w03-cel-rack.png", 48, 48, gen_cel_rack),
    ("fm-w03-cel-crock.png", 48, 32, gen_cel_crock),
    ("fm-w03-cel-ham.png", 48, 32, gen_cel_ham),
    ("fm-w03-cel-potato.png", 48, 32, gen_cel_potato),
    ("fm-w03-cel-shelf.png", 48, 48, gen_cel_shelf),
    ("fm-w03-cel-cask.png", 48, 32, gen_cel_cask),
    ("fm-w03-cel-scale.png", 32, 32, gen_cel_scale),
    ("fm-w03-cel-dolly.png", 32, 32, gen_cel_dolly),
    ("fm-w03-cel-lamp.png", 16, 32, gen_cel_lamp),
    ("fm-w03-cel-crate.png", 32, 32, gen_cel_crate),
]


def build_preview_4x(paths: list[Path], out_path: Path) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 244, 248
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(paths):
        col, row = idx % cols, idx // cols
        x0, y0 = col * cell_w, row * cell_h
        # Stage box with subtle checkerboard
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 26, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(38, 43, 54, 255), outline=(68, 76, 94, 255))
        for cy in range(sy0 + 2, sy1 - 1, 16):
            for cx in range(sx0 + 2, sx1 - 1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 2), min(cy + 15, sy1 - 2)],
                        fill=(44, 50, 63, 255),
                    )

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 7), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(232, 237, 245, 255))

        # 4x NEAREST main preview centered in cell
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset badge in top-right corner of stage
        ix1, iy0 = sx1 - 4, sy0 + 4
        ix0, iy1 = ix1 - w - 6, iy0 + h + 6
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(24, 28, 36, 235), outline=(88, 98, 120, 255))
        sheet.alpha_composite(im, (ix0 + 3, iy0 + 3))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fname, exp_w, exp_h, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (exp_w, exp_h), f"{fname} size mismatch"
        out = PIECES_DIR / fname
        canvas.save(out)
        written.append(out)
        print(f"Wrote {out.relative_to(REPO_ROOT)} ({canvas.w}x{canvas.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(written, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
