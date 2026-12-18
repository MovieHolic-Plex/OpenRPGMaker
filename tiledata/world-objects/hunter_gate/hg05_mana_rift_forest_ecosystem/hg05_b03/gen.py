#!/usr/bin/env python3
"""HG05 Micro-Batch 03 generator (`hg-w05-tree-azure-willow`).

Derek Yu v3.1 + OPRN v5 1-shot craft mode:
- Multi-lobed 3D seafoam-and-cyan weeping willow crown & cascading frond curtains
- Gnarled S-twisted dark-violet rift trunk (`kawara`/`wood`/`darkwood`) + diagonal mana rift vein
- Chunky 3-5px buttress roots with glowing cyan-azure root tips & 2px grounded contact shadow
- Selective outlining (open sunlit top-left crown, shaded bottom-right overhangs, zero #000000)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, rnd  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def _bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def paint_willow_bough(
    mc: MaterialCanvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    *,
    hw_top: float,
    hw_bot: float,
    tone_bias: int = 0,
    seed: int = 1,
    sunlit_left: bool = True,
) -> None:
    """Sculpt a cascading 3/4 seafoam-and-cyan willow bough made of overlapping 4-8px leaf tufts."""
    pts: dict[tuple[int, int], tuple[float, float, int]] = {}
    n_tufts = 8
    for k in range(n_tufts):
        t0 = k / float(n_tufts - 1)
        cx, cy = _bezier(p0, p1, p2, t0)
        # Alternate slight organic sway across shingle leaf-tufts
        cx += (0.7 if k % 2 == 0 else -0.6) * (0.3 + 0.5 * t0)
        rx = max(1.45, hw_top * (1.0 - t0 * 0.72) + hw_bot * (t0 * 0.28))
        ry = max(2.2, rx * 1.25)
        for py in range(int(cy - ry - 1), int(cy + ry + 2)):
            for px in range(int(cx - rx - 1), int(cx + rx + 2)):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx = (px + 0.5 - cx) / rx
                dy = (py + 0.5 - cy) / ry
                # Tapered drooping willow leaf-frond silhouette
                taper = 1.0 + 0.22 * max(0.0, dy) if k == n_tufts - 1 else (1.06 - 0.10 * dy)
                adj_x = dx * taper
                if adj_x * adj_x + dy * dy <= 1.0:
                    pts[(px, py)] = (dx, t0 + dy * 0.08, k)

    for (px, py), (dx, t, k) in pts.items():
        cl = rnd((px + seed) // 2, (py + k) // 3, seed + 19)
        lit = (-dx * 0.66) + (0.20 if (py % 4 in (0, 1)) else -0.16) + (cl - 0.48) * 0.45
        if not sunlit_left:
            lit -= 0.28

        # Lush seafoam-teal cascading fronds with glowing cyan-seafoam mana tips at bottom 18%
        is_mana_tip = t > 0.84 or (t > 0.74 and cl > 0.62)
        if is_mana_tip:
            mat = "teal" if lit > 0.05 else "glass"
            n = mc.ramp_len(mat)
            tone = (n - 1) if lit > 0.22 else (n - 2) if lit > -0.20 else max(3, n - 3)
        else:
            mat = "foliage" if (sunlit_left and lit > 0.34 and t < 0.55) else "teal"
            n = mc.ramp_len(mat)
            base = (4 if mat == "foliage" else 3) + tone_bias
            dt = 2 if lit > 0.52 else 1 if lit > 0.16 else 0 if lit > -0.22 else -1 if lit > -0.56 else -2
            tone = max(0, min(n - 1, base + dt))
        mc.P(px, py, mat, tone)

    # Selective outlining along shaded right/bottom frond edges; sunlit left edges stay open!
    for (px, py), (dx, t, _k) in pts.items():
        rt_out = (px + 1, py) not in pts
        dn_out = (px, py + 1) not in pts
        lf_out = (px - 1, py) not in pts
        g = mc.get(px, py)
        if g is None:
            continue
        if (rt_out and dx > 0.32 and t < 0.80) or (dn_out and t < 0.72 and dx > -0.15):
            mc.P(px, py, "teal", 0 if not sunlit_left else 1)
        elif lf_out and sunlit_left and t < 0.78 and g[1] < 2:
            mc.P(px, py, g[0], 2)


def paint_crown_cluster(
    mc: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    *,
    tone_bias: int = 0,
    seed: int = 1,
    open_top_left: bool = True,
    cast_crease: bool = True,
) -> None:
    """Sculpt a round 3D multi-puff foliage lobe with crisp 3-6px leaf clusters & inter-lobe crevices."""
    puffs = [
        (cx, cy, rx * 0.88, ry * 0.88),
        (cx - rx * 0.44, cy + ry * 0.10, rx * 0.58, ry * 0.64),
        (cx + rx * 0.44, cy + ry * 0.16, rx * 0.56, ry * 0.62),
        (cx - rx * 0.18, cy - ry * 0.36, rx * 0.56, ry * 0.56),
        (cx + rx * 0.22, cy - ry * 0.28, rx * 0.50, ry * 0.52),
        (cx - rx * 0.08, cy + ry * 0.36, rx * 0.60, ry * 0.52),
    ]
    pts: set[tuple[int, int]] = set()
    for pcx, pcy, prx, pry in puffs:
        for py in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for px in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                if not (0 <= px < mc.w and 0 <= py < mc.h):
                    continue
                dx = (px + 0.5 - pcx) / max(1.0, prx)
                dy = (py + 0.5 - pcy) / max(1.0, pry)
                if dx * dx + dy * dy <= 1.0:
                    pts.add((px, py))

    if cast_crease:
        for px, py in pts:
            if (px, py + 1) not in pts:
                for dy_c in (1, 2):
                    g = mc.get(px, py + dy_c)
                    if g is not None and g[0] in ("foliage", "teal", "glass"):
                        mc.P(px, py + dy_c, "teal", 0 if dy_c == 1 else min(g[1], 1))

    for px, py in pts:
        nx = (px + 0.5 - cx) / max(1.0, rx)
        ny = (py + 0.5 - cy) / max(1.0, ry)
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny) * 0.85))

        # 2x2 and 3x2 staggered leaf-pad clusters so domes have lively keyaki leaf texture, never flat pancakes
        sub_a = rnd((px + seed) // 2, (py + (px // 3)) // 2, seed + 31)
        sub_b = rnd((px + 2) // 3, (py + seed) // 3, seed + 53)
        lit = (-nx * 0.55 - ny * 0.62) + nz * 0.32 + (sub_a - 0.5) * 0.48 + (sub_b - 0.5) * 0.32

        # Seafoam-mint (`foliage`/`teal`) sunlit crown shifting to cyan-teal (`teal`)
        if lit > 0.58 and sub_a > 0.52 and open_top_left:
            mat, tone = ("foliage", 6) if sub_b > 0.48 else ("teal", 5)
        else:
            mat = "foliage" if (lit > 0.12 and sub_b > 0.35) else "teal"
            n = mc.ramp_len(mat)
            base = (4 if mat == "foliage" else 3) + tone_bias
            dt = 2 if lit > 0.62 else 1 if lit > 0.24 else 0 if lit > -0.12 else -1 if lit > -0.46 else -2
            floor_t = 2 if (open_top_left and nx + ny < -0.15) else 0
            tone = max(floor_t, min(n - 1, base + dt))
        mc.P(px, py, mat, tone)

    # Selective outlining: open mid-teal sunlit top-left rim, dark overhang crevices bottom-right
    for px, py in pts:
        if not any((px + ox, py + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            continue
        nx = (px + 0.5 - cx) / max(1.0, rx)
        ny = (py + 0.5 - cy) / max(1.0, ry)
        g = mc.get(px, py)
        if g is None:
            continue
        if ny > 0.34 or (nx > 0.42 and ny > -0.12):
            mc.P(px, py, "teal", 0 if ny > 0.62 else 1)
        elif open_top_left and (nx < 0.22 and ny < 0.10):
            mc.P(px, py, g[0], max(2, min(4, g[1])))
        else:
            mc.P(px, py, "teal", min(g[1], 2))


def paint_gnarled_rift_trunk(mc: MaterialCanvas) -> None:
    """Sculpt crooked S-curved dark-violet rift trunk, diagonal glowing vein & glowing root tips."""
    # Grounded dark mossy rift base pad
    mc.ell(
        31.5, 56.2, 17.5, 3.4,
        lambda x, y, dx, dy, _d: (
            ("kawara", 0 if dy > 0.35 else 1)
            if (dy > 0.22 or dx > 0.35)
            else ("moss", 2 if h32(x // 3, y // 2, 7) % 3 != 0 else 1)
        ),
    )

    # Crooked S-curved trunk + gnarly fork limbs + knot bulge
    trunk_segs = [
        ((32.5, 53.0), (26.0, 42.5), (33.0, 29.0), 6.2, 4.8),  # Gnarled S-bend waist
        ((28.0, 44.0), (24.5, 40.5), (26.5, 36.5), 2.8, 2.2),  # Left gnarled bark burl/knot
        ((31.0, 31.5), (24.0, 26.5), (18.5, 22.0), 3.8, 2.4),  # Left bough limb
        ((33.5, 31.0), (39.0, 26.8), (44.0, 23.0), 3.6, 2.3),  # Right bough limb
    ]
    trunk_pts: dict[tuple[int, int], float] = {}
    for p0, p1, p2, r0, r1 in trunk_segs:
        for i in range(29):
            t = i / 28.0
            cx, cy = _bezier(p0, p1, p2, t)
            rad = r0 * (1.0 - t) + r1 * t
            for py in range(int(cy - rad - 1), int(cy + rad + 2)):
                for px in range(int(cx - rad - 1), int(cx + rad + 2)):
                    if 0 <= px < mc.w and 0 <= py < mc.h:
                        dx = (px + 0.5 - cx) / max(1.0, rad)
                        dy = (py + 0.5 - cy) / max(1.0, rad * 0.85)
                        if dx * dx + dy * dy <= 1.0:
                            prev = trunk_pts.get((px, py))
                            if prev is None or dx < prev:
                                trunk_pts[(px, py)] = dx

    for (px, py), dx in trunk_pts.items():
        # Diagonal twisting bark grain following the gnarled S-curve
        grain = h32((px + py // 2) // 2, py // 4, 43) % 5
        if dx > 0.60:
            mc.P(px, py, "darkwood", 1)
        elif dx > 0.22 or grain == 0:
            mc.P(px, py, "kawara", 0 if dx > 0.45 else 1)
        elif dx > -0.25:
            mc.P(px, py, "wood" if grain in (1, 2) else "kawara", 2)
        else:
            mc.P(px, py, "kawara" if grain != 4 else "wood", 3)

    # Four chunky 3-5px flared buttress roots gripping the ground
    roots = [
        ((28.0, 50.0), (20.5, 52.8), (14.5, 55.5), 3.2, 2.0),
        ((30.0, 51.5), (25.8, 55.0), (22.0, 57.5), 3.4, 2.1),
        ((33.8, 51.2), (37.5, 55.0), (40.5, 57.5), 3.4, 2.1),
        ((35.8, 49.5), (42.8, 52.2), (48.5, 54.8), 3.1, 1.9),
    ]
    for p0, p1, p2, r0, r1 in roots:
        for i in range(21):
            t = i / 20.0
            cx, cy = _bezier(p0, p1, p2, t)
            rad = r0 * (1.0 - t) + r1 * t
            for py in range(int(cy - rad - 1), int(cy + rad + 2)):
                for px in range(int(cx - rad - 1), int(cx + rad + 2)):
                    if 0 <= px < mc.w and 0 <= py < mc.h:
                        dx = (px + 0.5 - cx) / max(1.0, rad)
                        dy = (py + 0.5 - cy) / max(1.0, rad * 0.78)
                        if dx * dx + dy * dy <= 1.0:
                            if dy > 0.45 or dx > 0.65:
                                mc.P(px, py, "darkwood", 1)
                            elif dy < -0.18 and dx < 0.25:
                                mc.P(px, py, "kawara", 3)
                            elif dx < -0.15:
                                mc.P(px, py, "wood", 3)
                            else:
                                mc.P(px, py, "kawara", 1)

    # Canopy-socket shadow across upper trunk fork
    for py in range(22, 32):
        for px in range(18, 46):
            g = mc.get(px, py)
            if g is not None and g[0] in ("kawara", "wood"):
                mc.P(px, py, g[0], max(0, g[1] - (2 if py < 29 else 1)))

    # Organic S-curved glowing cyan-azure mana rift fissure + secondary branch crack
    for i in range(25):
        t = i / 24.0
        fx, fy = _bezier((33.2, 30.0), (27.2, 40.5), (32.2, 51.0), t)
        ix, iy = int(round(fx)), int(round(fy))
        for ox in (-2, -1, 0, 1):
            if mc.on(ix + ox, iy):
                mc.P(ix + ox, iy, "navy", 1 if ox < 0 else 0)
        mc.P(ix - 1, iy, "glass", 5 if 0.18 < t < 0.85 else 4)
        mc.P(ix, iy, "glass", 6 if 0.28 < t < 0.76 else 5)
    # Short diagonal offshoot vein toward front-left root
    mc.R(28, 48, 2, 2, "blue", 3)
    mc.R(26, 50, 2, 2, "glass", 5)

    # Glowing azure-cyan root tips (chunky 4x3 / 5x3 3/4 bulbs with bright top planes)
    for gx, gy, gw in ((12, 54, 4), (20, 56, 4), (39, 56, 5), (47, 53, 4)):
        mc.R(gx, gy, gw, 1, "glass", 6)
        mc.P(gx + gw - 1, gy, "teal", 5)
        mc.R(gx, gy + 1, gw, 1, "glass", 5)
        mc.P(gx + gw - 1, gy + 1, "blue", 4)
        mc.R(gx, gy + 2, gw, 1, "blue", 2)
        mc.P(gx, gy + 2, "glass", 4)
        mc.R(gx + gw if gx < 31 else gx - 2, gy, 2, 2, "blue", 3)

    # Small faceted 3/4 mana crystal shards sprouting at root flare
    mc.R(17, 50, 2, 2, "glass", 6)
    mc.R(17, 52, 3, 2, "glass", 4)
    mc.VL(19, 51, 3, "blue", 2)
    mc.R(44, 49, 2, 2, "glass", 6)
    mc.R(43, 51, 3, 2, "glass", 4)
    mc.VL(46, 50, 3, "blue", 2)

    # Grounded 2px opaque contact shadow
    mc.foot_shadow(12, 57, 7, h=2, mat="ink", t=0)
    mc.foot_shadow(19, 59, 27, h=2, mat="ink", t=0)
    mc.foot_shadow(45, 56, 7, h=2, mat="ink", t=0)


def cleanup_confetti(mc: MaterialCanvas, passes: int = 2) -> None:
    """Merge any isolated 1px single-tone confetti into adjacent >=2px clusters."""
    for _ in range(passes):
        snap = [[mc.get(x, y) for x in range(mc.w)] for y in range(mc.h)]
        for y in range(mc.h):
            for x in range(mc.w):
                cur = snap[y][x]
                if cur is None:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < mc.w and 0 <= y + dy < mc.h
                ]
                opaque_orth = [nb for nb in orth if nb is not None]
                if not opaque_orth:
                    mc.P(x, y, None)
                    continue
                if any(nb == cur for nb in opaque_orth):
                    continue
                best = max(set(opaque_orth), key=opaque_orth.count)
                mc.P(x, y, best[0], best[1])


def build_azure_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-tree-azure-willow (64x64, 4x4 tiles): 청마력 수양버들."""
    mc = MaterialCanvas(64, 64, ramps)

    # 1. Deep rear canopy arch & rear drooping willow boughs (BEHIND trunk)
    paint_crown_cluster(
        mc, 31.5, 21.5, 19.5, 9.5,
        tone_bias=-2, seed=11, open_top_left=False, cast_crease=False,
    )
    for p0, p1, p2, bias, sd, lit_l in (
        ((15.0, 20.5), (11.5, 33.0), (11.0, 46.5), -1, 21, True),
        ((23.0, 22.5), (21.2, 32.5), (20.8, 41.5), -2, 23, False),
        ((40.5, 22.5), (42.0, 33.0), (42.5, 42.5), -2, 27, False),
        ((48.5, 21.0), (52.0, 34.0), (52.5, 47.5), -1, 29, False),
    ):
        paint_willow_bough(
            mc, p0, p1, p2, hw_top=4.2, hw_bot=2.4,
            tone_bias=bias, seed=sd, sunlit_left=lit_l,
        )

    # 2. Gnarled S-twisted dark-violet rift trunk, glowing cyan fissure & glowing root tips
    paint_gnarled_rift_trunk(mc)

    # 3. Foreground & side cascading seafoam-and-cyan willow bough curtains (staggered graceful tips)
    fg_boughs = [
        ((12.5, 17.5), (7.2, 31.5), (6.5, 49.5), 4.3, 1.5, 1, 31, True),
        ((18.8, 18.5), (15.2, 30.5), (14.5, 44.0), 4.0, 1.5, 1, 37, True),
        ((25.2, 17.5), (23.2, 25.5), (22.5, 35.0), 3.4, 1.4, 1, 41, True),
        ((38.0, 18.0), (39.5, 26.8), (40.2, 36.5), 3.4, 1.4, 0, 43, False),
        ((44.8, 18.5), (47.8, 31.5), (48.5, 45.0), 4.1, 1.5, 0, 47, False),
        ((51.0, 19.5), (56.2, 33.0), (57.0, 50.0), 4.1, 1.5, -1, 53, False),
    ]
    for p0, p1, p2, hwt, hwb, bias, sd, lit_l in fg_boughs:
        paint_willow_bough(
            mc, p0, p1, p2, hw_top=hwt, hw_bot=hwb,
            tone_bias=bias, seed=sd, sunlit_left=lit_l,
        )

    # 4. Seven sculpted rounder 3D crown lobes (overlapping back-to-front, top-left lit)
    crown_lobes = [
        (46.0, 16.0, 9.5, 7.2, -1, 61, False),  # Far-right shaded shoulder
        (16.5, 15.5, 9.5, 7.2, 1, 67, True),    # Far-left sunlit shoulder
        (38.5, 12.0, 9.2, 6.8, 0, 71, True),    # Upper-right dome
        (39.0, 18.5, 8.8, 6.4, 0, 73, False),   # Front-right mid lobe
        (23.5, 18.0, 9.2, 6.6, 1, 79, True),    # Front-left sunlit cushion lobe
        (24.5, 10.8, 9.6, 7.0, 1, 83, True),    # Upper-left sunlit dome
        (31.5, 9.2, 9.0, 6.6, 1, 89, True),     # Top apex crown dome
    ]
    for cx, cy, rx, ry, bias, sd, open_tl in crown_lobes:
        paint_crown_cluster(
            mc, cx, cy, rx, ry,
            tone_bias=bias, seed=sd, open_top_left=open_tl, cast_crease=True,
        )

    # 5. Despeckle pass guaranteeing zero 1px salt-and-pepper confetti
    cleanup_confetti(mc, passes=2)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    out_path = OUT_DIR / "hg-w05-tree-azure-willow.png"
    build_azure_willow(ramps).save(out_path)
    print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
