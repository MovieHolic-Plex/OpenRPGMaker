#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH02 batch ph02_b02.

Slug: ph02_jurassic_flora_jungle / Batch: ph02_b02
Title: 거대 나무고사리·소철·야자·양치 수림 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with serrated radiating fern fronds,
armored diamond-scale cycad trunks, pleated fan-palm leaves, and spiraling fiddleheads.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "ph02_b02"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to prehistoric.json RGBA tuples."""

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Jurassic Fern & Cycad Botanical Helpers
# ---------------------------------------------------------------------------
def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.09 * math.sin(ang * 12.0) + 0.05 * math.cos(ang * 7.0)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.76 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_fern_frond(
    c: Canvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    arch_drop: float,
    max_pinna: float,
    cols: list[RGBA],
    midrib_col: RGBA,
    pinna_step: int = 2,
) -> None:
    """Draw a genuinely serrated, feathered prehistoric fern frond!

    Traces a quadratic arching rachis (midrib) from (x0,y0) outward at `angle_deg`
    with gravity droop `arch_drop`, and draws paired saw-toothed pinnae (leaflets)
    angling forward along both sides of the midrib — NEVER a solid oval blob!
    cols: [outline_dark, deep_pinna, mid_pinna, lit_pinna, sun_tip]
    """
    c_out, c_deep, c_mid, c_lit, c_tip = cols
    rad = math.radians(angle_deg)
    x_end = x0 + length * math.cos(rad)
    y_end = y0 + length * math.sin(rad) + arch_drop
    # Control point lifts upward before arching down
    xc = x0 + length * 0.52 * math.cos(rad)
    yc = y0 + length * 0.52 * math.sin(rad) - abs(arch_drop) * 0.35 - 1.5

    steps = max(8, int(round(length * 1.35)))
    spine_pts: list[tuple[float, float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        px = mt * mt * x0 + 2 * mt * t * xc + t * t * x_end
        py = mt * mt * y0 + 2 * mt * t * yc + t * t * y_end
        # Tangent vector
        tx = 2 * mt * (xc - x0) + 2 * t * (x_end - xc)
        ty = 2 * mt * (yc - y0) + 2 * t * (y_end - yc)
        tlen = max(0.01, math.hypot(tx, ty))
        spine_pts.append((px, py, tx / tlen, ty / tlen))

    # Pass 1: Dark outline envelope around paired pinnae
    for i, (px, py, ux, uy) in enumerate(spine_pts):
        t = i / steps
        if i % pinna_step != 0 or t < 0.08 or t > 0.96:
            continue
        # Envelope tapers at base and tip (lanceolate fern profile)
        plen = max_pinna * math.sin(math.pi * (t ** 0.78))
        if plen < 1.1:
            continue
        # Normal vectors + forward sweep along frond direction
        nx1, ny1 = -uy + ux * 0.38, ux + uy * 0.38
        nx2, ny2 = uy + ux * 0.38, -ux + uy * 0.38
        x1a, y1a = int(round(px + nx1 * plen)), int(round(py + ny1 * plen))
        x2a, y2a = int(round(px + nx2 * plen)), int(round(py + ny2 * plen))
        ix, iy = int(round(px)), int(round(py))
        c.line(ix, iy, x1a, y1a, c_out)
        c.line(ix, iy, x2a, y2a, c_out)
        c.px(x1a, y1a + 1, c_out)
        c.px(x2a, y2a + 1, c_out)

    # Pass 2: Bright & mid serrated pinnae leaflets (top-left lit!)
    for i, (px, py, ux, uy) in enumerate(spine_pts):
        t = i / steps
        if i % pinna_step != 0 or t < 0.08 or t > 0.96:
            continue
        plen = max(1.0, max_pinna * math.sin(math.pi * (t ** 0.78)) - 0.5)
        nx1, ny1 = -uy + ux * 0.38, ux + uy * 0.38
        nx2, ny2 = uy + ux * 0.38, -ux + uy * 0.38
        ix, iy = int(round(px)), int(round(py))
        for side_nx, side_ny in ((nx1, ny1), (nx2, ny2)):
            tx_p = int(round(px + side_nx * plen))
            ty_p = int(round(py + side_ny * plen))
            # Side facing up-left receives brighter sunlight
            up_left = -(side_nx * 0.45 + side_ny * 0.65) - (t * 0.15)
            col_p = c_lit if up_left > 0.0 else (c_mid if up_left > -0.35 else c_deep)
            c.line(ix, iy, tx_p, ty_p, col_p)
            if up_left > 0.18 and plen >= 2.2:
                c.px(int(round(px + side_nx * (plen * 0.6))), int(round(py + side_ny * (plen * 0.6))), c_tip)

    # Pass 3: Crisp Continuous Central Rachis Midrib + Frond Tip
    for i, (px, py, _ux, _uy) in enumerate(spine_pts):
        t = i / steps
        ix, iy = int(round(px)), int(round(py))
        if t > 0.92:
            c.px(ix, iy, c_lit)
        else:
            c.px(ix, iy, midrib_col)


def draw_cycad_trunk(
    c: Canvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    rx_top: float,
    rx_belly: float,
    rx_bot: float,
) -> None:
    """Draw a barrel-shaped diamond-scale armored prehistoric cycad caudex trunk."""
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        cx = cx_top + (cx_bot - cx_top) * t
        # Barrel swell in middle of cycad trunk
        if t < 0.5:
            hw = rx_top + (rx_belly - rx_top) * math.sin(t * math.pi)
        else:
            hw = rx_bot + (rx_belly - rx_bot) * math.sin(t * math.pi)
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y_bot:
                c.px(x, y, dw[0])
                continue
            u = (x - x0) / span
            # Diamond pineapple-like leaf-base armor grid!
            diag1 = (x + y) % 3 == 0
            diag2 = (x - y) % 3 == 0
            if diag1 or diag2:
                col = dw[2] if u > 0.5 else wod[2]
            else:
                if u < 0.34:
                    col = cha[6] if (x + y) % 2 == 0 else ced[5]
                elif u < 0.70:
                    col = ced[3]
                else:
                    col = wod[2]
            c.px(x, y, col)


def draw_fiddlehead(
    c: Canvas,
    x_base: int,
    y_base: int,
    x_head: int,
    y_head: int,
    curl_dir: int,
    rad_head: float,
    stalk_cols: tuple[RGBA, RGBA, RGBA],
    head_cols: tuple[RGBA, RGBA, RGBA, RGBA],
) -> None:
    """Draw a thick Jurassic coiled fern fiddlehead (crozier) with tightly spiraled head."""
    s_out, s_shd, s_lit = stalk_cols
    h_out, h_shd, h_mid, h_hi = head_cols

    # Thick fuzzy curved stalk rising from base to spiral head
    steps = max(6, abs(y_base - y_head) + 2)
    for i in range(steps + 1):
        t = i / steps
        sx = int(round(x_base + (x_head - x_base) * math.sin(t * math.pi * 0.5)))
        sy = int(round(y_base + (y_head - y_base) * t))
        c.hline(sx - 1, sx + 1, sy, s_out)
    for i in range(steps + 1):
        t = i / steps
        sx = int(round(x_base + (x_head - x_base) * math.sin(t * math.pi * 0.5)))
        sy = int(round(y_base + (y_head - y_base) * t))
        c.px(sx - (1 if curl_dir > 0 else 0), sy, s_lit)
        c.px(sx + (0 if curl_dir > 0 else 1), sy, s_shd)

    # Tightly coiled snail-like logarithmic spiral fiddlehead crown
    cx, cy = float(x_head + curl_dir * rad_head * 0.55), float(y_head)
    c.ellipse(cx, cy, rad_head + 0.9, rad_head + 0.8, h_out)
    c.ellipse(cx, cy, rad_head, rad_head - 0.1, h_mid)
    # Spiral groove & bright sunlit top-left ridge
    for a_step in range(22):
        st = a_step / 21.0
        ang = st * 3.4 * math.pi * curl_dir
        r_sp = rad_head * (1.0 - 0.82 * st)
        px = int(round(cx - r_sp * math.cos(ang)))
        py = int(round(cy - r_sp * math.sin(ang)))
        c.px(px, py, h_hi if st < 0.55 else h_out)
    c.px(int(round(cx - rad_head * 0.4)), int(round(cy - rad_head * 0.5)), h_hi)


# ---------------------------------------------------------------------------
# 1. ph-w02-frn-gnt (3x4 = 48x64, Class A)
# Thick fibrous dark trunk crowned by radiating layered arching emerald fern fronds.
# ---------------------------------------------------------------------------
def make_frn_gnt() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]

    draw_scalloped_shadow(c, 24.0, 58.0, 17.0, 4.2)

    # Back-Layer Arching Deep-Emerald Tree-Fern Fronds (behind crown)
    back_cols = [fol[0], fol[1], fol[2], fol[3], fol[4]]
    for ang, ln, drp in ((-145, 16, 4.0), (-115, 15, 2.5), (-65, 15, 2.5), (-35, 16, 4.0)):
        draw_fern_frond(c, 24.0, 22.0, ang, ln, drp, 3.4, back_cols, fol[1], pinna_step=2)

    # Thick Fibrous Dark Dicksonia Tree-Fern Trunk (x=19..28, y=22..59)
    for y in range(22, 60):
        t = (y - 22) / 37.0
        hw = 2.6 + 1.2 * t + (3.2 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0.0)
        x0, x1 = int(round(24.0 - hw)), int(round(24.0 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 59:
                c.px(x, y, dw[0])
            else:
                u = (x - x0) / max(1, x1 - x0)
                # Shaggy fibrous broken frond-stub texture
                stub = (x * 5 + y * 3) % 4 == 0
                if stub and u < 0.65:
                    c.px(x, y, cha[4] if u < 0.35 else wod[4])
                elif u < 0.35:
                    c.px(x, y, wod[3])
                elif u < 0.72:
                    c.px(x, y, dw[3])
                else:
                    c.px(x, y, dw[1])
    # Mossy basal root tufts
    c.ellipse(21.0, 58.0, 2.5, 1.3, mos[2])
    c.px(20, 57, mos[4])

    # Golden-russet fuzzy tree-fern crown heart (cx=24, cy=21)
    c.ellipse(24.0, 21.5, 4.2, 2.4, dw[0])
    c.ellipse(24.0, 21.3, 3.2, 1.6, cha[4])

    # Mid & Foreground Radiating Arching Serrated Emerald Fern Fronds!
    mid_cols = [fol[0], fol[1], lwn[2], fol[5], grn[5]]
    sun_cols = [fol[0], lwn[1], fol[4], grn[4], fol[6]]
    fronds = [
        (-172, 20.0, 7.5, 4.2, sun_cols, grn[4]),
        (172,  19.0, 9.5, 4.0, mid_cols, fol[4]),
        (-132, 17.5, 3.5, 3.8, sun_cols, grn[5]),
        (-88,  15.5, 1.5, 3.5, sun_cols, grn[5]),
        (-45,  17.5, 3.8, 3.8, mid_cols, fol[5]),
        (-8,   20.0, 7.8, 4.2, mid_cols, fol[4]),
        (14,   18.5, 9.5, 3.8, mid_cols, lwn[4]),
        (142,  16.5, 8.5, 3.8, sun_cols, grn[4]),
        (78,   13.5, 6.5, 3.5, mid_cols, fol[5]),
    ]
    for ang, ln, drp, mp, fcols, mcol in fronds:
        draw_fern_frond(c, 24.0, 21.0, ang, ln, drp, mp, fcols, mcol, pinna_step=2)

    # Two Coiled Golden-Lime Fiddlehead Shoots Unfurling at Crown Center!
    draw_fiddlehead(
        c, 23, 21, 21, 14, -1, 2.0,
        (dw[0], cha[3], cha[5]),
        (fol[0], fol[3], grn[4], grn[5]),
    )
    draw_fiddlehead(
        c, 25, 21, 27, 15, 1, 1.8,
        (dw[0], cha[3], cha[5]),
        (fol[0], fol[3], grn[4], yel_tip := R["yellow"][5]),
    )
    _ = yel_tip

    return c


# ---------------------------------------------------------------------------
# 2. ph-w02-frn-cyc (3x3 = 48x48, Class A)
# Armored pineapple-textured cycad trunk topped with stiff emerald fronds and golden central cone.
# ---------------------------------------------------------------------------
def make_frn_cyc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    org = R["orange"]
    rof = R["rooftile"]
    yel = R["yellow"]

    draw_scalloped_shadow(c, 24.0, 42.5, 17.5, 4.2)

    # Back-half of stiff radiating spiky Cycad fronds (behind golden cone)
    back_cyc = [fol[0], fol[1], fol[2], lwn[3], fol[5]]
    for ang, ln in ((-155, 18.5), (-130, 17.5), (-105, 16.0), (-75, 16.0), (-50, 17.5), (-25, 18.5)):
        draw_fern_frond(c, 24.0, 23.0, ang, ln, 2.5, 3.2, back_cyc, lwn[4], pinna_step=2)

    # Stout Barrel-Shaped Pineapple-Armored Cycad Trunk (y=23..43)
    draw_cycad_trunk(c, 24.0, 24.0, 23, 43, 5.5, 7.4, 6.2)

    # Prominent Sculpted Golden-Amber Central Cycad Megastrobilus Cone (x=20..27, y=11..23)!
    cone_pts = [(20, 22), (21, 14), (24, 10), (27, 14), (28, 22)]
    c.polygon(cone_pts, dw[0])
    cone_in = [(21, 22), (22, 14), (24, 11), (26, 14), (27, 22)]
    c.polygon(cone_in, org[4])
    # Diamond cone-scale shading & sunlit golden left scales
    for cy_c in range(12, 22, 2):
        c.px(22, cy_c, yel[5])
        c.px(23, cy_c + 1, rof[6])
        c.px(25, cy_c, org[3])
        c.px(24, cy_c, rof[3])

    # Foreground Stiff Arching Pinnate Cycad Fronds Framing the Golden Cone!
    front_cyc = [fol[0], lwn[1], fol[4], grn[4], fol[6]]
    front_angles = [
        (178, 19.5, 5.5),
        (-175, 19.0, 3.5),
        (-3, 19.5, 4.0),
        (15, 18.5, 6.0),
        (150, 17.0, 7.0),
        (35, 17.0, 7.0),
        (115, 13.0, 6.5),
        (68, 13.0, 6.5),
    ]
    for ang, ln, drp in front_angles:
        draw_fern_frond(c, 24.0, 23.0, ang, ln, drp, 3.4, front_cyc, grn[5], pinna_step=2)

    return c


# ---------------------------------------------------------------------------
# 3. ph-w02-frn-dbl (3x3 = 48x48, Class A)
# Forked twin-crown prehistoric cycad rising from mossy soil with pale fern fiddleheads.
# ---------------------------------------------------------------------------
def make_frn_dbl() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    lwn = R["lawn"]

    draw_scalloped_shadow(c, 24.0, 42.5, 18.5, 4.2)

    # Mossy Jungle Humus Mound at Base (x=11..36, y=38..44)
    c.ellipse(24.0, 41.5, 12.0, 3.2, dw[0])
    c.ellipse(24.0, 41.2, 11.0, 2.4, sol[2])
    c.ellipse(22.5, 40.8, 7.5, 1.6, mos[3])

    # Back fronds for both twin crowns
    b_cols = [fol[0], fol[1], fol[2], lwn[3], fol[5]]
    for cx_h, cy_h, ln_s in ((16.0, 20.0, 12.5), (32.5, 24.5, 11.5)):
        for ang in (-145, -110, -70, -35):
            draw_fern_frond(c, cx_h, cy_h, ang, ln_s, 2.0, 2.8, b_cols, fol[4], pinna_step=2)

    # Forked Twin Armored Cycad Trunks Splitting from Shared Base (y=20..41)
    draw_cycad_trunk(c, 16.0, 22.0, 20, 41, 3.6, 4.8, 4.5)
    draw_cycad_trunk(c, 32.5, 26.0, 24, 41, 3.4, 4.5, 4.2)

    # Foreground Rosettes on Left Crown (16,20) & Right Crown (32.5,24.5)
    f_cols = [fol[0], lwn[1], fol[4], grn[4], fol[6]]
    for ang, ln in ((175, 13.5), (-170, 13.0), (-15, 12.5), (25, 11.5), (140, 11.5), (85, 9.5)):
        draw_fern_frond(c, 16.0, 20.0, ang, ln, 3.8, 3.0, f_cols, grn[5], pinna_step=2)
    for ang, ln in ((170, 11.5), (-10, 12.5), (-160, 11.0), (20, 12.0), (135, 10.5), (75, 9.0)):
        draw_fern_frond(c, 32.5, 24.5, ang, ln, 3.5, 2.9, f_cols, fol[5], pinna_step=2)

    # Pale Mint-Cream Fern Fiddlehead Shoots Sprouting from Mossy Base!
    stalk_c = (dw[0], mos[2], mid[5])
    head_c = (fol[0], mos[3], mid[6], mid[7])
    draw_fiddlehead(c, 12, 41, 9, 33, -1, 2.1, stalk_c, head_c)
    draw_fiddlehead(c, 24, 41, 24, 32, 1, 2.0, stalk_c, head_c)
    draw_fiddlehead(c, 36, 41, 39, 34, 1, 1.9, stalk_c, head_c)

    return c


# ---------------------------------------------------------------------------
# 4. ph-w02-frn-plm (3x4 = 48x64, Class A)
# Curved ringed prehistoric palm supporting broad pleated fan-shaped leaf clusters.
# ---------------------------------------------------------------------------
def make_frn_plm() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    org = R["orange"]
    yel = R["yellow"]

    draw_scalloped_shadow(c, 25.0, 58.5, 16.5, 4.0)

    def draw_pleated_fan_leaf(
        ox: float,
        oy: float,
        center_deg: float,
        radius: float,
        spread_deg: float,
        fingers: int,
        lit_mode: bool,
    ) -> None:
        """Draw a broad pleated palmate fan-leaf with distinct radiating pointed leaf fingers."""
        # Petiole stalk from crown center out to fan palm base
        rad_c = math.radians(center_deg)
        fx = ox + 4.5 * math.cos(rad_c)
        fy = oy + 3.5 * math.sin(rad_c)
        c.line(int(ox), int(oy), int(fx), int(fy), dw[0])
        c.line(int(ox), int(oy - 1), int(fx), int(fy - 1), grn[3] if lit_mode else fol[3])

        for k in range(fingers):
            u = (k / max(1, fingers - 1)) - 0.5  # -0.5 .. +0.5
            ang_f = math.radians(center_deg + u * spread_deg)
            flen = radius * (1.0 - 0.32 * abs(u * 1.6) ** 2)
            tx = fx + flen * math.cos(ang_f)
            ty = fy + flen * math.sin(ang_f) + 1.8 * (flen / 14.0) ** 2
            # Left & right cheek points of each pleated leaf segment
            ang_l = ang_f - 0.13
            ang_r = ang_f + 0.13
            mlen = flen * 0.68
            pts = [
                (fx, fy),
                (fx + mlen * math.cos(ang_l), fy + mlen * math.sin(ang_l)),
                (tx, ty),
                (fx + mlen * math.cos(ang_r), fy + mlen * math.sin(ang_r)),
            ]
            c.polygon(pts, fol[0])
            # Pleated shading: one side of pleat sunlit, other side mid-green!
            pts_lit = [
                (fx, fy),
                (fx + (mlen - 0.8) * math.cos(ang_l), fy + (mlen - 0.8) * math.sin(ang_l)),
                (tx - 0.5 * math.cos(ang_f), ty - 0.5 * math.sin(ang_f)),
            ]
            col_hi = grn[4] if (lit_mode and k <= fingers // 2 + 1) else (fol[5] if lit_mode else lwn[3])
            col_lo = fol[3] if lit_mode else fol[2]
            c.polygon(pts_lit, col_lo if k % 2 == 1 else col_hi)
            c.line(int(round(fx)), int(round(fy)), int(round(tx * 0.92 + fx * 0.08)), int(round(ty * 0.92 + fy * 0.08)), grn[5] if lit_mode else fol[4])

    # Back pleated fan leaves
    draw_pleated_fan_leaf(22.0, 20.0, -135, 15.5, 68, 6, lit_mode=True)
    draw_pleated_fan_leaf(22.0, 20.0, -50,  16.0, 68, 6, lit_mode=False)
    draw_pleated_fan_leaf(22.0, 20.0, -92,  15.0, 64, 5, lit_mode=True)

    # Gracefully Curved Ringed Prehistoric Palm Trunk (y=21..59)
    for y in range(21, 60):
        t = (y - 21) / 38.0
        cx = 22.0 + 4.2 * math.sin(t * 2.1) - 1.2 * t
        hw = 2.1 + 1.2 * t + (2.5 * ((t - 0.78) / 0.22) ** 2 if t > 0.78 else 0.0)
        x0, x1 = int(round(cx - hw)), int(round(cx + hw))
        ring = (y % 4) == 0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 59:
                c.px(x, y, dw[0])
            elif ring:
                c.px(x, y, wod[2] if x > cx else ced[3])
            else:
                u = (x - x0) / max(1, x1 - x0)
                c.px(x, y, ced[5] if u < 0.35 else (ced[3] if u < 0.7 else wod[2]))

    # Fibrous brown crownshaft + hanging golden-amber prehistoric palm-date clusters (y=20..27)
    c.ellipse(22.0, 21.5, 3.6, 2.5, dw[0])
    c.ellipse(22.0, 21.5, 2.7, 1.8, cha[4])
    for dx, dy in ((19, 23), (20, 25), (24, 24), (25, 26), (23, 25)):
        c.rect(dx, dy, dx + 1, dy + 1, org[4])
        c.px(dx, dy, yel[5])

    # Foreground Broad Pleated Fan-Leaf Clusters (left, right, and front-drooping fans)
    draw_pleated_fan_leaf(22.0, 20.0, 172, 16.5, 72, 6, lit_mode=True)
    draw_pleated_fan_leaf(22.0, 20.0, 8,   17.5, 72, 6, lit_mode=False)
    draw_pleated_fan_leaf(22.0, 20.0, 122, 14.0, 62, 5, lit_mode=True)
    draw_pleated_fan_leaf(22.0, 20.0, 58,  14.0, 62, 5, lit_mode=False)

    return c


# ---------------------------------------------------------------------------
# 5. ph-w02-frn-ben (3x3 = 48x48, Class A)
# Ancient bennettitalean cycad with amber flower-like cones nestled inside dark fern plumes.
# ---------------------------------------------------------------------------
def make_frn_ben() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    fol = R["foliage"]
    tel = R["teal"]
    grn = R["green"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]

    draw_scalloped_shadow(c, 24.0, 42.5, 17.5, 4.2)

    # Lush Deep-Jade & Dark-Teal Bennettitalean Fern Plumes (rear rosette)
    dk_plume = [fol[0], tel[0], fol[1], tel[3], fol[5]]
    for ang, ln in ((-160, 19.0), (-132, 18.0), (-102, 17.0), (-76, 17.0), (-46, 18.0), (-18, 19.0)):
        draw_fern_frond(c, 24.0, 22.5, ang, ln, 2.8, 3.4, dk_plume, tel[4], pinna_step=2)

    # Bulbous Armored Cycadeoidea (Bennettitales) Trunk (x=15..33, y=23..43)
    draw_cycad_trunk(c, 24.0, 24.0, 23, 43, 6.2, 8.8, 7.0)

    # Front & Lateral Dark Fern Plumes Framing the Proto-Flowers
    fg_plume = [fol[0], fol[1], fol[2], fol[4], grn[5]]
    for ang, ln, drp in ((175, 19.0, 5.0), (-5, 19.0, 5.0), (145, 16.0, 6.0), (35, 16.0, 6.0), (90, 11.5, 5.0)):
        draw_fern_frond(c, 24.0, 22.5, ang, ln, drp, 3.5, fg_plume, fol[5], pinna_step=2)

    # Signature Bennettitalean "Jurassic Proto-Flower" Amber-Crimson Rosette Cones
    # (nested directly in trunk axils & crown center!)
    def draw_proto_flower(fx: float, fy: float, rad: float) -> None:
        c.ellipse(fx, fy, rad + 0.9, rad * 0.85 + 0.8, dw[0])
        # Outer crimson-coral bract petals
        for p_i in range(8):
            pa = 2.0 * math.pi * p_i / 8.0
            px_b = int(round(fx + rad * math.cos(pa)))
            py_b = int(round(fy + rad * 0.8 * math.sin(pa)))
            c.rect(px_b - 1, py_b - 1, px_b, py_b, red[4] if p_i < 5 else red[3])
        # Glowing amber inner whorl & bright yellow receptacle cone
        c.ellipse(fx, fy, rad * 0.62, rad * 0.52, org[4])
        c.ellipse(fx - 0.2, fy - 0.2, rad * 0.35, rad * 0.30, org[5])
        c.px(int(round(fx)), int(round(fy)), yel[5])
        c.px(int(round(fx - 1)), int(round(fy)), yel[5])

    draw_proto_flower(24.0, 19.5, 3.8)   # large crown proto-flower cone
    draw_proto_flower(18.5, 28.5, 2.8)   # trunk-embedded lateral proto-flower (authentic Cycadeoidea!)
    draw_proto_flower(29.0, 30.0, 2.6)   # right trunk proto-flower

    return c


# ---------------------------------------------------------------------------
# 6. ph-w02-frn-clm (3x2 = 48x32, Class B)
# Lush dense mound of layered arching prehistoric bracken and coiled fiddlehead shoots.
# ---------------------------------------------------------------------------
def make_frn_clm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    cha = R["cha"]
    yel = R["yellow"]

    draw_scalloped_shadow(c, 24.0, 27.0, 20.5, 3.8)

    # Dark jungle humus soil base
    c.ellipse(24.0, 25.5, 13.5, 3.0, sol[0])
    c.ellipse(24.0, 25.2, 11.5, 2.2, sol[2])

    # Layer 1: Deep Rear Shadow Bracken Fronds
    back_b = [fol[0], fol[1], fol[2], lwn[2], fol[4]]
    for ox, ang, ln in ((18, -145, 16), (21, -115, 15), (27, -65, 15), (30, -35, 16), (24, -90, 16)):
        draw_fern_frond(c, ox, 23.0, ang, ln, 2.5, 3.2, back_b, fol[3], pinna_step=2)

    # Layer 2: Wide Spreading Lateral & Foreground Serrated Bracken Fronds
    sun_b = [fol[0], lwn[1], fol[4], grn[4], fol[6]]
    mid_b = [fol[0], fol[1], lwn[2], fol[5], grn[5]]
    spread = [
        (16.0, 24.0, -172, 15.0, 4.5, sun_b, grn[5]),
        (32.0, 24.0, -8,   15.0, 4.5, mid_b, fol[5]),
        (18.0, 23.0, -135, 16.5, 3.0, sun_b, grn[5]),
        (30.0, 23.0, -45,  16.5, 3.0, mid_b, fol[5]),
        (23.5, 23.0, -102, 16.0, 2.0, sun_b, grn[5]),
        (25.5, 23.0, -76,  15.5, 2.0, mid_b, fol[5]),
        (19.0, 25.0, 168,  15.5, 3.5, sun_b, grn[4]),
        (29.0, 25.0, 12,   15.5, 3.5, mid_b, lwn[4]),
        (22.0, 25.0, 135,  9.5,  3.0, sun_b, grn[5]),
        (26.0, 25.0, 48,   9.5,  3.0, mid_b, fol[5]),
    ]
    for ox, oy, ang, ln, drp, bcols, mcol in spread:
        draw_fern_frond(c, ox, oy, ang, ln, drp, 3.4, bcols, mcol, pinna_step=2)

    # 3 Coiled Golden-Green Fiddlehead Shoots Rising from the Bracken Mound!
    s_col = (dw[0], cha[3], grn[3])
    h_col = (fol[0], fol[3], grn[4], yel[5])
    draw_fiddlehead(c, 19, 24, 16, 12, -1, 2.1, s_col, h_col)
    draw_fiddlehead(c, 24, 24, 24, 9,   1, 2.3, s_col, h_col)
    draw_fiddlehead(c, 29, 24, 32, 13,  1, 2.0, s_col, h_col)

    return c


# ---------------------------------------------------------------------------
# 7. ph-w02-frn-sil (3x4 = 48x64, Class A)
# Tall slender tree-fern displaying blue-green frosted fronds with dark midribs.
# ---------------------------------------------------------------------------
def make_frn_sil() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    kur = R["kuro"]
    wod = R["wood"]
    tel = R["teal"]
    gls = R["glass"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    fol = R["foliage"]

    draw_scalloped_shadow(c, 24.0, 58.5, 16.5, 4.0)

    # Rear Frosted Blue-Teal Fronds
    sil_back = [tel[0], tel[1], tel[2], tel[4], tel[5]]
    for ang, ln in ((-148, 17.5), (-115, 16.5), (-65, 16.5), (-32, 17.5)):
        draw_fern_frond(c, 24.0, 20.0, ang, ln, 3.0, 3.4, sil_back, kur[0], pinna_step=2)

    # Tall Slender Dark Fibrous Tree-Fern Trunk (x=21..27, y=20..59)
    for y in range(20, 60):
        t = (y - 20) / 39.0
        hw = 1.8 + 1.0 * t + (2.6 * ((t - 0.76) / 0.24) ** 2 if t > 0.76 else 0.0)
        x0, x1 = int(round(24.0 - hw)), int(round(24.0 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 59:
                c.px(x, y, dw[0])
            else:
                u = (x - x0) / max(1, x1 - x0)
                if (x + y) % 3 == 0 and u < 0.55:
                    c.px(x, y, mos[3])  # pale silver-scale hair on trunk
                elif u < 0.4:
                    c.px(x, y, wod[3])
                else:
                    c.px(x, y, dw[1])

    # Foreground Frosted Silver-Teal & Seafoam Fronds with Contrasting Dark Midribs!
    sil_sun = [tel[0], tel[2], tel[4], tel[5], cwh[5]]
    sil_mid = [fol[0], tel[1], gls[4], tel[5], gls[6]]
    sil_fronds = [
        (-174, 20.5, 7.0, 4.0, sil_sun),
        (174,  19.5, 8.8, 3.8, sil_mid),
        (-130, 18.0, 3.5, 3.8, sil_sun),
        (-90,  16.0, 1.5, 3.5, sil_sun),
        (-48,  18.0, 3.5, 3.8, sil_mid),
        (-6,   20.5, 7.2, 4.0, sil_mid),
        (12,   19.0, 9.0, 3.8, sil_mid),
        (140,  16.0, 8.0, 3.6, sil_sun),
        (65,   13.5, 6.8, 3.4, sil_mid),
    ]
    for ang, ln, drp, mp, scols in sil_fronds:
        # Dark midrib (`kur[0]` / `fol[0]`) vividly contrasts against frosted silver-teal leaflets!
        draw_fern_frond(c, 24.0, 19.5, ang, ln, drp, mp, scols, kur[0], pinna_step=2)

    # Frosted silver crozier bud at crown center
    c.ellipse(24.0, 19.5, 2.6, 1.8, tel[0])
    c.ellipse(23.8, 19.2, 1.7, 1.1, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w02-frn-fid (2x2 = 32x32, Class B)
# Cluster of thick spiraling giant fern fiddleheads emerging from dark humus.
# ---------------------------------------------------------------------------
def make_frn_fid() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    sol = R["soil"]
    mos = R["moss"]
    fol = R["foliage"]
    grn = R["green"]
    cha = R["cha"]
    yel = R["yellow"]

    draw_scalloped_shadow(c, 16.0, 27.0, 13.0, 3.6)

    # Rich Dark Humus & Mossy Root Mound (x=4..27, y=22..28)
    c.ellipse(16.0, 25.5, 11.5, 3.2, dw[0])
    c.ellipse(16.0, 25.2, 10.5, 2.4, sol[1])
    c.ellipse(15.0, 24.8, 8.0, 1.8, sol[2])
    for mx, my in ((9, 25), (14, 26), (21, 25)):
        c.ellipse(mx, my, 2.2, 1.1, mos[2])
        c.px(mx, my, mos[4])

    # Small young unfurling basal fern fronds around humus mound
    mini_cols = [fol[0], fol[1], fol[3], grn[4], fol[6]]
    draw_fern_frond(c, 10.0, 24.0, -165, 8.0, 2.5, 2.4, mini_cols, grn[4], pinna_step=2)
    draw_fern_frond(c, 22.0, 24.0, -15,  8.0, 2.5, 2.4, mini_cols, fol[5], pinna_step=2)

    # --- 4 Giant Sculptural Spiraling Jurassic Fern Fiddleheads (Croziers) ---
    # Back-right medium fiddlehead
    draw_fiddlehead(
        c, 19, 24, 21, 11, 1, 2.7,
        (dw[0], cha[2], grn[2]),
        (fol[0], fol[2], fol[4], grn[5]),
    )
    # Tallest Master Center-Left Giant Fiddlehead (y=4..25)
    draw_fiddlehead(
        c, 14, 25, 11, 7, -1, 3.4,
        (dw[0], cha[3], grn[3]),
        (fol[0], fol[3], grn[4], yel[5]),
    )
    # Front-right thick curling fiddlehead
    draw_fiddlehead(
        c, 21, 25, 25, 15, 1, 2.9,
        (dw[0], cha[3], cha[5]),
        (fol[0], fol[3], grn[4], grn[5]),
    )
    # Front-left baby emerging russet-amber fiddlehead bud
    draw_fiddlehead(
        c, 10, 26, 7, 17, -1, 2.2,
        (dw[0], cha[2], cha[5]),
        (dw[0], cha[4], grn[4], yel[5]),
    )

    return c


# ---------------------------------------------------------------------------
# 9. ph-w02-frn-low (2x2 = 32x32, Class B)
# Low spreading rosette of prehistoric sword-ferns and small glossy emerald leaves.
# ---------------------------------------------------------------------------
def make_frn_low() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    tel = R["teal"]
    stn = R["stone"]
    kur = R["kuro"]

    draw_scalloped_shadow(c, 16.0, 23.5, 13.5, 5.5)

    # Small damp mossy basalt pebble tucked beside rosette (x=22..27, y=22..26)
    c.ellipse(24.5, 24.2, 2.8, 1.8, kur[0])
    c.ellipse(24.5, 24.0, 2.0, 1.2, stn[3])
    c.px(24, 23, stn[5])

    # 360-Degree 3/4 Ground-Hugging Rosette of 10 Serrated Sword-Fern Fronds!
    back_f = [fol[0], fol[1], fol[2], lwn[3], fol[5]]
    sun_f = [fol[0], lwn[1], fol[4], grn[4], fol[6]]
    rosette = [
        (-135, 12.5, 1.5, sun_f, grn[5]),
        (-95,  11.0, 1.0, sun_f, grn[5]),
        (-52,  12.0, 1.5, back_f, fol[4]),
        (-172, 13.5, 2.5, sun_f, grn[5]),
        (-10,  13.5, 2.5, back_f, fol[5]),
        (165,  13.5, 3.0, sun_f, grn[4]),
        (18,   13.0, 3.0, back_f, lwn[4]),
        (132,  11.5, 2.5, sun_f, grn[5]),
        (88,   10.5, 2.5, back_f, fol[5]),
        (48,   11.5, 2.5, back_f, fol[4]),
    ]
    for ang, ln, drp, rcols, mcol in rosette:
        draw_fern_frond(c, 15.5, 17.5, ang, ln, drp, 2.9, rcols, mcol, pinna_step=2)

    # Central Cluster of Glossy Broad Emerald Understory Heart-Leaves
    broad_leaves = [
        (13.5, 16.0, 2.6, 1.8, grn[4], fol[6]),
        (17.5, 16.5, 2.6, 1.8, tel[4], tel[5]),
        (15.5, 18.8, 2.8, 1.9, fol[4], grn[5]),
    ]
    for lx, ly, rx_l, ry_l, bcol, hcol in broad_leaves:
        c.ellipse(lx, ly, rx_l + 0.7, ry_l + 0.6, fol[0])
        c.ellipse(lx, ly, rx_l, ry_l, bcol)
        c.px(int(lx - 1), int(ly - 1), hcol)

    return c


# ---------------------------------------------------------------------------
# 10. ph-w02-frn-can (3x4 = 48x64, Class A)
# Overgrown jungle tree-fern column wrapped in broad-leaf creepers and hanging moss.
# ---------------------------------------------------------------------------
def make_frn_can() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    wod = R["wood"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    mos = R["moss"]
    mid = R["midori"]
    tel = R["teal"]

    draw_scalloped_shadow(c, 24.0, 58.5, 18.5, 4.4)

    # Rear Tree-Fern Canopy Fronds
    back_c = [fol[0], fol[1], fol[2], lwn[3], fol[5]]
    for ang, ln in ((-150, 17.0), (-115, 16.0), (-65, 16.0), (-30, 17.0)):
        draw_fern_frond(c, 24.0, 19.0, ang, ln, 3.0, 3.4, back_c, fol[4], pinna_step=2)

    # Thick Ancient Overgrown Tree-Fern & Jungle Column Trunk (x=17..31, y=19..59)
    for y in range(19, 60):
        t = (y - 19) / 40.0
        hw = 3.8 + 1.4 * t + (3.6 * ((t - 0.74) / 0.26) ** 2 if t > 0.74 else 0.0)
        x0, x1 = int(round(24.0 - hw)), int(round(24.0 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 59:
                c.px(x, y, dw[0])
            else:
                u = (x - x0) / max(1, x1 - x0)
                if (x * 3 + y * 5) % 4 == 0 and u < 0.6:
                    c.px(x, y, mos[2])
                elif u < 0.38:
                    c.px(x, y, wod[3])
                elif u < 0.74:
                    c.px(x, y, dw[3])
                else:
                    c.px(x, y, dw[1])

    # --- Broad-Leaf Jurassic Creeper Vines (Monstera/Philodendron style) Spiraling Up Column! ---
    c.line(17, 57, 29, 43, dw[0])
    c.line(17, 56, 29, 42, grn[2])
    c.line(29, 42, 18, 28, dw[0])
    c.line(29, 41, 18, 27, grn[3])

    creeper_leaves = [
        (17.5, 53.0, 4.2, 2.6, True),
        (23.5, 48.0, 4.0, 2.5, True),
        (29.5, 42.5, 4.2, 2.6, False),
        (23.5, 36.5, 4.2, 2.6, True),
        (17.5, 31.0, 4.4, 2.7, True),
        (28.5, 30.5, 3.8, 2.4, False),
        (29.5, 55.0, 4.5, 2.6, False),
    ]
    for lx, ly, rx_l, ry_l, is_lit in creeper_leaves:
        c.ellipse(lx, ly, rx_l + 0.8, ry_l + 0.7, fol[0])
        c.ellipse(lx, ly, rx_l, ry_l, grn[3] if is_lit else tel[2])
        # Notched Monstera leaf fenestration slits & sunlit central vein!
        c.hline(int(lx - rx_l + 1), int(lx + rx_l - 1), int(ly), grn[5] if is_lit else tel[4])
        c.px(int(lx - 1), int(ly - 1), fol[6] if is_lit else tel[4])
        c.px(int(lx + 1), int(ly + 1), fol[0])  # fenestration notch!

    # Hanging Pale Jungle Moss & Aerial Vine Curtains Draping Below Canopy (y=20..36)
    moss_strands = [(9, 22, 11), (13, 23, 9), (34, 23, 10), (38, 22, 12), (15, 25, 7), (32, 24, 8)]
    for mx, my0, mlen in moss_strands:
        for dy in range(mlen):
            col_m = mid[6] if dy == mlen - 1 else (mos[4] if dy % 2 == 0 else mos[2])
            c.px(mx, my0 + dy, col_m)

    # Explosive Multi-Layered Tree-Fern & Liana Crown at Top (y=2..27)
    sun_c = [fol[0], lwn[1], fol[4], grn[4], fol[6]]
    mid_c = [fol[0], fol[1], lwn[2], fol[5], grn[5]]
    crown_fronds = [
        (-174, 20.5, 6.5, 4.2, sun_c, grn[5]),
        (172,  19.0, 8.0, 4.0, mid_c, fol[5]),
        (-132, 18.0, 3.0, 3.8, sun_c, grn[5]),
        (-88,  15.5, 1.2, 3.6, sun_c, grn[5]),
        (-46,  18.0, 3.2, 3.8, mid_c, fol[5]),
        (-6,   20.5, 6.8, 4.2, mid_c, fol[4]),
        (15,   18.5, 8.5, 3.8, mid_c, lwn[4]),
        (135,  14.5, 7.0, 3.5, sun_c, grn[4]),
        (68,   13.5, 6.5, 3.5, mid_c, fol[5]),
    ]
    for ang, ln, drp, mp, ccols, mcol in crown_fronds:
        draw_fern_frond(c, 24.0, 18.5, ang, ln, drp, mp, ccols, mcol, pinna_step=2)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w02-frn-gnt", 3, 4, "Class A", make_frn_gnt),
    ("ph-w02-frn-cyc", 3, 3, "Class A", make_frn_cyc),
    ("ph-w02-frn-dbl", 3, 3, "Class A", make_frn_dbl),
    ("ph-w02-frn-plm", 3, 4, "Class A", make_frn_plm),
    ("ph-w02-frn-ben", 3, 3, "Class A", make_frn_ben),
    ("ph-w02-frn-clm", 3, 2, "Class B", make_frn_clm),
    ("ph-w02-frn-sil", 3, 4, "Class A", make_frn_sil),
    ("ph-w02-frn-fid", 2, 2, "Class B", make_frn_fid),
    ("ph-w02-frn-low", 2, 2, "Class B", make_frn_low),
    ("ph-w02-frn-can", 3, 4, "Class A", make_frn_can),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH02 Jurassic Flora & Jungle - Batch ph02_b02 Giant Tree Ferns, Cycads, Prehistoric Palms & Fiddleheads (4x QA)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w02-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 10
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
