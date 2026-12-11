#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE04 batch de04_b01.

Slug: de04_oasis_nomad_dunes / Batch: de04_b01
Title: 대추야자·무화과·아카시아 오아시스 수목군 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered multi-lobed organic foliage
(radiating serrated palm frond plumes with golden date bunches, wide tiered acacia/fig/olive
leaf clouds with sunlit highlights and deep shadowed crevices — zero smooth lollipop blobs).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "de04_b01"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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
# Botanical Pixel-Art Helpers: Oasis Shadows, Ringed Palm Trunks, Feathery
# Serrated Frond Plumes, Date Bunches, and Multi-Lobed Canopy Clouds
# ---------------------------------------------------------------------------
def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Two-tone scalloped pixel-art ground shadow."""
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
            jag = 0.09 * math.sin(ang * 13.0) + 0.05 * math.cos(ang * 8.0)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.76 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_oasis_turf_base(c: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 1) -> None:
    """Sandy oasis hummock with desert grass blades around trunk base."""
    earth = R["earth"]
    straw = R["straw"]
    fol = R["foliage"]
    ink = R["ink"]
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            jag = 0.12 * math.sin(x * 1.7 + seed)
            d = math.hypot(dx, dy)
            if d <= 1.0 + jag:
                if d > 0.84 + jag:
                    c.px(x, y, ink[1] if dy > 0 else earth[0])
                elif dx + dy < -0.25:
                    c.px(x, y, straw[4] if (x + y) % 3 == 0 else earth[4])
                elif dx + dy < 0.3:
                    c.px(x, y, earth[3])
                else:
                    c.px(x, y, earth[1])
    # Sprouting oasis grass tufts
    for i in range(-rx + 2, rx - 1, 3):
        gx = cx + i
        gy = cy + ((i * 7 + seed) % 3) - 1
        h = 2 + ((abs(i) + seed) % 3)
        c.vline(gx, gy - h, gy, fol[2] if i > 0 else fol[4])
        c.px(gx - 1, gy - h, fol[5] if i <= 0 else fol[3])


def draw_palm_trunk(
    c: Canvas,
    pts: list[tuple[float, float, float]],
    bark_cols: list[RGBA],
    seed: int = 1,
) -> None:
    """Curved ringed desert date-palm trunk with diamond leaf-scar armor texture.

    pts: list of (cx, y, half_width) from top to bottom.
    bark_cols: [c_out, c_shd, c_mid, c_lit, c_hi]
    """
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    y_top = int(round(pts[0][1]))
    y_bot = int(round(pts[-1][1]))
    for y in range(y_top, y_bot + 1):
        # Piecewise linear + cosine smooth interpolation across control points
        cx, hw = pts[-1][0], pts[-1][2]
        for idx in range(len(pts) - 1):
            x_a, y_a, w_a = pts[idx]
            x_b, y_b, w_b = pts[idx + 1]
            if y_a <= y <= y_b:
                t = (y - y_a) / max(1.0, y_b - y_a)
                cx = x_a + (x_b - x_a) * t
                hw = w_a + (w_b - w_a) * t
                break
        # Subtle ring bulge every 3px
        ring_phase = (y + seed) % 3
        bulge = 0.35 if ring_phase == 1 else 0.0
        x0 = int(round(cx - hw - bulge))
        x1 = int(round(cx + hw + bulge))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, c_out)
                continue
            u = (x - x0) / span
            # Diamond leaf-scar pattern
            scar = ((x + (y // 2) + seed) % 3 == 0) or (ring_phase == 0)
            if ring_phase == 0:
                col = c_shd if u > 0.42 else c_mid
            elif u < 0.30:
                col = c_hi if not scar else c_lit
            elif u < 0.64:
                col = c_lit if not scar else c_mid
            elif u < 0.84:
                col = c_mid
            else:
                col = c_shd
            c.px(x, y, col)


def draw_date_bunch(c: Canvas, sx: int, sy: int, dx: int, dy: int) -> None:
    """Golden-amber hanging date cluster on a branched orange stalk."""
    org = R["orange"]
    yel = R["yellow"]
    ink = R["ink"]
    bx = sx + dx
    by = sy + dy
    c.line(sx, sy, bx, by, org[3])
    # Cluster of individual 1-2px plump dates with dark crevices and sunlit gold tops
    offsets = [
        (0, 0, yel[4]), (-1, 1, yel[3]), (1, 1, org[4]),
        (-2, 2, yel[4]), (0, 2, org[3]), (2, 2, org[2]),
        (-2, 3, org[4]), (-1, 3, yel[5]), (1, 3, org[3]), (2, 3, ink[1]),
        (-1, 4, org[3]), (0, 4, yel[4]), (1, 4, org[2]),
        (0, 5, org[1]), (-1, 5, ink[1]),
    ]
    for ox, oy, col in offsets:
        c.px(bx + ox, by + oy, col)


def draw_palm_frond(
    c: Canvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    pinna_len: float,
    cols: list[RGBA],
    lit_top: bool = True,
    seed: int = 1,
) -> None:
    """Draw a radiating, arching, serrated feathery palm frond plume.

    cols: [c_out, c_deep, c_mid, c_bright, c_tip, c_rachis]
    Draws serrated pinnae leaflets angled off the arching central spine so the
    crown reads unmistakably as feathery palm fronds, NEVER a round blob.
    """
    c_out, c_deep, c_mid, c_bright, c_tip, c_rachis = cols
    rad = math.radians(angle_deg)
    vx = math.cos(rad)
    vy = math.sin(rad)

    steps = max(8, int(length * 1.5))
    spine_pts: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        spine_pts.append((px, py, t))

    # Draw serrated pinnae leaflets along both sides of the spine
    for idx in range(2, len(spine_pts) - 1, 2):
        px, py, t = spine_pts[idx]
        # Tangent direction
        nx_p, ny_p, _ = spine_pts[min(len(spine_pts) - 1, idx + 1)]
        tx = nx_p - px
        ty = ny_p - py
        tlen = max(0.01, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen

        # Envelope tapers at base and frond tip
        env = math.sin(math.pi * min(1.0, 0.12 + t * 0.88))
        plen = max(1.8, pinna_len * env)

        # Pinnae sweep slightly forward toward frond tip and droop downward with gravity
        for side in (-1.0, 1.0):
            # Perpendicular normal
            nx = -ty * side
            ny = tx * side
            # Sweep forward + gravity pull (+y)
            lx = tx * 0.42 + nx * 0.82
            ly = ty * 0.42 + ny * 0.72 + 0.36
            llen = max(0.01, math.hypot(lx, ly))
            lx /= llen
            ly /= llen

            p_steps = max(2, int(round(plen)))
            is_upper_side = (ly < 0.15) or (side * vx < 0 and vy < 0.2)
            for s in range(1, p_steps + 1):
                st = s / p_steps
                qx = int(round(px + lx * s))
                qy = int(round(py + ly * s + 0.22 * st * s))
                if s == p_steps:
                    col = c_out if qy > y0 + 4 else c_deep
                elif s == 1:
                    col = c_bright if (lit_top and is_upper_side) else c_mid
                else:
                    if lit_top and (is_upper_side or t < 0.45):
                        col = c_tip if (s == 2 and (idx + seed) % 4 != 0) else c_bright
                    else:
                        col = c_mid if s < p_steps - 1 else c_deep
                c.px(qx, qy, col)
                # Slight 1px thickness near leaflet base so frond body has rich volume without merging into a blob
                if s <= max(1, p_steps - 2) and plen >= 4.0:
                    c.px(int(round(px + lx * s + tx * 0.7)), qy, c_mid if lit_top else c_deep)

    # Central rachis midrib drawn crisp on top
    for px, py, t in spine_pts:
        ix, iy = int(round(px)), int(round(py))
        if t > 0.92:
            c.px(ix, iy, c_deep)
        elif lit_top and t < 0.78:
            c.px(ix, iy, c_rachis)
        else:
            c.px(ix, iy, c_bright if lit_top else c_mid)


def draw_flared_bark_trunk(
    c: Canvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    w_top: float,
    w_mid: float,
    w_root: float,
    bark_cols: list[RGBA],
    style: str = "gnarled",
    seed: int = 1,
) -> None:
    """Textured oasis hardwood trunk (acacia / fig / olive) with flared 3/4 roots."""
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        wobble = 1.4 * math.sin(t * math.pi * 2.0 + seed) if style == "gnarled" else 0.0
        cx = cx_top + (cx_bot - cx_top) * (0.5 - 0.5 * math.cos(t * math.pi)) + wobble
        if t < 0.70:
            hw = w_top + (w_mid - w_top) * (t / 0.70)
        else:
            rt = (t - 0.70) / 0.30
            hw = w_mid + (w_root - w_mid) * (rt * rt)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if t > 0.88 and span >= 8:
                rel_c = (x - cx) / max(1.0, hw)
                if 0.20 < abs(rel_c) < 0.44 and t > 0.92:
                    continue
            if x == x0 or x == x1:
                c.px(x, y, c_out)
                continue
            u = (x - x0) / span
            flute = ((x + (y // 3) + seed) % 3) == 0
            knot = (style == "gnarled") and (0.35 < t < 0.62) and (0.36 < u < 0.62) and ((y + seed) % 7 < 3)
            if knot:
                col = c_out if ((y + seed) % 7 == 1) else c_shd
            elif u < 0.28:
                col = c_hi if not flute else c_lit
            elif u < 0.60:
                col = c_lit if not flute else c_mid
            elif u < 0.82:
                col = c_mid if not flute else c_shd
            else:
                col = c_shd
            c.px(x, y, col)


def draw_thick_branch(c: Canvas, x0: int, y0: int, x1: int, y1: int, out: RGBA, shd: RGBA, lit: RGBA) -> None:
    """Woody bough visible between multi-lobed foliage clouds."""
    c.line(x0, y0 + 1, x1, y1 + 1, out)
    c.line(x0, y0 - 1, x1, y1 - 1, shd)
    c.line(x0, y0, x1, y1, lit)


def draw_serrated_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.25,
    flat_bottom: float = 0.0,
    light_bias: tuple[float, float] = (-0.32, -0.36),
) -> None:
    """Multi-tufted serrated pixel-art foliage lobe/puff (NEVER a smooth oval blob!).

    cols = [c0_outline, c1_deep_crevice, c2_dark_mid, c3_mid, c4_bright, c5_sun_tip]
    """
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.42) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.73) % 6.28
    p2 = (seed * 2.91) % 6.28
    p3 = (seed * 4.17) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if flat_bottom > 0.0 and dy > 0.0:
                dy = dy * (1.0 + flat_bottom)
            ang = math.atan2(dy, dx)
            tooth = (
                spikiness * 0.55 * math.sin(ang * 7.0 + p1)
                + spikiness * 0.35 * math.cos(ang * 13.0 + p2)
                + spikiness * 0.22 * math.sin(ang * 19.0 + p3)
            )
            if math.hypot(dx, dy) <= 1.0 + tooth:
                mask.add((x, y))

    lx_b, ly_b = light_bias
    for x, y in mask:
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if is_edge:
            if dx + dy < -0.55 and ((x + y + seed) % 3 != 0):
                c.px(x, y, c2)
            elif dx + dy < 0.15:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 31 + gy * 17 + seed * 7) % 17) / 17.0 - 0.5
        notch = ((x * 13 + y * 29 + seed * 5) % 11 == 0) and (dy > -0.1)

        illum = -(dx * 0.52 + dy * 0.68) + tuft * 0.38
        dist_light = math.hypot(dx - lx_b, dy - ly_b)
        illum += max(0.0, 0.45 - dist_light * 0.42)

        if notch and illum < 0.25:
            col = c1
        elif illum > 0.66:
            col = c5
        elif illum > 0.36:
            col = c4
        elif illum > 0.06:
            col = c3
        elif illum > -0.26:
            col = c2
        else:
            col = c1
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 10 Oasis Tree & Palm Generators (de04_b01)
# ---------------------------------------------------------------------------
def make_tre_plm() -> Canvas:
    """de-w04-tre-plm (4x5 = 64x80): Tall curved ringed date palm with emerald fronds & golden dates."""
    c = Canvas(4, 5)
    fol = R["foliage"]
    grn = R["green"]
    ced = R["cedar"]
    wod = R["wood"]
    strw = R["straw"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 33.0, 72.5, 19.5, 5.2)
    draw_oasis_turf_base(c, 33, 72, 11, 4, seed=11)

    # Graceful S-curved ringed trunk
    bark = [ink[0], wod[2], ced[2], ced[4], ced[6]]
    pts = [
        (29.0, 22.0, 2.7),
        (26.5, 36.0, 2.9),
        (28.0, 52.0, 3.3),
        (32.5, 67.0, 4.1),
        (33.5, 73.0, 5.4),
    ]
    draw_palm_trunk(c, pts, bark, seed=5)

    # Fibrous golden-brown crownshaft collar at (29, 22)
    for dy in range(-2, 4):
        w = 4 if dy < 1 else 3
        for dx in range(-w, w + 1):
            col = ink[0] if abs(dx) == w else (strw[3] if dx < 0 else ced[2])
            c.px(29 + dx, 23 + dy, col)

    # Back-tier shadowed palm fronds
    back_cols = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[4]]
    for ang, ln, drp, sd in [
        (-155, 22.0, 9.0, 1),
        (-118, 19.0, 6.0, 2),
        (-62, 19.0, 6.5, 3),
        (-22, 23.0, 9.5, 4),
        (165, 20.0, 11.0, 5),
        (18, 21.0, 11.5, 6),
    ]:
        draw_palm_frond(c, 29.0, 21.0, ang, ln, drp, 5.2, back_cols, lit_top=False, seed=sd)

    # Mid & upper sunlit emerald palm frond plumes
    mid_cols = [fol[0], fol[1], fol[3], fol[4], fol[5], fol[6]]
    sun_cols = [fol[0], fol[2], grn[3], fol[5], fol[6], strw[5]]
    for ang, ln, drp, cols_use, sd in [
        (142, 21.0, 10.5, mid_cols, 11),
        (38, 22.0, 10.5, mid_cols, 12),
        (-175, 24.5, 8.5, sun_cols, 13),
        (-138, 22.5, 6.5, sun_cols, 14),
        (-92, 17.5, 4.0, sun_cols, 15),
        (-44, 22.5, 7.0, sun_cols, 16),
        (-4, 24.5, 9.0, mid_cols, 17),
        (108, 14.5, 8.5, mid_cols, 18),
        (72, 15.0, 8.5, mid_cols, 19),
    ]:
        draw_palm_frond(c, 29.0, 20.0, ang, ln, drp, 5.6, cols_use, lit_top=True, seed=sd)

    # Heavy golden date clusters hanging visibly beneath the upper frond arch
    draw_date_bunch(c, 27, 23, -5, 5)
    draw_date_bunch(c, 31, 23, 5, 5)
    draw_date_bunch(c, 29, 24, 0, 6)

    return c


def make_tre_twp() -> Canvas:
    """de-w04-tre-twp (4x5 = 64x80): Twin leaning oasis palms sharing overlapping frond crowns."""
    c = Canvas(4, 5)
    fol = R["foliage"]
    grn = R["green"]
    ced = R["cedar"]
    wod = R["wood"]
    strw = R["straw"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 32.0, 73.0, 23.0, 5.5)
    draw_oasis_turf_base(c, 32, 72, 14, 4, seed=23)

    bark_a = [ink[0], wod[2], ced[2], ced[4], ced[6]]
    bark_b = [ink[0], wod[1], ced[1], ced[3], ced[5]]

    # Right shorter palm trunk leaning right
    pts_r = [
        (45.0, 34.0, 2.3),
        (43.0, 47.0, 2.6),
        (39.0, 60.0, 3.0),
        (35.0, 72.5, 4.2),
    ]
    draw_palm_trunk(c, pts_r, bark_b, seed=9)

    # Left taller palm trunk leaning up-left
    pts_l = [
        (20.0, 21.0, 2.5),
        (21.5, 36.0, 2.8),
        (25.0, 53.0, 3.2),
        (29.5, 72.5, 4.6),
    ]
    draw_palm_trunk(c, pts_l, bark_a, seed=3)

    # Crown collars
    c.rect(17, 20, 23, 23, ced[3])
    c.rect(42, 33, 47, 36, ced[2])

    back_cols = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[4]]
    sun_l = [fol[0], fol[2], fol[3], fol[5], fol[6], strw[5]]
    sun_r = [grn[0], grn[1], grn[2], grn[4], fol[6], strw[5]]

    # Right palm crown (y ~ 33)
    for ang, ln, drp, sd in [(-150, 16, 6, 1), (-75, 15, 5, 2), (-18, 17, 7, 3), (25, 16, 8, 4)]:
        draw_palm_frond(c, 45.0, 33.0, ang, ln, drp, 4.4, back_cols, lit_top=False, seed=sd)
    for ang, ln, drp, sd in [
        (-172, 17.5, 6.5, 5), (-120, 16.5, 4.5, 6), (-45, 17.0, 5.5, 7),
        (4, 17.0, 7.5, 8), (145, 15.0, 8.0, 9), (60, 13.5, 7.5, 10),
    ]:
        draw_palm_frond(c, 45.0, 32.5, ang, ln, drp, 4.7, sun_r, lit_top=True, seed=sd)
    draw_date_bunch(c, 43, 34, -3, 4)
    draw_date_bunch(c, 47, 34, 3, 4)

    # Left taller palm crown (y ~ 20, overlaps slightly above right crown)
    for ang, ln, drp, sd in [(-158, 18, 7, 21), (-65, 18, 6, 22), (-15, 20, 8, 23), (155, 17, 9, 24)]:
        draw_palm_frond(c, 20.0, 20.5, ang, ln, drp, 4.8, back_cols, lit_top=False, seed=sd)
    for ang, ln, drp, sd in [
        (-176, 18.5, 7.0, 25), (-132, 18.5, 5.0, 26), (-90, 15.5, 3.5, 27),
        (-38, 20.0, 6.5, 28), (10, 19.5, 8.5, 29), (132, 16.5, 8.5, 30), (78, 13.5, 7.5, 31),
    ]:
        draw_palm_frond(c, 20.0, 19.5, ang, ln, drp, 5.0, sun_l, lit_top=True, seed=sd)
    draw_date_bunch(c, 18, 22, -4, 4)
    draw_date_bunch(c, 22, 22, 4, 4)

    return c


def make_tre_aca() -> Canvas:
    """de-w04-tre-aca (4x4 = 64x64): Sculptural twisted-trunk desert acacia with tiered umbrella canopy."""
    c = Canvas(4, 4)
    mos = R["moss"]
    fol = R["foliage"]
    wod = R["wood"]
    ced = R["cedar"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 32.0, 57.5, 24.5, 4.8)
    draw_oasis_turf_base(c, 31, 57, 11, 3, seed=31)

    bark = [ink[0], wod[1], wod[3], ced[3], ced[5]]
    draw_flared_bark_trunk(c, 29.0, 31.0, 32, 57, 3.0, 3.6, 6.2, bark, style="gnarled", seed=7)

    # Diagonal umbrella acacia boughs fanning out to support flat-topped tiers
    draw_thick_branch(c, 29, 36, 12, 24, ink[0], wod[2], ced[4])
    draw_thick_branch(c, 29, 34, 23, 18, ink[0], wod[2], ced[4])
    draw_thick_branch(c, 30, 34, 41, 17, ink[0], wod[2], ced[3])
    draw_thick_branch(c, 30, 37, 51, 25, ink[0], wod[2], ced[3])
    draw_thick_branch(c, 18, 28, 8, 23, ink[0], wod[2], ced[4])
    draw_thick_branch(c, 43, 28, 55, 24, ink[0], wod[2], ced[3])

    aca_back = [mos[0], mos[1], mos[2], mos[3], mos[4], mos[4]]
    aca_mid = [mos[0], mos[1], fol[2], mos[3], mos[4], mos[5]]
    aca_sun = [mos[0], mos[1], mos[3], fol[4], mos[4], mos[5]]

    # Lower outer umbrella pads (wide, shallow, flat-bottomed multi-lobed tiers)
    draw_serrated_puff(c, 12.0, 23.5, 10.0, 4.6, aca_back, seed=41, spikiness=0.26, flat_bottom=0.55)
    draw_serrated_puff(c, 51.5, 24.5, 10.5, 4.6, aca_back, seed=42, spikiness=0.26, flat_bottom=0.55)
    draw_serrated_puff(c, 9.5, 21.5, 8.5, 4.2, aca_mid, seed=43, spikiness=0.28, flat_bottom=0.45)
    draw_serrated_puff(c, 53.0, 22.5, 8.8, 4.2, aca_mid, seed=44, spikiness=0.28, flat_bottom=0.45)

    # Mid-level spreading acacia pads (leaving airy gaps to show branches!)
    draw_serrated_puff(c, 23.0, 20.5, 11.5, 4.8, aca_back, seed=45, spikiness=0.25, flat_bottom=0.50)
    draw_serrated_puff(c, 41.0, 20.5, 11.5, 4.8, aca_back, seed=46, spikiness=0.25, flat_bottom=0.50)
    draw_serrated_puff(c, 18.5, 17.5, 10.5, 4.5, aca_sun, seed=47, spikiness=0.27, flat_bottom=0.42)
    draw_serrated_puff(c, 44.0, 18.0, 10.5, 4.5, aca_mid, seed=48, spikiness=0.27, flat_bottom=0.42)

    # Top sunlit umbrella crown table
    draw_serrated_puff(c, 31.5, 13.5, 14.5, 5.2, aca_mid, seed=49, spikiness=0.26, flat_bottom=0.48)
    draw_serrated_puff(c, 25.0, 11.2, 10.5, 4.4, aca_sun, seed=50, spikiness=0.28, flat_bottom=0.38)
    draw_serrated_puff(c, 37.5, 11.8, 10.0, 4.3, aca_sun, seed=51, spikiness=0.28, flat_bottom=0.38)
    draw_serrated_puff(c, 30.5, 9.5, 8.5, 3.6, aca_sun, seed=52, spikiness=0.30, flat_bottom=0.35)

    return c


def make_tre_fig() -> Canvas:
    """de-w04-tre-fig (4x5 = 64x80): Broad lush oasis fig tree with multi-lobed emerald puffs & purple figs."""
    c = Canvas(4, 5)
    fol = R["foliage"]
    grn = R["green"]
    stn = R["stone"]
    ced = R["cedar"]
    pnk = R["pink"]
    mpl = R["maple"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 32.0, 72.5, 25.0, 5.6)
    draw_oasis_turf_base(c, 32, 72, 14, 4, seed=61)

    # Pale gray-brown muscular buttressed fig trunk
    bark = [ink[0], stn[1], stn[2], ced[4], stn[5]]
    draw_flared_bark_trunk(c, 31.5, 32.0, 42, 72, 4.8, 5.6, 9.5, bark, style="gnarled", seed=14)
    draw_thick_branch(c, 30, 48, 16, 37, ink[0], stn[1], stn[4])
    draw_thick_branch(c, 34, 48, 48, 38, ink[0], stn[1], stn[4])
    draw_thick_branch(c, 31, 44, 24, 29, ink[0], stn[1], stn[4])
    draw_thick_branch(c, 33, 44, 40, 29, ink[0], stn[1], stn[4])

    fig_back = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[4]]
    fig_mid = [fol[0], fol[1], fol[2], fol[4], fol[5], fol[6]]
    fig_sun = [fol[0], fol[2], grn[2], fol[4], fol[5], fol[6]]

    # Deep back silhouette clusters
    for cx, cy, rx, ry, sd in [
        (14.0, 37.0, 10.0, 7.5, 71),
        (50.0, 37.5, 10.0, 7.5, 72),
        (32.0, 39.5, 13.0, 7.5, 73),
        (20.0, 25.0, 11.5, 8.0, 74),
        (44.0, 25.5, 11.5, 8.0, 75),
    ]:
        draw_serrated_puff(c, cx, cy, rx, ry, fig_back, seed=sd, spikiness=0.25)

    # Mid billowing multi-lobed leaf clusters
    for cx, cy, rx, ry, sd in [
        (13.5, 32.0, 9.5, 7.0, 76),
        (25.0, 34.5, 10.0, 7.2, 77),
        (39.5, 35.0, 10.0, 7.2, 78),
        (50.5, 32.5, 9.5, 7.0, 79),
        (18.5, 20.5, 10.0, 7.2, 80),
        (45.0, 21.5, 10.0, 7.2, 81),
        (32.0, 24.5, 11.5, 8.0, 82),
    ]:
        draw_serrated_puff(c, cx, cy, rx, ry, fig_mid, seed=sd, spikiness=0.27)

    # Sunlit upper emerald crown lobes
    for cx, cy, rx, ry, sd in [
        (24.0, 15.0, 9.5, 6.8, 83),
        (39.0, 15.5, 9.5, 6.8, 84),
        (31.5, 11.5, 10.0, 6.5, 85),
        (28.0, 19.5, 8.5, 6.0, 86),
    ]:
        draw_serrated_puff(c, cx, cy, rx, ry, fig_sun, seed=sd, spikiness=0.28)

    # Plump purple-crimson ripe figs hanging in clusters among the leaf lobes
    fig_spots = [
        (13, 35), (16, 37), (23, 38), (27, 36), (37, 38), (41, 36), (49, 35),
        (19, 26), (25, 28), (33, 29), (43, 27), (27, 19), (38, 20), (31, 15),
    ]
    for fx, fy in fig_spots:
        c.px(fx, fy - 1, fol[5])  # tiny green stem
        c.px(fx, fy, pnk[2])
        c.px(fx + 1, fy, mpl[2])
        c.px(fx, fy + 1, pnk[1])
        c.px(fx + 1, fy + 1, pnk[0])
        c.px(fx, fy, pnk[4])  # sunlit skin glint

    return c


def make_tre_oli() -> Canvas:
    """de-w04-tre-oli (3x4 = 48x64): Gnarled pale-barked ancient olive tree with silvery-green crowns."""
    c = Canvas(3, 4)
    mid = R["midori"]
    mos = R["moss"]
    stn = R["stone"]
    crm = R["cream"]
    nav = R["navy"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 57.5, 18.0, 4.5)
    draw_oasis_turf_base(c, 24, 57, 10, 3, seed=91)

    # Ancient gnarled silvery-ash trunk with hollow split
    bark = [ink[0], stn[1], stn[3], stn[5], crm[5]]
    draw_flared_bark_trunk(c, 22.5, 24.5, 32, 57, 3.8, 4.6, 7.4, bark, style="gnarled", seed=22)
    # Dark ancient bark hollow crevice
    c.vline(24, 43, 50, ink[0])
    c.vline(25, 44, 49, stn[1])

    # Twisted pale olive branches separating into distinct silvery crowns
    draw_thick_branch(c, 22, 36, 11, 25, ink[0], stn[2], stn[5])
    draw_thick_branch(c, 25, 35, 36, 25, ink[0], stn[2], stn[5])
    draw_thick_branch(c, 23, 33, 23, 18, ink[0], stn[2], crm[5])

    oli_back = [mid[0], mid[1], mid[2], mid[4], mid[5], mid[6]]
    oli_sun = [mid[0], mid[2], mid[4], mid[5], mid[6], mid[7]]

    # Left silvery crown
    draw_serrated_puff(c, 11.5, 25.0, 8.5, 5.8, oli_back, seed=92, spikiness=0.28, flat_bottom=0.25)
    draw_serrated_puff(c, 12.5, 21.5, 7.5, 5.2, oli_sun, seed=93, spikiness=0.30)

    # Right silvery crown
    draw_serrated_puff(c, 36.0, 25.5, 8.5, 5.8, oli_back, seed=94, spikiness=0.28, flat_bottom=0.25)
    draw_serrated_puff(c, 35.0, 22.0, 7.5, 5.2, oli_sun, seed=95, spikiness=0.30)

    # Upper central ancient olive crown
    draw_serrated_puff(c, 23.5, 17.0, 10.5, 6.2, oli_back, seed=96, spikiness=0.27)
    draw_serrated_puff(c, 20.0, 13.5, 8.0, 5.2, oli_sun, seed=97, spikiness=0.30)
    draw_serrated_puff(c, 27.5, 14.0, 7.8, 5.0, oli_sun, seed=98, spikiness=0.30)

    # Tiny dark purple-black & green olives tucked into the silvery leaves
    for ox, oy, col in [
        (10, 24, nav[1]), (15, 23, mos[3]), (34, 25, nav[1]), (38, 23, mos[4]),
        (20, 16, nav[1]), (26, 17, mos[3]), (23, 13, nav[2]),
    ]:
        c.px(ox, oy, col)
        c.px(ox, oy + 1, ink[1])

    return c


def make_tre_yng() -> Canvas:
    """de-w04-tre-yng (2x3 = 32x48): Compact young date palm bursting with bright arching green fronds."""
    c = Canvas(2, 3)
    fol = R["foliage"]
    grn = R["green"]
    ced = R["cedar"]
    wod = R["wood"]
    strw = R["straw"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 42.5, 11.5, 3.4)
    draw_oasis_turf_base(c, 16, 42, 8, 3, seed=105)

    # Stout pineapple-like diamond-scarred young palm bulb base
    bark = [ink[0], wod[2], ced[2], ced[4], strw[4]]
    pts = [
        (16.0, 29.0, 2.6),
        (16.0, 36.0, 3.8),
        (16.0, 42.0, 4.4),
    ]
    draw_palm_trunk(c, pts, bark, seed=17)

    back_cols = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]]
    sun_cols = [fol[0], fol[2], grn[3], fol[5], fol[6], strw[5]]

    for ang, ln, drp, sd in [(-152, 12.5, 5.0, 1), (-28, 12.5, 5.0, 2), (160, 11.5, 6.0, 3), (20, 11.5, 6.0, 4)]:
        draw_palm_frond(c, 16.0, 29.0, ang, ln, drp, 3.6, back_cols, lit_top=False, seed=sd)

    for ang, ln, drp, sd in [
        (-132, 14.5, 4.5, 5),
        (-105, 16.0, 3.0, 6),
        (-75, 16.0, 3.0, 7),
        (-48, 14.5, 4.5, 8),
        (-170, 12.5, 6.0, 9),
        (-10, 12.5, 6.0, 10),
        (-90, 13.0, 2.0, 11),
    ]:
        draw_palm_frond(c, 16.0, 28.0, ang, ln, drp, 4.0, sun_cols, lit_top=True, seed=sd)

    return c


def make_tre_ded() -> Canvas:
    """de-w04-tre-ded (3x4 = 48x64): Twisted sun-bleached pale dead desert acacia snag in cracked ochre rock."""
    c = Canvas(3, 4)
    crm = R["cream"]
    stn = R["stone"]
    ced = R["cedar"]
    sol = R["soil"]
    mos = R["moss"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 57.5, 16.5, 4.2)

    # Cracked ochre sandstone & dry desert rock mound at base
    rock_pts = [(8, 57), (12, 51), (20, 49), (30, 50), (38, 53), (40, 58), (28, 60), (14, 59)]
    c.polygon(rock_pts, ced[2])
    c.polygon([(11, 55), (14, 51), (22, 50), (27, 53), (18, 56)], ced[4])
    c.polygon([(27, 52), (34, 52), (37, 56), (29, 57)], sol[2])
    # Rock outline & deep dry fissures
    for x in range(7, 42):
        for y in range(48, 62):
            if c.buf[y, x, 3] == 255:
                if (
                    c.buf[y - 1, x, 3] == 0
                    or c.buf[y + 1, x, 3] == 0
                    or c.buf[y, x - 1, 3] == 0
                    or c.buf[y, x + 1, 3] == 0
                ):
                    c.px(x, y, ink[0])
    c.line(17, 52, 20, 58, ink[1])
    c.line(29, 51, 32, 57, ink[1])
    c.hline(14, 21, 51, ced[5])

    # Sun-bleached bone-pale twisted dead trunk
    bleached = [ink[0], stn[2], crm[2], crm[4], crm[6]]
    draw_flared_bark_trunk(c, 22.0, 24.5, 25, 53, 2.6, 3.6, 6.2, bleached, style="gnarled", seed=33)

    # Helper for jagged tapering dead branches with outline & sunlit top edge
    def dead_limb(pts: list[tuple[int, int]], w0: float) -> None:
        for idx in range(len(pts) - 1):
            x_a, y_a = pts[idx]
            x_b, y_b = pts[idx + 1]
            steps = max(2, int(math.hypot(x_b - x_a, y_b - y_a) * 1.5))
            for s in range(steps + 1):
                t = s / steps
                gt = (idx + t) / (len(pts) - 1)
                px = int(round(x_a + (x_b - x_a) * t))
                py = int(round(y_a + (y_b - y_a) * t))
                r = max(0, int(round(w0 * (1.0 - gt * 0.85))))
                for dy in range(-r - 1, r + 2):
                    for dx in range(-r - 1, r + 2):
                        if abs(dx) + abs(dy) <= r + 1:
                            qx, qy = px + dx, py + dy
                            if abs(dx) == r + 1 or abs(dy) == r + 1 or abs(dx) + abs(dy) == r + 1:
                                if c.buf[qy, qx, 3] == 0:
                                    c.px(qx, qy, ink[0])
                            elif dy < 0 or dx < 0:
                                c.px(qx, qy, crm[5])
                            else:
                                c.px(qx, qy, crm[2])

    dead_limb([(22, 31), (14, 23), (8, 17), (5, 12)], 1.6)
    dead_limb([(14, 23), (12, 14), (14, 8)], 1.1)
    dead_limb([(22, 27), (21, 16), (18, 9), (19, 5)], 1.5)
    dead_limb([(21, 16), (26, 10), (29, 6)], 1.0)
    dead_limb([(23, 30), (32, 22), (39, 17), (43, 13)], 1.5)
    dead_limb([(32, 22), (35, 13), (34, 8)], 1.0)
    dead_limb([(24, 38), (34, 33), (40, 34)], 1.2)
    dead_limb([(21, 39), (13, 35), (9, 36)], 1.1)

    # Dark weather cracks up main bleached trunk + tiny dry thorn tuft at rock base
    c.vline(23, 32, 48, stn[1])
    for gx, gy in [(11, 53), (12, 52), (35, 54), (36, 53)]:
        c.px(gx, gy, mos[2])
        c.px(gx, gy - 1, mos[4])

    return c


def make_tre_bmb() -> Canvas:
    """de-w04-tre-bmb (3x4 = 48x64): Dense stand of tall green Nile papyrus reeds with feathery umbels."""
    c = Canvas(3, 4)
    fol = R["foliage"]
    grn = R["green"]
    strw = R["straw"]
    tel = R["teal"]
    sol = R["soil"]
    ink = R["ink"]

    # Oasis mud/shallows base pool
    c.ellipse(24.0, 56.5, 18.0, 4.5, ink[0])
    c.ellipse(24.0, 56.5, 16.8, 3.6, tel[1])
    c.ellipse(23.5, 56.2, 13.5, 2.6, tel[3])
    c.hline(14, 22, 55, tel[5])
    c.hline(26, 33, 57, tel[4])
    # Muddy reed hummock islands
    c.ellipse(24.0, 55.5, 12.5, 2.5, sol[1])
    c.ellipse(24.0, 55.0, 10.5, 1.8, sol[3])

    def draw_papyrus_umbel(ux: int, uy: int, radius: float, bright: bool, seed: int) -> None:
        # Bract cup at top of culm
        c.rect(ux - 1, uy, ux + 1, uy + 1, strw[3] if bright else fol[2])
        c.px(ux - 2, uy, ink[0])
        c.px(ux + 2, uy, ink[0])
        # Radiating fan of fine feathery green rays + golden seed tips
        n_rays = 15
        for i in range(n_rays):
            ang = math.radians(-175.0 + (170.0 * i / (n_rays - 1)))
            rlen = radius * (0.82 + 0.18 * ((i * 7 + seed) % 3) / 2.0)
            steps = max(4, int(rlen * 1.3))
            for s in range(1, steps + 1):
                t = s / steps
                rx = int(round(ux + math.cos(ang) * rlen * t))
                ry = int(round(uy + math.sin(ang) * rlen * t * 0.78 + 1.8 * (t * t)))
                if s == steps:
                    col = strw[4] if bright else strw[2]
                elif t > 0.65:
                    col = fol[6] if bright else fol[4]
                elif t > 0.30:
                    col = fol[5] if bright else grn[3]
                else:
                    col = grn[3] if bright else fol[2]
                c.px(rx, ry, col)
                if s == steps and ry + 1 < c.h and c.buf[ry + 1, rx, 3] == 0:
                    c.px(rx, ry + 1, fol[1])

    # Back tier papyrus culms & umbels
    back_reeds = [
        (14, 54, 10, 22, 6.2, 1),
        (20, 54, 18, 15, 6.8, 2),
        (28, 54, 30, 16, 6.8, 3),
        (34, 54, 38, 23, 6.2, 4),
        (24, 54, 24, 12, 7.2, 5),
    ]
    for bx, by, tx, ty, rad, sd in back_reeds:
        c.line(bx - 1, by, tx - 1, ty, fol[0])
        c.line(bx, by, tx, ty, fol[3])
        c.line(bx + 1, by, tx + 1, ty, fol[1])
        # Basal papery brown sheath
        c.line(bx, by, bx + (tx - bx) // 5, by - 6, strw[2])
        draw_papyrus_umbel(tx, ty, rad, bright=False, seed=sd)

    # Front sunlit papyrus culms & exploding feathery umbels
    front_reeds = [
        (12, 55, 8, 32, 5.8, 11),
        (17, 55, 15, 25, 6.6, 12),
        (23, 55, 22, 19, 7.4, 13),
        (26, 55, 27, 22, 7.0, 14),
        (31, 55, 34, 27, 6.5, 15),
        (36, 55, 40, 33, 5.6, 16),
    ]
    for bx, by, tx, ty, rad, sd in front_reeds:
        c.line(bx - 1, by, tx - 1, ty, fol[1])
        c.line(bx, by, tx, ty, fol[5])
        c.line(bx + 1, by, tx + 1, ty, fol[0])
        # Basal golden-brown triangular sheath
        for sy in range(0, 7):
            c.px(bx, by - sy, strw[4] if sy < 4 else strw[3])
            c.px(bx - 1, by - sy, ink[0])
        draw_papyrus_umbel(tx, ty, rad, bright=True, seed=sd)

    return c


def make_tre_fan() -> Canvas:
    """de-w04-tre-fan (3x5 = 48x80): Sturdy desert Washingtonia fan-palm with straw skirt & pleated fans."""
    c = Canvas(3, 5)
    fol = R["foliage"]
    grn = R["green"]
    strw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 72.5, 16.0, 4.5)
    draw_oasis_turf_base(c, 24, 72, 10, 3, seed=111)

    # Sturdy columnar trunk below thatch skirt
    bark = [ink[0], wod[2], ced[2], ced[4], ced[5]]
    pts = [
        (24.0, 34.0, 3.8),
        (24.0, 54.0, 4.1),
        (24.0, 72.0, 5.2),
    ]
    draw_palm_trunk(c, pts, bark, seed=19)

    # Shaggy golden-straw dried frond petticoat skirt (y=26..42)
    for y in range(27, 43):
        t = (y - 27) / 15.0
        hw = int(round(5.5 + 2.8 * math.sin(t * math.pi * 0.85)))
        for dx in range(-hw, hw + 1):
            x = 24 + dx
            jag_bot = ((x * 7) % 4)
            if y > 39 + jag_bot:
                continue
            if abs(dx) == hw or y == 39 + jag_bot:
                c.px(x, y, ink[0] if dx > 0 else ced[1])
            else:
                rib = (dx + (y // 2)) % 3 == 0
                if dx < -2:
                    c.px(x, y, strw[4] if not rib else strw[3])
                elif dx < 2:
                    c.px(x, y, strw[3] if not rib else ced[3])
                else:
                    c.px(x, y, strw[1] if not rib else wod[2])

    # Pleated palmate fan-leaf renderer (star-pleated circular fan with notched fingers)
    def draw_fan_leaf(fx: float, fy: float, rad: float, base_ang: float, bright: bool, seed: int) -> None:
        n_ribs = 9
        spread = 135.0
        for i in range(n_ribs):
            a_deg = base_ang - spread * 0.5 + spread * (i / (n_ribs - 1))
            ar = math.radians(a_deg)
            r_this = rad * (0.86 + 0.14 * math.sin(i * 1.4 + seed))
            # Webbed pleated blade between ribs
            if i < n_ribs - 1:
                a_next = math.radians(base_ang - spread * 0.5 + spread * ((i + 1) / (n_ribs - 1)))
                web_r = r_this * 0.72
                p0 = (fx, fy)
                p1 = (fx + math.cos(ar) * web_r, fy + math.sin(ar) * web_r * 0.88)
                p2 = (fx + math.cos(a_next) * web_r, fy + math.sin(a_next) * web_r * 0.88)
                web_col = (fol[4] if i % 2 == 0 else grn[3]) if bright else (fol[2] if i % 2 == 0 else fol[1])
                c.polygon([p0, p1, p2], web_col)
            # Individual pointed pleated rib + golden-green tip
            steps = max(4, int(r_this * 1.4))
            for s in range(steps + 1):
                st = s / steps
                px = int(round(fx + math.cos(ar) * r_this * st))
                py = int(round(fy + math.sin(ar) * r_this * st * 0.88))
                if s == steps:
                    col = strw[4] if bright else fol[0]
                elif st > 0.72:
                    col = fol[6] if bright else fol[3]
                else:
                    col = (fol[5] if i < n_ribs // 2 + 1 else fol[3]) if bright else fol[2]
                c.px(px, py, col)
                if st > 0.75 and c.buf[py + 1, px, 3] == 0:
                    c.px(px, py + 1, fol[0])

    # Back layer pleated fans
    for fx, fy, rad, ang, sd in [
        (16.0, 22.0, 11.5, -155.0, 1),
        (32.0, 22.5, 11.5, -25.0, 2),
        (15.5, 27.0, 10.5, 165.0, 3),
        (32.5, 27.0, 10.5, 15.0, 4),
        (24.0, 15.0, 11.5, -90.0, 5),
    ]:
        draw_fan_leaf(fx, fy, rad, ang, bright=False, seed=sd)

    # Dense inner heart of fan-palm crown so no dark gap appears between radiating fans
    draw_serrated_puff(c, 24.0, 21.5, 7.5, 5.5, [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]], seed=120, spikiness=0.25)

    # Front sunlit pleated palmate fan rosette
    for fx, fy, rad, ang, sd in [
        (18.5, 20.0, 11.0, -140.0, 11),
        (29.5, 20.5, 11.0, -40.0, 12),
        (24.0, 25.0, 10.0, 90.0, 13),
        (19.5, 24.5, 9.5, 145.0, 14),
        (28.5, 24.5, 9.5, 35.0, 15),
        (24.0, 17.5, 10.5, -90.0, 16),
    ]:
        c.line(24, 22, int(round(fx)), int(round(fy)), strw[4])
        draw_fan_leaf(fx, fy, rad, ang, bright=True, seed=sd)
    draw_fan_leaf(24.0, 21.0, 7.5, -90.0, bright=True, seed=17)

    return c


def make_tre_cit() -> Canvas:
    """de-w04-tre-cit (3x3 = 48x48): Clustered multi-lobed oasis orchard shrub with yellow lemons & red blossoms."""
    c = Canvas(3, 3)
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    wod = R["wood"]
    ced = R["cedar"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 42.0, 17.5, 4.0)
    draw_oasis_turf_base(c, 24, 41, 10, 3, seed=131)

    # Multi-stemmed orchard shrub trunks at base
    draw_thick_branch(c, 22, 41, 14, 29, ink[0], wod[2], ced[4])
    draw_thick_branch(c, 24, 41, 24, 26, ink[0], wod[2], ced[4])
    draw_thick_branch(c, 26, 41, 34, 30, ink[0], wod[2], ced[3])
    c.rect(22, 37, 26, 41, wod[3])
    c.vline(21, 38, 41, ink[0])
    c.vline(27, 38, 41, ink[0])

    cit_back = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]]
    cit_sun = [fol[0], fol[1], grn[2], fol[4], fol[5], fol[6]]

    # Multi-lobed glossy citrus/pomegranate bush clusters
    for cx, cy, rx, ry, sd in [
        (13.0, 29.5, 8.5, 6.5, 141),
        (35.0, 30.0, 8.5, 6.5, 142),
        (24.0, 32.0, 10.5, 6.5, 143),
        (17.5, 20.5, 9.0, 6.5, 144),
        (30.5, 21.0, 9.0, 6.5, 145),
    ]:
        draw_serrated_puff(c, cx, cy, rx, ry, cit_back, seed=sd, spikiness=0.27)

    for cx, cy, rx, ry, sd in [
        (14.5, 25.5, 7.8, 5.8, 146),
        (33.5, 26.0, 7.8, 5.8, 147),
        (24.0, 26.5, 8.8, 6.2, 148),
        (21.0, 15.5, 8.2, 5.8, 149),
        (28.0, 16.5, 7.8, 5.5, 150),
    ]:
        draw_serrated_puff(c, cx, cy, rx, ry, cit_sun, seed=sd, spikiness=0.29)

    # Bright ripe yellow lemons (2x3px citrus fruits with highlight + shadow)
    lemons = [(12, 26), (18, 30), (25, 28), (33, 27), (19, 17), (29, 19), (23, 21)]
    for lx, ly in lemons:
        c.px(lx, ly, yel[5])
        c.px(lx + 1, ly, yel[4])
        c.px(lx, ly + 1, yel[4])
        c.px(lx + 1, ly + 1, yel[2])
        c.px(lx + 1, ly + 2, ink[1])

    # Vibrant red-crimson pomegranate blossoms & buds
    blossoms = [(15, 21), (22, 33), (31, 31), (36, 24), (25, 14), (10, 29), (28, 24)]
    for bx, by in blossoms:
        c.px(bx, by, org[5])
        c.px(bx - 1, by, red[4])
        c.px(bx + 1, by, red[3])
        c.px(bx, by - 1, red[4])
        c.px(bx, by + 1, red[2])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w04-tre-plm", 4, 5, "Class A", make_tre_plm),
    ("de-w04-tre-twp", 4, 5, "Class A", make_tre_twp),
    ("de-w04-tre-aca", 4, 4, "Class A", make_tre_aca),
    ("de-w04-tre-fig", 4, 5, "Class A", make_tre_fig),
    ("de-w04-tre-oli", 3, 4, "Class A", make_tre_oli),
    ("de-w04-tre-yng", 2, 3, "Class A", make_tre_yng),
    ("de-w04-tre-ded", 3, 4, "Class A", make_tre_ded),
    ("de-w04-tre-bmb", 3, 4, "Class A", make_tre_bmb),
    ("de-w04-tre-fan", 3, 5, "Class A", make_tre_fan),
    ("de-w04-tre-cit", 3, 3, "Class A", make_tre_cit),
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
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE04 Oasis & Nomad Dunes - Batch de04_b01 Oasis Date Palms, Acacia, Fig, Olive & Papyrus (4x QA)",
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
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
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
