#!/usr/bin/env python3
"""Generator for wild_frontier wf03_b24 forest undergrowth micro-batch (4 sprites).

Craft: OPRN v5 + Derek Yu v3.1 (stepped 2-5px Keyaki leaf/pinna tuft volumes,
45-deg top-left lighting, strict sel-out without dark outlines on sunlit crowns,
zero radial blob() balloons, zero 1px confetti noise, grounded 2px foot_shadow).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b24/pieces"
)


def paint_cane(
    c: MaterialCanvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    *,
    mat: str = "wood",
    lit_t: int = 4,
    shd_t: int = 1,
    thick: int = 2,
) -> None:
    """Paint a chunky 2-3px curved woody cane/stem with lit top-left & shaded underside."""
    steps = max(12, int(math.hypot(p2[0] - p0[0], p2[1] - p0[1]) * 2.2))
    for i in range(steps + 1):
        u = i / steps
        inv = 1.0 - u
        x = int(round(inv * inv * p0[0] + 2 * inv * u * p1[0] + u * u * p2[0]))
        y = int(round(inv * inv * p0[1] + 2 * inv * u * p1[1] + u * u * p2[1]))
        c.P(x, y, mat, lit_t)
        c.P(x + 1, y, mat, max(0, lit_t - 1))
        c.P(x, y + 1, mat, max(0, lit_t - 1))
        c.P(x + 1, y + 1, mat, shd_t)
        if thick >= 3:
            c.P(x + 2, y + 1, mat, shd_t)
            c.P(x + 1, y + 2, mat, max(0, shd_t - 1))


def paint_fern_frond(
    c: MaterialCanvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    *,
    mat: str = "green",
    hi_mat: str | None = None,
    width_px: float = 4.4,
    tone_bias: int = 0,
    under_shadow: bool = True,
    curl_tip: bool = False,
) -> None:
    """Sculpt a broad 3/4 arching fern frond out of stepped 2-4px pinna tufts + 2px midrib."""
    hmat = hi_mat or mat
    n_main = c.ramp_len(mat)
    n_hi = c.ramp_len(hmat)

    def clamp_t(n: int, v: int) -> int:
        return max(0, min(n - 1, v))

    steps = max(14, int(math.hypot(p2[0] - p0[0], p2[1] - p0[1]) * 2.0))
    spine: list[tuple[float, float, float, float]] = []
    for i in range(steps + 1):
        u = i / steps
        inv = 1.0 - u
        x = inv * inv * p0[0] + 2 * inv * u * p1[0] + u * u * p2[0]
        y = inv * inv * p0[1] + 2 * inv * u * p1[1] + u * u * p2[1]
        tx = 2 * inv * (p1[0] - p0[0]) + 2 * u * (p2[0] - p1[0])
        ty = 2 * inv * (p1[1] - p0[1]) + 2 * u * (p2[1] - p1[1])
        mag = max(0.01, math.hypot(tx, ty))
        spine.append((x, y, tx / mag, ty / mag))

    if under_shadow:
        for idx in range(2, len(spine) - 1, 2):
            u = idx / len(spine)
            x, y, tx, ty = spine[idx]
            nx, ny = -ty, tx
            if ny < 0:
                nx, ny = -nx, -ny
            profile = math.sin(math.pi * min(0.96, 0.15 + 0.82 * u))
            hw = max(1.4, width_px * 0.52 * profile)
            sx = int(round(x + nx * hw + 0.6))
            sy = int(round(y + ny * hw + 1.2))
            c.R(sx, sy, 2, 2, mat, clamp_t(n_main, 1 + min(0, tone_bias)))

    pinna_step = max(2, len(spine) // 7)
    for idx in range(1, len(spine), pinna_step):
        u = idx / max(1, len(spine) - 1)
        x, y, tx, ty = spine[idx]
        ax, ay = -ty, tx
        if ax * (-0.7) + ay * (-0.7) < 0:
            ax, ay = -ax, -ay
        profile = math.sin(math.pi * min(0.95, 0.18 + 0.78 * u))
        span = max(1.6, width_px * 0.58 * profile)
        sweep_x, sweep_y = tx * 0.6, ty * 0.5

        lit_t = clamp_t(n_hi, (4 if u < 0.72 else 3) + tone_bias + (1 if 0.22 <= u <= 0.58 else 0))
        for d in (0.45, 0.92):
            px = int(round(x + ax * span * d + sweep_x))
            py = int(round(y + ay * span * d + sweep_y))
            c.R(px - 1, py - 1, 2, 2, hmat if lit_t >= 4 else mat, lit_t)

        shd_t = clamp_t(n_main, (2 if u < 0.75 else 1) + tone_bias)
        for d in (0.45, 0.88):
            px = int(round(x - ax * span * d + sweep_x))
            py = int(round(y - ay * span * d + sweep_y))
            c.R(px - 1, py - 1, 2, 2, mat, shd_t)

    for idx, (x, y, _tx, _ty) in enumerate(spine):
        u = idx / max(1, len(spine) - 1)
        ix, iy = int(round(x)), int(round(y))
        rib_hi = clamp_t(n_hi, (5 if 0.18 <= u <= 0.68 else 4) + tone_bias)
        rib_mid = clamp_t(n_main, 3 + tone_bias)
        c.P(ix, iy, hmat if rib_hi >= 4 else mat, rib_hi)
        c.P(ix + 1, iy, hmat if rib_hi >= 5 else mat, clamp_t(n_main, rib_hi - 1))
        c.P(ix, iy + 1, mat, rib_mid)
        if u < 0.82:
            c.P(ix + 1, iy + 1, mat, clamp_t(n_main, rib_mid - 1))

    if curl_tip:
        tx_end, ty_end = int(round(p2[0])), int(round(p2[1]))
        c.R(tx_end - 1, ty_end - 1, 3, 2, hmat, clamp_t(n_hi, 4 + tone_bias))
        c.R(tx_end, ty_end + 1, 2, 2, mat, clamp_t(n_main, 2 + tone_bias))


def paint_keyaki_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "foliage",
    crown_mat: str | None = None,
    tone_shift: int = 0,
    seed: int = 1,
    cast_crevice: bool = True,
) -> None:
    """Sculpt ONE organic Keyaki-style 3D leaf-tuft lobe out of crisp 2-4px leaf clusters.

    - NO smooth radial circles, NO wide flat plank strips, NO 1px speckle noise.
    - Sunlit top-left leaf fingers stay un-ringed (t=4..6); dark t=0..1 strictly at
      bottom-right under-hangs and inter-lobe crevices.
    """
    cmat = crown_mat or mat
    nm = c.ramp_len(mat)
    nc = c.ramp_len(cmat)

    def tm(v: int) -> int:
        return max(0, min(nm - 1, v + tone_shift))

    def tc(v: int) -> int:
        return max(0, min(nc - 1, v + tone_shift))

    s_dx = (-1, 0, 1, 0)[seed % 4]

    # 1. Deep bottom-right inter-lobe overhang crevice (t=0..1)
    if cast_crevice:
        for ox, oy, bw, bh in (
            (-rx + 3, ry - 1, max(3, rx - 1), 2),
            (0, ry - 1, max(3, rx - 1), 2),
            (rx - 2, 0, 3, max(2, ry - 1)),
        ):
            c.R(cx + ox, cy + oy, bw, bh, mat, max(0, min(1, 0 + max(0, tone_shift))))

    # 2. Core mid-dark volume sculpted from overlapping 3x2 / 4x2 leaf blades
    core_tufts = [
        (-rx + 2, -ry + 2, max(3, rx - 1), 3, 3),
        (0, -ry + 2, max(3, rx - 2), 3, 3),
        (-rx, -1, max(3, rx), 3, 3),
        (-1, -1, max(3, rx), 3, 2),
        (-rx + 1, 1, max(3, rx - 1), 3, 2),
        (0, 1, max(3, rx - 1), 3, 1),
        (-rx + 2, ry - 3, max(3, rx - 2), 2, 2),
        (0, ry - 3, max(3, rx - 2), 2, 1),
    ]
    for ox, oy, bw, bh, base_t in core_tufts:
        c.R(cx + ox, cy + oy, bw, bh, mat, tm(base_t))

    # 3. Serrated peripheral 2x2 & 3x2 leaf-tip tufts (organic notched Keyaki silhouette!)
    leaf_tips = [
        (-rx - 1, -1 + s_dx, 2, 2, mat, tm(4)),
        (-rx, -ry + 2, 3, 2, cmat, tc(5)),
        (-rx // 2 - 1 + s_dx, -ry, 3, 2, cmat, tc(5)),
        (1 + s_dx, -ry + 1, 3, 2, mat, tm(4)),
        (rx - 2, -2, 3, 2, mat, tm(2)),
        (rx - 1, 1, 2, 2, mat, tm(1)),
        (-rx + 1, ry - 2, 3, 2, mat, tm(2)),
        (1, ry - 2, 3, 2, mat, tm(1)),
    ]
    for ox, oy, bw, bh, m_use, t_use in leaf_tips:
        c.R(cx + ox, cy + oy, bw, bh, m_use, t_use)

    # 4. Internal stepped leaf-cluster facets (breaks large mid-planes into 2-4px blades)
    c.R(cx - rx + 2, cy - ry + 1, 3, 2, cmat, tc(5))
    c.R(cx - rx + 2, cy - ry + 1, 2, 2, cmat, tc(6))
    c.R(cx - 2 + s_dx, cy - 2, 3, 2, mat, tm(4))
    c.R(cx - rx + 3, cy, 3, 2, mat, tm(3))
    c.R(cx + 1, cy - 3, 2, 2, mat, tm(3))
    c.R(cx - 2, cy + 1, 3, 2, mat, tm(1))


def paint_berry_cluster(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a chunky 3x3 or 4x3 ruby raspberry drupelet cluster tucked into foliage."""
    w = 4 if large else 3
    c.R(x, y + 1, w, 2, "maple", 1)
    c.R(x, y, w - 1, 2, "red", 3)
    c.R(x, y, 2, 1, "red", 5)
    c.P(x, y + 1, "red", 4)
    if large:
        c.P(x + 2, y, "red", 4)
        c.P(x + 3, y + 1, "red", 2)


def build_fern_faron_giant(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fern-faron-giant (48x32 = 3x2): Lush 3/4 tropical fern cluster."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Deep shaded tropical undergrowth core & earthy root-crown throat
    c.R(14, 17, 20, 9, "green", 0)
    c.R(12, 19, 24, 8, "foliage", 1)
    c.R(18, 22, 12, 5, "wood", 1)
    c.R(19, 23, 8, 3, "wood", 2)

    # 2. Rear staggered upper-canopy fronds (foreshortened in 3/4 perspective, staggered Y!)
    paint_fern_frond(c, (22, 19), (14, 6), (5, 8), mat="green", hi_mat="foliage", width_px=4.6, tone_bias=0, curl_tip=True)
    paint_fern_frond(c, (25, 18), (23, 4), (17, 3), mat="foliage", hi_mat="foliage", width_px=4.4, tone_bias=0, curl_tip=True)
    paint_fern_frond(c, (26, 19), (34, 5), (42, 9), mat="green", hi_mat="green", width_px=4.5, tone_bias=-1, curl_tip=True)

    # 3. Deep inter-tier throat shadow separating rear crown from broad mid-lateral fronds
    c.R(17, 15, 14, 6, "green", 0)
    c.R(19, 16, 10, 5, "teal", 0)

    # 4. Broad lateral 4-5px arching emerald fronds sweeping left & right
    paint_fern_frond(c, (21, 20), (10, 12), (2, 18), mat="green", hi_mat="foliage", width_px=5.0, tone_bias=1, curl_tip=True)
    paint_fern_frond(c, (27, 20), (38, 12), (45, 19), mat="green", hi_mat="green", width_px=4.8, tone_bias=-1, curl_tip=True)

    # 5. Center coiled tropical fiddleheads emerging from the deep shaded rosette core
    paint_cane(c, (22, 21), (20, 15), (19, 11), mat="foliage", lit_t=5, shd_t=2, thick=2)
    c.R(17, 9, 4, 3, "foliage", 5)
    c.R(17, 9, 2, 2, "foliage", 6)
    c.R(18, 11, 2, 2, "green", 2)
    paint_cane(c, (26, 21), (28, 16), (29, 13), mat="green", lit_t=4, shd_t=1, thick=2)
    c.R(28, 11, 3, 3, "foliage", 4)
    c.R(28, 11, 2, 2, "foliage", 5)

    # 6. Overlapping foreground drooping fronds (staggered front depth, clear 3/4 top planes!)
    paint_fern_frond(c, (21, 21), (13, 21), (5, 27), mat="foliage", hi_mat="foliage", width_px=4.8, tone_bias=0, curl_tip=True)
    paint_fern_frond(c, (24, 21), (22, 24), (17, 28), mat="green", hi_mat="foliage", width_px=4.5, tone_bias=0)
    paint_fern_frond(c, (26, 21), (32, 23), (39, 28), mat="green", hi_mat="green", width_px=4.6, tone_bias=-1, curl_tip=True)

    c.R(22, 19, 4, 3, "green", 0)
    c.R(21, 18, 2, 2, "foliage", 2)

    # 7. Grounded 2px opaque contact shadow
    c.foot_shadow(6, 28, 36, h=2, mat="ink", t=0)
    c.foot_shadow(11, 29, 26, h=2, mat="ink", t=0)
    return c


def build_fern_woodland_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fern-woodland-clump (32x32 = 2x2): Sculpted 3/4 forest fern rosette."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Mossy forest root-crown & deep shaded core basin
    c.R(9, 17, 14, 8, "foliage", 0)
    c.R(11, 21, 10, 5, "wood", 1)
    c.R(10, 22, 4, 3, "moss", 2)

    # 2. Foreshortened upper-back fronds (staggered left higher than right)
    paint_fern_frond(c, (15, 17), (10, 7), (4, 8), mat="foliage", hi_mat="moss", width_px=4.0, tone_bias=1, curl_tip=True)
    paint_fern_frond(c, (16, 17), (17, 5), (21, 4), mat="foliage", hi_mat="foliage", width_px=3.8, tone_bias=0)
    paint_fern_frond(c, (17, 18), (23, 8), (28, 11), mat="foliage", hi_mat="foliage", width_px=4.0, tone_bias=-1)

    # 3. Deep green rosette core shadow pocket
    c.R(12, 15, 8, 5, "foliage", 0)
    c.R(14, 16, 5, 4, "green", 0)

    # 4. Lateral spreading woodland fronds
    paint_fern_frond(c, (14, 18), (7, 14), (2, 19), mat="foliage", hi_mat="foliage", width_px=4.3, tone_bias=1, curl_tip=True)
    paint_fern_frond(c, (18, 18), (24, 15), (29, 21), mat="green", hi_mat="foliage", width_px=4.2, tone_bias=-1)

    # 5. Young curled fiddlehead shoot inside the deep core
    c.R(15, 13, 2, 4, "foliage", 4)
    c.R(14, 11, 3, 3, "moss", 4)
    c.R(14, 11, 2, 2, "moss", 5)

    # 6. Front-drooping lower fronds arching over root base
    paint_fern_frond(c, (14, 19), (9, 22), (5, 27), mat="foliage", hi_mat="foliage", width_px=4.2, tone_bias=0)
    paint_fern_frond(c, (16, 20), (15, 24), (14, 28), mat="foliage", hi_mat="foliage", width_px=3.9, tone_bias=0)
    paint_fern_frond(c, (18, 19), (22, 23), (26, 27), mat="green", hi_mat="foliage", width_px=4.0, tone_bias=-1)

    c.R(15, 17, 3, 3, "foliage", 0)

    # 7. Grounded 2px opaque foot_shadow
    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


def build_bramble_raspberry(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-bramble-raspberry (48x32 = 3x2): Chunky 3/4 arching green bramble hedge with ruby berries."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Deep shaded interior bramble cavity + chunky 2-3px woody thorny canes arching beneath foliage
    c.R(8, 16, 32, 10, "foliage", 0)
    paint_cane(c, (12, 27), (9, 20), (4, 18), mat="wood", lit_t=4, shd_t=1, thick=2)
    paint_cane(c, (23, 27), (25, 19), (31, 16), mat="cedar", lit_t=4, shd_t=1, thick=2)
    paint_cane(c, (35, 27), (39, 21), (44, 22), mat="wood", lit_t=3, shd_t=1, thick=2)

    # 2. Rear & lower billowing bramble lobes (staggered 3/4 Y-depth, clear V-notches between mounds!)
    paint_keyaki_lobe(c, 9, 21, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=0, seed=1)
    paint_keyaki_lobe(c, 39, 22, 6, 5, mat="green", crown_mat="foliage", tone_shift=-1, seed=2)
    paint_keyaki_lobe(c, 25, 22, 7, 5, mat="foliage", crown_mat="foliage", tone_shift=-1, seed=3)

    # 3. Mid-tier arching bramble lobes (left-back, right-mid, front-left)
    paint_keyaki_lobe(c, 13, 13, 6, 5, mat="foliage", crown_mat="moss", tone_shift=1, seed=0)
    paint_keyaki_lobe(c, 34, 15, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=-1, seed=1)
    paint_keyaki_lobe(c, 17, 20, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=0, seed=2)

    # 4. Prominent central-left & right-center arching crown lobes (distinct multi-lobed hedge top!)
    paint_keyaki_lobe(c, 23, 10, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=1, seed=2)
    paint_keyaki_lobe(c, 29, 17, 6, 5, mat="foliage", crown_mat="moss", tone_shift=0, seed=3)

    # 5. Subtle arching thorny cane bridge visible across mid-thicket hollow (staggered Y-depth!)
    paint_cane(c, (18, 25), (21, 19), (25, 22), mat="cedar", lit_t=4, shd_t=1, thick=2)

    # 6. Chunky 3x3 & 4x3 ruby raspberry clusters nestled into inter-lobe pockets (zero 1px noise!)
    berry_spots = [
        (10, 14, True),
        (19, 12, True),
        (28, 12, False),
        (7, 20, False),
        (15, 20, True),
        (25, 18, True),
        (34, 17, True),
        (39, 21, False),
    ]
    for bx, by, is_lg in berry_spots:
        paint_berry_cluster(c, bx, by, large=is_lg)

    # 7. Grounded 2px opaque contact shadow
    c.foot_shadow(4, 27, 40, h=2, mat="ink", t=0)
    c.foot_shadow(8, 28, 32, h=2, mat="ink", t=0)
    return c


def build_bush_hazel_thick(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-bush-hazel-thick (32x32 = 2x2): Multi-lobed 3/4 woodland shrub."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Chunky multi-stem hazel wood base & root collar (3px thick stems, lit left / shaded right)
    c.R(9, 21, 14, 6, "foliage", 0)
    c.R(11, 23, 3, 5, "wood", 3)
    c.VL(11, 23, 5, "cedar", 4)
    c.VL(13, 23, 5, "wood", 1)
    c.R(17, 23, 3, 5, "wood", 2)
    c.VL(17, 23, 5, "wood", 4)
    c.VL(19, 23, 5, "wood", 1)

    # 2. Deep interior canopy core mass
    c.R(7, 12, 18, 11, "foliage", 0)

    # 3. Broad billowing lower woodland lobes (3/4 rounded deciduous shrub base, not conical!)
    paint_keyaki_lobe(c, 8, 19, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=0, seed=1)
    paint_keyaki_lobe(c, 23, 20, 6, 5, mat="green", crown_mat="foliage", tone_shift=-1, seed=3)
    paint_keyaki_lobe(c, 16, 21, 6, 4, mat="foliage", crown_mat="foliage", tone_shift=-1, seed=2)

    # 4. Wide lateral & upper-back deciduous crown lobes (3 distinct rounded-stepped crown domes!)
    paint_keyaki_lobe(c, 9, 11, 6, 5, mat="foliage", crown_mat="moss", tone_shift=1, seed=0)
    paint_keyaki_lobe(c, 22, 12, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=-1, seed=2)
    paint_keyaki_lobe(c, 15, 8, 6, 5, mat="foliage", crown_mat="foliage", tone_shift=1, seed=1)

    # 5. Overlapping front-center sunlit shelf lobe (creates deep 3/4 canopy pocket!)
    paint_keyaki_lobe(c, 15, 15, 6, 5, mat="foliage", crown_mat="moss", tone_shift=0, seed=3)

    # 6. Asymmetric warm-tan hazelnut clusters tucked naturally at 3 staggered heights
    for nx, ny in ((9, 14), (18, 11), (21, 18)):
        c.R(nx, ny, 2, 2, "cedar", 4)
        c.P(nx, ny, "straw", 4)
        c.P(nx + 1, ny + 1, "wood", 2)

    # 7. Grounded 2px opaque foot_shadow
    c.foot_shadow(4, 27, 24, h=2, mat="ink", t=0)
    c.foot_shadow(7, 28, 18, h=2, mat="ink", t=0)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = {
        "wf-w03-fern-faron-giant": build_fern_faron_giant,
        "wf-w03-fern-woodland-clump": build_fern_woodland_clump,
        "wf-w03-bramble-raspberry": build_bramble_raspberry,
        "wf-w03-bush-hazel-thick": build_bush_hazel_thick,
    }

    for sprite_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
