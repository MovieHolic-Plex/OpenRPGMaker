#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Sengoku/Edo batch se01_b06.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b06
Title: 성곽 석벽·망루 방어물·성문 경비 초소 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic Japanese castle RPG top-down (distinct top plane + front face, top-left directional light)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_kawara_roof(
    c: Canvas,
    x_left: int,
    x_right: int,
    y_ridge: int,
    y_eave: int,
    *,
    flare_max: int = 2,
    gold_crests: bool = False,
) -> None:
    """Render a 3/4 top-down ibushi-kawara smoked grey Japanese tiled roof."""
    kaw = R["kawara"]
    ibu = R["ibushi"]
    org = R["orange"]
    kur = R["kuro"]

    rx0 = x_left + flare_max
    rx1 = x_right - flare_max

    # Sloping 3/4 front tile courses
    span = max(1, y_eave - (y_ridge + 2))
    for y in range(y_ridge + 2, y_eave):
        t = (y - (y_ridge + 2)) / span
        fl = int(round(t * flare_max))
        xl = rx0 - fl
        xr = rx1 + fl
        c.hline(xl - 1, xr + 1, y, kaw[0])
        mid_x = (xl + xr) // 2
        for x in range(xl, xr + 1):
            rib = (x - xl) % 3 == 1
            left_lit = x <= mid_x
            if rib:
                if t < 0.45:
                    col = kaw[6] if left_lit else kaw[5]
                else:
                    col = ibu[5] if left_lit else kaw[4]
            else:
                if (y - y_ridge) % 3 == 0:
                    col = kaw[1] if not left_lit else kaw[2]
                else:
                    col = (kaw[4] if left_lit else kaw[3]) if t < 0.5 else (kaw[3] if left_lit else kaw[2])
            c.px(x, y, col)
        c.px(xl, y, ibu[6])
        c.px(xr, y, kaw[3])

    # Main horizontal ceramic ridge (munegawara)
    c.rect(rx0 - 1, y_ridge, rx1 + 1, y_ridge + 2, kaw[0])
    c.hline(rx0, rx1, y_ridge, ibu[7])
    c.hline(rx0, rx1, y_ridge + 1, kaw[5])
    c.hline(rx0, rx1, y_ridge + 2, kaw[2])
    for sx in range(rx0 + 2, rx1 - 1, 4):
        c.px(sx, y_ridge, kaw[7])
        c.px(sx, y_ridge + 1, ibu[6])

    # Oni-gawara ridge end finials at left & right ends
    for fx, is_left in ((rx0 - 1, True), (rx1 + 1, False)):
        c.rect(fx - 1, y_ridge - 1, fx + 1, y_ridge + 2, kaw[0])
        c.px(fx, y_ridge - 1, ibu[7] if is_left else ibu[5])
        c.px(fx, y_ridge, kaw[5] if is_left else kaw[4])
        if gold_crests:
            c.px(fx, y_ridge + 1, org[4] if is_left else org[3])
        else:
            c.px(fx, y_ridge + 1, ibu[6] if is_left else kaw[3])

    # Scalloped front drip-eave end-tiles (nokimaru-gawara)
    c.hline(x_left - 1, x_right + 1, y_eave, kaw[0])
    c.hline(x_left, x_right, y_eave + 1, kur[0])
    mid_e = (x_left + x_right) // 2
    for x in range(x_left, x_right + 1):
        if (x - x_left) % 3 == 1:
            is_gold = gold_crests and (x - x_left) % 9 == 4
            c.px(x, y_eave, org[4] if is_gold else (ibu[6] if x <= mid_e else kaw[5]))
            c.px(x, y_eave - 1, kaw[7] if x <= mid_e else ibu[5])
        else:
            c.px(x, y_eave, kaw[2])
    # Upturned eave corner tips
    c.px(x_left - 1, y_eave - 1, kaw[0])
    c.px(x_left, y_eave - 1, ibu[7])
    c.px(x_right + 1, y_eave - 1, kaw[0])
    c.px(x_right, y_eave - 1, kaw[5])


# ---------------------------------------------------------------------------
# 1. se-w01-fort-gate — 64x48px (4x3, Class A)
# 쇠징 박힌 육중한 성문 목재 문짝 구간 — Heavy iron-studded dark cedar castle
# gate leaf framed by thick timber lintel beams.
# ---------------------------------------------------------------------------
def make_fort_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    wht = R["white"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    org = R["orange"]
    mos = R["moss"]

    # Ground contact shadow across gate threshold & flanking ishigaki plinths
    c.rect(2, 44, 61, 46, kur[0])
    c.hline(4, 59, 47, kur[1])

    # --- Granite Threshold Sill (shikii) across gate base (x=12..51, y=42..45) ---
    c.rect(12, 42, 51, 45, stn[0])
    c.hline(13, 50, 42, stn[5])  # 3/4 top sill step
    c.hline(13, 50, 43, flg[3])
    c.hline(13, 50, 44, stn[2])
    # Center iron pivot/drop-bolt socket in stone sill
    c.rect(30, 42, 33, 44, stl[1])
    c.px(31, 42, stl[5])

    # --- Heavy Double Iron-Studded Dark Cedar Gate Leaves (x=13..50, y=15..42) ---
    c.rect(13, 15, 50, 42, dwd[0])
    for leaf_idx, (lx0, lx1) in enumerate(((14, 31), (32, 49))):
        for y in range(16, 42):
            under_lintel = y <= 17
            for x in range(lx0, lx1 + 1):
                plank_seam = (x - lx0) % 4 == 0 and x != lx0
                if plank_seam:
                    col = dwd[1]
                elif under_lintel:
                    col = dwd[2]
                else:
                    # Subtle top-left directional warmth across aged cedar planks
                    left_bias = (x < 24) if leaf_idx == 0 else (x < 40)
                    col = wd[3] if (left_bias and (x - lx0) % 4 == 1) else (wd[2] if left_bias else dwd[3])
                c.px(x, y, col)
        # Inner meeting stile iron edge strip along center seam (x=31, x=32)
        stile_x = 31 if leaf_idx == 0 else 32
        c.vline(stile_x, 16, 41, stl[1] if leaf_idx == 1 else stl[2])

    # Three heavy horizontal black-iron strap bands (kanagu) across both leaves
    strap_ys = (19, 28, 37)
    for sy in strap_ys:
        c.rect(14, sy, 49, sy + 2, kur[0])
        c.hline(14, 30, sy, stl[3])
        c.hline(33, 49, sy, stl[3])
        c.hline(14, 30, sy + 1, kur[2])
        c.hline(33, 49, sy + 1, kur[2])
        # Heavy dome-headed iron rivets (chibori) studded along each strap
        for rx in (16, 20, 24, 28, 35, 39, 43, 47):
            c.px(rx, sy, stl[6])
            c.px(rx + 1, sy, stl[4])
            c.px(rx, sy + 1, stl[3])
            c.px(rx + 1, sy + 1, kur[0])

    # Extra intermediate chibori iron boss studs on wooden planks between straps
    for py in (23, 33):
        for rx in (16, 20, 24, 39, 43, 47):
            c.px(rx, py, stl[5])
            c.px(rx + 1, py + 1, dwd[0])

    # Twin Embossed Bronze/Iron Escutcheon Plates & Ring Knockers (hachi-kan)
    for kx in (27, 35):
        c.rect(kx - 1, 23, kx + 2, 26, kur[0])
        c.rect(kx, 23, kx + 1, 24, org[4])
        c.px(kx, 23, org[5])
        # Hanging iron ring
        c.frame(kx - 1, 25, kx + 2, 27, stl[4])
        c.px(kx - 1, 25, stl[6])
        c.px(kx + 2, 27, kur[0])

    # --- Massive Flanking Timber Gate Jamb Pillars + Battered Ishigaki Plinths ---
    for is_left, (px0, px1) in ((True, (5, 13)), (False, (50, 58))):
        # Upper heavy square keyaki pillar shaft (y=12..33)
        c.rect(px0, 12, px1, 33, dwd[0])
        for y in range(13, 33):
            c.px(px0 + 1, y, cha[5] if is_left else cha[4])  # 3/4 left lit bevel
            c.px(px0 + 2, y, wd[4] if is_left else wd[3])
            for xx in range(px0 + 3, px1 - 1):
                c.px(xx, y, wd[3] if is_left else wd[2])
            c.px(px1 - 1, y, dwd[2])
        # Black-iron corner wrap brackets (kanagu) on main posts
        for by in (15, 27):
            c.rect(px0, by, px1, by + 2, kur[0])
            c.hline(px0 + 1, px1 - 1, by, stl[4] if is_left else stl[3])
            c.hline(px0 + 1, px1 - 1, by + 1, kur[2])
            c.px(px0 + 2, by, stl[6])
            c.px(px1 - 2, by, stl[5])

        # Battered Ishigaki Granite Stone Plinth Base (y=33..45, wider at bottom)
        bx0 = px0 - 3 if is_left else px0 - 1
        bx1 = px1 + 1 if is_left else px1 + 3
        c.rect(bx0 + 1, 33, bx1 - 1, 35, stn[0])
        c.hline(bx0 + 2, bx1 - 2, 33, wht[4] if is_left else stn[5])  # 3/4 stone cap ledge
        c.hline(bx0 + 2, bx1 - 2, 34, stn[4])
        # Sloping polygonal ishigaki stone blocks (y=35..45)
        for y in range(35, 45):
            spread = (y - 35) // 4
            sx0 = max(1, bx0 + 1 - (spread if is_left else 0))
            sx1 = min(62, bx1 - 1 + (spread if not is_left else 0))
            c.hline(sx0, sx1, y, stn[0])
            for x in range(sx0 + 1, sx1):
                # Dressed stone block joints
                if y == 39 or (y < 39 and x == (sx0 + sx1) // 2) or (y > 39 and x in (sx0 + 4, sx1 - 4)):
                    col = stn[1]
                elif y in (36, 40):
                    col = stn[5] if x < (sx0 + sx1) // 2 else stn[4]
                else:
                    col = flg[3] if x <= (sx0 + sx1) // 2 else flg[2]
                c.px(x, y, col)
        # Subtle moss tuft at outer stone corner
        mx = 3 if is_left else 59
        c.px(mx, 43, mos[3])
        c.px(mx + 1, 44, mos[2])

    # --- Thick Overhanging Timber Lintel Beam (kabuki, x=3..60, y=10..15) ---
    c.rect(3, 10, 60, 15, dwd[0])
    c.hline(4, 59, 11, ced[4])  # 3/4 top edge catching light beneath roof eave
    c.hline(4, 59, 12, wd[4])
    c.hline(4, 59, 13, wd[3])
    c.hline(4, 59, 14, dwd[2])
    # Iron beam-end collars & central bronze gate-crest (mon) plate
    for ex0, ex1 in ((4, 8), (55, 59)):
        c.rect(ex0, 11, ex1, 14, kur[1])
        c.hline(ex0, ex1, 11, stl[4])
        c.px(ex0 + 1, 12, stl[6])
    c.rect(29, 11, 34, 14, kur[0])
    c.rect(30, 11, 33, 13, org[4])
    c.px(30, 11, org[5])
    c.px(32, 12, org[5])

    # --- Overhanging 3/4 Ibushi-Kawara Tiled Gatehouse Eave Roof (x=2..61, y=2..10) ---
    draw_kawara_roof(c, 2, 61, 2, 10, flare_max=2, gold_crests=True)

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-fort-wall — 64x32px (4x2, Class A)
# 총안(사마) 뚫린 백회 성곽 기와 담장 — White-plastered castle parapet wall
# pierced with triangular firing ports under grey tiles.
# ---------------------------------------------------------------------------
def make_fort_wall() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    dwd = R["darkwood"]
    wd = R["wood"]
    mos = R["moss"]

    # Ground contact shadow
    c.rect(1, 28, 62, 30, kur[0])
    c.hline(3, 60, 31, kur[1])

    # --- Lower Battered Ishigaki Granite Base Course (x=1..62, y=21..28) ---
    c.rect(2, 21, 61, 28, stn[0])
    # 3/4 narrow beveled stone coping ledge where white plaster meets ishigaki (y=21)
    c.hline(3, 60, 21, wht[4])
    # Two courses of interlocking dressed castle granite blocks (y=22..27)
    joints_top = {10, 20, 31, 42, 53}
    joints_bot = {6, 15, 26, 37, 48, 57}
    for y in range(22, 28):
        spread = 1 if y >= 25 else 0
        xl = 2 - spread
        xr = 61 + spread
        c.px(xl, y, stn[0])
        c.px(xr, y, stn[0])
        for x in range(xl + 1, xr):
            if y == 25:
                col = stn[1]
            elif (y < 25 and x in joints_top) or (y > 25 and x in joints_bot):
                col = stn[0]
            elif y in (22, 26):
                col = stn[5] if x < 34 else stn[4]
            else:
                col = flg[3] if ((x // 9 + y) % 2 == 0) else stn[3]
            c.px(x, y, col)
    # Subtle weathered moss in lower joints
    for mx in (7, 27, 49):
        c.px(mx, 27, mos[2])
        c.px(mx + 1, 27, mos[3])

    # --- Crisp Shikkui White-Plastered Castle Parapet Wall (x=2..61, y=10..20) ---
    c.rect(2, 10, 61, 20, cwh[0])
    for y in range(10, 21):
        for x in range(3, 61):
            if y == 10:
                col = cwh[1]  # deep eave cast shadow
            elif y == 11:
                col = cwh[3]
            elif y == 20:
                col = crm[3]  # subtle base ambient bounce
            else:
                # Top-left bright shikkui lime plaster shading
                if x < 24 and y < 17:
                    col = wht[6]
                elif x < 44:
                    col = wht[5]
                else:
                    col = crm[5]
            c.px(x, y, col)

    # Vertical dark-timber structural tie-pilasters dividing wall into 3 fortified bays
    for px_post in (3, 21, 42, 60):
        c.vline(px_post, 10, 20, dwd[1] if px_post in (3, 60) else cwh[2])
        if px_post in (21, 42):
            c.vline(px_post + 1, 11, 20, wht[4])

    # --- Triangular Matchlock Loopholes (teppo-zama) + Vertical Arrow Slits (ya-zama) ---
    # Three bold triangular firing ports centered at x=12, x=32, x=51 (y=13..18)
    for cx_tri in (12, 32, 51):
        # Outer plaster bevel frame + 3/4 thick sunlit bottom & right inner wall reveal
        # Row-by-row equilateral triangle widening downward from apex y=13 to base y=18
        for dy in range(0, 6):
            yy = 13 + dy
            hw = dy // 2 + (1 if dy >= 1 else 0)
            if dy == 5:
                hw = 3
            c.hline(cx_tri - hw - 1, cx_tri + hw + 1, yy, cwh[1])
            for xx in range(cx_tri - hw, cx_tri + hw + 1):
                c.px(xx, yy, kur[0])
            # 3/4 sunlit inner right plaster thickness reveal inside the port
            c.px(cx_tri + hw, yy, cwh[4] if dy >= 2 else cwh[2])
        # 3/4 sunlit inner bottom sill of triangular firing port
        c.hline(cx_tri - 3, cx_tri + 3, 18, wht[6])
        c.hline(cx_tri - 3, cx_tri + 3, 19, cwh[2])

    # Two narrow rectangular vertical arrow slits (ya-zama) flanking central bay (x=25, x=38)
    for sx in (25, 38):
        c.rect(sx - 1, 13, sx + 1, 18, cwh[1])
        c.vline(sx, 13, 17, kur[0])
        c.px(sx + 1, 14, cwh[4])
        c.px(sx + 1, 15, cwh[4])
        c.px(sx, 18, wht[6])

    # --- Overhanging 3/4 Ibushi-Kawara Grey Tile Coping Roof (x=1..62, y=2..9) ---
    draw_kawara_roof(c, 1, 62, 2, 9, flare_max=2, gold_crests=False)

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-fort-bell — 32x48px (2x3, Class A)
# 성곽 비상 경보 매달린 반쇼(쇠종) 틀 — Tall timber watchtower alarm frame
# suspending a bronze warning bell and mallet.
# ---------------------------------------------------------------------------
def make_fort_bell() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    wht = R["white"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    mid = R["midori"]
    stl = R["steel"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 13.0, 2.3, kur[0])
    c.hline(4, 27, 46, kur[1])

    # --- Twin Carved Granite Foundation Stones (tsuka-ishi, y=39..45) ---
    for sx0, sx1, is_l in ((3, 10, True), (21, 28, False)):
        c.rect(sx0, 39, sx1, 45, stn[0])
        c.hline(sx0 + 1, sx1 - 1, 40, wht[4] if is_l else stn[5])  # 3/4 top face
        c.hline(sx0 + 1, sx1 - 1, 41, stn[4])
        c.rect(sx0 + 1, 42, sx1 - 1, 44, stn[3] if is_l else stn[2])
        c.px(sx0 + 1, 42, stn[5])

    # Lower horizontal timber tie-sill connecting both posts (x=8..23, y=38..41)
    c.rect(8, 38, 23, 41, dwd[0])
    c.hline(9, 22, 38, ced[4])  # 3/4 top sill plane
    c.hline(9, 22, 39, wd[3])
    c.hline(9, 22, 40, dwd[2])

    # Diagonal timber knee braces at base & upper frame
    c.line(8, 37, 12, 40, dwd[0])
    c.line(8, 36, 12, 39, wd[4])
    c.line(23, 37, 19, 40, dwd[0])
    c.line(23, 36, 19, 39, wd[3])
    # Upper braces under bell crossbeam
    c.line(9, 17, 12, 14, dwd[0])
    c.line(9, 16, 11, 14, wd[4])
    c.line(22, 17, 19, 14, dwd[0])
    c.line(22, 16, 20, 14, wd[3])

    # --- Twin Upright Watchtower Timber Posts (x=5..8 and x=23..26, y=10..40) ---
    for px0, is_l in ((5, True), (23, False)):
        c.rect(px0, 10, px0 + 3, 40, dwd[0])
        for y in range(11, 40):
            c.px(px0 + 1, y, ced[4] if is_l else wd[4])
            c.px(px0 + 2, y, wd[3] if is_l else dwd[3])
        # Iron reinforcement bands
        for by in (15, 27, 37):
            c.hline(px0 + 1, px0 + 2, by, stl[4] if is_l else stl[3])

    # Heavy Upper Bell-Suspension Crossbeam (x=6..25, y=11..14)
    c.rect(6, 11, 25, 14, dwd[0])
    c.hline(7, 24, 11, wd[4])
    c.hline(7, 24, 12, wd[3])
    c.hline(7, 24, 13, dwd[2])

    # Iron U-shackle & Dragon-Head Loop (ryuzu) at x=14..17, y=13..17
    c.rect(14, 13, 17, 17, kur[0])
    c.vline(15, 13, 15, stl[5])
    c.vline(16, 13, 15, stl[2])
    c.rect(14, 15, 17, 17, cha[4])
    c.px(14, 15, org[4])
    c.px(15, 16, cha[6])

    # --- Cast Patinated-Bronze Hansho Warning Bell (x=9..21, y=18..33) ---
    # Domed bronze shoulder (y=18..20)
    c.rect(11, 18, 19, 20, dwd[0])
    c.hline(12, 18, 18, org[5])  # sunlit 3/4 bronze crown
    c.hline(11, 19, 19, cha[5])
    c.px(12, 19, org[4])

    # Cylindrical slightly flared bronze body (y=20..30) with kesa-dasuki cast ribs
    for y in range(20, 31):
        flare = 1 if y >= 28 else 0
        xl = 10 - flare
        xr = 20 + flare
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        is_band = y in (22, 27)
        for x in range(xl + 1, xr):
            if x == xl + 1:
                col = cha[6] if not is_band else org[5]
            elif x <= 13:
                col = org[4] if is_band else cha[5]
            elif x <= 15:
                col = cha[5] if is_band else cha[4]
            elif x == 16 and y in (23, 25):
                col = mid[4]  # subtle aged bronze verdigris accent
            elif x <= 18:
                col = cha[3]
            else:
                col = cha[2]
            c.px(x, y, col)

    # Raised circular striking boss medallion (tsuki-za) at x=16..17, y=26..27
    c.rect(16, 26, 17, 27, org[4])
    c.px(16, 26, yel[5])

    # Flared bottom bell mouth rim (kuchibiru, x=9..21, y=31..33) showing dark hollow interior hint
    c.rect(9, 31, 21, 33, dwd[0])
    c.hline(10, 20, 31, org[4])
    c.px(10, 31, yel[5])
    c.hline(10, 20, 32, cha[3])
    c.hline(11, 19, 33, kur[0])  # dark underside shadow of bell mouth

    # --- Tethered Wooden Striker Mallet (shumoku) Hanging by Right Post (x=20..25, y=15..30) ---
    # Braided hemp suspension cord from upper right crossbeam
    c.line(21, 14, 22, 24, yel[3])
    c.px(21, 17, yel[4])
    c.px(22, 21, yel[4])
    # Horizontal hardwood striker head angled toward the bell's tsuki-za (x=19..23, y=24..27)
    c.rect(19, 25, 23, 27, dwd[0])
    c.hline(20, 22, 25, ced[5])
    c.hline(20, 22, 26, cha[5])
    c.px(19, 26, yel[4])  # padded striking tip
    # Grip tail cord tied loosely to right post
    c.line(22, 27, 24, 29, yel[2])

    # --- Compact Overhanging 3/4 Ibushi-Kawara Belfry Shelter Roof (x=2..29, y=2..10) ---
    draw_kawara_roof(c, 3, 28, 2, 10, flare_max=2, gold_crests=False)

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-fort-bar — 64x32px (4x2, Class A)
# 관문 검문용 붉은 봉·목재 세키쇼 차단기 — Edo road checkpoint timber barrier
# bar flanked by guard pike rack and lantern.
# ---------------------------------------------------------------------------
def make_fort_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    kur = R["kuro"]
    stn = R["stone"]
    wht = R["white"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    stl = R["steel"]
    ink = R["ink"]

    # Ground contact shadows under barrier stanchions & flanking pike/lantern stand
    c.ellipse(10.0, 28.5, 7.5, 2.0, kur[0])
    c.ellipse(42.0, 28.5, 7.5, 2.0, kur[0])
    c.ellipse(55.5, 28.5, 6.5, 2.2, kur[0])
    c.hline(8, 45, 28, kur[1])

    # --- Secondary Lower Picket Rail & Sharpened Checkpoint Stakes (x=9..43, y=18..26) ---
    c.rect(9, 21, 43, 23, dwd[0])
    c.hline(10, 42, 21, ced[4])
    c.hline(10, 42, 22, wd[3])
    for sx in range(14, 40, 4):
        c.rect(sx, 18, sx + 1, 26, dwd[0])
        c.vline(sx, 19, 25, wd[4])
        c.px(sx, 18, stl[5])  # iron-shod spike tip

    # --- Left & Right A-Frame Timber Barrier Stanchions on Granite Pads (x=5..14, x=38..47) ---
    for sx0, is_l in ((5, True), (38, False)):
        # Granite base blocks (y=25..29)
        c.rect(sx0, 25, sx0 + 9, 29, stn[0])
        c.hline(sx0 + 1, sx0 + 8, 26, wht[4] if is_l else stn[5])
        c.rect(sx0 + 1, 27, sx0 + 8, 28, stn[3])
        # A-frame crossed heavy dark-timber legs (y=11..26)
        c.line(sx0 + 2, 26, sx0 + 4, 12, dwd[0])
        c.line(sx0 + 3, 26, sx0 + 5, 12, wd[4])
        c.line(sx0 + 7, 26, sx0 + 5, 12, dwd[0])
        c.line(sx0 + 6, 26, sx0 + 4, 12, wd[3])
        # Central upright saddle post & iron U-cradle (x=sx0+3..sx0+6, y=10..26)
        c.rect(sx0 + 3, 10, sx0 + 6, 26, dwd[0])
        c.vline(sx0 + 4, 11, 25, ced[4])
        c.vline(sx0 + 5, 11, 25, wd[3])
        c.rect(sx0 + 3, 12, sx0 + 6, 18, kur[0])
        c.px(sx0 + 3, 12, stl[5])
        c.px(sx0 + 6, 12, stl[4])

    # --- Iconic Red-and-Black Banded Sekisho Checkpoint Barrier Pole (x=2..49, y=13..17) ---
    c.rect(2, 13, 49, 17, dwd[0])
    for x in range(3, 49):
        # Alternating bold vermilion-lacquer & black-iron checkpoint warning bands
        band = ((x - 3) // 6) % 2
        if x in (3, 4, 47, 48):
            # Brass-capped pole ends
            c.px(x, 14, yel[5])
            c.px(x, 15, org[4])
            c.px(x, 16, org[2])
        elif band == 0:
            c.px(x, 14, aka[6])  # sunlit 3/4 top cylinder highlight
            c.px(x, 15, red[3])  # vibrant vermilion front
            c.px(x, 16, red[1])  # shaded underside
        else:
            c.px(x, 14, kur[5])
            c.px(x, 15, kur[2])
            c.px(x, 16, kur[0])
    # Iron locking pins over stanchion cradles
    for px_pin in (9, 10, 42, 43):
        c.px(px_pin, 12, stl[6])
        c.px(px_pin, 17, stl[3])

    # --- Flanking Checkpoint Guard Pike Rack & Glowing Chochin Lantern (x=50..62, y=2..29) ---
    # Timber guard-stand base block (x=50..61, y=24..29)
    c.rect(50, 24, 61, 29, dwd[0])
    c.hline(51, 60, 25, ced[4])  # 3/4 top plank
    c.rect(51, 26, 60, 28, wd[3])
    c.hline(51, 60, 28, dwd[2])

    # Upright lantern & pike post (x=54..56, y=8..25) + horizontal lantern arm (x=55..61, y=9..10)
    c.rect(54, 8, 56, 25, dwd[0])
    c.vline(55, 9, 24, wd[4])
    c.rect(55, 9, 61, 11, dwd[0])
    c.hline(56, 60, 10, ced[4])

    # Two Tall Ashigaru Guard Pikes (yari) racked upright at x=51 and x=53 (y=2..26)
    for px_sp, tip_y in ((51, 2), (53, 3)):
        # Forged steel yari spearhead
        c.vline(px_sp, tip_y, tip_y + 3, stl[6])
        c.vline(px_sp + 1, tip_y + 1, tip_y + 3, kur[1])
        c.px(px_sp, tip_y, wht[6])
        # Vermilion lacquer neck collar & brass ferrule
        c.px(px_sp, tip_y + 4, org[5])
        c.vline(px_sp, tip_y + 5, tip_y + 6, red[3])
        # Dark oak pike shaft down into rack
        c.vline(px_sp, tip_y + 7, 25, wd[4] if px_sp == 51 else ced[3])

    # Glowing Paper Sekisho Checkpoint Lantern hanging at x=57..62, y=11..21
    c.px(59, 11, stl[4])
    c.hline(58, 61, 12, kur[1])  # top black lacquer rim
    c.rect(57, 13, 62, 19, dwd[0])
    for ly in range(13, 20):
        for lx in range(58, 62):
            core = lx in (59, 60) and ly in (15, 16, 17)
            c.px(lx, ly, yel[5] if core else (crm[6] if ly in (13, 19) else org[5]))
    # Crisp sumi-ink checkpoint seal mark on glowing paper face
    c.px(59, 15, ink[0])
    c.px(60, 16, ink[0])
    c.px(59, 17, ink[1])
    c.hline(58, 61, 20, kur[1])  # bottom black lacquer rim

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-fort-rock — 48x32px (3x2, Class A)
# 적 투하용 성곽 방어 둥근 돌덩이·통나무 더미 — Neat defense stockpile of
# heavy rounded boulders and bound timber logs on a pallet.
# ---------------------------------------------------------------------------
def make_fort_rock() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    con = R["concrete"]
    flg = R["flagstone"]
    wht = R["white"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]

    # Ground contact shadow under defense pallet
    c.rect(2, 28, 45, 30, kur[0])
    c.hline(4, 43, 31, kur[1])

    # --- Heavy 3/4 Slatted Timber Duckboard Pallet & Chock Wedges (x=2..45, y=20..28) ---
    c.rect(2, 20, 45, 28, dwd[0])
    # 3/4 visible top pallet deck planks (y=21..24)
    for y in range(21, 25):
        col = ced[4] if y in (21, 23) else wd[3]
        c.hline(3, 44, y, col)
    for gx in range(8, 42, 7):
        c.vline(gx, 21, 24, dwd[1])
    # Front horizontal pallet apron & 3 thick skid runners (y=25..28)
    c.hline(3, 44, 25, wd[4])
    c.hline(3, 44, 26, dwd[2])
    c.rect(3, 27, 44, 28, kur[0])
    for rx0 in (5, 22, 39):
        c.rect(rx0, 26, rx0 + 3, 28, dwd[0])
        c.hline(rx0 + 1, rx0 + 2, 26, ced[4])
        c.hline(rx0 + 1, rx0 + 2, 27, wd[2])

    # Front left & right triangular wooden chock wedges stopping boulders/logs from rolling
    for wx0 in (4, 41):
        c.rect(wx0, 22, wx0 + 2, 25, dwd[0])
        c.px(wx0 + 1, 23, cha[6])
        c.px(wx0 + 1, 24, cha[4])

    # --- Left Stockpile: Pyramid of Heavy Rounded Granite Drop-Boulders (x=4..24, y=7..24) ---
    def draw_boulder(cx_b: float, cy_b: float, rx_b: float, ry_b: float) -> None:
        c.ellipse(cx_b, cy_b, rx_b + 0.9, ry_b + 0.9, stn[0])
        x0 = max(0, int(cx_b - rx_b - 1))
        x1 = min(c.w - 1, int(cx_b + rx_b + 1))
        y0 = max(0, int(cy_b - ry_b - 1))
        y1 = min(c.h - 1, int(cy_b + ry_b + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx_b) / rx_b
                ny = (y - cy_b) / ry_b
                if nx * nx + ny * ny <= 1.0:
                    # Top-left spherical illumination
                    lit = -0.65 * nx - 0.75 * ny
                    if lit > 0.52:
                        col = wht[5]
                    elif lit > 0.22:
                        col = stn[5]
                    elif lit > -0.15:
                        col = con[3]
                    elif lit > -0.48:
                        col = flg[2]
                    else:
                        col = stn[1]
                    c.px(x, y, col)

    # Back/bottom tier boulders first, then overlapping front & crown boulders
    draw_boulder(9.0, 18.0, 4.3, 3.8)
    draw_boulder(16.0, 17.5, 4.5, 4.0)
    draw_boulder(21.5, 18.5, 3.8, 3.5)
    draw_boulder(12.0, 13.0, 4.2, 3.7)
    draw_boulder(18.5, 13.5, 4.0, 3.6)
    draw_boulder(7.5, 20.5, 3.6, 3.1)
    draw_boulder(14.5, 20.5, 4.2, 3.4)
    draw_boulder(15.0, 9.5, 3.8, 3.3)  # apex boulder

    # --- Right Stockpile: Bound 3/4 Pyramid of Debarked Cedar Drop-Logs (x=24..44, y=9..24) ---
    # Each log extends from back-left (x_back, y_back) slightly forward-right to circular cut face (cx_end, cy_end)
    def draw_log(x_back: int, x_front: int, cy_f: int, rad: int) -> None:
        # 3/4 cylindrical bark/timber trunk running horizontally with slight 3/4 top depth
        c.rect(x_back, cy_f - rad - 1, x_front, cy_f + rad + 1, dwd[0])
        for dy in range(-rad, rad + 1):
            yy = cy_f + dy
            if dy == -rad:
                col = ced[5]  # sunlit top of log cylinder
            elif dy < 0:
                col = cha[5]
            elif dy == 0:
                col = wd[4]
            elif dy < rad:
                col = wd[3]
            else:
                col = dwd[2]
            c.hline(x_back + 1, x_front - 1, yy, col)
            # Subtle wood grain streaks along trunk
            if dy in (-1, 0):
                for gx in range(x_back + 3, x_front - 2, 5):
                    c.px(gx, yy, ced[3] if dy == -1 else dwd[3])

        # Circular cut timber end-grain face on the right end (cx=x_front, cy=cy_f)
        c.ellipse(float(x_front), float(cy_f), rad + 0.8, rad + 0.8, dwd[0])
        c.ellipse(float(x_front), float(cy_f), rad - 0.1, rad - 0.1, cha[6])
        if rad >= 2:
            c.ellipse(float(x_front), float(cy_f), 1.1, 1.1, cha[4])
        c.px(x_front - 1, cy_f - 1, cha[7])  # bright top-left heartwood highlight
        c.px(x_front, cy_f, wd[3])  # pith core

    # Bottom row of 3 logs (y=20)
    draw_log(24, 34, 20, 2)
    draw_log(26, 38, 20, 2)
    draw_log(28, 42, 20, 2)
    # Middle row of 2 logs (y=16)
    draw_log(25, 36, 16, 2)
    draw_log(27, 40, 16, 2)
    # Top apex log (y=12)
    draw_log(26, 38, 12, 2)

    # Thick braided hemp/straw binding ropes cinching the log stack + iron quick-release pin
    for rx_rope in (29, 34):
        for ry in range(10, 23):
            if c.buf[ry, rx_rope, 3] == 255:
                c.px(rx_rope, ry, yel[4] if ry < 16 else yel[3])
                c.px(rx_rope + 1, ry, yel[2])
    # Iron quick-release toggle pin on front binding rope (x=34..36, y=15..17)
    c.rect(34, 15, 36, 16, stl[5])
    c.px(34, 15, wht[6])

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-fort-sign — 48x48px (3x3, Class A)
# 성문 앞 목재 고사쓰(법령 공고판)·기와 지붕 — Tile-roofed timber Edo decree
# noticeboard hung with brush-written wooden edicts.
# ---------------------------------------------------------------------------
def make_fort_sign() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    wht = R["white"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    yel = R["yellow"]
    ink = R["ink"]
    red = R["red"]
    stl = R["steel"]

    # Ground contact shadow
    c.rect(3, 43, 44, 45, kur[0])
    c.hline(5, 42, 46, kur[1])

    # --- Raised Stone-Curbed Platform & Protective Low Komayose Fence Base (x=4..43, y=35..44) ---
    c.rect(4, 36, 43, 44, stn[0])
    # 3/4 stone platform top surface (y=37..39)
    c.rect(5, 37, 42, 39, flg[3])
    c.hline(5, 41, 37, stn[5])
    # Front stone curb blocks (y=40..43)
    for x in range(5, 43):
        is_joint = x in (14, 24, 33)
        c.px(x, 40, stn[1] if is_joint else stn[4])
        c.px(x, 41, stn[0] if is_joint else flg[2])
        c.px(x, 42, stn[0] if is_joint else stn[2])
        c.px(x, 43, stn[1])

    # --- Main Twin Dark-Cedar Pillars & Recessed Wooden Backboard (x=7..40, y=13..39) ---
    # Dark slatted cedar backboard (x=10..37, y=14..33)
    c.rect(10, 14, 37, 33, dwd[0])
    for y in range(15, 33):
        col = dwd[1] if y <= 16 else (dwd[2] if y % 3 != 0 else dwd[1])
        c.hline(11, 36, y, col)
    # Lower horizontal backboard rail (y=32..34)
    c.rect(10, 32, 37, 34, dwd[0])
    c.hline(11, 36, 32, ced[4])  # 3/4 top ledge of rail
    c.hline(11, 36, 33, wd[3])

    # Left & Right heavy square pillars (x=7..10 and x=37..40, y=13..39)
    for px0, is_l in ((7, True), (37, False)):
        c.rect(px0, 13, px0 + 3, 39, dwd[0])
        for y in range(14, 38):
            c.px(px0 + 1, y, ced[4] if is_l else wd[4])
            c.px(px0 + 2, y, wd[3] if is_l else dwd[3])
        # Granite pillar shoe blocks on platform
        c.rect(px0, 37, px0 + 3, 39, stn[0])
        c.hline(px0 + 1, px0 + 2, 38, wht[4] if is_l else stn[4])
        # Iron bracket bands
        c.hline(px0 + 1, px0 + 2, 16, stl[4])
        c.hline(px0 + 1, px0 + 2, 32, stl[4])

    # --- Three Pentagon-Topped Hinoki Wooden Edict Plaques (kosatsu, 高札) ---
    # Authentic Edo staggered plaque dimensions hung on iron hooks:
    # Left plaque: x=12..18, y=18..30 | Center grand plaque: x=20..27, y=17..31 | Right plaque: x=29..35, y=19..30
    plaques = [
        (12, 18, 18, 30, False),
        (20, 27, 17, 31, True),
        (29, 35, 19, 30, False),
    ]
    for x0, x1, y0, y1, is_center in plaques:
        mid_p = (x0 + x1) // 2
        # Iron hanging pin at apex
        c.px(mid_p, y0 - 1, stl[5])
        # Shogi-piece gabled top bevel + rectangular cypress tablet body
        c.rect(x0, y0 + 1, x1, y1, dwd[0])
        c.hline(x0 + 1, x1 - 1, y0, dwd[0])
        for y in range(y0 + 1, y1):
            for x in range(x0 + 1, x1):
                if y == y0 + 1 and (x == x0 + 1 or x == x1 - 1):
                    col = cha[7]  # gabled corner highlight
                elif x == x0 + 1 or y == y0 + 1:
                    col = cha[7]  # crisp 3/4 top-left cypress bevel
                elif x == x1 - 1:
                    col = cha[5]
                else:
                    col = yel[4] if is_center else cha[6]
                c.px(x, y, col)
        # Bold sumi-ink header character („定“ / decree header) & vertical brush columns
        c.hline(mid_p - 1, mid_p + 1, y0 + 2, ink[0])
        c.px(mid_p, y0 + 3, ink[0])
        cols_x = [x0 + 2, mid_p, x1 - 2] if (x1 - x0) >= 7 else [x0 + 2, x1 - 2]
        for cx_col in cols_x:
            for ty in range(y0 + 5, y1 - 1, 2):
                if not (cx_col == x0 + 2 and ty >= y1 - 3):
                    c.px(cx_col, ty, ink[0] if (ty + cx_col) % 3 != 0 else ink[2])
        # Official vermilion shogunate/magistrate seal stamp at bottom-left of plaque
        c.px(x0 + 2, y1 - 2, red[3])
        if is_center:
            c.px(x0 + 3, y1 - 2, red[4])

    # Low front protective wooden picket guard rail (komayose) across front of platform (x=6..41, y=35..41)
    c.hline(6, 41, 36, dwd[0])
    c.hline(7, 40, 35, ced[4])
    for fx in range(7, 41, 4):
        c.vline(fx, 35, 41, dwd[0])
        if fx + 1 <= 40:
            c.vline(fx + 1, 36, 40, wd[4] if fx < 24 else wd[3])

    # --- Overhanging 3/4 Ibushi-Kawara Grey Tile Roof (x=2..45, y=3..13) ---
    draw_kawara_roof(c, 3, 44, 3, 13, flare_max=2, gold_crests=False)

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-fort-lnt — 32x48px (2x3, Class A)
# 성문 양옆 화강암 받침 높은 목재 등롱 — Tall roofed timber castle-gate
# lantern post glowing warmly behind white paper panels.
# ---------------------------------------------------------------------------
def make_fort_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stn = R["stone"]
    flg = R["flagstone"]
    wht = R["white"]
    crm = R["cream"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]

    # Ground contact shadow
    c.ellipse(15.5, 44.5, 11.5, 2.3, kur[0])
    c.hline(6, 25, 46, kur[1])

    # --- Battered Ishigaki Granite Pedestal Base (x=6..25, y=34..45) ---
    # 3/4 top granite cap slab (x=8..23, y=34..36)
    c.rect(8, 34, 23, 36, stn[0])
    c.hline(9, 22, 35, wht[5])
    c.hline(9, 22, 36, stn[4])
    # Battered stone courses widening from x=8..23 at y=37 to x=6..25 at y=44
    for y in range(37, 45):
        sp = (y - 37) // 3
        xl = 8 - sp
        xr = 23 + sp
        c.hline(xl, xr, y, stn[0])
        for x in range(xl + 1, xr):
            if y == 41 or (y < 41 and x == 16) or (y > 41 and x in (12, 19)):
                col = stn[1]
            elif y in (37, 42):
                col = stn[5] if x < 16 else stn[4]
            else:
                col = flg[3] if x < 16 else flg[2]
            c.px(x, y, col)

    # --- Sturdy Timber Post & A-Frame Diagonal Strut Braces (x=9..22, y=22..35) ---
    # Diagonal side struts anchoring post to granite cap
    c.line(10, 34, 13, 25, dwd[0])
    c.line(11, 34, 13, 27, ced[4])
    c.line(21, 34, 18, 25, dwd[0])
    c.line(20, 34, 18, 27, wd[3])
    # Central square cedar post (x=13..18, y=22..35) with warm downward lantern bounce light
    c.rect(13, 22, 18, 35, dwd[0])
    for y in range(23, 35):
        warm = y <= 26
        c.px(14, y, org[4] if warm else ced[4])
        c.px(15, y, ced[5] if warm else wd[4])
        c.px(16, y, wd[4] if warm else wd[3])
        c.px(17, y, dwd[2])
    # Iron collar bands on post
    c.hline(14, 17, 29, stl[4])
    c.hline(14, 17, 33, stl[3])

    # --- Cantilevered Wooden Lantern Platform & Balustrade Collar (x=7..24, y=20..23) ---
    c.rect(7, 20, 24, 23, dwd[0])
    c.hline(8, 23, 21, org[4])   # warm lit top lip directly under glowing paper chamber
    c.hline(8, 23, 22, wd[3])

    # --- 3/4 Glowing White-Paper & Lattice Timber Lantern Chamber (x=8..23, y=10..20) ---
    c.rect(8, 10, 23, 20, dwd[0])
    # 3/4 Left narrow paper side panel (x=9..11, y=11..19)
    for y in range(11, 20):
        for x in range(9, 12):
            if y == 15:
                col = dwd[2]  # horizontal wooden muntin bar
            elif y in (11, 19):
                col = crm[5]
            else:
                col = yel[5] if y in (14, 16) else crm[6]
            c.px(x, y, col)

    # Corner vertical timber post separating 3/4 left face & front face (x=12)
    c.vline(12, 10, 20, dwd[1])

    # Front wide glowing washi-paper face (x=13..22, y=11..19) with crisp muntin lattice
    for y in range(11, 20):
        for x in range(13, 23):
            if y == 15 or x == 17:
                col = dwd[2]  # cross lattice muntin bars
            else:
                dist = math.hypot((x - 17.5) / 4.5, (y - 15.2) / 4.2)
                if dist < 0.42:
                    col = wht[6]  # bright white-warm candle core through white washi
                elif dist < 0.72:
                    col = yel[5]
                elif dist < 0.95:
                    col = crm[6]
                else:
                    col = org[5]  # warm amber glow around wooden frame edges
            c.px(x, y, col)

    # --- Overhanging 3/4 Ibushi-Kawara Hipped Lantern Roof & Bronze Giboshi Finial ---
    draw_kawara_roof(c, 5, 26, 4, 10, flare_max=2, gold_crests=False)
    # Bronze jewel finial (giboshi) at apex (x=14..17, y=1..4)
    c.rect(14, 1, 17, 4, kur[0])
    c.rect(15, 1, 16, 3, org[4])
    c.px(15, 1, yel[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-fort-tub — 32x32px (2x2, Class A)
# 화재 진압용 물 채운 대형 구리 방화 수조 — Heavy riveted copper courtyard
# fire-prevention water tub filled to the brim.
# ---------------------------------------------------------------------------
def make_fort_tub() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    wht = R["white"]
    dwd = R["darkwood"]
    brk = R["brick"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    tel = R["teal"]
    mid = R["midori"]

    # Ground contact shadow
    c.ellipse(15.5, 27.5, 13.5, 3.0, kur[0])
    c.hline(5, 26, 30, kur[1])

    # --- Twin Carved Granite Cradle Stones under Tub (x=4..27, y=24..28) ---
    for sx0, sx1, is_l in ((5, 11, True), (20, 26, False)):
        c.rect(sx0, 25, sx1, 28, stn[0])
        c.hline(sx0 + 1, sx1 - 1, 26, wht[4] if is_l else stn[4])
        c.hline(sx0 + 1, sx1 - 1, 27, stn[2])

    # --- Heavy Riveted Cast-Copper Barrel Cistern Body (y=9..26) ---
    for y in range(10, 27):
        t = (y - 10) / 16.0
        # Slight barrel taper from rx=12.0 at top rim to rx=10.6 at base
        rx_y = 12.0 - 1.3 * (t ** 1.15)
        # Curved bottom contour in 3/4 orthographic projection
        xl = int(round(15.5 - rx_y))
        xr = int(round(15.5 + rx_y))
        c.px(xl, y, dwd[0])
        c.px(xr, y, dwd[0])
        is_hoop = y in (16, 17, 22, 23)
        for x in range(xl + 1, xr):
            nx = (x - 15.5) / max(rx_y, 1.0)
            # Cylindrical horizontal copper sheen + riveted hoop bands
            if is_hoop:
                if nx < -0.55:
                    col = org[4]
                elif nx < -0.15:
                    col = aka[6] if y in (16, 22) else org[5]
                elif nx < 0.35:
                    col = brk[4] if y in (16, 22) else cha[4]
                else:
                    col = brk[2]
            else:
                if nx < -0.62:
                    col = aka[5]
                elif nx < -0.22:
                    col = aka[6]  # bright hammered copper highlight on front-left
                elif nx < 0.20:
                    col = brk[4]
                elif nx < 0.58:
                    col = brk[3]
                else:
                    col = brk[1]
            # Subtle aged verdigris patina flecks near bottom copper seams
            if y in (24, 25) and x in (10, 20, 21):
                col = mid[4] if x == 10 else mid[3]
            c.px(x, y, col)

    # Curved 3/4 copper base rim lip (y=26..27)
    c.hline(7, 24, 26, brk[1])
    c.hline(9, 22, 27, dwd[0])

    # Gleaming dome-headed copper rivets spaced along upper & lower hoop bands
    for ry in (16, 22):
        for rx in (7, 11, 15, 19, 23):
            if c.buf[ry, rx, 3] == 255:
                c.px(rx, ry, yel[5] if rx <= 15 else aka[6])
                c.px(rx + 1, ry + 1, brk[1])

    # Embossed Bronze Fire-Prevention Crest Medallion (mitsudomoe / 火-seal) at center front (x=14..17, y=18..21)
    c.rect(14, 18, 17, 21, brk[1])
    c.rect(14, 18, 16, 20, org[4])
    c.px(14, 18, yel[5])
    c.px(16, 19, yel[5])
    c.px(15, 20, cha[6])

    # Cast-Bronze Side Carrying Rings on Left & Right Flanks (x=2..4 and x=27..29, y=16..20)
    for lx, is_l in ((2, True), (27, False)):
        c.rect(lx, 16, lx + 2, 20, dwd[0])
        c.px(lx + 1, 17, yel[5] if is_l else org[4])
        c.px(lx + 1, 18, brk[1])
        c.px(lx + 1, 19, org[4] if is_l else cha[4])

    # --- Thick Rolled 3/4 Elliptical Copper Rim & Brimming Cool Water Surface (y=4..15) ---
    c.ellipse(15.5, 9.8, 12.6, 5.4, dwd[0])
    # Rolled hammered copper rim top plane
    for y in range(4, 16):
        for x in range(2, 30):
            dx = (x - 15.5) / 11.8
            dy = (y - 9.8) / 4.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                lit_rim = -0.6 * dx - 0.8 * dy
                if lit_rim > 0.35:
                    col = yel[5]
                elif lit_rim > -0.1:
                    col = aka[6]
                elif lit_rim > -0.5:
                    col = org[4]
                else:
                    col = brk[3]
                c.px(x, y, col)

    # Inner copper wall lip & brimming crystal water ellipse (cx=15.5, cy=9.9, rx=9.8, ry=3.5)
    c.ellipse(15.5, 9.9, 10.1, 3.7, brk[1])
    for y in range(6, 14):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.5
            dy = (y - 10.0) / 3.3
            if dx * dx + dy * dy <= 1.0:
                # Top-back rim casts deep cool teal-blue shadow into water; front-right catches sky glint
                if dy < -0.45:
                    col = gls[2]
                elif dy < -0.05:
                    col = gls[3] if dx > 0 else tel[2]
                elif dy < 0.48:
                    col = gls[4] if dx < 0.3 else tel[3]
                else:
                    col = gls[5]
                c.px(x, y, col)

    # Crisp concentric water surface ripple highlights (filled right to the brim)
    c.hline(10, 16, 9, gls[5])
    c.hline(11, 14, 9, gls[6])
    c.px(12, 9, wht[6])
    c.hline(15, 20, 11, gls[6])
    c.px(17, 11, wht[6])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-fort-rack — 48x48px (3x3, Class A)
# 성문 경비대 사스마타·츠쿠보(포박 도구) 랙 — Checkpoint wooden rack holding
# forked sasumata catchpoles and spiked guard staves.
# ---------------------------------------------------------------------------
def make_fort_rack() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    wht = R["white"]
    dwd = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]

    # Ground contact shadow
    c.rect(4, 43, 43, 45, kur[0])
    c.hline(6, 41, 46, kur[1])

    # --- Sturdy 3/4 Dark-Cedar Bansho Guardhouse Rack Frame (x=5..42, y=20..44) ---
    # Left & Right 3/4 sled shoe-runners (y=39..44)
    for sx0, is_l in ((5, True), (37, False)):
        c.rect(sx0, 39, sx0 + 5, 44, dwd[0])
        c.hline(sx0 + 1, sx0 + 4, 40, ced[4] if is_l else wd[4])  # 3/4 top plane of runner
        c.rect(sx0 + 1, 41, sx0 + 4, 43, wd[3] if is_l else dwd[3])
        c.px(sx0 + 1, 42, stl[5])  # iron corner bolt

    # Slotted 3/4 Lower Butt-Rest Plank Deck (x=8..39, y=38..42)
    c.rect(8, 38, 39, 42, dwd[0])
    c.hline(9, 38, 39, ced[4])  # sunlit 3/4 top plank surface
    c.hline(9, 38, 40, wd[4])
    c.hline(9, 38, 41, dwd[2])

    # Middle stabilizing back tie-rail (x=8..39, y=31..33)
    c.rect(8, 31, 39, 33, dwd[0])
    c.hline(9, 38, 32, dwd[3])

    # Twin Upright End Posts with sculpted cap finials (x=7..10 and x=37..40, y=18..42)
    for px0, is_l in ((7, True), (37, False)):
        c.rect(px0, 18, px0 + 3, 42, dwd[0])
        c.hline(px0 + 1, px0 + 2, 18, org[4] if is_l else org[3])  # brass post cap
        for y in range(19, 42):
            c.px(px0 + 1, y, ced[4] if is_l else wd[4])
            c.px(px0 + 2, y, wd[3] if is_l else dwd[3])
        c.hline(px0 + 1, px0 + 2, 23, stl[4])
        c.hline(px0 + 1, px0 + 2, 38, stl[4])

    # Upper Notched Horizontal Crossbar Rail (x=8..39, y=22..25)
    c.rect(8, 22, 39, 25, dwd[0])
    c.hline(9, 38, 22, ced[5])  # crisp 3/4 top bar surface
    c.hline(9, 38, 23, wd[4])
    c.hline(9, 38, 24, dwd[2])

    # Five Torimono Sandogu Arrest Polearms Standing Proudly in Rack Slots:
    # 1. x=13: Sasumata (U-fork man-catcher)
    # 2. x=18: Tsukubo (Spiked T-head push-pole)
    # 3. x=24: Sasumata (Tall center U-fork with crimson lacquer grip)
    # 4. x=30: Sodegarami (Double-sided barbed sleeve-entangler pole)
    # 5. x=35: Tsukubo (Spiked iron T-head guard staff)
    poles = [
        (13, "sasumata", 4),
        (18, "tsukubo", 5),
        (24, "sasumata", 2),
        (30, "sodegarami", 4),
        (35, "tsukubo", 5),
    ]

    for px_s, kind, y_top in poles:
        # Hardwood pole shaft from head collar down to lower deck socket (y=12..40)
        for y in range(y_top + 8, 41):
            c.px(px_s - 1, y, dwd[0])
            if y_top + 11 <= y <= y_top + 14:
                # Vermilion-lacquered guard grip wrap band
                c.px(px_s, y, red[4])
                c.px(px_s + 1, y, red[2])
            elif y in (39, 40):
                # Forged iron butt-ferrule (ishizuki) resting in lower rack slot
                c.px(px_s, y, stl[5])
                c.px(px_s + 1, y, stl[2])
            else:
                c.px(px_s, y, cha[6] if px_s <= 24 else ced[4])
                c.px(px_s + 1, y, wd[3])
            c.px(px_s + 2, y, dwd[0])

        # Barbed steel neck sleeve (mojiri) below each iron head preventing opponents grabbing the shaft
        ny0 = y_top + 7
        c.rect(px_s - 1, ny0, px_s + 2, ny0 + 3, kur[0])
        c.vline(px_s, ny0, ny0 + 3, stl[5])
        c.vline(px_s + 1, ny0, ny0 + 3, stl[3])
        c.px(px_s - 2, ny0 + 1, stl[5])  # left steel barb
        c.px(px_s + 3, ny0 + 2, stl[4])  # right steel barb
        c.px(px_s, ny0 + 4, org[4])      # brass ferrule ring

        if kind == "sasumata":
            # Iconic wide U-shaped horned steel catch-fork with outward-flared tips
            # Base curve of U-fork (y = y_top+5 .. y_top+6)
            c.rect(px_s - 2, y_top + 5, px_s + 3, y_top + 6, kur[0])
            c.hline(px_s - 1, px_s + 2, y_top + 5, stl[6])
            # Left & right curved prongs rising to y_top
            for dy in range(0, 5):
                yy = y_top + dy
                # Left prong
                lx = px_s - 3 if dy <= 1 else px_s - 2
                c.px(lx - 1 if dy == 0 else lx, yy, stl[6])
                c.px(lx, yy, wht[6] if dy <= 1 else stl[5])
                c.px(lx + 1, yy, kur[1])
                # Right prong
                rx = px_s + 3 if dy <= 1 else px_s + 2
                c.px(rx, yy, stl[5])
                c.px(rx + 1, yy, kur[1])
                if dy == 0:
                    c.px(rx + 1, yy, stl[4])

        elif kind == "tsukubo":
            # Heavy T-shaped iron crossbar studded with steel teeth
            hy = y_top + 2
            c.rect(px_s - 3, hy, px_s + 4, hy + 2, kur[0])
            c.hline(px_s - 2, px_s + 3, hy, stl[6])
            c.hline(px_s - 2, px_s + 3, hy + 1, stl[3])
            # Top & side iron teeth spikes along T-bar
            for tx in (px_s - 2, px_s, px_s + 2):
                c.px(tx, hy - 1, wht[6] if tx <= px_s else stl[5])
            c.vline(px_s, hy + 2, y_top + 6, stl[5])
            c.vline(px_s + 1, hy + 2, y_top + 6, kur[1])

        else:  # sodegarami
            # Bristling multi-barbed iron entangler head with alternating hooked cross-spikes
            c.rect(px_s - 1, y_top, px_s + 2, y_top + 6, kur[0])
            c.vline(px_s, y_top, y_top + 6, stl[6])
            c.vline(px_s + 1, y_top + 1, y_top + 6, stl[3])
            c.px(px_s, y_top, wht[6])
            for sy_off in (1, 3, 5):
                yy = y_top + sy_off
                c.px(px_s - 2, yy, stl[6])
                c.px(px_s - 1, yy, stl[5])
                c.px(px_s + 2, yy, stl[5])
                c.px(px_s + 3, yy, stl[4])

    # Re-stamp front wooden retainer peg lip on upper crossbar (y=23) + central golden clan plaque
    for px_s, _, _ in poles:
        c.px(px_s, 22, dwd[1])  # notch slot behind pole
    c.rect(20, 22, 22, 25, kur[0])
    c.px(21, 23, yel[5])
    c.px(21, 24, org[4])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-fort-cob — 64x32px (4x2, Class C, decal=True)
# 성곽 진입로 큼직한 화강암 판석 길(바닥) — Walkable interlocking carved grey
# granite castle approach flagstones.
# ---------------------------------------------------------------------------
def make_fort_cob() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    flg = R["flagstone"]
    pav = R["pavement"]
    stn = R["stone"]
    mos = R["moss"]

    # Calm figure-ground palette subset (OKLab dL span <= 17.5, adj_dL <= 2.4):
    # joint = pav[2] (#505965), dark_slab = flg[2] (#575f68),
    # mid_slab = pav[3] (#6c7580), warm_slab = flg[3] (#747c84),
    # bevel_hi = stn[3] (#808994), moss_lo = mos[2] (#486556), moss_hi = mos[3] (#648772)
    joint = pav[2]
    s_lo = flg[2]
    s_mid = pav[3]
    s_hi = flg[3]
    bevel = stn[3]

    # Natural interlocking dressed flagstone footprint (staggered stone ends on left/right edges)
    for y in range(2, 30):
        if y in (2, 29):
            xl, xr = 3, 60
        elif 8 <= y <= 14:
            xl, xr = 1, 61
        elif 15 <= y <= 22:
            xl, xr = 2, 62
        else:
            xl, xr = 2, 61
        c.hline(xl, xr, y, s_mid)

    # Helper to draw an individual dressed granite castle flagstone slab with calm 3/4 top-left bevel
    def slab(x0: int, y0: int, x1: int, y1: int, tone: RGBA) -> None:
        c.rect(x0, y0, x1, y1, tone)
        # Soft mortar joint on right & bottom edges
        c.hline(x0, x1, y1, joint)
        c.vline(x1, y0, y1, joint)
        # Subtle 1px top-left chiseled granite catchlight
        c.hline(x0 + 1, max(x0 + 1, x1 - 1), y0, bevel)
        c.vline(x0, y0, max(y0, y1 - 1), bevel if tone == s_hi else s_hi)

    # Upper castle-approach dressed curbstone border row (y=2..7)
    curb_top = [(3, 14, s_hi), (15, 28, s_mid), (29, 44, s_hi), (45, 60, s_mid)]
    for x0, x1, tn in curb_top:
        slab(x0, 2, x1, 7, tn)

    # Central interlocking large ashlar granite carriageway slabs — Course A (y=8..15)
    course_a = [(1, 17, s_mid), (18, 35, s_hi), (36, 49, s_lo), (50, 61, s_hi)]
    for x0, x1, tn in course_a:
        slab(x0, 8, x1, 15, tn)

    # Central interlocking large ashlar granite carriageway slabs — Course B (y=16..23)
    course_b = [(2, 11, s_hi), (12, 27, s_lo), (28, 45, s_mid), (46, 62, s_hi)]
    for x0, x1, tn in course_b:
        slab(x0, 16, x1, 23, tn)

    # Lower castle-approach dressed curbstone border row (y=24..29)
    curb_bot = [(2, 16, s_mid), (17, 32, s_hi), (33, 47, s_mid), (48, 60, s_lo)]
    for x0, x1, tn in curb_bot:
        slab(x0, 24, x1, 29, tn)

    # Subtle weathered granite surface grain & faint courtyard moss in 4 outer stone joints
    for gx, gy in ((8, 11), (24, 12), (34, 19), (53, 19), (22, 26)):
        c.px(gx, gy, bevel)
        c.px(gx + 1, gy, s_lo)
    for mx, my in ((14, 7), (44, 7), (16, 24), (47, 24)):
        c.px(mx, my, mos[2])
        c.px(mx + 1, my, mos[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-fort-gate", 4, 3, "Class A", make_fort_gate),
    ("se-w01-fort-wall", 4, 2, "Class A", make_fort_wall),
    ("se-w01-fort-bell", 2, 3, "Class A", make_fort_bell),
    ("se-w01-fort-bar", 4, 2, "Class A", make_fort_bar),
    ("se-w01-fort-rock", 3, 2, "Class A", make_fort_rock),
    ("se-w01-fort-sign", 3, 3, "Class A", make_fort_sign),
    ("se-w01-fort-lnt", 2, 3, "Class A", make_fort_lnt),
    ("se-w01-fort-tub", 2, 2, "Class A", make_fort_tub),
    ("se-w01-fort-rack", 3, 3, "Class A", make_fort_rack),
    ("se-w01-fort-cob", 4, 2, "Class C (decal)", make_fort_cob),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 356, 352
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku Edo se01_castle_dojo_warfare - Batch se01_b06 Castle Walls, Watchtower & Sekisho Gatehouse (4x QA + 1x | sengoku-edo.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify_sprite: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
