#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Farm Valley FM01 batch fm01_b02.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b02
Title: 가을·겨울 작물·화훼·허브 정원 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light; Class C flat ground decal)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def apply_soft_outline(self, dark_col: RGBA, y_max: int | None = None) -> None:
        """Wrap opaque silhouette edges with a soft material-colored dark pixel where transparent."""
        ym = self.h - 1 if y_max is None else min(self.h - 1, y_max)
        snap = self.buf[:, :, 3].copy()
        for y in range(0, ym + 1):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = dark_col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. fm-w01-flw-tulip (3x2 = 48x32, Class B)
# Timber-bordered garden bed blooming with bright red, yellow, and pink tulips.
# ---------------------------------------------------------------------------
def _draw_tulip(c: Canvas, cx: int, by: int, kind: str) -> None:
    grn = R["green"]
    fol = R["foliage"]
    if kind == "red":
        c_dark, c_mid, c_lit, c_hi = R["red"][1], R["red"][3], R["red"][4], R["red"][5]
    elif kind == "yellow":
        c_dark, c_mid, c_lit, c_hi = R["cha"][4], R["cha"][6], R["cha"][7], R["yellow"][5]
    else:  # pink
        c_dark, c_mid, c_lit, c_hi = R["pink"][1], R["pink"][3], R["pink"][4], R["pink"][5]

    # Broad curving lance leaves hugging stem base
    c.px(cx - 2, by - 1, fol[2])
    c.px(cx - 2, by - 2, grn[3])
    c.px(cx - 1, by, fol[1])
    c.px(cx - 1, by - 1, grn[4])
    c.px(cx + 1, by, fol[1])
    c.px(cx + 1, by - 1, grn[2])
    c.px(cx + 2, by - 1, fol[2])
    c.px(cx + 2, by - 2, grn[3])

    # Crisp upright stem
    c.vline(cx, by - 3, by, grn[2])
    c.px(cx, by - 2, grn[3])

    # 3-pronged sculpted tulip cup (4px tall x 3..5px wide)
    ty = by - 6
    # Outer cup contour & 3 petal prongs at top
    c.px(cx - 1, ty, c_lit)
    c.px(cx, ty, c_hi)
    c.px(cx + 1, ty, c_mid)
    c.hline(cx - 2, cx + 1, ty + 1, c_mid)
    c.px(cx - 2, ty + 1, c_hi)
    c.px(cx - 1, ty + 1, c_lit)
    c.px(cx + 1, ty + 1, c_dark)
    c.hline(cx - 2, cx + 1, ty + 2, c_mid)
    c.px(cx - 2, ty + 2, c_lit)
    c.px(cx + 1, ty + 2, c_dark)
    # Rounded cup base sitting on calyx
    c.hline(cx - 1, cx, ty + 3, c_dark)
    c.px(cx - 1, ty + 3, c_mid)


def make_flw_tulip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    soi = R["soil"]
    ear = R["earth"]
    grn = R["green"]
    fol = R["foliage"]
    mos = R["moss"]
    stl = R["steel"]

    # Soft bottom-right ground shadow (chamfered corners, non-boxy)
    c.hline(5, 45, 29, soi[0])
    c.hline(6, 44, 30, soi[0])
    c.vline(46, 9, 28, soi[0])

    # Timber raised bed frame (x=2..45, top plane y=6..20, front plank wall y=21..28)
    # Chamfered outer wooden frame with proud 3x3 corner posts
    c.rect(2, 6, 45, 28, wod[0])
    # Clear top-left/top-right 1px outer notch so corner posts read cleanly
    c.px(2, 6, None)
    c.px(45, 6, None)
    c.px(2, 28, None)
    c.px(45, 28, None)

    # Rear timber rail 3/4 top (y=7..8)
    c.hline(5, 42, 7, ced[4])
    c.hline(5, 42, 8, ced[3])
    c.hline(5, 42, 9, wod[1])  # inner soil shadow below rear rail

    # Side timber rails 3/4 top (x=3..4 and x=43..44, y=8..19)
    c.rect(3, 8, 4, 19, ced[5])
    c.vline(4, 8, 19, ced[3])
    c.rect(43, 8, 44, 19, ced[4])
    c.vline(44, 8, 19, ced[2])

    # 4 Square corner timber posts (3x3 end-grain on top!)
    for px0, py0 in ((2, 6), (43, 6), (2, 18), (43, 18)):
        c.rect(px0, py0, px0 + 2, py0 + 2, wod[1])
        c.rect(px0 + 1, py0 + 1, px0 + 1, py0 + 1, ced[5])
        c.px(px0, py0 + 1, ced[4])
        c.px(px0 + 1, py0, ced[6])

    # Rich tilled dark soil interior with 3 gentle raised soil rows (x=5..42, y=10..19)
    c.rect(5, 10, 42, 19, soi[1])
    for ry in (11, 14, 17):
        c.hline(6, 41, ry, soi[2])
        c.hline(7, 40, ry + 1, ear[0])
    for sx, sy, sc in [
        (8, 12, soi[3]), (15, 11, ear[1]), (22, 15, soi[3]), (30, 12, ear[1]),
        (37, 16, soi[3]), (12, 18, ear[1]), (27, 18, soi[3]), (39, 13, soi[2]),
    ]:
        c.px(sx, sy, sc)

    # Front timber coping rail (y=19..20) + 2-plank front elevation (y=21..27)
    c.hline(5, 42, 19, ced[5])
    c.hline(5, 42, 20, ced[6])  # bright sunlit top-front edge
    c.hline(5, 42, 21, wod[1])  # overhang shadow
    # Upper front plank (y=22..24)
    c.rect(5, 22, 42, 24, flw[3])
    c.hline(5, 42, 22, ced[4])
    c.hline(5, 42, 24, wod[1])  # horizontal plank groove
    # Lower front plank (y=25..27)
    c.rect(5, 25, 42, 27, flw[2])
    c.hline(5, 42, 25, flw[3])
    # Front corner post faces (x=2..4 and x=43..45, y=21..27)
    c.rect(3, 21, 4, 27, ced[3])
    c.vline(3, 21, 27, ced[4])
    c.rect(43, 21, 44, 27, wod[3])
    c.vline(44, 21, 27, wod[2])
    # Iron corner joinery pegs & subtle wood grain + damp garden moss at base
    for bx in (4, 43):
        c.px(bx, 23, stl[2])
        c.px(bx, 26, stl[2])
    for jx in (17, 30):
        c.vline(jx, 22, 24, wod[2])
    for mx, my, mc in [(7, 27, mos[2]), (8, 27, mos[3]), (24, 27, mos[2]), (38, 27, mos[3]), (39, 26, mos[2])]:
        c.px(mx, my, mc)

    # Lush basal foliage carpet & 3 staggered rows of blooming tulips (diagonal color ribbons!)
    for fx in range(6, 42, 2):
        c.px(fx, 10, fol[1])
        c.px(fx + 1, 13, fol[1])
        c.px(fx, 17, fol[1])

    # Row 1 (rear, base y=10 -> blooms rise to y=3..4 above rear timber rail!)
    row1 = [(8, "red"), (13, "red"), (19, "yellow"), (24, "yellow"), (30, "pink"), (35, "pink"), (40, "red")]
    for tx, tk in row1:
        _draw_tulip(c, tx, 10, tk)

    # Row 2 (middle, base y=14 -> diagonal color shift)
    row2 = [(7, "pink"), (12, "red"), (17, "red"), (22, "yellow"), (28, "yellow"), (33, "pink"), (39, "pink")]
    for tx, tk in row2:
        _draw_tulip(c, tx, 14, tk)

    # Row 3 (front, base y=18 -> lush foreground blooms + leaves draping over front rim y=19..20)
    row3 = [(9, "pink"), (14, "pink"), (20, "red"), (26, "yellow"), (31, "yellow"), (37, "pink")]
    for tx, tk in row3:
        _draw_tulip(c, tx, 18, tk)
        # Trailing leaf tip overlapping front timber rail
        c.px(tx - 1, 19, grn[3])
        c.px(tx + 1, 19, fol[3])
        if tx % 2 == 0:
            c.px(tx - 1, 20, grn[2])

    # Soft dark botanical outline on upper protruding tulip crowns (y <= 6)
    c.apply_soft_outline(fol[0], y_max=5)
    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-flw-lavend (3x2 = 48x32, Class B)
# Neat parallel rows of vibrant purple lavender spikes framed by pale stone curbs.
# ---------------------------------------------------------------------------
def _draw_lavender_spike(c: Canvas, sx: int, base_y: int, height: int, variant: int) -> None:
    nav = R["navy"]
    pnk = R["pink"]
    rft = R["rooftile"]
    mos = R["moss"]
    mid = R["midori"]
    cwh = R["coolwhite"]

    # Silvery-sage stem & lower leaf pair
    c.px(sx, base_y, mos[2])
    c.px(sx - 1, base_y, mid[3])
    c.px(sx + 1, base_y, mos[1])
    c.px(sx, base_y - 1, mid[4])

    # Tapered upright flower spike (whorled indigo-violet & warm lilac florets)
    top_y = base_y - 1 - height
    for dy in range(height):
        yy = base_y - 2 - dy
        is_top = dy >= height - 2
        if is_top:
            # Pointed fragrant lilac tip
            col_c = pnk[4] if (dy == height - 1 and variant % 2 == 0) else nav[5]
            c.px(sx, yy, col_c)
            if dy == height - 1 and variant == 2:
                c.px(sx, yy, cwh[4])
        else:
            # Whorled 2..3px wide floret cluster
            c.px(sx, yy, nav[4] if dy % 2 == 0 else pnk[2])
            if dy % 2 == 0:
                c.px(sx - 1, yy, nav[5] if variant != 1 else pnk[3])
                c.px(sx + 1, yy, rft[1] if dy == 0 else nav[2])
            else:
                c.px(sx, yy, nav[3])


def make_flw_lavend() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    cwh = R["coolwhite"]
    soi = R["soil"]
    ear = R["earth"]
    mos = R["moss"]
    mid = R["midori"]
    nav = R["navy"]
    rft = R["rooftile"]

    # Rounded contact shadow at bottom-right
    c.hline(6, 44, 29, stn[0])
    c.hline(8, 43, 30, stn[0])
    c.vline(45, 10, 27, stn[0])

    # Rounded-corner pale river-stone curb enclosure (x=2..44, y=7..28)
    c.rect(3, 7, 43, 28, stn[0])
    c.rect(2, 9, 44, 26, stn[0])

    # Rear pale stone cobbles (y=8..9)
    c.hline(4, 42, 8, stn[5])
    c.hline(4, 42, 9, stn[3])
    for jx in range(9, 41, 6):
        c.px(jx, 8, stn[2])
        c.px(jx + 1, 8, cwh[4])

    # Side pale stone curb blocks (x=3..4 and x=42..43, y=9..22)
    for sy in range(9, 22):
        c.px(3, sy, stn[5] if sy % 4 != 0 else stn[2])
        c.px(4, sy, stn[3])
        c.px(42, sy, stn[4] if sy % 4 != 0 else stn[2])
        c.px(43, sy, stn[2])

    # Sandy Mediterranean dark-earth bed interior (x=5..41, y=10..22)
    c.rect(5, 10, 41, 22, soi[1])
    # Furrow troughs between the 3 parallel lavender ridges
    c.hline(5, 41, 13, soi[0])
    c.hline(5, 41, 18, soi[0])
    for gx in range(6, 41, 3):
        c.px(gx, 13, ear[1])
        c.px(gx + 1, 18, ear[0])

    # Front pale stone curb (y=22..27: 2px 3/4 top ledge + 4px dressed vertical cobble faces)
    c.hline(4, 42, 22, stn[5])
    c.hline(4, 42, 23, cwh[4])  # crisp sunlit front top edge of pale stone
    c.rect(4, 24, 42, 27, stn[3])
    c.hline(4, 42, 24, stn[4])
    c.hline(4, 42, 27, flg[1])
    # Rounded corner curb stones at front-left (x=3, y=22..26) & front-right (x=43, y=22..26)
    c.vline(3, 22, 26, stn[4])
    c.vline(43, 22, 26, stn[2])
    # Cobble joints & creeping thyme/moss in stone crevices
    for jx in (10, 17, 24, 31, 38):
        c.vline(jx, 22, 23, stn[3])
        c.vline(jx, 24, 27, stn[1])
        c.vline(jx + 1, 24, 26, stn[5])
    for mx, my, mc in [(6, 27, mos[3]), (16, 27, mos[2]), (25, 27, mos[3]), (37, 26, mos[2]), (38, 27, mos[3])]:
        c.px(mx, my, mc)

    # 3 Neat Parallel Mounded Lavender Rows (rear base=11, mid base=16, front base=21)
    rows_cfg = [
        (11, [5, 6, 5, 6, 5, 6, 5, 6, 5, 6, 5]),  # rear row rises to y=3..4 above curb!
        (16, [5, 5, 6, 5, 6, 5, 6, 5, 6, 5, 5]),  # middle row
        (21, [4, 5, 5, 6, 5, 5, 6, 5, 5, 5, 4]),  # front row overlapping inner curb shadow
    ]
    for r_idx, (by, heights) in enumerate(rows_cfg):
        # Mounded silvery-sage foliage cushion along the row
        c.hline(6, 40, by, mos[2])
        c.hline(7, 39, by - 1, mid[3])
        for fx in range(6, 41, 2):
            c.px(fx, by, mid[4] if (fx + r_idx) % 4 == 0 else mos[1])
            if r_idx == 2 and fx % 4 == 0:
                # Soft sage sprigs brushing onto front stone curb top
                c.px(fx, 22, mos[3])
        # Upright lavender spikes along the row
        xs = list(range(7, 40, 3))
        for i, sx in enumerate(xs):
            h = heights[i % len(heights)]
            _draw_lavender_spike(c, sx, by, h, (i + r_idx) % 3)

    # Soft dark violet outline only around protruding top spikes (y <= 7)
    c.apply_soft_outline(rft[0], y_max=7)
    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-flw-rose (3x2 = 48x32, Class B)
# Lush thorny garden shrub bed bursting with crimson and blush-pink roses.
# ---------------------------------------------------------------------------
def _draw_rose_bloom(c: Canvas, cx: int, cy: int, kind: str, large: bool = True) -> None:
    red = R["red"]
    pnk = R["pink"]
    whi = R["white"]
    fol = R["foliage"]
    if kind == "crimson":
        c0, c1, c2, c3, c4 = red[0], red[1], red[3], red[4], red[5]
    else:
        c0, c1, c2, c3, c4 = pnk[1], pnk[2], pnk[3], pnk[4], whi[5]

    if large:
        # 5x4 sculpted spiral rose blossom with dark calyx pocket underneath
        c.hline(cx - 1, cx + 2, cy + 2, fol[0])
        c.rect(cx - 2, cy - 1, cx + 2, cy + 1, c2)
        c.hline(cx - 1, cx + 1, cy - 2, c3)
        c.hline(cx - 1, cx + 1, cy + 2, c1)
        # Sunlit top-left outer petals
        c.px(cx - 2, cy - 1, c4)
        c.px(cx - 1, cy - 2, c4)
        c.px(cx, cy - 2, c3)
        # Spiral rose heart (swirl contrast!)
        c.px(cx, cy, c0)
        c.px(cx + 1, cy, c3)
        c.px(cx, cy - 1, c4)
        c.px(cx - 1, cy, c3)
        c.px(cx - 1, cy + 1, c2)
        c.px(cx + 2, cy + 1, c1)
    else:
        # 3x3 compact rose / half-open bloom
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, c2)
        c.px(cx - 1, cy - 1, c4)
        c.px(cx, cy - 1, c3)
        c.px(cx, cy, c1)
        c.px(cx + 1, cy + 1, c0)
        c.px(cx - 1, cy + 1, c3)


def make_flw_rose() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    grn = R["green"]
    brk = R["brick"]
    soi = R["soil"]
    wod = R["wood"]
    dkw = R["darkwood"]
    red = R["red"]
    pnk = R["pink"]

    # Curved organic garden bed base & soft contact shadow (y=24..30)
    for x in range(4, 45):
        arc = int(2.2 * (1.0 - ((x - 24.0) / 21.0) ** 2))
        by = 26 + arc  # curves forward to y=28 in center, y=26 at flanks
        c.px(x + 1, by + 1, soi[0])
        if 7 <= x <= 41:
            c.px(x + 1, by + 2, soi[0])

    # Dark bark mulch bed & scalloped terracotta garden brick border
    c.ellipse(24, 23, 20.5, 5.5, soi[1])
    for x in range(4, 44):
        arc = int(2.2 * (1.0 - ((x - 24.0) / 21.0) ** 2))
        by = 25 + arc
        is_joint = (x % 5 == 0)
        # 3/4 brick top face (by-1) + front face (by..by+1) + dark brick base (by+2)
        c.px(x, by - 1, brk[2] if is_joint else brk[5])
        if not is_joint and x % 5 == 1:
            c.px(x, by - 1, brk[6])
        c.px(x, by, brk[1] if is_joint else brk[3])
        c.px(x, by + 1, brk[0] if is_joint else brk[2])
        c.px(x, by + 2, brk[0])

    # Thorny woody rose canes glimpsed under lower canopy above mulch (y=21..25)
    for stem_x in (10, 13, 22, 25, 27, 35, 38):
        c.vline(stem_x, 21, 25, dkw[2])
        c.px(stem_x - 1, 23, wod[3])

    # 3 Billowy overlapping rose bush domes (left, tall center, right) — organic scalloped mound!
    domes = [
        (12.5, 15.5, 10.2, 8.8),
        (24.0, 13.5, 11.8, 10.2),
        (35.5, 15.5, 10.2, 8.8),
    ]
    # Base deep canopy shadow mass
    for cx, cy, rx, ry in domes:
        c.ellipse(cx, cy, rx, ry, fol[1])
    # Scalloped peripheral leaf lobes to break smooth ellipse edges
    lobes = [
        (4, 15, 2.5, 2.5, fol[2]), (7, 10, 3.2, 2.8, fol[3]), (13, 7, 3.8, 2.8, fol[3]),
        (19, 5, 3.8, 2.6, fol[4]), (25, 4, 4.0, 2.6, fol[3]), (31, 6, 3.6, 2.6, fol[3]),
        (37, 9, 3.5, 2.8, fol[2]), (42, 14, 2.8, 2.6, fol[2]), (43, 18, 2.4, 2.2, fol[1]),
        (5, 19, 2.6, 2.2, fol[1]), (10, 21, 3.5, 2.2, fol[1]), (18, 22, 3.8, 2.2, fol[1]),
        (29, 22, 3.8, 2.2, fol[1]), (38, 21, 3.4, 2.2, fol[1]),
    ]
    for lx, ly, lrx, lry, lcol in lobes:
        c.ellipse(lx, ly, lrx, lry, lcol)

    # 3/4 Upper sunlit leaf clusters (y=4..15) vs deeper front leaf wall (y=16..22)
    leaf_tufts = [
        (7, 11, grn[3]), (9, 9, fol[4]), (15, 8, grn[4]), (19, 6, fol[5]), (23, 5, grn[4]),
        (27, 6, fol[4]), (32, 8, grn[3]), (36, 10, fol[4]), (40, 13, grn[2]),
        (6, 15, grn[3]), (12, 14, fol[4]), (17, 12, grn[3]), (24, 11, fol[4]),
        (30, 13, grn[3]), (35, 14, fol[3]), (41, 16, fol[2]),
        (9, 19, grn[2]), (16, 19, fol[2]), (23, 19, grn[2]), (31, 19, fol[2]), (38, 18, grn[1]),
    ]
    for tx, ty, tc in leaf_tufts:
        c.hline(tx - 1, tx + 1, ty, tc)
        c.px(tx, ty - 1, fol[5] if ty < 12 else tc)
        c.hline(tx - 1, tx + 1, ty + 1, fol[0])  # crisp leaf-cluster shadow pocket

    # Soft dark-green botanical silhouette outline around entire shrub canopy (y <= 23)
    c.apply_soft_outline(fol[0], y_max=23)

    # Bursting crimson & blush-pink roses across top plane & front elevation
    roses = [
        # Upper 3/4 canopy blooms
        (14, 8, "crimson", True),
        (22, 6, "pink", True),
        (29, 8, "crimson", True),
        (8, 12, "pink", False),
        (37, 11, "pink", True),
        # Mid-front focal blooms
        (11, 15, "pink", True),
        (19, 13, "crimson", True),
        (26, 14, "pink", True),
        (33, 15, "crimson", True),
        (41, 16, "crimson", False),
        # Lower front skirt blooms
        (7, 18, "crimson", False),
        (15, 19, "crimson", True),
        (23, 19, "pink", False),
        (30, 19, "pink", True),
        (38, 19, "crimson", False),
    ]
    for rx, ry, rkind, rlarge in roses:
        _draw_rose_bloom(c, rx, ry, rkind, rlarge)

    # Pointed unopened rosebuds peeking around canopy perimeter
    buds = [(10, 6, red[4]), (17, 4, pnk[4]), (26, 3, red[4]), (34, 6, pnk[4]), (4, 14, pnk[4]), (43, 13, red[4])]
    for bx, by, bcol in buds:
        c.px(bx, by + 1, grn[3])
        c.px(bx, by, bcol)
        c.px(bx - 1, by + 1, fol[0])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-flw-hydran (2x2 = 32x32, Class B)
# Plump mounding garden hydrangea bush crowned with clustered sky-blue flower globes.
# ---------------------------------------------------------------------------
def _draw_hydrangea_globe(c: Canvas, cx: int, cy: int, rx: float, ry: float, lilac_tint: bool = False) -> None:
    blu = R["blue"]
    gls = R["glass"]
    nav = R["navy"]
    pnk = R["pink"]
    cwh = R["coolwhite"]
    fol = R["foliage"]

    # Deep leaf calyx shadow hugging lower half of flower globe
    c.ellipse(cx + 0.5, cy + 1.2, rx + 0.4, ry + 0.3, fol[0])

    # Base spherical flower mass shaded from top-left daylight to bottom-right shadow
    x0, x1 = max(1, int(cx - rx - 1)), min(c.w - 2, int(cx + rx + 1))
    y0, y1 = max(1, int(cy - ry - 1)), min(c.h - 2, int(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                light = -0.55 * dx - 0.65 * dy
                floret_mod = ((x * 3 + y * 5) % 4 == 0)
                if lilac_tint:
                    if light > 0.38:
                        col = cwh[5] if floret_mod else nav[5]
                    elif light > 0.0:
                        col = pnk[4] if floret_mod else blu[4]
                    elif light > -0.38:
                        col = nav[4] if floret_mod else nav[3]
                    else:
                        col = nav[2]
                else:
                    if light > 0.38:
                        col = cwh[5] if floret_mod else gls[6]
                    elif light > 0.0:
                        col = blu[5] if floret_mod else gls[5]
                    elif light > -0.38:
                        col = blu[4] if floret_mod else blu[3]
                    else:
                        col = blu[2] if not floret_mod else nav[2]
                c.px(x, y, col)

    # Crisp 4-petal tiny hydrangea cross-florets on sunlit crown for unmistakable botanical texture
    for fx, fy in ((cx - 1, cy - 1), (cx + 1, cy), (cx - 2, cy + 1)):
        if 1 <= fx < c.w - 1 and 1 <= fy < c.h - 1:
            hi = pnk[5] if lilac_tint else cwh[5]
            mid = nav[5] if lilac_tint else blu[5]
            ctr = blu[2] if not lilac_tint else nav[2]
            c.px(fx, fy, ctr)
            c.px(fx - 1, fy, hi)
            c.px(fx, fy - 1, hi)
            c.px(fx + 1, fy, mid)
            c.px(fx, fy + 1, mid)


def make_flw_hydran() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    tea = R["teal"]
    soi = R["soil"]
    wod = R["wood"]

    # Soft rounded ground contact shadow
    c.ellipse(17, 27.5, 12.5, 3.0, soi[0])

    # Mulched earth & woody basal hydrangea stems peeking at y=25..28
    c.ellipse(16, 26.5, 10.5, 2.5, soi[1])
    for sx in (12, 15, 17, 20):
        c.vline(sx, 24, 27, wod[2])
        c.px(sx - 1, 26, soi[2])

    # Plump cloud-like broad-leaf hydrangea mound (x=2..29, y=3..26)
    c.ellipse(16, 16, 12.5, 10.2, fol[1])
    # Broad serrated paddle leaves radiating around perimeter
    paddle_leaves = [
        (6, 15, 3.5, 2.5, fol[3]), (5, 19, 3.2, 2.3, fol[2]), (8, 23, 3.8, 2.2, grn[2]),
        (14, 24, 4.0, 2.2, fol[2]), (20, 24, 4.0, 2.2, grn[1]), (25, 21, 3.5, 2.3, fol[1]),
        (27, 16, 3.2, 2.5, fol[2]), (25, 10, 3.4, 2.4, fol[3]), (15, 5, 4.2, 2.2, fol[4]),
        (9, 8, 3.6, 2.4, grn[3]),
    ]
    for lx, ly, lrx, lry, lcol in paddle_leaves:
        c.ellipse(lx, ly, lrx, lry, lcol)

    # Distinct ribbed hydrangea leaf highlights around lower & side skirt
    leaf_ribs = [
        (5, 18, grn[4], fol[4]), (9, 23, grn[3], tea[4]), (14, 24, grn[3], fol[4]),
        (20, 24, fol[3], grn[3]), (25, 21, fol[2], fol[3]), (27, 15, fol[3], tea[3]),
    ]
    for rx, ry, c_blade, c_vein in leaf_ribs:
        c.hline(rx - 1, rx + 1, ry, c_blade)
        c.px(rx, ry, c_vein)
        c.px(rx, ry + 1, c_vein)

    # Soft dark-emerald outline around leafy bush
    c.apply_soft_outline(fol[0], y_max=26)

    # 6 Plump clustered sky-blue & soft periwinkle-lilac hydrangea flower globes!
    globes = [
        (17, 7, 4.3, 3.3, False),   # crown sky-blue globe
        (9, 10, 4.0, 3.2, False),   # upper-left sky-blue globe
        (23, 11, 3.9, 3.1, True),   # upper-right soft lilac-blue globe
        (8, 18, 3.8, 3.0, True),    # front-left periwinkle globe
        (16, 16, 4.5, 3.5, False),  # big focal center-front sky-blue globe
        (23, 18, 3.9, 3.1, False),  # front-right sky-blue globe
    ]
    for gx, gy, grx, gry, glilac in globes:
        _draw_hydrangea_globe(c, gx, gy, grx, gry, glilac)

    # Re-wrap top flower crowns that poke above y=6 with soft dark blue-teal outline
    c.apply_soft_outline(tea[0], y_max=8)
    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-flw-herb (3x2 = 48x32, Class A)
# Raised cedar planter box divided into four quadrants of rosemary, mint, basil, and thyme.
# ---------------------------------------------------------------------------
def make_flw_herb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    soi = R["soil"]
    stl = R["steel"]
    cre = R["cream"]
    tea = R["teal"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mid = R["midori"]
    mos = R["moss"]
    yel = R["yellow"]
    blu = R["blue"]
    pnk = R["pink"]
    whi = R["white"]

    # Ground contact shadow under raised legs & recessed apron gap
    c.hline(4, 45, 29, dkw[0])
    c.hline(5, 44, 30, soi[0])
    c.vline(46, 8, 28, soi[0])
    # Dark recessed shadow beneath raised front apron (between left & right corner legs)
    c.hline(6, 41, 28, dkw[0])

    # Main cedar box silhouette (x=2..45, y=5..27) + corner legs down to y=29
    c.rect(2, 5, 45, 27, wod[0])
    c.rect(2, 27, 5, 29, wod[0])
    c.rect(42, 27, 45, 29, wod[0])

    # Top 3/4 cedar planter rim (y=5..19 -> 15px deep 3/4 top plane!)
    # Rear rim plank (y=6..7)
    c.hline(5, 42, 6, ced[5])
    c.hline(5, 42, 7, ced[3])
    # Left & right side rim planks (x=3..4 and x=43..44, y=7..18)
    c.rect(3, 7, 4, 18, ced[5])
    c.vline(4, 7, 18, ced[3])
    c.rect(43, 7, 44, 18, ced[4])
    c.vline(44, 7, 18, ced[2])

    # 4 Recessed potting-soil quadrants (x=5..22 and x=25..42; y=8..11 and y=14..18)
    c.rect(5, 8, 42, 18, soi[1])
    c.hline(5, 42, 8, soi[0])   # inner rim drop shadow
    c.vline(5, 8, 18, soi[0])
    c.vline(25, 8, 18, soi[0])  # shadow right of center divider
    c.hline(5, 42, 14, soi[0])  # shadow below horizontal divider

    # Cruciform (+) internal cedar divider planks crossing cleanly at center!
    # Vertical divider (x=23..24, y=7..18)
    c.vline(23, 7, 18, ced[5])
    c.vline(24, 7, 18, ced[3])
    # Horizontal divider (x=5..42, y=12..13)
    c.hline(5, 42, 12, ced[5])
    c.hline(5, 42, 13, ced[3])
    # Crisp center cross-lap joint highlight
    c.rect(23, 12, 24, 13, ced[6])
    c.px(24, 13, ced[4])

    # Front coping rail (y=18..19)
    c.hline(5, 42, 18, ced[5])
    c.hline(5, 42, 19, ced[6])

    # 4 Proud 3x3 Cedar Corner Posts (back posts y=4..7, front posts y=17..20 + front leg faces y=21..28)
    for px0, py0 in ((2, 4), (43, 4), (2, 17), (43, 17)):
        c.rect(px0, py0, px0 + 2, py0 + 2, wod[0])
        c.px(px0 + 1, py0 + 1, ced[6])
        c.px(px0, py0 + 1, ced[4])
        c.px(px0 + 1, py0 + 2, ced[5])

    # Front Elevation (y=20..27): 2 tongue-and-groove cedar boards + corner post legs + iron brackets
    c.hline(5, 42, 20, wod[1])  # under-coping lip shadow
    c.rect(6, 21, 41, 23, flw[4])
    c.hline(6, 41, 21, ced[5])
    c.hline(6, 41, 24, wod[1])  # horizontal plank seam
    c.rect(6, 25, 41, 26, flw[3])
    # Vertical center divider tenon joint trace on front apron
    c.vline(23, 21, 26, flw[2])
    c.vline(24, 21, 26, ced[4])
    # Front corner post legs (x=3..4 and x=43..44, y=20..28)
    c.rect(3, 20, 4, 28, ced[4])
    c.vline(4, 20, 28, ced[2])
    c.rect(43, 20, 44, 28, ced[3])
    c.vline(44, 20, 28, wod[2])
    # Blackened wrought-iron corner L-straps & rivets
    for bx in (5, 41):
        c.rect(bx, 21, bx + 1, 22, stl[1])
        c.px(bx, 21, stl[4])
        c.rect(bx, 25, bx + 1, 26, stl[1])
        c.px(bx, 25, stl[4])

    # --- Quadrant 1 (Top-Left: x=6..21, y=2..11): Spiky Upright Rosemary ---
    for rx, rh in ((8, 6), (11, 8), (14, 7), (17, 8), (20, 5)):
        c.vline(rx, 11 - rh + 2, 11, wod[3])  # woody rosemary stem
        for yy in range(11 - rh, 11):
            c.px(rx, yy, tea[3] if yy % 2 == 0 else fol[3])
            if yy % 2 == 0:
                c.px(rx - 1, yy, tea[5])
                c.px(rx + 1, yy, tea[1])
            else:
                c.px(rx - 1, yy, fol[4])
        # Tiny pale blue rosemary blossom dew flecks
        if rh >= 7:
            c.px(rx - 1, 11 - rh + 1, blu[5])
    # White wooden plant label stake in TL soil
    c.vline(6, 8, 10, cre[6])
    c.px(7, 8, cre[4])

    # --- Quadrant 2 (Top-Right: x=26..41, y=4..11): Plump Glossy Sweet Basil ---
    basil_rosettes = [(29, 8), (34, 7), (39, 8), (32, 10), (37, 10)]
    for bx, by in basil_rosettes:
        c.ellipse(bx, by, 2.8, 2.1, grn[2])
        c.rect(bx - 2, by - 1, bx - 1, by, grn[4])
        c.px(bx - 1, by - 1, grn[5])
        c.px(bx + 1, by - 1, fol[5])
        c.px(bx, by, fol[2])
        c.px(bx + 1, by + 1, fol[1])
    # Plant label stake in TR soil
    c.vline(26, 8, 10, cre[6])
    c.px(27, 8, cre[4])

    # --- Quadrant 3 (Bottom-Left: x=6..21, y=13..21): Trailing Serrated Peppermint ---
    mint_clusters = [(8, 16), (12, 15), (16, 16), (20, 15), (10, 17), (15, 17), (19, 17)]
    for mx, my in mint_clusters:
        c.hline(mx - 1, mx + 1, my, lwn[4])
        c.px(mx - 1, my - 1, mid[6])
        c.px(mx, my - 1, lwn[5])
        c.px(mx + 1, my, fol[2])
        c.px(mx, my + 1, fol[1])
    # Trailing mint runners cascading gracefully over the front cedar rim (y=18..21)!
    for tx in (9, 15):
        c.px(tx, 18, lwn[4])
        c.px(tx - 1, 19, lwn[5])
        c.px(tx, 19, fol[3])
        c.px(tx, 20, lwn[4])
        c.px(tx + 1, 20, fol[1])
        c.px(tx, 21, fol[2])
    c.vline(6, 14, 16, cre[6])

    # --- Quadrant 4 (Bottom-Right: x=26..41, y=14..18): Dense Golden-Olive Thyme Mat ---
    c.ellipse(31, 16, 4.5, 2.0, mos[2])
    c.ellipse(37, 16, 4.2, 2.0, mid[3])
    for y in range(14, 18):
        for x in range(27, 42):
            if c.get_a(x, y) == 255 and (x, y) not in ((27, 14),):
                hval = (x * 7 + y * 11) % 7
                if hval == 0:
                    c.px(x, y, pnk[5])  # tiny blush-white thyme blossom
                elif hval == 1:
                    c.px(x, y, whi[6])
                elif hval in (2, 3):
                    c.px(x, y, yel[4] if y <= 15 else mid[5])
                elif hval == 4:
                    c.px(x, y, mid[4])
                else:
                    c.px(x, y, mos[2] if y == 17 else mid[2])
    c.vline(26, 14, 16, cre[6])

    # Outline only protruding rosemary/basil tips above y=5
    c.apply_soft_outline(fol[0], y_max=5)
    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-flw-rice (3x2 = 48x32, Class B)
# Dense swaying golden-yellow ripe rice stalks standing above shallow shimmering paddy water.
# ---------------------------------------------------------------------------
def _draw_rice_clump(c: Canvas, bx: int, by: int, tall: int) -> None:
    cha = R["cha"]
    yel = R["yellow"]
    mid = R["midori"]
    strw = R["straw"]
    gls = R["glass"]

    # Water ripple ring around submerged root crown
    c.px(bx - 2, by, gls[5])
    c.px(bx + 2, by, gls[4])

    # 3 Fanning stalks per rice hill, bending gracefully rightward at the grain-heavy top
    stalk_specs = [
        (-1, tall - 1, 2, cha[5], yel[4]),
        (0, tall + 1, 3, cha[6], yel[5]),
        (1, tall, 4, cha[4], cha[7]),
    ]
    for dx0, h, droop, col_mid, col_tip in stalk_specs:
        for step in range(h):
            yy = by - step
            t = step / max(h - 1, 1)
            # Smooth quadratic rightward bend near top panicle
            bend = int(round(droop * (t ** 2.1)))
            xx = bx + dx0 + bend
            if step <= 2:
                # Wet green-straw lower culm
                c.px(xx, yy, mid[3] if dx0 <= 0 else mid[2])
            elif step <= h // 2:
                # Golden-straw mid stem
                c.px(xx, yy, strw[3] if dx0 == 1 else cha[5])
                if step == 4 and dx0 == -1:
                    # Slender arching flag leaf on left
                    c.px(xx - 1, yy - 1, mid[5])
                    c.px(xx - 2, yy - 2, yel[3])
            else:
                # Heavy beaded golden grain panicle
                c.px(xx, yy, col_tip if step % 2 == 0 else col_mid)
                c.px(xx, yy + 1, cha[3])  # warm amber grain shadow under panicle arch
        # Drooping heavy panicle tip hanging 1..2px down on the right!
        tip_x = bx + dx0 + droop + 1
        tip_y = by - h + 2
        c.px(tip_x, tip_y, col_tip)
        c.px(tip_x + 1, tip_y + 1, yel[4])
        c.px(tip_x, tip_y + 1, cha[3])


def make_flw_rice() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    ear = R["earth"]
    mos = R["moss"]
    gls = R["glass"]
    tea = R["teal"]
    blu = R["blue"]
    cha = R["cha"]
    cwh = R["coolwhite"]

    # Soft bottom-right ground shadow under earthen paddy bund
    c.ellipse(25, 25, 21.5, 5.8, soi[0])

    # Curved earthen paddy bund / levee rim (논두렁, x=2..45, y=15..29)
    c.ellipse(24, 22.5, 21.5, 6.8, ear[0])
    c.ellipse(24, 22.0, 20.5, 6.0, ear[2])
    # Sunlit top rim of earthen levee + grassy bund tufts
    for x in range(5, 43):
        c.px(x, 16, ear[3] if x % 3 != 0 else mos[3])
        if x % 5 == 0:
            c.px(x, 15, mos[4])
    for x in range(7, 41):
        c.px(x, 27, ear[3] if x % 4 != 0 else mos[2])
        c.px(x, 28, soi[1])

    # Shallow flooded shimmering paddy water basin inside the bund (x=5..42, y=17..26)
    c.ellipse(24, 21.8, 18.2, 4.6, tea[1])
    c.ellipse(24, 21.5, 17.0, 4.0, gls[3])
    c.ellipse(22, 21.0, 13.5, 3.0, gls[4])
    # Sparkling sky reflections & horizontal water ripples
    ripples = [
        (9, 21, 12, gls[6]), (16, 24, 20, gls[5]), (26, 20, 30, gls[6]),
        (33, 23, 37, gls[5]), (12, 25, 14, cwh[5]), (28, 25, 31, cwh[5]),
        (20, 22, 22, blu[4]),
    ]
    for rx0, ry, rx1, rcol in ripples:
        c.hline(rx0, rx1, ry, rcol)

    # 2 Dense rows of swaying golden ripe rice hills standing in the shallow water
    rear_clumps = [(8, 19, 15), (14, 18, 16), (20, 18, 16), (26, 18, 15), (32, 18, 16), (38, 19, 14)]
    for bx, by, th in rear_clumps:
        _draw_rice_clump(c, bx, by, th)

    front_clumps = [(10, 24, 15), (16, 24, 16), (22, 25, 16), (28, 25, 15), (34, 24, 15), (39, 24, 13)]
    for bx, by, th in front_clumps:
        _draw_rice_clump(c, bx, by, th)

    # Warm umber-gold soft outline around upper swaying grain panicles (y <= 14)
    c.apply_soft_outline(cha[1], y_max=14)
    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-flw-barley (3x2 = 48x32, Class B)
# Thick sunny patch of tall bearded golden barley and oat sheaves.
# ---------------------------------------------------------------------------
def _draw_barley_ear(c: Canvas, bx: int, by: int, h: int, is_oat: bool = False) -> None:
    cha = R["cha"]
    yel = R["yellow"]
    ora = R["orange"]
    strw = R["straw"]
    cre = R["cream"]

    # Golden dry-field culm leaning rightward with the breeze
    for s in range(h):
        yy = by - s
        xx = bx + (s * 3) // max(h, 1)
        if s < h - 5:
            c.px(xx, yy, cha[3] if (bx + s) % 2 == 0 else strw[3])
            if s == 3 and bx % 4 == 0:
                c.px(xx - 1, yy - 1, strw[4])
        else:
            if is_oat:
                # Delicate airy nodding oat spikelets (twin pale cream-gold bells)
                c.px(xx, yy, strw[4])
                if s % 2 == 0:
                    c.px(xx + 1, yy, yel[5])
                    c.px(xx + 2, yy + 1, cre[6])
                else:
                    c.px(xx - 1, yy, yel[4])
            else:
                # Plump braided chevron barley ear + long sweeping golden awns ("beards")!
                c.px(xx, yy, cha[6] if s % 2 == 0 else yel[4])
                c.px(xx - 1, yy, yel[5] if s % 2 == 0 else cha[7])
                c.px(xx + 1, yy, ora[3] if s % 2 == 0 else cha[4])

    if not is_oat:
        # Signature fine golden barley awns/whiskers sweeping 3..4px up-right!
        tx = bx + 3
        ty = by - h + 1
        c.px(tx, ty - 1, yel[5])
        c.px(tx + 1, ty - 2, cha[7])
        c.px(tx + 2, ty - 3, strw[5])
        c.px(tx + 1, ty - 1, yel[4])
        c.px(tx + 2, ty - 2, yel[5])


def make_flw_barley() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    ear = R["earth"]
    strw = R["straw"]
    cha = R["cha"]
    ora = R["orange"]

    # Dry furrowed upland soil mound & soft bottom-right contact shadow
    c.ellipse(25, 26.5, 21.0, 4.2, soi[0])
    c.ellipse(23.5, 25.5, 20.5, 4.0, soi[2])
    c.ellipse(23.0, 25.0, 19.0, 3.2, ear[2])
    # Scattered fallen golden straw wisps on soil edge
    for wx, wy in ((7, 27), (14, 28), (22, 28), (31, 28), (38, 27)):
        c.hline(wx, wx + 2, wy, strw[4])
        c.px(wx + 1, wy + 1, soi[1])

    # Deep warm amber-brown under-thatch body so the patch reads thick and dense (zero gaps)
    c.ellipse(24, 17, 19.5, 9.5, cha[2])
    c.ellipse(24, 19, 19.0, 7.5, cha[1])

    # 3 Sweeping wind-rippled waves of tall bearded barley & pale oats (back -> mid -> front)
    # Wave 1 (Rear crest: base y=16, rises to y=2..4)
    for idx, bx in enumerate(range(5, 41, 3)):
        h = 12 + (idx % 3)
        _draw_barley_ear(c, bx, 16, h, is_oat=(idx % 4 == 2))

    # Deep furrow wave shadow separating rear & middle sheaves
    for x in range(5, 43):
        wy = 15 + int(1.2 * np.sin(x / 5.0))
        c.px(x, wy, cha[1])
        c.px(x, wy + 1, ora[1])

    # Wave 2 (Middle billowing crest: base y=21)
    for idx, bx in enumerate(range(4, 42, 3)):
        h = 12 + ((idx + 1) % 3)
        _draw_barley_ear(c, bx, 21, h, is_oat=(idx % 4 == 1))

    # Deep warm furrow shadow separating middle & front sheaves
    for x in range(5, 43):
        wy = 21 + int(1.0 * np.cos(x / 4.5))
        c.px(x, wy, cha[1])

    # Wave 3 (Front sunlit sheaves anchored in dry soil ridge: base y=26)
    for idx, bx in enumerate(range(5, 41, 3)):
        h = 11 + (idx % 2)
        _draw_barley_ear(c, bx, 26, h, is_oat=(idx % 5 == 3))

    # Material-colored warm dark-umber soft outline around outer silhouette (leaving fine beards crisp)
    c.apply_soft_outline(cha[1], y_max=25)
    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-flw-turnip (3x2 = 48x32, Class B)
# Cool-season soil rows showing round ivory-and-purple winter turnips.
# ---------------------------------------------------------------------------
def _draw_turnip(c: Canvas, cx: int, cy: int, big: bool = True) -> None:
    whi = R["white"]
    cre = R["cream"]
    kin = R["kinari"]
    rft = R["rooftile"]
    pnk = R["pink"]
    nav = R["navy"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    soi = R["soil"]

    # Leafy winter-green crown arching out from turnip top (before & slightly behind shoulder)
    # Left arching leaf, tall center leaf, right arching leaf
    c.vline(cx, cy - 8, cy - 3, grn[3])
    c.px(cx, cy - 8, grn[4])
    c.px(cx - 1, cy - 7, grn[5])
    c.px(cx + 1, cy - 6, fol[3])
    c.vline(cx, cy - 6, cy - 4, mid[6])  # crisp pale turnip leaf midrib!

    # Left ruffled blade
    c.px(cx - 2, cy - 5, grn[4])
    c.px(cx - 3, cy - 5, grn[5])
    c.px(cx - 4, cy - 4, grn[3])
    c.px(cx - 2, cy - 4, mid[5])
    c.px(cx - 3, cy - 3, fol[2])

    # Right ruffled blade
    c.px(cx + 2, cy - 5, grn[3])
    c.px(cx + 3, cy - 5, fol[4])
    c.px(cx + 4, cy - 4, fol[2])
    c.px(cx + 2, cy - 4, grn[4])
    c.px(cx + 3, cy - 3, fol[1])

    # Dark leaf-collar pocket at crown
    c.hline(cx - 1, cx + 1, cy - 3, fol[0])

    # Plump round ivory-and-purple winter turnip globe (7x5 or 5x4)
    rx = 3 if big else 2
    # Soil cradle shadow around buried bottom half
    c.hline(cx - rx, cx + rx, cy + 2, soi[0])
    c.px(cx, cy + 3, kin[3])  # tiny taproot tip disappearing into furrow!

    # Upper purple-magenta sun-blushed shoulder (cy-2 .. cy-1)
    c.hline(cx - rx + 1, cx + rx - 1, cy - 2, rft[2])
    c.px(cx - rx + 1, cy - 2, pnk[3])  # sunlit rosy-purple shoulder highlight
    c.px(cx, cy - 2, pnk[2])
    c.px(cx + rx - 1, cy - 2, rft[1])
    c.hline(cx - rx, cx + rx, cy - 1, rft[2])
    c.px(cx - rx, cy - 1, pnk[4])
    c.px(cx - rx + 1, cy - 1, pnk[2])
    c.px(cx + rx - 1, cy - 1, nav[2])
    c.px(cx + rx, cy - 1, rft[0])

    # Lower creamy ivory-white belly (cy .. cy+1)
    c.hline(cx - rx, cx + rx, cy, whi[5])
    c.px(cx - rx, cy, whi[6])
    c.px(cx - rx + 1, cy, whi[6])
    c.px(cx + rx - 1, cy, cre[4])
    c.px(cx + rx, cy, kin[1])

    c.hline(cx - rx + 1, cx + rx - 1, cy + 1, cre[5])
    c.px(cx - rx + 1, cy + 1, whi[5])
    c.px(cx + rx - 1, cy + 1, kin[2])


def make_flw_turnip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soi = R["soil"]
    ear = R["earth"]
    fol = R["foliage"]
    mos = R["moss"]

    # Two plump, organically rounded parallel tilled soil ridges in 3/4 view!
    # Contact shadows first
    c.ellipse(24.5, 16.5, 21.5, 4.2, soi[0])
    c.ellipse(24.5, 26.5, 21.5, 4.4, soi[0])

    # Rear soil ridge (y=11..19)
    c.ellipse(24.0, 15.2, 21.0, 4.0, soi[1])
    c.ellipse(23.8, 14.6, 19.8, 3.2, soi[2])
    c.ellipse(23.5, 13.8, 18.0, 2.2, ear[1])

    # Deep central furrow trough between ridges (y=18..20)
    c.hline(4, 43, 19, soi[0])

    # Front soil ridge (y=20..29)
    c.ellipse(24.0, 25.0, 21.2, 4.2, soi[1])
    c.ellipse(23.8, 24.4, 20.0, 3.3, soi[2])
    c.ellipse(23.5, 23.5, 18.2, 2.3, ear[1])

    # Crumbly cool-season soil clods & tiny winter moss pebbles
    for sx, sy, sc in [
        (6, 15, ear[2]), (14, 16, soi[3]), (24, 16, ear[2]), (34, 15, soi[3]), (41, 16, soi[2]),
        (6, 25, ear[2]), (16, 26, soi[3]), (26, 26, ear[2]), (36, 25, soi[3]), (42, 25, mos[2]),
        (13, 28, soi[2]), (29, 28, ear[0]),
    ]:
        c.px(sx, sy, sc)

    # Rear row: 4 plump winter turnips (leaves rise to y=3..10)
    for tx, big in ((9, True), (19, False), (29, True), (39, True)):
        _draw_turnip(c, tx, 13, big=big)

    # Front row: 4 staggered plump winter turnips (overlapping central furrow cleanly in 3/4!)
    for tx, big in ((11, True), (21, True), (31, False), (40, True)):
        _draw_turnip(c, tx, 23, big=big)

    # Soft dark botanical outline on upper protruding turnip leaves (y <= 10)
    c.apply_soft_outline(fol[0], y_max=10)
    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-flw-berry (2x2 = 32x32, Class B)
# Rounded orchard berry bush studded with ripe blue and ruby berries.
# ---------------------------------------------------------------------------
def _draw_blueberry_bunch(c: Canvas, cx: int, cy: int) -> None:
    blu = R["blue"]
    nav = R["navy"]
    cwh = R["coolwhite"]
    fol = R["foliage"]

    # Dark leaf pocket behind bunch
    c.rect(cx - 2, cy - 1, cx + 2, cy + 2, fol[0])
    # 3 clustered plump 2x2 dusty-blue berries
    for bx, by, hi in ((cx - 2, cy, cwh[5]), (cx + 1, cy, blu[5]), (cx - 1, cy + 1, blu[5])):
        c.rect(bx, by, bx + 1, by + 1, blu[3])
        c.px(bx, by, hi)
        c.px(bx + 1, by + 1, nav[1])
        c.px(bx + 1, by, nav[3])


def _draw_raspberry(c: Canvas, cx: int, cy: int) -> None:
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    fol = R["foliage"]

    # Dark leaf pocket + tiny green star calyx on top
    c.rect(cx - 1, cy, cx + 1, cy + 2, fol[0])
    c.px(cx, cy - 1, grn[4])
    # 3x3 ruby drupelet berry cluster
    c.rect(cx - 1, cy, cx + 1, cy + 1, red[3])
    c.px(cx, cy + 2, red[2])
    c.px(cx - 1, cy, pnk[4])     # glossy drupelet highlight
    c.px(cx, cy, red[5])
    c.px(cx - 1, cy + 1, red[4])
    c.px(cx + 1, cy + 1, red[1])


def make_flw_berry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    brk = R["brick"]
    soi = R["soil"]
    wod = R["wood"]
    red = R["red"]
    blu = R["blue"]

    # Soft rounded ground contact shadow
    c.ellipse(17, 27.5, 12.2, 2.8, soi[0])

    # Mulched orchard soil base & woody branched berry canes (y=24..28)
    c.ellipse(16, 26.5, 10.5, 2.3, soi[1])
    for cx_cane, dx_cane in ((11, -1), (15, 0), (18, 0), (21, 1)):
        c.vline(cx_cane, 23, 27, wod[2])
        c.px(cx_cane + dx_cane, 25, wod[4])
    # Two fallen ripe berries resting on soil mulch!
    c.px(9, 27, red[4])
    c.px(22, 27, blu[4])

    # Multi-lobed rounded orchard berry bramble canopy (x=3..28, y=3..25)
    lobes = [
        (16.0, 15.0, 11.8, 9.8, fol[1]),
        (10.0, 12.0, 7.2, 6.8, fol[2]),
        (21.5, 12.5, 7.2, 6.8, fol[2]),
        (16.0, 8.5, 7.5, 5.5, fol[3]),
        (11.0, 19.5, 6.8, 5.2, fol[1]),
        (21.0, 19.5, 6.8, 5.2, fol[1]),
    ]
    for lx, ly, lrx, lry, lcol in lobes:
        c.ellipse(lx, ly, lrx, lry, lcol)

    # Crisp small ovate berry-leaf clusters + warm autumn russet leaf-tip accents
    leaf_clusters = [
        (12, 5, grn[4]), (16, 4, fol[5]), (20, 6, grn[3]),
        (7, 9, grn[4]), (13, 9, fol[4]), (19, 9, mid[5]), (25, 10, fol[3]),
        (5, 14, grn[3]), (11, 14, fol[4]), (16, 13, grn[4]), (22, 14, fol[3]), (27, 15, fol[2]),
        (7, 19, grn[2]), (14, 19, fol[3]), (19, 19, grn[2]), (25, 19, fol[2]),
        (10, 23, fol[2]), (16, 23, grn[2]), (22, 23, fol[1]),
    ]
    for tx, ty, tcol in leaf_clusters:
        c.hline(tx - 1, tx + 1, ty, tcol)
        c.px(tx, ty - 1, fol[5] if ty <= 10 else tcol)
        c.hline(tx - 1, tx + 1, ty + 1, fol[0])
    # Subtle orchard russet-tipped blueberry leaves
    for ax, ay in ((9, 7), (23, 8), (6, 16), (26, 13)):
        c.px(ax, ay, brk[4])

    # Soft dark-green material outline around shrub canopy
    c.apply_soft_outline(fol[0], y_max=25)

    # Rich jewel-like Blueberry bunches & Ruby Raspberries across 3/4 crown & front skirt!
    blueberries = [(10, 8), (19, 7), (7, 15), (16, 15), (24, 15), (12, 21)]
    for bx, by in blueberries:
        _draw_blueberry_bunch(c, bx, by)

    raspberries = [(14, 7), (23, 10), (12, 12), (20, 12), (9, 19), (19, 20), (24, 20)]
    for rx, ry in raspberries:
        _draw_raspberry(c, rx, ry)

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-flw-petal (2x2 = 32x32, Class C, decal=True)
# Walkable meadow decal of tiny white clover blossoms and fallen pastel petals.
# ---------------------------------------------------------------------------
def _draw_trefoil_clover(c: Canvas, cx: int, cy: int, four_leaf: bool = False) -> None:
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]
    mid = R["midori"]

    # Flat ground-hugging 1px underside contact shadow (no vertical wall!)
    c.px_if_empty(cx, cy + 2, fol[0])
    c.px_if_empty(cx - 2, cy + 1, fol[0])
    c.px_if_empty(cx + 2, cy + 1, fol[0])

    # Top leaflet
    c.hline(cx - 1, cx, cy - 2, grn[4])
    c.px(cx, cy - 1, mid[6])  # pale V-chevron mark on clover leaflet
    # Left leaflet
    c.rect(cx - 2, cy - 1, cx - 1, cy, lwn[4])
    c.px(cx - 2, cy - 1, grn[5])
    # Right leaflet
    c.rect(cx + 1, cy - 1, cx + 2, cy, fol[3])
    c.px(cx + 1, cy - 1, lwn[4])
    # Center stem hub
    c.px(cx, cy, fol[1])
    if four_leaf:
        # Lucky 4th bottom leaflet!
        c.hline(cx, cx + 1, cy + 1, grn[4])
    else:
        c.px(cx + 1, cy + 1, fol[2])


def _draw_clover_blossom(c: Canvas, cx: int, cy: int) -> None:
    whi = R["white"]
    cre = R["cream"]
    pnk = R["pink"]
    grn = R["green"]
    fol = R["foliage"]

    # Tiny 3x3 round fluffy white-and-blush clover flower head resting low on clover mat
    c.px(cx, cy + 2, grn[2])
    c.px_if_empty(cx + 1, cy + 2, fol[0])
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, whi[5])
    c.px(cx - 1, cy - 1, whi[6])
    c.px(cx, cy - 1, whi[6])
    c.px(cx + 1, cy, cre[4])
    c.px(cx - 1, cy + 1, pnk[5])  # soft blush-pink lower florets typical of white clover!
    c.px(cx, cy + 1, pnk[4])
    c.px(cx + 1, cy + 1, cre[2])


def make_flw_petal() -> Canvas:
    c = Canvas(2, 2)  # 32x32, Class C flat walkable meadow decal
    pnk = R["pink"]
    whi = R["white"]
    yel = R["yellow"]
    cha = R["cha"]
    blu = R["blue"]
    nav = R["navy"]

    # 4 Natural scattered flat clover mats (ample transparent ground around & between islands!)
    clover_mats = [
        # Upper-left shamrock island
        [(6, 7, False), (10, 8, False), (8, 10, False)],
        # Upper-right small clover tuft
        [(23, 7, False), (26, 9, False)],
        # Lower-left lucky 4-leaf clover island
        [(7, 22, False), (11, 23, True), (9, 25, False)],
        # Lower-right clover mat
        [(22, 22, False), (26, 23, False), (24, 25, False)],
    ]
    for mat in clover_mats:
        for lx, ly, is_four in mat:
            _draw_trefoil_clover(c, lx, ly, four_leaf=is_four)

    # 6 Tiny white clover pom-pom blossoms nestled on the clover mats
    for bx, by in ((8, 6), (11, 10), (25, 6), (8, 20), (12, 25), (24, 21)):
        _draw_clover_blossom(c, bx, by)

    # Breeze-drifted fallen pastel petals curving organically across the transparent meadow tile
    # Blush-pink rose/cherry crescent petals (2..3px curved shapes, 2-tone shaded)
    pink_petals = [
        [(3, 3, pnk[5]), (4, 3, pnk[4]), (4, 4, pnk[3])],
        [(15, 5, whi[6]), (16, 5, pnk[5]), (16, 6, pnk[3])],
        [(13, 13, pnk[5]), (14, 14, pnk[4]), (15, 14, pnk[3])],
        [(19, 15, pnk[5]), (20, 15, pnk[3])],
        [(4, 16, whi[6]), (5, 16, pnk[4]), (5, 17, pnk[3])],
        [(16, 26, pnk[5]), (17, 26, pnk[4]), (18, 27, pnk[2])],
        [(28, 16, pnk[5]), (29, 17, pnk[4])],
    ]
    for grp in pink_petals:
        for px_x, px_y, pcol in grp:
            c.px(px_x, px_y, pcol)

    # Sunny butter-yellow petals
    yellow_petals = [
        [(18, 9, yel[5]), (19, 9, cha[7])],
        [(11, 16, yel[5]), (12, 17, yel[4])],
        [(21, 18, yel[5]), (22, 18, cha[7]), (22, 19, cha[6])],
        [(15, 21, yel[5]), (16, 21, yel[4])],
    ]
    for grp in yellow_petals:
        for px_x, px_y, pcol in grp:
            c.px(px_x, px_y, pcol)

    # Sky-blue & soft lilac hydrangea/lavender fallen florets
    cool_petals = [
        [(13, 8, blu[5]), (14, 8, blu[4])],
        [(20, 12, nav[5]), (21, 12, nav[4])],
        [(17, 17, blu[5]), (18, 18, blu[3])],
        [(28, 27, nav[5]), (29, 27, nav[4])],
    ]
    for grp in cool_petals:
        for px_x, px_y, pcol in grp:
            c.px(px_x, px_y, pcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-flw-tulip", 3, 2, "Class B", make_flw_tulip),
    ("fm-w01-flw-lavend", 3, 2, "Class B", make_flw_lavend),
    ("fm-w01-flw-rose", 3, 2, "Class B", make_flw_rose),
    ("fm-w01-flw-hydran", 2, 2, "Class B", make_flw_hydran),
    ("fm-w01-flw-herb", 3, 2, "Class A", make_flw_herb),
    ("fm-w01-flw-rice", 3, 2, "Class B", make_flw_rice),
    ("fm-w01-flw-barley", 3, 2, "Class B", make_flw_barley),
    ("fm-w01-flw-turnip", 3, 2, "Class B", make_flw_turnip),
    ("fm-w01-flw-berry", 2, 2, "Class B", make_flw_berry),
    ("fm-w01-flw-petal", 2, 2, "Class C (decal)", make_flw_petal),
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
    cell_w, cell_h = 280, 250
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley - Batch fm01_b02 Autumn/Winter Crops, Flowers & Herb Garden (4x QA + 1x | farm-valley.json)",
        fill=(228, 235, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 38, 49, 255), outline=(58, 68, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (168 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 63, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 96, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 52, 64, 255), outline=(88, 100, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
