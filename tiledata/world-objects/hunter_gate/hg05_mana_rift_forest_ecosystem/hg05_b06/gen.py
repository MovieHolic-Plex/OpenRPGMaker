#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for hunter_gate micro-batch hg05_b06 (2 sprites).

Targets:
  - hg-w05-tree-sapling-duo (32x32): Pair of young 3/4 teal-leaf saplings beside a blue mana shard pebble.
  - hg-w05-tree-lean-pine   (48x48): Wind-swept 3/4 leaning dungeon pine with asymmetric teal needle pads
                                     and exposed root grip on grey slate.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = REPO_ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b06/pieces"


def sculpt_limb(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "wood",
    t_hi: int = 5,
    t_lit: int = 4,
    t_mid: int = 3,
    t_shd: int = 1,
    t_deep: int = 0,
) -> None:
    """Sculpt a chunky (>=2-6px) 3/4 tree trunk, branch, or root with top-left light & bark ridges."""
    samples: list[tuple[float, float, float, float, float]] = []
    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        dist = max(1.0, math.hypot(x1 - x0, y1 - y0))
        tx, ty = (x1 - x0) / dist, (y1 - y0) / dist
        steps = int(math.ceil(dist * 2.5))
        for s in range(steps + 1):
            u = s / float(steps)
            samples.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u, tx, ty))

    best: dict[tuple[int, int], tuple[float, float]] = {}
    for cx, cy, rad, tx, ty in samples:
        nx, ny = -ty, tx
        if nx * 0.72 + ny * 0.69 < 0:
            nx, ny = -nx, -ny
        ir = int(math.ceil(rad + 1.0))
        for py in range(int(cy) - ir, int(cy) + ir + 1):
            for px in range(int(cx) - ir, int(cx) + ir + 1):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx, dy = (px + 0.5) - cx, (py + 0.5) - cy
                if dx * dx + dy * dy <= rad * rad:
                    across = (dx * nx + dy * ny) / max(0.75, rad)
                    along = cx * 0.25 + cy * 0.35
                    prev = best.get((px, py))
                    if prev is None or across < prev[0]:
                        best[(px, py)] = (across, along)

    for (px, py), (across, along) in best.items():
        band = int(math.floor(along / 2.3)) % 3
        if across < -0.44:
            tone = t_hi if band == 0 else t_lit
        elif across < 0.08:
            tone = t_lit if band == 1 else t_mid
        elif across < 0.54:
            tone = t_mid if band == 0 else t_shd
        else:
            tone = t_deep if band == 2 else t_shd
        mc.P(px, py, mat, tone)


def sculpt_canopy_lobe(
    mc: MaterialCanvas,
    puffs: Sequence[tuple[float, float, float, float]],
    *,
    mat: str = "teal",
    mix_mat: str | None = "foliage",
    tone_shift: int = 0,
    pine_skirt: bool = False,
    cast_crease: bool = True,
) -> None:
    """Sculpt a multi-tufted 3D foliage lobe or wind-swept pine needle pad (Derek Yu v3.1 + OPRN v5)."""
    min_x = min(cx - rx for cx, cy, rx, ry in puffs)
    max_x = max(cx + rx for cx, cy, rx, ry in puffs)
    min_y = min(cy - ry for cx, cy, rx, ry in puffs)
    max_y = max(cy + ry for cx, cy, rx, ry in puffs)
    gcx, gcy = 0.5 * (min_x + max_x), 0.5 * (min_y + max_y)
    grx, gry = max(2.0, 0.5 * (max_x - min_x)), max(2.0, 0.5 * (max_y - min_y))

    mask: dict[tuple[int, int], tuple[float, float, float, int]] = {}
    for idx, (cx, cy, rx, ry) in enumerate(puffs):
        for py in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
            for px in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                sdx = (px + 0.5 - cx) / max(0.8, rx)
                sdy = (py + 0.5 - cy) / max(0.8, ry)
                d2 = sdx * sdx + sdy * sdy
                if d2 <= 1.0:
                    lz = math.sqrt(max(0.0, 1.0 - d2))
                    local_lit = -0.45 * sdx - 0.58 * sdy + 0.42 * lz
                    prev = mask.get((px, py))
                    if prev is None or local_lit > prev[2]:
                        mask[(px, py)] = (sdx, sdy, local_lit, idx)

    if pine_skirt:
        # Chunky >=2px drooping pine-needle tufts along bottom edge (never 1px lone teeth)
        cand: dict[int, int] = {}
        for (px, py) in mask:
            if (px, py + 1) not in mask and py + 1 < mc.h:
                gx = (px + 0.5 - gcx) / grx
                if -0.78 <= gx <= 0.88 and ((px + int(gcy)) // 3) % 2 == 0:
                    cand[px] = max(cand.get(px, -1), py + 1)
        for px, sy in cand.items():
            if (px - 1 in cand and cand[px - 1] == sy) or (px + 1 in cand and cand[px + 1] == sy):
                mask[(px, sy)] = (0.35, 0.92, -0.58, 0)

    if cast_crease:
        for (px, py) in mask:
            for ox, oy in ((0, 1), (1, 1)):
                nx, ny = px + ox, py + oy
                if (nx, ny) not in mask:
                    existing = mc.get(nx, ny)
                    if existing and existing[0] in ("teal", "foliage", "green", "moss"):
                        mc.P(nx, ny, existing[0], max(0, min(existing[1], 1)))

    for (px, py), (sdx, sdy, local_lit, idx) in mask.items():
        gx = (px + 0.5 - gcx) / grx
        gy = (py + 0.5 - gcy) / gry
        gz = math.sqrt(max(0.0, 1.0 - min(1.0, 0.7 * gx * gx + 0.8 * gy * gy)))
        glob_lit = -0.58 * gx - 0.78 * gy + 0.34 * gz
        score = 0.62 * glob_lit + 0.38 * local_lit

        use_mat = mix_mat if (mix_mat and idx % 2 == 1 and score < 0.42) else mat
        n_len = mc.ramp_len(use_mat)
        hi = min(n_len - 1, (n_len - 1) + tone_shift)
        lit, mid, shd, deep = max(2, hi - 1), max(2, hi - 2), max(1, hi - 3), max(0, hi - 4)

        if score > 0.78:
            t = hi
        elif score > 0.32:
            t = lit
        elif score > -0.14:
            t = mid
        elif score > -0.50:
            t = shd
        else:
            t = deep

        up_out = (px, py - 1) not in mask
        dn_out = (px, py + 1) not in mask
        lf_out = (px - 1, py) not in mask
        rt_out = (px + 1, py) not in mask

        if dn_out and gy > 0.08:
            t = deep if (gx > -0.10 or gy > 0.48) else min(t, shd)
        elif rt_out and gx > 0.25 and gy > -0.22:
            t = min(t, shd if gy < 0.25 else deep)
        elif (up_out or lf_out) and (gx + gy < 0.22):
            t = max(t, mid if (gx + gy > -0.28) else lit)
            if t == hi and (up_out and lf_out):
                t = lit

        mc.P(px, py, use_mat, max(0, min(n_len - 1, t)))


def sculpt_slate_block(
    mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, front_h: int, *, mat: str = "stone", seed: int = 1
) -> None:
    """Sculpt an angular 3/4 grey slate rock outcrop with 35-45% top plane & stepped front cliff."""
    for ly in range(top_h):
        inset_l = 2 if ly == 0 else (1 if ly == 1 else 0)
        inset_r = 2 if ly == 0 else (1 if ly in (1, top_h - 1) else 0)
        for lx in range(inset_l, w - inset_r):
            px, py = x + lx, y + ly
            _, t = tex_cluster(px, py, mat, 4, s=seed, scale=3, amt=0.34)
            if ly == top_h - 1 and lx < w - inset_r - 2:
                t = 5 if lx > inset_l + 2 else 6
            elif ly == 0 and lx > w // 2:
                t = 3
            mc.P(px, py, mat, max(2, min(6, t)))

    for fy in range(front_h):
        py = y + top_h + fy
        inset_l = 1 if fy == front_h - 1 else 0
        inset_r = 1 if fy >= front_h - 2 else 0
        for lx in range(inset_l, w - inset_r):
            px = x + lx
            nx = lx / float(max(1, w - 1))
            base_t = 3 if nx < 0.34 else (2 if nx < 0.70 else 1)
            _, t = tex_cluster(px, py, mat, base_t, s=seed + 19, scale=3, amt=0.28)
            if fy == 0:
                t = 1 if nx < 0.65 else 0
            elif fy == front_h - 1:
                t = 0 if nx > 0.30 else 1
            if lx in (w // 2 - 1, w // 2) and fy >= 1:
                t = 0 if lx == w // 2 else 1
            mc.P(px, py, mat, max(0, min(5, t)))


def sculpt_mana_shard_pebble(mc: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a chunky 6x6 3/4 faceted blue mana crystal pebble with open sunlit top-left crown."""
    rows: list[tuple[int, Sequence[tuple[str, int]]]] = [
        (1, [("glass", 5), ("glass", 6), ("glass", 5)]),
        (0, [("glass", 5), ("glass", 6), ("glass", 6), ("blue", 4), ("blue", 3)]),
        (0, [("glass", 4), ("glass", 5), ("blue", 4), ("blue", 3), ("blue", 2), ("blue", 1)]),
        (0, [("blue", 4), ("blue", 4), ("blue", 3), ("blue", 2), ("blue", 1), ("blue", 1)]),
        (0, [("blue", 3), ("blue", 3), ("blue", 2), ("blue", 2), ("blue", 1), ("blue", 0)]),
        (1, [("blue", 1), ("blue", 1), ("blue", 0), ("blue", 0)]),
    ]
    for dy, (dx0, pixels) in enumerate(rows):
        for i, (m, t) in enumerate(pixels):
            mc.P(x + dx0 + i, y + dy, m, t)


def build_sapling_duo(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-sapling-duo (32x32): Pair of young 3/4 teal-leaf saplings + blue mana shard pebble."""
    mc = MaterialCanvas(32, 32, ramps)

    sculpt_slate_block(mc, 8, 24, 18, top_h=3, front_h=2, mat="stone", seed=7)
    for py in range(23, 27):
        for px in range(10, 25):
            if (px - 17) ** 2 / 56.0 + (py - 24.8) ** 2 / 4.2 <= 1.0:
                _, mt = tex_cluster(px, py, "moss", 3 if py <= 24 else 2, s=13, scale=3, amt=0.35)
                mc.P(px, py, "moss", 4 if (py == 23 and px < 19) else max(1, min(4, mt)))

    # Taller left-center sapling + root flare + mana sap vein
    sculpt_limb(mc, [(9.5, 27.0, 1.4), (12.0, 25.0, 1.9), (12.2, 19.0, 1.7), (11.2, 12.0, 1.5)], mat="wood")
    sculpt_limb(mc, [(14.8, 26.8, 1.3), (12.4, 24.8, 1.6)], mat="wood")
    sculpt_limb(mc, [(12.0, 18.5, 1.3), (15.5, 14.5, 1.2)], mat="wood")
    for vx, vy, vt in ((11, 20, 4), (11, 21, 5), (12, 21, 3), (12, 22, 4)):
        mc.P(vx, vy, "teal", vt)

    # Shorter right sapling + root flare
    sculpt_limb(mc, [(20.2, 26.5, 1.5), (21.5, 22.5, 1.4), (22.8, 17.5, 1.2)], mat="wood")
    sculpt_limb(mc, [(23.5, 26.8, 1.2), (21.2, 25.2, 1.3)], mat="wood")

    # Small faceted 3/4 blue mana shard pebble beside saplings
    sculpt_mana_shard_pebble(mc, 4, 22)

    # 7 overlapping multi-lobed 3D canopy clusters across the sapling duo
    sculpt_canopy_lobe(mc, [(15.5, 12.5, 4.2, 3.4), (17.5, 13.5, 3.0, 2.6)], mat="foliage", mix_mat="teal", tone_shift=-1)
    sculpt_canopy_lobe(mc, [(6.8, 13.0, 4.0, 3.1), (9.4, 14.0, 3.5, 2.7)], mat="teal", mix_mat="foliage")
    sculpt_canopy_lobe(mc, [(12.2, 11.2, 4.5, 3.4), (14.8, 11.8, 3.2, 2.8), (9.8, 11.5, 3.2, 2.7)], mat="teal", mix_mat="foliage")
    sculpt_canopy_lobe(mc, [(9.8, 6.6, 4.4, 3.3), (12.8, 7.2, 3.6, 2.8), (7.6, 8.0, 3.0, 2.5)], mat="teal", mix_mat="foliage")

    sculpt_canopy_lobe(mc, [(25.8, 17.2, 3.4, 2.8), (27.2, 18.0, 2.5, 2.2)], mat="foliage", mix_mat="teal", tone_shift=-1)
    sculpt_canopy_lobe(mc, [(19.8, 16.8, 3.5, 2.8), (22.0, 17.6, 3.2, 2.6)], mat="teal", mix_mat="foliage")
    sculpt_canopy_lobe(mc, [(22.2, 13.4, 3.8, 2.9), (24.8, 14.2, 3.0, 2.5)], mat="teal", mix_mat="foliage")

    mc.foot_shadow(4, 28, 22, h=2, mat="ink", t=0)
    mc.foot_shadow(8, 29, 17, h=1, mat="ink", t=0)
    return mc


def build_lean_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-lean-pine (48x48): Wind-swept 3/4 leaning dungeon pine on grey slate."""
    mc = MaterialCanvas(48, 48, ramps)

    # Grey 3/4 slate ledges (clear 40%+ 3/4 top planes) + rift crystal glint
    sculpt_slate_block(mc, 6, 35, 24, top_h=5, front_h=5, mat="stone", seed=21)
    sculpt_slate_block(mc, 25, 38, 13, top_h=3, front_h=4, mat="ibushi", seed=37)
    for dx, dy, m, t in (
        (24, 39, "glass", 6), (25, 39, "glass", 5), (24, 40, "blue", 4),
        (25, 40, "glass", 5), (26, 40, "blue", 3), (25, 41, "blue", 3), (26, 41, "blue", 2),
    ):
        mc.P(dx, dy, m, t)

    # Exposed roots clawing across slate top plane and front cliff lip
    sculpt_limb(mc, [(16.5, 34.5, 2.1), (12.5, 36.5, 1.8), (10.5, 39.5, 1.5), (10.5, 43.0, 1.3)], mat="wood")
    sculpt_limb(mc, [(18.5, 35.0, 2.2), (18.8, 39.0, 1.8), (19.5, 43.5, 1.4)], mat="wood")
    sculpt_limb(mc, [(20.5, 34.8, 2.0), (25.0, 37.0, 1.7), (29.5, 39.5, 1.4), (30.5, 42.5, 1.2)], mat="wood")

    # Wind-swept leaning trunk & gnarled primary boughs
    sculpt_limb(
        mc,
        [(18.5, 35.5, 3.0), (16.2, 29.0, 2.7), (16.8, 22.5, 2.4), (20.8, 16.5, 2.1), (26.5, 11.5, 1.7)],
        mat="wood",
    )
    for vx, vy, vt in ((16, 26, 5), (17, 26, 4), (16, 27, 5), (17, 27, 3), (17, 28, 4)):
        mc.P(vx, vy, "teal", vt)

    sculpt_limb(mc, [(16.5, 24.0, 1.7), (10.5, 21.8, 1.4)], mat="wood")
    sculpt_limb(mc, [(17.8, 27.2, 1.9), (24.5, 25.6, 1.6), (35.5, 27.2, 1.4)], mat="wood")
    sculpt_limb(mc, [(20.5, 18.8, 1.8), (28.0, 18.0, 1.5), (35.0, 19.4, 1.3)], mat="wood")
    sculpt_limb(mc, [(20.5, 16.0, 1.6), (15.5, 13.5, 1.4)], mat="wood")

    # 7 overlapping asymmetric wind-swept 3/4 teal needle pads
    sculpt_canopy_lobe(mc, [(22.5, 13.8, 5.5, 3.0), (26.5, 14.5, 4.5, 2.6)], mat="foliage", mix_mat="teal", tone_shift=-1, pine_skirt=True)
    sculpt_canopy_lobe(mc, [(7.8, 21.0, 4.4, 2.8), (11.5, 21.6, 4.6, 2.9), (14.2, 22.2, 3.0, 2.2)], mat="teal", mix_mat="foliage", pine_skirt=True)
    sculpt_canopy_lobe(mc, [(31.5, 26.5, 5.2, 3.0), (37.0, 27.0, 5.6, 3.2), (41.8, 27.8, 3.8, 2.5)], mat="teal", mix_mat="foliage", pine_skirt=True)
    sculpt_canopy_lobe(mc, [(29.5, 18.2, 5.4, 3.1), (35.2, 18.8, 5.8, 3.3), (40.2, 19.6, 3.8, 2.5)], mat="teal", mix_mat="foliage", pine_skirt=True)
    sculpt_canopy_lobe(mc, [(11.5, 13.5, 4.8, 3.0), (16.2, 14.0, 5.0, 3.1), (19.8, 14.6, 3.6, 2.5)], mat="teal", mix_mat="foliage", pine_skirt=True)
    sculpt_canopy_lobe(mc, [(26.0, 10.8, 5.2, 3.1), (31.5, 11.4, 5.4, 3.2), (36.0, 12.2, 3.6, 2.4)], mat="teal", mix_mat="foliage", pine_skirt=True)
    sculpt_canopy_lobe(mc, [(17.0, 6.8, 5.0, 3.1), (22.2, 6.5, 5.6, 3.3), (27.2, 7.4, 4.4, 2.7)], mat="teal", mix_mat="foliage", pine_skirt=True)

    mc.foot_shadow(6, 44, 32, h=2, mat="ink", t=0)
    mc.foot_shadow(8, 45, 29, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in (
        ("hg-w05-tree-sapling-duo", build_sapling_duo),
        ("hg-w05-tree-lean-pine", build_lean_pine),
    ):
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
