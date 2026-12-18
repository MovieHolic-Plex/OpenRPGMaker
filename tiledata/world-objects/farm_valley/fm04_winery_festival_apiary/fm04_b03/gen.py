#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for FM04 batch fm04_b03.

World: farm_valley
Collection: fm04_winery_festival_apiary / Batch: fm04_b03
Title: 양봉장·허브 정원·연못 오리집·꽃 온실·정원 휴게 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (strictly locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view, warm top-left daylight.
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "farm-valley.json"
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
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Pixel-art canvas locked strictly to palette RGBA tuples."""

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def fill_cedar_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cedar",
    vertical: bool = False,
    bias: int = 0,
) -> None:
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round((n - 2) - (0.6 * fx + 0.8 * fy) * 1.5)) + bias
            if vertical:
                if (x - x0) > 0 and (x - x0) % 3 == 0:
                    idx -= 1
            else:
                if (y - y0) > 0 and (y - y0) % 3 == 0:
                    idx -= 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def draw_serrated_foliage_lobes(
    c: Canvas,
    lobes: list[tuple[int, int, int, int]],
    *,
    clip_y_max: int = 62,
) -> None:
    """Sculpt clustered irregular multi-lobed serrated organic foliage (ZERO smooth ovals)."""
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]

    # Paint lobe-by-lobe back-to-front so deep inter-lobe shadow pockets separate every leaf cluster!
    for idx, (cx, cy, rx, ry) in enumerate(lobes):
        pts: set[tuple[int, int]] = set()
        for dy in range(-ry - 2, ry + 3):
            for dx in range(-rx - 2, rx + 3):
                x, y = cx + dx, cy + dy
                if not (1 <= x <= c.w - 2 and 1 <= y <= clip_y_max):
                    continue
                # Jagged serrated cherry-leaf boundary modulation
                ang_tooth = ((dx * 13 + dy * 9 + idx * 7) % 7) - 3
                notch = 0.17 * ang_tooth - 0.09 * ((abs(dx * 3) + abs(dy * 5)) % 2)
                dist = (dx * dx) / max(1.0, float(rx * rx)) + (dy * dy) / max(1.0, float(ry * ry))
                if dist <= 1.0 + notch:
                    pts.add((x, y))
        # Asymmetric serrated leaf tips jutting beyond puff contour
        for tdx, tdy in (
            (-rx - 1, -1),
            (-rx + 1, -ry - 1),
            (1, -ry - 1),
            (rx + 1, 0),
            (rx - 1, ry + 1),
            (-rx, ry),
            (-1, ry + 1),
        ):
            tx, ty = cx + tdx, cy + tdy
            if 1 <= tx <= c.w - 2 and 1 <= ty <= clip_y_max:
                pts.add((tx, ty))

        for x, y in pts:
            up = (x, y - 1) in pts
            dn = (x, y + 1) in pts
            lf = (x - 1, y) in pts
            rt_n = (x + 1, y) in pts
            light = (cx - x) * 0.85 + (cy - y) * 1.35
            tex = (x * 5 + y * 7 + idx) % 5

            if not dn and up:
                # Deep leaf-cluster underside shadow crease separating overlapping boughs!
                col = fl[0] if tex in (0, 2) else fl[1]
            elif not rt_n and y >= cy:
                col = fl[1] if tex != 1 else fl[2]
            elif not up and x <= cx + 1:
                col = gr[5] if tex in (0, 3) else fl[5]
            elif not lf and y <= cy + 1:
                col = gr[4] if tex != 2 else gr[5]
            elif light >= 2.0:
                col = gr[5] if tex == 0 else (fl[5] if tex in (1, 2) else gr[4])
            elif light >= 0.3:
                col = fl[4] if tex != 3 else gr[3]
            elif light >= -1.4:
                col = fl[3] if tex != 1 else md[3]
            else:
                col = fl[1] if tex != 4 else fl[2]
            c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. fm-w04-api-hve (3x2 = 48x32, Class B)
# Three charming painted pastel-blue, cream, and yellow wooden farm beehives beside golden honey pots
# ---------------------------------------------------------------------------
def make_api_hve() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    bl = R["blue"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    ak = R["aka"]
    st = R["stone"]

    def draw_beehive(x0: int, y_top: int, ramp_body: list[RGBA], roof_col: RGBA, roof_hi: RGBA) -> None:
        # Timber hive stand legs & bottom flight-board landing lip
        c.rect(x0 + 1, 25, x0 + 2, 28, wd[3])
        c.rect(x0 + 8, 25, x0 + 9, 28, wd[3])
        c.rect(x0, 24, x0 + 10, 25, cd[5])  # landing board
        # Stacked 3-tier Langstroth wooden super boxes (width 11px: x0..x0+10)
        tiers_y = [(y_top + 4, y_top + 7), (y_top + 8, y_top + 11), (y_top + 12, 23)]
        for ty0, ty1 in tiers_y:
            c.rect(x0 + 1, ty0, x0 + 9, ty1, ramp_body[4])
            c.vline(x0 + 1, ty0, ty1, ramp_body[5])
            c.vline(x0 + 9, ty0, ty1, ramp_body[3])
            c.hline(x0 + 1, x0 + 9, ty1, ramp_body[2])  # super seam shadow
            # Recessed hand-grip cleat in center of super box
            c.hline(x0 + 4, x0 + 6, ty0 + 1, ramp_body[2])
        # Dark bee entry slot above landing board
        c.hline(x0 + 3, x0 + 7, 23, dw[1])
        # 3/4 Pitched Gabled Metal-Capped Hive Roof (y_top..y_top+4)
        c.poly([(x0 + 5, y_top), (x0 + 11, y_top + 4), (x0 - 1, y_top + 4)], roof_col)
        c.line(x0 - 1, y_top + 4, x0 + 5, y_top, roof_hi)
        c.hline(x0, x0 + 10, y_top + 4, ramp_body[5])

    # Three staggered beehives: Pastel Blue (left), Crisp Cream (center-back, taller), Sunny Yellow (right)
    draw_beehive(4, 9, bl, R["steel"][4], R["steel"][6])
    draw_beehive(17, 6, wh, cd[5], cd[6])
    draw_beehive(30, 10, yl, R["rooftile"][3], R["rooftile"][5])

    # Two plump ceramic & glass golden honey pots with wooden dipper at bottom-right (x=39..45, y=20..28)
    # Pot 1 (front right)
    c.rect(40, 22, 44, 27, ak[5])
    c.vline(41, 22, 27, yl[5])
    c.hline(40, 44, 21, ch[6])  # cork/cloth lid
    c.hline(41, 43, 24, cr[6])  # cream honey label
    # Dripping golden honey rim
    c.px(41, 22, yl[5])
    c.px(42, 23, yl[5])

    # Tiny striped honeybees hovering around hive entrances!
    for bx, by in ((9, 21), (22, 16), (26, 20), (35, 19)):
        c.px(bx, by, yl[5])
        c.px(bx + 1, by, dw[2])
        c.px(bx, by - 1, wh[6])  # tiny translucent wing glint

    c.shadow_under(4, 45, 28, 29, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 2. fm-w04-api-ext (2x2 = 32x32, Class B)
# Cylindrical tin-and-wood hand-crank honey extractor drum dripping golden honey into a jar
# ---------------------------------------------------------------------------
def make_api_ext() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    st = R["steel"]
    kr = R["kuro"]
    yl = R["yellow"]
    ak = R["aka"]
    wh = R["white"]
    gl = R["glass"]

    # Three sturdy splayed cedar legs bolted to stainless/tin drum (y=18..29)
    c.rect(6, 18, 8, 28, wd[3])
    c.vline(6, 18, 28, cd[5])
    c.rect(21, 18, 23, 28, wd[3])
    c.vline(21, 18, 28, cd[4])
    c.rect(13, 23, 15, 27, dw[3])  # rear leg

    # Brushed Tin / Galvanized Steel Cylindrical Extractor Drum (x=7..22, y=8..23)
    c.ellipse(14.5, 22.5, 7.8, 2.6, st[2])
    for x in range(7, 23):
        rel = (x - 7) / 15.0
        if rel < 0.18:
            col = st[4]
        elif rel < 0.42:
            col = st[6]  # crisp cylindrical metallic specular band!
        elif rel < 0.72:
            col = st[4]
        else:
            col = st[2]
        c.vline(x, 8, 22, col)
    # Embossed horizontal stiffening ribs around tin drum
    for ry in (13, 18):
        c.hline(7, 22, ry, st[3])
        c.hline(8, 16, ry - 1, st[5])

    # 3/4 Top Rim of Drum + Golden Honeycomb Frame Rotor Visible Inside + Iron Gear Crossbar!
    c.ellipse(14.5, 8.0, 7.8, 3.0, st[5])
    c.ellipse(14.5, 8.2, 6.6, 2.1, ch[4])
    # Golden honeycomb frames spinning inside top opening
    c.hline(10, 19, 8, yl[5])
    c.hline(11, 18, 9, ak[6])
    # Cast-iron bevel gear bridge & red-wood grip hand crank on top right (y=3..9)
    c.hline(6, 23, 7, kr[3])
    c.rect(13, 5, 16, 8, kr[2])
    c.px(14, 5, st[5])
    # Hand crank arm rising right
    c.line(16, 6, 22, 3, st[4])
    c.rect(22, 2, 25, 4, ch[6])  # wooden crank handle

    # Brass honey-gate spigot at bottom-right of drum + golden honey stream into glass jar! (x=18..27, y=20..29)
    c.rect(19, 21, 21, 22, yl[4])
    c.px(20, 20, yl[5])
    # Glass honey collection jar sitting below spout (x=19..24, y=24..29)
    c.rect(19, 24, 24, 28, gl[5])
    c.rect(20, 26, 23, 28, yl[5])  # pooling golden honey inside jar!
    c.hline(20, 23, 25, ak[6])
    c.px(19, 25, wh[6])
    # Gleaming golden honey thread dripping from brass gate into jar
    c.vline(21, 22, 25, yl[5])

    c.shadow_under(6, 25, 28, 30, R["stone"][1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 3. fm-w04-api-flw (3x2 = 48x32, Class B)
# Raised timber garden bed blooming tall golden sunflowers and fragrant purple lavender spikes
# ---------------------------------------------------------------------------
def make_api_flw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    sl = R["soil"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    yl = R["yellow"]
    ak = R["aka"]
    nv = R["navy"]
    pk = R["pink"]
    st = R["stone"]

    # 3/4 Raised Cedar Timber Planter Box (x=3..44, y=16..29)
    # Front log-lap cedar boards & dovetail corner posts
    fill_cedar_plane(c, 4, 21, 43, 28, tone="cedar", bias=0)
    c.hline(4, 43, 24, wd[3])
    c.hline(4, 43, 28, dw[2])
    for cx_p in (3, 42):
        c.rect(cx_p, 19, cx_p + 2, 29, wd[4])
        c.vline(cx_p, 19, 29, cd[6])
    # Top 3/4 planter rim & dark loamy garden soil bed (y=16..21)
    c.rect(4, 16, 43, 20, cd[5])
    for y in range(17, 21):
        for x in range(6, 42):
            c.px(x, y, sl[1] if (x * 3 + y * 5) % 3 == 0 else sl[2])

    # Lush serrated green foliage cushion covering planter bed (left sunflowers, right lavender)
    for x in range(6, 25):
        top_l = 14 - ((x * 5) % 3)
        for y in range(top_l, 20):
            c.px(x, y, gr[4] if (x + y) % 3 == 0 else fl[3])
    for x in range(25, 42):
        top_l = 15 - ((x * 3) % 2)
        for y in range(top_l, 20):
            c.px(x, y, md[4] if (x + y) % 2 == 0 else md[3])  # silvery-sage lavender foliage!

    # Left half: 4 Tall Sunlit Golden Sunflowers with serrated broad leaves & dark seed discs! (x=7..24, y=2..19)
    sunflowers = [(9, 7, 3), (15, 4, 3), (21, 8, 3), (13, 12, 2)]
    for scx, scy, sr in sunflowers:
        # Sturdy green stalk + jagged side leaves
        c.vline(scx, scy + 2, 18, fl[3])
        c.px(scx - 1, scy + 5, gr[4])
        c.px(scx - 2, scy + 5, gr[5])
        c.px(scx + 1, scy + 6, fl[4])
        # Radiating golden sunflower petal ring (pointed irregular petals, not a solid blob)
        for dy in range(-sr, sr + 1):
            for dx in range(-sr, sr + 1):
                adx, ady = abs(dx), abs(dy)
                if adx + ady <= sr + 1 and max(adx, ady) <= sr:
                    if adx == sr and ady == sr:
                        continue
                    pcol = yl[5] if (dx + dy <= 0) else ak[6]
                    c.px(scx + dx, scy + dy, pcol)
        # Rich dark brown roasted-seed center disc
        c.rect(scx - 1, scy - 1, scx + 1 if sr >= 3 else scx, scy + (1 if sr >= 3 else 0), dw[3])
        c.px(scx, scy, ch[3])

    # Right half: Fragrant Upright Purple Lavender Flower Spikes! (x=26..41, y=5..18)
    spikes = [27, 29, 31, 33, 35, 37, 39, 41]
    for idx, lx in enumerate(spikes):
        top_y = 6 + (idx % 3) * 2
        c.vline(lx, top_y + 4, 18, md[3])
        # Segmented whorled purple-lavender florets along spike
        for fy in range(top_y, top_y + 6):
            if (fy + idx) % 2 == 0:
                c.px(lx, fy, nv[5] if fy <= top_y + 2 else nv[4])
                if fy in (top_y + 1, top_y + 3):
                    c.px(lx - 1 if idx % 2 == 0 else lx + 1, fy, pk[2] if fy % 2 == 0 else nv[3])
            else:
                c.px(lx, fy, nv[3])

    c.shadow_under(3, 44, 29, 30, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 4. fm-w04-api-dck (2x2 = 32x32, Class B)
# Cute shingled cedar floating-edge pond duck house with tiny slatted ramp and white duck
# ---------------------------------------------------------------------------
def make_api_dck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    rt = R["rooftile"]
    wh = R["white"]
    ak = R["aka"]
    yl = R["yellow"]
    fl = R["foliage"]
    st = R["stone"]

    # Floating cedar timber raft deck base (x=3..26, y=21..27)
    fill_cedar_plane(c, 3, 21, 26, 26, tone="wood", bias=1)
    c.hline(3, 26, 21, cd[5])
    c.hline(3, 26, 26, dw[2])

    # Cozy Cedar Duck Cabin Walls (x=5..23, y=12..23)
    fill_cedar_plane(c, 5, 12, 23, 22, tone="cedar", vertical=True, bias=1)
    # Arched dark cozy duck doorway on front left-center (x=9..14, y=15..22)
    c.rect(9, 16, 14, 22, dw[1])
    c.hline(10, 13, 15, dw[1])
    c.hline(10, 13, 14, wd[4])  # arched wood lintel
    # Cute heart/round ventilation window on right cabin wall
    c.rect(18, 16, 20, 18, dw[1])
    c.frame(17, 15, 21, 19, cd[6])

    # 3/4 Pitched Shingled Cottage Roof overhanging cabin (x=3..25, y=3..13)
    # Left/front sunlit roof slope + gable peak at x=12
    c.poly([(12, 3), (24, 3), (26, 12), (14, 12)], rt[2])  # right receding slope
    for ry in range(4, 12):
        for rx in range(13, 26):
            if c.buf[ry, rx, 3] == 255 and ry % 2 == 0:
                c.px(rx, ry, rt[3] if rx < 20 else rt[1])
    # Front gable triangle face over doorway (x=3..19, y=3..12)
    c.poly([(11, 3), (19, 12), (3, 12)], cd[4])
    # Thick overlapping roof eaves
    c.line(3, 12, 11, 3, rt[5])
    c.line(4, 12, 11, 4, rt[4])
    c.line(11, 3, 19, 12, rt[3])
    c.line(11, 4, 18, 12, rt[2])
    c.hline(14, 26, 12, rt[4])

    # Slatted Mini Wooden Duck Ramp descending forward-left from doorway (x=6..15, y=22..29)
    c.poly([(9, 22), (14, 22), (12, 29), (6, 29)], ch[5])
    for ry_s in (23, 25, 27, 29):
        c.hline(7, 13, ry_s, cd[6])

    # Plump Cute White Farm Duck waddling beside ramp on right! (x=21..28, y=21..28)
    # Tail & plump body
    c.ellipse(24.5, 25.5, 3.2, 2.0, wh[5])
    c.px(22, 24, wh[6])
    c.px(21, 24, wh[6])  # upturned duck tail feather!
    # Head & orange duck bill facing right
    c.rect(25, 21, 27, 23, wh[6])
    c.px(26, 22, dw[1])   # bright beady eye
    c.hline(28, 29, 22, ak[6])  # orange duck bill!
    c.px(24, 28, ak[5])   # orange webbed foot
    c.px(26, 28, ak[5])

    # Small tuft of green pond reeds at left corner (x=3..5, y=17..24)
    c.vline(3, 18, 24, fl[4])
    c.vline(4, 16, 24, R["green"][4])
    c.vline(4, 16, 17, ch[3])  # tiny cattail head!

    c.shadow_under(3, 28, 28, 30, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 5. fm-w04-api-swg (3x3 = 48x48, Class B)
# Charming white-painted wooden garden A-frame swing bench entwined with pink climbing roses
# ---------------------------------------------------------------------------
def make_api_swg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    fl = R["foliage"]
    gr = R["green"]
    pk = R["pink"]
    rd = R["red"]

    # Rear legs of white-painted wooden A-frame swing stand (y=9..41)
    c.line(9, 8, 13, 41, cw[2])
    c.line(10, 8, 14, 41, cw[1])
    c.line(38, 8, 42, 41, cw[2])
    c.line(37, 8, 41, 41, cw[1])

    # Hanging galvanized steel swing chains descending from top crossbar to bench armrests
    for cx_c in (14, 33):
        for cy_c in range(10, 27):
            c.px(cx_c, cy_c, st[5] if cy_c % 2 == 0 else st[3])

    # Suspended 2-Seater Slatted White Wooden Garden Swing Bench (x=13..34, y=20..34)
    # Slatted backrest (y=20..27)
    c.rect(14, 20, 33, 21, wh[6])
    for sx in range(15, 33, 2):
        c.vline(sx, 21, 27, wh[5] if sx < 26 else wh[4])
    c.rect(14, 27, 33, 28, wh[4])
    # 3/4 Slatted bench seat plane projecting forward (y=28..32) + curved front apron (y=33)
    c.rect(13, 28, 34, 31, wh[6])
    c.hline(13, 34, 30, cw[3])
    c.hline(13, 34, 32, wh[4])
    c.hline(13, 34, 33, cw[2])
    # Cozy pastel-pink throw pillow resting on left corner of swing bench!
    c.rect(16, 25, 20, 29, pk[4])
    c.hline(16, 20, 25, pk[5])
    # White armrests on left & right of suspended seat
    c.rect(13, 25, 15, 31, wh[5])
    c.rect(32, 25, 34, 31, wh[4])

    # Front legs of White A-Frame Swing Stand & Top Pergola Crossbeam (x=4..43, y=5..44)
    c.line(9, 8, 5, 44, wh[6])
    c.line(10, 8, 6, 44, wh[4])
    c.line(38, 8, 42, 44, wh[5])
    c.line(37, 8, 41, 44, cw[3])
    # Side A-frame cross braces
    c.hline(7, 12, 28, wh[4])
    c.hline(36, 41, 28, cw[3])
    # Overhead white pergola top beam with notched rafter ends (x=4..43, y=5..9)
    c.rect(4, 6, 43, 8, wh[6])
    c.hline(4, 43, 8, cw[3])
    for rx in range(7, 42, 5):
        c.rect(rx, 4, rx + 1, 9, wh[5])

    # Clustered irregular serrated climbing rose foliage + blooming pink & crimson roses!
    rose_foliage = [
        (9, 8, 4, 3),
        (16, 7, 4, 2),
        (32, 7, 4, 2),
        (38, 8, 4, 3),
        (8, 14, 3, 4),
        (7, 21, 3, 3),
        (39, 15, 3, 4),
        (40, 22, 3, 3),
    ]
    draw_serrated_foliage_lobes(c, rose_foliage, clip_y_max=36)

    # Blooming multi-petal pink & rose-red blossoms nestled in climbing vines!
    roses = [
        (8, 8, True), (13, 7, False), (18, 7, True),
        (31, 7, True), (36, 8, False), (40, 11, True),
        (7, 15, False), (8, 21, True), (39, 18, True), (40, 23, False),
    ]
    for rx_r, ry_r, bright in roses:
        c.rect(rx_r - 1, ry_r - 1, rx_r + 1, ry_r + 1, pk[3] if bright else rd[3])
        c.px(rx_r - 1, ry_r - 1, pk[5] if bright else pk[4])
        c.px(rx_r, ry_r, rd[2])  # deep rose center swirl

    c.shadow_under(4, 15, 44, 46, R["stone"][1])
    c.shadow_under(33, 43, 44, 46, R["stone"][1])
    c.shadow_under(15, 33, 42, 44, R["stone"][2])  # soft floating swing shadow on ground!
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 6. fm-w04-api-brh (1x3 = 16x48, Class A)
# Tall rustic garden post topped with three cozy painted wooden songbird houses
# ---------------------------------------------------------------------------
def make_api_brh() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    bl = R["blue"]
    yl = R["yellow"]
    wh = R["white"]
    rt = R["rooftile"]
    rd = R["red"]
    fl = R["foliage"]
    gr = R["green"]
    st = R["stone"]

    # Stone collar & mossy garden base around post foot (x=3..12, y=40..45)
    c.rect(4, 42, 11, 45, st[3])
    c.hline(4, 11, 42, st[5])
    c.px(3, 44, gr[4])
    c.px(4, 43, fl[4])
    c.px(12, 44, fl[3])

    # Tall rustic cedar post + diagonal bracket arms supporting the 3 birdhouses (x=7..9, y=12..42)
    c.rect(7, 12, 9, 42, wd[3])
    c.vline(7, 12, 42, cd[5])
    # Left & right branch brackets
    c.line(7, 30, 4, 27, wd[4])
    c.line(9, 21, 12, 18, wd[4])

    def draw_mini_house(x0: int, y0: int, body_col: RGBA, body_hi: RGBA, roof_c: RGBA, roof_hi: RGBA) -> None:
        # Cozy cottage box (width 6: x0..x0+5, height 6: y0+3..y0+8)
        c.rect(x0, y0 + 3, x0 + 5, y0 + 8, body_col)
        c.vline(x0, y0 + 3, y0 + 8, body_hi)
        c.hline(x0 - 1, x0 + 6, y0 + 8, cd[5])  # bottom floor ledge
        # Dark round songbird entry hole + tiny wooden perch peg
        c.rect(x0 + 2, y0 + 5, x0 + 3, y0 + 6, dw[1])
        c.px(x0 + 2, y0 + 7, ch[6])
        # Pitched gable roof
        c.poly([(x0 + 2, y0), (x0 + 6, y0 + 3), (x0 - 1, y0 + 3)], roof_c)
        c.line(x0 - 1, y0 + 3, x0 + 2, y0, roof_hi)

    # 1) Lower-left birdhouse: Sunny Yellow cottage with red shingle roof (x=1..6, y=20..28)
    draw_mini_house(1, 20, yl[4], yl[5], rd[3], rd[4])
    # 2) Mid-right birdhouse: Pastel Blue cottage with cedar roof (x=9..14, y=12..20)
    draw_mini_house(9, 12, bl[4], bl[5], ch[5], ch[7])
    # 3) Top-center penthouse birdhouse: Crisp Cream cottage with burgundy roof (x=5..10, y=2..10)
    draw_mini_house(5, 2, wh[5], wh[6], rt[2], rt[4])

    # Tiny blue songbird perched happily on the top-right roof!
    c.px(11, 11, bl[4])
    c.px(12, 11, bl[5])
    c.px(13, 11, yl[5])  # tiny beak

    c.shadow_under(3, 12, 45, 46, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 7. fm-w04-api-pnd (3x2 = 48x32, Class B)
# Fieldstone-rimmed farmhouse garden koi pond with lily pads, trickling bamboo spout, & orange fish
# ---------------------------------------------------------------------------
def make_api_pnd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    st = R["stone"]
    fg = R["flagstone"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    pk = R["pink"]
    ak = R["aka"]
    mp = R["maple"]
    wh = R["white"]
    yl = R["yellow"]

    # Organic peanut/kidney-shaped natural pond water basin (x=5..42, y=7..27)
    def pond_metric(x: int, y: int) -> float:
        d1 = ((x - 17.5) / 13.0) ** 2 + ((y - 17.5) / 9.2) ** 2
        d2 = ((x - 31.5) / 11.5) ** 2 + ((y - 16.5) / 8.5) ** 2
        return min(d1, d2)

    for y in range(6, 29):
        for x in range(3, 45):
            pm = pond_metric(x, y)
            if pm <= 0.72:
                # Deep cool pond water center -> teal shallows near stone rim
                if pm <= 0.30:
                    wcol = gl[2] if (x + y) % 5 != 0 else gl[3]
                elif pm <= 0.54:
                    wcol = gl[3] if (x * 3 + y) % 4 != 0 else tl[2]
                else:
                    wcol = tl[3]
                # North bank underwater stone shadow shelf (3/4 depth!)
                if y <= 11:
                    wcol = gl[1]
                c.px(x, y, wcol)

    # Irregular Hand-Laid River Cobblestones & Mossy Boulders forming 3/4 Pond Rim!
    boulders = [
        (8, 12, 3, 2), (13, 9, 4, 2), (20, 8, 4, 2), (27, 8, 4, 2), (34, 8, 4, 2), (40, 11, 3, 2),
        (5, 16, 3, 3), (5, 21, 3, 3), (9, 25, 4, 2), (16, 27, 4, 2), (23, 26, 4, 2),
        (30, 25, 4, 2), (37, 24, 4, 2), (42, 19, 3, 3), (42, 15, 3, 2),
    ]
    for bcx, bcy, brx, bry in boulders:
        for y in range(bcy - bry, bcy + bry + 1):
            for x in range(bcx - brx, bcx + brx + 1):
                nd = ((x - bcx) / max(1.0, float(brx))) ** 2 + ((y - bcy) / max(1.0, float(bry))) ** 2
                if nd <= 1.0:
                    if nd >= 0.76:
                        scol = fg[1]
                    elif (x - bcx) + (y - bcy) <= -1:
                        scol = st[5]
                    elif (x - bcx) + (y - bcy) >= 2:
                        scol = st[2]
                    else:
                        scol = st[4] if (bcx + bcy) % 2 == 0 else fg[3]
                    c.px(x, y, scol)
        # Velvety moss cushions on shaded stone crevices
        if (bcx + bcy) % 3 == 0:
            c.px(bcx - 1, bcy, md[4])
            c.px(bcx, bcy + 1, fl[3])

    # Trickling Green Bamboo Fountain Spout mounted on top-left boulder assembly! (x=7..16, y=3..14)
    c.rect(8, 4, 10, 10, md[4])  # upright bamboo post
    c.hline(8, 10, 6, md[6])
    c.line(8, 6, 15, 9, gr[4])   # angled bamboo pouring pipe
    c.line(8, 7, 15, 10, md[3])
    # Sparkling trickling water stream + white splash ripples in pond!
    c.vline(15, 10, 14, gl[6])
    c.px(16, 12, wh[6])
    c.hline(14, 17, 14, wh[6])
    c.px(13, 15, gl[5])
    c.px(18, 15, gl[5])

    # Three notched green floating lily pads + blooming pink water-lily lotus!
    for lpx, lpy in ((22, 19), (35, 15), (27, 13)):
        c.rect(lpx - 2, lpy - 1, lpx + 2, lpy + 1, gr[3])
        c.hline(lpx - 1, lpx + 1, lpy - 1, gr[5])
        c.px(lpx + 2, lpy, gl[3])  # classic V-notch in lily pad!
    # Pink lotus flower blooming on the main lily pad (22, 18)
    c.rect(21, 17, 23, 18, pk[4])
    c.px(22, 17, pk[5])
    c.px(22, 18, yl[5])

    # Two graceful orange-and-white goldfish / koi swimming in clear water!
    # Fish 1 (center-left)
    c.hline(17, 19, 21, ak[6])
    c.px(16, 21, wh[6])
    c.px(20, 20, mp[4])
    # Fish 2 (right basin)
    c.hline(30, 32, 18, mp[4])
    c.px(31, 18, wh[6])
    c.px(29, 19, ak[6])

    c.shadow_under(6, 42, 28, 30, st[1])
    c.outline_silhouette(st[0])
    return c


# ---------------------------------------------------------------------------
# 8. fm-w04-api-pot (3x2 = 48x32, Class B)
# Cedar garden potting bench stacked with clay seedling pots, green watering can, & seed packets
# ---------------------------------------------------------------------------
def make_api_pot() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    ak = R["aka"]
    sl = R["soil"]
    fl = R["foliage"]
    gr = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]
    st = R["stone"]

    # Cedar potting bench legs & slatted bottom storage rack (x=4..43, y=16..29)
    for lx in (5, 41):
        c.rect(lx, 15, lx + 1, 29, wd[3])
        c.vline(lx, 15, 29, cd[5])
    fill_cedar_plane(c, 7, 24, 40, 26, tone="wood", bias=0)
    # Burlap potting-soil sack & stacked terracotta pots stored on lower shelf!
    c.rect(10, 20, 17, 25, R["straw"][4])
    c.hline(11, 16, 22, ch[4])
    for spx in (23, 28):
        c.rect(spx, 21, spx + 3, 25, ak[4])
        c.hline(spx - 1, spx + 4, 21, ak[6])

    # Back slatted backsplash trellis hutch & top narrow ledge shelf (x=5..42, y=3..12)
    fill_cedar_plane(c, 5, 4, 42, 12, tone="wood", bias=1)
    c.hline(5, 42, 3, cd[6])
    c.hline(5, 42, 8, dw[2])
    # Colorful paper seed packets & hanging hand trowel on backboard!
    for pkx, pkc in ((9, rd[4]), (14, yl[4]), (19, bl[4])):
        c.rect(pkx, 5, pkx + 3, 8, wh[5])
        c.rect(pkx + 1, 6, pkx + 2, 7, pkc)
    # Hanging metal garden trowel & pruning shears on right pegboard
    c.vline(37, 5, 7, ch[6])
    c.rect(36, 8, 38, 10, R["steel"][5])

    # 3/4 Cedar Potting Worktop Surface with Potting Soil Pile & Seedling Pots (x=4..43, y=11..16)
    fill_cedar_plane(c, 4, 11, 43, 15, tone="cedar", bias=1)
    c.hline(4, 43, 16, wd[3])

    # Loose dark potting-soil mound in center of bench + sprouted terracotta pots!
    c.ellipse(23.0, 13.5, 4.2, 1.6, sl[1])
    c.px(22, 13, sl[3])
    for pot_x in (9, 15, 28):
        c.rect(pot_x, 11, pot_x + 3, 14, ak[5])
        c.hline(pot_x - 1, pot_x + 4, 10, ak[6])
        # Tiny joyful green seedling sprout leaves!
        c.px(pot_x + 1, 9, gr[4])
        c.px(pot_x, 8, gr[5])
        c.px(pot_x + 2, 8, fl[4])

    # Emerald-Green Metal Garden Watering Can with Brass Rose Spout on right bench (x=33..42, y=8..14)
    c.rect(35, 9, 39, 14, fl[3])
    c.vline(35, 9, 14, gr[4])
    c.frame(39, 9, 41, 13, fl[2])  # rear loop handle
    c.line(35, 12, 32, 9, gr[4])   # angled pouring spout
    c.rect(31, 8, 32, 9, yl[5])    # brass sprinkler rose!

    c.shadow_under(5, 42, 29, 30, st[1])
    c.outline_silhouette(dw[0])
    return c


# ---------------------------------------------------------------------------
# 9. fm-w04-api-tre (4x4 = 64x64, Class C)
# Lush farmyard orchard cherry tree with clustered irregular multi-lobed green foliage & bright red cherries
# CRITICAL FOLIAGE RULE: Clustered irregular multi-lobed serrated organic foliage — ZERO smooth ovals!
# ---------------------------------------------------------------------------
def make_api_tre() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    fl = R["foliage"]
    gr = R["green"]
    mp = R["maple"]
    rd = R["red"]
    wh = R["white"]
    st = R["stone"]

    # Soft dappled 3/4 orchard grass/ground shadow patch beneath cherry canopy (y=54..61)
    c.ellipse(33.0, 58.0, 17.0, 3.2, st[1])

    # Furrowed Reddish-Brown Cherry Tree Trunk, Flared Surface Roots & Forked Boughs (y=30..59)
    # Surface root flares gripping ground (x=21..42, y=53..59)
    c.poly([(27, 52), (31, 52), (24, 58), (21, 58)], wd[3])
    c.line(22, 57, 28, 52, cd[4])
    c.poly([(32, 52), (36, 52), (42, 58), (38, 58)], dw[3])
    c.rect(28, 53, 35, 59, wd[2])
    # Main trunk with horizontal cherry-bark lenticel striations (x=27..35, y=36..55)
    for y in range(35, 56):
        w_shift = 1 if y > 48 else 0
        for x in range(27 - w_shift, 36 + w_shift):
            rel = (x - 27) / 8.0
            if rel < 0.25:
                bcol = cd[4]
            elif rel < 0.6:
                bcol = wd[3]
            else:
                bcol = dw[3]
            # Characteristic horizontal cherry-bark lenticel bands
            if (y % 4 == 0) and (0.2 <= rel <= 0.7) and ((x + y) % 2 == 0):
                bcol = cd[5] if rel < 0.45 else dw[2]
            c.px(x, y, bcol)
    # Forked upper scaffold branches disappearing into deep leaf-bough shadows (y=26..37)
    c.poly([(27, 36), (31, 36), (22, 26), (18, 27)], wd[3])
    c.poly([(32, 36), (36, 36), (45, 27), (41, 26)], dw[3])
    c.poly([(29, 35), (33, 35), (32, 24), (28, 24)], wd[2])

    # 11 Overlapping Irregular Multi-Lobed Serrated Leaf Clusters (back/lower shadow boughs -> sunlit crown tufts!)
    cherry_canopy_lobes = [
        # Lower back & outer overhanging boughs (wide irregular silhouette with notches between boughs!)
        (13, 30, 8, 6),
        (50, 31, 8, 6),
        (23, 34, 8, 5),
        (40, 34, 8, 5),
        # Mid-crown spreading boughs
        (11, 21, 8, 6),
        (51, 22, 8, 6),
        (24, 24, 9, 7),
        (40, 25, 9, 7),
        # Upper-crown sunlit tufts (asymmetric natural orchard crown peak!)
        (19, 13, 8, 6),
        (43, 14, 8, 6),
        (30, 10, 9, 7),
        (31, 19, 8, 6),
    ]
    draw_serrated_foliage_lobes(c, cherry_canopy_lobes, clip_y_max=41)

    # Expose 2 tiny woody branch peeks inside dark bough gaps for authentic tree depth!
    c.line(21, 29, 24, 31, dw[3])
    c.line(41, 29, 38, 31, dw[2])

    # Plump Glossy Ruby-Red Twin Cherries hanging on delicate green Y-stems across the boughs!
    cherry_pairs = [
        (12, 25), (18, 17), (27, 13), (37, 14), (47, 19),
        (15, 32), (24, 28), (33, 23), (42, 28), (51, 29),
        (22, 36), (38, 36), (29, 31),
    ]
    for cx_ch, cy_ch in cherry_pairs:
        # Green forked cherry stem
        c.px(cx_ch, cy_ch - 2, gr[5])
        c.px(cx_ch - 1, cy_ch - 1, fl[4])
        c.px(cx_ch + 1, cy_ch - 1, fl[4])
        # Left cherry berry (2x2) + crisp specular dot
        c.rect(cx_ch - 2, cy_ch, cx_ch - 1, cy_ch + 1, mp[4])
        c.px(cx_ch - 2, cy_ch, wh[6])
        c.px(cx_ch - 1, cy_ch + 1, mp[2])
        # Right cherry berry (2x2)
        c.rect(cx_ch + 1, cy_ch, cx_ch + 2, cy_ch + 1, rd[3])
        c.px(cx_ch + 1, cy_ch, rd[5])
        c.px(cx_ch + 2, cy_ch + 1, mp[2])

    # Small woven harvest basket & 2 fallen red cherries resting beside trunk roots! (x=37..45, y=52..58)
    c.rect(39, 54, 44, 58, ch[5])
    c.hline(39, 44, 54, ch[7])
    c.px(40, 53, mp[4])
    c.px(42, 53, rd[4])
    c.px(43, 53, mp[3])
    # Fallen ruby cherries on left root grass
    c.px(20, 57, mp[4])
    c.px(22, 58, rd[3])

    c.outline_silhouette(fl[0], 0, 0, 63, 40)
    c.outline_silhouette(dw[0], 17, 38, 47, 62)
    return c


# ---------------------------------------------------------------------------
# 10. fm-w04-api-stp (3x2 = 48x32, Class B, decal: true)
# Flat trio of sliced-oak round garden stepping logs bordered with clover and tiny white daisies
# Flat walkable ground decal: crisp sliced tree rings + flush bark rim + low clover/daisy tufts!
# ---------------------------------------------------------------------------
def make_api_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    fl = R["foliage"]
    gr = R["green"]
    wh = R["white"]
    yl = R["yellow"]

    def draw_log_slice(cx: float, cy: float, rx: float, ry: float) -> None:
        # 1px low-relief bark thickness on south edge only (flat ground slice)
        c.ellipse(cx, cy + 1.0, rx, ry, wd[2])
        # Rough oak bark outer ring
        c.ellipse(cx, cy, rx, ry, wd[3])
        # Sapwood & heartwood sliced oak face with concentric growth rings!
        c.ellipse(cx, cy, rx - 1.2, ry - 1.0, cd[5])
        c.ellipse(cx, cy, rx - 2.6, ry - 2.0, ch[6])
        c.ellipse(cx, cy, rx - 4.0, ry - 3.1, cd[4])
        c.ellipse(cx, cy, 1.5, 1.1, wd[4])  # central heartwood pith
        # Tiny natural radial check crack in wood slice
        c.line(int(cx), int(cy), int(cx + rx - 2), int(cy + 1), wd[3])

    # Staggered curved garden path of 3 sliced oak stepping rounds!
    draw_log_slice(11.5, 18.5, 6.8, 5.0)
    draw_log_slice(24.5, 11.5, 6.2, 4.6)
    draw_log_slice(36.5, 20.0, 6.6, 4.9)

    # Lush 3-leaf green clover tufts & tiny white-and-gold meadow daisies hugging log borders!
    clovers = [
        (5, 13), (17, 22), (18, 14), (20, 17), (30, 15),
        (31, 8), (29, 23), (42, 15), (15, 10),
    ]
    for clx, cly in clovers:
        c.px(clx, cly, fl[3])
        c.px(clx - 1, cly, gr[4])
        c.px(clx + 1, cly, gr[3])
        c.px(clx, cly - 1, gr[5])

    daisies = [(18, 22), (19, 9), (30, 16), (42, 24), (6, 23)]
    for dx_d, dy_d in daisies:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.px(dx_d + ox, dy_d + oy, wh[6])
        c.px(dx_d, dy_d, yl[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w04-api-hve", 3, 2, "Class B", make_api_hve),
    ("fm-w04-api-ext", 2, 2, "Class B", make_api_ext),
    ("fm-w04-api-flw", 3, 2, "Class B", make_api_flw),
    ("fm-w04-api-dck", 2, 2, "Class B", make_api_dck),
    ("fm-w04-api-swg", 3, 3, "Class B", make_api_swg),
    ("fm-w04-api-brh", 1, 3, "Class A", make_api_brh),
    ("fm-w04-api-pnd", 3, 2, "Class B", make_api_pnd),
    ("fm-w04-api-pot", 3, 2, "Class B", make_api_pot),
    ("fm-w04-api-tre", 4, 4, "Class C", make_api_tre),
    ("fm-w04-api-stp", 3, 2, "Class B (decal)", make_api_stp),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM04 Winery, Festival & Apiary - Batch fm04_b03 Apiary, Pond & Orchard Garden (4x QA + 1x | farm-valley.json)",
        fill=(240, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 36, 46, 255),
            outline=(70, 80, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 52, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(56, 65, 79, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(80, 92, 108, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(80, 92, 108, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 124, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(40, 48, 60, 255), outline=(112, 124, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 230, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(168, 178, 192, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("fm04_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
