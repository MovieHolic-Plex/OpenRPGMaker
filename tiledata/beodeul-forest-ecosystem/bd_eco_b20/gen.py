#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b20 (1 sprite)."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/bd_eco_b20/pieces"
)
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Draw a chunky 2-8px stepped pixel pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def leaf_tuft(c: MaterialCanvas, cx: int, cy: int, w: int, h: int, tone: int, *, mat: str = "foliage") -> None:
    """Draw one crisp scalloped 4-9px keyaki leaf-tuft cluster (diamond-stepped silhouette, never a flat brick)."""
    w, h = max(4, w), max(3, h)
    x0, y0 = cx - w // 2, cy - h // 2
    # Main horizontal leaf body + narrower crown & tip rows for natural serrated foliage silhouette
    pad(c, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
    pad(c, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=15)
    if w >= 6:
        c.R(x0 + 2, y0, max(2, w - 4), 1, mat, min(5, tone))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    bright_crown: bool = True,
    shaded_back: bool = False,
    drape: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt one organic multi-tufted 3D keyaki canopy lobe out of 9 overlapping 4-9px leaf tufts.

    Zero rectangular pillow boxes, zero smooth radial distance rings, strict 45-deg top-left sel-out:
      - Sunlit top-left tufts open directly with tones 4..5 against transparent sky
      - Mid-body stepped overlapping leaf shelves in tones 2..3 with deep tone-0..1 inter-tuft pockets
      - Shaded bottom-right overhang & drooping willow-oak leaf plumes in tones 0..2
    """
    tw = max(5, int(round(rx * 0.78)))
    th = max(4, int(round(ry * 0.74)))
    jx = (seed % 3) - 1

    # 1. Deep bottom-right & lower overhang tufts (tones 0..1)
    leaf_tuft(c, cx + rx // 2, cy + ry - 2, tw, th, 0)
    leaf_tuft(c, cx + rx - 2, cy + ry // 3, tw - 1, th, 0)
    leaf_tuft(c, cx - rx // 3, cy + ry - 2, tw, th - 1, 1)
    leaf_tuft(c, cx + rx - 2, cy - ry // 5, tw - 1, th, 1)
    leaf_tuft(c, cx + jx, cy + ry - 1, tw + 1, th - 1, 1)

    # 2. Cool forest shadow tufts across lower-left & right-center belly (tone 2)
    t_mid_lo = 1 if shaded_back else 2
    t_mid_hi = 2 if shaded_back else 3
    leaf_tuft(c, cx - rx + 2, cy + ry // 3, tw, th, t_mid_lo)
    leaf_tuft(c, cx + rx // 2, cy + ry // 4, tw + 1, th, t_mid_lo)
    leaf_tuft(c, cx + rx // 3, cy - ry // 3, tw, th, t_mid_lo)
    leaf_tuft(c, cx - rx // 4, cy + ry // 2, tw + 1, th, t_mid_lo)

    # 3. Rich mid-forest serrated leaf shelves (tone 3) + deep internal leaf-crevice pocket
    leaf_tuft(c, cx - rx + 2, cy - ry // 5, tw, th, t_mid_hi)
    leaf_tuft(c, cx, cy, tw + 2, th + 1, t_mid_hi)
    leaf_tuft(c, cx + rx // 3 + jx, cy - ry // 2, tw, th, t_mid_hi)
    # Crisp 3-4px internal leaf-pocket shadow notch separating upper & lower tuft shelves
    pad(c, cx + 1, cy + 1, max(3, tw // 2), 2, "foliage", 1 if not shaded_back else 0, notch=0)
    pad(c, cx - tw // 2, cy + 2, 3, 2, "foliage", 2 if not shaded_back else 1, notch=0)

    # 4. Sunlit 45-deg top-left olive-green tuft clusters (tone 4, open top-left silhouette edge!)
    if not shaded_back:
        leaf_tuft(c, cx - rx // 2, cy - ry // 2, tw, th, 4)
        leaf_tuft(c, cx - 1 + jx, cy - ry + 2, tw, th - 1, 4)
        leaf_tuft(c, cx - rx + 3, cy - 1, max(4, tw - 2), max(3, th - 1), 4)
        # Secondary sunlit ridge catchlight on upper-mid tuft
        pad(c, cx + 2, cy - ry // 2, max(3, tw // 2), 2, "foliage", 4, notch=3)
    else:
        leaf_tuft(c, cx - rx // 2, cy - ry // 2, tw - 1, th - 1, 3)

    # 5. Bright chartreuse crown tuft tips (tone 5, contiguous 3-5px stepped clusters)
    if bright_crown and not shaded_back:
        cw = max(3, min(6, rx // 2 + 1))
        pad(c, cx - rx // 2 - 1, cy - ry + 1, cw, 3, "foliage", 5, notch=15)
        pad(c, cx - rx + 2, cy - ry // 2 - 1, max(3, cw - 1), 2, "foliage", 5, notch=3)
        if rx >= 10:
            pad(c, cx + 1, cy - ry + 2, 4, 2, "foliage", 5, notch=3)

    # 6. Cascading willow-oak foliage plumes (stepped tapering 3-4px leaf locks, never boxy legs)
    if drape > 0:
        offsets = (-rx + 3, -rx // 3, rx // 4, rx - 4) if rx >= 11 else (-rx // 2, 1, rx // 2)
        for idx, ox in enumerate(offsets):
            px = cx + ox
            py = cy + ry - 1 + (idx % 2)
            dh = drape + (1 if idx == 1 else 0)
            t_top = 3 if (ox < 0 and not shaded_back) else (2 if ox <= 2 else 1)
            pad(c, px - 1, py, 4, max(2, dh - 1), "foliage", t_top, notch=15)
            c.R(px, py + max(1, dh - 2), 2, 2, "foliage", max(0, t_top - 1))


def wood_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "bark",
    seed: int = 0,
    sun_bias: float = 0.42,
) -> None:
    """Sculpt a chunky >=3-22px 3D furrowed trunk, primary bough, or high-arch buttress root."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dx_s, dy_s = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dx_s), abs(dy_s)) * 1.7)))
        horiz = abs(dx_s) > abs(dy_s) * 1.25
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_s * u, y0 + dy_s * u
            w = max(3, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                y_start, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    py = y_start + k
                    t = 3 if (k == 0 and ((px // 4 + seed) % 4 != 3)) else (
                        0 if k == w - 1 else (2 if k <= max(1, w // 3) else 1)
                    )
                    c.P(px, py, mat, t)
                    c.P(px + 1, py, mat, t)
            else:
                x_start, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = x_start + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 3) % 4
                    if k == 0:
                        t = 3 if plate != 3 else 2
                    elif k == w - 1:
                        t = 0
                    elif rel < sun_bias:
                        t = 3 if (w >= 7 and plate == 0) else 2
                    elif rel < 0.72:
                        furrow = w >= 8 and (k in (w // 2 - 1, w // 2 + 2)) and (((py + seed) // 4) % 2 == 0)
                        t = 0 if furrow else 1
                    else:
                        t = 1 if (plate == 1 and k < w - 2) else 0
                    c.P(px, py, mat, t)


def burl_knot(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, sun_left: bool = True) -> None:
    """Sculpt an organic swollen 3D burl nodule on the elder trunk."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d > 1.05:
                continue
            if dy == ry or (dx == rx and not sun_left) or (d > 0.78 and dy > 0):
                t = 0
            elif sun_left and dx <= 0 and dy <= 0 and d < 0.56:
                t = 3
            elif dy <= 0 or (sun_left and dx < rx // 2):
                t = 2
            else:
                t = 1
            if 0.24 <= d <= 0.45 and dy >= 0 and abs(dx) <= max(1, rx - 2):
                t = max(0, t - 1)
            c.P(cx + dx, cy + dy, "bark", t)


def slate_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, sun_left: bool = True, moss_cap: bool = False) -> None:
    """Sculpt a multi-faceted 3/4 slate shore stone with 40% top plane, bright bevel & shaded front."""
    top_h = max(3, int(round(h * 0.42)))
    pad(c, x, y + top_h - 1, w, h - top_h + 1, "stone", 1, notch=12)
    pad(c, x + 1, y + h - 2, max(2, w - 2), 2, "stone", 0, notch=12)
    if sun_left and w >= 6:
        pad(c, x + 1, y + top_h, max(2, w // 2 - 1), max(2, h - top_h - 1), "stone", 2, notch=4)
    elif w >= 6:
        pad(c, x + w // 2, y + top_h, max(2, w // 2 - 1), max(2, h - top_h - 1), "stone", 0, notch=8)

    pad(c, x, y, w, top_h, "stone", 3, notch=3)
    hl_w = max(2, (w * 3) // 5) if sun_left else max(2, w // 3)
    pad(c, x + 1, y, hl_w, max(2, top_h - 1), "stone", 4, notch=1)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), "stone", 4 if sun_left else 3)

    if moss_cap and w >= 6:
        mw = max(4, (w * 2) // 3)
        pad(c, x + 1, y, mw, max(2, top_h - 1), "moss", 3, notch=3)
        pad(c, x + 1, y, max(2, mw - 2), 2, "moss", 4, notch=1)
        if sun_left:
            c.R(x + 2, y, 2, 2, "moss", 5)


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, beard: int = 0, bright: bool = True) -> None:
    """Sculpt a plush 3/4 moss cushion with ~42% sunlit top plane and optional 2-3px hanging moss fringes."""
    pad(c, x + 1, y + h - 2, max(3, w - 1), 2, "moss", 0, notch=12)
    pad(c, x, y + 1, w, max(2, h - 1), "moss", 1, notch=15)
    pad(c, x, y, max(3, w - 1), max(2, h - 2), "moss", 3, notch=7)
    tw, th = max(2, (w * 3) // 5), max(2, (h + 1) // 2)
    pad(c, x + 1, y, tw, th, "moss", 4, notch=3)
    if bright and w >= 5:
        c.R(x + 1, y, max(2, tw - 2), min(2, th), "moss", 5)
    if beard > 0 and w >= 5:
        c.R(x + 1, y + h - 1, 2, beard, "moss", 2)
        c.VL(x + 3, y + h - 1, max(2, beard - 1), "moss", 1)


def fern_tuft(c: MaterialCanvas, cx: int, cy: int, *, flip: bool = False) -> None:
    """Draw a chunky 2-3px arching woodland fern rosette at the spring rim."""
    dirs = [(-5, -3, 4), (-6, 1, 5), (4, -2, 3), (5, 2, 3)]
    if flip:
        dirs = [(-dx, dy, t) for dx, dy, t in dirs]
    c.R(cx - 1, cy - 1, 3, 3, "foliage", 2)
    for dx, dy, top_t in dirs:
        steps = max(abs(dx), abs(dy))
        for k in range(1, steps + 1):
            px = cx + round(dx * k / steps)
            py = cy + round(dy * k / steps) + (1 if k == steps else 0)
            t = min(5, top_t + (1 if k <= 2 and top_t >= 4 else 0))
            c.R(px, py, 2, 2, "foliage", t if k < steps else max(2, t - 1))


def shelf_fungus(c: MaterialCanvas, x: int, y: int, w: int, h: int = 3) -> None:
    """Sculpt a 3/4 amber shelf conk mushroom with cream-lit top cap and rust underside."""
    c.R(x + 1, y + h, max(2, w - 2), 1, "bark", 0)
    pad(c, x, y + 1, w, h - 1, "fungi", 1, notch=15)
    pad(c, x + 1, y, max(3, w - 2), max(2, h - 1), "fungi", 2, notch=3)
    c.R(x + 1, y, max(2, w // 2), 1, "fungi", 3)


def spring_bloom_clump(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a chunky 2-3px woodland violet-blue flower cluster on a mossy bank."""
    pad(c, x - 1, y + 1, 5, 3, "foliage", 2, notch=12)
    c.R(x, y, 2, 2, "bloom", 2)
    c.P(x, y, "bloom", 3)
    c.R(x + 2, y + 1, 2, 2, "bloom", 1)
    c.P(x + 2, y + 1, "bloom", 2)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Remove any accidental 1px isolated alpha pixel or 1px single-tone confetti island."""
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                c.P(x, y, None)
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            cur = snap[y][x]
            if cur is None:
                continue
            nbrs = [snap[y + oy][x + ox] for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy)]
            if any(n == cur for n in nbrs):
                continue
            orth = [
                snap[y + oy][x + ox]
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if snap[y + oy][x + ox] is not None
            ]
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_elder_spring_mother() -> MaterialCanvas:
    """bd-eco-elder-spring-mother (96x96, 6x6): Sprawling 3/4 elder tree whose buttress roots cradle a clear blue spring basin."""
    c = MaterialCanvas(96, 96, RAMPS)

    # ── 1. Asymmetrical Ancient Mother Trunk (anchored back-left x~41, leaning gently over spring basin) ──
    pad(c, 26, 56, 36, 12, "bark", 0, notch=3)
    slate_boulder(c, 22, 60, 12, 8, sun_left=True, moss_cap=True)
    slate_boulder(c, 55, 57, 15, 9, sun_left=False, moss_cap=True)
    slate_boulder(c, 67, 61, 13, 9, sun_left=False, moss_cap=True)

    wood_limb(
        c,
        [(43, 27, 16), (41, 36, 18), (41, 46, 20), (42, 55, 24), (44, 62, 28)],
        seed=7,
        sun_bias=0.45,
    )
    burl_knot(c, 32, 43, 5, 4, sun_left=True)
    burl_knot(c, 51, 40, 5, 3, sun_left=False)
    burl_knot(c, 34, 52, 4, 3, sun_left=True)

    # Staggered 3/4 Spring-Source Hollow at lower-right trunk collar (x=41..51, y=51..62)
    # Asymmetrical arch + 3px sunlit left inner wall thickness
    pad(c, 41, 52, 10, 10, "bark", 0, notch=3)
    pad(c, 39, 53, 3, 9, "bark", 2, notch=1)
    c.VL(41, 54, 7, "bark", 3)
    c.VL(51, 53, 8, "bark", 1)
    slate_boulder(c, 39, 60, 14, 6, sun_left=True, moss_cap=False)

    # ── 2. Clear Blue 3/4 Spring Basin (x=26..77, y=64..86 — staggered asymmetrically forward-right!) ──
    pad(c, 27, 66, 48, 19, "water", 1, notch=15)
    pad(c, 25, 70, 52, 13, "water", 1, notch=15)
    pad(c, 31, 64, 42, 6, "water", 0, notch=3)
    # Sunlit clear sky-blue shallow shelves along front/left/right submerged ledges (tone 2)
    pad(c, 28, 77, 45, 8, "water", 2, notch=12)
    pad(c, 25, 72, 9, 8, "water", 2, notch=5)
    pad(c, 68, 71, 9, 9, "water", 2, notch=10)
    # Mid-azure ring (tone 1) + deep emerald-teal serene spring core (tone 0)
    pad(c, 31, 68, 39, 13, "water", 1, notch=15)
    pad(c, 37, 69, 28, 10, "water", 0, notch=15)
    pad(c, 42, 66, 21, 5, "water", 0, notch=3)

    # Bubbling crystal spring cascade pouring diagonally out of the trunk hollow into the pool
    pad(c, 43, 57, 5, 10, "water", 1, notch=1)
    c.R(44, 58, 3, 9, "water", 2)
    c.R(44, 58, 2, 3, "water", 3)
    c.R(45, 62, 2, 2, "water", 3)
    pad(c, 42, 66, 9, 3, "water", 2, notch=12)
    c.R(43, 66, 5, 2, "water", 3)

    # Chunky 2-6px horizontal 3/4 water ripple clusters
    c.R(38, 73, 5, 1, "water", 2)
    c.R(39, 73, 2, 1, "water", 3)
    c.R(55, 72, 6, 1, "water", 2)
    c.R(57, 72, 2, 1, "water", 3)
    c.R(46, 77, 6, 2, "water", 2)
    c.R(48, 77, 3, 1, "water", 3)
    c.R(33, 80, 5, 1, "water", 3)
    c.R(61, 79, 5, 1, "water", 2)

    # ── 3. Asymmetrical Buttress Roots Cradling the Spring Basin (staggered 3/4 Y-depth!) ──
    # Heavy west buttress anchoring high on mossy woodland bank (terminates at y=79)
    wood_limb(c, [(32, 47, 8), (22, 56, 7), (14, 65, 6), (9, 73, 5), (8, 78, 4)], seed=11)
    # Front-left cradling root claw wrapping around the southwest basin shoulder (reaches y=86)
    wood_limb(c, [(35, 53, 8), (27, 62, 7), (22, 72, 6), (22, 80, 5), (27, 86, 4)], seed=17)
    # Submerged drinking rootlet dipping into northwest water
    wood_limb(c, [(32, 59, 5), (30, 64, 4), (30, 68, 3)], seed=19)

    # Long sinuous east cradling buttress sweeping wide around the right spring bank (staggered Y!)
    wood_limb(c, [(52, 49, 8), (64, 56, 7), (75, 64, 6), (81, 72, 5), (78, 80, 5), (72, 85, 4)], seed=23)
    # Outer back-right counter-buttress flaring onto upper-right turf (terminates higher at y=73)
    wood_limb(c, [(54, 46, 6), (67, 53, 5), (79, 60, 5), (87, 68, 4), (89, 72, 3)], seed=29)
    # Northeast drinking root finger touching water surface
    wood_limb(c, [(53, 57, 5), (58, 62, 4), (60, 67, 3)], seed=31)

    # ── 4. Staggered 3/4 Slate Rim Boulders & Forest Spring Micro-Ecosystem ──
    slate_boulder(c, 11, 73, 11, 9, sun_left=True, moss_cap=True)
    slate_boulder(c, 78, 72, 11, 9, sun_left=False, moss_cap=True)
    slate_boulder(c, 28, 82, 13, 8, sun_left=True, moss_cap=True)
    slate_boulder(c, 40, 84, 12, 7, sun_left=True, moss_cap=False)
    slate_boulder(c, 51, 83, 13, 8, sun_left=False, moss_cap=True)
    slate_boulder(c, 63, 81, 12, 8, sun_left=False, moss_cap=True)

    # Root toes gripping over the front-left & front-right basin boulders
    wood_limb(c, [(23, 80, 5), (27, 85, 4), (31, 88, 3)], seed=37)
    wood_limb(c, [(77, 78, 5), (73, 83, 4), (69, 86, 3)], seed=41)

    moss_cushion(c, 29, 55, 8, 5, beard=2, bright=True)
    moss_cushion(c, 52, 54, 8, 5, beard=2, bright=False)
    moss_cushion(c, 14, 65, 8, 5, beard=2, bright=True)
    moss_cushion(c, 74, 64, 8, 5, beard=2, bright=False)
    moss_cushion(c, 83, 69, 7, 5, bright=False)

    fern_tuft(c, 21, 74, flip=False)
    fern_tuft(c, 77, 72, flip=True)
    shelf_fungus(c, 49, 44, 7, 3)
    shelf_fungus(c, 51, 48, 6, 3)
    shelf_fungus(c, 29, 49, 6, 3)
    spring_bloom_clump(c, 29, 80)
    spring_bloom_clump(c, 68, 79)

    # ── 5. Heavy Spreading Primary Boughs & 9 Asymmetrical Keyaki Canopy Lobes (x=3..93, y=2..50) ──
    # Deep back-layer canopy masses painted behind primary limbs
    keyaki_lobe(c, 24, 21, 13, 10, bright_crown=False, shaded_back=True, seed=1)
    keyaki_lobe(c, 47, 18, 15, 10, bright_crown=False, shaded_back=True, seed=2)
    keyaki_lobe(c, 69, 22, 14, 10, bright_crown=False, shaded_back=True, seed=3)

    # Four gnarled primary boughs radiating asymmetrically from the mother trunk (x~41, y~31)
    wood_limb(c, [(37, 35, 8), (26, 30, 7), (16, 29, 5), (9, 31, 4)], seed=43)
    wood_limb(c, [(47, 34, 8), (60, 29, 7), (73, 27, 6), (83, 29, 4)], seed=47)
    wood_limb(c, [(39, 29, 7), (31, 20, 6), (24, 14, 4)], seed=53)
    wood_limb(c, [(45, 29, 7), (56, 20, 6), (66, 15, 4)], seed=59)
    pad(c, 34, 33, 18, 4, "bark", 0, notch=3)

    # Far-left lower cascading willow-oak bough lobe (overhanging high west root, y=23..47)
    keyaki_lobe(c, 15, 34, 12, 9, bright_crown=True, drape=4, seed=4)
    # Far-right lower sweeping bough lobe (reaching further east over spring bank, y=21..45)
    keyaki_lobe(c, 80, 32, 13, 9, bright_crown=True, drape=4, seed=5)

    # Mid-left sunlit forward shoulder lobe & Mid-right wide canopy lobe (staggered Y!)
    keyaki_lobe(c, 23, 23, 13, 9, bright_crown=True, drape=3, seed=6)
    keyaki_lobe(c, 68, 23, 14, 9, bright_crown=True, drape=3, seed=7)

    # Deep inter-lobe canopy crevices + peek-through gnarled wood forks!
    pad(c, 27, 26, 8, 6, "foliage", 0, notch=3)
    pad(c, 55, 25, 9, 7, "foliage", 0, notch=3)
    wood_limb(c, [(30, 30, 5), (25, 28, 4)], seed=61)
    wood_limb(c, [(58, 29, 5), (64, 27, 4)], seed=67)

    # Center-left & Center-right overarching bough lobes (high enough to showcase trunk & hollow!)
    keyaki_lobe(c, 35, 23, 11, 8, bright_crown=True, drape=3, seed=8)
    keyaki_lobe(c, 54, 24, 12, 8, bright_crown=True, drape=3, seed=9)
    # Peek-through central upper fork glimpse
    c.R(42, 23, 3, 4, "bark", 2)
    c.VL(44, 23, 4, "bark", 0)

    # Upper-left sunlit crown shoulder, Upper-right crown dome & Towering Apex Crown (y=2..21)
    keyaki_lobe(c, 29, 13, 12, 8, bright_crown=True, seed=10)
    keyaki_lobe(c, 58, 14, 13, 8, bright_crown=True, seed=11)
    keyaki_lobe(c, 43, 10, 15, 8, bright_crown=True, seed=12)

    # Subtle 3px world-space cluster variation inside upper foliage midtones
    for py in range(2, 30):
        for px in range(6, 90):
            g = c.get(px, py)
            if g and g[0] == "foliage" and 2 <= g[1] <= 4:
                _, nt = tex_cluster(px, py, "foliage", g[1], s=73, scale=3, amt=0.22)
                c.P(px, py, "foliage", max(1, min(5, nt)))

    # ── 6. Grounded 2px Opaque Contact Shadows beneath Buttress Roots & Front Basin Boulders ──
    c.foot_shadow(7, 80, 15, h=2, mat="foliage", t=0)
    c.foot_shadow(78, 79, 12, h=2, mat="foliage", t=0)
    c.foot_shadow(26, 89, 50, h=2, mat="foliage", t=0)
    c.foot_shadow(38, 91, 27, h=2, mat="foliage", t=0)

    clean_single_speckles(c)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "bd-eco-elder-spring-mother.png"
    canvas = build_elder_spring_mother()
    canvas.save(target)
    print(f"Generated {target.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
