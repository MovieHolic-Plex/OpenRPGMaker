#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for hunter_gate micro-batch hg05_b17."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b17/pieces"
)


def paint_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mat: str,
    tones: tuple[int, int, int, int],
    *,
    tilt: float = 0.0,
    crease_bottom: tuple[str, int] | None = None,
) -> None:
    """Sculpt a 3D clay lobe lit from 45-deg top-left with open sunlit crown (sel-out).

    tones = (deep_shade, mid_shade, mid_lit, bright_crown) — contiguous 3-8px value zones,
    zero 1px random noise, and no dark outline around sunlit top-left edges.
    """
    t0, t1, t2, t3 = tones
    ca, sa = math.cos(tilt), math.sin(tilt)
    x0 = int(math.floor(cx - max(rx, ry) - 1))
    x1 = int(math.ceil(cx + max(rx, ry) + 1))
    y0 = int(math.floor(cy - max(rx, ry) - 1))
    y1 = int(math.ceil(cy + max(rx, ry) + 1))
    pts: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx0 = x + 0.5 - cx
            dy0 = y + 0.5 - cy
            ux = (dx0 * ca + dy0 * sa) / max(rx, 0.5)
            uy = (-dx0 * sa + dy0 * ca) / max(ry, 0.5)
            d2 = ux * ux + uy * uy
            if d2 <= 1.0:
                pts.add((x, y))
                # 45-deg top-left normal lighting with broad chunky planar thresholds
                nz = math.sqrt(max(0.0, 1.0 - d2))
                lit = (-0.62 * ux - 0.74 * uy) * 0.82 + nz * 0.36
                if lit >= 0.52:
                    t = t3
                elif lit >= 0.14:
                    t = t2
                elif lit >= -0.26:
                    t = t1
                else:
                    t = t0
                c.P(x, y, mat, t)
    if crease_bottom is not None:
        cm, ct = crease_bottom
        for (x, y) in pts:
            # Darken ONLY bottom/right overhanging rim (strict selective outlining)
            if (x, y + 1) not in pts and (y + 0.5 - cy) >= 0.15 * ry:
                c.P(x, y, cm, ct)
            elif (x + 1, y) not in pts and (x + 0.5 - cx) >= 0.35 * rx and (y + 0.5 - cy) >= -0.1 * ry:
                c.P(x, y, cm, ct)


def paint_stalk(
    c: MaterialCanvas,
    pts: list[tuple[int, int]],
    width: int,
    mat: str,
    t_lit: int,
    t_mid: int,
    t_shd: int,
) -> None:
    """Paint a chunky >=2-4px stalk/stem with distinct lit left and shaded right planes."""
    for (x, y) in pts:
        if width <= 2:
            c.P(x, y, mat, t_lit)
            c.P(x + 1, y, mat, t_shd)
        elif width == 3:
            c.P(x - 1, y, mat, t_lit)
            c.P(x, y, mat, t_mid)
            c.P(x + 1, y, mat, t_shd)
        else:
            c.P(x - 1, y, mat, t_lit)
            c.P(x, y, mat, t_lit)
            c.P(x + 1, y, mat, t_mid)
            c.P(x + 2, y, mat, t_shd)


def gen_lotus_stalk(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-flora-lotus-stalk (16x32, 1x2, formClass=A, decal=False).

    Broad 3/4 teal leaves supporting a glowing cyan-white dungeon lotus bud.
    """
    c = MaterialCanvas(16, 32, ramps)

    # Back-row 3/4 broad lotus pads (darker/cooler depth plane)
    paint_lobe(c, 5.0, 21.5, 4.2, 2.6, "foliage", (1, 2, 3, 4), tilt=-0.25, crease_bottom=("foliage", 0))
    paint_lobe(c, 11.2, 22.0, 4.0, 2.5, "foliage", (0, 1, 3, 4), tilt=0.25, crease_bottom=("foliage", 0))

    # Damp moss & dark marsh crown under the leaves
    paint_lobe(c, 8.0, 26.8, 5.6, 2.5, "foliage", (0, 1, 2, 3), crease_bottom=("foliage", 0))

    # Secondary side stem (2px chunky) + small unopened mana bud on right
    paint_stalk(c, [(10, 21), (10, 20), (11, 19), (11, 18), (11, 17)], 2, "teal", 3, 2, 1)

    # Main 3px central lotus stalk rising from leaf rosette
    paint_stalk(
        c,
        [(7, 23), (7, 22), (7, 21), (7, 20), (7, 19), (7, 18), (7, 17), (7, 16), (7, 15), (7, 14)],
        3,
        "foliage",
        4,
        3,
        1,
    )
    # Deep occlusion under-bud collar on stalk
    c.R(6, 13, 3, 2, "teal", 1)
    c.P(8, 14, "foliage", 0)

    # Front-left broad 3/4 teal lotus pad (tilted 3/4 top plane + curled lip + deep notch)
    paint_lobe(c, 4.6, 25.2, 4.4, 2.9, "teal", (1, 2, 3, 4), tilt=0.2, crease_bottom=("foliage", 0))
    # Bright 3/4 top-left leaf plane & central vein crease
    c.R(2, 23, 3, 2, "teal", 4)
    c.P(3, 23, "teal", 5)
    c.P(5, 25, "foliage", 1)
    c.P(6, 26, "foliage", 0)

    # Front-right broad 3/4 teal lotus pad overlapping base
    paint_lobe(c, 11.2, 25.8, 4.3, 2.8, "teal", (0, 1, 3, 4), tilt=-0.22, crease_bottom=("foliage", 0))
    c.R(9, 24, 3, 2, "teal", 3)
    c.P(9, 24, "teal", 4)

    # Front-center low curled bract leaf tying rosette together
    paint_lobe(c, 7.8, 27.3, 3.3, 2.1, "teal", (0, 2, 3, 4), crease_bottom=("foliage", 0))
    c.R(6, 26, 3, 1, "teal", 4)
    # Inter-leaf deep shadow pockets
    c.P(7, 24, "foliage", 0)
    c.P(8, 25, "foliage", 0)

    # Side miniature cyan bud (chunky 3x4px at x=11..13, y=14..17)
    c.R(11, 14, 3, 3, "glass", 4)
    c.R(11, 14, 2, 2, "glass", 6)
    c.P(11, 13, "coolwhite", 5)
    c.R(11, 16, 3, 2, "teal", 2)
    c.P(13, 16, "teal", 0)

    # Main glowing cyan-white dungeon lotus bud (y=3..13, x=3..12)
    # Sculpted from 5 overlapping 3D petals + teal calyx sepals (mid-cyan sel-out on sunlit top!)
    paint_lobe(c, 5.5, 8.2, 2.6, 3.8, "glass", (2, 3, 4, 5), tilt=-0.22)
    paint_lobe(c, 9.6, 8.5, 2.6, 3.8, "blue", (2, 3, 4, 5), tilt=0.22, crease_bottom=("blue", 1))
    paint_lobe(c, 7.5, 7.2, 2.8, 4.4, "glass", (3, 4, 5, 5))
    # Luminous interior core cluster (inset 1px from sunlit rim so silhouette reads on any ground)
    c.R(6, 5, 3, 4, "coolwhite", 4)
    c.R(6, 5, 2, 3, "white", 6)
    c.P(7, 4, "coolwhite", 5)
    c.P(7, 3, "glass", 5)
    c.R(8, 6, 2, 3, "glass", 6)
    # Petal overlap seam shadows giving 3D layered volume
    c.VL(5, 8, 3, "glass", 3)
    c.VL(9, 7, 4, "blue", 3)
    c.P(10, 10, "blue", 2)

    # Cupped teal calyx sepals cradling the lotus bud base (y=10..13)
    c.R(4, 11, 3, 2, "teal", 3)
    c.P(4, 10, "teal", 4)
    c.R(8, 11, 4, 2, "teal", 2)
    c.P(11, 11, "teal", 1)
    c.R(5, 12, 5, 2, "teal", 1)
    c.R(6, 12, 2, 1, "teal", 3)
    c.P(9, 13, "foliage", 0)

    # 2px grounded contact shadow beneath non-decal flora base
    c.foot_shadow(3, 29, 10, h=2, mat="ink", t=0)
    return c


def gen_silver_herb(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-flora-silver-herb (32x16, 2x1, formClass=B, decal=False).

    Low 3/4 cluster of broad coolwhite-and-mint medicinal leaves on dark loam.
    """
    c = MaterialCanvas(32, 16, ramps)

    # Multi-lobed dark forest loam & damp moss bed (y=8..14, x=2..29)
    paint_lobe(c, 9.5, 11.5, 7.2, 2.8, "darkwood", (1, 1, 2, 3), crease_bottom=("darkwood", 0))
    paint_lobe(c, 21.0, 11.8, 7.5, 2.6, "soil", (0, 1, 2, 2), crease_bottom=("darkwood", 0))
    paint_lobe(c, 15.5, 12.2, 6.5, 2.4, "moss", (0, 1, 2, 3), crease_bottom=("foliage", 0))
    # Contiguous loam/moss clods (3-5px clusters)
    c.R(4, 11, 4, 2, "soil", 1)
    c.R(24, 11, 4, 2, "moss", 1)

    # Back-row silver-mint leaves (depth plane)
    paint_lobe(c, 7.5, 6.2, 4.2, 2.5, "teal", (2, 3, 4, 5), tilt=-0.25)
    paint_lobe(c, 15.0, 5.5, 4.5, 2.6, "moss", (2, 3, 4, 5), tilt=0.1)
    paint_lobe(c, 23.0, 6.5, 4.2, 2.4, "teal", (1, 2, 3, 4), tilt=0.28, crease_bottom=("teal", 0))

    # Deep inter-lobe occlusion core before layering upper silver rosettes
    c.R(8, 7, 7, 3, "teal", 0)
    c.R(19, 8, 6, 3, "foliage", 0)

    # Left-center primary silver herb rosette (4 broad sculpted 3/4 leaves)
    paint_lobe(c, 6.2, 7.4, 4.4, 2.5, "coolwhite", (1, 2, 3, 4), tilt=0.22, crease_bottom=("teal", 1))
    c.R(5, 6, 3, 2, "coolwhite", 5)
    c.R(6, 7, 2, 1, "white", 6)
    c.R(6, 8, 3, 1, "teal", 4)  # mint midrib sheen

    # Top-center broad upright medicinal blade
    paint_lobe(c, 11.8, 4.8, 3.6, 2.6, "coolwhite", (1, 2, 3, 4), crease_bottom=("teal", 1))
    c.R(10, 4, 3, 2, "coolwhite", 5)
    c.R(11, 4, 2, 1, "white", 6)
    c.R(11, 5, 2, 2, "teal", 4)

    # Front-left-center broad silver-mint leaf overhanging loam
    paint_lobe(c, 10.2, 9.8, 4.6, 2.6, "coolwhite", (1, 2, 4, 5), tilt=-0.12, crease_bottom=("teal", 0))
    c.R(8, 8, 4, 2, "coolwhite", 5)
    c.R(9, 10, 3, 1, "teal", 4)

    # Mid-bridge mint leaf connecting left & right crowns asymmetrically
    paint_lobe(c, 16.4, 8.8, 3.8, 2.4, "teal", (1, 3, 4, 5), tilt=0.18, crease_bottom=("foliage", 0))
    c.R(15, 7, 3, 2, "coolwhite", 4)

    # Right secondary rosette (3 broad leaves + shaded right overhang)
    paint_lobe(c, 20.8, 6.2, 3.8, 2.3, "coolwhite", (1, 2, 3, 4), tilt=-0.18, crease_bottom=("teal", 1))
    c.R(19, 6, 3, 2, "coolwhite", 5)
    paint_lobe(c, 25.8, 8.8, 4.2, 2.5, "coolwhite", (1, 2, 3, 4), tilt=0.24, crease_bottom=("teal", 0))
    c.R(24, 8, 3, 1, "teal", 4)
    paint_lobe(c, 21.5, 10.2, 4.2, 2.3, "teal", (0, 2, 3, 4), crease_bottom=("foliage", 0))
    c.R(20, 9, 3, 2, "coolwhite", 4)

    # Glowing mana dew / awakening flower buds nestled in both rosette hearts (chunky 2x3px)
    c.R(11, 6, 2, 2, "glass", 6)
    c.P(12, 7, "blue", 4)
    c.P(10, 7, "teal", 1)
    c.R(21, 7, 2, 2, "glass", 5)
    c.P(21, 7, "glass", 6)

    # Grounded 2px contact shadow beneath loam bed
    c.foot_shadow(3, 14, 26, h=2, mat="ink", t=0)
    return c


def gen_mana_bud(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-sprout-mana-bud (16x16, 1x1, formClass=C, decal=True).

    Walkable 3/4 chunky twin-leaf cyan-green forest sprout on dark moss.
    No foot_shadow (walkable decal).
    """
    c = MaterialCanvas(16, 16, ramps)

    # 3-lobed walkable dark moss cushion (no dark ring on top-left, soft bottom-right crevice)
    paint_lobe(c, 5.5, 11.8, 3.6, 2.2, "moss", (1, 2, 3, 3), crease_bottom=("foliage", 0))
    paint_lobe(c, 10.4, 12.0, 3.6, 2.2, "foliage", (0, 1, 2, 3), crease_bottom=("foliage", 0))
    paint_lobe(c, 8.0, 12.6, 4.0, 2.0, "moss", (0, 1, 2, 3), crease_bottom=("foliage", 0))
    # Deep soil/moss root pocket where sprout emerges
    c.R(6, 10, 4, 2, "foliage", 0)

    # Chunky 3px stem (lit left, mid center, shaded right)
    paint_stalk(c, [(8, 11), (8, 10), (8, 9), (8, 8), (8, 7)], 3, "foliage", 5, 3, 1)

    # Left broad 3/4 sunlit cyan-green leaf (x=2..7, y=4..8, open bright top-left edge)
    paint_lobe(c, 4.6, 6.2, 3.3, 2.3, "teal", (2, 3, 4, 5), tilt=0.25, crease_bottom=("foliage", 1))
    c.R(2, 5, 3, 2, "teal", 5)
    c.R(4, 6, 3, 2, "foliage", 5)
    c.R(3, 8, 4, 1, "foliage", 2)

    # Right broad 3/4 cyan-green leaf (x=9..14, y=5..9, shaded lower-right curl)
    paint_lobe(c, 11.4, 7.0, 3.3, 2.3, "foliage", (1, 3, 4, 5), tilt=-0.25, crease_bottom=("foliage", 0))
    c.R(10, 5, 3, 2, "teal", 4)
    c.R(11, 7, 3, 2, "foliage", 3)
    c.R(11, 9, 3, 1, "foliage", 0)

    # Glowing chunky 3x4px central mana pearl bud nestled between twin leaves
    c.R(7, 3, 3, 4, "glass", 4)
    c.R(7, 4, 2, 2, "coolwhite", 5)
    c.P(7, 4, "white", 6)
    c.P(8, 3, "glass", 5)
    c.P(9, 5, "blue", 3)
    c.R(7, 6, 3, 1, "teal", 3)
    c.P(9, 6, "teal", 1)

    return c


def paint_mushroom(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    stalk_h: int,
    stalk_w: int,
    kind: str,
) -> None:
    """Sculpt one chunky 3/4 glowing cyan or blue mushroom with >=2-4px stalk & 3/4 cap plane."""
    # Ground crevice on moss where stalk roots in
    c.R(cx - stalk_w // 2, cy + stalk_h, stalk_w + 1, 1, "foliage", 0)

    # Chunky 2-4px stalk (coolwhite/glass lit left, blue/tile shaded right)
    sx = cx - (stalk_w - 1) // 2
    for dy in range(1, stalk_h + 1):
        y = cy + dy
        for dx in range(stalk_w):
            if dx == 0:
                mat, t = ("coolwhite", 4) if dy > 1 else ("glass", 3)
            elif dx == stalk_w - 1:
                mat, t = ("tile", 2) if dy > 1 else ("navy", 1)
            else:
                mat, t = ("coolwhite", 3) if dy > 1 else ("tile", 3)
            c.P(sx + dx, y, mat, t)

    # 3/4 mushroom cap with broad top plane & selective outlining (no dark rim on sunlit top-left!)
    if kind == "cyan":
        paint_lobe(c, float(cx), float(cy), float(rx), float(ry), "teal", (1, 3, 4, 5), crease_bottom=("teal", 0))
        # Luminous cyan top-left crown & 2-3px bioluminescent spots
        c.R(cx - max(1, rx - 2), cy - max(1, ry - 1), max(2, rx - 1), max(2, ry - 1), "glass", 5)
        c.R(cx - max(1, rx - 2), cy - max(1, ry - 1), 2, 2, "coolwhite", 5)
        if rx >= 4:
            c.R(cx + 1, cy, 2, 2, "glass", 6)
    else:
        paint_lobe(c, float(cx), float(cy), float(rx), float(ry), "blue", (1, 3, 4, 5), crease_bottom=("navy", 0))
        # Luminous azure-cyan spots on sapphire cap top plane
        c.R(cx - max(1, rx - 2), cy - max(1, ry - 1), max(2, rx - 1), 2, "blue", 5)
        c.R(cx - max(1, rx - 2), cy - max(1, ry - 1), 2, 1, "glass", 6)
        if rx >= 4:
            c.R(cx + 1, cy - 1, 2, 2, "glass", 5)


def gen_fairy_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """hg-w05-fungi-fairy-ring (48x48, 3x3, formClass=C, decal=True).

    Walkable 3/4 elliptical ring of chunky cyan-and-blue glowing mushroom caps around mossy turf.
    No foot_shadow (walkable decal).
    """
    c = MaterialCanvas(48, 48, ramps)

    # 1. Cohesive walkable mossy turf sanctuary (foreshortened 3/4 ellipse around (24, 25))
    # Overlapping multi-lobed turf pads fuse inner glade & outer mycelial bed without moat gaps
    inner_pads = [
        (24.0, 25.0, 16.5, 11.8, "foliage", (0, 1, 2, 2)),
        (17.5, 22.5, 8.0, 5.5, "moss", (1, 1, 2, 3)),
        (29.5, 26.5, 8.2, 5.5, "foliage", (0, 1, 2, 3)),
        (23.5, 20.5, 8.0, 5.0, "moss", (1, 2, 2, 3)),
        (24.5, 29.5, 8.5, 5.2, "foliage", (0, 1, 1, 2)),
    ]
    for (px, py, rx, ry, mat, tones) in inner_pads:
        paint_lobe(c, px, py, rx, ry, mat, tones)

    # 2. Outer irregular 3/4 mossy mycelial ring pads (10 clumped turf lobes along 3/4 ellipse)
    ring_turf = [
        (23.5, 11.5, 6.5, 3.4, "moss", (1, 2, 2, 3)),
        (13.5, 14.0, 6.2, 3.6, "foliage", (0, 1, 2, 3)),
        (34.5, 14.5, 6.2, 3.6, "foliage", (0, 1, 2, 3)),
        (8.0, 21.5, 5.4, 4.2, "moss", (1, 1, 2, 3)),
        (39.5, 22.0, 5.5, 4.2, "foliage", (0, 1, 2, 2)),
        (8.5, 30.5, 5.8, 4.2, "foliage", (0, 1, 2, 3)),
        (39.0, 31.0, 5.8, 4.2, "moss", (0, 1, 2, 3)),
        (15.0, 37.5, 6.5, 3.8, "moss", (0, 1, 2, 3)),
        (33.0, 38.0, 6.5, 3.8, "foliage", (0, 1, 2, 2)),
        (24.0, 40.0, 7.2, 3.6, "foliage", (0, 1, 2, 3)),
    ]
    for (px, py, rx, ry, mat, tones) in ring_turf:
        paint_lobe(c, px, py, rx, ry, mat, tones, crease_bottom=("foliage", 0))

    # Break turf interior with 3px tex_cluster organic variation + flat mana-lichen pads in center
    for y in range(9, 43):
        for x in range(4, 45):
            g = c.get(x, y)
            if g is not None and g[0] in ("foliage", "moss"):
                m2, t2 = tex_cluster(x, y, g[0], g[1], s=17, scale=3, amt=0.34)
                c.P(x, y, m2, max(0, min(3, t2)))

    # Subtle walkable mana-moss resonance patches inside the turf ring (chunky 3-4px clusters)
    c.R(20, 23, 3, 2, "teal", 2)
    c.R(21, 23, 2, 1, "teal", 3)
    c.R(27, 26, 3, 2, "teal", 1)
    c.R(27, 26, 2, 1, "teal", 2)
    c.R(23, 27, 2, 2, "moss", 3)

    # 3. Paint mushrooms back-to-front (painter's order by y) along the foreshortened 3/4 ring!
    # Format: (cx, cy, rx, ry, stalk_h, stalk_w, kind)
    mushrooms = [
        # Back-north arc (showing clear 3-4px vertical stalks beneath 3/4 caps)
        (22, 9, 4, 3, 4, 3, "cyan"),
        (26, 10, 3, 2, 3, 2, "blue"),
        # Back-northwest cluster
        (13, 12, 4, 3, 4, 3, "blue"),
        (17, 13, 2, 2, 2, 2, "cyan"),
        # Back-northeast cluster
        (34, 12, 4, 3, 4, 3, "cyan"),
        (38, 14, 3, 2, 3, 2, "blue"),
        # West & East flank clusters
        (7, 19, 4, 3, 3, 3, "cyan"),
        (10, 22, 3, 2, 2, 2, "blue"),
        (41, 20, 4, 3, 3, 3, "blue"),
        (38, 23, 3, 2, 2, 2, "cyan"),
        # Southwest & Southeast mid-front clusters
        (8, 29, 3, 2, 2, 2, "blue"),
        (11, 31, 5, 3, 3, 3, "cyan"),
        (40, 29, 3, 2, 2, 2, "cyan"),
        (37, 32, 4, 3, 3, 3, "blue"),
        # Front-south foreground arc (broad 3/4 top planes overlapping short sturdy stalks)
        (17, 36, 4, 3, 3, 3, "blue"),
        (21, 38, 3, 2, 2, 2, "cyan"),
        (30, 37, 5, 3, 3, 3, "cyan"),
        (26, 39, 3, 2, 2, 2, "blue"),
    ]
    for m in sorted(mushrooms, key=lambda item: item[1]):
        paint_mushroom(c, *m)

    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "hg-w05-flora-lotus-stalk": gen_lotus_stalk,
        "hg-w05-flora-silver-herb": gen_silver_herb,
        "hg-w05-sprout-mana-bud": gen_mana_bud,
        "hg-w05-fungi-fairy-ring": gen_fairy_ring,
    }
    for sprite_id, builder in targets.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
