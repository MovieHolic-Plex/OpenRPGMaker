#!/usr/bin/env python3
"""OGv2 Murim Worker MU-04 — Jianghu Townhouses, Shops & Courtyard Homes (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Jiangnan/Huizhou & Northern Wuxia town buildings
strictly locked to `harness/object-gen-v2/palettes/fable-city.json`
(binary alpha 0/255, zero #000000, zero Latin/ASCII text):
  1. mu-bld-weapon-shop.png  (80x80, 5x5, south door dx=2, dy=4)
  2. mu-bld-qianzhuang.png   (80x80, 5x5, south door dx=2, dy=4)
  3. mu-bld-silk-shop.png    (80x80, 5x5, south door dx=2, dy=4)
  4. mu-bld-scholar-home.png (80x80, 5x5, south door dx=2, dy=4)
  5. mu-bld-beggar-hut.png   (64x64, 4x4, south door dx=1, dy=3)
  6. mu-bld-river-tavern.png (96x80, 6x5, south door dx=2..3, dy=4)
"""
from __future__ import annotations

import json
import sys
import shutil
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "murim-ogv2-bundle" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: int, cy: int, r: int, c: Color) -> None:
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        return im


# ==============================================================================
# Shared Jianghu & Huizhou Town Architecture Helpers
# ==============================================================================
def _tile_hash(col: int, row: int, seed: int = 7) -> int:
    v = (col * 374761393 + row * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def _draw_tiled_roof_3q(
    c: Canvas,
    rx0: int,
    rx1: int,
    y_ridge: int,
    ex0: int,
    ex1: int,
    y_eave: int,
    *,
    ramp_name: str = "kawara",
    upturn: int = 3,
    wing_w: int = 11,
    gabled: bool = False,
    gold_ridge: bool = False,
    draw_ridge: bool = True,
    seed: int = 11,
) -> None:
    """Render an authentic 3/4 top-down tiled roof with individual tile courses & drip eaves."""
    kuro = R["kuro"]
    kaw = R["kawara"]
    ib = R["ibushi"]
    yel = R["yellow"]
    ora = R["orange"]
    dw = R["darkwood"]

    if ramp_name == "ibushi":
        shades = [kuro[0], ib[0], ib[1], ib[2], ib[3], ib[4], ib[5], ib[6]]
        hi_tile = ib[7]
        dark_tile = kuro[1]
    else:
        shades = [kuro[0], kaw[0], kaw[1], kaw[2], kaw[3], kaw[4], kaw[5], kaw[6]]
        hi_tile = kaw[7]
        dark_tile = kuro[1]

    outline = kuro[0]
    cx = (ex0 + ex1) / 2.0
    span_h = max(1, y_eave - y_ridge)

    def eave_y_at(x: int) -> int:
        if upturn <= 0:
            return y_eave
        d = min(x - ex0, ex1 - x)
        if d < wing_w:
            u = (wing_w - d) / float(wing_w)
            return y_eave - int(round(upturn * (u ** 1.6)))
        return y_eave

    def top_y_at(x: int) -> int:
        if gabled:
            return y_ridge
        if x < rx0:
            u = (rx0 - x) / float(max(1, rx0 - ex0))
            e_end = eave_y_at(ex0)
            return int(round(y_ridge + (e_end - 2 - y_ridge) * (u ** 0.88)))
        if x > rx1:
            u = (x - rx1) / float(max(1, ex1 - rx1))
            e_end = eave_y_at(ex1)
            return int(round(y_ridge + (e_end - 2 - y_ridge) * (u ** 0.88)))
        return y_ridge

    for x in range(ex0, ex1 + 1):
        yt = top_y_at(x)
        ye = max(yt, eave_y_at(x))
        # Subtle top-left sunlight gradient across wide roof plane
        sun_bias = 1 if x < cx - 6 else (0 if x < cx + 12 else -1)
        for y in range(yt, ye + 1):
            if y == yt:
                c.px(x, y, outline)
                continue
            # Tile column (3px pitch: 0=lit ridge roll, 1=pan body, 2=groove shadow)
            rib_col = (x - ex0) // 3
            rib_phase = (x - ex0) % 3
            course_row = (ye - y) // 4
            course_phase = (ye - y) % 4
            hval = _tile_hash(rib_col, course_row, seed)

            if y == ye:
                # Round drip-tile eave pearls (수막새)
                if rib_phase == 0:
                    c.px(x, y, yel[4] if gold_ridge else shades[6])
                elif rib_phase == 1:
                    c.px(x, y, shades[4])
                else:
                    c.px(x, y, shades[1])
                continue

            t = (y - y_ridge) / float(span_h)
            slope_base = 3 if t < 0.28 else (4 if t < 0.70 else 5)
            idx = slope_base + sun_bias
            if rib_phase == 0:
                # Convex tile roll with crisp 4px horizontal overlapping tile joints
                idx += 0 if course_phase == 0 else 1
            elif rib_phase == 1:
                # Concave pan tile with clear bottom step shadow & lit upper lip
                if course_phase == 0:
                    idx -= 2
                elif course_phase == 1:
                    idx += 1
            else:
                idx -= 2

            # Per-tile weathered variation like jp-bldg-c anchors
            if hval < 20 and rib_phase == 1 and course_phase in (1, 2):
                col = hi_tile if sun_bias >= 0 else shades[6]
            elif 20 <= hval < 44 and rib_phase == 1 and course_phase != 1:
                col = dark_tile
            else:
                col = shades[max(1, min(7, idx))]
            c.px(x, y, col)

        # Crisp dark eave shadow lip + deep under-eave shadow band
        c.px(x, ye + 1, outline)
        if ex0 + 1 <= x <= ex1 - 1:
            c.px(x, ye + 2, dw[0])

    if not gabled:
        ey_l = eave_y_at(ex0)
        ey_r = eave_y_at(ex1)
        hip_hi = yel[4] if gold_ridge else shades[6]
        hip_mid = ora[3] if gold_ridge else shades[5]
        c.line(rx0, y_ridge + 1, ex0, ey_l, hip_hi)
        c.line(rx0 + 1, y_ridge + 2, ex0 + 2, ey_l, kuro[1])
        c.line(rx1, y_ridge + 1, ex1, ey_r, hip_mid)
        c.line(rx1 - 1, y_ridge + 2, ex1 - 2, ey_r, kuro[1])
        # Upturned flying corner tips (비첨)
        c.px(ex0 - 1, ey_l - 1, outline)
        c.px(ex0, ey_l - 1, yel[5] if gold_ridge else hi_tile)
        c.px(ex1 + 1, ey_r - 1, outline)
        c.px(ex1, ey_r - 1, yel[4] if gold_ridge else shades[6])

    if draw_ridge:
        c.hline(rx0, rx1, y_ridge - 3, outline)
        c.hline(rx0, rx1, y_ridge - 2, yel[4] if gold_ridge else shades[7])
        for x in range(rx0 + 1, rx1):
            if gold_ridge:
                c.px(x, y_ridge - 1, yel[3] if x % 2 == 0 else ora[3])
            else:
                c.px(x, y_ridge - 1, shades[5] if x % 2 == 0 else shades[2])
        c.hline(rx0, rx1, y_ridge, kuro[1])
        c.hline(rx0 + 1, rx1 - 1, y_ridge + 1, outline)

        if not gabled:
            # Compact sculpted ridge-end Chimi finials (치미)
            for side, rx in ((-1, rx0), (1, rx1)):
                c.vline(rx + side, y_ridge - 4, y_ridge - 1, outline)
                c.vline(rx, y_ridge - 5, y_ridge - 2, yel[4] if gold_ridge else shades[6])
                c.px(rx, y_ridge - 5, outline)
                c.px(rx - side, y_ridge - 4, yel[5] if gold_ridge else hi_tile)
                c.px(rx - side, y_ridge - 3, ora[3] if gold_ridge else shades[4])


def _draw_matouqiang_gable(
    c: Canvas,
    x0: int,
    x1: int,
    tiers: list[tuple[int, int]],
    *,
    side: str,
    plaster_ramp: str = "white",
) -> None:
    """Draw a stepped Huizhou horse-head fire wall (마두벽) along left or right gable."""
    kuro = R["kuro"]
    kaw = R["kawara"]
    st = R["stone"]
    pl = R[plaster_ramp]

    is_left = side == "left"
    for ti, (yt, yb) in enumerate(tiers):
        # White/stone masonry pier body
        for y in range(yt + 2, yb + 1):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    c.px(x, y, kuro[0] if (x == x0 and is_left) or (x == x1 and not is_left) else st[2])
                elif x == x0 + 1:
                    c.px(x, y, pl[6] if is_left else pl[5])
                elif x == x1 - 1:
                    c.px(x, y, pl[4] if is_left else st[3])
                else:
                    c.px(x, y, pl[5] if (y + ti) % 5 != 0 else pl[3])
        # Dark kawara tiled coping cap + upturned horse-head horn at outer edge
        cap_x0 = x0 - (1 if is_left else 0)
        cap_x1 = x1 + (0 if is_left else 1)
        c.hline(cap_x0, cap_x1, yt, kuro[0])
        c.hline(cap_x0, cap_x1, yt + 1, kaw[5] if is_left else kaw[4])
        c.hline(x0, x1, yt + 2, kaw[1])
        # Upturned horse-head eave tip
        horn_x = cap_x0 if is_left else cap_x1
        c.px(horn_x, yt - 1, kuro[0])
        c.px(horn_x + (1 if is_left else -1), yt - 1, kaw[6])


def _draw_red_lantern(c: Canvas, cx: int, y_top: int, *, small: bool = False) -> None:
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    kuro = R["kuro"]
    c.px(cx, y_top, kuro[1])
    if small:
        c.px(cx, y_top + 1, yel[4])
        c.rect(cx - 1, y_top + 2, cx + 1, y_top + 4, red[3])
        c.px(cx - 1, y_top + 3, red[4])
        c.px(cx, y_top + 3, ora[5])
        c.px(cx, y_top + 2, yel[5])
        c.px(cx, y_top + 5, yel[3])
        c.px(cx, y_top + 6, red[4])
    else:
        c.hline(cx - 1, cx + 1, y_top + 1, yel[4])
        c.rect(cx - 2, y_top + 2, cx + 2, y_top + 5, red[2])
        c.rect(cx - 1, y_top + 2, cx + 1, y_top + 5, red[4])
        c.px(cx, y_top + 3, yel[5])
        c.px(cx, y_top + 4, ora[5])
        c.hline(cx - 1, cx + 1, y_top + 6, yel[3])
        c.px(cx, y_top + 7, red[4])
        c.px(cx, y_top + 8, yel[4])


def _draw_threshold_steps(c: Canvas, x0: int, x1: int, y_top: int) -> None:
    """Clean 2-step granite/flagstone entrance threshold inside south door tile row."""
    fl = R["flagstone"]
    kuro = R["kuro"]
    pav = R["pavement"]
    # Ground contact line
    c.hline(x0 - 1, x1 + 1, y_top + 5, pav[0])
    # Step 1 (upper)
    c.hline(x0, x1, y_top, fl[5])
    c.hline(x0, x1, y_top + 1, fl[3])
    c.hline(x0, x1, y_top + 2, kuro[1])
    # Step 2 (lower, 1px wider)
    c.hline(x0 - 1, x1 + 1, y_top + 3, fl[4])
    c.hline(x0 - 1, x1 + 1, y_top + 4, fl[2])
    c.vline(x0 - 1, y_top, y_top + 4, kuro[0])
    c.vline(x1 + 1, y_top, y_top + 4, kuro[0])


# ==============================================================================
# 1. mu-bld-weapon-shop.png (80x80, 5x5, south door at dx=2, dy=4)
# ==============================================================================
def build_weapon_shop() -> Canvas:
    """Jianghu Armory & Blade Shop (신병각 병기점)."""
    c = Canvas(80, 80)
    kuro = R["kuro"]
    kaw = R["kawara"]
    st = R["stone"]
    stl = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    fw = R["floorwood"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    pav = R["pavement"]
    wh = R["white"]

    # Subtle ground contact shadow strip & stone foundation plinth (y=70..76)
    c.rect(5, 74, 74, 76, pav[0])
    c.rect(6, 69, 73, 74, kuro[0])
    for y in range(70, 74):
        for x in range(7, 73):
            c.px(x, y, st[4] if (x + y * 3) % 7 != 0 else st[2])
    c.hline(7, 72, 69, st[5])

    # Main darkwood shopfront body (x=7..72, y=38..69)
    c.rect(7, 38, 72, 69, dw[1])
    c.box_outline(7, 38, 72, 69, dw[0])

    # Under-eave timber frieze & darkwood sign beam (y=38..47)
    c.rect(8, 39, 71, 46, dw[2])
    c.hline(8, 71, 47, ced[3])
    c.hline(8, 71, 48, dw[0])
    for bx in range(11, 70, 6):
        c.rect(bx, 39, bx + 1, 41, ced[4])

    # Central gilded armory plaque (abstract calligraphic strokes, ZERO ASCII!)
    c.rect(27, 40, 52, 46, dw[0])
    c.box_outline(27, 40, 52, 46, yel[3])
    c.px(27, 40, yel[5])
    c.px(52, 40, yel[5])
    # 3 abstract golden Wuxia brush strokes inside plaque
    for gx in (32, 39, 46):
        c.hline(gx - 1, gx + 1, 42, yel[5])
        c.px(gx, 43, yel[4])
        c.hline(gx - 1, gx + 1, 44, ora[4])

    # Left Bay (x=10..30, y=50..68): Forge-Lit Armory Window Displaying Gleaming Broadswords
    c.rect(10, 50, 30, 63, dw[0])
    c.box_outline(10, 50, 30, 63, ced[3])
    # Warm forge/lantern amber backdrop inside armory window
    c.rect(11, 51, 29, 62, dw[2])
    c.rect(12, 53, 28, 61, ora[1])
    c.hline(12, 28, 60, ced[2])  # wooden rack bar
    # 3 gleaming steel broadswords (대도/보검) mounted upright on rack
    for sx, tilt in ((15, 0), (20, 0), (25, 1)):
        # Broad steel blade
        c.vline(sx, 52, 58, stl[6])
        c.vline(sx + 1, 52 + tilt, 58, stl[4])
        c.px(sx, 51, stl[5])  # sharp tip
        # Brass crossguard & crimson-wrapped hilt
        c.hline(sx - 1, sx + 2, 59, yel[4])
        c.vline(sx, 60, 61, red[3])
        c.px(sx + 1, 61, yel[5])
    # Heavy reinforced darkwood & iron-studded counter wainscot below left window (y=64..68)
    for x in range(10, 31):
        c.vline(x, 64, 68, dw[3] if x % 3 != 0 else dw[1])
    for stud_x in (13, 20, 27):
        c.px(stud_x, 66, stl[5])

    # Center South Door at dx=2, dy=4 (x=32..47, y=49..78)
    c.rect(32, 49, 47, 72, dw[0])
    c.box_outline(32, 49, 47, 72, ced[3])
    # Open folded heavy darkwood doors on left (x=33..35) & right (x=44..46) with brass studs
    c.rect(33, 50, 35, 71, wd[3])
    c.rect(44, 50, 46, 71, wd[2])
    for sy in (53, 58, 63, 68):
        c.px(34, sy, yel[4])
        c.px(45, sy, yel[4])
    # Lit armory interior floor & iron anvil glimpse inside doorway (x=36..43, y=50..71)
    c.rect(36, 51, 43, 64, dw[2])
    c.rect(36, 65, 43, 71, fw[2])
    c.hline(36, 43, 65, fw[3])
    # Tiny glowing forge lantern & steel anvil silhouette inside
    c.px(39, 53, yel[5])
    c.px(40, 53, ora[4])
    c.rect(38, 62, 41, 64, stl[3])
    c.hline(37, 42, 62, stl[5])
    # Granite threshold steps centered at dx=2, dy=4 (x=32..47, y=72..77)
    _draw_threshold_steps(c, 33, 46, 72)

    # Right Bay (x=49..69, y=50..68): Spear & Halberd Display Window + Outdoor Weapon Rack
    c.rect(49, 50, 69, 62, dw[0])
    c.box_outline(49, 50, 69, 62, ced[3])
    c.rect(50, 51, 68, 61, dw[2])
    # Gleaming steel spears & crescent halberd (청룡언월도/창) in right window
    for spx in (53, 59, 64):
        c.vline(spx, 55, 60, ced[4])       # ash spear shaft
        c.vline(spx, 51, 54, stl[6])       # spearhead
        c.px(spx + 1, 53, stl[4])
        c.px(spx - 1, 55, red[4])          # red horsehair tassel
        c.px(spx + 1, 55, red[3])
    for x in range(49, 70):
        c.vline(x, 63, 68, dw[3] if x % 3 != 0 else dw[1])

    # Heavy vertical darkwood columns framing bays
    for px in (8, 30, 48, 70):
        c.vline(px, 47, 69, dw[0])
        c.vline(px + 1, 47, 69, dw[4])

    # Outdoor Wooden Weapon Rack in front of right bay (x=51..68, y=62..76)
    c.rect(51, 72, 68, 75, dw[2])
    c.hline(51, 68, 66, ced[4])
    c.vline(52, 64, 75, wd[3])
    c.vline(67, 64, 75, wd[2])
    for wx in (55, 59, 63):
        c.vline(wx, 64, 73, ced[5])        # upright shaft
        c.vline(wx, 59, 63, stl[6])        # gleaming steel spear/blade tip
        c.px(wx + 1, 61, stl[4])
        c.px(wx, 64, red[4])               # crimson tassel

    # 3/4 Kawara Grey-Tiled Gabled Roof (y=7..37, 31px = 39% height)
    _draw_tiled_roof_3q(
        c,
        rx0=8, rx1=67, y_ridge=8,
        ex0=8, ex1=67, y_eave=37,
        ramp_name="kawara", upturn=0, gabled=True, draw_ridge=True, seed=19,
    )
    # Iron anvil/halberd ridge crest at center (x=37..40, y=2..5)
    c.rect(37, 4, 40, 5, stl[3])
    c.hline(36, 41, 3, stl[5])
    c.vline(38, 1, 3, stl[6])

    # Stepped Huizhou Horse-Head Fire Walls (마두벽 in white & stone) flanking roof!
    _draw_matouqiang_gable(
        c, 3, 8, [(4, 15), (14, 26), (25, 39)], side="left", plaster_ramp="white"
    )
    _draw_matouqiang_gable(
        c, 67, 72, [(4, 15), (14, 26), (25, 39)], side="right", plaster_ramp="white"
    )
    # Stone quoins carrying horse-head piers to plinth on outer corners
    for x0, x1 in ((5, 8), (67, 70)):
        for y in range(40, 69):
            c.hline(x0, x1, y, st[5] if y % 4 != 0 else st[2])
            c.px(x0, y, kuro[0])
            c.px(x1, y, st[1])
    # Trim right plinth edge cleanly under right gable pier (x=71..74 cleared above ground)
    c.clear_rect(71, 38, 74, 73)
    c.clear_rect(72, 74, 75, 76)
    c.vline(70, 40, 74, kuro[0])

    # Projecting Sword-Shaped WoodenSignboard Hanging Cleanly Outside Right Pier (x=70..79, y=41..58)!
    c.hline(70, 78, 42, stl[1])            # wrought-iron bracket arm
    c.hline(71, 78, 43, stl[4])
    c.px(75, 44, yel[4])                   # suspension ring
    # Carved wooden broadsword sign with brass crossguard & steel edge gleam (x=72..78, y=45..58)
    c.rect(74, 45, 76, 46, wd[4])          # wooden sword pommel & grip
    c.px(75, 45, yel[5])
    c.hline(72, 78, 47, kuro[0])
    c.hline(72, 78, 48, yel[4])            # wide brass crossguard
    c.px(73, 48, yel[5])
    # Carved cedar/wood sword-shaped sign body with steel edge inlay
    c.box_outline(73, 49, 77, 55, kuro[0])
    c.vline(74, 49, 55, ced[5])            # sunlit carved wood face
    c.vline(75, 49, 55, wd[4])             # wood ridge
    c.vline(76, 49, 55, stl[6])            # gleaming steel blade edge
    c.hline(74, 76, 56, ced[4])            # tapered sword point
    c.px(75, 56, stl[6])
    c.hline(74, 76, 57, kuro[0])
    c.px(75, 58, kuro[0])
    # Crimson sword tassel hanging from guard
    c.px(72, 49, red[4])
    c.px(72, 50, red[3])

    return c


# ==============================================================================
# 2. mu-bld-qianzhuang.png (80x80, 5x5, south door at dx=2, dy=4)
# ==============================================================================
def build_qianzhuang() -> Canvas:
    """Silver Exchange & Pawnshop (전장 전당포)."""
    c = Canvas(80, 80)
    kuro = R["kuro"]
    st = R["stone"]
    br = R["brick"]
    stl = R["steel"]
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    pav = R["pavement"]
    ink = R["ink"]

    # Ground contact shadow & heavy fortified ashlar stone plinth (y=68..76)
    c.rect(5, 74, 74, 76, pav[0])
    c.rect(6, 67, 73, 74, kuro[0])
    for y in range(68, 74):
        for x in range(7, 73):
            mortar = (y == 71) or ((x + (y // 3) * 5) % 9 == 0)
            c.px(x, y, st[2] if mortar else (st[5] if y == 68 else st[4]))

    # Sturdy Reinforced Stone & Brick Merchant Facade (x=7..72, y=38..67)
    c.rect(7, 38, 72, 67, br[2])
    for y in range(39, 67):
        row_id = y // 3
        for x in range(8, 72):
            if y % 3 == 0:
                c.px(x, y, st[1])
            elif (x + (row_id % 2) * 4) % 8 == 0:
                c.px(x, y, br[1])
            else:
                # Alternating warm brick & fortified grey-stone bond
                is_stone_band = y >= 61 or y <= 42
                if is_stone_band:
                    c.px(x, y, st[4] if (x + row_id) % 5 != 0 else st[3])
                else:
                    c.px(x, y, br[4] if (x + row_id * 3) % 4 != 0 else br[3])

    # Heavy interlocking stone corner quoins on left (x=7..11) & right (x=68..72)
    for qy in range(39, 67, 4):
        w_extra = 1 if (qy // 4) % 2 == 0 else 0
        c.rect(7, qy, 10 + w_extra, min(66, qy + 2), st[5])
        c.hline(7, 10 + w_extra, min(66, qy + 3), st[1])
        c.rect(69 - w_extra, qy, 72, min(66, qy + 2), st[4])
        c.hline(69 - w_extra, 72, min(66, qy + 3), st[1])
    c.vline(7, 38, 74, kuro[0])
    c.vline(72, 38, 74, kuro[0])

    # Under-eave fortified bracket frieze & gilded plaque (y=38..45)
    c.rect(8, 38, 71, 41, dw[0])
    for bx in range(11, 70, 6):
        c.rect(bx, 39, bx + 1, 40, yel[3])
    # Ornate black-and-gold qianzhuang lintel plaque (x=28..51, y=41..46)
    c.rect(28, 41, 51, 46, ink[0])
    c.box_outline(28, 41, 51, 46, yel[4])
    # 3 abstract gold coin/ingot motifs on lintel (zero ASCII)
    for mx in (33, 39, 45):
        c.rect(mx - 1, 43, mx + 1, 44, yel[5])
        c.px(mx, 43, ink[0])

    # Iron-Barred Teller Lattice Windows on Left (x=13..28, y=48..61) & Right (x=51..66, y=48..61)
    for wx0, wx1 in ((13, 28), (51, 66)):
        # Carved stone window surround
        c.rect(wx0 - 1, 47, wx1 + 1, 62, st[5])
        c.box_outline(wx0 - 1, 47, wx1 + 1, 62, kuro[0])
        # Dark teller counter interior + warm candle & silver sycee ingot gleam
        c.rect(wx0, 48, wx1, 61, ink[0])
        c.rect(wx0 + 1, 52, wx1 - 1, 59, dw[2])
        # Glowing candle + silver sycee boat ingot (은자/원보) on teller counter
        mid_x = (wx0 + wx1) // 2
        c.px(mid_x - 3, 54, yel[5])
        c.px(mid_x - 3, 55, ora[4])
        c.hline(mid_x + 1, mid_x + 4, 57, stl[6])  # silver ingot boat top
        c.hline(mid_x + 2, mid_x + 3, 56, wh := R["white"][6])
        c.hline(wx0 + 1, wx1 - 1, 59, ced[3])      # teller sill
        # Heavy vertical steel security bars + horizontal crossbar!
        c.hline(wx0, wx1, 53, stl[2])
        for bar_x in range(wx0 + 2, wx1, 3):
            c.vline(bar_x, 48, 60, stl[4])
            c.px(bar_x, 50, stl[6])
        # Thick stone window sill
        c.hline(wx0 - 2, wx1 + 2, 62, st[6])
        c.hline(wx0 - 2, wx1 + 2, 63, st[2])

    # Fortified South Vault Doorway at dx=2, dy=4 (x=32..47, y=47..78)
    c.rect(31, 47, 48, 72, st[4])
    c.box_outline(31, 47, 48, 72, kuro[0])
    c.hline(31, 48, 47, st[6])
    # Heavy iron-bound darkwood double doors (x=33..46, y=49..71)
    c.rect(33, 49, 46, 71, dw[1])
    c.vline(39, 49, 71, dw[0])
    c.vline(40, 49, 71, dw[0])
    c.rect(34, 50, 38, 70, dw[3])
    c.rect(41, 50, 45, 70, dw[2])
    # Iron strap hinges & gilded brass ring knockers
    for hy in (52, 65):
        c.hline(34, 38, hy, stl[3])
        c.hline(41, 45, hy, stl[3])
    for sy in (55, 62, 68):
        c.px(35, sy, yel[4])
        c.px(44, sy, yel[4])
    # Brass lion-head door rings
    c.rect(37, 58, 38, 59, yel[5])
    c.rect(41, 58, 42, 59, yel[5])

    # Carved Stone Drum Plinths (문당석/북돌) flanking entrance (x=29..32 & x=47..50, y=67..75)
    for dx0 in (29, 47):
        c.rect(dx0, 68, dx0 + 3, 74, st[5])
        c.box_outline(dx0, 68, dx0 + 3, 74, kuro[0])
        c.px(dx0 + 1, 70, st[6])
        c.px(dx0 + 2, 71, st[3])

    # Granite Threshold Steps at dx=2, dy=4 (x=32..47, y=72..77)
    _draw_threshold_steps(c, 33, 46, 72)

    # Prominent Hanging Brass Coin Emblem (엽전 간판: round yellow/orange coin with square hole!)
    # Wrought-iron bracket projecting right from upper stone quoin (x=66..79, y=40..60)
    c.hline(66, 78, 41, stl[1])
    c.hline(68, 77, 42, stl[4])
    c.px(73, 43, yel[4])
    # Round gilded brass coin centered at (73, 49), radius=5 (x=68..78, y=44..54)
    c.disc(73, 49, 5, kuro[0])
    c.disc(73, 49, 4, ora[3])
    c.disc(73, 49, 3, yel[4])
    # Lit top-left brass rim highlight
    for rx, ry in ((71, 45), (72, 45), (73, 45), (70, 46), (69, 47), (69, 48), (69, 49), (70, 50)):
        c.px(rx, ry, yel[5])
    # Unmistakable 3x3 SQUARE HOLE in center of coin (dark inner rim + cutout)!
    c.box_outline(71, 47, 75, 51, ora[2])
    c.rect(72, 48, 74, 50, kuro[0])
    c.px(73, 49, ink[0])
    # Crimson silk tassel hanging below brass coin (y=55..59)
    c.px(73, 54, yel[4])
    c.vline(73, 55, 58, red[4])
    c.px(72, 57, red[3])
    c.px(74, 57, red[3])
    c.px(73, 59, yel[4])

    # 3/4 Kawara Roof with Gold-Trimmed Ridge & Hip Ridges (y=6..37, 32px = 40% height)
    _draw_tiled_roof_3q(
        c,
        rx0=15, rx1=64, y_ridge=8,
        ex0=3, ex1=76, y_eave=36,
        ramp_name="kawara", upturn=3, wing_w=12,
        gabled=False, gold_ridge=True, draw_ridge=True, seed=31,
    )

    return c


# ==============================================================================
# 3. mu-bld-silk-shop.png (80x80, 5x5, south door at dx=2, dy=4)
# ==============================================================================
def build_silk_shop() -> Canvas:
    """Brocade & Martial Robe Tailor (비단포목점 의상방)."""
    c = Canvas(80, 80)
    kuro = R["kuro"]
    ib = R["ibushi"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    kin = R["kinari"]
    cr = R["cream"]
    pink = R["pink"]
    teal = R["teal"]
    red = R["red"]
    yel = R["yellow"]
    blu = R["blue"]
    wh = R["white"]
    pav = R["pavement"]
    st = R["stone"]

    # Ground shadow & carved stone base plinth (y=70..76)
    c.rect(6, 74, 73, 76, pav[0])
    c.rect(7, 70, 72, 74, kuro[0])
    for y in range(71, 74):
        for x in range(8, 72):
            c.px(x, y, st[5] if y == 71 else (st[4] if (x + y) % 6 != 0 else st[2]))

    # --------------------------------------------------------------------------
    # 1F Elegant Cedar Tailor Shopfront (x=8..71, y=53..70)
    # --------------------------------------------------------------------------
    c.rect(8, 53, 71, 70, dw[1])
    c.box_outline(8, 53, 71, 70, dw[0])

    # Left Display Window (x=11..30, y=55..66): Martial Robe Mannequin & Brocade Shelves
    c.rect(11, 55, 30, 66, dw[0])
    c.box_outline(11, 55, 30, 66, ced[4])
    c.rect(12, 56, 29, 65, cr[2])
    # Martial silk robe (협객 비단 장포) on wooden stand (x=14..20, y=57..64)
    c.px(17, 57, wd[3])                # stand neck
    c.hline(15, 19, 58, wh[6])         # crisp white inner collar
    c.rect(14, 59, 20, 64, teal[4])    # jade-teal martial robe sleeves & body
    c.vline(17, 59, 64, teal[5])       # lapel fold
    c.hline(15, 19, 61, yel[4])        # embroidered gold waist sash
    # Stacked horizontal silk bolts on right half of left window (x=22..28, y=57..64)
    for sy, ramp in ((58, pink), (60, yel), (62, red), (64, blu)):
        c.hline(22, 28, sy, ramp[4])
        c.px(22, sy, ramp[5])
        c.px(28, sy, yel[5])
    # Cedar wainscot under left window (y=67..70)
    for x in range(11, 31):
        c.vline(x, 67, 70, ced[4] if x % 3 != 0 else wd[2])

    # Center South Shop Door at dx=2, dy=4 (x=32..47, y=54..78)
    c.rect(32, 54, 47, 72, dw[0])
    c.box_outline(32, 54, 47, 72, ced[4])
    # Festive draped pink & crimson silk valance curtain across doorway top (y=55..58)
    for x in range(33, 47):
        drop = 1 if (x - 33) % 5 in (1, 2, 3) else 0
        c.vline(x, 55, 57 + drop, pink[4] if ((x - 33) // 5) % 2 == 0 else red[4])
        c.px(x, 57 + drop, yel[5])
    # Open carved cedar lattice shop doors on sides + warm lit wooden shop floor
    c.rect(33, 58, 35, 71, ced[3])
    c.rect(44, 58, 46, 71, ced[3])
    c.rect(36, 59, 43, 66, dw[2])
    c.rect(36, 67, 43, 71, fw[3])
    c.hline(36, 43, 67, fw[4])
    c.px(39, 60, yel[5])  # warm interior silk lantern
    # Stone threshold steps at dx=2, dy=4 (x=32..47, y=72..77)
    _draw_threshold_steps(c, 33, 46, 72)

    # Right Bay (x=49..68, y=55..70): Lattice Window + Outdoor Upright Silk Bolt Rack
    c.rect(49, 55, 68, 65, kin[4])
    c.rect(51, 56, 66, 63, dw[1])
    c.box_outline(51, 56, 66, 63, ced[4])
    for lx in (55, 59, 62):
        c.vline(lx, 57, 62, ced[5])
    c.hline(52, 65, 60, ced[4])
    # Outdoor cedar display stand holding colorful rolled silk bolts (x=51..68, y=64..75)
    c.rect(51, 71, 68, 74, wd[2])
    c.box_outline(51, 71, 68, 74, ced[4])
    for bx, s_ramp in ((53, pink), (57, teal), (61, red), (65, yel)):
        c.rect(bx, 63, bx + 2, 71, s_ramp[4])
        c.vline(bx, 63, 71, s_ramp[5])
        c.vline(bx + 2, 63, 71, s_ramp[2])
        c.hline(bx, bx + 2, 63, wh[6])     # rolled bolt core top visible in 3/4 view!
        c.px(bx + 1, 63, s_ramp[3])
        c.hline(bx, bx + 2, 67, yel[4])    # gold paper band around bolt

    # 1F Cedar Timber Columns
    for px in (9, 30, 48, 69):
        c.vline(px, 53, 70, wd[1])
        c.vline(px + 1, 53, 70, ced[5])

    # --------------------------------------------------------------------------
    # 1F Ibushi Pent Eave Skirt (y=47..53, 7px roof plane)
    # --------------------------------------------------------------------------
    _draw_tiled_roof_3q(
        c,
        rx0=9, rx1=70, y_ridge=47,
        ex0=4, ex1=75, y_eave=52,
        ramp_name="ibushi", upturn=2, wing_w=9,
        gabled=False, draw_ridge=False, seed=43,
    )

    # --------------------------------------------------------------------------
    # 2F Jiangnan Timber Upper Story & Carved Cedar Balcony with Draped Silk Bolts!
    # --------------------------------------------------------------------------
    c.rect(9, 29, 70, 46, kin[4])
    c.box_outline(9, 29, 70, 46, dw[0])
    # 2F Carved wooden lattice doors opening onto balcony
    for wx0, wx1 in ((15, 28), (34, 45), (51, 64)):
        c.rect(wx0, 31, wx1, 41, dw[1])
        c.box_outline(wx0, 31, wx1, 41, ced[4])
        c.rect(wx0 + 2, 33, wx1 - 2, 39, cr[4])
        for lx in range(wx0 + 3, wx1, 3):
            c.vline(lx, 32, 40, ced[4])
        c.hline(wx0 + 1, wx1 - 1, 36, ced[3])
    # 2F Cedar posts
    for px in (9, 30, 48, 69):
        c.vline(px, 29, 46, wd[1])
        c.vline(px + 1, 29, 46, ced[5])

    # Carved Cedar Balcony Railing (x=7..72, y=39..46)
    c.hline(7, 72, 39, fw[5])      # polished cedar top handrail
    c.hline(7, 72, 40, ced[4])
    for rx in range(8, 72):
        if rx % 3 == 0:
            c.vline(rx, 41, 44, ced[5])
        elif rx % 3 == 1:
            c.px(rx, 42, ced[3])
            c.px(rx, 41, dw[0])
            c.px(rx, 44, dw[0])
        else:
            c.vline(rx, 41, 44, dw[0])
    c.hline(7, 72, 45, ced[5])     # balcony deck
    c.hline(7, 72, 46, wd[2])

    # 4 Colorful Silk Bolts (pink, teal, red, yellow) Draped Over Balcony Railing in 3/4 View!
    drapes = [
        (13, 20, pink, 50),
        (23, 30, teal, 49),
        (49, 56, red, 50),
        (59, 66, yel, 49),
    ]
    for dx0, dx1, s_ramp, y_bot in drapes:
        # Top roll over handrail (visible 3/4 top surface of cloth!)
        c.hline(dx0, dx1, 38, s_ramp[5])
        c.hline(dx0, dx1, 39, s_ramp[4])
        for x in range(dx0, dx1 + 1):
            wave = 1 if (x - dx0) in (2, 3, 5) else 0
            yb = y_bot + wave
            fold_idx = 5 if (x - dx0) in (1, 4) else (2 if (x - dx0) in (0, 3, dx1 - dx0) else 4)
            c.vline(x, 40, yb - 1, s_ramp[fold_idx])
            # Gold brocade hem + fringe shadow
            c.px(x, yb - 1, yel[5] if s_ramp != yel else wh[6])
            c.px(x, yb, dw[0])

    # --------------------------------------------------------------------------
    # Main 3/4 Ibushi Smoked-Tile Roof (y=4..29, 26px + 7px pent = 33px = 41% height)
    # --------------------------------------------------------------------------
    _draw_tiled_roof_3q(
        c,
        rx0=15, rx1=64, y_ridge=6,
        ex0=3, ex1=76, y_eave=28,
        ramp_name="ibushi", upturn=3, wing_w=12,
        gabled=False, draw_ridge=True, seed=57,
    )

    return c


# ==============================================================================
# 4. mu-bld-scholar-home.png (80x80, 5x5, south door at dx=2, dy=4)
# ==============================================================================
def build_scholar_home() -> Canvas:
    """Jiangnan White-Wall Courtyard House (강남 백벽 민가)."""
    c = Canvas(80, 80)
    kuro = R["kuro"]
    kaw = R["kawara"]
    ib = R["ibushi"]
    wh = R["white"]
    kin = R["kinari"]
    cw = R["coolwhite"]
    cr = R["cream"]
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    fol = R["foliage"]
    grn = R["green"]
    moss = R["moss"]
    teal = R["teal"]
    yel = R["yellow"]
    st = R["stone"]
    pav = R["pavement"]

    # Ground contact shadow & dark grey Jiangnan bluestone damp-course base (y=68..76)
    c.rect(5, 74, 74, 76, pav[0])
    c.rect(6, 68, 73, 74, kuro[0])
    for y in range(69, 74):
        for x in range(7, 73):
            c.px(x, y, ib[4] if y == 69 else (ib[3] if (x + y * 3) % 8 != 0 else ib[1]))

    # Classic Huizhou Whitewashed Plaster Wall (백벽: white & kinari, x=7..72, y=38..68)
    for y in range(38, 68):
        for x in range(7, 73):
            if y < 40:
                col = cw[3]  # soft eave cast shadow on white plaster
            elif y > 65:
                col = kin[3] if (x + y) % 5 == 0 else wh[4]  # subtle weathered base
            else:
                # Sunlit Huizhou lime plaster with delicate warm kinari plaster texture
                h = _tile_hash(x // 2, y // 2, 71)
                if h < 20:
                    col = kin[5]
                elif h < 42:
                    col = wh[5]
                else:
                    col = wh[6] if x < 48 else wh[5]
            c.px(x, y, col)
    c.vline(7, 38, 68, kuro[0])
    c.vline(72, 38, 68, kuro[0])

    # Carved Dark-Wood Geometric Lattice Windows (화창) on Left (x=13..26) & Right (x=53..66)
    for wx0, wx1 in ((13, 26), (53, 66)):
        # Dark grey brick drip-hood above window
        c.hline(wx0 - 1, wx1 + 1, 45, kuro[1])
        c.hline(wx0 - 1, wx1 + 1, 46, kaw[4])
        # Darkwood window frame (y=47..60)
        c.rect(wx0, 47, wx1, 60, dw[1])
        c.box_outline(wx0, 47, wx1, 60, dw[0])
        c.box_outline(wx0 + 1, 48, wx1 - 1, 59, dw[4])
        # Soft rice-paper backing (선지 창호) + warm study glow
        c.rect(wx0 + 2, 49, wx1 - 2, 58, cr[5])
        c.rect(wx0 + 4, 51, wx1 - 4, 56, cr[6])
        # Traditional Huizhou ice-ray / lattice muntins
        mid_x = (wx0 + wx1) // 2
        c.vline(mid_x, 48, 59, dw[2])
        c.vline(mid_x - 3, 48, 59, dw[3])
        c.vline(mid_x + 3, 48, 59, dw[3])
        c.hline(wx0 + 2, wx1 - 2, 51, dw[3])
        c.hline(wx0 + 2, wx1 - 2, 56, dw[3])
        c.box_outline(mid_x - 2, 52, mid_x + 2, 55, dw[2])
        # Stone window sill
        c.hline(wx0 - 1, wx1 + 1, 61, ib[5])
        c.hline(wx0 - 1, wx1 + 1, 62, cw[3])

    # Ornate Huizhou Carved Brick Gate Hood (문루) & South Wooden Door at dx=2, dy=4 (x=32..47)
    # Mini tiled canopy over doorway (x=29..50, y=41..46)
    c.hline(30, 49, 41, kuro[0])
    c.hline(29, 50, 42, kaw[5])
    c.hline(28, 51, 43, kaw[3])
    c.px(28, 42, kaw[6])  # upturned mini-eave tips
    c.px(51, 42, kaw[5])
    c.hline(29, 50, 44, kuro[0])
    # Carved grey brick lintel frieze (x=31..48, y=45..48)
    c.rect(31, 45, 48, 48, ib[3])
    c.box_outline(31, 45, 48, 48, kuro[1])
    for gx in (35, 39, 43):
        c.hline(gx - 1, gx + 1, 46, ib[6])
        c.px(gx, 47, kin[5])

    # Double Dark-Wood Courtyard Doors at dx=2 (x=32..47, y=49..72)
    c.rect(31, 49, 48, 72, ib[2])
    c.vline(31, 49, 72, kuro[0])
    c.vline(48, 49, 72, kuro[0])
    c.rect(33, 50, 46, 71, dw[1])
    c.rect(34, 51, 39, 70, wd[3])
    c.rect(40, 51, 45, 70, wd[2])
    c.vline(39, 50, 71, dw[0])
    c.vline(40, 50, 71, dw[0])
    # Recessed door panels & gleaming brass ring knockers
    c.box_outline(35, 53, 38, 60, dw[4])
    c.box_outline(41, 53, 44, 60, dw[3])
    c.rect(37, 61, 38, 62, yel[4])
    c.px(37, 61, yel[5])
    c.rect(41, 61, 42, 62, yel[4])
    c.px(41, 61, yel[5])
    # Raised wooden doorsill + flagstone steps at dx=2, dy=4 (x=32..47, y=72..77)
    c.hline(33, 46, 71, ced[4])
    _draw_threshold_steps(c, 33, 46, 72)

    # Potted Foliage Bamboo (분재 청죽) Flanking the South Door!
    # Left bamboo planter (x=24..30, y=54..75)
    c.rect(25, 70, 30, 74, teal[2])
    c.rect(26, 71, 29, 73, teal[4])
    c.hline(24, 30, 69, teal[5])  # celadon pot rim
    # Slender segmented bamboo culms & lush leaf clusters
    c.vline(27, 56, 68, fol[4])
    c.vline(29, 59, 68, grn[4])
    for ny in (59, 63, 67):
        c.px(27, ny, fol[6])
        c.px(29, ny + 1, fol[6])
    for lx, ly, lc in (
        (25, 55, fol[5]), (26, 54, fol[6]), (28, 55, fol[5]), (24, 57, fol[3]),
        (26, 57, grn[4]), (29, 57, fol[5]), (30, 58, fol[4]), (25, 60, fol[4]),
    ):
        c.px(lx, ly, lc)

    # Right bamboo planter + miniature Taihu scholar rock (x=49..56, y=53..75)
    c.rect(49, 70, 55, 74, st[3])
    c.rect(50, 71, 54, 73, st[5])
    c.hline(49, 55, 69, wh[5])
    c.vline(51, 54, 68, fol[4])
    c.vline(53, 57, 68, fol[3])
    for ny in (57, 61, 65):
        c.px(51, ny, fol[6])
        c.px(53, ny + 1, fol[5])
    for lx, ly, lc in (
        (50, 53, fol[6]), (52, 53, fol[5]), (49, 55, fol[4]), (53, 55, fol[6]),
        (55, 56, fol[4]), (50, 58, grn[4]), (54, 59, fol[5]), (56, 59, fol[3]),
    ):
        c.px(lx, ly, lc)

    # 3/4 Dark Kawara Roof (y=7..37, 31px = 39% height) + Moss Touches
    _draw_tiled_roof_3q(
        c,
        rx0=8, rx1=71, y_ridge=8,
        ex0=8, ex1=71, y_eave=37,
        ramp_name="kawara", upturn=0, gabled=True, draw_ridge=True, seed=83,
    )
    for mx, my in ((19, 28), (20, 29), (21, 29), (55, 31), (56, 31), (57, 32)):
        c.px(mx, my, moss[3] if (mx + my) % 2 == 0 else moss[4])

    # Classic Stepped White-Plaster & Dark-Tile Horse-Head Gables (마두벽) on Left & Right!
    _draw_matouqiang_gable(
        c, 3, 8, [(4, 15), (14, 26), (25, 39)], side="left", plaster_ramp="white"
    )
    _draw_matouqiang_gable(
        c, 71, 76, [(4, 15), (14, 26), (25, 39)], side="right", plaster_ramp="white"
    )
    # White plaster outer pilasters below matouqiang
    for x0, x1 in ((6, 8), (71, 73)):
        c.rect(x0, 40, x1, 68, wh[5] if x0 == 6 else wh[4])
        c.vline(x0 if x0 == 6 else x1, 40, 68, kuro[0])

    return c


# ==============================================================================
# 5. mu-bld-beggar-hut.png (64x64, 4x4, south door at dx=1, dy=3)
# ==============================================================================
def build_beggar_hut() -> Canvas:
    """Rustic Thatched Jianghu Cottage (초가 오두막 개방 거처)."""
    c = Canvas(64, 64)
    kuro = R["kuro"]
    st_straw = R["straw"]
    cha = R["cha"]
    soil = R["soil"]
    cr = R["cream"]
    wd = R["wood"]
    ced = R["cedar"]
    dw = R["darkwood"]
    fl = R["flagstone"]
    fol = R["foliage"]
    moss = R["moss"]
    yel = R["yellow"]
    ora = R["orange"]
    red = R["red"]
    pav = R["pavement"]

    # Ground contact shadow & rough fieldstone footing (y=54..60)
    c.rect(6, 58, 57, 60, pav[0])
    c.rect(7, 54, 56, 58, kuro[0])
    for y in range(55, 58):
        for x in range(8, 56):
            stone_seam = (x + y * 4) % 7 == 0
            c.px(x, y, fl[1] if stone_seam else (fl[4] if (x // 4) % 2 == 0 else fl[3]))

    # Mud-Plaster & Timber Wall (x=8..55, y=31..54: soil, cream, wood)
    for y in range(31, 55):
        for x in range(8, 56):
            if y <= 33:
                col = soil[2]  # deep thatch overhang shadow
            elif y >= 51:
                col = soil[3] if (x + y) % 3 == 0 else soil[4]  # mud splash skirt
            else:
                h = _tile_hash(x // 2, y // 2, 99)
                if h < 35:
                    col = soil[5]
                elif h < 85:
                    col = cr[3]
                else:
                    col = cr[4] if x < 36 else cr[3]
            c.px(x, y, col)

    # Patch of exposed earthen wattle-and-daub crack on right wall (x=47..51, y=45..48)
    c.rect(47, 46, 50, 48, soil[2])
    c.hline(48, 50, 47, st_straw[2])

    # Rustic Exposed Timber Posts & Crossbeam
    for px in (8, 16, 31, 54):
        c.vline(px, 31, 54, wd[1])
        c.vline(px + 1, 31, 54, wd[4] if px < 40 else wd[3])
    c.hline(8, 55, 34, wd[2])
    c.vline(7, 31, 55, kuro[0])
    c.vline(56, 31, 55, kuro[0])

    # --------------------------------------------------------------------------
    # South Doorway at dx=1, dy=3 (x=16..31, y=35..62)!
    # --------------------------------------------------------------------------
    c.rect(17, 35, 30, 57, dw[0])
    c.box_outline(17, 35, 30, 57, wd[3])
    c.hline(16, 31, 35, wd[4])  # rough timber lintel
    # Half-rolled woven straw mat curtain (거적문) at top of doorway (y=36..42)
    for y in range(36, 42):
        for x in range(18, 30):
            c.px(x, y, st_straw[4] if (x + y) % 2 == 0 else st_straw[2])
    c.hline(18, 29, 42, cha[4])
    # Diagonal rolled corner of straw curtain revealing warm interior hearth ember
    c.rect(20, 43, 29, 56, dw[0])
    c.rect(18, 43, 21, 53, st_straw[3])  # hanging left flap of reed curtain
    c.vline(21, 43, 53, st_straw[4])
    c.rect(22, 52, 28, 56, soil[2])      # beaten earth floor inside
    c.px(25, 49, ora[4])                 # cozy brazier ember inside hut
    c.px(26, 49, yel[4])

    # Worn Flagstone Stepping Stones Centered at dx=1, dy=3 (x=16..31, y=57..62)
    c.hline(17, 30, 57, fl[5])
    c.hline(17, 30, 58, fl[3])
    c.hline(16, 31, 59, kuro[0])
    c.hline(18, 29, 60, fl[4])
    c.hline(18, 29, 61, fl[2])
    c.hline(17, 30, 62, pav[0])

    # Rustic Bamboo-Slat Window on Right Wall (dx=2..3, x=38..49, y=38..47)
    c.rect(38, 38, 49, 47, dw[0])
    c.box_outline(38, 38, 49, 47, wd[3])
    for bx in (41, 44, 47):
        c.vline(bx, 39, 46, st_straw[3])
    c.hline(39, 48, 43, wd[4])
    c.hline(37, 50, 48, ced[4])

    # Leaning Beggar Sect Bamboo Staff (타구봉) & Calabash Wine Gourd Right Beside Doorway!
    # Green segmented bamboo staff leaning from (36, 40) down to (32, 59)
    staff_pts = [
        (36, 40), (36, 41), (35, 42), (35, 43), (35, 44), (35, 45),
        (34, 46), (34, 47), (34, 48), (34, 49), (33, 50), (33, 51),
        (33, 52), (33, 53), (33, 54), (32, 55), (32, 56), (32, 57), (32, 58),
    ]
    for si, (sx, sy) in enumerate(staff_pts):
        is_node = si % 4 == 0
        c.px(sx, sy, fol[6] if is_node else fol[4])
        c.px(sx + 1, sy, fol[2])
    # Red beggar-sect cloth tie fluttering near top of bamboo staff
    c.px(37, 42, red[4])
    c.px(38, 43, red[3])

    # Plump Double-Bulb Golden Wine Gourd (호리병) Resting/Leaning at x=35..40, y=50..59
    c.disc(38, 56, 3, ora[3])       # lower gourd belly
    c.disc(37, 56, 2, yel[4])
    c.px(37, 55, yel[5])            # gourd highlight
    c.hline(36, 39, 53, red[4])     # crimson waist cord
    c.disc(38, 51, 2, ora[4])       # upper gourd bulb
    c.px(37, 51, yel[5])
    c.px(38, 49, red[3])            # red gourd stopper!

    # Stacked Firewood Logs under Right Eave (x=44..55, y=52..59)
    for lx, ly in ((45, 56), (48, 56), (51, 56), (46, 54), (50, 54)):
        c.rect(lx, ly, lx + 2, ly + 1, wd[3])
        c.px(lx, ly, ced[5])        # cut log end ring

    # --------------------------------------------------------------------------
    # Layered Golden-Ochre Straw & Cha Thatched Pitched Roof (y=4..31, 28px = 44% height!)
    # --------------------------------------------------------------------------
    rx0, rx1, y_ridge = 13, 50, 6
    ex0, ex1, y_eave = 3, 60, 30
    for x in range(ex0, ex1 + 1):
        if x < rx0:
            u = (rx0 - x) / float(rx0 - ex0)
            yt = int(round(y_ridge + (y_eave - 3 - y_ridge) * (u ** 0.9)))
        elif x > rx1:
            u = (x - rx1) / float(ex1 - rx1)
            yt = int(round(y_ridge + (y_eave - 3 - y_ridge) * (u ** 0.9)))
        else:
            yt = y_ridge

        # Shaggy irregular straw fringe at bottom eave (y=29..31)
        fringe = 1 if (x * 7) % 5 in (0, 2) else 0
        ye = y_eave + fringe
        sun = 1 if x < 31 else (0 if x < 46 else -1)

        for y in range(yt, ye + 1):
            if y == yt:
                c.px(x, y, kuro[0])
                continue
            # 3 layered thatch bundle tiers (y=14, y=22, y=30)
            tier_step = y in (14, 22) and ((x + y) % 3 != 0)
            h = _tile_hash(x, y // 2, 105)
            if y >= ye - 1:
                col = st_straw[4] if (x % 2 == 0) else cha[3]
            elif tier_step:
                col = cha[2]
            else:
                if h < 45:
                    col = st_straw[5] if sun >= 0 else st_straw[4]
                elif h < 125:
                    col = st_straw[4] if sun >= 0 else st_straw[3]
                elif h < 195:
                    col = cha[6] if sun >= 0 else cha[5]
                else:
                    col = st_straw[2] if sun < 0 else cha[4]
            c.px(x, y, col)
        c.px(x, ye + 1, dw[0])

    # Woven Bundled Thatch Ridge (용마름: x=12..51, y=4..7) with Crossed Wood Rope Ties
    c.hline(12, 51, 4, kuro[0])
    c.hline(12, 51, 5, st_straw[5])
    c.hline(12, 51, 6, cha[5])
    c.hline(13, 50, 7, cha[2])
    for tx in range(16, 49, 6):
        # Crossed rustic straw/wood ridge bindings
        c.vline(tx, 4, 7, wd[2])
        c.px(tx - 1, 5, st_straw[3])
        c.px(tx + 1, 5, st_straw[3])
        c.px(tx, 3, st_straw[4])

    # Rustic green moss patch on shady right slope of thatch
    for mx, my in ((44, 19), (45, 19), (46, 20), (45, 20), (47, 21), (18, 24), (19, 25)):
        c.px(mx, my, moss[3] if (mx + my) % 2 == 0 else moss[4])

    return c


# ==============================================================================
# 6. mu-bld-river-tavern.png (96x80, 6x5, double south door at dx=2..3, dy=4)
# ==============================================================================
def build_river_tavern() -> Canvas:
    """Two-story Jianghu Wine Tower (취선루 주루)."""
    c = Canvas(96, 80)
    kuro = R["kuro"]
    ib = R["ibushi"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    red = R["red"]
    ora = R["orange"]
    yel = R["yellow"]
    wh = R["white"]
    blu = R["blue"]
    teal = R["teal"]
    cha = R["cha"]
    st_straw = R["straw"]
    fol = R["foliage"]
    pav = R["pavement"]
    st = R["stone"]

    # Ground contact shadow & stone tavern plinth (x=6..85, y=69..76)
    c.rect(5, 74, 86, 76, pav[0])
    c.rect(6, 69, 85, 74, kuro[0])
    for y in range(70, 74):
        for x in range(7, 85):
            c.px(x, y, st[5] if y == 70 else (st[4] if (x + y * 3) % 8 != 0 else st[2]))

    # --------------------------------------------------------------------------
    # 1F Festive Tavern Front with Red Pillars & Double Entrance at dx=2..3 (x=32..63)
    # --------------------------------------------------------------------------
    c.rect(8, 52, 83, 69, dw[1])

    # Left Bay (x=11..29, y=54..68): Liquor Serving Counter & Porcelain Wine Flasks
    c.rect(11, 54, 29, 63, dw[0])
    for sy in (58, 62):
        c.hline(12, 28, sy, ced[4])
        for fx in range(14, 28, 4):
            c.rect(fx, sy - 3, fx + 1, sy - 1, wh[6] if fx % 8 == 2 else teal[4])
            c.px(fx, sy - 2, blu[3] if fx % 8 == 2 else teal[5])
            c.px(fx, sy - 4, red[4])
    c.hline(11, 29, 63, fw[5])
    for x in range(11, 30):
        c.vline(x, 64, 68, ced[3] if x % 3 != 0 else wd[2])

    # Double South Entrance across dx=2..3, dy=4 (x=32..63, y=53..78)!
    c.rect(33, 53, 62, 71, dw[0])
    # Festive crimson & gold silk valance + rolled bamboo blind across double doorway (y=53..57)
    for x in range(33, 63):
        c.px(x, 53, yel[4])
        c.vline(x, 54, 56, red[4] if ((x - 33) // 4) % 2 == 0 else red[3])
        c.px(x, 57, yel[5] if x % 2 == 0 else ora[4])
    # Open double carved lattice doors folded back on left (x=33..37) & right (x=58..62)
    c.rect(33, 58, 37, 71, ced[3])
    c.box_outline(33, 58, 37, 71, red[2])
    c.rect(58, 58, 62, 71, ced[3])
    c.box_outline(58, 58, 62, 71, red[2])
    # Warm lit tavern dining hall visible inside double portal (x=38..57, y=58..71)
    c.rect(38, 58, 57, 65, dw[2])
    c.rect(38, 66, 57, 71, fw[2])
    c.hline(38, 57, 66, fw[3])
    # Dining table inside with celadon wine pot & porcelain cups + warm overhead glow
    c.hline(42, 53, 65, fw[5])
    c.vline(43, 66, 70, wd[3])
    c.vline(52, 66, 70, wd[3])
    c.rect(46, 62, 48, 64, teal[4])
    c.px(44, 64, wh[6])
    c.px(51, 64, wh[6])
    c.disc(47, 59, 1, yel[5])

    # Wide Welcoming Flagstone Entrance Steps Spanning dx=2..3, dy=4 (x=32..63, y=72..77)
    _draw_threshold_steps(c, 33, 62, 72)

    # Right Bay (x=66..80, y=54..68): Warm Lit Tavern Window
    c.rect(66, 54, 80, 64, cr[4])
    c.rect(68, 55, 78, 62, dw[1])
    c.box_outline(68, 55, 78, 62, ced[4])
    c.rect(69, 56, 77, 61, ora[3])
    c.px(73, 58, yel[5])
    for lx in (71, 75):
        c.vline(lx, 56, 61, ced[4])
    c.hline(69, 77, 59, ced[4])
    for x in range(66, 81):
        c.vline(x, 65, 68, wd[3] if x % 3 != 0 else wd[1])

    # 1F Bright Vermilion Red Pillars (x=8, 30, 63, 81) with Stone Drum Plinths
    for px in (8, 30, 63, 81):
        for y in range(52, 69):
            c.px(px, y, red[1])
            c.px(px + 1, y, red[4])
            c.px(px + 2, y, red[2])
        c.hline(px, px + 2, 68, yel[4])
        c.hline(px - 1, px + 3, 69, wh[5])

    # Hanging Red Lanterns flanking 1F Double Entrance
    _draw_red_lantern(c, 27, 53, small=True)
    _draw_red_lantern(c, 67, 53, small=True)

    # Stacked Blue-and-White Porcelain Wine Jars (청화백자 술독) Out Front!
    def draw_porcelain_jar(jx: int, jy: int, *, cobalt: bool = True) -> None:
        if cobalt:
            c.disc(jx, jy, 3, wh[4])
            c.disc(jx - 1, jy - 1, 2, wh[6])
            # Blue-and-white cobalt band around belly
            c.hline(jx - 2, jx + 2, jy, blu[3])
            c.px(jx, jy - 1, blu[4])
            c.vline(jx + 3, jy - 1, jy + 1, ib[3])
        else:
            c.disc(jx, jy, 3, cha[3])
            c.disc(jx - 1, jy - 1, 2, cha[5])
        c.hline(jx - 2, jx + 2, jy + 3, kuro[0])
        # Crimson cloth seal cap tied with straw cord
        c.hline(jx - 2, jx + 2, jy - 3, red[4])
        c.hline(jx - 1, jx + 1, jy - 4, red[5])
        c.hline(jx - 2, jx + 2, jy - 2, st_straw[4])

    # Pyramid stack of porcelain wine jars on left (x=10..26, y=65..75) & pair on right
    draw_porcelain_jar(13, 72, cobalt=True)
    draw_porcelain_jar(21, 72, cobalt=True)
    draw_porcelain_jar(17, 67, cobalt=False)  # stacked upper jar!
    draw_porcelain_jar(73, 72, cobalt=True)
    draw_porcelain_jar(80, 73, cobalt=False)

    # --------------------------------------------------------------------------
    # 1F Upturned Kawara Pent Eave Skirt (y=44..52, 9px roof plane)
    # --------------------------------------------------------------------------
    _draw_tiled_roof_3q(
        c,
        rx0=8, rx1=83, y_ridge=44,
        ex0=2, ex1=88, y_eave=51,
        ramp_name="kawara", upturn=3, wing_w=10,
        gabled=False, draw_ridge=False, seed=61,
    )

    # --------------------------------------------------------------------------
    # 2F Vermilion Pillars, Lit Guest Doors & Cedar Upper Balcony (y=25..44)
    # --------------------------------------------------------------------------
    c.rect(10, 25, 81, 43, cr[4])
    # Central 2F plaque under upper eave (abstract golden strokes, zero ASCII)
    c.rect(36, 26, 55, 31, dw[0])
    c.box_outline(36, 26, 55, 31, yel[4])
    for gx in (40, 45, 50):
        c.hline(gx - 1, gx + 1, 28, yel[5])
        c.px(gx, 29, ora[4])

    # 2F Warm Lit Lattice Doors opening onto balcony
    for wx0, wx1 in ((15, 27), (38, 53), (64, 76)):
        y_wtop = 32 if wx0 == 38 else 28
        c.rect(wx0, y_wtop, wx1, 38, dw[1])
        c.box_outline(wx0, y_wtop, wx1, 38, ced[4])
        c.rect(wx0 + 2, y_wtop + 2, wx1 - 2, 37, ora[3])
        c.px((wx0 + wx1) // 2, y_wtop + 3, yel[5])
        for lx in range(wx0 + 3, wx1, 3):
            c.vline(lx, y_wtop + 1, 37, ced[4])

    # 2F Red Pillars
    for px in (10, 31, 58, 79):
        for y in range(25, 43):
            c.px(px, y, red[1])
            c.px(px + 1, y, red[4])
            c.px(px + 2, y, red[2])

    # 2F Carved Cedar Upper Balcony Railing (x=8..83, y=37..43)
    c.hline(8, 83, 37, fw[5])
    c.hline(8, 83, 38, ced[4])
    for rx in range(9, 83):
        if rx % 3 == 0:
            c.vline(rx, 39, 41, ced[5])
        elif rx % 3 == 1:
            c.px(rx, 40, ced[3])
            c.px(rx, 39, dw[0])
            c.px(rx, 41, dw[0])
        else:
            c.vline(rx, 39, 41, dw[0])
    c.hline(8, 83, 42, ced[5])
    c.hline(8, 83, 43, wd[2])

    # Hanging Red Silk Lanterns along 2F Eave
    for lx in (21, 70):
        _draw_red_lantern(c, lx, 25, small=False)

    # --------------------------------------------------------------------------
    # Upper 3/4 Sweeping Kawara Roof (y=3..25, 22px + 9px = 31px = 39% height)
    # --------------------------------------------------------------------------
    _draw_tiled_roof_3q(
        c,
        rx0=17, rx1=74, y_ridge=5,
        ex0=4, ex1=86, y_eave=24,
        ramp_name="kawara", upturn=4, wing_w=12,
        gabled=False, draw_ridge=True, seed=79,
    )

    # --------------------------------------------------------------------------
    # Tall Bamboo Pole & Fluttering Yellow/Red Wine Pennant (주기, abstract strokes!)
    # --------------------------------------------------------------------------
    # Stone pole socket & segmented green bamboo mast on right (x=87..88, y=12..75)
    c.rect(86, 70, 90, 75, st[4])
    c.box_outline(86, 70, 90, 75, kuro[0])
    for y in range(13, 70):
        c.px(88, y, fol[5] if y % 6 != 0 else yel[4])
        c.px(89, y, fol[2])
    c.disc(88, 12, 1, red[4])
    # Horizontal bamboo crossbar (x=76..94, y=15)
    c.hline(76, 94, 15, ced[5])
    c.hline(76, 94, 16, wd[2])
    # Fluttering yellow & red swallowtail wine pennant (x=77..94, y=17..35)
    for y in range(17, 36):
        wave = 1 if (y - 17) % 7 in (2, 3, 4) else 0
        bx0, bx1 = 77 + wave, 93 + wave
        if y >= 32:
            # Swallowtail V-notch at bottom
            notch = y - 31
            for x in range(bx0, bx1 + 1):
                if abs(x - (bx0 + 8)) < notch:
                    continue
                is_border = x in (bx0, bx0 + 1, bx1 - 1, bx1) or abs(x - (bx0 + 8)) == notch
                c.px(x, y, red[3] if is_border else yel[4])
        else:
            for x in range(bx0, bx1 + 1):
                if x in (bx0, bx1):
                    c.px(x, y, red[2])
                elif x in (bx0 + 1, bx1 - 1) or y in (17, 18):
                    c.px(x, y, red[4])
                else:
                    c.px(x, y, yel[5] if (x - bx0) < 8 else yel[4])

    # Abstract calligraphic ink/crimson brush strokes in center of wine pennant (ZERO ASCII!)
    # Evokes traditional brushwork rhythm via stylized asymmetric strokes & dots
    px_base = 83
    c.px(px_base - 2, 21, red[1])
    c.px(px_base - 1, 22, red[1])
    c.px(px_base - 2, 25, red[1])
    c.hline(px_base + 1, px_base + 5, 21, dw[1])
    c.vline(px_base + 3, 21, 23, dw[1])
    c.box_outline(px_base + 1, 24, px_base + 5, 29, dw[1])
    c.hline(px_base + 2, px_base + 4, 26, red[2])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _stage_tmp = tempfile.TemporaryDirectory()
    _stage_dir = Path(_stage_tmp.name)
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("mu-bld-weapon-shop.png", build_weapon_shop, "dx=2, dy=4"),
        ("mu-bld-qianzhuang.png", build_qianzhuang, "dx=2, dy=4"),
        ("mu-bld-silk-shop.png", build_silk_shop, "dx=2, dy=4"),
        ("mu-bld-scholar-home.png", build_scholar_home, "dx=2, dy=4"),
        ("mu-bld-beggar-hut.png", build_beggar_hut, "dx=1, dy=3"),
        ("mu-bld-river-tavern.png", build_river_tavern, "dx=2..3, dy=4"),
    ]

    all_ok = True
    for filename, fn, door_spec in builders:
        canvas = fn()
        out_path = _stage_dir / filename
        canvas.to_image().save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{filename:26s} {rep.width:2d}x{rep.height:<2d} "
            f"door=({door_spec:12s}) "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} ok={rep.ok} [{status}]"
        )
        if not rep.ok:
            all_ok = False

    if not all_ok:
        _stage_tmp.cleanup()
        raise SystemExit(1)
    for _f in _stage_dir.glob('*.png'):
        shutil.copy2(_f, OUT_DIR / _f.name)
    _stage_tmp.cleanup()


if __name__ == "__main__":
    main()
