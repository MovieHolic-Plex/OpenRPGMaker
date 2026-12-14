#!/usr/bin/env python3
"""WL06 Micro-Batch 03 generator: wl-w06-tree-mutant-willow (64x64).

OPRN v5 + Derek Yu v3.1 craft mode:
- Scalloped multi-lobed 3/4 olive-teal mutant weeping willow canopy (8 overlapping
  3D clay foliage masses + curved drooping leaf-drape tresses, zero straight bars).
- Selective outlining: sunlit top-left crown open, shaded bottom-right & crevices dark.
- Gnarled mutant trunk with vertical bark ridges, 5 sprawling 3D root buttresses,
  and opaque 2px grounded foot_shadow.
- Crisp 3D bioluminescent yellow-green spore pods nestled in shaded bough hollows.
"""
from __future__ import annotations

import math
from pathlib import Path
import sys

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/wasteland-ruins.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b03/pieces"
)


def paint_tapered_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    tones: tuple[int, int, int, int],
) -> None:
    """Sculpt a chunky 3D organic root/branch tube along (x, y, radius) points."""
    lit_t, mid_t, shd_t, rim_t = tones
    covered: dict[tuple[int, int], tuple[float, float]] = {}
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.4))
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ir = int(math.ceil(rad)) + 1
            for py in range(int(cy) - ir, int(cy) + ir + 1):
                for px in range(int(cx) - ir, int(cx) + ir + 1):
                    if not (0 <= px < mc.w and 0 <= py < mc.h):
                        continue
                    dx = (px + 0.5 - cx) / max(0.75, rad)
                    dy = (py + 0.5 - cy) / max(0.75, rad)
                    d2 = dx * dx + dy * dy
                    if d2 <= 1.0:
                        proj = -0.68 * dx - 0.73 * dy
                        prev = covered.get((px, py))
                        if prev is None or d2 < prev[0]:
                            covered[(px, py)] = (d2, proj)

    for (px, py), (d2, proj) in covered.items():
        if d2 > 0.80 and proj < -0.08:
            t = rim_t
        elif proj > 0.32:
            t = lit_t
        elif proj > -0.14:
            t = mid_t
        elif proj > -0.48:
            t = shd_t
        else:
            t = rim_t
        mc.P(px, py, mat, t)


def paint_canopy_lobe(
    mc: MaterialCanvas,
    disks: list[tuple[float, float, float, float]],
    *,
    mat_main: str = "midori",
    mat_shd: str = "teal",
    tones: tuple[int, int, int, int, int] = (1, 2, 3, 5, 6),
    open_sunlit_rim: bool = True,
    cast_crease: bool = True,
    seed: int = 11,
) -> None:
    """Sculpt a scalloped 3/4 clay foliage lobe with curved underside occlusion."""
    pts: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, rx, ry in disks:
        for py in range(int(cy - ry - 1), int(cy + ry + 2)):
            for px in range(int(cx - rx - 1), int(cx + rx + 2)):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx = (px + 0.5 - cx) / max(1.0, rx)
                dy = (py + 0.5 - cy) / max(1.0, ry)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    prev = pts.get((px, py))
                    if prev is None or d2 < prev[2]:
                        pts[(px, py)] = (dx, dy, d2)

    mask = set(pts.keys())
    if cast_crease:
        # Organic curved 1px inter-lobe crease onto already-painted lower lobes
        for px, py in mask:
            if (px, py + 1) not in mask:
                g = mc.get(px, py + 1)
                if g is not None and g[0] in ("midori", "moss", "teal", "foliage"):
                    mc.P(px, py + 1, "midori", 2 if px < 32 else 1)

    t_deep, t_shd, t_mid, t_lit, t_hi = tones
    for (px, py), (dx, dy, d2) in pts.items():
        nz = math.sqrt(max(0.0, 1.0 - d2))
        sun = (-0.60 * dx - 0.80 * dy) * 0.80 + nz * 0.38
        _, ct = tex_cluster(px, py, mat_main, 3, s=seed, scale=3, amt=0.36)
        v = sun + (ct - 3) * 0.17
        if v > 0.64:
            mc.P(px, py, mat_main, t_hi)
        elif v > 0.28:
            mc.P(px, py, mat_main, t_lit)
        elif v > -0.08:
            mc.P(px, py, mat_main, t_mid)
        elif v > -0.42:
            mc.P(px, py, mat_shd, min(mc.ramp_len(mat_shd) - 2, max(1, t_shd)))
        else:
            mc.P(px, py, mat_main, t_deep)

    # Selective outlining: open on sunlit top-left, crisp dark sel-out on bottom-right
    for (px, py), (dx, dy, _) in pts.items():
        dn_out = (px, py + 1) not in mask
        rt_out = (px + 1, py) not in mask
        lf_out = (px - 1, py) not in mask
        up_out = (px, py - 1) not in mask
        if dn_out:
            mc.P(px, py, "foliage", 1 if dx > -0.25 else 2)
        elif rt_out and dy > -0.10:
            mc.P(px, py, mat_main, t_deep if dy > 0.20 else t_shd)
        elif not open_sunlit_rim and (lf_out or up_out):
            mc.P(px, py, mat_main, t_shd)


def paint_drooping_tress(
    mc: MaterialCanvas,
    x_top: float,
    y_top: int,
    y_bot: int,
    base_w: int,
    curve_x: float,
    *,
    mat: str = "midori",
    tones: tuple[int, int, int, int] = (5, 4, 2, 1),
    sunlit_left: bool = True,
    phase: int = 0,
) -> None:
    """Sculpt an organic scalloped 3-5px drooping willow leaf-curtain tress."""
    lit_t, mid_t, shd_t, deep_t = tones
    h = max(4, y_bot - y_top)
    for dy in range(h + 1):
        u = dy / h
        py = y_top + dy
        cx = x_top + curve_x * (u ** 1.45) + 0.45 * math.sin((dy + phase) * 0.45)
        swell = 1 if ((dy + phase) % 7 in (2, 3, 4) and dy < h - 3) else 0
        taper = max(0, dy - (h - 3))
        cur_w = max(2, base_w + swell - taper)
        x0 = int(round(cx - cur_w * 0.5))
        leaf_step = ((dy + phase) // 4) % 2
        for k in range(cur_w):
            px = x0 + k
            if not (0 <= px < mc.w and 0 <= py < mc.h):
                continue
            if dy >= h - 1:
                t = deep_t
            elif k == 0:
                t = (lit_t if (leaf_step == 0 and u < 0.78) else mid_t) if sunlit_left else mid_t
            elif k == cur_w - 1:
                t = deep_t
            elif k == 1 and cur_w >= 4 and sunlit_left and u < 0.65:
                t = lit_t if leaf_step == 0 else mid_t
            else:
                t = mid_t if (u < 0.62 and leaf_step == 0) else shd_t
            mc.P(px, py, mat, max(0, min(mc.ramp_len(mat) - 1, t)))


def paint_spore_pod(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    stalk: bool = True,
) -> None:
    """Sculpt a crisp 3D glowing yellow-green ovoid spore pod + 2px leaf catchlight."""
    if stalk:
        mc.R(cx - 1, cy - h // 2 - 2, 2, 2, "lawn", 2)
        mc.P(cx, cy - h // 2 - 2, "foliage", 2)
    rx, ry = w * 0.5, h * 0.5
    for py in range(int(cy - ry - 1), int(cy + ry + 2)):
        for px in range(int(cx - rx - 1), int(cx + rx + 2)):
            if not (0 <= px < mc.w and 0 <= py < mc.h):
                continue
            dx = (px + 0.5 - cx) / max(1.0, rx)
            dy = (py + 0.5 - cy) / max(1.0, ry)
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            if dy < -0.62:
                mc.P(px, py, "lawn", 2 if dx <= 0 else 1)
            elif dx < 0.05 and dy < 0.18 and d2 < 0.36:
                mc.P(px, py, "yellow", 5)  # 2x2 bright bioluminescent core
            elif dx < 0.35 and dy < 0.38 and d2 < 0.68:
                mc.P(px, py, "green", 5)
            elif dy > 0.56 or dx > 0.52:
                mc.P(px, py, "lawn", 2)
            else:
                mc.P(px, py, "lawn", 5 if dx < 0.1 else 4)

    # Subtle 2px warm green bounce light on adjacent shaded leaf edge
    for bx, by in ((cx - int(rx) - 1, cy), (cx - int(rx) - 1, cy + 1)):
        g = mc.get(bx, by)
        if g is not None and g[0] in ("foliage", "midori", "teal") and g[1] <= 2:
            mc.P(bx, by, "lawn", 3)


def build_mutant_willow(ramps: PaletteRamps) -> MaterialCanvas:
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Deep shaded under-canopy vault & back weeping willow curtain
    paint_canopy_lobe(
        mc,
        [(20, 24, 11, 9), (32, 22, 14, 10), (44, 25, 11, 9)],
        mat_main="foliage",
        mat_shd="teal",
        tones=(0, 1, 2, 2, 3),
        open_sunlit_rim=False,
        cast_crease=False,
        seed=13,
    )
    for lx, y0, y1, lw, cv, ph in (
        (8.5, 25, 48, 4, -2.2, 1),
        (13.5, 26, 51, 4, -1.5, 3),
        (18.5, 27, 46, 4, -0.8, 0),
        (45.5, 27, 47, 4, 1.0, 2),
        (50.5, 26, 52, 4, 1.7, 4),
        (55.5, 25, 49, 4, 2.3, 1),
    ):
        paint_drooping_tress(
            mc, lx, y0, y1, lw, cv, mat="foliage", tones=(3, 2, 1, 0), sunlit_left=False, phase=ph
        )

    # 2. Gnarled Mutant Trunk, Supporting Boughs & 5 Sprawling 3D Root Buttresses
    paint_tapered_limb(mc, [(29, 34, 3.8), (21, 27, 3.0), (14, 23, 2.4)], "wood", (5, 3, 2, 1))
    paint_tapered_limb(mc, [(34, 34, 3.8), (42, 27, 3.0), (49, 24, 2.4)], "wood", (4, 2, 1, 0))
    paint_tapered_limb(mc, [(31.5, 35, 4.5), (31.5, 25, 3.5)], "wood", (4, 3, 1, 0))

    # Outer lateral root buttresses
    paint_tapered_limb(
        mc, [(27, 44, 3.5), (20, 49, 3.1), (14, 54, 2.5), (11, 57, 1.9)], "wood", (5, 4, 2, 1)
    )
    paint_tapered_limb(
        mc, [(36, 44, 3.5), (43, 49, 3.1), (49, 54, 2.5), (52, 57, 1.9)], "wood", (4, 3, 1, 0)
    )
    # Gnarled swollen central trunk waist (tapers into splayed root arches at bottom)
    paint_tapered_limb(
        mc, [(31.5, 31, 5.8), (31.2, 39, 6.4), (31.5, 46, 7.2), (31.8, 52, 6.6)], "wood", (5, 4, 2, 1)
    )
    # 3 foreground swollen root buttresses with clear 3/4 lit top ridges
    paint_tapered_limb(
        mc, [(28, 45, 3.7), (24, 51, 3.3), (20, 56, 2.6), (18, 59, 2.0)], "cedar", (5, 4, 2, 1)
    )
    paint_tapered_limb(
        mc, [(32, 46, 3.6), (31.5, 53, 3.2), (31, 59, 2.4)], "wood", (5, 4, 2, 1)
    )
    paint_tapered_limb(
        mc, [(35.5, 45, 3.6), (39.5, 51, 3.2), (43.5, 56, 2.6), (45.5, 59, 2.0)], "wood", (4, 3, 1, 0)
    )

    # Organic arched under-canopy trunk occlusion + vertical bark fissures (zero flat cutoffs)
    for sx in range(23, 41):
        arch_y = int(round(36.5 + 2.2 * math.sin((sx - 23) * 0.35)))
        for sy in range(29, arch_y):
            g = mc.get(sx, sy)
            if g is not None and g[0] in ("wood", "cedar"):
                mc.P(sx, sy, "darkwood", 1 if sy < arch_y - 2 else 2)
    # Tapered root-arch hollows & curved bark furrows (organic arches, zero rectangular slits)
    for dy in range(6):
        w_arch = 1 if dy < 2 else (2 if dy < 4 else 3)
        mc.R(27 - dy // 3, 52 + dy, w_arch, 1, "darkwood", 0 if dy >= 3 else 1)
        mc.R(35 + dy // 4, 52 + dy, max(1, w_arch - 1), 1, "darkwood", 0 if dy >= 3 else 1)
    for dy in range(7):
        mc.R(29 - dy // 3, 39 + dy, 2, 1, "wood", 2)
        mc.R(34 + dy // 3, 40 + dy, 2, 1, "darkwood", 2)
    # Mossy lichen pads on lit left root buttresses (3-4px clusters)
    for mx, my, mw, mh, mt in ((22, 46, 4, 2, 3), (19, 51, 3, 2, 4), (14, 53, 3, 2, 3), (30, 48, 3, 2, 3)):
        mc.R(mx, my, mw, mh, "moss", mt)

    # 3. Scalloped Multi-Lobed 3/4 Willow Canopy (8 overlapping cloud-clusters back -> top)
    # Mid-right & mid-left drooping shoulder lobes
    paint_canopy_lobe(
        mc,
        [(50, 22, 8, 7), (54, 26, 6, 6)],
        mat_main="midori",
        mat_shd="teal",
        tones=(1, 2, 3, 4, 5),
        open_sunlit_rim=False,
        seed=23,
    )
    paint_canopy_lobe(
        mc,
        [(13, 21, 8, 7), (9, 25, 6, 6)],
        mat_main="midori",
        mat_shd="moss",
        tones=(1, 2, 4, 5, 6),
        open_sunlit_rim=True,
        seed=29,
    )
    # Upper-right & upper-left scalloped bough domes (notched silhouette like tree-keyaki!)
    paint_canopy_lobe(
        mc,
        [(44, 15, 9, 7), (49, 18, 7, 6)],
        mat_main="midori",
        mat_shd="teal",
        tones=(1, 2, 3, 5, 5),
        open_sunlit_rim=True,
        seed=37,
    )
    paint_canopy_lobe(
        mc,
        [(18, 14, 9, 7), (13, 17, 7, 6)],
        mat_main="midori",
        mat_shd="moss",
        tones=(2, 3, 4, 6, 7),
        open_sunlit_rim=True,
        seed=43,
    )
    # Front-right & front-left overhanging bough clusters framing the trunk hollow
    paint_canopy_lobe(
        mc,
        [(39, 21, 8, 6), (44, 23, 6, 5)],
        mat_main="midori",
        mat_shd="teal",
        tones=(1, 2, 3, 5, 5),
        open_sunlit_rim=True,
        seed=59,
    )
    paint_canopy_lobe(
        mc,
        [(23, 20, 8, 6), (18, 22, 6, 5)],
        mat_main="midori",
        mat_shd="moss",
        tones=(1, 3, 4, 5, 6),
        open_sunlit_rim=True,
        seed=71,
    )
    # Central mid-crown bridge lobe & high sunlit 3/4 apex crown tuft
    paint_canopy_lobe(
        mc,
        [(31, 16, 9, 6), (27, 17, 6, 5), (35, 17, 6, 5)],
        mat_main="midori",
        mat_shd="teal",
        tones=(1, 2, 4, 5, 6),
        open_sunlit_rim=True,
        seed=83,
    )
    paint_canopy_lobe(
        mc,
        [(30, 8, 9, 6), (25, 10, 7, 5), (35, 10, 7, 5)],
        mat_main="midori",
        mat_shd="moss",
        tones=(2, 3, 5, 6, 7),
        open_sunlit_rim=True,
        seed=97,
    )

    # 4. Curved Cascading Willow Leaf-Curtain Tresses (flow organically from lobe bottoms)
    front_tresses = [
        (6.5, 24, 46, 3, -1.8, True, "midori", (6, 4, 3, 1), 0),
        (10.5, 24, 51, 4, -1.5, True, "midori", (6, 4, 2, 1), 2),
        (15.5, 24, 48, 4, -1.1, True, "midori", (5, 4, 2, 1), 4),
        (20.5, 23, 41, 4, -0.7, True, "midori", (6, 4, 3, 1), 1),
        (25.0, 23, 35, 3, -0.4, True, "midori", (5, 4, 2, 1), 3),
        (30.5, 20, 32, 4, 0.1, True, "midori", (5, 3, 2, 1), 0),
        (35.5, 21, 35, 3, 0.5, False, "midori", (4, 3, 2, 1), 2),
        (40.5, 23, 40, 4, 0.9, False, "teal", (4, 3, 2, 1), 4),
        (46.0, 24, 48, 4, 1.3, False, "midori", (4, 3, 2, 1), 1),
        (51.5, 24, 52, 4, 1.7, False, "teal", (3, 2, 1, 0), 3),
        (56.0, 24, 47, 3, 2.0, False, "midori", (4, 2, 1, 0), 5),
    ]
    for lx, y0, y1, lw, cv, sl, lmat, ltones, ph in front_tresses:
        paint_drooping_tress(mc, lx, y0, y1, lw, cv, mat=lmat, tones=ltones, sunlit_left=sl, phase=ph)

    # 5. Crisp 3D Bioluminescent Yellow-Green Spore Pods (nestled in boughs & root collar)
    for px, py, pw, ph_sz, st in (
        (11, 41, 4, 5, True),
        (18, 35, 4, 5, True),
        (26, 31, 4, 4, True),
        (38, 33, 4, 5, True),
        (46, 39, 4, 5, True),
        (53, 34, 4, 4, True),
        (21, 53, 4, 4, False),
        (42, 54, 4, 4, False),
    ):
        paint_spore_pod(mc, px, py, pw, ph_sz, stalk=st)

    # 6. Grounded 2px opaque contact shadow beneath splayed root buttress footprint
    mc.foot_shadow(9, 57, 11, h=2, mat="ink", t=1)
    mc.foot_shadow(44, 57, 11, h=2, mat="ink", t=0)
    mc.foot_shadow(16, 59, 32, h=2, mat="ink", t=0)
    mc.foot_shadow(22, 60, 20, h=2, mat="ink", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "wl-w06-tree-mutant-willow.png"
    build_mutant_willow(ramps).save(target)
    print(f"Generated {target}")


if __name__ == "__main__":
    main()
