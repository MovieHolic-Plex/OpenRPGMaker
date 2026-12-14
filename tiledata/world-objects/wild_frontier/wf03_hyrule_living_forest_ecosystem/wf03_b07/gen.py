#!/usr/bin/env python3
"""Generator for wild_frontier micro-batch wf03_b07 (1 sprite: wf-w03-tree-lurelin-palm).

OPRN v5 + Derek Yu v3.1 craft mode:
- Stepped 2-5px multi-lobed frond & pinnae clusters (zero smooth blob() balloons)
- Directional 45-deg top-left lighting & selective outlining (zero dark wrap on sunlit crowns)
- Staggered front/back 3/4 Y-depth twin curving coconut palm trunks with ringed bark scars
- Plump 3D brown coconut clusters & grounded 2px opaque foot_shadow
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b07/pieces"
)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, shape: list[tuple[int, int, int, str, int]]) -> None:
    """Paint a crisp stepped pixel cluster from (dx, dy_off, span_w, mat, tone) rows."""
    for dx, dy, w, mat, tone in shape:
        mc.HL(cx + dx, cy + dy, w, mat, tone)


def draw_curved_palm_trunk(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    ring_period: int = 4,
    ring_phase: int = 0,
    cast_shadow_y_max: int = 0,
) -> None:
    """Sculpt a curving 3/4 ringed coconut palm trunk along (x, y, half_width) control samples."""
    steps = 56
    samples: list[tuple[float, float, float]] = []
    n_seg = len(pts) - 1
    for i in range(steps + 1):
        u = (i / steps) * n_seg
        k = min(n_seg - 1, int(u))
        t = u - k
        # Quadratic-like smooth interpolation across control points
        x0, y0, w0 = pts[k]
        x1, y1, w1 = pts[k + 1]
        samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w0 + (w1 - w0) * t))

    # Collect trunk pixels with normalized cross-axis position & arc distance
    trunk_px: dict[tuple[int, int], tuple[float, float]] = {}
    arc = 0.0
    prev_x, prev_y, _ = samples[0]
    for sx, sy, hw in samples:
        arc += math.hypot(sx - prev_x, sy - prev_y)
        prev_x, prev_y = sx, sy
        r = max(1.6, hw)
        x_min = int(math.floor(sx - r - 0.5))
        x_max = int(math.ceil(sx + r + 0.5))
        y_min = int(math.floor(sy - 1.2))
        y_max = int(math.ceil(sy + 1.2))
        for py in range(y_min, y_max + 1):
            for px in range(x_min, x_max + 1):
                dx = (px + 0.5) - sx
                dy = (py + 0.5) - sy
                if abs(dx) <= r and abs(dy) <= 1.15:
                    nx = dx / max(1.0, r)  # -1.0 left (sunlit) .. +1.0 right (shaded)
                    cur = trunk_px.get((px, py))
                    # Keep sample closest to centerline
                    if cur is None or abs(dy) < 0.65:
                        trunk_px[(px, py)] = (nx, arc)

    for (px, py), (nx, s_arc) in trunk_px.items():
        ring_idx = int(round(s_arc + ring_phase)) % ring_period
        is_ring = ring_idx == 0
        under_canopy = py <= cast_shadow_y_max

        if under_canopy:
            # Cast shadow under crownshaft & coconuts
            if nx < -0.25:
                mat, tone = "wood", 3
            elif nx < 0.35:
                mat, tone = "wood", 2
            else:
                mat, tone = "wood", 1
        elif is_ring:
            # Stepped coconut bark growth-scar ring (2px+ coherent band across trunk)
            if nx < -0.35:
                mat, tone = "cedar", 3
            elif nx < 0.30:
                mat, tone = "wood", 3
            else:
                mat, tone = "wood", 1
        else:
            # Warm sunlit coastal palm bark (45-deg top-left light)
            if nx < -0.58:
                # Selective outline on sunlit left edge: warm midtone, never dark!
                mat, tone = "cedar", 4
            elif nx < -0.15:
                mat, tone = "cedar", 5 if (int(s_arc) // 2) % 2 == 0 else 4
            elif nx < 0.32:
                mat, tone = "cedar", 3
            elif nx < 0.68:
                mat, tone = "wood", 2
            else:
                # Shaded right sel-out edge
                mat, tone = "wood", 1

        mc.P(px, py, mat, tone)


def draw_frond_lobe(
    mc: MaterialCanvas,
    hx: float,
    hy: float,
    tx: float,
    ty: float,
    *,
    arch_lift: float,
    width_mid: float,
    droop_pinnae: int,
    lit_bias: int = 0,
    is_back: bool = False,
) -> None:
    """Sculpt a 3D arching pinnate palm frond mass out of chunky 2-4px stepped leaflet tufts.

    Avoids radial blobs and 1px wire lines: builds a broad 3/4 top-plane leaf blade
    with a sunlit rachis spine and stepped hanging pinnae tufts on the shaded side.
    """
    steps = 18
    spine: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        # Parabolic arch from crown hub (hx, hy) to drooping tip (tx, ty)
        arc_y = -4.0 * arch_lift * t * (1.0 - t)
        sx = hx + (tx - hx) * t
        sy = hy + (ty - hy) * t + arc_y
        # Frond blade swells in middle (3/4 leaf plane) and tapers cleanly at base & tip
        profile = math.sin(math.pi * min(1.0, 0.12 + 0.88 * t))
        hw = max(1.4, width_mid * profile)
        spine.append((sx, sy, hw))

    # Direction vector to orient upper/left sunlit vane vs lower/right shaded pinnae
    vx = tx - hx
    vy = ty - hy
    vlen = max(1.0, math.hypot(vx, vy))
    # Normal pointing toward top-left light (-0.7, -0.7) vs bottom-right shadow
    nx_perp = -vy / vlen
    ny_perp = vx / vlen
    if nx_perp * (-0.7) + ny_perp * (-0.7) < 0:
        nx_perp, ny_perp = -nx_perp, -ny_perp

    # 1) Paint shaded hanging pinnae tufts first (2-4px chunky stepped teeth)
    for idx in range(2, steps, 3):
        t = idx / steps
        sx, sy, hw = spine[idx]
        # Hanging leaflet cluster dropping 2-4px below the frond blade
        px = int(round(sx - nx_perp * (hw * 0.55)))
        py = int(round(sy + max(1.2, hw * 0.55)))
        drop = max(2, min(4, int(round(droop_pinnae * (0.65 + 0.5 * math.sin(math.pi * t))))))
        w_tuft = 3 if idx < steps - 3 else 2
        if is_back:
            mc.R(px, py, w_tuft, drop, "foliage", 1)
            mc.HL(px, py, w_tuft, "foliage", 2)
        else:
            mc.R(px, py, w_tuft, drop, "foliage", max(1, 2 + lit_bias))
            mc.HL(px, py + drop - 1, w_tuft, "foliage", 1)

    # 2) Paint main 3/4 arched leaf-plane mass with stepped value bands (no radial circles)
    blade_px: dict[tuple[int, int], tuple[float, float]] = {}
    for idx, (sx, sy, hw) in enumerate(spine):
        t = idx / steps
        rx = int(math.ceil(hw + 1))
        for dy in range(-rx, rx + 1):
            for dx in range(-rx, rx + 1):
                # Project offset onto spine tangent & normal
                along = (dx * vx + dy * vy) / vlen
                across = dx * nx_perp + dy * ny_perp
                if abs(along) <= 1.35 and -hw * 0.95 <= across <= hw * 0.85:
                    px, py = int(round(sx)) + dx, int(round(sy)) + dy
                    prev = blade_px.get((px, py))
                    if prev is None or across > prev[0]:
                        blade_px[(px, py)] = (across / max(1.0, hw), t)

    for (px, py), (na, t) in blade_px.items():
        if is_back:
            # Back-layer frond lobes: rich mid-dark depth behind sunlit front fronds
            if na > 0.30 and t < 0.78:
                mat, tone = "foliage", min(5, 4 + max(0, lit_bias))
            elif na > -0.20:
                mat, tone = "foliage", 3 + max(0, lit_bias)
            elif na > -0.68:
                mat, tone = "foliage", 2
            else:
                mat, tone = "foliage", 1
        else:
            # Foreground / mid-ground 3/4 frond plane: crisp 3-4 value steps, sunlit upper-left
            if -0.15 <= na <= 0.24 and 0.08 <= t <= 0.82:
                # Central sunlit rachis ridge + upper catchlight plane
                mat, tone = "foliage", min(6, 5 + max(0, lit_bias))
                if t < 0.52 and lit_bias >= 0:
                    tone = 6
            elif na > 0.24:
                # Upper-left sunlit leaflet vane (sel-out: bright/mid edge, NEVER dark outline!)
                tone = 5 if (t < 0.65 and lit_bias >= 0) else 4
                mat = "foliage"
            elif na > -0.45:
                # Lower-right leaflet slope
                mat, tone = "foliage", max(2, 3 + lit_bias)
            else:
                # Shaded lower overhang edge
                mat, tone = "foliage", max(1, 2 + min(0, lit_bias))
        mc.P(px, py, mat, tone)

    # 3) Add crisp 2-3px stepped highlight clusters along sunlit convex bend (Keyaki tuft style)
    if not is_back and lit_bias >= 0:
        for idx in (4, 7, 10):
            sx, sy, hw = spine[idx]
            hx_c = int(round(sx + nx_perp * (hw * 0.25)))
            hy_c = int(round(sy + ny_perp * (hw * 0.25)))
            mc.R(hx_c, hy_c, 3, 2, "foliage", 6 if idx <= 7 else 5)


def draw_coconut_cluster(mc: MaterialCanvas, cx: int, cy: int, offsets: list[tuple[int, int]]) -> None:
    """Sculpt plump 4x4 3D brown coconuts tucked organically beneath the frond hub."""
    mc.R(cx - 2, cy - 1, 5, 2, "wood", 2)
    for ox, oy in offsets:
        nx, ny = cx + ox, cy + oy
        mc.R(nx + 1, ny, 2, 4, "wood", 3)
        mc.R(nx, ny + 1, 4, 2, "wood", 3)
        mc.HL(nx + 1, ny + 3, 2, "wood", 1)
        mc.VL(nx + 3, ny + 1, 2, "wood", 1)
        mc.P(nx + 2, ny + 2, "wood", 2)
        mc.R(nx + 1, ny + 1, 2, 1, "cedar", 3)
        mc.P(nx, ny + 1, "cedar", 3)
        mc.P(nx + 1, ny, "cedar", 4)
        mc.P(nx + 1, ny + 1, "cedar", 5)


def draw_palm_crown(
    mc: MaterialCanvas,
    hx: int,
    hy: int,
    *,
    scale: float = 1.0,
    lean_x: int = 0,
    coconuts: list[tuple[int, int]],
) -> None:
    """Assemble a multi-lobed 3/4 coconut palm crown (8 overlapping stepped frond masses + coconuts)."""
    s = scale
    # Deep under-canopy core pocket (anchors 3D volume behind coconuts & front fronds)
    mc.R(hx - int(6 * s), hy - int(3 * s), int(13 * s), int(7 * s), "foliage", 1)
    mc.R(hx - int(5 * s), hy - int(4 * s), int(10 * s), int(4 * s), "foliage", 2)

    # Layer 1: Back-row 3/4 foreshortened fronds (up-left, top-back, up-right)
    draw_frond_lobe(
        mc, hx - 1, hy - 1,
        hx - round(13 * s) + lean_x, hy - round(9 * s),
        arch_lift=3.6 * s, width_mid=3.2 * s, droop_pinnae=3, lit_bias=1, is_back=True,
    )
    draw_frond_lobe(
        mc, hx, hy - 2,
        hx + round(2 * s) + lean_x, hy - round(11 * s),
        arch_lift=2.6 * s, width_mid=3.5 * s, droop_pinnae=2, lit_bias=1, is_back=True,
    )
    draw_frond_lobe(
        mc, hx + 1, hy - 1,
        hx + round(13 * s) + lean_x, hy - round(8 * s),
        arch_lift=3.5 * s, width_mid=3.2 * s, droop_pinnae=3, lit_bias=0, is_back=True,
    )

    # Layer 2: Wide sweeping lateral coastal fronds (arching wide left & wide right, inside 64px bounds)
    draw_frond_lobe(
        mc, hx - 1, hy,
        hx - round(16 * s) + lean_x, hy + round(2 * s),
        arch_lift=5.0 * s, width_mid=3.8 * s, droop_pinnae=4, lit_bias=1, is_back=False,
    )
    draw_frond_lobe(
        mc, hx + 1, hy,
        hx + round(16 * s) + lean_x, hy + round(3 * s),
        arch_lift=4.8 * s, width_mid=3.7 * s, droop_pinnae=4, lit_bias=-1, is_back=False,
    )

    # Layer 3: Lower-side drooping fronds framing the coconut cluster
    draw_frond_lobe(
        mc, hx - 1, hy + 1,
        hx - round(12 * s) + lean_x, hy + round(10 * s),
        arch_lift=3.4 * s, width_mid=3.3 * s, droop_pinnae=3, lit_bias=0, is_back=False,
    )
    draw_frond_lobe(
        mc, hx + 2, hy + 1,
        hx + round(13 * s) + lean_x, hy + round(11 * s),
        arch_lift=3.2 * s, width_mid=3.3 * s, droop_pinnae=4, lit_bias=-1, is_back=False,
    )

    # Layer 4:Central 3/4 top-front arching fronds (broad top-plane leaf surfaces)
    draw_frond_lobe(
        mc, hx, hy - 1,
        hx - round(7 * s) + lean_x, hy - round(6 * s),
        arch_lift=2.8 * s, width_mid=3.6 * s, droop_pinnae=2, lit_bias=1, is_back=False,
    )
    draw_frond_lobe(
        mc, hx + 2, hy,
        hx + round(8 * s) + lean_x, hy + round(4 * s),
        arch_lift=2.8 * s, width_mid=3.1 * s, droop_pinnae=2, lit_bias=0, is_back=False,
    )

    # Layer 5: Ripe brown coconuts nestled prominently beneath the central frond star!
    draw_coconut_cluster(mc, hx, hy + 2, coconuts)

    # Fibrous sunlit crown heart / rachis star knot overlapping top of coconut nest
    paint_tuft(
        mc,
        hx,
        hy - 1,
        [
            (-2, -1, 4, "foliage", 6),
            (-3, 0, 6, "foliage", 5),
            (-2, 1, 4, "foliage", 4),
        ],
    )


def build_lurelin_twin_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-tree-lurelin-palm (64x64): Curving twin 3/4 coastal coconut palms."""
    mc = MaterialCanvas(64, 64, ramps)

    # ── 1. Staggered 3/4 Root Buttress Mound & Coastal Turf Base (y=53..60) ──
    # Shared sandy/woody root mound with back-right trunk (y~56) staggered behind front-left trunk (y~59)
    mc.F(
        21,
        55,
        22,
        5,
        lambda wx, wy, lx, ly: tex_cluster(
            wx, wy, "soil", 3 if lx < 11 else 2, s=19, scale=3, amt=0.30
        ),
    )
    # Trim mound corners into an organic 3/4 coastal root hummock
    for cx, cy in ((21, 55), (22, 55), (41, 55), (42, 55), (21, 59), (42, 59)):
        mc.P(cx, cy, None)
    mc.HL(24, 54, 15, "soil", 4)
    mc.HL(25, 54, 8, "cedar", 4)
    mc.HL(22, 59, 19, "wood", 1)

    # Exposed chunky 2-3px coastal anchor roots gripping the hummock
    paint_tuft(
        mc,
        26,
        58,
        [
            (-4, 0, 4, "cedar", 4),
            (-5, 1, 5, "wood", 3),
            (-4, 2, 4, "wood", 1),
            (7, -1, 5, "cedar", 3),
            (8, 0, 5, "wood", 2),
            (9, 1, 4, "wood", 1),
        ],
    )

    # ── 2. Back/Taller Right-Arching Palm Trunk (staggered higher Y base at y=56 -> hub (42, 17)) ──
    draw_curved_palm_trunk(
        mc,
        [
            (34.0, 56.0, 3.4),
            (35.0, 48.0, 2.9),
            (37.6, 39.0, 2.5),
            (40.6, 28.5, 2.2),
            (42.2, 17.5, 2.0),
        ],
        ring_period=4,
        ring_phase=1,
        cast_shadow_y_max=23,
    )

    # ── 3. Front/Shorter Left-Arching Palm Trunk (staggered lower Y base at y=59 -> hub (20, 26)) ──
    draw_curved_palm_trunk(
        mc,
        [
            (28.5, 59.0, 3.6),
            (27.0, 51.0, 3.0),
            (24.2, 43.0, 2.6),
            (21.4, 34.5, 2.3),
            (20.2, 26.5, 2.1),
        ],
        ring_period=4,
        ring_phase=3,
        cast_shadow_y_max=31,
    )

    # Overlapping root-collar saddle where front trunk steps cleanly in front of back trunk
    paint_tuft(
        mc,
        29,
        56,
        [
            (-3, -1, 5, "cedar", 5),
            (-3, 0, 6, "cedar", 4),
            (-2, 1, 6, "cedar", 3),
            (2, 2, 4, "wood", 2),
        ],
    )

    # Lush chunky coastal fern/grass tufts around the twin root base (2-4px stepped clusters)
    paint_tuft(
        mc,
        22,
        56,
        [
            (-3, -1, 3, "foliage", 5),
            (-4, 0, 5, "foliage", 4),
            (-3, 1, 4, "foliage", 2),
        ],
    )
    paint_tuft(
        mc,
        39,
        55,
        [
            (0, -1, 3, "foliage", 4),
            (-1, 0, 5, "foliage", 3),
            (0, 1, 4, "foliage", 1),
        ],
    )
    paint_tuft(
        mc,
        32,
        59,
        [
            (-2, 0, 4, "moss", 4),
            (-1, 1, 4, "foliage", 2),
        ],
    )

    # ── 4. Back/Taller Right Palm Crown (hub at (42, 17), grand coastal star + 3 coconuts) ──
    draw_palm_crown(
        mc,
        42,
        17,
        scale=1.02,
        lean_x=1,
        coconuts=[(-4, 1), (0, 2), (3, 0)],
    )

    # ── 5. Front/Shorter Left Palm Crown (hub at (20, 26), overlaps lower-left in front + 3 coconuts) ──
    draw_palm_crown(
        mc,
        20,
        26,
        scale=0.92,
        lean_x=-1,
        coconuts=[(-4, 0), (0, 1), (-2, 3)],
    )

    # ── 6. Grounded 2px Opaque Contact Shadow (ONLY on transparent ground pixels) ──
    mc.foot_shadow(19, 60, 25, h=2, mat="ink", t=0)
    mc.foot_shadow(23, 59, 21, h=2, mat="ink", t=0)

    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    target = OUT_DIR / "wf-w03-tree-lurelin-palm.png"
    mc = build_lurelin_twin_palm(ramps)
    mc.save(target)
    print(f"Generated {target}")


if __name__ == "__main__":
    main()
