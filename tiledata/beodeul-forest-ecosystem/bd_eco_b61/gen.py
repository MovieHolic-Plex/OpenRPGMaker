#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b61 (1 sprite).

Target:
  - bd-eco-elder-stag-shrine.png (96x96 px = 6x6 tiles, 버들 사슴신상 모신 성소거목, formClass=A, decal=False):
    Sacred 3/4 elder oak sheltering a carved mossy stone stag statue and candle altar
    between its sweeping root buttresses.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b61/pieces"


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def draw_bark_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, bough, or sweeping root buttress."""
    max_t = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(1.0, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.7)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py + seed) // 4 + px // 2) % 4
                    if rel < 0.22:
                        tone = 4 + lit_bias
                    elif rel < 0.48:
                        tone = (4 if (plate == 0 and rel < 0.34) else 3) + lit_bias
                    elif rel < 0.72:
                        tone = (1 if (rad >= 4.0 and plate == 2 and 0.54 < rel < 0.66) else 2) + lit_bias
                    elif rel < 0.88:
                        tone = 1 + min(0, lit_bias)
                    else:
                        tone = 0
                    c.P(px, py, mat, max(0, min(max_t, tone)))


def keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "oak_foliage",
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt one 3D multi-tuft Keyaki/Oak foliage lobe with jagged stepped 2-5px leaf projections.

    Zero radial blob() domes, zero dark outline rings around sunlit top-left crowns.
    """
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 6, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 6, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(6, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(6, rx - 1), 4),
        (-rx + 4, -ry // 2, 5, 4),
        (rx - 4, ry // 2 - 1, 5, 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                if w_b >= 9 and (dy in (0, h_b - 1)) and (dx in (1, w_b - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    # Soft 1-step inter-lobe shadow pocket onto background foliage above
    for (px, py) in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] == mat:
                c.P(px, py - 1, mat, max(1, g[1] - 1))

    for (px, py) in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        if score > 0.52:
            t = 5 if sun_crown else 4
        elif score > 0.14:
            t = 4
        elif score > -0.24:
            t = 3
        elif score > -0.60:
            t = 2
        else:
            t = 1
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(5, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.48 and ny > 0.05:
            tone = 0 if (lower_skirt and ny > 0.35) else min(tone, 1)
        elif is_bot and ny > 0.42:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            tone = max(tone, 4 if sun_crown else 3)
        c.P(px, py, mat, tone)

    # Crisp stepped 4-6px foreground Keyaki leaf-tuft shelves + localized 2x3 leaf-cleft pockets
    tufts = [
        (-rx // 2, -ry // 2, 6, 3, min(5, 5 + tone_shift)),
        (0, -ry // 2 - 1, 6, 3, min(5, 5 + tone_shift)),
        (-rx // 2 - 2, -1, 6, 3, max(3, min(5, 4 + tone_shift))),
        (1, -2, 6, 3, max(3, min(5, 4 + tone_shift))),
        (-3, 2, 6, 3, max(2, min(4, 3 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(3, 2 + tone_shift))),
        (0, ry // 2, 6, 3, max(1, min(2, 1 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= 4 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 4, 2, mat, max(1, tt - 2), notch=0)


def draw_fern_clump(c: MaterialCanvas, cx: int, cy: int, *, flip: int = 1) -> None:
    """Paint chunky 2-4px stepped woodland fern blades (zero 1px stray pixels)."""
    c.R(cx - 2, cy, 5, 2, "lush_green", 2)
    # Sweeping outer & upper fronds
    pad(c, cx - 5 * flip if flip > 0 else cx + 1, cy - 2, 5, 2, "lush_green", 4, notch=1)
    pad(c, cx - 3, cy - 4, 4, 2, "lush_green", 5, notch=2)
    pad(c, cx + 1, cy - 3, 5, 2, "lush_green", 3, notch=2)
    c.R(cx - 2, cy - 4, 2, 2, "lush_green", 6)
    c.R(cx - 1, cy + 1, 4, 2, "lush_green", 1)


def draw_root_mushrooms(c: MaterialCanvas, x: int, y: int) -> None:
    """Paint a chunky stepped 2-tier woodland mushroom pair on a root pocket."""
    # Larger cap (stepped trapezoid, 3/4 top visible) + cream stem
    c.R(x + 2, y + 3, 2, 3, "birch_cream", 5)
    c.VL(x + 3, y + 3, 3, "birch_cream", 3)
    c.R(x, y + 1, 6, 2, "fungi_berry", 3)
    c.R(x + 1, y, 4, 2, "fungi_berry", 4)
    c.R(x + 1, y, 2, 1, "fungi_berry", 5)
    c.HL(x + 1, y + 2, 4, "fungi_berry", 1)
    # Smaller companion cap staggered lower-right
    c.R(x + 6, y + 5, 2, 2, "birch_cream", 4)
    c.R(x + 5, y + 3, 4, 2, "fungi_berry", 3)
    c.R(x + 5, y + 3, 2, 1, "fungi_berry", 4)


def draw_carved_stag_statue(c: MaterialCanvas, ox: int, oy: int) -> None:
    """Sculpt a regal 3/4 mossy carved Roman-stone stag statue on a beveled pedestal.

    Anchor `(ox, oy)` = top-left of the stone statue pedestal `(36, 69)`.
    """
    # 1. Rear stone pedestal (`w=24, top=4, front=5` -> ~45% 3/4 top plane)
    c.box3(ox, oy, 24, 4, 5, "slate_stone", tt=4, ft=2, seed=41)
    c.R(ox + 4, oy + 5, 16, 3, "slate_stone", 1)
    c.HL(ox + 4, oy + 5, 16, "slate_stone", 0)
    pad(c, ox + 1, oy + 1, 6, 3, "moss_olive", 3, notch=3)
    c.R(ox + 2, oy + 1, 3, 2, "moss_olive", 4)
    c.R(ox + 4, oy + 2, 16, 2, "slate_stone", 1)

    # 2. Stag Statue Sculpted Body (regal 3/4 recumbent guardian stag centered inside dark hollow)
    # Hindquarters & folded stone haunch (ox+11..ox+20, oy-7..oy+2)
    pad(c, ox + 11, oy - 7, 9, 9, "roman_marble", 3, notch=3)
    pad(c, ox + 13, oy - 5, 7, 7, "roman_marble", 2, notch=2)
    c.VL(ox + 19, oy - 5, 6, "roman_marble", 1)
    # Visible 3/4 sunlit back plane
    c.R(ox + 8, oy - 8, 10, 3, "roman_marble", 5)
    c.HL(ox + 8, oy - 8, 8, "roman_marble", 6)

    # Proud 3/4 chest & torso (ox+5..ox+13, oy-9..oy+2)
    pad(c, ox + 5, oy - 8, 9, 9, "roman_marble", 4, notch=1)
    pad(c, ox + 5, oy - 8, 5, 7, "roman_marble", 5, notch=1)
    c.R(ox + 5, oy - 7, 3, 5, "roman_marble", 6)
    # Tucked forelegs & folded hindleg relief on pedestal top
    c.R(ox + 4, oy - 1, 5, 3, "roman_marble", 4)
    c.R(ox + 4, oy, 3, 2, "roman_marble", 5)
    c.VL(ox + 9, oy - 3, 5, "roman_marble", 1)
    c.R(ox + 10, oy, 8, 2, "roman_marble", 3)
    c.HL(ox + 10, oy - 1, 7, "roman_marble", 1)
    c.R(ox + 19, oy - 3, 2, 3, "roman_marble", 2)

    # Sacred moss mantle resting on the stag's 3/4 back & right shoulder
    pad(c, ox + 10, oy - 9, 8, 3, "moss_olive", 3, notch=3)
    c.R(ox + 11, oy - 9, 5, 2, "moss_olive", 4)
    c.R(ox + 12, oy - 9, 2, 1, "moss_olive", 5)

    # 3. Graceful Upright Cervine Neck & Noble 3/4 Stag Head (ox+2..ox+11, oy-17..oy-8)
    c.R(ox + 5, oy - 14, 5, 6, "roman_marble", 4)
    c.R(ox + 5, oy - 14, 2, 6, "roman_marble", 5)
    c.VL(ox + 9, oy - 13, 5, "roman_marble", 2)
    # Sculpted head & tapered cervine muzzle facing left-forward (clean gap from left trunk!)
    c.R(ox + 4, oy - 17, 6, 4, "roman_marble", 5)
    c.R(ox + 5, oy - 17, 4, 2, "roman_marble", 6)
    c.R(ox + 2, oy - 15, 3, 2, "roman_marble", 4)  # tapered cervine snout
    c.P(ox + 2, oy - 15, "roman_marble", 6)        # sunlit nose bridge
    c.P(ox + 2, oy - 14, "roman_marble", 2)        # nostril shadow
    c.R(ox + 6, oy - 15, 2, 1, "roman_marble", 1)  # carved eye
    c.HL(ox + 4, oy - 13, 4, "roman_marble", 2)    # under-jaw shadow
    # Swept-back ear (ox+10..ox+12, oy-17..oy-16)
    c.R(ox + 10, oy - 17, 2, 2, "roman_marble", 4)

    # 4. Graceful Sweeping 2px Branched Stone Antlers (framed cleanly inside dark trunk hollow!)
    # Left/front antler beam curving outward-left then up into forked royal tines
    c.R(ox + 5, oy - 19, 2, 2, "roman_marble", 5)
    c.R(ox + 3, oy - 21, 3, 2, "roman_marble", 5)
    c.R(ox + 2, oy - 24, 2, 3, "roman_marble", 6)  # outer left royal tine
    c.R(ox + 5, oy - 23, 2, 2, "roman_marble", 6)  # inner left brow tine
    # Right/back antler beam sweeping right-upward into 3-point crown fork
    c.R(ox + 8, oy - 19, 2, 2, "roman_marble", 4)
    c.R(ox + 9, oy - 21, 4, 2, "roman_marble", 5)
    c.R(ox + 10, oy - 23, 2, 2, "roman_marble", 5)  # inner right tine
    c.R(ox + 13, oy - 24, 2, 3, "roman_marble", 6)  # tall right royal tine
    c.R(ox + 15, oy - 22, 2, 2, "roman_marble", 4)  # outer right tine


def draw_candle_altar(c: MaterialCanvas, ax: int, ay: int) -> None:
    """Sculpt a foreground 3/4 mossy stone candle altar (`ax=31, ay=76`) staggered below statue."""
    # 1. Stepped stone sanctuary hearth slab beneath altar (`w=46, top=5, front=3` at y=83..90)
    c.box3(ax - 5, ay + 7, 46, 5, 3, "slate_stone", tt=3, ft=1, seed=53)
    # Carved flagstone joints on hearth step
    c.VL(ax + 7, ay + 8, 7, "slate_stone", 1)
    c.VL(ax + 27, ay + 8, 7, "slate_stone", 1)
    pad(c, ax - 4, ay + 8, 6, 3, "moss_olive", 3, notch=3)
    pad(c, ax + 34, ay + 8, 6, 3, "moss_olive", 2, notch=2)

    # 2. Main 3/4 Carved Stone Candle Altar Table (`w=34, top=5, front=6` -> ~45% visible top plane)
    c.box3(ax + 1, ay, 34, 5, 6, "roman_marble", tt=4, ft=2, seed=67)
    # Overhanging altar mensa slab lip + carved druidic recessed altar niche on front face
    c.HL(ax, ay + 4, 36, "roman_marble", 5)
    c.HL(ax + 1, ay + 5, 34, "roman_marble", 1)
    c.R(ax + 8, ay + 6, 20, 4, "slate_stone", 1)
    c.R(ax + 15, ay + 6, 6, 4, "slate_stone", 0)
    # Warm candlelight bounce on altar top slab
    c.R(ax + 4, ay + 1, 28, 3, "roman_marble", 5)
    c.R(ax + 6, ay + 1, 9, 2, "birch_cream", 5)
    c.R(ax + 21, ay + 1, 9, 2, "birch_cream", 5)

    # Moss garlands draping altar corners
    pad(c, ax + 1, ay + 2, 6, 4, "moss_olive", 3, notch=4)
    c.R(ax + 2, ay + 2, 3, 2, "moss_olive", 4)
    pad(c, ax + 29, ay + 3, 6, 4, "moss_olive", 2, notch=8)
    c.R(ax + 30, ay + 3, 3, 2, "moss_olive", 3)

    # 3. Center Golden Offering Bowl on Altar Top Plane (3/4 foreshortened vessel + sacred berries)
    c.R(ax + 14, ay + 1, 8, 3, "ginkgo_gold", 3)
    c.HL(ax + 15, ay, 6, "ginkgo_gold", 4)
    c.HL(ax + 14, ay + 3, 8, "ginkgo_gold", 1)
    c.R(ax + 15, ay + 1, 3, 1, "ginkgo_gold", 5)
    c.R(ax + 16, ay, 4, 2, "fungi_berry", 3)
    c.R(ax + 16, ay, 2, 1, "fungi_berry", 4)

    # 4. Chunky Wax Votive Candles & Multi-Step Warm Teardrop Flames (2 clusters, varied heights)
    candles = [
        (ax + 5, ay - 4, 3, 6),   # tall left-outer candle
        (ax + 9, ay - 2, 3, 5),   # short left-inner candle
        (ax + 24, ay - 3, 3, 5),  # medium right-inner candle
        (ax + 28, ay - 5, 3, 7),  # tall right-outer candle
    ]
    for cx, cy, cw, ch in candles:
        # Cream wax cylinder (lit left, shaded right)
        c.R(cx, cy, cw, ch, "birch_cream", 5)
        c.VL(cx, cy, ch, "birch_cream", 6)
        c.VL(cx + cw - 1, cy, ch, "birch_cream", 3)
        c.HL(cx, cy + ch - 1, cw, "birch_cream", 2)
        # Chunky 2-3px warm flame (amber halo + bright cream-gold core, zero 1px noise)
        c.R(cx, cy - 3, 3, 3, "autumn_amber", 4)
        c.R(cx + 1, cy - 4, 2, 2, "ginkgo_gold", 4)
        c.R(cx + 1, cy - 2, 2, 2, "fungi_berry", 5)


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int = 86) -> None:
    """Close accidental 1-2px interior pinholes and remove any 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    valid = [
                        g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if (g := c.get(x + ox, y + oy)) is not None
                    ]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    protected = {"fungi_berry", "ginkgo_gold", "autumn_amber", "birch_cream", "roman_marble"}
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None or cur[0] in protected:
                    continue
                valid = [
                    g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if (g := c.get(x + ox, y + oy)) is not None
                ]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_elder_stag_shrine(ramps: PaletteRamps) -> MaterialCanvas:
    """96x96 sacred 3/4 elder oak sheltering a carved mossy stone stag statue and candle altar."""
    c = MaterialCanvas(96, 96, ramps)

    # 1. Grounded 3/4 Mossy Woodland Sanctuary Mound tying sweeping root buttresses together
    pad(c, 12, 81, 72, 7, "moss_olive", 1, notch=15)
    pad(c, 15, 76, 66, 8, "moss_olive", 2, notch=15)
    pad(c, 19, 73, 58, 6, "moss_olive", 3, notch=15)
    pad(c, 16, 77, 14, 4, "moss_olive", 4, notch=3)
    c.R(18, 77, 6, 2, "moss_olive", 5)

    # 2. Deep Shaded Back-Canopy Skirt Behind the Elder Oak's Bough Crown (y=24..49)
    keyaki_lobe(c, 25, 36, 15, 9, seed=7, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 48, 35, 17, 9, seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 71, 38, 15, 9, seed=15, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # 3. Massive Ancient Elder Oak Trunk & Recessed Dark Grotto Alcove Hollow
    # Outer massive trunk columns & arched collar framing the sacred hollow (x=25..71, y=34..78)
    draw_bark_limb(c, [(31, 75, 7.2), (32, 61, 6.8), (35, 48, 6.3), (41, 38, 6.0)], seed=19)
    draw_bark_limb(c, [(65, 75, 7.0), (64, 61, 6.6), (60, 48, 6.1), (54, 38, 5.8)], lit_bias=-1, seed=23)
    draw_bark_limb(c, [(47, 42, 9.5), (48, 35, 8.5)], seed=27)

    # Deep dark shrine hollow inside the arched trunk base so pale stone stag & antlers pop cleanly at 1x!
    c.poly(
        [(33, 74), (34, 50), (40, 41), (48, 39), (56, 41), (62, 50), (63, 74)],
        lambda px, py: ("oak_bark", 0 if (px > 36 and py < 71) else 1),
    )
    # Inner 3/4 arch thickness rim on left wall (shows deep recessed cavity thickness)
    c.poly(
        [(33, 74), (34, 50), (40, 41), (43, 42), (37, 51), (36, 74)],
        lambda px, py: ("oak_bark", 1 if py < 54 else 2),
    )
    # Deepest shadow pocket directly behind antlers, stag head, and body
    pad(c, 36, 42, 24, 27, "oak_foliage", 0, notch=15)
    pad(c, 39, 40, 18, 5, "oak_bark", 0, notch=3)

    # 4. Sweeping 3/4 Root Buttresses & Upper Spreading Boughs
    # Far-left & far-right sweeping outer root buttresses
    draw_bark_limb(c, [(30, 68, 5.2), (22, 75, 4.3), (15, 80, 3.3), (10, 83, 2.2)], seed=31)
    draw_bark_limb(c, [(65, 68, 5.0), (73, 75, 4.1), (80, 80, 3.2), (86, 83, 2.1)], lit_bias=-1, seed=37)
    # Foreground inner root buttresses embracing the stone shrine sanctuary
    draw_bark_limb(c, [(32, 70, 4.8), (27, 78, 3.9), (22, 85, 3.0), (19, 88, 2.1)], seed=41)
    draw_bark_limb(c, [(64, 70, 4.6), (69, 78, 3.8), (74, 85, 2.9), (77, 88, 2.0)], lit_bias=-1, seed=43)

    # Four spreading upper primary boughs rising into the great elder canopy
    draw_bark_limb(c, [(36, 42, 4.8), (26, 35, 4.0), (17, 28, 3.2)], seed=47)
    draw_bark_limb(c, [(42, 38, 4.6), (38, 28, 3.8), (34, 19, 3.0)], seed=51)
    draw_bark_limb(c, [(53, 38, 4.5), (58, 28, 3.7), (63, 20, 2.9)], lit_bias=-1, seed=55)
    draw_bark_limb(c, [(59, 42, 4.6), (69, 35, 3.8), (79, 29, 3.0)], lit_bias=-1, seed=59)

    # Moss cushions, woodland ferns & root mushrooms on the sweeping root buttresses
    pad(c, 21, 74, 8, 4, "moss_olive", 4, notch=3)
    c.R(23, 74, 4, 2, "moss_olive", 5)
    pad(c, 68, 76, 8, 4, "moss_olive", 3, notch=3)
    c.R(69, 76, 4, 2, "moss_olive", 4)
    draw_fern_clump(c, 16, 84, flip=1)
    draw_fern_clump(c, 79, 85, flip=-1)
    draw_root_mushrooms(c, 20, 82)

    # 5. Grand Asymmetric 10-Lobe 3/4 Elder Oak Crown (painted BEFORE stag antlers so arch stays crisp!)
    # Lower flanking & mid-overhang canopy lobes
    keyaki_lobe(c, 17, 32, 13, 8, seed=61, lower_skirt=True)
    keyaki_lobe(c, 79, 34, 13, 8, seed=67, tone_shift=-1, sun_crown=False, lower_skirt=True)
    keyaki_lobe(c, 34, 29, 14, 7, seed=71, lower_skirt=True)
    keyaki_lobe(c, 63, 30, 14, 7, seed=73, tone_shift=-1, sun_crown=False, lower_skirt=True)
    # Mid-upper broad shoulder lobes
    keyaki_lobe(c, 19, 20, 14, 9, seed=79, lower_skirt=False)
    keyaki_lobe(c, 75, 23, 14, 9, seed=83, lower_skirt=False)
    keyaki_lobe(c, 48, 21, 16, 8, seed=89, lower_skirt=False)
    # Sunlit upper-left & majestic apex crown domes (asymmetric 3/4 woodland silhouette)
    keyaki_lobe(c, 33, 14, 15, 9, seed=97, lower_skirt=False)
    keyaki_lobe(c, 55, 15, 15, 9, seed=103, lower_skirt=False)
    keyaki_lobe(c, 43, 10, 14, 7, seed=109, lower_skirt=False)

    # Sunlit upper-left crown leaf-tuft highlights (open to sky, zero dark top-left outline!)
    sun_tufts = [
        (36, 4, 7, 3),
        (44, 5, 6, 3),
        (24, 8, 7, 3),
        (31, 10, 6, 3),
        (11, 14, 6, 3),
        (18, 15, 6, 3),
        (51, 9, 6, 3),
    ]
    for tx, ty, tw, th in sun_tufts:
        pad(c, tx, ty, tw, th, "oak_foliage", 5, notch=3)

    # 6. Carved Mossy Stone Stag Statue (nestled inside the dark root arch at x=36..60, y=45..78)
    draw_carved_stag_statue(c, ox=36, oy=69)

    # 7. Foreground Y-Staggered 3/4 Carved Stone Candle Altar (x=25..71, y=72..91)
    draw_candle_altar(c, ax=30, ay=77)

    polish_canvas(c, pinhole_max_y=84)

    # 8. Grounded 2px Contact Foot Shadows under root buttresses & shrine hearth
    c.foot_shadow(9, 84, 15, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(18, 88, 10, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(25, 92, 46, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(69, 88, 11, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(74, 84, 13, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "bd-eco-elder-stag-shrine.png"
    canvas = build_elder_stag_shrine(ramps)
    canvas.save(out_path)
    print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
