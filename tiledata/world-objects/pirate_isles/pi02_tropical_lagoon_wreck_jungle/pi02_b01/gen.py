#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b01.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b01
Title: 열대 야자수·바나나나무·맹그로브·정글 수목 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with serrated arching palm fronds,
wind-split banana leaves, tangled mangrove stilt roots, aerial-root banyan tiers,
feathery bamboo sprays, and fenestrated monstera leaves (ZERO smooth oval blobs).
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

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "pi02_b01"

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
    """Crisp pixel-art canvas strictly locked to pirate-isles.json RGBA tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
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
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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


# ---------------------------------------------------------------------------
# Tropical Botanical Helpers (Jagged Fronds & Multi-Lobed Leaf Clusters)
# ---------------------------------------------------------------------------
def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Two-tone scalloped pixel-art ground contact shadow."""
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
            jag = 0.09 * math.sin(ang * 11.0 + seed) + 0.06 * math.cos(ang * 7.0 + seed * 2)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.74 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_sandy_root_mound(c: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int = 1) -> None:
    """Jagged sandy beach hummock with grass blades around palm roots."""
    yl = R["yellow"]
    st = R["straw"]
    ch = R["cha"]
    gn = R["green"]
    ink = R["ink"]
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            jag = 0.14 * math.sin(x * 1.6 + seed) + 0.08 * math.cos(y * 2.1 + seed)
            d = math.hypot(dx, dy)
            if d <= 1.0 + jag:
                if d > 0.84 + jag:
                    c.px(x, y, ink[1] if dy > 0 else ch[2])
                elif dx + dy < -0.25:
                    c.px(x, y, yl[4] if (x + y) % 3 != 0 else yl[5])
                elif dx + dy < 0.32:
                    c.px(x, y, yl[3] if (x * 3 + y) % 4 != 0 else st[3])
                else:
                    c.px(x, y, yl[2])
    # Sprouting beach grass blades
    for off in (-rx + 2, -rx // 2, rx // 2, rx - 2):
        gx = cx + off
        gy = cy + ((off + seed) % 2)
        c.vline(gx, gy - 3, gy, gn[3] if off <= 0 else gn[2])
        c.px(gx + (-1 if off <= 0 else 1), gy - 4, gn[4])


def draw_palm_trunk(
    c: Canvas,
    pts: list[tuple[float, float, float]],
    bark_cols: list[RGBA],
    seed: int = 1,
) -> None:
    """Curved ringed tropical coconut palm trunk with flared fibrous root base."""
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    y_top = int(round(pts[0][1]))
    y_bot = int(round(pts[-1][1]))
    for y in range(y_top, y_bot + 1):
        cx, hw = pts[-1][0], pts[-1][2]
        for idx in range(len(pts) - 1):
            x_a, y_a, w_a = pts[idx]
            x_b, y_b, w_b = pts[idx + 1]
            if y_a <= y <= y_b:
                t = (y - y_a) / max(1.0, y_b - y_a)
                cx = x_a + (x_b - x_a) * t
                hw = w_a + (w_b - w_a) * t
                break
        ring_phase = (y + seed) % 3
        bulge = 0.38 if ring_phase == 1 else 0.0
        x0 = int(round(cx - hw - bulge))
        x1 = int(round(cx + hw + bulge))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if y >= y_bot - 2 and span >= 6 and ((x - x0) in (2, span - 2)) and y == y_bot:
                continue  # Root toe separation notch
            if x == x0 or x == x1:
                c.px(x, y, c_out)
                continue
            u = (x - x0) / span
            scar = ((x + (y // 2) + seed) % 3 == 0) or (ring_phase == 0)
            if ring_phase == 0:
                col = c_shd if u > 0.42 else c_mid
            elif u < 0.32:
                col = c_hi if not scar else c_lit
            elif u < 0.65:
                col = c_lit if not scar else c_mid
            elif u < 0.85:
                col = c_mid
            else:
                col = c_shd
            c.px(x, y, col)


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
    """Radiating arching serrated feathery palm frond plume (zero oval blob)."""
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

    for idx in range(2, len(spine_pts) - 1, 2):
        px, py, t = spine_pts[idx]
        nx_p, ny_p, _ = spine_pts[min(len(spine_pts) - 1, idx + 1)]
        tx = nx_p - px
        ty = ny_p - py
        tlen = max(0.01, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen

        env = math.sin(math.pi * min(1.0, 0.12 + t * 0.88))
        plen = max(1.8, pinna_len * env)

        for side in (-1.0, 1.0):
            nx = -ty * side
            ny = tx * side
            lx = tx * 0.40 + nx * 0.84
            ly = ty * 0.40 + ny * 0.72 + 0.38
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
                if s <= max(1, p_steps - 2) and plen >= 4.0:
                    c.px(int(round(px + lx * s + tx * 0.7)), qy, c_mid if lit_top else c_deep)

    for px, py, t in spine_pts:
        ix, iy = int(round(px)), int(round(py))
        if t > 0.92:
            c.px(ix, iy, c_deep)
        elif lit_top and t < 0.78:
            c.px(ix, iy, c_rachis)
        else:
            c.px(ix, iy, c_bright if lit_top else c_mid)


def draw_coconut_cluster(c: Canvas, cx: int, cy: int) -> None:
    """Cluster of 3 plump brown/amber coconuts tucked under the palm crown."""
    ch = R["cha"]
    ink = R["ink"][0]
    for ox, oy, hi in ((-2, 1, ch[5]), (2, 1, ch[4]), (0, 3, ch[5])):
        x, y = cx + ox, cy + oy
        c.rect(x - 1, y - 1, x + 1, y + 1, ch[3])
        c.px(x - 1, y - 1, hi)
        c.px(x + 1, y + 1, ch[1])
        c.px(x, y + 2, ink)


def draw_serrated_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.28,
    flat_bottom: float = 0.12,
    light_bias: tuple[float, float] = (-0.34, -0.38),
) -> None:
    """Multi-tufted jagged pixel-art foliage lobe (NEVER a smooth oval or circle!).

    cols = [c0_outline, c1_deep_crevice, c2_dark_mid, c3_mid, c4_bright, c5_sun_tip]
    """
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.45) + 3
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
                spikiness * 0.56 * math.sin(ang * 7.0 + p1)
                + spikiness * 0.38 * math.cos(ang * 13.0 + p2)
                + spikiness * 0.24 * math.sin(ang * 19.0 + p3)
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
            if dx + dy < -0.52 and ((x + y + seed) % 3 != 0):
                c.px(x, y, c2)
            elif dx + dy < 0.15:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 31 + gy * 17 + seed * 7) % 17) / 17.0 - 0.5
        notch = ((x * 13 + y * 29 + seed * 5) % 9 == 0) and (dy > -0.15)

        illum = -(dx * 0.52 + dy * 0.68) + tuft * 0.42
        dist_light = math.hypot(dx - lx_b, dy - ly_b)
        illum += max(0.0, 0.46 - dist_light * 0.42)

        if notch and illum < 0.28:
            col = c1
        elif illum > 0.65:
            col = c5
        elif illum > 0.35:
            col = c4
        elif illum > 0.02:
            col = c3
        elif illum > -0.32:
            col = c2
        else:
            col = c1
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 1. pi-w02-flr-plm (4x5 = 64x80, Class C)
# Curved ringed-trunk tropical coconut palm tree crowned with irregular arching
# multi-frond jagged leaf clusters and coconuts.
# ---------------------------------------------------------------------------
def make_flr_plm() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    ch = R["cha"]
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 33, 73, 18, 5, seed=3)
    draw_sandy_root_mound(c, 28, 72, 12, 4, seed=4)

    # Sweeping curved coconut palm trunk leaning gracefully right then up-left to crown (33, 24)
    bark = [ch[0], ch[2], ch[4], ch[5], ch[6]]
    draw_palm_trunk(
        c,
        [(33.0, 23.0, 2.2), (36.5, 38.0, 2.5), (34.5, 55.0, 3.0), (29.0, 68.0, 3.8), (28.0, 72.0, 5.2)],
        bark,
        seed=2,
    )

    dark_frond = [ink, fl[0], fl[2], fl[3], gn[3], gn[4]]
    lit_frond = [fl[0], fl[1], gn[2], gn[3], gn[4], gn[5]]

    # Lower shaded back fronds
    for ang, ln, drp, pin, sd in (
        (-155, 22, 9.0, 5.2, 1),
        (-30, 22, 9.5, 5.0, 2),
        (150, 20, 10.5, 4.8, 3),
        (28, 21, 10.5, 4.8, 4),
        (95, 16, 8.0, 4.2, 5),
    ):
        draw_palm_frond(c, 33, 23, ang, ln, drp, pin, dark_frond, lit_top=False, seed=sd)

    # Plump coconuts tucked directly beneath upper frond crown
    draw_coconut_cluster(c, 33, 25)

    # Sunlit upper arching fronds radiating asymmetrically
    for ang, ln, drp, pin, sd in (
        (-125, 21, 6.5, 5.4, 6),
        (-82, 17, 4.5, 4.8, 7),
        (-48, 20, 6.0, 5.2, 8),
        (175, 24, 9.0, 5.5, 9),
        (8, 23, 8.5, 5.4, 10),
        (128, 18, 8.5, 4.6, 11),
        (58, 18, 8.5, 4.6, 12),
    ):
        draw_palm_frond(c, 33, 22, ang, ln, drp, pin, lit_frond, lit_top=True, seed=sd)

    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-flr-pl2 (4x5 = 64x80, Class C)
# Twin leaning beach palm trees with layered serrated palm frond plumes and flared sandy roots.
# ---------------------------------------------------------------------------
def make_flr_pl2() -> Canvas:
    c = Canvas(4, 5)  # 64x80
    ch = R["cha"]
    cd = R["cedar"]
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 32, 74, 21, 5, seed=8)
    draw_sandy_root_mound(c, 31, 72, 15, 4, seed=9)

    bark_a = [ch[0], ch[2], ch[4], ch[5], ch[6]]
    bark_b = [cd[0], cd[1], cd[3], cd[4], cd[5]]

    # Right shorter leaning palm trunk (crown at 45, 34)
    draw_palm_trunk(
        c,
        [(45.0, 34.0, 1.9), (42.0, 48.0, 2.2), (37.5, 61.0, 2.7), (34.0, 72.0, 4.0)],
        bark_b,
        seed=5,
    )
    # Left taller curving palm trunk (crown at 21, 20)
    draw_palm_trunk(
        c,
        [(21.0, 20.0, 2.2), (19.5, 36.0, 2.5), (23.0, 54.0, 3.0), (28.0, 72.0, 4.5)],
        bark_a,
        seed=1,
    )

    dark_frond = [ink, fl[0], fl[2], fl[3], gn[3], gn[4]]
    lit_frond = [fl[0], fl[1], gn[2], gn[3], gn[4], gn[5]]
    teal_frond = [ink, fl[1], fl[3], fl[4], fl[5], fl[6]]

    # Shorter right palm crown (45, 34)
    for ang, ln, drp, pin in ((-145, 14, 6.0, 4.0), (-35, 15, 6.5, 4.2), (32, 15, 7.5, 4.0), (145, 13, 7.0, 3.8)):
        draw_palm_frond(c, 45, 34, ang, ln, drp, pin, dark_frond, lit_top=False, seed=14)
    draw_coconut_cluster(c, 45, 36)
    for ang, ln, drp, pin in ((-110, 14, 4.5, 4.2), (-60, 15, 5.0, 4.2), (5, 16, 6.5, 4.4), (172, 15, 6.0, 4.2), (72, 13, 6.5, 3.8)):
        draw_palm_frond(c, 45, 33, ang, ln, drp, pin, teal_frond, lit_top=True, seed=15)

    # Taller left palm crown (21, 20)
    for ang, ln, drp, pin in ((-155, 17, 7.5, 4.6), (-32, 19, 8.0, 4.8), (148, 16, 8.5, 4.4), (38, 18, 8.5, 4.5)):
        draw_palm_frond(c, 21, 20, ang, ln, drp, pin, dark_frond, lit_top=False, seed=21)
    draw_coconut_cluster(c, 21, 22)
    for ang, ln, drp, pin in ((-120, 17, 5.0, 4.8), (-72, 15, 4.0, 4.4), (-18, 19, 6.8, 4.8), (176, 18, 7.0, 4.8), (15, 19, 7.5, 4.8), (118, 15, 7.0, 4.2)):
        draw_palm_frond(c, 21, 19, ang, ln, drp, pin, lit_frond, lit_top=True, seed=22)

    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-flr-ban (3x4 = 48x64, Class C)
# Lush tropical banana tree with broad split notched emerald leaves and a hanging golden banana bunch.
# ---------------------------------------------------------------------------
def draw_split_banana_leaf(
    c: Canvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    half_w: float,
    lit: bool,
    seed: int,
) -> None:
    """Broad tropical paddle leaf with realistic wind-torn marginal splits & bright midrib."""
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)

    steps = max(10, int(length * 1.6))
    pts: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        pts.append((x0 + vx * length * t, y0 + vy * length * t + droop * (t * t), t))

    for idx in range(1, len(pts) - 1):
        px, py, t = pts[idx]
        nx_p, ny_p, _ = pts[idx + 1]
        tx, ty = nx_p - px, ny_p - py
        tl = max(0.01, math.hypot(tx, ty))
        tx, ty = tx / tl, ty / tl
        # Broad paddle shape with rounded tip
        env = math.sin(math.pi * min(1.0, 0.15 + t * 0.82)) ** 0.65
        w_here = max(1.5, half_w * env)
        # Wind-torn split gap every few steps!
        tear_l = (idx + seed) % 6 == 3
        tear_r = (idx + seed * 2) % 7 == 4
        for side in (-1.0, 1.0):
            if (side < 0 and tear_l) or (side > 0 and tear_r):
                max_s = max(1, int(w_here * 0.35))
            else:
                max_s = max(2, int(round(w_here)))
            nx, ny = -ty * side, tx * side
            upper = (ny < 0) or (nx < -0.2 and vy < 0.3)
            for s in range(1, max_s + 1):
                qx = int(round(px + nx * s))
                qy = int(round(py + ny * s + 0.12 * s))
                if s == max_s:
                    col = fl[0] if not lit else fl[1]
                    if qy > y0 + 8:
                        col = ink
                elif lit and upper:
                    col = gn[4] if s < max_s - 1 else gn[3]
                elif lit:
                    col = gn[3] if s < max_s - 1 else gn[2]
                else:
                    col = fl[3] if upper else fl[2]
                c.px(qx, qy, col)

    # Crisp pale-lime central midrib
    for px, py, t in pts:
        ix, iy = int(round(px)), int(round(py))
        c.px(ix, iy, gn[5] if (lit and t < 0.85) else (gn[4] if lit else fl[4]))


def make_flr_ban() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    gn = R["green"]
    fl = R["foliage"]
    md = R["midori"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 24, 58, 15, 4, seed=5)
    draw_sandy_root_mound(c, 24, 56, 10, 3, seed=6)

    # Fibrous green-and-tan layered banana pseudostem (x=21..26, y=25..56)
    for y in range(24, 57):
        t = (y - 24) / 32.0
        hw = 2.0 + 1.6 * (t * t)
        x0, x1 = int(round(24 - hw)), int(round(24 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, fl[0])
            else:
                u = (x - x0) / max(1, x1 - x0)
                sheath = (y + x) % 5 == 0
                if sheath:
                    c.px(x, y, ch[4] if u < 0.5 else ch[2])
                elif u < 0.38:
                    c.px(x, y, md[5])
                elif u < 0.72:
                    c.px(x, y, gn[2])
                else:
                    c.px(x, y, fl[1])

    # Back shaded split banana leaves
    draw_split_banana_leaf(c, 24, 23, -148, 19, 7.0, 4.8, lit=False, seed=1)
    draw_split_banana_leaf(c, 24, 23, -32, 19, 7.5, 4.8, lit=False, seed=2)
    draw_split_banana_leaf(c, 24, 25, 148, 17, 9.0, 4.5, lit=False, seed=3)
    draw_split_banana_leaf(c, 24, 25, 30, 18, 9.0, 4.5, lit=False, seed=4)

    # Hanging golden banana bunch + crimson-purple flower heart bud on arching stalk!
    c.line(24, 25, 18, 29, gn[3])
    c.vline(18, 29, 39, ch[3])
    # Tiered hands of ripe golden bananas (x=15..21, y=29..37)
    for row_y, w_b in ((30, 3), (33, 3), (36, 2)):
        for bx in range(18 - w_b, 18 + w_b + 1):
            c.vline(bx, row_y, row_y + 2, og[4] if bx <= 18 else og[3])
            c.px(bx, row_y, yl[5] if bx <= 18 else yl[4])
        c.hline(18 - w_b, 18 + w_b, row_y + 2, ink)
    # Teardrop maroon banana flower heart at bottom of stalk (18, 40..43)
    c.rect(17, 40, 19, 42, rd[2])
    c.px(17, 40, rd[4])
    c.px(18, 43, rd[0])

    # Sunlit upper split banana leaves + upright unfurling cigar shoot
    c.line(24, 22, 23, 9, gn[4])
    c.line(25, 22, 24, 10, gn[5])
    draw_split_banana_leaf(c, 24, 22, -118, 18, 5.0, 5.0, lit=True, seed=5)
    draw_split_banana_leaf(c, 24, 22, -58, 18, 5.2, 5.0, lit=True, seed=6)
    draw_split_banana_leaf(c, 24, 23, 174, 20, 7.5, 5.0, lit=True, seed=7)
    draw_split_banana_leaf(c, 24, 23, 6, 20, 7.5, 5.0, lit=True, seed=8)
    draw_split_banana_leaf(c, 24, 24, 68, 15, 7.5, 4.4, lit=True, seed=9)

    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-flr-mng (4x4 = 64x64, Class C)
# Tangled stilt-rooted coastal mangrove tree crowned with irregular multi-lobed dark-green leafy clusters.
# ---------------------------------------------------------------------------
def make_flr_mng() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    fl = R["foliage"]
    gn = R["green"]
    gl = R["glass"]
    ink = R["ink"][0]

    # Wet tidal lagoon mud & water-ripple shadow under stilt roots
    draw_scalloped_shadow(c, 32, 57, 22, 5, seed=11)
    for rx_w, ry_w, w_len in ((14, 58, 8), (28, 60, 11), (42, 58, 8)):
        c.hline(rx_w, rx_w + w_len, ry_w, gl[3])
        c.hline(rx_w + 2, rx_w + w_len - 2, ry_w, gl[5])

    # Tangled arching mangrove stilt/prop roots plunging from central trunk hub (32, 36) to tidal mud (y=56..59)
    def stilt_arch(x0: float, y0: float, x1: float, y1: float, bow_x: float, lit: bool) -> None:
        steps = 22
        for i in range(steps + 1):
            t = i / steps
            # Arch outward quickly then plunge almost vertically into water
            px = int(round(x0 + (x1 - x0) * (t ** 0.65) + bow_x * math.sin(t * math.pi)))
            py = int(round(y0 + (y1 - y0) * (t * t * 0.45 + t * 0.55)))
            c.px(px - 1, py, dw[1])
            c.px(px + 1, py, ink)
            c.px(px, py, ch[4] if (lit and t < 0.75) else (wd[4] if t < 0.8 else fl[2]))
            # Pale barnacles near water line
            if t > 0.82 and i % 4 == 0:
                c.px(px, py, R["cream"][4])

    # Back shaded stilt roots
    for x_end, y_end, bow in ((17, 56, -2.0), (24, 55, -1.0), (39, 55, 1.0), (47, 56, 2.0), (32, 56, 0.5)):
        stilt_arch(32, 37, x_end, y_end, bow, lit=False)

    # Central gnarled trunk & forked limbs rising into canopy
    for y in range(26, 43):
        t = (y - 26) / 17.0
        wob = int(round(1.5 * math.sin(t * 4.0)))
        c.hline(29 + wob, 35 + wob, y, wd[2])
        c.hline(30 + wob, 32 + wob, y, ch[4])
        c.px(29 + wob, y, dw[0])
        c.px(35 + wob, y, ink)

    # Front sunlit stilt roots arching wide
    for x_end, y_end, bow in ((11, 57, -3.0), (21, 58, -1.8), (28, 59, -0.8), (36, 59, 1.0), (44, 58, 2.2), (52, 57, 3.0)):
        stilt_arch(32, 36, x_end, y_end, bow, lit=True)

    # Forked upper branches visible between leafy clusters
    for bx, by in ((18, 22), (46, 23), (25, 16), (40, 17)):
        c.line(32, 29, bx, by, dw[1])
        c.line(32, 28, bx, by - 1, wd[4])

    # Irregular multi-lobed dark-emerald & jade mangrove foliage clusters (11 distinct jagged lobes)
    back_cols = [ink, fl[0], fl[1], fl[2], fl[3], gn[3]]
    front_cols = [ink, fl[0], fl[2], fl[3], gn[3], gn[4]]
    crown_cols = [fl[0], fl[1], fl[3], gn[3], gn[4], gn[5]]

    for cx, cy, rx, ry, sd in ((15, 25, 9, 6, 1), (49, 26, 9, 6, 2), (24, 28, 10, 6, 3), (40, 28, 10, 6, 4)):
        draw_serrated_puff(c, cx, cy, rx, ry, back_cols, seed=sd, spikiness=0.30, flat_bottom=0.18)

    for cx, cy, rx, ry, sd in ((19, 18, 10, 7, 5), (44, 19, 10, 7, 6), (32, 23, 11, 7, 7)):
        draw_serrated_puff(c, cx, cy, rx, ry, front_cols, seed=sd, spikiness=0.28, flat_bottom=0.12)

    for cx, cy, rx, ry, sd in ((27, 13, 10, 7, 8), (38, 14, 9, 6, 9), (14, 21, 7, 5, 10), (32, 17, 9, 6, 11)):
        draw_serrated_puff(c, cx, cy, rx, ry, crown_cols, seed=sd, spikiness=0.28, flat_bottom=0.08)

    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-flr-bny (5x5 = 80x80, Class C)
# Ancient island jungle banyan tree with cascading aerial roots and dense multi-tiered irregular foliage canopy.
# ---------------------------------------------------------------------------
def make_flr_bny() -> Canvas:
    c = Canvas(5, 5)  # 80x80
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    ch = R["cha"]
    fl = R["foliage"]
    gn = R["green"]
    ms = R["moss"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 40, 72, 31, 6, seed=17)

    # Mossy jungle earth & wide sprawling buttress root base (x=14..66, y=64..73)
    for rx0, ry0, rx1, ry1, lit in (
        (40, 60, 17, 71, True),
        (40, 61, 26, 73, True),
        (40, 62, 37, 74, True),
        (40, 62, 48, 74, False),
        (40, 61, 57, 72, False),
        (40, 60, 64, 70, False),
    ):
        c.line(rx0, ry0 + 1, rx1, ry1 + 1, ink)
        c.line(rx0, ry0, rx1, ry1, wd[4] if lit else wd[2])
        c.line(rx0, ry0 - 1, rx1, ry1 - 1, cd[4] if lit else wd[3])

    # Back cascading aerial prop roots hanging from wide lateral boughs down to ground!
    for ax, y_top, y_bot in ((18, 36, 69), (23, 35, 70), (57, 37, 70), (62, 38, 69), (52, 39, 71)):
        for y in range(y_top, y_bot + 1):
            sway = int(round(0.7 * math.sin(y * 0.35 + ax)))
            c.px(ax + sway, y, wd[3] if ax < 40 else wd[2])
            c.px(ax + sway + 1, y, dw[1])

    # Massive fluted ancient banyan central trunk column (x=31..49, y=34..67)
    for y in range(34, 68):
        t = (y - 34) / 33.0
        hw = 7.0 + 5.5 * (t * t)
        x0, x1 = int(round(40 - hw)), int(round(40 + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if y >= 65 and ((x - 40) in (-5, -1, 3, 6)):
                continue
            if x == x0 or x == x1:
                c.px(x, y, ink)
                continue
            u = (x - x0) / span
            pillar = ((x + (y // 4)) % 4 == 0)
            hollow = (47 <= y <= 57) and (38 <= x <= 42)
            if hollow:
                c.px(x, y, ink if x in (39, 40, 41) else dw[1])
            elif pillar:
                c.px(x, y, dw[2] if u > 0.4 else wd[2])
            elif u < 0.28:
                c.px(x, y, cd[4])
            elif u < 0.56:
                c.px(x, y, wd[4])
            elif u < 0.80:
                c.px(x, y, wd[3])
            else:
                c.px(x, y, dw[2])
            # Patches of emerald moss clinging to upper-left bark ridges
            if 0.12 < u < 0.42 and ((x * 7 + y * 11) % 13 == 0):
                c.px(x, y, ms[3])

    # Spreading heavy horizontal boughs visible beneath & between foliage tiers
    for bx0, by0, bx1, by1 in ((35, 40, 14, 34), (45, 40, 66, 35), (37, 35, 24, 24), (43, 35, 56, 25)):
        c.line(bx0, by0 + 2, bx1, by1 + 2, ink)
        c.line(bx0, by0 + 1, bx1, by1 + 1, wd[2])
        c.line(bx0, by0, bx1, by1, cd[4] if bx1 < 40 else wd[4])

    # Lower shaded back canopy tier (wide jagged lobes)
    back_cols = [ink, fl[0], fl[1], fl[2], fl[3], gn[3]]
    mid_cols = [ink, fl[0], fl[2], fl[3], gn[3], gn[4]]
    top_cols = [fl[0], fl[1], gn[2], gn[3], gn[4], gn[5]]

    for cx, cy, rx, ry, sd in (
        (14, 34, 11, 7, 1),
        (66, 35, 11, 7, 2),
        (27, 37, 12, 7, 3),
        (53, 37, 12, 7, 4),
        (40, 38, 13, 7, 5),
    ):
        draw_serrated_puff(c, cx, cy, rx, ry, back_cols, seed=sd, spikiness=0.29, flat_bottom=0.20)

    # Front sunlit aerial root tendrils draping down from mid-canopy!
    for ax, y_top, y_bot in ((13, 38, 63), (28, 40, 68), (31, 41, 61), (50, 41, 65), (66, 39, 62)):
        for y in range(y_top, y_bot + 1):
            c.px(ax, y, cd[4] if ax < 40 else ch[3])
            if y % 4 == 0:
                c.px(ax + 1, y, dw[1])

    # Middle dense irregular multi-lobed foliage tier
    for cx, cy, rx, ry, sd in (
        (17, 25, 12, 8, 6),
        (63, 26, 12, 8, 7),
        (31, 27, 13, 8, 8),
        (49, 27, 13, 8, 9),
        (11, 30, 8, 6, 10),
        (69, 31, 8, 6, 11),
    ):
        draw_serrated_puff(c, cx, cy, rx, ry, mid_cols, seed=sd, spikiness=0.28, flat_bottom=0.14)

    # Upper sunlit emerald crown tier (distinct asymmetric tufts)
    for cx, cy, rx, ry, sd in (
        (25, 16, 12, 8, 12),
        (53, 17, 12, 8, 13),
        (39, 13, 13, 8, 14),
        (38, 21, 12, 7, 15),
        (20, 21, 9, 6, 16),
        (58, 22, 9, 6, 17),
    ):
        draw_serrated_puff(c, cx, cy, rx, ry, top_cols, seed=sd, spikiness=0.27, flat_bottom=0.08)

    # Hanging green jungle liana vines dangling below canopy eaves
    for vx, vy0, vlen in ((21, 39, 8), (35, 42, 6), (46, 42, 7), (59, 40, 8)):
        for dy in range(vlen):
            c.px(vx + (dy % 2), vy0 + dy, fl[3] if dy < vlen - 2 else gn[4])

    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-flr-frn (2x2 = 32x32, Class B)
# Spread of serrated arching emerald tropical jungle fern fronds radiating from a mossy crown.
# ---------------------------------------------------------------------------
def draw_fern_frond(
    c: Canvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: float,
    droop: float,
    lit: bool,
    seed: int,
) -> None:
    """Serrated tropical sword-fern frond with alternating toothed pinnae."""
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]
    rad = math.radians(angle_deg)
    vx, vy = math.cos(rad), math.sin(rad)
    steps = max(7, int(length * 1.6))
    for i in range(1, steps + 1):
        t = i / steps
        px = x0 + vx * length * t
        py = y0 + vy * length * t + droop * (t * t)
        nx, ny = -vy, vx
        # Alternating serrated pinnae teeth on either side
        plen = int(round(3.2 * math.sin(math.pi * min(1.0, 0.15 + t * 0.85))))
        if i % 2 == 1 and plen >= 1:
            for side in (-1, 1):
                for s in range(1, plen + 1):
                    qx = int(round(px + nx * side * s))
                    qy = int(round(py + ny * side * s + 0.2 * s))
                    if s == plen:
                        col = fl[1] if lit else ink
                    else:
                        col = gn[4] if (lit and side * ny <= 0) else (gn[3] if lit else fl[2])
                    c.px(qx, qy, col)
        ix, iy = int(round(px)), int(round(py))
        c.px(ix, iy, gn[5] if (lit and t < 0.75) else (gn[3] if lit else fl[3]))


def make_flr_frn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fl = R["foliage"]
    gn = R["green"]
    wd = R["wood"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 16, 26, 12, 4, seed=2)

    # Dark mossy rhizome crown in center (16, 20)
    c.rect(13, 18, 19, 23, wd[1])
    c.rect(14, 19, 18, 22, fl[1])

    # Lower shaded radiating fern fronds
    for ang, ln, drp, sd in ((-152, 13, 4.0, 1), (-28, 13, 4.0, 2), (146, 13, 4.5, 3), (34, 13, 4.5, 4), (92, 10, 3.0, 5), (-90, 11, 2.0, 6)):
        draw_fern_frond(c, 16, 19, ang, ln, drp, lit=False, seed=sd)

    # Upper sunlit emerald serrated fern fronds
    for ang, ln, drp, sd in ((-122, 13, 3.0, 7), (-58, 13, 3.2, 8), (174, 14, 4.0, 9), (6, 14, 4.0, 10), (120, 11, 3.8, 11), (62, 11, 3.8, 12)):
        draw_fern_frond(c, 16, 18, ang, ln, drp, lit=True, seed=sd)

    # Curled lime-green fiddlehead shoots rising out of center crown!
    for fx, fy, dx in ((15, 17, -1), (17, 18, 1)):
        c.vline(fx, fy - 4, fy, gn[4])
        c.px(fx + dx, fy - 5, gn[5])
        c.px(fx + dx * 2, fy - 4, gn[5])
        c.px(fx + dx, fy - 3, fl[2])
    c.px(16, 20, ink)
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-flr-hib (2x2 = 32x32, Class B)
# Irregular multi-lobed tropical hibiscus shrub dotted with vivid crimson-and-gold blossoms.
# ---------------------------------------------------------------------------
def draw_hibiscus_flower(c: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """5-petal vivid crimson-and-coral tropical hibiscus with golden stamen tip."""
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]
    og = R["orange"]
    # 5 irregular petals around deep ruby throat
    petals = [(-2, -1), (0, -2), (2, -1), (-1, 2), (2, 1)]
    for idx, (ox, oy) in enumerate(petals):
        col = rd[4] if (bright and idx < 3) else (rd[3] if bright else rd[2])
        c.px(cx + ox, cy + oy, col)
        if idx in (0, 1, 2):
            c.px(cx + ox // 2, cy + oy // 2, pk[4] if bright else rd[3])
    c.rect(cx - 1, cy - 1, cx + 1, cy + 1, rd[3] if bright else rd[2])
    c.px(cx - 1, cy - 1, pk[4])
    c.px(cx, cy, rd[1])  # Deep crimson throat
    # Protruding golden-orange hibiscus pistil/stamen!
    c.px(cx + 1, cy - 1, og[4])
    c.px(cx + 1, cy - 2, yl[5])


def make_flr_hib() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fl = R["foliage"]
    gn = R["green"]
    wd = R["wood"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 16, 27, 12, 4, seed=4)

    # Branched woody shrub stems peeking beneath irregular leaf clumps
    for sx0, sx1 in ((16, 11), (16, 16), (16, 21)):
        c.line(16, 27, sx1, 20, wd[2])
        c.px(sx1, 25, wd[4])

    back_cols = [ink, fl[0], fl[1], fl[2], gn[2], gn[3]]
    front_cols = [ink, fl[0], fl[2], gn[2], gn[3], gn[4]]

    # 7 asymmetric jagged leaf clusters (zero round bush silhouette!)
    for cx, cy, rx, ry, sd in ((8, 20, 6, 5, 1), (24, 21, 6, 5, 2), (16, 22, 7, 5, 3)):
        draw_serrated_puff(c, cx, cy, rx, ry, back_cols, seed=sd, spikiness=0.32, flat_bottom=0.18)

    for cx, cy, rx, ry, sd in ((11, 13, 7, 6, 4), (21, 14, 7, 6, 5), (15, 10, 6, 5, 6), (16, 17, 7, 5, 7)):
        draw_serrated_puff(c, cx, cy, rx, ry, front_cols, seed=sd, spikiness=0.30, flat_bottom=0.10)

    # Protruding serrated leaf tips breaking the outer contour
    for tx, ty, col in ((3, 18, gn[3]), (4, 12, gn[4]), (14, 4, gn[5]), (27, 13, gn[3]), (28, 20, fl[3])):
        c.px(tx, ty, col)
        c.px(tx + (1 if tx < 16 else -1), ty + 1, gn[2])

    # 5 vivid crimson-and-gold hibiscus blossoms + 2 unopened red buds
    draw_hibiscus_flower(c, 10, 12, bright=True)
    draw_hibiscus_flower(c, 19, 10, bright=True)
    draw_hibiscus_flower(c, 15, 18, bright=True)
    draw_hibiscus_flower(c, 7, 20, bright=False)
    draw_hibiscus_flower(c, 23, 18, bright=False)
    # Buds
    c.px(13, 6, R["red"][4])
    c.px(25, 13, R["red"][3])

    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-flr-bmb (2x4 = 32x64, Class C)
# Cluster of slender segmented jade bamboo stalks topped with jagged feathery leaf sprays.
# ---------------------------------------------------------------------------
def draw_bamboo_spray(c: Canvas, cx: int, cy: int, lit: bool, seed: int) -> None:
    """Jagged dagger-bladed bamboo leaf fan spray (5 sharp radiating blades)."""
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]
    blades = [
        (-6, -2), (-4, 3), (0, 5), (5, 3), (6, -1), (-3, -5), (4, -4),
    ]
    for idx, (dx, dy) in enumerate(blades):
        if (idx + seed) % 5 == 0:
            continue
        steps = max(abs(dx), abs(dy), 1)
        for s in range(steps + 1):
            t = s / steps
            px = int(round(cx + dx * t))
            py = int(round(cy + dy * t + 0.8 * (t * t)))
            if s == steps:
                col = fl[1] if lit else ink
            elif lit and dy <= 2:
                col = gn[5] if s <= 2 else gn[4]
            elif lit:
                col = gn[3]
            else:
                col = fl[3] if s <= 2 else fl[1]
            c.px(px, py, col)
            if 1 <= s <= steps - 2:
                c.px(px, py + 1, gn[2] if lit else fl[0])


def make_flr_bmb() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    gn = R["green"]
    fl = R["foliage"]
    md = R["midori"]
    st = R["straw"]
    ch = R["cha"]
    ink = R["ink"][0]

    draw_scalloped_shadow(c, 16, 59, 11, 3, seed=7)
    draw_sandy_root_mound(c, 16, 57, 9, 3, seed=10)

    # Back foliage sprays behind culms
    for sx, sy, sd in ((9, 18, 1), (23, 20, 2), (15, 11, 3), (22, 31, 4)):
        draw_bamboo_spray(c, sx, sy, lit=False, seed=sd)

    # 6 slender segmented jade & golden-green bamboo culms with crisp node rings
    culms = [
        # (x_base, x_top, y_top, y_bot, width, lit_mode)
        (11, 9, 13, 56, 2, "back"),
        (21, 23, 15, 56, 2, "back"),
        (18, 19, 8, 57, 3, "mid"),
        (8, 6, 22, 57, 2, "lit"),
        (14, 13, 6, 58, 3, "lit"),
        (23, 25, 25, 57, 2, "mid"),
    ]
    for idx, (xb, xt, yt, yb, w_c, mode) in enumerate(culms):
        for y in range(yt, yb + 1):
            t = (y - yt) / max(1, yb - yt)
            xc = int(round(xt + (xb - xt) * t))
            node = (y + idx * 3) % 7 == 0
            if node:
                c.hline(xc - 1, xc + w_c, y, fl[0] if mode == "back" else ink)
                c.hline(xc, xc + w_c - 1, y - 1, st[4] if mode == "lit" else md[6])
                continue
            for dx in range(w_c):
                px = xc + dx
                if mode == "back":
                    col = fl[2] if dx == 0 else fl[0]
                elif mode == "mid":
                    col = gn[3] if dx == 0 else (gn[2] if dx == 1 else fl[1])
                else:
                    col = gn[5] if dx == 0 else (gn[3] if dx == 1 else fl[2])
                c.px(px, y, col)

    # Young conical bamboo shoots sprouting at base!
    for sx, sy in ((10, 55), (20, 56)):
        c.poly([(sx - 1, sy + 2), (sx + 2, sy + 2), (sx, sy - 3)], ch[4])
        c.px(sx, sy - 2, st[4])
        c.px(sx + 1, sy + 1, ch[2])

    # Jagged feathery upper & side bamboo leaf sprays
    for sx, sy, lit, sd in (
        (13, 7, True, 5),
        (19, 9, True, 6),
        (8, 14, True, 7),
        (23, 16, False, 8),
        (6, 23, True, 9),
        (15, 21, True, 10),
        (25, 26, True, 11),
        (10, 33, True, 12),
    ):
        draw_bamboo_spray(c, sx, sy, lit=lit, seed=sd)

    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-flr-mns (2x2 = 32x32, Class B)
# Lush tropical monstera plant cluster with split glossy heart-shaped jungle leaves.
# ---------------------------------------------------------------------------
def draw_monstera_leaf(
    c: Canvas,
    cx: float,
    cy: float,
    angle_deg: float,
    rx: float,
    ry: float,
    lit: bool,
    seed: int,
) -> None:
    """Glossy heart-shaped Monstera deliciosa leaf with deep rib clefts & fenestration holes!"""
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    pad = int(max(rx, ry)) + 3
    pts_in: set[tuple[int, int]] = set()
    local_uv: dict[tuple[int, int], tuple[float, float]] = {}

    for y in range(max(0, int(cy - pad)), min(c.h, int(cy + pad + 1))):
        for x in range(max(0, int(cx - pad)), min(c.w, int(cx + pad + 1))):
            # Rotate into leaf coordinates: u along midrib (-1 base -> +1 tip), v across width
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / max(1.0, rx)
            v = (-dx * sa + dy * ca) / max(1.0, ry)
            # Heart-shaped lamina envelope: notched basal lobes at u < -0.5, tapered tip at u -> 1.0
            if u < -0.85 or u > 1.05:
                continue
            half_v = math.sin(math.pi * min(1.0, max(0.0, (u + 0.85) / 1.9))) ** 0.72
            if u < -0.52 and abs(v) < 0.25:
                continue  # Basal heart sinus notch
            if abs(v) > half_v:
                continue
            # Characteristic Monstera deep marginal rib splits!
            rib_band = int(math.floor((u + 0.7) * 3.6))
            if rib_band in (1, 3, 5) and abs(v) > 0.36 * half_v and ((rib_band + seed) % 2 == (1 if v > 0 else 0)):
                if abs((u + 0.7) * 3.6 - rib_band - 0.5) < 0.22:
                    continue
            # Interior oval fenestration hole near midrib
            if 0.05 < u < 0.35 and 0.22 < abs(v) < 0.52 and ((seed + (1 if v > 0 else 0)) % 2 == 0):
                continue
            pts_in.add((x, y))
            local_uv[(x, y)] = (u, v)

    for (x, y) in pts_in:
        u, v = local_uv[(x, y)]
        edge = any(nb not in pts_in for nb in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if edge:
            c.px(x, y, fl[0] if lit else ink)
        elif abs(v) < 0.14 and u < 0.75:
            c.px(x, y, gn[5] if lit else gn[3])  # Bright central midrib
        else:
            # Top-left glossy tropical sheen
            top_left = (x - cx) + (y - cy) < -1.0
            if lit and top_left:
                c.px(x, y, gn[4] if (x + y) % 4 != 0 else gn[5])
            elif lit:
                c.px(x, y, gn[3] if v < 0.4 else fl[3])
            else:
                c.px(x, y, fl[2] if top_left else fl[1])


def make_flr_mns() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fl = R["foliage"]
    gn = R["green"]
    wd = R["wood"]

    draw_scalloped_shadow(c, 16, 27, 12, 4, seed=12)

    # Mossy jungle root & aerial root tendrils at base
    c.rect(13, 22, 19, 26, wd[2])
    c.line(13, 24, 9, 27, wd[3])
    c.line(19, 24, 23, 27, wd[1])

    # Back shaded split monstera leaves + petioles
    for lx, ly, ang, rx, ry, sd in ((8, 17, -145, 6.5, 5.2, 1), (24, 18, -32, 6.5, 5.2, 2), (16, 22, 92, 6.0, 5.0, 3)):
        c.line(16, 23, int(lx), int(ly), fl[1])
        draw_monstera_leaf(c, lx, ly, ang, rx, ry, lit=False, seed=sd)

    # Upper sunlit split & fenestrated monstera leaves fanning outward in 3/4 view
    for lx, ly, ang, rx, ry, sd in (
        (10, 10, -118, 7.2, 5.8, 4),
        (21, 10, -58, 7.0, 5.6, 5),
        (23, 20, 24, 6.5, 5.2, 6),
        (9, 21, 152, 6.2, 5.0, 7),
        (16, 14, -88, 6.8, 5.6, 8),
    ):
        c.line(16, 22, int(lx), int(ly), gn[3])
        draw_monstera_leaf(c, lx, ly, ang, rx, ry, lit=True, seed=sd)

    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-flr-frd (3x2 = 48x32, Class B, decal=True)
# Flat scatter of fallen sun-dried palm fronds and split brown coconut husks on beach sand.
# ---------------------------------------------------------------------------
def make_flr_frd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["straw"]
    ch = R["cha"]
    yl = R["yellow"]
    md = R["midori"]
    cr = R["cream"]
    wd = R["wood"]
    ink = R["ink"][0]

    # Subtle sand-impression scatter flecks (decal: flat on beach sand, no block wall shadow)
    for sx, sy, rx, ry in ((18, 17, 12, 4), (31, 19, 10, 4)):
        for y in range(sy - ry, sy + ry + 1):
            for x in range(sx - rx, sx + rx + 1):
                if ((x - sx) / rx) ** 2 + ((y - sy) / ry) ** 2 <= 1.0 and (x + y) % 2 == 0:
                    c.px(x, y, yl[2])

    # 1) Lower sun-bleached tan dried palm frond lying diagonally left-to-right (8,20 -> 39,14)
    tan_frond = [ch[1], ch[2], st[2], st[3], st[4], st[5]]
    draw_palm_frond(c, 8, 21, -11, 31, 1.8, 4.6, tan_frond, lit_top=True, seed=3)

    # 2) Upper olive-gold wilting palm frond crossing obliquely (38,9 -> 12,16)
    olive_frond = [wd[1], md[2], md[4], md[5], st[4], yl[4]]
    draw_palm_frond(c, 39, 9, 164, 26, 2.0, 4.2, olive_frond, lit_top=True, seed=7)

    # 3) Small broken dried frond tip fragment at bottom-left (6,25 -> 20,26)
    amber_frond = [wd[1], ch[2], ch[4], ch[5], ch[6], yl[4]]
    draw_palm_frond(c, 6, 25, 4, 14, 0.8, 3.4, amber_frond, lit_top=True, seed=9)

    # Whole fallen brown coconut (x=28..33, y=19..24)
    c.poly([(28, 21), (30, 19), (33, 20), (34, 22), (32, 24), (29, 24)], ch[3])
    c.hline(29, 31, 20, ch[5])
    c.px(30, 21, ch[6])
    c.hline(29, 33, 24, wd[1])
    c.px(32, 22, wd[0])  # Coconut "eyes"

    # Split-open brown coconut half showing snowy white coconut meat inside! (x=35..42, y=21..26)
    c.poly([(35, 23), (37, 21), (41, 21), (42, 24), (40, 26), (36, 26)], ch[2])
    c.hline(36, 41, 26, ink)
    c.rect(36, 22, 41, 24, cr[5])
    c.hline(37, 40, 22, R["white"][6])
    c.rect(38, 23, 39, 23, cr[3])  # Hollow cup center

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-flr-plm", 4, 5, "Class C", make_flr_plm),
    ("pi-w02-flr-pl2", 4, 5, "Class C", make_flr_pl2),
    ("pi-w02-flr-ban", 3, 4, "Class C", make_flr_ban),
    ("pi-w02-flr-mng", 4, 4, "Class C", make_flr_mng),
    ("pi-w02-flr-bny", 5, 5, "Class C", make_flr_bny),
    ("pi-w02-flr-frn", 2, 2, "Class B", make_flr_frn),
    ("pi-w02-flr-hib", 2, 2, "Class B", make_flr_hib),
    ("pi-w02-flr-bmb", 2, 4, "Class C", make_flr_bmb),
    ("pi-w02-flr-mns", 2, 2, "Class B", make_flr_mns),
    ("pi-w02-flr-frd", 3, 2, "Class B (decal)", make_flr_frd),
]


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 460
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Tropical Lagoon, Wreck & Jungle - Batch pi02_b01 Palms, Mangroves & Jungle Flora (4x QA | pirate-isles.json)",
        fill=(235, 244, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 48, 255),
            outline=(64, 92, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 66, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 96, 114, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 96, 114, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 134, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 46, 58, 255), outline=(104, 144, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 245, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 192, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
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

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
