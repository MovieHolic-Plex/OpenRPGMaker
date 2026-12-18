#!/usr/bin/env python3
"""WL06 Micro-Batch 05 generator (4 wasteland_ruins mutant forest trees, OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
from pathlib import Path
import sys

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b05/pieces"


def draw_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Sculpt a chunky 2-5px 3/4 cylindrical trunk/branch (tones = lit, mid, shd, rim)."""
    lit_t, mid_t, shd_t, rim_t = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        tx, ty = x1 - x0, y1 - y0
        tlen = max(0.01, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        if nx + ny < 0:
            nx, ny = -nx, -ny
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(rad)) + 1
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    if math.hypot(dx, dy) <= rad:
                        px, py = int(round(cx + dx)), int(round(cy + dy))
                        proj = (dx * nx + dy * ny) / max(0.6, rad)
                        t = rim_t if proj > 0.62 else shd_t if proj > 0.18 else lit_t if proj < -0.32 else mid_t
                        c.P(px, py, mat, t)


def sculpt_canopy_lobe(
    c: MaterialCanvas,
    balls: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int, int],
    *,
    accent: tuple[str, int] | None = None,
    shade_mat: tuple[str, int] | None = None,
    seed: int = 1,
) -> None:
    """Multi-ball 3D clay foliage cluster with open sunlit top-left rim & crisp bottom-right crevice sel-out."""
    t_crev, t_shd, t_mid, t_lit, t_spec = tones
    mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    cx_m = sum(b[0] for b in balls) / len(balls)
    cy_m = sum(b[1] for b in balls) / len(balls)
    rx_s = max(3.0, max(b[0] + b[2] for b in balls) - min(b[0] - b[2] for b in balls)) * 0.5
    ry_s = max(3.0, max(b[1] + b[2] for b in balls) - min(b[1] - b[2] for b in balls)) * 0.5

    for bx, by, br in balls:
        for y in range(int(by - br - 1), int(by + br + 2)):
            for x in range(int(bx - br - 1), int(bx + br + 2)):
                dx, dy = (x + 0.5 - bx) / max(0.5, br), (y + 0.5 - by) / max(0.5, br)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0 and (prev := mask.get((x, y))) is None or (d2 <= 1.0 and d2 < prev[2]):
                    mask[(x, y)] = (dx, dy, d2)

    for (x, y), (ldx, ldy, d2) in mask.items():
        if not (0 <= x < c.w and 0 <= y < c.h):
            continue
        gx, gy = (x - cx_m) / rx_s, (y - cy_m) / ry_s
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, d2 * 0.85)))
        blk = ((h32(x // 2, y // 2, seed) % 9) - 4) * 0.055
        lit = (-0.58 * gx - 0.72 * gy) * 0.62 + (-0.45 * ldx - 0.55 * ldy) * 0.28 + nz * 0.28 + blk
        up_out, lf_out = (x, y - 1) not in mask, (x - 1, y) not in mask
        dn_out, rt_out = (x, y + 1) not in mask, (x + 1, y) not in mask

        if (dn_out and gy > 0.05) or (rt_out and gx > 0.22 and gy > -0.15):
            if shade_mat is not None:
                c.P(x, y, shade_mat[0], shade_mat[1])
            else:
                c.P(x, y, mat, t_crev)
        elif dn_out or (rt_out and gy > -0.35):
            c.P(x, y, mat, t_shd)
        elif up_out or lf_out:
            c.P(x, y, mat, t_lit if lit > 0.18 else t_mid)
        elif lit > 0.54:
            if accent is not None and ((x // 3 + y // 2 + seed) % 3 == 0):
                c.P(x, y, accent[0], accent[1])
            else:
                c.P(x, y, mat, t_spec)
        elif lit > 0.20:
            c.P(x, y, mat, t_lit)
        elif lit > -0.16:
            c.P(x, y, mat, t_mid)
        elif lit > -0.46:
            c.P(x, y, mat, t_shd)
        else:
            c.P(x, y, mat, t_crev)


def draw_slab_34(
    c: MaterialCanvas,
    pts_top: list[tuple[float, float]],
    front_h: int,
    mat: str,
    tones: tuple[int, int, int, int],
    seed: int = 1,
) -> None:
    """Irregular 3/4 cracked stone/asphalt chunk with 35-45% top plane + bevel + shaded front wall."""
    top_t, bevel_t, front_t, dark_t = tones
    top_set: set[tuple[int, int]] = set()
    c.poly(pts_top, lambda x, y: (top_set.add((x, y)) or tex_cluster(x, y, mat, top_t, s=seed, scale=2, amt=0.32)))
    for (x, y) in sorted(top_set):
        if (x, y + 1) not in top_set:
            c.P(x, y, mat, bevel_t)
            for dy in range(1, front_h + 1):
                t = dark_t if dy == front_h else (max(0, front_t - 1) if dy == 1 else front_t)
                c.P(x, y + dy, mat, t)
        elif (x, y - 1) not in top_set:
            c.P(x, y, mat, max(1, top_t - 1))


def build_ash_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-ash-birch (32x64): Slender twin 3/4 pale-ash trunks with dark soot bands and sparse olive-mint tufts."""
    c = MaterialCanvas(32, 64, ramps)
    draw_slab_34(c, [(6, 56), (13, 54), (25, 55), (26, 58), (19, 59), (8, 59)], 2, "soil", (3, 4, 1, 0), 11)
    draw_slab_34(c, [(19, 56), (26, 55), (28, 57), (23, 59)], 2, "pavement", (4, 5, 2, 1), 17)

    sculpt_canopy_lobe(c, [(16, 18, 4.6), (19, 17, 4.0), (13, 19, 3.8)], "midori", (1, 2, 3, 4, 5), seed=21)

    # Twin slender pale-ash trunks + flared roots + chunky 2px forks
    draw_limb(c, [(11, 58, 2.0), (13, 55, 2.2), (14, 46, 2.1), (13, 34, 1.9), (12, 22, 1.7), (12, 11, 1.4)], "cream", (6, 4, 2, 1))
    draw_limb(c, [(21, 58, 1.8), (18, 55, 2.0), (19, 45, 1.9), (21, 34, 1.7), (22, 23, 1.5)], "cream", (5, 4, 2, 1))
    draw_limb(c, [(13, 33, 1.5), (9, 29, 1.3), (7, 27, 1.1)], "cream", (5, 4, 2, 1))
    draw_limb(c, [(12, 23, 1.4), (8, 19, 1.2)], "cream", (6, 4, 2, 1))
    draw_limb(c, [(21, 33, 1.4), (25, 29, 1.2)], "cream", (5, 3, 2, 1))

    # Dark charred basal collar & horizontal soot lenticel bands (2-3px contiguous marks)
    for y_band in (57, 58, 55, 51, 45, 40, 35, 29, 24, 18):
        for x in range(8, 25):
            g = c.get(x, y_band)
            if g and g[0] == "cream":
                if y_band >= 55:
                    c.P(x, y_band, "darkwood", 1 if g[1] <= 2 else 2)
                elif (y_band + (x // 3)) % 2 == 0:
                    c.P(x, y_band, "kuro", 2 if g[1] >= 4 else 1)
                    if y_band in (45, 35, 24) and (g2 := c.get(x, y_band + 1)) and g2[0] == "cream":
                        c.P(x, y_band + 1, "kuro", 2)

    tufts = [
        ([(11, 9, 4.8), (15, 8, 4.2), (8, 11, 3.8), (14, 11, 4.0)], (1, 2, 4, 6, 7), 31),
        ([(7, 19, 4.2), (10, 18, 3.8), (5, 21, 3.3)], (1, 2, 4, 5, 6), 37),
        ([(22, 16, 4.5), (25, 18, 3.9), (19, 18, 3.8)], (1, 2, 4, 5, 7), 43),
        ([(14, 25, 4.2), (11, 26, 3.6), (16, 26, 3.5)], (1, 2, 3, 5, 6), 53),
        ([(24, 28, 4.3), (27, 30, 3.4), (21, 30, 3.5)], (1, 2, 3, 5, 6), 61),
        ([(7, 31, 3.6), (10, 32, 3.2)], (1, 2, 3, 5, 6), 71),
    ]
    for balls, tones, sd in tufts:
        sculpt_canopy_lobe(c, balls, "midori", tones, accent=("moss", 5), seed=sd)

    for y_sh in (14, 15, 28, 29, 32):
        for x in range(9, 25):
            if (g := c.get(x, y_sh)) and g[0] == "cream":
                c.P(x, y_sh, "cream", max(1, g[1] - 2))

    c.foot_shadow(7, 60, 20, h=2, mat="ink", t=0)
    return c


def draw_spiky_rosette(c: MaterialCanvas, cx: int, cy: int, r: float, seed: int) -> None:
    """Sculpt a 3/4 wasteland Joshua-tree spiky olive-green crown rosette (4-connected chunky 2px blades)."""
    sculpt_canopy_lobe(
        c,
        [(cx, cy, r), (cx - 1.5, cy - 0.8, r * 0.82), (cx + 1.5, cy + 0.8, r * 0.82)],
        "midori",
        (1, 2, 3, 5, 6),
        accent=("lawn", 5),
        seed=seed,
    )
    blades = [
        (-4, -3, "midori", 6, 4),
        (-2, -5, "midori", 7, 5),
        (2, -5, "lawn", 5, 3),
        (5, -2, "lawn", 4, 2),
        (-5, 1, "lawn", 5, 3),
        (5, 2, "midori", 3, 1),
        (-3, 4, "midori", 4, 2),
        (0, 5, "midori", 3, 1),
        (4, 4, "midori", 2, 1),
    ]
    for dx, dy, bmat, hi_t, lo_t in blades:
        c.line(cx, cy, cx + dx, cy + dy, bmat, hi_t)
        ox, oy = (0, 1) if abs(dx) >= abs(dy) else (1, 0)
        c.line(cx + ox, cy + oy, cx + dx + ox, cy + dy + oy, bmat, lo_t)
    c.R(cx - 1, cy - 2, 2, 2, "midori", 6)
    c.P(cx + 1, cy, "midori", 2)


def build_twisted_joshua(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-twisted-joshua (32x48): Chunky 3/4 multi-armed Joshua tree with spiky rosettes & fibrous trunk."""
    c = MaterialCanvas(32, 48, ramps)
    draw_slab_34(c, [(7, 41), (15, 39), (24, 40), (25, 43), (10, 43)], 2, "soil", (3, 4, 1, 0), 101)
    draw_slab_34(c, [(19, 41), (25, 40), (27, 42), (22, 43)], 2, "stone", (4, 5, 2, 1), 103)

    draw_limb(c, [(15, 43, 3.2), (16, 36, 2.8), (15, 27, 2.5), (13, 18, 2.1), (12, 11, 1.8)], "wood", (5, 3, 2, 1))
    draw_limb(c, [(15, 30, 2.2), (9, 31, 2.0), (6, 26, 1.9), (6, 21, 1.8)], "wood", (5, 3, 2, 1))
    draw_limb(c, [(16, 25, 2.2), (21, 21, 2.0), (23, 15, 1.8)], "wood", (5, 3, 2, 1))
    draw_limb(c, [(16, 31, 2.1), (22, 31, 1.9), (25, 26, 1.8)], "wood", (4, 3, 1, 0))

    # Shaggy fibrous dead-thatch skirt bands along trunk & elbows
    for y in range(19, 40, 3):
        for x in range(5, 27):
            if (g := c.get(x, y)) and g[0] == "wood":
                tf = 3 if g[1] >= 4 else (2 if g[1] == 3 else 1)
                c.P(x, y, "yellow", tf)
                if (g2 := c.get(x, y + 1)) and g2[0] == "wood" and (x + y) % 3 != 0:
                    c.P(x, y + 1, "yellow", max(1, tf - 1))

    for rx, ry, rr, sd in ((23, 13, 3.9, 111), (12, 9, 4.2, 123), (6, 19, 3.7, 131), (25, 24, 3.6, 149), (16, 18, 3.8, 163)):
        draw_spiky_rosette(c, rx, ry, rr, sd)

    c.foot_shadow(7, 44, 20, h=2, mat="ink", t=0)
    return c


def build_scrub_olive(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-scrub-olive (48x48): Gnarled 3/4 silvery-olive leaf clusters over knotted bark & cracked asphalt."""
    c = MaterialCanvas(48, 48, ramps)
    # Continuous dark soil bed beneath cracked 3/4 asphalt slabs (prevents any base pinholes!)
    c.R(12, 38, 24, 6, "soil", 1)
    c.R(15, 38, 18, 4, "soil", 2)
    draw_slab_34(c, [(5, 39), (13, 36), (21, 37), (19, 41), (7, 42)], 3, "asphalt", (4, 5, 2, 0), 201)
    draw_slab_34(c, [(26, 37), (36, 36), (43, 39), (40, 42), (28, 41)], 3, "pavement", (3, 4, 1, 0), 211)
    c.R(34, 38, 4, 2, "yellow", 3)
    c.HL(34, 38, 4, "yellow", 4)

    sculpt_canopy_lobe(c, [(15, 17, 6.5), (21, 15, 6.0), (29, 16, 6.5), (34, 19, 5.5)], "midori", (1, 2, 3, 4, 5), seed=221)

    # Gnarled grey-brown olive trunk + thick roots heaving the cracked asphalt chunks
    draw_limb(c, [(11, 42, 1.8), (17, 39, 2.3), (22, 37, 3.2)], "cedar", (5, 3, 1, 0))
    draw_limb(c, [(36, 42, 1.8), (30, 39, 2.3), (25, 37, 3.0)], "cedar", (4, 2, 1, 0))
    draw_limb(c, [(23, 42, 4.2), (22, 34, 3.9), (24, 28, 3.5), (23, 22, 2.8)], "cedar", (5, 3, 1, 0))
    draw_limb(c, [(22, 29, 2.6), (15, 25, 2.2), (10, 22, 1.8)], "cedar", (5, 3, 1, 0))
    draw_limb(c, [(25, 28, 2.5), (32, 24, 2.2), (37, 21, 1.8)], "cedar", (4, 3, 1, 0))
    c.R(22, 33, 2, 3, "darkwood", 1)
    c.R(25, 36, 2, 3, "darkwood", 1)
    c.VL(21, 32, 5, "cedar", 5)

    lobes = [
        ([(23, 10, 6.2), (18, 11, 5.2), (28, 11, 5.2)], (1, 2, 3, 4, 5), 233),
        ([(10, 18, 5.8), (7, 21, 4.8), (14, 20, 5.2)], (0, 1, 3, 4, 5), 241),
        ([(36, 17, 5.8), (40, 20, 4.8), (33, 20, 5.0)], (0, 1, 2, 4, 5), 251),
        ([(18, 18, 5.6), (23, 17, 5.4), (15, 15, 4.8)], (0, 2, 3, 4, 5), 263),
        ([(12, 24, 4.8), (8, 25, 4.0), (16, 25, 4.4)], (0, 1, 2, 4, 5), 271),
        ([(31, 23, 5.2), (36, 25, 4.3), (27, 24, 4.5)], (0, 1, 2, 3, 5), 281),
    ]
    for balls, tones, sd in lobes:
        sculpt_canopy_lobe(c, balls, "moss", tones, accent=("midori", 7), shade_mat=("midori", 1), seed=sd)

    for x in range(13, 35):
        for y in (26, 27):
            if (g := c.get(x, y)) and g[0] == "cedar":
                c.P(x, y, "cedar", max(0, g[1] - 2))

    c.foot_shadow(6, 44, 36, h=2, mat="ink", t=0)
    return c


def build_sapling_tire(ramps: PaletteRamps) -> MaterialCanvas:
    """wl-w06-tree-sapling-tire (32x32): Young 3/4 green sapling growing out of horizontal 3/4 rubber tire ring."""
    c = MaterialCanvas(32, 32, ramps)
    cx, cy, rx, ry, wall_h, irx, iry = 16.0, 22.0, 11.2, 4.4, 4, 6.2, 2.3

    for y in range(int(cy - ry), int(cy + ry + wall_h + 1)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x + 0.5 - cx) / rx
            if abs(nx) <= 1.0:
                y_rim = cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y_rim - 0.5 <= y <= y_rim + wall_h:
                    lug = ((x // 2) + (y - int(y_rim)) // 2) % 2 == 0
                    bt = 3 if nx < -0.35 else (2 if nx < 0.25 else 1)
                    t = (0 if nx > -0.2 else 1) if y >= y_rim + wall_h - 0.9 else max(1, bt - (0 if lug else 1))
                    c.P(x, y, "kuro", t)

    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx, dy = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            do2, di2 = dx * dx + dy * dy, ((x + 0.5 - cx) / irx) ** 2 + ((y + 0.5 - cy) / iry) ** 2
            if do2 <= 1.0 and di2 > 1.0:
                lit = -0.55 * dx - 0.65 * dy
                t = (5 if dx < 0.25 else 4) if (do2 > 0.80 and dy > 0.2) else (2 if dy < 0 else 4) if di2 < 1.38 else (5 if lit > 0.22 else 4 if lit > -0.18 else 3)
                c.P(x, y, "kuro", t)
            elif di2 <= 1.0:
                clod = (h32(x // 2, y // 2, 307) % 3) - 1
                st = 1 if (dx > 0.15 and dy > -0.2) else (3 if (dx < -0.1 and dy < 0.2) else 2) + (1 if clod > 0 and dx < 0.2 else 0)
                c.P(x, y, "soil", max(0, min(4, st)))

    # Sturdy young 2-3px sapling stem rising straight out of tire soil center + tiny root-shoot in soil
    draw_limb(c, [(16, 23, 1.7), (16, 17, 1.5), (16, 12, 1.3)], "cedar", (5, 3, 2, 1))
    draw_limb(c, [(16, 15, 1.2), (12, 12, 1.1)], "cedar", (5, 3, 2, 1))
    draw_limb(c, [(16, 14, 1.2), (20, 11, 1.1)], "cedar", (4, 3, 1, 1))
    c.R(12, 21, 3, 2, "green", 4)
    c.P(14, 22, "green", 2)

    sapling_lobes = [
        ([(11, 12, 3.6), (9, 13, 3.0), (13, 13, 3.0)], (1, 1, 2, 4, 5), 311),
        ([(21, 12, 3.6), (23, 13, 2.9), (19, 13, 3.0)], (0, 1, 2, 3, 4), 317),
        ([(16, 6, 4.1), (13, 7, 3.4), (19, 7, 3.3)], (1, 1, 3, 4, 5), 331),
        ([(15, 10, 3.8), (18, 10, 3.3), (13, 10, 3.2)], (0, 1, 2, 4, 5), 347),
    ]
    for balls, tones, sd in sapling_lobes:
        sculpt_canopy_lobe(c, balls, "green", tones, accent=("midori", 6), seed=sd)

    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "wl-w06-tree-ash-birch": build_ash_birch,
        "wl-w06-tree-twisted-joshua": build_twisted_joshua,
        "wl-w06-tree-scrub-olive": build_scrub_olive,
        "wl-w06-tree-sapling-tire": build_sapling_tire,
    }
    for item_id, fn in builders.items():
        canvas = fn(ramps)
        canvas.save(OUT_DIR / f"{item_id}.png")
        print(f"Wrote {item_id}.png ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
