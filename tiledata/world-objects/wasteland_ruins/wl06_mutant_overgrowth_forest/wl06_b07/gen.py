"""OPRN v5 + Derek Yu v3.1 generator for wasteland_ruins micro-batch wl06_b07.

Target (1 sprite):
  - wl-w06-arch-overpass-roots (96x80 px = 6x5 tiles, formClass=A, decal=False):
    Two 3/4 mutant trees fused over a broken 3/4 concrete highway beam to form
    a walkable overgrown ruin archway.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/wasteland-ruins.json"
)
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def paint_tube_segment(
    c: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    mat: str,
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    crevice_t: int = 0,
) -> None:
    """Sculpt a chunky 3D root/bough tube (>=3-7px thick) lit from 45-deg top-left."""
    sampled: list[tuple[float, float, float]] = []
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
        for k in range(steps + 1):
            u = k / steps
            sampled.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u))

    best: dict[tuple[int, int], tuple[float, float, float]] = {}
    for cx, cy, rad in sampled:
        ri = int(math.ceil(rad)) + 1
        for py in range(int(cy) - ri, int(cy) + ri + 1):
            for px in range(int(cx) - ri, int(cx) + ri + 1):
                if not (0 <= px < c.w and 0 <= py < c.h):
                    continue
                dx = (px + 0.5 - cx) / max(0.6, rad)
                dy = (py + 0.5 - cy) / max(0.6, rad)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    prev = best.get((px, py))
                    if prev is None or d2 < prev[2]:
                        best[(px, py)] = (dx, dy, d2)

    for (px, py), (dx, dy, _d2) in best.items():
        ndot = -0.68 * dx - 0.73 * dy
        # Chunky 3x4px bark ridge blocks (zero 1px noise)
        bark_band = (h32(px // 3, py // 4, 17) % 3) - 1
        ndot_b = ndot + bark_band * 0.14
        if ndot_b > 0.34:
            t = lit_t
        elif ndot_b > -0.14:
            t = mid_t
        elif ndot_b > -0.56:
            t = shd_t
        else:
            t = crevice_t
        is_br_edge = ((px + 1, py) not in best) or ((px, py + 1) not in best)
        is_tl_edge = ((px - 1, py) not in best) or ((px, py - 1) not in best)
        if is_br_edge and not is_tl_edge:
            t = min(t, crevice_t if dy > 0.22 else shd_t)
        c.P(px, py, mat, t)


def paint_leaf_cluster_lobe(
    c: MaterialCanvas,
    sub_spheres: list[tuple[float, float, float]],
    mat: str,
    *,
    tones: tuple[int, int, int, int],
    highlight_mat: str | None = None,
    highlight_t: int = 4,
    seed: int = 7,
) -> None:
    """Sculpt a keyaki-style bumpy scalloped 3/4 leaf cluster mass with open top-left sel-out.

    Each lobe is built from 5-8 overlapping sub-spheres of varying radii so the outer
    silhouette has organic leafy notches and each sub-sphere casts internal 3D clay
    normal shading + inter-sub-lobe shadow pockets (zero smooth horizontal banding!).
    """
    t_deep, t_shd, t_mid, t_lit = tones
    # Compute lobe bounding center for global 45-deg top-left normal bias
    mean_x = sum(s[0] for s in sub_spheres) / len(sub_spheres)
    mean_y = sum(s[1] for s in sub_spheres) / len(sub_spheres)
    span_x = max(5.0, max(abs(s[0] - mean_x) + s[2] for s in sub_spheres))
    span_y = max(4.0, max(abs(s[1] - mean_y) + s[2] for s in sub_spheres))

    # Track foreground sub-sphere index & local normal at each pixel
    pts: dict[tuple[int, int], tuple[int, float, float, float]] = {}
    for k, (sx, sy, sr) in enumerate(sub_spheres):
        ri = int(math.ceil(sr)) + 1
        for py in range(int(sy) - ri, int(sy) + ri + 1):
            for px in range(int(sx) - ri, int(sx) + ri + 1):
                if not (0 <= px < c.w and 0 <= py < c.h):
                    continue
                dx = (px + 0.5 - sx) / max(1.0, sr)
                dy = (py + 0.5 - sy) / max(1.0, sr)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    pts[(px, py)] = (k, dx, dy, d2)

    # Pass 1: combine global lobe volume + local sub-clump normal + 2x2px leaf block offset
    for (px, py), (k, ldx, ldy, d2) in pts.items():
        gdx = (px + 0.5 - mean_x) / span_x
        gdy = (py + 0.5 - mean_y) / span_y
        nz = math.sqrt(max(0.0, 1.0 - d2))
        global_lit = -0.58 * gdx - 0.78 * gdy
        local_lit = (-0.62 * ldx - 0.74 * ldy) * 0.52 + nz * 0.25
        # 2x2px chunky leaf tuft perturbation (never 1px salt-and-pepper)
        tuft = ((h32(px // 2, py // 2, seed + k * 11) % 5) - 2) * 0.08
        v = global_lit * 0.62 + local_lit * 0.52 + tuft
        if v > 0.36:
            c.P(px, py, mat, t_lit)
        elif v > 0.02:
            c.P(px, py, mat, t_mid)
        elif v > -0.34:
            c.P(px, py, mat, t_shd)
        else:
            c.P(px, py, mat, t_deep)

    # Pass 2: crisp inter-clump overlap crevices (2px chunky leaf-layer undercuts)
    for (px, py), (k, _ldx, ldy, d2) in pts.items():
        up = pts.get((px, py - 1))
        lf = pts.get((px - 1, py))
        if up is not None and up[0] < k and d2 > 0.52 and ldy < -0.15:
            c.P(px, py - 1, mat, t_deep)
        elif lf is not None and lf[0] < k and d2 > 0.58 and ldy < 0.2:
            g = c.get(px - 1, py)
            if g is not None:
                c.P(px - 1, py, mat, min(g[1], t_shd))

    # Pass 3: sunlit crown leaf-tuft highlights (contiguous 3-5px leaf clusters on upper-left clumps)
    if highlight_mat is not None:
        for sx, sy, sr in sub_spheres[:3]:
            if sx <= mean_x + 2 and sy <= mean_y + 1 and sr >= 4.0:
                hx = int(round(sx - sr * 0.32))
                hy = int(round(sy - sr * 0.36))
                for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (-1, 1)):
                    if (hx + dx, hy + dy) in pts:
                        c.P(hx + dx, hy + dy, highlight_mat, highlight_t)

    # Pass 4: Derek Yu selective outlining — dark sel-out ONLY on shaded bottom/right edges!
    for px, py in pts:
        up_out = (px, py - 1) not in pts
        lf_out = (px - 1, py) not in pts
        dn_out = (px, py + 1) not in pts
        rt_out = (px + 1, py) not in pts
        if dn_out and not up_out:
            c.P(px, py, mat, t_deep)
        elif rt_out and not up_out and not lf_out:
            g = c.get(px, py)
            if g is not None:
                c.P(px, py, mat, min(g[1], t_shd))


def paint_concrete_block34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "concrete",
    seed: int = 1,
) -> None:
    """Chunky 3/4 broken concrete rubble block with clear lit top plane + bevel + shaded front."""
    c.box3(x, y, w, top_h, front_h, mat, tt=4, ft=2, back=False, edge=True, grain=True, seed=seed)
    c.HL(x + 1, y, max(1, w - 2), mat, 3)  # open sunlit top-back edge
    c.HL(x, y + top_h + front_h - 1, w, mat, 0)  # grounded bottom rim


def paint_shelf_fungus(c: MaterialCanvas, cx: int, cy: int, rx: int) -> None:
    """Chunky 3/4 amber mutant bracket fungus shelf (bright top plane + dark gill underside)."""
    w = rx * 2 + 1
    c.HL(cx - rx + 1, cy - 1, max(2, w - 2), "cha", 7)
    c.HL(cx - rx, cy, w, "cha", 6)
    c.HL(cx - rx, cy + 1, w, "aka", 4)
    c.HL(cx - rx + 1, cy + 2, max(2, w - 2), "aka", 1)


def draw_highway_beam(c: MaterialCanvas) -> None:
    """Draw broken 3/4 concrete highway overpass beam spanning x=9..87, y=21..40.

    Features ~48% 3/4 top deck plane (concrete parapet curb + weathered asphalt roadbed +
    yellow highway dashed lane markings + crisp front concrete bevel) and shaded box-girder
    front elevation with a cracked central joint at x=47..50.
    """
    sections = (
        (12, 21, 36),  # left highway span: x=12..47, y=21..39
        (50, 22, 35),  # sagged right highway span: x=50..84, y=22..40
    )
    for sx, sy, sw in sections:
        # Back concrete jersey curb (2px 3/4 top strip)
        c.F(sx, sy, sw, 2, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "concrete", 4, s=13, scale=4, amt=0.30))
        c.HL(sx + 1, sy, sw - 2, "concrete", 5)

        # Asphalt/tarmac 3/4 roadbed top plane (6px deep: sy+2 .. sy+7)
        c.F(sx, sy + 2, sw, 6, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "asphalt", 3, s=21, scale=4, amt=0.32))
        c.HL(sx, sy + 2, sw, "asphalt", 2)

        # Faded yellow highway dashed centerline clusters (5x2px contiguous dashes)
        for dx in range(5, sw - 6, 10):
            c.R(sx + dx, sy + 4, 5, 2, "yellow", 4)
            c.HL(sx + dx, sy + 4, 4, "yellow", 5)

        # Front raised concrete curb (2px top + 1px bright bevel at sy+9)
        c.F(sx, sy + 8, sw, 2, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "concrete", 4, s=31, scale=3, amt=0.26))
        c.HL(sx, sy + 9, sw, "concrete", 5)

        # Shaded vertical box-girder front face (sy+10 .. sy+18, 9px tall)
        c.HL(sx, sy + 10, sw, "concrete", 1)  # 1px lip shadow
        c.F(sx, sy + 11, sw, 7, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "concrete", 2, s=43, scale=4, amt=0.30))
        # Recessed girder web channel
        c.F(sx + 2, sy + 13, sw - 4, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 1, s=57, scale=3, amt=0.28))
        c.HL(sx + 2, sy + 13, sw - 4, "stone", 0)
        c.HL(sx + 2, sy + 16, sw - 4, "concrete", 3)
        # Deep soffit underside shadow
        c.HL(sx, sy + 18, sw, "stone", 0)
        c.HL(sx + 2, sy + 19, sw - 4, "ink", 1)

    # Stepped broken concrete end-caps + protruding 2px thick rusted rebar rods
    c.R(9, 24, 3, 12, "stone", 2)
    c.R(10, 22, 3, 7, "concrete", 4)
    c.R(6, 26, 4, 2, "cha", 4)
    c.HL(6, 26, 3, "cha", 6)
    c.R(7, 32, 4, 2, "steel", 3)
    c.HL(7, 32, 3, "steel", 5)

    c.R(84, 24, 3, 13, "stone", 1)
    c.R(84, 23, 2, 7, "concrete", 3)
    c.R(86, 27, 4, 2, "cha", 3)
    c.HL(86, 27, 3, "cha", 5)
    c.R(85, 34, 5, 2, "steel", 2)
    c.HL(85, 34, 4, "steel", 4)

    # Central fracture gap (x=47..50) + stretched 2px steel/rust rebar bars
    c.R(47, 21, 4, 18, "stone", 0)
    c.VL(47, 22, 16, "concrete", 1)
    c.VL(50, 23, 16, "concrete", 3)
    c.R(46, 26, 6, 2, "cha", 5)
    c.HL(46, 27, 6, "cha", 2)
    c.R(46, 33, 6, 2, "steel", 4)
    c.HL(46, 34, 6, "steel", 1)

    # Weathering spall & rust streaks on girder front face
    for cx, cy in ((27, 32), (62, 33), (73, 33)):
        c.R(cx, cy, 2, 5, "cha", 2)
        c.VL(cx, cy, 3, "cha", 4)


def build_arch_overpass_roots() -> MaterialCanvas:
    c = MaterialCanvas(96, 80, RAMPS)

    # ── 1. Grounded Broken Concrete Pier Footings (Left & Right Bases) ──
    paint_concrete_block34(c, 5, 66, 13, 5, 5, mat="concrete", seed=3)
    paint_concrete_block34(c, 19, 68, 11, 4, 4, mat="stone", seed=9)
    paint_concrete_block34(c, 77, 66, 13, 5, 5, mat="concrete", seed=15)
    paint_concrete_block34(c, 66, 69, 11, 4, 4, mat="stone", seed=21)
    # Bent 2px rusted rebar sticking out of right base slab
    c.R(88, 69, 4, 2, "cha", 4)
    c.HL(88, 69, 3, "cha", 6)

    # ── 2. Deep Background Foliage Pocket Behind Fused Boughs (Eliminates Pinhole Gaps) ──
    paint_leaf_cluster_lobe(
        c,
        [(23, 17, 8.5), (32, 17, 7.5), (42, 16, 7.5), (53, 16, 7.5), (64, 17, 7.5), (74, 18, 8.5)],
        "midori", tones=(0, 1, 2, 3), seed=3,
    )

    # ── 3. Broken 3/4 Concrete Highway Overpass Girder (y=21..40) ──
    draw_highway_beam(c)

    # ── 4. Two Asymmetric Gnarled Mutant Trees & Fused Archway Roots ──
    # Left mutant tree trunk + splayed buttress roots swallowing concrete pier
    paint_tube_segment(
        c,
        [(17, 17, 4.4), (18, 32, 5.3), (19, 48, 5.9), (18, 63, 6.5), (17, 73, 7.0)],
        "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(16, 54, 3.5), (12, 63, 3.2), (9, 71, 2.8), (7, 75, 2.3)],
        "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(21, 52, 3.8), (24, 61, 3.5), (27, 70, 3.0), (29, 75, 2.3)],
        "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    # Left arched root rib curving smoothly into the archway soffit
    paint_tube_segment(
        c,
        [(20, 50, 3.9), (25, 43, 3.4), (32, 39, 2.9), (42, 38, 2.4)],
        "wood", lit_t=4, mid_t=2, shd_t=1, crevice_t=0,
    )

    # Right mutant tree trunk + deadwood snag spur + splayed buttress roots
    paint_tube_segment(
        c,
        [(78, 19, 4.3), (77, 34, 5.3), (76, 49, 5.8), (77, 63, 6.4), (78, 73, 7.0)],
        "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    # Gnarled bleached-bark snag branch jutting right (asymmetric wasteland silhouette!)
    paint_tube_segment(
        c,
        [(80, 37, 2.8), (86, 34, 2.3), (91, 30, 1.8)],
        "cedar", lit_t=6, mid_t=4, shd_t=2, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(74, 52, 3.8), (71, 61, 3.4), (68, 70, 2.9), (66, 75, 2.3)],
        "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(79, 55, 3.4), (83, 64, 3.1), (86, 71, 2.8), (88, 75, 2.3)],
        "wood", lit_t=4, mid_t=3, shd_t=1, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(75, 50, 3.9), (70, 43, 3.4), (63, 39, 2.9), (54, 38, 2.4)],
        "darkwood", lit_t=4, mid_t=2, shd_t=1, crevice_t=0,
    )

    # Overhead FUSED Living Bough Arch + Central Knot Clamping Broken Highway Girder
    paint_tube_segment(
        c,
        [(19, 23, 4.3), (31, 17, 3.9), (44, 15, 3.8), (53, 15, 3.8), (66, 18, 3.9), (77, 24, 4.2)],
        "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    # Central fused root knot wrapping right over the highway fracture (no pinhole gap!)
    paint_tube_segment(
        c,
        [(44, 15, 3.5), (47, 22, 3.6), (48, 30, 3.4), (45, 37, 2.6), (40, 39, 2.1)],
        "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(52, 16, 3.3), (50, 23, 3.2), (50, 31, 3.0), (53, 37, 2.5), (58, 39, 2.1)],
        "wood", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    # Side root tendons clamping the left & right highway deck shoulders
    paint_tube_segment(
        c,
        [(19, 26, 3.2), (23, 30, 2.7), (24, 36, 2.4), (22, 41, 2.0)],
        "cedar", lit_t=5, mid_t=3, shd_t=1, crevice_t=0,
    )
    paint_tube_segment(
        c,
        [(77, 26, 3.2), (72, 30, 2.7), (71, 36, 2.4), (73, 41, 2.0)],
        "wood", lit_t=4, mid_t=3, shd_t=1, crevice_t=0,
    )

    # ── 5. Moss Mats & Hanging Vine Tendrils Along Overpass Deck ──
    paint_leaf_cluster_lobe(
        c,
        [(32, 22, 3.2), (36, 22, 3.5), (39, 23, 2.8)],
        "moss", tones=(1, 2, 4, 5), seed=19,
    )
    paint_leaf_cluster_lobe(
        c,
        [(59, 23, 3.0), (63, 23, 3.4), (66, 24, 2.8)],
        "midori", tones=(1, 3, 4, 6), seed=23,
    )
    for vx, vy, vh in ((30, 40, 6), (33, 39, 4), (63, 39, 5), (66, 40, 6)):
        c.R(vx, vy, 2, vh, "midori", 3)
        c.VL(vx, vy, vh - 1, "midori", 5)
        c.VL(vx + 1, vy + 1, vh - 1, "midori", 1)

    # ── 6. Multi-Lobed Clustered 3/4 Mutant Canopies (8 Scalloped Bumpy Leaf Masses) ──
    # Lobe 1: Left lower-outer overhanging foliage mass
    paint_leaf_cluster_lobe(
        c,
        [(8, 27, 5.5), (13, 24, 6.5), (18, 27, 5.8), (12, 30, 5.5), (6, 29, 4.2)],
        "midori", tones=(1, 2, 4, 6), highlight_mat="green", highlight_t=4, seed=31,
    )
    # Lobe 2: Left tall sunlit crown mass (taller than right for natural asymmetry)
    paint_leaf_cluster_lobe(
        c,
        [(14, 13, 6.2), (20, 9, 7.2), (26, 12, 6.4), (18, 16, 6.5), (11, 17, 5.2), (24, 16, 5.4)],
        "midori", tones=(1, 3, 5, 7), highlight_mat="green", highlight_t=5, seed=37,
    )
    # Lobe 3: Left-center bridge foliage lobe
    paint_leaf_cluster_lobe(
        c,
        [(31, 13, 5.6), (36, 10, 6.2), (40, 13, 5.5), (34, 15, 5.2)],
        "moss", tones=(1, 2, 4, 5), highlight_mat="midori", highlight_t=6, seed=41,
    )
    # Lobe 4: Right lower-outer canopy mass
    paint_leaf_cluster_lobe(
        c,
        [(79, 27, 5.6), (84, 25, 6.4), (89, 28, 5.2), (83, 30, 5.4)],
        "midori", tones=(1, 2, 4, 6), highlight_mat="green", highlight_t=4, seed=47,
    )
    # Lobe 5: Right upper-crown mass
    paint_leaf_cluster_lobe(
        c,
        [(69, 14, 6.0), (75, 11, 6.8), (81, 14, 6.2), (85, 18, 5.2), (74, 17, 6.0)],
        "midori", tones=(1, 2, 4, 6), highlight_mat="green", highlight_t=4, seed=53,
    )
    # Lobe 6: Right-center bridge foliage lobe
    paint_leaf_cluster_lobe(
        c,
        [(56, 13, 5.4), (61, 11, 6.0), (66, 14, 5.4), (60, 15, 5.0)],
        "moss", tones=(1, 2, 3, 5), highlight_mat="midori", highlight_t=6, seed=59,
    )
    # Lobe 7: Central fused apex crest bridging the twin trees overhead
    paint_leaf_cluster_lobe(
        c,
        [(42, 9, 5.8), (48, 7, 6.8), (54, 9, 5.8), (46, 12, 5.6), (51, 12, 5.4)],
        "midori", tones=(2, 3, 5, 7), highlight_mat="green", highlight_t=5, seed=67,
    )
    # Lobe 8: Base scrub bushes anchored against outer concrete rubble
    paint_leaf_cluster_lobe(
        c,
        [(8, 65, 3.6), (12, 64, 4.0), (15, 66, 3.2)],
        "moss", tones=(1, 2, 4, 5), seed=71,
    )
    paint_leaf_cluster_lobe(
        c,
        [(81, 65, 3.4), (85, 64, 4.0), (88, 66, 3.2)],
        "midori", tones=(1, 3, 4, 6), seed=79,
    )

    # ── 7. Amber Mutant Bracket Fungi Shelves (3/4 Horizontal Top Planes) ──
    paint_shelf_fungus(c, 19, 53, 3)
    paint_shelf_fungus(c, 22, 57, 2)
    paint_shelf_fungus(c, 76, 51, 3)
    paint_shelf_fungus(c, 73, 55, 2)
    paint_shelf_fungus(c, 48, 35, 2)

    # ── 8. Grounded 2px Contact Foot Shadows Under Left & Right Arch Pillars ──
    c.foot_shadow(5, 76, 26, h=2, mat="ink", t=0)
    c.foot_shadow(65, 76, 26, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "wl-w06-arch-overpass-roots.png"
    canvas = build_arch_overpass_roots()
    canvas.save(target)
    print(f"Generated {target}")


if __name__ == "__main__":
    main()
