#!/usr/bin/env python3
"""Hunter Gate hg05_b23 micro-batch generator (OPRN v5 + Derek Yu v3.1).

Generates:
  - hg-w05-fauna-claw-boulder (32x32, formClass=B, decal=False):
    S급 마수 발톱자국 영역석 — 3/4 mossy granite boulder scored across its
    top-front face by three deep glowing blue mana claw gouges.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b23/pieces"
)


def paint_poly(
    mc: MaterialCanvas,
    pts: list[tuple[float, float]],
    mat: str,
    tone: int,
) -> None:
    """Fill a polygon with a contiguous material tone."""
    mc.poly(pts, lambda _x, _y: (mat, tone))


def draw_claw_slash(
    mc: MaterialCanvas,
    waypoints: list[tuple[float, float]],
    *,
    ridge_y: int,
) -> None:
    """Carve a diagonal 2-3px S-rank claw slash bending across the 3/4 ridge bevel."""
    path_px: list[tuple[int, int]] = []
    for (x0, y0), (x1, y1) in zip(waypoints, waypoints[1:]):
        steps = max(abs(int(round(x1 - x0))), abs(int(round(y1 - y0))), 1) * 3
        for k in range(steps + 1):
            t = k / steps
            px = int(round(x0 + (x1 - x0) * t))
            py = int(round(y0 + (y1 - y0) * t))
            if not path_px or path_px[-1] != (px, py):
                path_px.append((px, py))

    total = max(1, len(path_px) - 1)
    # Pass 1: Recessed dark inner shadow wall (upper-left cut face) + chipped granite catchlight lip
    for idx, (cx, cy) in enumerate(path_px):
        u = idx / total
        tip = u < 0.12 or u > 0.86
        if mc.on(cx, cy - 1):
            mc.P(cx, cy - 1, "navy", 1 if tip else 0)
        if not tip and mc.on(cx - 1, cy):
            mc.P(cx - 1, cy, "navy", 1)
        # Sheared lower-right stone rim catching 45-deg top-left light
        lip_t = 6 if cy <= ridge_y + 1 else 5 if cy <= ridge_y + 6 else 4
        if not tip and mc.on(cx + 1, cy + 1):
            mc.P(cx + 1, cy + 1, "stone", lip_t)

    # Pass 2: Tapered glowing sapphire-cyan mana core (chunky 2px center, sharp 1px claw tips)
    for idx, (cx, cy) in enumerate(path_px):
        u = idx / total
        near_ridge = abs(cy - ridge_y) <= 2
        if u < 0.10 or u > 0.88:
            # Sharp tapered claw entry / exit tip
            mc.P(cx, cy, "blue", 3)
        elif u < 0.22 or u > 0.76:
            mc.P(cx, cy, "blue", 4)
            mc.P(cx + 1, cy, "blue", 3)
        elif near_ridge:
            # Brightest mana flare right where the claw tears across the 3/4 top-front ridge
            mc.P(cx, cy, "glass", 6)
            mc.P(cx + 1, cy, "blue", 5)
        else:
            mc.P(cx, cy, "glass", 5)
            mc.P(cx + 1, cy, "blue", 4)


def build_claw_boulder(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 mossy territory boulder with 3 diagonal glowing blue claw gouges."""
    mc = MaterialCanvas(32, 32, ramps)

    # ── 1. Multi-Lobed 3D Boulder Volumes (7 overlapping rock masses, 45° top-left lit) ──
    # Lobe A: Rear-right shaded shoulder mass (asymmetric craggy profile)
    paint_poly(
        mc,
        [(16, 4), (24, 5), (29, 10), (30, 19), (28, 26), (19, 27), (15, 14)],
        "ibushi",
        2,
    )
    # Lobe B: Central massive granite core
    paint_poly(
        mc,
        [(5, 9), (13, 4), (24, 6), (29, 12), (28, 25), (21, 28), (8, 28), (3, 23), (3, 13)],
        "stone",
        2,
    )
    # Lobe C: Broad 3/4 slanted top plateau (~38% of boulder height: y=4..14 over y=4..28)
    paint_poly(
        mc,
        [(5, 9), (12, 4), (22, 5), (27, 9), (25, 13), (17, 15), (8, 14), (4, 11)],
        "stone",
        4,
    )
    # Sunlit upper-left top crown slab
    paint_poly(
        mc,
        [(6, 8), (12, 4), (19, 5), (21, 9), (15, 12), (7, 12)],
        "stone",
        5,
    )
    # Highest top-left sunlit granite facet + crisp 2px 3/4 ridge bevel highlight
    paint_poly(
        mc,
        [(10, 5), (16, 5), (18, 8), (13, 10), (9, 8)],
        "stone",
        6,
    )
    paint_poly(
        mc,
        [(7, 12), (17, 13), (24, 11), (25, 13), (17, 15), (7, 14)],
        "stone",
        5,
    )

    # Lobe D: Left sunlit buttress shoulder & step-down fracture
    paint_poly(
        mc,
        [(2, 14), (7, 11), (10, 15), (9, 25), (4, 26), (2, 20)],
        "stone",
        3,
    )
    paint_poly(
        mc,
        [(3, 13), (7, 11), (9, 14), (7, 18), (3, 18)],
        "stone",
        4,
    )
    # Deep vertical crevice separating left buttress from main front face
    paint_poly(
        mc,
        [(9, 15), (11, 16), (10, 24), (8, 25)],
        "stone",
        1,
    )

    # Main steep front cliff face (y=15..26) with chiseled mid-tone planes
    paint_poly(
        mc,
        [(10, 15), (23, 13), (23, 23), (11, 24)],
        "stone",
        3,
    )
    # Right-side shadow wrap & deep overhang undercut
    paint_poly(
        mc,
        [(23, 11), (28, 10), (30, 18), (28, 25), (23, 27), (22, 19)],
        "stone",
        1,
    )
    paint_poly(
        mc,
        [(26, 14), (30, 16), (28, 25), (24, 27), (25, 20)],
        "stone",
        0,
    )
    # Grounded lower cliff shadow skirt
    paint_poly(
        mc,
        [(9, 24), (24, 23), (25, 27), (19, 28), (9, 28)],
        "stone",
        1,
    )

    # Lobe E: Front-left chunky 3/4 toe boulder slab
    paint_poly(
        mc,
        [(4, 22), (10, 21), (12, 24), (11, 28), (5, 27)],
        "stone",
        3,
    )
    mc.R(5, 22, 5, 2, "stone", 4)
    mc.R(5, 26, 7, 2, "stone", 1)

    # Lobe F: Front-right low anchor rock wedge
    paint_poly(
        mc,
        [(21, 23), (27, 22), (28, 25), (26, 28), (20, 28)],
        "ibushi",
        2,
    )
    mc.R(22, 23, 4, 2, "stone", 3)
    mc.R(20, 27, 7, 2, "stone", 0)

    # ── 2. Cohesive Multi-Lobed Forest Moss Cushions (rim=None on sunlit crowns) ──
    # Upper-left mossy mantle draping over the boulder crown
    mc.blob(
        [(7.8, 8.2, 3.2), (10.6, 6.2, 2.7), (5.8, 10.8, 2.5)],
        "moss",
        base=3,
        s=19,
        rim=None,
    )
    mc.R(8, 5, 3, 2, "moss", 5)
    mc.R(6, 7, 3, 2, "moss", 4)
    mc.HL(5, 12, 5, "moss", 1)
    mc.HL(9, 9, 3, "moss", 1)

    # Lower-left damp moss cushion tucked onto the toe-stone shelf (unified moss/midori family)
    mc.blob(
        [(6.2, 20.5, 2.4), (8.5, 21.2, 2.0)],
        "midori",
        base=4,
        s=31,
        rim=None,
    )
    mc.R(5, 19, 3, 2, "midori", 6)
    mc.HL(5, 22, 5, "midori", 1)

    # Right-rear moss tuft in cool partial shade
    mc.blob(
        [(25.0, 9.2, 2.4), (26.6, 11.2, 2.1)],
        "moss",
        base=2,
        s=47,
        rim=None,
    )
    mc.R(24, 8, 2, 2, "moss", 4)
    mc.HL(24, 12, 4, "moss", 0)

    # ── 3. Three Diagonal Glowing Blue S-Rank Claw Gouges Across Top & Front Planes ──
    # Notice the 3/4 perspective bend at ridge_y=13: shallower diagonal across the
    # horizontal top plateau, then steeper rake down the vertical front cliff face!
    draw_claw_slash(
        mc,
        [(8.0, 9.0), (11.0, 13.0), (15.0, 23.0)],
        ridge_y=13,
    )
    draw_claw_slash(
        mc,
        [(12.5, 6.5), (16.0, 13.0), (20.0, 24.5)],
        ridge_y=13,
    )
    draw_claw_slash(
        mc,
        [(17.5, 6.5), (21.0, 12.5), (24.5, 22.0)],
        ridge_y=13,
    )

    # ── 4. Selective Outlining (Open Sunlit Top-Left, Dark Shaded Bottom-Right) ──
    snap = [row[:] for row in mc.m_grid]
    for y in range(mc.h):
        for x in range(mc.w):
            if snap[y][x] < 0:
                continue
            up = y == 0 or snap[y - 1][x] < 0
            dn = y == mc.h - 1 or snap[y + 1][x] < 0
            lf = x == 0 or snap[y][x - 1] < 0
            rt = x == mc.w - 1 or snap[y][x + 1] < 0
            if not (up or dn or lf or rt):
                continue
            g = mc.get(x, y)
            if g is None:
                continue
            mat, tone = g
            if mat in ("blue", "glass"):
                continue
            if dn or y >= 26:
                mc.P(x, y, mat, 0)
            elif rt and x >= 23:
                mc.P(x, y, mat, min(tone, 1))
            elif up and x <= 22 and y <= 14:
                mc.P(x, y, mat, max(tone, 3))
            elif lf and y <= 19:
                mc.P(x, y, mat, max(tone, 3))
            else:
                mc.P(x, y, mat, min(tone, 1))

    # ── 5. Grounded 2px Opaque Contact Shadow (decal=False) ──
    mc.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    mc.foot_shadow(7, 29, 18, h=2, mat="ink", t=0)

    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)

    targets = {
        "hg-w05-fauna-claw-boulder": build_claw_boulder,
    }
    for piece_id, builder in targets.items():
        out_png = OUT_DIR / f"{piece_id}.png"
        canvas = builder(ramps)
        canvas.save(out_png)
        print(f"Generated {out_png} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
