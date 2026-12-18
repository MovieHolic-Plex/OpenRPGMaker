"""Standalones 9..16 (`bd-life-*`, including the 3 walkable plaza decals, 4-frame animations)."""
from __future__ import annotations

import math
from PIL import Image

from .common import (
    ashlar_box,
    draw_flame,
    draw_smoke_puff,
    draw_water_ellipse,
    new_canvas,
    plank_box,
    selective_outline,
)


def draw_apothecary_herb_rack(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Drying lavender, sage & chamomile herb A-frame rack gently swaying (2fps)."""
    cv = new_canvas(2, 2)
    # 3/4 oak drying rack frame with lower slatted shelf
    plank_box(cv, 4, 21, 24, 3, 4, mat="pine", top_t=5, front_t=3, seed=261)
    cv.post(4, 4, 27, "oak", w=3, t=4)
    cv.post(25, 4, 27, "oak", w=3, t=4)
    cv.tube(4, 28, 5, "oak", t=4, th=2)
    cv.tube(4, 28, 14, "oak", t=4, th=2)

    # Hanging herb bundles (upper & mid rails) swaying gently in breeze
    bundles = [
        (8, 7, "plum", 6),
        (13, 7, "foliage", 5),
        (18, 7, "straw", 6),
        (22, 7, "plum", 5),
        (9, 16, "foliage", 5),
        (15, 16, "crimson", 5),
        (20, 16, "plum", 5),
    ]
    for idx, (bx, by, bmat, bh) in enumerate(bundles):
        sway = 1 if (frame == 2 and idx % 2 == 0) else (-1 if (frame == 3 and idx % 2 == 1) else 0)
        cv.P(bx + 1, by, "straw", 5)  # twine tie
        for dy in range(1, bh):
            ox = sway if dy >= bh - 2 else 0
            m = "foliage" if dy <= 2 else bmat
            cv.R(bx + ox, by + dy, 3, 1, m, 5 if dy == bh - 2 else 4)

    # Stone mortar & glazed herb jar on lower shelf
    cv.cyl3(10, 20, 2, 1, 3, "stone", top_t=5, seed=262)
    cv.cyl3(21, 19, 2, 1, 4, "royal", top_t=5, seed=263)

    cv.foot_shadow(4, 28, 24, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_fisherman_net_rack(frame: int = 0) -> Image.Image:
    """3x2 (48x32) Harbor timber drying fishing-net rack & cork floats swaying (2fps)."""
    cv = new_canvas(3, 2)
    # Three sturdy pier rack posts across all 3 columns
    for px in (4, 23, 41):
        ashlar_box(cv, px - 1, 22, 5, 3, 4, mat="stone", seed=px)
        cv.post(px, 4, 23, "oak", w=3, t=4)
    cv.tube(4, 44, 5, "oak", t=4, th=2)

    # Draped diamond-mesh hemp fishing nets across left & right spans
    for span_x0, span_x1, phase in ((7, 22, 0), (26, 40, 1)):
        sway = 1 if ((frame + phase) % 4 == 1) else (-1 if ((frame + phase) % 4 == 3) else 0)
        for dy in range(15):
            norm = (dy / 14.0)
            ox = sway if dy >= 9 else 0
            for x in range(span_x0, span_x1 + 1):
                sag = int(round(math.sin(((x - span_x0) / float(span_x1 - span_x0)) * 3.14159) * 3.0))
                if dy > 11 + sag:
                    continue
                if ((x + ox + dy) % 2 == 0):
                    cv.P(x + ox, 7 + dy, "linen", 4 if norm < 0.7 else 3)
                elif dy in (0, 10 + sag):
                    cv.P(x + ox, 7 + dy, "straw", 4)
        # Red & gold cork net floats along top & bottom ropes
        for fx in range(span_x0 + 2, span_x1, 5):
            cv.R(fx, 6, 2, 2, "crimson" if fx % 2 == 0 else "straw", 5)

    # Coiled dock rope & wicker basket on ground
    cv.cyl3(14, 24, 4, 2, 3, "straw", top_t=5, seed=271)
    plank_box(cv, 30, 22, 8, 3, 5, mat="pine", top_t=5, front_t=3, seed=272)

    cv.foot_shadow(3, 29, 42, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_potter_kiln_smoke(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Domed terracotta pottery kiln with warm ember vent & smoke wisp (4fps)."""
    cv = new_canvas(2, 2)
    # Stone hearth plinth
    ashlar_box(cv, 3, 20, 20, 4, 5, mat="stone", seed=281)
    # Beehive domed terracotta kiln body (cx=13, y=7..22) with iron reinforcing bands
    cv.cyl3(13, 12, 8, 3, 10, "brick", top_t=5, seed=282)
    cv.cyl3(13, 9, 6, 2, 4, "brick", top_t=5, seed=283)
    cv.HL(6, 16, 15, "iron", 4)
    # Top flue collar & rising kiln smoke puffs
    cv.R(11, 6, 5, 2, "stone", 4)
    cv.HL(12, 6, 3, "ink", 1)
    draw_smoke_puff(cv, 13, 6, frame, mat="linen")

    # Glowing lower firebox arch vent
    cv.R(10, 19, 6, 5, "ink", 1)
    draw_flame(cv, 13, 23, 4, 3, frame, sparks=False)

    # Stacked unglazed & blue-glazed clay amphorae on right wooden pallet (occupies cell 1,0 & 1,1)
    plank_box(cv, 22, 22, 8, 3, 3, mat="oak", seed=284)
    cv.cyl3(26, 12, 3, 1, 5, "brick", top_t=5, seed=285)
    cv.cyl3(25, 18, 3, 1, 5, "royal", top_t=5, seed=286)

    cv.foot_shadow(3, 28, 27, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_apiary_bee_skep(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Woven straw beehive skeps on timber stand with orbiting golden bees (4fps)."""
    cv = new_canvas(2, 2)
    # Low 3/4 oak apiary bench + clover/grass tufts underneath
    cv.blob([(8, 25, 4.0), (16, 26, 4.5), (24, 25, 4.0)], "foliage", base=4, s=291, rim=1)
    plank_box(cv, 3, 18, 26, 4, 5, mat="oak", top_t=5, front_t=3, seed=292)

    # Two coiled golden-straw dome skeps sitting on bench (occupying top & bottom cells)
    for cx, cy in ((10, 10), (22, 9)):
        cv.cyl3(cx, cy + 3, 5, 2, 6, "straw", top_t=5, seed=cx)
        cv.cyl3(cx, cy, 4, 2, 4, "straw", top_t=5, seed=cx + 3)
        cv.R(cx - 1, cy - 2, 3, 2, "straw", 6)
        # Coiled straw rope ridges & dark bee entrance hole
        for ry in (cy + 2, cy + 5, cy + 7):
            cv.HL(cx - 4, ry, 8, "straw", 3)
        cv.R(cx - 1, cy + 7, 2, 2, "ink", 1)

    # 3 orbiting 2px golden honeybees with pale wing glint
    bee_paths = [
        [(4, 6), (7, 4), (10, 5), (6, 8)],
        [(15, 7), (17, 5), (16, 9), (14, 8)],
        [(27, 6), (25, 4), (23, 6), (26, 8)],
    ]
    for bi, path in enumerate(bee_paths):
        bx, by = path[(frame + bi) % 4]
        cv.P(bx, by, "straw", 5)
        cv.P(bx + 1, by - (frame % 2), "linen", 6)

    cv.foot_shadow(3, 28, 26, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_pigeon_crumb_flock(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Walkable plaza decal: worn flagstones, bread crumbs & pecking pigeons (3fps)."""
    cv = new_canvas(2, 2)
    # Rounded low-contrast worn plaza cobbles across all 4 cells (transparent outer border!)
    stones = [(4, 7, 7, 4), (13, 6, 7, 4), (21, 8, 6, 4), (6, 14, 7, 4), (15, 13, 8, 5), (7, 21, 8, 4), (18, 21, 8, 4)]
    for idx, (sx, sy, sw, sh) in enumerate(stones):
        cv.R(sx, sy, sw, sh, "warmstone", 3 if idx % 2 == 0 else 2)
        cv.HL(sx + 1, sy, sw - 2, "warmstone", 4)
        cv.P(sx, sy, None)
        cv.P(sx + sw - 1, sy + sh - 1, None)

    # Scattered golden bread crumbs
    for cx, cy in ((13, 12), (15, 15), (18, 13), (12, 19), (16, 22), (20, 17)):
        cv.P(cx, cy, "straw", 6)

    def draw_pigeon(px: int, py: int, facing_right: bool, pecking: bool) -> None:
        d = 1 if facing_right else -1
        # Plump dove-white & slate-blue wing body so pigeons pop crisply against warmstone!
        cv.R(px - 2, py, 5, 3, "linen", 6)
        cv.R(px - 1, py + 1, 3, 2, "royal", 3)  # slate-blue folded wing bar
        cv.P(px - 3 * d, py + (0 if pecking else 1), "royal", 2)  # dark slate tail
        cv.P(px, py + 3, "crimson", 4)  # tiny coral feet
        # Head & iridescent plum neck (dips down when pecking!)
        hx = px + (3 * d if pecking else 2 * d)
        hy = py + (1 if pecking else -2)
        cv.R(hx - (1 if d < 0 else 0), hy, 2, 2, "linen", 6)
        cv.P(hx, hy + 1, "plum", 4)
        cv.P(hx + d, hy + (1 if pecking else 0), "straw", 5)  # golden beak

    draw_pigeon(9, 9, True, frame in (1, 3))
    draw_pigeon(22, 11, False, frame == 2)
    draw_pigeon(14, 20, True, frame == 0)
    return cv.to_image()


def draw_cobble_rain_puddle(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Walkable plaza decal: rain puddle on cobbles with sky shimmer (2fps)."""
    cv = new_canvas(2, 2)
    # Damp surrounding cobble stones across all 4 cells
    for sx, sy, sw, sh in ((4, 5, 8, 5), (20, 6, 8, 5), (3, 18, 7, 6), (21, 20, 8, 6)):
        cv.R(sx, sy, sw, sh, "stone", 3)
        cv.HL(sx, sy, sw - 1, "stone", 4)
    # Organic two-lobed shallow rainwater puddle reflecting sky-teal & lavender-white shimmer
    cv.blob([(14, 15, 7.5), (20, 17, 6.2), (10, 18, 5.2)], "water", base=3, s=301, rim=2)
    draw_water_ellipse(cv, 15, 16, 8, 5, frame, rim_rings=True)
    # Subtle raindrop concentric ring expanding across 4 frames
    rx_ring = (13, 18)[frame // 2]
    ry_ring = (15, 17)[frame // 2]
    if frame % 2 == 0:
        cv.P(rx_ring, ry_ring, "water", 6)
    else:
        cv.HL(rx_ring - 1, ry_ring, 3, "water", 5)
    return cv.to_image()


def draw_petal_wind_drift(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Walkable plaza decal: drifting blossom petals on town flagstones (2fps)."""
    cv = new_canvas(2, 2)
    # Lush S-curve drift of soft pink/rose/cream blossom petal mounds nestled across all 4 cells
    cv.blob(
        [(8, 9, 4.2), (13, 11, 4.5), (19, 9, 3.8), (11, 18, 4.0), (17, 20, 4.6), (23, 21, 3.8)],
        "petal",
        base=4,
        s=305,
        rim=2,
    )
    # Crimson rose-heart accents, cream highlight petals & small green leaves
    accents = [
        (7, 8, "crimson", 5), (12, 10, "linen", 6), (18, 8, "plum", 5), (21, 10, "petal", 6),
        (10, 17, "linen", 6), (15, 19, "crimson", 5), (19, 20, "linen", 6), (23, 20, "plum", 5),
    ]
    for idx, (px, py, pmat, pt) in enumerate(accents):
        cv.R(px, py, 2, 2, pmat, pt)
        if idx % 2 == 0:
            cv.R(px + 2, py + 1, 2, 1, "foliage", 4)

    # 4 wind-borne tumbling 2px petals advancing leeward across 4 frames
    gust = frame % 4
    for bx, by in (
        (6 + gust * 2, 5 + (gust % 2)),
        (17 + gust * 2, 6 + ((gust + 1) % 2)),
        (7 + gust * 2, 23 - (gust % 2)),
        (18 + gust * 2, 15 - (gust % 2)),
    ):
        cv.R(bx, by, 2, 1, "petal", 6)
        cv.P(bx, by, "linen", 6)
    return cv.to_image()


def draw_campfire_traveler_pot(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Boiling stew pot on iron tripod over crackling stone-ring campfire (5fps)."""
    cv = new_canvas(2, 2)
    # Ring of rounded river cobbles & crossed split oak firewood logs
    for sx, sy in ((6, 21), (10, 24), (16, 25), (22, 24), (25, 21), (8, 18), (23, 18)):
        cv.R(sx, sy, 4, 3, "stone", 4)
        cv.HL(sx, sy, 3, "stone", 5)
    cv.line(9, 23, 23, 19, "oak", 4)
    cv.line(9, 19, 23, 23, "oak", 5)

    # Crackling campfire flames underneath pot
    draw_flame(cv, 16, 22, 8, 5, frame, sparks=True)

    # Iron tripod poles meeting at apex in top row (occupying cells 0,0 and 1,0 cleanly)
    cv.line(5, 25, 15, 4, "iron", 5)
    cv.line(27, 25, 17, 4, "iron", 3)
    cv.line(16, 26, 16, 4, "iron", 4)
    cv.VL(16, 5, 6, "iron", 5)  # hanging pot hook

    # Cast-iron stew cauldron with golden bubbling broth & rising steam puff
    cv.cyl3(16, 12, 5, 2, 6, "iron", top_t=4, seed=311)
    cv.R(13, 12, 7, 2, "straw", 5)  # bubbling golden stew surface
    bub_x = 14 + (frame % 4)
    cv.P(bub_x, 12, "straw", 6)
    draw_smoke_puff(cv, 16, 10, frame, mat="linen")

    cv.foot_shadow(5, 28, 23, h=2)
    selective_outline(cv)
    return cv.to_image()
