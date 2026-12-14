#!/usr/bin/env python3
"""wf03_b19 generator: wf-w03-grove-bamboo-stand (64x64) in OPRN v5 + Derek Yu v3.1 craft."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b19/pieces"
)


def paint_blade(
    c: MaterialCanvas,
    x0: int,
    y0: int,
    dx: int,
    dy: int,
    length: int,
    thick: int,
    mat: str,
    tone: int,
    *,
    tip_tone: int | None = None,
) -> None:
    """Paint a chunky 2-3px wide directional bamboo leaf blade (zero 1px confetti)."""
    steps = max(1, length)
    for s in range(steps):
        px = x0 + (dx * s) // max(1, steps - 1)
        py = y0 + (dy * s) // max(1, steps - 1)
        t = tip_tone if (tip_tone is not None and s >= steps - 2) else tone
        w = max(2, thick - (1 if s == steps - 1 and thick >= 3 else 0))
        h = 2 if s < steps - 1 else 1
        c.R(px, py, w, h, mat, t)


def draw_bamboo_plume(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str = "foliage",
    shade_mat: str = "green",
    bright: bool = True,
) -> None:
    """Sculpt a 3D stepped bamboo leaf-plume mass from fanning 2-4px lanceolate tufts.

    Follows 45-deg top-left sun lighting and strict selective outlining:
    sunlit top-left edge stays at mid-bright tone (no dark ring), while bottom-right
    overhangs and deep inter-plume pockets drop to tone 0..1.
    """
    # 1. Deep shaded under-canopy & bottom-right overhang fans (tones 0..1)
    under_blades = [
        (-rx + 2, 1, -3, ry, ry, 3, 1),
        (-rx // 2, 2, -2, ry + 1, ry, 3, 1),
        (0, 2, 1, ry + 1, ry + 1, 3, 0),
        (rx // 2 - 1, 1, 3, ry, ry, 3, 0),
        (rx - 3, -1, 4, ry - 1, ry - 1, 3, 0),
    ]
    for ox, oy, dx, dy, ln, th, tn in under_blades:
        paint_blade(c, cx + ox, cy + oy, dx, dy, ln, th, shade_mat, tn, tip_tone=0)

    # Solidify core mass so there are no pinhole gaps inside the 3D clay volume
    c.R(cx - rx + 3, cy - ry + 3, max(4, rx * 2 - 5), max(4, ry + 1), mat, 3 if bright else 2)
    c.R(cx - rx + 3, cy - ry // 2 + 1, max(4, rx * 2 - 5), max(4, ry), mat, 2)
    c.R(cx - rx + 4, cy + 1, max(4, rx * 2 - 6), max(3, ry - 2), shade_mat, 1)

    # 2. Mid-body fanning bamboo leaf tufts (tones 2..3)
    mid_blades = [
        (-rx + 1, -1, -4, ry - 1, ry - 1, 3, 3),
        (-rx // 2 - 2, -2, -3, ry - 1, ry, 3, 3),
        (-2, -2, -1, ry, ry, 4, 2),
        (1, -2, 2, ry - 1, ry, 4, 2),
        (rx // 2, -2, 4, ry - 1, ry - 1, 3, 2),
    ]
    for ox, oy, dx, dy, ln, th, tn in mid_blades:
        paint_blade(c, cx + ox, cy + oy, dx, dy, ln, th, mat, tn, tip_tone=max(1, tn - 1))

    # 3. Sunlit 3/4 top-left plane tufts (tones 4..5, NO dark top-left border)
    top_t = 4 if bright else 3
    hi_t = 5 if bright else 4
    crown_blades = [
        (-rx + 2, -ry // 2, -3, ry // 2 + 2, ry // 2 + 3, 3, top_t),
        (-rx // 2 - 1, -ry + 2, -3, ry // 2 + 2, ry // 2 + 3, 3, hi_t),
        (-2, -ry + 1, -1, ry // 2 + 3, ry // 2 + 3, 4, hi_t),
        (1, -ry + 2, 3, ry // 2 + 2, ry // 2 + 2, 4, top_t),
        (rx // 2, -ry // 2, 3, ry // 2 + 1, ry // 2 + 2, 3, top_t - 1),
    ]
    for ox, oy, dx, dy, ln, th, tn in crown_blades:
        paint_blade(c, cx + ox, cy + oy, dx, dy, ln, th, mat, tn, tip_tone=max(2, tn - 1))

    # 4. Crisp 3-5px 45-deg top-left crown specular leaf blades (tone 6 on prime sunlit crowns)
    if bright:
        paint_blade(c, cx - rx // 2, cy - ry + 2, -2, 3, 4, 3, mat, 6, tip_tone=5)
        paint_blade(c, cx - 2, cy - ry + 1, 1, 3, 4, 3, mat, 6, tip_tone=5)


def draw_culm(
    c: MaterialCanvas,
    x_base: int,
    y_base: int,
    y_top: int,
    width: int,
    lean_steps: list[tuple[int, int]],
    *,
    mat: str = "foliage",
    tones: tuple[int, int, int, int] = (5, 4, 2, 1),
    node_period: int = 8,
    node_offset: int = 3,
) -> None:
    """Draw a chunky 3px or 4px segmented bamboo culm with lit left edge, shaded right edge, and node rings."""
    for y in range(y_top, y_base + 1):
        shift = 0
        for y_thresh, dx in lean_steps:
            if y < y_thresh:
                shift = dx
        x = x_base + shift
        rel = (y_base - y + node_offset) % node_period
        if rel == 0:
            # Bright bamboo joint ring (3/4 subtle curved ridge)
            c.P(x, y, mat, min(c.ramp_len(mat) - 1, tones[0] + 1))
            c.P(x + 1, y, mat, tones[0])
            if width == 3:
                c.P(x + 2, y, mat, tones[2])
            else:
                c.P(x + 2, y, mat, tones[1])
                c.P(x + 3, y, mat, tones[3])
        elif rel == 1:
            # Crisp 1px under-node ring crease shadow
            c.P(x, y, mat, tones[1])
            c.P(x + 1, y, mat, tones[2])
            c.P(x + 2, y, mat, tones[3])
            if width >= 4:
                c.P(x + 3, y, mat, max(0, tones[3] - 1))
        else:
            # Cylindrical 3/4 vertical shaft shading (lit left -> shaded right)
            c.P(x, y, mat, tones[0])
            c.P(x + 1, y, mat, tones[1])
            if width == 3:
                c.P(x + 2, y, mat, tones[3])
            else:
                c.P(x + 2, y, mat, tones[2])
                c.P(x + 3, y, mat, tones[3])

    # Root flare & basal sheath at ground contact
    c.R(x_base - 1, y_base - 1, width + 1, 2, "moss", 2)
    c.P(x_base - 1, y_base - 1, "straw", 3)
    c.P(x_base + width, y_base, mat, 0)


def draw_mossy_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
) -> None:
    """Sculpt an organic faceted 3/4 forest boulder with ~40% lit top plane and mossy cushion."""
    # Tapered organic 3/4 top plane (stone 4..5)
    c.R(x + 3, y, max(4, w - 7), 1, "stone", 4)
    c.R(x + 2, y + 1, max(6, w - 4), max(2, top_h - 1), "stone", 4)
    c.R(x + 1, y + 2, max(6, w - 2), max(2, top_h - 2), "stone", 4)
    c.R(x + 2, y + 1, max(4, w - 6), max(2, top_h - 2), "stone", 5)
    c.HL(x + 2, y + top_h - 1, max(4, w - 5), "stone", 5)

    # Organic faceted vertical front & shaded right boulder flank
    c.R(x + 1, y + top_h, w - 1, max(2, front_h - 2), "stone", 2)
    c.R(x, y + top_h + 1, w - 1, max(2, front_h - 3), "stone", 2)
    c.R(x + 1, y + top_h + 1, max(3, w // 2 - 1), max(2, front_h - 3), "stone", 3)
    # Diagonal rock cleft & shaded right/bottom facets
    c.R(x + w // 2, y + top_h, 2, max(2, front_h - 2), "stone", 1)
    c.R(x + w - 4, y + top_h + 1, 3, max(2, front_h - 2), "stone", 1)
    c.R(x + 2, y + top_h + front_h - 2, max(4, w - 4), 2, "stone", 0)
    c.VL(x + w - 2, y + top_h + 2, max(2, front_h - 3), "stone", 0)

    # Thick stepped 3/4 moss cushion draped organically over top-left shoulder
    mw = max(5, (w * 2) // 3)
    c.R(x + 3, y, max(3, mw - 3), 1, "moss", 4)
    c.R(x + 2, y + 1, mw - 1, max(2, top_h - 1), "moss", 3)
    c.R(x + 2, y + 1, max(3, mw - 3), max(2, top_h - 2), "moss", 4)
    c.R(x + 3, y + 1, max(3, mw // 2), 2, "moss", 5)
    # Drooping moss tongues over front edge
    c.R(x + 3, y + top_h, max(3, mw // 2), 2, "moss", 2)
    c.R(x + 4, y + top_h + 2, 3, 1, "moss", 1)


def draw_bamboo_shoot(c: MaterialCanvas, x: int, y_base: int, h: int = 6) -> None:
    """Draw a chunky 3-4px Kakariko bamboo shoot (takenoko) with layered husks."""
    c.R(x, y_base - 2, 4, 3, "cedar", 2)
    c.R(x, y_base - 2, 2, 2, "straw", 3)
    c.P(x + 3, y_base, "wood", 0)
    c.R(x + 1, y_base - 4, 3, 2, "straw", 4)
    c.P(x + 3, y_base - 3, "cedar", 2)
    if h >= 6:
        c.R(x + 1, y_base - 6, 2, 2, "foliage", 4)
        c.P(x + 1, y_base - 6, "foliage", 5)


def build_bamboo_stand(ramps: PaletteRamps) -> MaterialCanvas:
    c = MaterialCanvas(64, 64, ramps)

    # 1. Groundedforest floor mound (soil, moss cushions & fallen dry bamboo leaf strips)
    c.R(12, 52, 40, 6, "soil", 1)
    c.R(10, 54, 44, 5, "soil", 1)
    c.R(14, 50, 36, 4, "moss", 1)
    c.R(16, 49, 22, 4, "moss", 2)
    c.R(18, 49, 12, 2, "moss", 3)
    c.R(36, 51, 14, 3, "moss", 2)
    # Contiguous 3-5px fallen bamboo leaf mulch strips (zero 1px noise)
    c.R(22, 55, 5, 2, "straw", 3)
    c.R(29, 56, 4, 2, "straw", 2)
    c.R(34, 53, 4, 2, "straw", 3)
    c.R(15, 56, 4, 2, "soil", 2)

    # 2. Back canopy shadow plumes (depth layer behind culms)
    draw_bamboo_plume(c, 21, 17, 10, 7, mat="green", shade_mat="green", bright=False)
    draw_bamboo_plume(c, 42, 19, 10, 7, mat="green", shade_mat="midori", bright=False)
    draw_bamboo_plume(c, 32, 23, 11, 7, mat="foliage", shade_mat="green", bright=False)

    # 3. Back-row bamboo culms (cooler/darker green & midori for clear depth separation)
    draw_culm(c, 16, 51, 18, 3, [(34, -1), (24, -2)], mat="midori", tones=(5, 4, 2, 1), node_period=7, node_offset=2)
    draw_culm(c, 25, 49, 14, 3, [(30, -1)], mat="green", tones=(3, 2, 1, 0), node_period=8, node_offset=5)
    draw_culm(c, 36, 50, 15, 3, [(31, 1)], mat="green", tones=(3, 2, 1, 0), node_period=8, node_offset=1)
    draw_culm(c, 46, 52, 20, 3, [(36, 1), (26, 2)], mat="midori", tones=(5, 4, 2, 1), node_period=7, node_offset=4)

    # 4. Back-center low mossy stone ledge (staggered Y-depth)
    draw_mossy_boulder(c, 25, 46, 13, 4, 5)

    # 5. Mid-row chunky 3-4px bamboo culms
    draw_culm(c, 12, 54, 21, 3, [(40, -1), (29, -2)], mat="foliage", tones=(5, 4, 2, 1), node_period=8, node_offset=3)
    draw_culm(c, 21, 53, 12, 4, [(32, -1)], mat="foliage", tones=(5, 4, 3, 1), node_period=9, node_offset=4)
    draw_culm(c, 31, 52, 11, 4, [(28, 0)], mat="green", tones=(4, 3, 2, 1), node_period=8, node_offset=6)
    draw_culm(c, 42, 53, 14, 3, [(32, 1)], mat="foliage", tones=(5, 3, 2, 1), node_period=8, node_offset=2)
    draw_culm(c, 50, 55, 24, 3, [(41, 1), (31, 2)], mat="foliage", tones=(4, 3, 2, 1), node_period=7, node_offset=5)

    # 6. Front-row prime 4px hero bamboo culms + mature olive-gold culm
    draw_culm(c, 27, 56, 15, 4, [(33, -1)], mat="foliage", tones=(6, 4, 3, 1), node_period=9, node_offset=2)
    draw_culm(c, 38, 56, 17, 4, [(35, 1)], mat="moss", tones=(5, 4, 2, 0), node_period=8, node_offset=5)

    # Cast crisp 2-3px canopy overhang shadow band onto upper culm shafts
    for x in range(10, 54):
        for y in range(24, 30):
            g = c.get(x, y)
            if g is not None and g[0] in ("foliage", "green", "midori", "moss"):
                c.P(x, y, g[0], max(0, g[1] - 1))

    # 7. Foreground 3/4 mossy boulders & young bamboo shoots (takenoko)
    draw_mossy_boulder(c, 7, 48, 16, 5, 6)
    draw_mossy_boulder(c, 42, 50, 14, 4, 6)
    draw_bamboo_shoot(c, 23, 58, h=6)
    draw_bamboo_shoot(c, 34, 58, h=6)
    draw_bamboo_shoot(c, 55, 57, h=5)

    # 8. Multi-lobed 3/4 bamboo leaf-plume canopy (6 distinct sunlit & mid-lit overlapping lobes)
    # Lower side branch leaf sprays (leaving mid-height culm shafts clearly visible!)
    draw_bamboo_plume(c, 12, 31, 8, 6, mat="foliage", shade_mat="green", bright=True)
    draw_bamboo_plume(c, 52, 33, 8, 6, mat="foliage", shade_mat="green", bright=False)
    # Upper-right & mid-right overlapping plumes
    draw_bamboo_plume(c, 46, 17, 10, 7, mat="foliage", shade_mat="green", bright=True)
    draw_bamboo_plume(c, 37, 19, 10, 7, mat="foliage", shade_mat="green", bright=True)
    # Sunlit upper-left plume & highest top-center apex crown
    draw_bamboo_plume(c, 18, 15, 11, 7, mat="foliage", shade_mat="green", bright=True)
    draw_bamboo_plume(c, 30, 10, 11, 7, mat="foliage", shade_mat="green", bright=True)

    # Small side twig leaf tufts emerging from mid-culm nodes (chunky 2-3px blades)
    paint_blade(c, 25, 36, -5, 3, 5, 2, "foliage", 5, tip_tone=4)
    paint_blade(c, 25, 37, -4, 5, 5, 2, "foliage", 3, tip_tone=2)
    paint_blade(c, 41, 38, 5, 3, 5, 2, "foliage", 4, tip_tone=3)
    paint_blade(c, 41, 39, 4, 5, 5, 2, "green", 2, tip_tone=1)

    # 9. Grounded 2px opaque contact shadow underneath boulders & culm bed
    c.foot_shadow(8, 58, 48, h=2, mat="ink", t=0)
    c.foot_shadow(7, 57, 16, h=2, mat="ink", t=0)
    c.foot_shadow(42, 58, 16, h=2, mat="ink", t=0)

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "wf-w03-grove-bamboo-stand.png"
    canvas = build_bamboo_stand(ramps)
    canvas.save(target)
    print(f"Generated {target}")


if __name__ == "__main__":
    main()
