#!/usr/bin/env python3
"""SE06 se06_b08 generator — Walkable 3/4 Ground Decals (`decal: true`, >=35% transparent, NO foot_shadow).

Items:
  1. se-w06-flora-momiji-carpet     (32x32, 2x2, C, decal): Vivid scarlet & orange star-shaped maple leaf drift.
  2. se-w06-water-sakura-puddle     (32x32, 2x2, C, decal): Clear blue rain puddle swirled with pink cherry petals.
  3. se-w06-flora-tobiishi-steps    (32x32, 2x2, C, decal): Natural flat garden stepping stones surrounded by moss.
  4. se-w06-flora-koke-cushion-mat  (32x32, 2x2, C, decal): Lush rounded emerald moss mound carpet decal.
  5. se-w06-flora-bamboo-leaf-drift (32x32, 2x2, C, decal): Scattered tan-and-olive bamboo leaf litter ground decal.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px cluster pad (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def polish_decal_clusters(c: MaterialCanvas, *, preserve_mats: set[str] | None = None) -> None:
    """Absorb isolated 1px speckles while preserving soft walkable decal silhouettes (zero heavy dark outline)."""
    keep = preserve_mats or set()
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in keep:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])


def draw_star_momiji(c: MaterialCanvas, cx: int, cy: int, *, hue: str = "red", hi_hue: str = "orange", shd_hue: str = "maple") -> None:
    """Sculpt a 3/4 foreshortened star-lobed Japanese momiji maple leaf (~7x5 px, stepped 2-3px lobes)."""
    # Upper-left & upper-right star lobes
    c.R(cx - 2, cy - 2, 2, 2, hi_hue, 5)
    c.R(cx + 1, cy - 2, 2, 2, hue, 4)
    # Wide lateral palmate wings + central leaf blade
    c.R(cx - 3, cy - 1, 3, 2, hi_hue, 4)
    c.R(cx, cy - 1, 3, 2, hue, 4)
    c.R(cx + 2, cy, 2, 2, hue, 3)
    # Lower lobe & 1px-offset leaf underside shadow against forest ground
    c.R(cx - 2, cy + 1, 4, 2, hue, 3)
    c.HL(cx - 1, cy + 2, 4, shd_hue, 1)


def build_flora_momiji_carpet(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-flora-momiji-carpet (32x32, decal=True): Vivid scarlet & orange star-shaped maple leaf drift."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Soft damp forest-floor moss & dark leaf-humus base beds (3 separated organic drifts, ~50% transparent!)
    for bx, by, bw, bh, bmat, bt in (
        (4, 5, 11, 7, "moss", 2),
        (17, 4, 10, 7, "maple", 1),
        (8, 13, 15, 9, "maple", 1),
        (3, 20, 10, 7, "moss", 2),
        (18, 20, 11, 8, "maple", 1),
    ):
        stamp_pad(c, bx, by, bw, bh, bmat, bt)
        c.HL(bx + 1, by, bw - 2, "moss" if bmat == "moss" else "maple", bt + 1)

    # Small sunlit emerald moss tufts peeking through the autumn leaf drift
    stamp_pad(c, 4, 7, 4, 3, "moss", 4)
    c.R(5, 7, 2, 2, "foliage", 5)
    stamp_pad(c, 24, 15, 4, 3, "moss", 4)
    stamp_pad(c, 13, 24, 4, 3, "foliage", 4)

    # 2. Overlapping 3/4 star-shaped scarlet, vermilion, amber-orange & gold momiji leaves
    leaves = [
        (8, 7, "red", "orange", "maple"),
        (21, 7, "maple", "aka", "maple"),
        (14, 11, "orange", "yellow", "maple"),
        (6, 15, "maple", "red", "maple"),
        (13, 16, "red", "orange", "maple"),
        (20, 14, "aka", "orange", "maple"),
        (17, 19, "orange", "yellow", "red"),
        (7, 23, "red", "aka", "maple"),
        (22, 24, "maple", "orange", "maple"),
    ]
    for lx, ly, hm, him, sm in leaves:
        draw_star_momiji(c, lx, ly, hue=hm, hi_hue=him, shd_hue=sm)

    # Crisp golden-yellow ginkgo/maple highlight tips for sparkling autumn contrast
    c.R(13, 10, 2, 2, "yellow", 5)
    c.R(16, 18, 2, 2, "yellow", 5)
    c.R(7, 6, 2, 2, "orange", 5)

    polish_decal_clusters(c, preserve_mats={"yellow"})
    return c


def draw_sakura_petal_raft(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Paint a 3/4 floating cluster of pale-pink & white cherry petals (*hanaikada*) on blue water."""
    if large:
        stamp_pad(c, x, y, 5, 3, "pink", 4)
        c.R(x, y, 2, 2, "pink", 5)
        c.R(x + 2, y, 2, 2, "white", 6)
        c.HL(x + 1, y + 2, 3, "pink", 3)
    else:
        c.R(x, y, 3, 2, "pink", 5)
        c.P(x, y, "white", 6)
        c.P(x + 2, y + 1, "pink", 3)


def build_water_sakura_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-water-sakura-puddle (32x32, decal=True): Clear blue rain puddle swirled with pink cherry petals."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Main organic indented rain puddle + smaller companion puddle lobe (leaving >=45% transparent!)
    puddle_pts = [(5, 9), (13, 4), (24, 6), (28, 12), (25, 19), (17, 22), (8, 21), (3, 15)]
    # Damp stone/earth 1px-2px shoreline lip
    c.poly(puddle_pts, lambda x, y: ("ibushi", 1 if y < 11 else 2))

    inner_pts = [(6, 10), (13, 5), (23, 7), (27, 12), (24, 18), (17, 21), (9, 20), (4, 15)]
    c.poly(
        inner_pts,
        lambda x, y: (
            "blue",
            1 if y <= 7 else (2 if (y <= 9 or x >= 24) else (4 if ((x // 3 + y // 2) % 3 == 0) else 3)),
        ),
    )
    # Sky-reflecting azure & glass water shimmer bands (`blue` animation hook!)
    stamp_pad(c, 9, 11, 7, 3, "blue", 5)
    stamp_pad(c, 15, 14, 7, 3, "blue", 4)
    c.HL(10, 12, 4, "glass", 6)
    c.HL(17, 16, 4, "teal", 4)

    # Secondary companion puddle splash in lower-right quadrant (ensuring all 4 16x16 cells are occupied!)
    sub_pts = [(19, 24), (26, 23), (29, 26), (26, 29), (19, 28), (17, 26)]
    c.poly(sub_pts, lambda _x, y: ("ibushi", 1 if y < 25 else 2))
    c.poly([(20, 24), (25, 24), (28, 26), (25, 28), (20, 28), (18, 26)], lambda x, _y: ("blue", 4 if x < 24 else 3))
    c.HL(21, 26, 3, "blue", 5)

    # Small damp moss & petal drift in lower-left quadrant
    stamp_pad(c, 5, 23, 6, 4, "moss", 3)
    c.R(6, 23, 3, 2, "moss", 4)
    draw_sakura_petal_raft(c, 7, 25, large=False)

    # Soft moss tufts hugging upper-left & right puddle banks
    stamp_pad(c, 4, 7, 4, 3, "moss", 4)
    c.R(5, 7, 2, 2, "foliage", 5)
    stamp_pad(c, 25, 9, 4, 3, "moss", 3)

    # 2. Swirling *Hanaikada* ("flower raft") arc of pink & white sakura petals across the blue puddle
    draw_sakura_petal_raft(c, 11, 7, large=True)
    draw_sakura_petal_raft(c, 18, 9, large=True)
    draw_sakura_petal_raft(c, 20, 14, large=False)
    draw_sakura_petal_raft(c, 12, 16, large=True)
    draw_sakura_petal_raft(c, 6, 13, large=False)
    draw_sakura_petal_raft(c, 23, 25, large=False)

    polish_decal_clusters(c, preserve_mats={"white", "pink", "blue", "glass"})
    return c


def draw_tobiishi_slab_34(
    c: MaterialCanvas,
    top_pts: list[tuple[float, float]],
    *,
    top_mat: str = "stone",
    rim_mat: str = "ibushi",
    top_t: int = 5,
    seed: int = 1,
) -> None:
    """Sculpt a flat-topped 3/4 Japanese garden stepping stone (*tobi-ishi*) with 2px chiseled side rim."""
    tmp = MaterialCanvas(c.w, c.h, {"m": [(40, 40, 50), (90, 90, 100)]})
    tmp.poly(top_pts, lambda _x, _y: ("m", 1))
    mask = {(x, y) for y in range(c.h) for x in range(c.w) if tmp.on(x, y)}
    xs = [x for x, _ in mask]
    x_min, w_span = min(xs), max(1, max(xs) - min(xs))

    # 2px chiseled stone thickness visible below front rim
    for x, y in sorted(mask, key=lambda p: p[1]):
        if (x, y + 1) not in mask:
            nx = (x - x_min) / float(w_span)
            c.P(x, y + 1, rim_mat, 3 if nx < 0.45 else 2)
            c.P(x, y + 2, rim_mat, 1 if nx < 0.60 else 0)

    nt = c.ramp_len(top_mat) - 1
    for x, y in mask:
        nx = (x - x_min) / float(w_span)
        _, ct = tex_cluster(x, y, top_mat, top_t, s=seed + 13, scale=2, amt=0.68)
        if (x, y + 1) not in mask and nx < 0.80:
            t = min(nt, top_t + 1 if (x // 3) % 2 == 0 else top_t)  # crisp stepped sunlit front bevel
        elif (x, y - 1) not in mask and nx > 0.35:
            t = max(2, top_t - 1)
        else:
            vein = -1 if ((x + y + seed) // 2) % 4 == 0 else 0
            t = ct + vein - (1 if nx > 0.68 else 0)
        c.P(x, y, top_mat, max(2, min(nt, t)))


def build_flora_tobiishi_steps(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-flora-tobiishi-steps (32x32, decal=True): Natural flat garden stepping stones surrounded by moss."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Soft emerald moss collars framing each stepping stone (leaving >=45% transparent ground!)
    for idx_m, (mx, my, mw, mh, mt) in enumerate((
        (4, 5, 13, 8, 3),
        (15, 11, 14, 9, 3),
        (4, 19, 14, 9, 3),
        (19, 22, 8, 5, 2),
    )):
        for dy in range(mh):
            for dx in range(mw):
                if mw >= 4 and mh >= 3 and dy in (0, mh - 1) and dx in (0, mw - 1):
                    continue
                _, ct = tex_cluster(mx + dx, my + dy, "moss", mt, s=51 + idx_m * 7, scale=2, amt=0.45)
                c.P(mx + dx, my + dy, "moss", max(1, min(5, ct)))
        stamp_pad(c, mx + 1, my, mw - 3, 2, "foliage", 4)
        c.HL(mx + 2, my + mh - 1, mw - 3, "moss", 1)

    # 2. Three staggered natural flat-topped 3/4 *Tobi-ishi* garden stepping stones along a curved stride
    # Upper-left stone
    draw_tobiishi_slab_34(
        c,
        [(5, 7), (10, 4), (16, 5), (17, 8), (13, 10), (6, 10)],
        top_mat="stone",
        rim_mat="ibushi",
        top_t=5,
        seed=11,
    )
    # Mid-right broad anchor stone (*garan-seki*)
    draw_tobiishi_slab_34(
        c,
        [(16, 13), (22, 10), (28, 12), (29, 16), (24, 18), (17, 17)],
        top_mat="flagstone",
        rim_mat="kawara",
        top_t=4,
        seed=22,
    )
    # Lower-left foreground stepping stone
    draw_tobiishi_slab_34(
        c,
        [(5, 22), (11, 19), (18, 20), (19, 24), (14, 26), (6, 25)],
        top_mat="stone",
        rim_mat="ibushi",
        top_t=5,
        seed=33,
    )
    # Companion small heel stone in lower-right moss tuft
    draw_tobiishi_slab_34(
        c,
        [(20, 23), (24, 22), (26, 24), (24, 26), (20, 25)],
        top_mat="ibushi",
        rim_mat="kawara",
        top_t=4,
        seed=44,
    )

    # Sunlit moss tufts & single scarlet momiji leaf resting beside middle stone
    c.R(6, 11, 3, 2, "moss", 5)
    c.R(16, 18, 3, 2, "foliage", 5)
    c.R(22, 16, 3, 2, "maple", 4)
    c.P(22, 16, "orange", 5)

    polish_decal_clusters(c)
    return c


def sculpt_moss_dome_34(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mat1: str, mat2: str, hi: int, seed: int) -> None:
    """Sculpt one plump rounded 3/4 silk-moss (*koke*) dome with deep inter-mound crease."""
    mask: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.88))))
        if span >= 1:
            for x in range(cx - span, cx + span + 1):
                mask.add((x, cy + dy))

    for x, y in mask:
        if (x, y + 1) not in mask and c.on(x, y + 1):
            g = c.get(x, y + 1)
            if g:
                c.P(x, y + 1, g[0], 0)

    n1, n2 = c.ramp_len(mat1) - 1, c.ramp_len(mat2) - 1
    for x, y in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = (x + seed) // 2, (y + seed) // 2
        use2 = h32(bx, by, seed + 29) % 3 == 0
        m = mat2 if use2 else mat1
        rmax = n2 if use2 else n1
        lit = -0.56 * nx - 0.78 * ny + ((h32(bx, by, seed + 5) % 3) - 1) * 0.14
        if (x, y + 1) not in mask and ny > 0.30:
            t = 1 if nx < 0.25 else 0
        elif lit > 0.38:
            t = min(rmax, hi)
        elif lit > 0.05:
            t = min(rmax, hi - 1)
        elif lit > -0.30:
            t = min(rmax, max(1, hi - 2))
        else:
            t = 1
        c.P(x, y, m, max(0, t))


def build_flora_koke_cushion_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-flora-koke-cushion-mat (32x32, decal=True): Lush rounded emerald moss mound carpet decal."""
    c = MaterialCanvas(32, 32, ramps)

    # 6 interlocking plump 3/4 Kyoto *sugi-goke* & *hai-goke* silk-moss cushions (back-to-front Y order, ~48% transparent!)
    domes = [
        (10, 8, 6, 4, "moss", "foliage", 5, 101),
        (21, 9, 6, 4, "foliage", "midori", 5, 102),
        (7, 16, 5, 4, "midori", "moss", 6, 103),
        (16, 15, 7, 5, "foliage", "green", 6, 104),
        (24, 18, 5, 4, "moss", "foliage", 4, 105),
        (12, 23, 6, 4, "moss", "green", 5, 106),
        (21, 24, 5, 3, "foliage", "moss", 4, 107),
    ]
    for cx, cy, rx, ry, m1, m2, hi, sd in domes:
        sculpt_moss_dome_34(c, cx, cy, rx, ry, mat1=m1, mat2=m2, hi=hi, seed=sd)

    # Nestled pale garden pebble & single fallen golden-crimson leaf for natural Kyoto moss-garden richness
    stamp_pad(c, 20, 12, 4, 3, "stone", 4)
    c.HL(20, 12, 3, "stone", 6)
    c.HL(21, 14, 3, "ibushi", 1)

    stamp_pad(c, 9, 19, 4, 2, "orange", 4)
    c.HL(9, 19, 2, "yellow", 5)

    polish_decal_clusters(c, preserve_mats={"yellow", "stone"})
    return c


def draw_bamboo_leaf_fan(c: MaterialCanvas, x: int, y: int, *, dry: bool = True, flip: bool = False) -> None:
    """Paint a 3-blade radiating lanceolate fallen bamboo leaf fan (2px-thick blades, zero 1px speckle)."""
    m_hi = "yellow" if dry else "midori"
    m_mid = "cha" if dry else "moss"
    m_lo = "wood" if dry else "foliage"
    t_hi, t_mid, t_lo = (4, 5, 2) if dry else (5, 3, 1)

    dx_dir = -1 if flip else 1
    # Blade 1: upper-angled lanceolate bamboo leaf (5x2)
    for k in range(5):
        px = x + k * dx_dir
        py = y - k // 2
        c.P(px, py, m_hi if k < 3 else m_mid, t_hi)
        c.P(px, py + 1, m_mid, max(1, t_mid - 1))
    # Blade 2: horizontal broad bamboo leaf (6x2)
    for k in range(6):
        px = x + k * dx_dir
        py = y + 1 + k // 4
        c.P(px, py, m_mid, t_mid)
        c.P(px, py + 1, m_lo, t_lo)


def build_flora_bamboo_leaf_drift(ramps: PaletteRamps) -> MaterialCanvas:
    """se-w06-flora-bamboo-leaf-drift (32x32, decal=True): Scattered tan-and-olive bamboo leaf litter decal."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Soft underlying bamboo-grove dry straw & olive humus beds (4 scattered islands, >=46% transparent!)
    for bx, by, bw, bh, bm, bt in (
        (4, 6, 10, 6, "cha", 3),
        (17, 5, 10, 6, "straw", 2),
        (9, 14, 14, 8, "cha", 2),
        (4, 21, 10, 6, "moss", 2),
        (18, 21, 10, 6, "cha", 3),
    ):
        stamp_pad(c, bx, by, bw, bh, bm, bt)

    # 2. Criss-crossing lanceolate tan, straw-gold & olive-green bamboo leaf fans
    fans = [
        (5, 7, True, False),
        (25, 7, False, True),
        (13, 10, True, False),
        (8, 15, False, False),
        (21, 15, True, True),
        (14, 18, True, False),
        (5, 23, True, False),
        (25, 23, False, True),
        (19, 25, True, False),
    ]
    for fx, fy, is_dry, is_flip in fans:
        draw_bamboo_leaf_fan(c, fx, fy, dry=is_dry, flip=is_flip)

    # 3. Fallen slender seasoned-green bamboo twig with distinct node joint across center drift (x=10..22, y=13..17)
    for k in range(12):
        tx = 10 + k
        ty = 13 + k // 3
        is_node = k in (4, 9)
        c.P(tx, ty, "yellow" if is_node else "midori", 5 if is_node else 6)
        c.P(tx, ty + 1, "cha" if is_node else "moss", 4 if is_node else 3)

    # Sunlit pale dry straw leaf highlights for crisp `dL >= 42` readability
    c.R(7, 7, 3, 2, "yellow", 5)
    c.R(15, 17, 3, 2, "cha", 7)
    c.R(20, 24, 3, 2, "straw", 5)

    polish_decal_clusters(c, preserve_mats={"yellow"})
    return c


BUILDERS = {
    "se-w06-flora-momiji-carpet": build_flora_momiji_carpet,
    "se-w06-water-sakura-puddle": build_water_sakura_puddle,
    "se-w06-flora-tobiishi-steps": build_flora_tobiishi_steps,
    "se-w06-flora-koke-cushion-mat": build_flora_koke_cushion_mat,
    "se-w06-flora-bamboo-leaf-drift": build_flora_bamboo_leaf_drift,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for sprite_id, fn in BUILDERS.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
