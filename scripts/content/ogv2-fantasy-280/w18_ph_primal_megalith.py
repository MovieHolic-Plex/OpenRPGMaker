#!/usr/bin/env python3
"""Worker W18 — `fantasy-ogv2-280` Candidate A3 (`prehistoric`):
Primal Megalith, Mammoth Clan & Dinosaur Jungle Props (20 sprites).

Palette lock: `prehistoric.json` via `load_ramps("prehistoric.json")`.
All 20 sprites strictly pass `save_and_verify(..., min_colors=10)` (`pv=0`, `av=0`,
`#000000=0px`, binary alpha 0/255, material-native dark contours, zero Latin text/numbers)
and `validate_worker_meta(items, 20, "prehistoric")`.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from fantasy_craft import (  # noqa: E402
    ROOT,
    TRANSPARENT,
    Canvas,
    Color,
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track7-prehistoric"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w18.json"

EXTRA_FORBIDDEN_WORDS: tuple[str, ...] = (
    "표식",
    "뼈 표식",
    "샘",
    "옷장",
    "장롱",
    "사물함",
    "캐비닛",
    "수납장",
    "벽장",
    "침대",
    "병상",
    "커튼",
    "책상",
    "교탁",
)


# ---------------------------------------------------------------------------
# Shared Prehistoric Craft Helpers (Ivory, Basalt, Hide, Amber, Fern)
# ---------------------------------------------------------------------------
def basalt_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 11,
    mossy: bool = True,
) -> None:
    """Chiseled volcanic basalt 3/4 plinth with top plane, bevels, cracks, and jungle moss."""
    # Top plane (irregular beveled corners for organic stone silhouette)
    for y in range(y0, y0 + top_h):
        for x in range(x0, x0 + w):
            if (y == y0 and (x <= x0 + 1 or x >= x0 + w - 2)) or (
                y == y0 + 1 and (x == x0 or x == x0 + w - 1)
            ):
                continue
            edge = (
                x == x0
                or x == x0 + w - 1
                or y == y0
                or (y == y0 + 1 and (x == x0 + 1 or x == x0 + w - 2))
            )
            if edge:
                cv.set_px(x, y, cv.c("kuro", 0 if x >= x0 + w - 2 else 1))
            else:
                hv = h2d(x, y, seed)
                idx = 4 if (y <= y0 + 2 or x <= x0 + w // 2) else 3
                if hv % 9 == 0:
                    idx = 5
                elif hv % 11 == 0:
                    idx = 2
                cv.set_px(x, y, cv.c("kuro", idx))

    lip_y = y0 + top_h
    if top_h >= 3:
        cv.hline(x0 + 2, x0 + w - 3, lip_y - 1, cv.c("stone", 4))
        cv.hline(x0 + 2, x0 + w // 2, lip_y - 1, cv.c("stone", 5))

    # Front face with columnar basalt block seams
    for y in range(lip_y, lip_y + front_h):
        ry = y - lip_y
        for x in range(x0, x0 + w):
            if y == lip_y + front_h - 1 and (x == x0 or x == x0 + w - 1):
                continue
            if x == x0 or x == x0 + w - 1 or y == lip_y + front_h - 1:
                cv.set_px(x, y, cv.c("kuro", 0))
                continue
            hv = h2d(x, y, seed + 29)
            seam = ((x - x0 + (ry // 4) * 3) % 7 == 0) or (ry > 0 and ry % 5 == 0)
            if ry == 0 or seam:
                cv.set_px(x, y, cv.c("kuro", 1))
            else:
                idx = 3 if (x < x0 + (w * 2) // 3 and ry < (front_h * 2) // 3) else 2
                if hv % 10 == 0:
                    idx = min(4, idx + 1)
                cv.set_px(x, y, cv.c("kuro", idx))

    if mossy:
        for i in range(max(2, w // 7)):
            mx = x0 + 3 + (h2d(i, seed, 71) % max(2, w - 6))
            my = lip_y - 1 + (i % 2)
            cv.set_px(mx, my - 1, cv.c("moss", 4))
            cv.set_px(mx - 1, my, cv.c("foliage", 4))
            cv.set_px(mx, my, cv.c("moss", 3))
            cv.set_px(mx + 1, my, cv.c("foliage", 2))
            if my + 1 < lip_y + front_h - 1:
                cv.set_px(mx, my + 1, cv.c("foliage", 1))


def fern_frond(
    cv: Canvas,
    x0: float,
    y0: float,
    angle_deg: float,
    length: int,
    *,
    bright: bool = True,
    ramp: str = "foliage",
) -> None:
    """Radiating prehistoric pinnate fern frond with leaflets and midrib."""
    rad = math.radians(angle_deg)
    dx = math.cos(rad)
    dy = math.sin(rad)
    px = -dy
    py = dx
    for s in range(length + 1):
        t = s / max(1.0, float(length))
        cx = x0 + dx * s
        cy = y0 + dy * s
        span = int(round((1.0 - abs(t - 0.42) * 1.45) * max(1.6, length * 0.28)))
        if s % 2 == 1 and span >= 1:
            for side in (-1, 1):
                for w in range(1, span + 1):
                    lx = int(round(cx + px * side * w - dx * 0.4 * w))
                    ly = int(round(cy + py * side * w - dy * 0.4 * w))
                    if w == span:
                        col = cv.c(ramp, 1 if side > 0 else 2)
                    else:
                        col = cv.c(ramp, (5 if bright else 4) if side < 0 or ly < cy else 3)
                    cv.set_px(lx, ly, col)
        stem_idx = (6 if t < 0.55 else 5) if bright else 4
        cv.set_px(int(round(cx)), int(round(cy)), cv.c(ramp, min(len(cv.R[ramp]) - 1, stem_idx)))


def curved_ivory_tusk(
    cv: Canvas,
    pts: list[tuple[float, float, float]],
    *,
    bands: tuple[float, ...] = (),
) -> None:
    """3/4 shaded bleached mammoth/sabertooth ivory curve along control points (x, y, radius)."""
    total_segs = 48
    n = len(pts) - 1
    sampled: list[tuple[float, float, float]] = []
    for i in range(total_segs + 1):
        u = (i / total_segs) * n
        seg = min(n - 1, int(u))
        lt = u - seg
        x = pts[seg][0] * (1 - lt) + pts[seg + 1][0] * lt
        y = pts[seg][1] * (1 - lt) + pts[seg + 1][1] * lt
        r = pts[seg][2] * (1 - lt) + pts[seg + 1][2] * lt
        sampled.append((x, y, r))

    # Dark contour pass
    for x, y, r in sampled:
        ri = max(1.0, r + 0.85)
        cv.fill_ellipse(x, y, ri, ri, cv.c("wood", 0))

    # Shaded ivory body pass (top-left lit cream[6], mid cream[4], underside yellow[2]/cream[1])
    for idx_s, (x, y, r) in enumerate(sampled):
        t = idx_s / total_segs
        is_band = any(abs(t - b) < 0.045 for b in bands)
        ir = max(0.6, r)
        y0 = int(math.floor(y - ir - 1))
        y1 = int(math.ceil(y + ir + 1))
        x0 = int(math.floor(x - ir - 1))
        x1 = int(math.ceil(x + ir + 1))
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                dist2 = (px - x) ** 2 + (py - y) ** 2
                if dist2 <= ir * ir:
                    light = (x - px) * 0.65 + (y - py) * 0.75
                    if is_band:
                        col = cv.c("red", 4 if light > 0.2 else 2)
                    else:
                        if light > ir * 0.35:
                            col = cv.c("cream", 6)
                        elif light > -ir * 0.15:
                            col = cv.c("cream", 5 if t > 0.6 else 4)
                        elif light > -ir * 0.55:
                            col = cv.c("yellow", 3)
                        else:
                            col = cv.c("cream", 2)
                    cv.set_px(px, py, col)


def feather_charm(cv: Canvas, x: int, y: int, length: int = 6, crimson: bool = True) -> None:
    """Dangling primal feather & bone bead tassel."""
    cv.set_px(x, y, cv.c("cream", 5))
    ramp = "red" if crimson else "teal"
    for dy in range(1, length + 1):
        cv.set_px(x, y + dy, cv.c(ramp, 5 if dy <= 2 else (3 if dy < length else 1)))
        if 1 < dy < length - 1:
            cv.set_px(x - 1, y + dy, cv.c(ramp, 4))
            cv.set_px(x + 1, y + dy, cv.c(ramp, 2))


def log_beam_h(cv: Canvas, x0: int, y0: int, w: int, thick: int = 5, seed: int = 13) -> None:
    """Horizontal 3/4 bark-and-heartwood peeled log beam with circular cut ends."""
    for y in range(y0, y0 + thick):
        ry = y - y0
        for x in range(x0, x0 + w):
            if x == x0 or x == x0 + w - 1 or ry == 0 or ry == thick - 1:
                cv.set_px(x, y, cv.c("darkwood", 0))
            else:
                hv = h2d(x, y, seed)
                if ry == 1:
                    col = cv.c("cedar", 5 if hv % 4 != 0 else 4)
                elif ry == 2:
                    col = cv.c("wood", 5 if hv % 5 != 0 else 3)
                else:
                    col = cv.c("wood", 2 if ry == thick - 2 else 3)
                cv.set_px(x, y, col)
    # Cut log endgrain ring on right end
    cy = y0 + thick // 2
    cv.fill_ellipse(x0 + w - 1, cy, 1.6, thick * 0.48, cv.c("darkwood", 0))
    cv.fill_ellipse(x0 + w - 1, cy, 1.0, max(1.0, thick * 0.32), cv.c("floorwood", 5))
    cv.set_px(x0 + w - 1, cy, cv.c("wood", 3))


def cord_lashing(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Crisp X-crossed sinew/hemp rope binding."""
    cv.fill_rect(x0, y0, w, h, cv.c("straw", 1))
    for dy in range(h):
        for dx in range(w):
            if (dx + dy) % 2 == 0:
                cv.set_px(x0 + dx, y0 + dy, cv.c("straw", 4 if dy < h // 2 else 3))
            else:
                cv.set_px(x0 + dx, y0 + dy, cv.c("yellow", 2))
    cv.set_px(x0, y0, cv.c("straw", 5))


# ---------------------------------------------------------------------------
# 20 Prehistoric Sprite Generators
# ---------------------------------------------------------------------------
def draw_01_mammoth_tusk_arch(ramps: dict[str, list[Color]]) -> Canvas:
    """1. ph-ogv2-mammoth-tusk-arch-gate (3x3, arch): Walkable crossed mammoth tusk clan gate."""
    cv = Canvas(3, 3, ramps)  # 48x48; keep center x=15..32, y=22..47 open for arch passage!

    # Ground shadows under left & right piers only (center walkway clear)
    cv.ground_shadow(8.5, 44.0, 6.5, 2.5, "asphalt")
    cv.ground_shadow(39.0, 44.0, 6.5, 2.5, "asphalt")

    # Left & right mossy basalt footing plinths (x=2..14 and x=33..45, y=33..45)
    basalt_plinth(cv, 2, 33, 13, 4, 9, seed=101, mossy=True)
    basalt_plinth(cv, 33, 33, 13, 4, 9, seed=102, mossy=True)

    # Stout timber socket posts anchored into plinths
    cv.cylinder34(8, 24, 4, 2, 11, "wood", rim_ramp="cedar", seed=11)
    cv.cylinder34(39, 24, 4, 2, 11, "wood", rim_ramp="cedar", seed=12)
    # Red ochre warpaint bands on timber sockets
    cv.hline(5, 11, 29, cv.c("red", 3))
    cv.hline(5, 11, 30, cv.c("orange", 4))
    cv.hline(36, 42, 29, cv.c("red", 3))
    cv.hline(36, 42, 30, cv.c("orange", 4))

    # Sweeping giant mammoth tusks curving up & crossing at top apex (y=4..15)
    curved_ivory_tusk(
        cv,
        [(8.0, 25.0, 3.4), (6.5, 16.0, 3.0), (14.0, 9.0, 2.5), (25.0, 6.5, 2.0), (34.0, 10.5, 1.2)],
        bands=(0.22, 0.72),
    )
    curved_ivory_tusk(
        cv,
        [(39.0, 25.0, 3.4), (40.5, 16.0, 3.0), (33.0, 9.0, 2.5), (22.0, 6.5, 2.0), (13.0, 10.5, 1.2)],
        bands=(0.22, 0.72),
    )

    # Heavy rope lashing at tusk sockets and central apex cross
    cord_lashing(cv, 5, 23, 7, 4)
    cord_lashing(cv, 36, 23, 7, 4)
    cord_lashing(cv, 20, 4, 8, 6)

    # Central horned beast crest & crimson/teal feathers hanging above archway (y <= 20)
    cv.fill_ellipse(23.5, 8.0, 3.2, 2.5, cv.c("cream", 5))
    cv.set_px(22, 8, cv.c("kuro", 0))
    cv.set_px(25, 8, cv.c("kuro", 0))
    cv.line(20, 6, 17, 3, cv.c("cream", 6))
    cv.line(27, 6, 30, 3, cv.c("cream", 6))
    feather_charm(cv, 17, 11, 7, crimson=True)
    feather_charm(cv, 23, 11, 8, crimson=True)
    feather_charm(cv, 24, 11, 7, crimson=False)
    feather_charm(cv, 30, 11, 7, crimson=True)
    # Side feather charms on outer piers
    feather_charm(cv, 3, 25, 6, crimson=True)
    feather_charm(cv, 44, 25, 6, crimson=True)
    return cv


def draw_02_triceratops_skull_pedestal(ramps: dict[str, list[Color]]) -> Canvas:
    """2. ph-ogv2-triceratops-skull-pedestal (3x2): Fossil Triceratops skull on basalt plinth."""
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.ground_shadow(24.0, 28.0, 20.0, 3.0, "asphalt")

    # Stepped 2-tier volcanic basalt pedestal (wide 3/4 top surface)
    basalt_plinth(cv, 4, 20, 40, 4, 6, seed=201, mossy=True)
    basalt_plinth(cv, 8, 15, 32, 4, 6, seed=202, mossy=True)
    # Red ochre clan chevron motif painted on front basalt face
    for dx in (-8, 0, 8):
        cx = 24 + dx
        cv.line(cx - 2, 24, cx, 22, cv.c("red", 4))
        cv.line(cx + 2, 24, cx, 22, cv.c("red", 3))
        cv.set_px(cx, 24, cv.c("orange", 4))

    # Broad 3/4 scalloped Triceratops neck frill rising at upper-back (x=11..36, y=2..15)
    cv.fill_ellipse(24.0, 9.5, 13.0, 7.2, cv.c("wood", 0))
    cv.fill_ellipse(24.0, 9.5, 12.0, 6.2, cv.c("cream", 4))
    cv.fill_ellipse(22.5, 8.2, 9.5, 4.5, cv.c("cream", 5))
    cv.fill_ellipse(25.5, 10.8, 9.0, 4.0, cv.c("yellow", 3))
    # Marginal bone epoccipital spikes around frill crest
    for ang_deg in range(195, 350, 24):
        rad = math.radians(ang_deg)
        sx = int(round(24.0 + 12.6 * math.cos(rad)))
        sy = int(round(9.5 + 6.6 * math.sin(rad)))
        cv.fill_ellipse(sx, sy, 1.5, 1.3, cv.c("wood", 0))
        cv.set_px(sx, sy, cv.c("cream", 6 if sx < 25 else 4))
    # Paired parietal fenestrae (openings in frill)
    cv.fill_ellipse(19.0, 8.5, 2.3, 1.6, cv.c("kuro", 1))
    cv.fill_ellipse(29.0, 8.5, 2.3, 1.6, cv.c("kuro", 1))

    # Cranium & 3/4 snout projecting forward-down toward viewer (x=16..31, y=9..20)
    snout_pts = [(16, 11), (32, 11), (29, 18), (24, 21), (19, 18)]
    cv.fill_poly([(x, y + 1) for x, y in snout_pts], cv.c("wood", 0))
    cv.fill_poly(snout_pts, cv.c("cream", 4))
    # Lit 3/4 nasal bridge top plane
    cv.fill_poly([(19, 10), (29, 10), (27, 16), (24, 18), (21, 16)], cv.c("cream", 5))
    cv.line(23, 10, 23, 17, cv.c("cream", 6))
    # Dark eye sockets & nostril cavities
    cv.fill_ellipse(19.5, 13.0, 1.8, 1.4, cv.c("kuro", 0))
    cv.fill_ellipse(28.5, 13.0, 1.8, 1.4, cv.c("kuro", 0))
    cv.set_px(22, 17, cv.c("wood", 1))
    cv.set_px(26, 17, cv.c("wood", 1))
    # Hooked rostral parrot-beak tip
    cv.fill_poly([(22, 18), (26, 18), (24, 22)], cv.c("yellow", 2))
    cv.set_px(23, 19, cv.c("cream", 5))

    # Two long sweeping brow horns + sturdy forward nasal horn
    curved_ivory_tusk(cv, [(19.5, 11.0, 1.8), (13.0, 7.5, 1.4), (7.5, 4.5, 0.8)])
    curved_ivory_tusk(cv, [(28.5, 11.0, 1.8), (35.0, 7.5, 1.4), (40.5, 4.5, 0.8)])
    curved_ivory_tusk(cv, [(24.0, 16.5, 1.5), (24.0, 13.0, 1.0)])
    return cv


def draw_03_obsidian_knapping_bench(ramps: dict[str, list[Color]]) -> Canvas:
    """3. ph-ogv2-obsidian-flint-knapping-bench (3x2): Split-log stone-tool knapping workbench."""
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.ground_shadow(24.0, 27.5, 21.0, 3.2, "asphalt")

    # Four stout notched log legs under bench
    for lx in (6, 16, 30, 39):
        cv.cylinder34(lx, 19, 2, 1, 9, "wood", rim_ramp="cedar", seed=lx)
        cord_lashing(cv, lx - 2, 20, 5, 2)

    # Massive split-log 3/4 workbench slab (top plane y=9..17, rough bark front y=17..22)
    cv.box34(3, 9, 42, 8, 5, "floorwood", seed=303, grain="wood")
    # Rough dark bark apron along front edge
    for y in range(18, 22):
        for x in range(4, 44):
            hv = h2d(x, y, 309)
            cv.set_px(x, y, cv.c("wood", 1 if y == 21 else (3 if hv % 3 == 0 else 2)))
    # Heartwood growth-ring lines on sunlit split top plane
    cv.hline(6, 41, 12, cv.c("cedar", 5))
    cv.hline(8, 39, 14, cv.c("floorwood", 4))

    # Tanned hide work-mat draped on left half of bench top
    cv.fill_poly([(6, 10), (21, 10), (22, 16), (18, 20), (8, 20), (5, 16)], cv.c("wood", 0))
    cv.fill_poly([(7, 11), (20, 11), (21, 16), (17, 19), (9, 19), (6, 16)], cv.c("cha", 5))
    cv.hline(8, 19, 12, cv.c("cha", 6))

    # Glossy fractured black-blue obsidian core boulder on bench center (conchoidal glass sheen)
    cv.fill_poly([(22, 15), (24, 7), (29, 6), (33, 10), (32, 15)], cv.c("ink", 0))
    cv.fill_poly([(23, 14), (25, 8), (29, 7), (28, 14)], cv.c("tile", 2))
    cv.fill_poly([(28, 14), (29, 7), (32, 10), (31, 14)], cv.c("kuro", 1))
    cv.line(25, 8, 28, 12, cv.c("glass", 5))
    cv.set_px(26, 8, cv.c("coolwhite", 5))
    cv.set_px(29, 9, cv.c("tile", 4))

    # Chipped obsidian spearhead + lashed stone hand-axe on hide mat
    cv.fill_poly([(9, 14), (13, 11), (15, 14), (12, 15)], cv.c("kuro", 0))
    cv.set_px(12, 12, cv.c("glass", 5))
    cv.set_px(13, 13, cv.c("tile", 3))
    # Stone hand-axe (wooden haft + lashed grey flint head)
    cv.line(14, 16, 20, 12, cv.c("wood", 4), thick=2)
    cv.fill_ellipse(19.5, 12.5, 2.4, 1.8, cv.c("stone", 4))
    cv.set_px(19, 12, cv.c("stone", 6))
    cord_lashing(cv, 17, 12, 2, 2)

    # Deer-antler billet hammer on right side of bench
    curved_ivory_tusk(cv, [(34.0, 14.5, 1.3), (38.0, 12.5, 1.1), (41.5, 13.5, 0.9)])
    cv.line(37, 12, 36, 9, cv.c("cream", 5))

    # Scattered obsidian chips & hammerstone on ground at front-right
    cv.fill_ellipse(34.0, 27.0, 3.0, 2.0, cv.c("stone", 3))
    cv.set_px(33, 26, cv.c("stone", 5))
    for fx, fy in ((24, 26), (27, 28), (29, 26)):
        cv.fill_rect(fx, fy, 2, 2, cv.c("kuro", 0))
        cv.set_px(fx, fy, cv.c("glass", 4))
    return cv


def draw_04_dino_egg_nest(ramps: dict[str, list[Color]]) -> Canvas:
    """4. ph-ogv2-dino-spotted-egg-nest (2x2): Giant spotted dinosaur eggs in fern & grass nest."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 25.5, 13.5, 4.5, "asphalt")

    # Radiating emerald jungle fern fronds around nest base
    for ang in (155, 190, 225, 315, 350, 25):
        fern_frond(cv, 16.0, 19.0, ang, 11, bright=(ang < 240))

    # Thick 3/4 woven dry-straw & mud nest crater
    cv.fill_ellipse(16.0, 20.5, 12.5, 7.2, cv.c("wood", 0))
    cv.fill_ellipse(16.0, 20.0, 11.5, 6.4, cv.c("soil", 2))
    cv.fill_ellipse(16.0, 19.2, 11.0, 5.8, cv.c("straw", 3))
    # Swirling woven straw twigs along outer wreath
    for i in range(28):
        ang = (2.0 * math.pi * i) / 28.0
        rx = 9.8 + (i % 2) * 0.8
        ry = 4.9 + (i % 3) * 0.3
        sx = int(round(16.0 + rx * math.cos(ang)))
        sy = int(round(19.2 + ry * math.sin(ang)))
        cv.set_px(sx, sy, cv.c("straw", 5 if sy < 19 else 2))
        cv.set_px(sx + (1 if i % 2 == 0 else -1), sy, cv.c("yellow", 4 if sy < 20 else 1))

    # Recessed warm dark nest bowl interior
    cv.fill_ellipse(16.0, 18.5, 7.8, 3.8, cv.c("wood", 1))
    cv.fill_ellipse(16.0, 18.8, 6.8, 3.0, cv.c("soil", 1))

    # Three giant 3/4 ovoid dinosaur eggs with turquoise & ochre speckles
    egg_specs = [
        (12.5, 13.5, 4.4, 5.8, "teal"),
        (19.8, 14.0, 4.4, 5.6, "aka"),
        (16.0, 16.5, 4.6, 5.8, "moss"),
    ]
    for ecx, ecy, erx, ery, spot_ramp in egg_specs:
        # Egg contour & 3/4 shaded shell
        for py in range(int(ecy - ery - 1), int(ecy + ery + 2)):
            for px in range(int(ecx - erx - 1), int(ecx + erx + 2)):
                ny = (py - ecy) / ery
                taper = 1.0 - max(0.0, -ny) * 0.28  # narrower top pole
                nx = (px - ecx) / max(0.8, erx * taper)
                d = nx * nx + ny * ny
                if d <= 1.0:
                    if d > 0.78:
                        col = cv.c("wood", 0)
                    else:
                        light = -nx * 0.65 - ny * 0.65
                        if light > 0.42:
                            col = cv.c("cream", 6)
                        elif light > 0.0:
                            col = cv.c("cream", 5)
                        elif light > -0.35:
                            col = cv.c("yellow", 4)
                        else:
                            col = cv.c("straw", 2)
                    cv.set_px(px, py, col)
        # Egg spots & specular glint
        for ox, oy in ((-1, -2), (2, -1), (-2, 1), (1, 2), (0, -3)):
            cv.set_px(int(ecx) + ox, int(ecy) + oy, cv.c(spot_ramp, 3 if ox > 0 else 4))
        cv.set_px(int(ecx) - 2, int(ecy) - 3, cv.c("white", 6))

    # Subtle hatching crack on front-center egg
    cv.line(15, 14, 17, 15, cv.c("wood", 1))
    cv.set_px(17, 16, cv.c("wood", 1))

    # Overlapping front straw wisps cradling bottom of eggs
    for sx in range(9, 24, 2):
        cv.set_px(sx, 21 + (sx % 2), cv.c("straw", 4))
        cv.set_px(sx + 1, 22, cv.c("yellow", 3))
    return cv


def draw_05_shaman_totem_pole(ramps: dict[str, list[Color]]) -> Canvas:
    """5. ph-ogv2-shaman-totem-spirit-pole (2x3): Eagle & cave-bear carved ochre totem pole."""
    cv = Canvas(2, 3, ramps)  # 32x48
    cv.ground_shadow(16.0, 43.5, 11.0, 3.0, "asphalt")

    # Mossy basalt base ring & bone skull offering
    basalt_plinth(cv, 6, 36, 20, 4, 6, seed=501, mossy=True)

    # Carved ancient cedar totem shaft (x=10..21, y=7..38)
    cv.cylinder34(16, 7, 6, 3, 31, "cedar", rim_ramp="floorwood", seed=505)

    # Outstretched carved wooden eagle wings at upper tier (x=2..29, y=10..21)
    left_wing = [(10, 12), (2, 9), (2, 15), (6, 19), (10, 20)]
    right_wing = [(22, 12), (29, 9), (29, 15), (25, 19), (22, 20)]
    for wing in (left_wing, right_wing):
        cv.fill_poly([(x, y + 1) for x, y in wing], cv.c("darkwood", 0))
        cv.fill_poly(wing, cv.c("wood", 4))
    # Painted 3/4 top edge & ochre/turquoise feather tiers on wings
    cv.line(2, 9, 10, 12, cv.c("floorwood", 5))
    cv.line(29, 9, 22, 12, cv.c("floorwood", 5))
    for wy, rmp in ((12, "red"), (15, "teal"), (17, "cream")):
        cv.hline(3, 9, wy, cv.c(rmp, 4))
        cv.hline(23, 28, wy, cv.c(rmp, 3))
    feather_charm(cv, 4, 18, 6, crimson=True)
    feather_charm(cv, 27, 18, 6, crimson=True)

    # Upper Tier Face (y=9..20): Thunder-Eagle with turquoise eyes & hooked golden beak
    cv.hline(11, 20, 11, cv.c("red", 4))
    cv.fill_rect(12, 12, 3, 2, cv.c("teal", 5))
    cv.fill_rect(17, 12, 3, 2, cv.c("teal", 4))
    cv.set_px(13, 13, cv.c("kuro", 0))
    cv.set_px(18, 13, cv.c("kuro", 0))
    # Projecting 3D hooked eagle beak
    cv.fill_poly([(14, 14), (18, 14), (16, 20)], cv.c("darkwood", 0))
    cv.fill_poly([(14, 14), (17, 14), (16, 19)], cv.c("orange", 4))
    cv.set_px(15, 15, cv.c("yellow", 5))

    # Divider cordage & ochre chevron band (y=21..23)
    cord_lashing(cv, 10, 21, 12, 2)

    # Lower Tier Face (y=24..36): Snarling Cave-Bear with bone fangs & red warpaint
    cv.fill_ellipse(12.0, 24.5, 2.0, 1.8, cv.c("wood", 3))
    cv.fill_ellipse(20.0, 24.5, 2.0, 1.8, cv.c("wood", 2))
    cv.hline(12, 19, 26, cv.c("red", 4))
    cv.set_px(13, 27, cv.c("yellow", 5))
    cv.set_px(18, 27, cv.c("yellow", 5))
    # Snarling maw with ivory fangs
    cv.fill_rect(12, 30, 8, 5, cv.c("darkwood", 0))
    cv.hline(12, 19, 30, cv.c("red", 3))
    for fx in (13, 15, 17, 19):
        cv.set_px(fx, 31, cv.c("cream", 6))
        cv.set_px(fx, 33, cv.c("cream", 5))

    # Top crown feathers rising from elliptical wood top plane
    feather_charm(cv, 14, 2, 5, crimson=True)
    feather_charm(cv, 16, 1, 6, crimson=False)
    feather_charm(cv, 18, 2, 5, crimson=True)
    return cv


def draw_06_hide_stretching_rack(ramps: dict[str, list[Color]]) -> Canvas:
    """6. ph-ogv2-mammoth-hide-stretching-rack (3x2): Log frame with laced mammoth hide."""
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.ground_shadow(23.0, 27.5, 20.0, 3.0, "asphalt")

    # Rear diagonal A-frame support struts (visible behind hide for clear 3/4 depth)
    cv.line(10, 6, 16, 26, cv.c("darkwood", 1), thick=2)
    cv.line(35, 6, 40, 26, cv.c("darkwood", 1), thick=2)
    # Base log skids running front-to-back in 3/4
    cv.box34(4, 24, 9, 3, 3, "wood", seed=601, grain="wood")
    cv.box34(31, 24, 9, 3, 3, "wood", seed=602, grain="wood")

    # Stretched scalloped mammoth/spotted pelt suspended inside frame (x=10..34, y=8..24)
    hide_pts = [
        (11, 9), (17, 10), (22, 9), (27, 10), (33, 9),
        (32, 15), (34, 22), (27, 23), (22, 24), (16, 23), (10, 22), (12, 15),
    ]
    # Sinew tension cords radiating from pelt corners/edges to frame
    for hx, hy, fx, fy in (
        (11, 9, 7, 6), (17, 10, 17, 6), (27, 10, 27, 6), (33, 9, 36, 6),
        (12, 15, 7, 15), (32, 15, 36, 15),
        (10, 22, 7, 24), (16, 23, 16, 26), (27, 23, 27, 26), (34, 22, 36, 24),
    ):
        cv.line(hx, hy, fx, fy, cv.c("straw", 4))

    cv.fill_poly([(x, y + 1) for x, y in hide_pts], cv.c("darkwood", 0))
    cv.fill_poly(hide_pts, cv.c("cream", 4))  # pale rawhide rim
    inner_pts = [
        (13, 11), (22, 10), (31, 11), (30, 16), (31, 21), (22, 22), (13, 21), (14, 16),
    ]
    cv.fill_poly(inner_pts, cv.c("cha", 5))
    # Warm 3/4 top-left fur sheen & primal mammoth/beast spots
    cv.fill_ellipse(19.0, 14.0, 5.0, 3.0, cv.c("cha", 6))
    for sx, sy, sr in ((16, 13, 1.5), (24, 13, 1.8), (20, 18, 2.0), (27, 18, 1.5), (15, 19, 1.3)):
        cv.fill_ellipse(sx, sy, sr, sr * 0.8, cv.c("wood", 2))

    # Main 3/4 log frame: left/right upright posts + top & bottom crossbars with 3/4 top planes
    cv.cylinder34(7, 4, 2, 1, 22, "cedar", rim_ramp="floorwood", seed=61)
    cv.cylinder34(36, 4, 2, 1, 22, "cedar", rim_ramp="floorwood", seed=62)
    log_beam_h(cv, 4, 4, 36, thick=4, seed=63)
    log_beam_h(cv, 5, 24, 34, thick=3, seed=64)
    cord_lashing(cv, 5, 4, 5, 4)
    cord_lashing(cv, 34, 4, 5, 4)

    # Side wooden chopping stump with obsidian hide-scraper tool at right (x=39..46)
    cv.cylinder34(42, 20, 3, 2, 7, "wood", rim_ramp="floorwood", seed=65)
    cv.fill_ellipse(42.0, 19.0, 2.0, 1.2, cv.c("kuro", 1))
    cv.set_px(41, 18, cv.c("glass", 5))
    return cv


def draw_07_volcanic_lava_brazier(ramps: dict[str, list[Color]]) -> Canvas:
    """7. ph-ogv2-volcanic-lava-brazier-bowl (2x2): Basalt mortar brazier with glowing lava coals."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 26.5, 12.5, 3.5, "asphalt")

    # Ring of scorched volcanic hearth pebbles & warm ember bounce on ground
    for px, py in ((6, 25), (10, 27), (22, 27), (26, 25)):
        cv.fill_ellipse(px, py, 2.2, 1.4, cv.c("kuro", 1))
        cv.set_px(px, py - 1, cv.c("stone", 3))

    # Three carved basalt claw feet under bowl
    for fx in (8, 16, 24):
        cv.box34(fx - 2, 22, 5, 2, 5, "kuro", seed=fx, grain="stone")

    # Squat heavy 3/4 carved volcanic basalt cauldron bowl (x=4..27, y=10..24)
    for y in range(11, 25):
        t = (y - 11) / 13.0
        half_w = int(round(12.0 * math.sqrt(max(0.15, 1.0 - (t * 0.72) ** 2))))
        for dx in range(-half_w, half_w + 1):
            x = 16 + dx
            if abs(dx) == half_w or y == 24:
                col = cv.c("kuro", 0)
            else:
                u = dx / max(1.0, float(half_w))
                hv = h2d(x, y, 707)
                # Carved glowing magma fissure runes on basalt belly
                if 16 <= y <= 20 and abs(dx) in (0, 6) and hv % 2 == 0:
                    col = cv.c("orange", 4 if y == 17 else 2)
                elif u < -0.35:
                    col = cv.c("stone", 3 if hv % 4 != 0 else 4)
                elif u < 0.35:
                    col = cv.c("kuro", 3 if y < 19 else 2)
                else:
                    col = cv.c("kuro", 1)
            cv.set_px(x, y, col)

    # Thick chiseled 3/4 elliptical basalt rim top plane (y=7..15)
    cv.fill_ellipse(16.0, 11.0, 12.5, 5.2, cv.c("kuro", 0))
    cv.fill_ellipse(16.0, 11.0, 11.5, 4.4, cv.c("stone", 4))
    cv.fill_ellipse(15.2, 10.5, 10.5, 3.8, cv.c("stone", 5))
    # Warm inner bevel lit by lava
    cv.fill_ellipse(16.0, 11.2, 9.5, 3.4, cv.c("red", 2))

    # Molten incandescent lava & cracked basalt coal crust inside bowl
    cv.fill_ellipse(16.0, 11.4, 8.6, 2.9, cv.c("red", 4))
    cv.fill_ellipse(16.0, 11.4, 7.0, 2.2, cv.c("orange", 4))
    cv.fill_ellipse(15.5, 11.2, 4.5, 1.5, cv.c("rooftile", 6))
    # Dark cooled crust islands floating on bright magma cracks
    for cx_c, cy_c in ((11, 11), (15, 12), (20, 11), (18, 10)):
        cv.fill_rect(cx_c, cy_c, 2, 2, cv.c("kuro", 1))

    # Rising flame tongues & ember sparks
    cv.flame(14, 11, 7, "orange", "rooftile")
    cv.flame(18, 11, 5, "red", "orange")
    for sx, sy in ((11, 5), (16, 2), (20, 4), (22, 7)):
        cv.set_px(sx, sy, cv.c("rooftile", 6 if sy <= 4 else 5))
    return cv


def draw_08_amber_totem_boulder(ramps: dict[str, list[Color]]) -> Canvas:
    """8. ph-ogv2-amber-resin-totem-boulder (2x3): Mossy jungle boulder with insect-in-amber crystal."""
    cv = Canvas(2, 3, ramps)  # 32x48
    cv.ground_shadow(16.5, 43.0, 13.0, 3.8, "asphalt")

    # Stepped rugged 3/4 jungle crag boulder base & shoulder (y=18..44)
    basalt_plinth(cv, 3, 32, 26, 5, 8, seed=801, mossy=True)
    basalt_plinth(cv, 5, 21, 22, 6, 12, seed=802, mossy=True)

    # Small fern shoots sprouting from boulder crevices
    fern_frond(cv, 6.0, 33.0, 200, 6, bright=True)
    fern_frond(cv, 26.0, 34.0, 340, 6, bright=False)

    # Secondary smaller golden amber nodules on right & lower-left
    cv.crystal_spire(8, 28, 3, 9, "orange", tilt=-2)
    cv.crystal_spire(24, 27, 3, 10, "rooftile", tilt=2)

    # Main giant translucent golden-amber dome/prism (x=9..23, y=5..26) with clear 3/4 top facet
    amber_outer = [(16, 4), (22, 8), (23, 19), (19, 25), (12, 25), (9, 18), (10, 8)]
    cv.fill_poly([(x, y + 1) for x, y in amber_outer], cv.c("orange", 0))
    cv.fill_poly(amber_outer, cv.c("orange", 3))

    # 3/4 faceted top plane of main amber block (bright honey-gold)
    top_facet = [(16, 5), (21, 8), (18, 12), (12, 12), (11, 8)]
    cv.fill_poly(top_facet, cv.c("rooftile", 6))
    # Left lit vertical facet vs right deeper honey-red facet
    cv.fill_poly([(11, 9), (16, 12), (16, 24), (12, 24), (10, 18)], cv.c("orange", 4))
    cv.fill_poly([(16, 12), (21, 9), (22, 18), (19, 24), (16, 24)], cv.c("rooftile", 4))
    # Internal golden subsurface glow core
    cv.fill_ellipse(16.0, 16.5, 4.2, 5.2, cv.c("orange", 5))
    cv.fill_ellipse(15.5, 15.5, 2.8, 3.5, cv.c("rooftile", 6))

    # Preserved ancient prehistoric dragonfly/beetle silhouette suspended inside amber!
    cv.line(15, 13, 17, 19, cv.c("wood", 0))  # insect body
    cv.set_px(15, 13, cv.c("red", 0))         # head
    cv.line(12, 14, 19, 15, cv.c("orange", 1))  # forewings
    cv.line(12, 16, 19, 17, cv.c("orange", 1))  # hindwings

    # Crisp specular facet ridge highlights
    cv.line(11, 8, 16, 12, cv.c("white", 6))
    cv.line(16, 12, 21, 8, cv.c("yellow", 5))
    cv.line(16, 12, 16, 23, cv.c("yellow", 5))
    # Dripping golden resin beads on rock face
    for rx, ry in ((11, 26), (12, 28), (20, 26)):
        cv.set_px(rx, ry, cv.c("orange", 4))
        cv.set_px(rx, ry + 1, cv.c("rooftile", 5))
    return cv


def draw_09_ribcage_meat_smoker(ramps: dict[str, list[Color]]) -> Canvas:
    """9. ph-ogv2-giant-ribcage-meat-smoker (3x2): Stone firepit & giant ribcage meat smoker."""
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.ground_shadow(24.0, 27.5, 20.5, 3.5, "asphalt")

    # Oval 3/4 river-cobble & basalt firepit ring (y=19..29)
    cv.fill_ellipse(24.0, 24.0, 18.5, 5.2, cv.c("kuro", 0))
    cv.fill_ellipse(24.0, 23.8, 16.5, 4.0, cv.c("kuro", 1))
    # glowing coal bed inside pit
    cv.fill_ellipse(24.0, 23.8, 13.5, 2.8, cv.c("red", 3))
    cv.fill_ellipse(24.0, 23.8, 9.5, 1.9, cv.c("orange", 4))
    cv.fill_ellipse(23.0, 23.6, 5.5, 1.1, cv.c("rooftile", 6))
    # Individual rounded 3/4 hearth stones around the ring
    for i in range(14):
        ang = (2.0 * math.pi * i) / 14.0
        sx = int(round(24.0 + 16.8 * math.cos(ang)))
        sy = int(round(24.0 + 4.3 * math.sin(ang)))
        cv.fill_ellipse(sx, sy, 2.5, 1.7, cv.c("kuro", 0))
        cv.fill_ellipse(sx, sy - 0.3, 1.8, 1.1, cv.c("stone", 4 if sy < 24 else 3))

    # Forked wooden side Y-posts (left x=6, right x=41)
    for px in (6, 41):
        cv.cylinder34(px, 9, 2, 1, 16, "wood", rim_ramp="cedar", seed=px)
        cv.line(px, 11, px - 2, 7, cv.c("wood", 4), thick=2)
        cv.line(px, 11, px + 2, 7, cv.c("wood", 3), thick=2)

    # Four giant curved ivory beast ribs arching over the firepit as a smoking dome
    for rx_off in (-10, -4, 4, 10):
        bx = 24 + rx_off
        curved_ivory_tusk(
            cv,
            [(bx - 5.0, 22.0, 1.1), (bx - 3.0, 11.0, 1.4), (bx + 2.0, 5.5, 1.3), (bx + 5.0, 18.0, 1.0)],
        )

    # Horizontal greenwood spit pole resting across Y-forks & rib apex
    log_beam_h(cv, 4, 8, 40, thick=3, seed=909)

    # Two plump 3/4 smoked dinosaur/mammoth meat haunches hanging over coals
    for mx in (17, 30):
        # Bone shank protruding top & bottom
        cv.vline(mx, 10, 20, cv.c("cream", 5))
        cv.set_px(mx - 1, 20, cv.c("cream", 6))
        cv.set_px(mx + 1, 20, cv.c("cream", 4))
        # Glazed roasted meat cut
        cv.fill_ellipse(mx, 15.0, 4.2, 3.6, cv.c("brick", 0))
        cv.fill_ellipse(mx, 15.0, 3.4, 2.8, cv.c("red", 3))
        cv.fill_ellipse(mx - 0.8, 14.2, 2.0, 1.6, cv.c("orange", 4))
        cv.set_px(mx - 1, 13, cv.c("rooftile", 6))
        cord_lashing(cv, mx - 1, 8, 3, 3)

    # Flickering low flames & pale smoke wisps
    cv.flame(24, 23, 5, "orange", "rooftile")
    for sx, sy in ((21, 3), (22, 1), (33, 4), (34, 2)):
        cv.set_px(sx, sy, cv.c("coolwhite", 4))
    return cv


def draw_10_megalith_dolmen(ramps: dict[str, list[Color]]) -> Canvas:
    """10. ph-ogv2-megalith-dolmen-trilithon (3x3): Mossy prehistoric table dolmen megalith."""
    cv = Canvas(3, 3, ramps)  # 48x48
    cv.ground_shadow(24.5, 43.0, 21.0, 4.0, "asphalt")

    # Earthen mound, stone scatter & jungle ferns around base
    cv.fill_ellipse(24.0, 41.5, 20.0, 4.2, cv.c("soil", 2))
    fern_frond(cv, 5.0, 40.0, 210, 7, bright=True)
    fern_frond(cv, 43.0, 40.0, 330, 7, bright=False)

    # Dark shadowed chamber interior between orthostat pillars + glowing small ochre offering bowl
    cv.fill_rect(14, 24, 20, 17, cv.c("kuro", 0))
    cv.fill_ellipse(24.0, 39.0, 3.5, 1.8, cv.c("stone", 2))
    cv.fill_ellipse(24.0, 38.5, 2.2, 1.0, cv.c("orange", 4))
    cv.set_px(24, 38, cv.c("rooftile", 6))

    # Two massive upright weathered monolith pillars (left x=6..16, right x=31..41, y=20..42)
    basalt_plinth(cv, 6, 20, 11, 4, 19, seed=1001, mossy=True)
    basalt_plinth(cv, 31, 20, 11, 4, 19, seed=1002, mossy=True)
    # Carved red-ochre spiral sun petroglyph on left monolith front face
    for dx, dy in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)):
        cv.set_px(11 + dx, 31 + dy, cv.c("red", 4))
    cv.set_px(11, 31, cv.c("orange", 5))

    # Enormous broad 3/4 capstone boulder slab (x=2..45, y=4..23) with rich sunlit top plane!
    cap_top = [(7, 5), (39, 4), (45, 10), (43, 17), (10, 18), (2, 12)]
    cap_front = [(2, 12), (10, 18), (43, 17), (45, 10), (44, 21), (39, 23), (8, 23), (3, 19)]

    cv.fill_poly(cap_front, cv.c("kuro", 0))
    # Shaded vertical rock front thickness (y=17..23)
    for y in range(13, 23):
        for x in range(3, 45):
            if cv.get_px(x, y) != TRANSPARENT:
                hv = h2d(x, y, 1007)
                idx = 3 if x < 26 else 2
                if y >= 21 or x <= 3 or x >= 44:
                    idx = 0
                elif hv % 7 == 0:
                    idx = 1
                cv.set_px(x, y, cv.c("stone", idx))

    # Broad sunlit 3/4 weathered granite/basalt top plane (y=4..18)
    cv.fill_poly(cap_top, cv.c("stone", 0))
    inner_top = [(8, 6), (38, 5), (43, 10), (41, 16), (11, 17), (4, 12)]
    cv.fill_poly(inner_top, cv.c("stone", 4))
    for y in range(5, 18):
        for x in range(4, 44):
            if cv.get_px(x, y) == cv.c("stone", 4):
                hv = h2d(x, y, 1013)
                if y <= 9 and x <= 28:
                    cv.set_px(x, y, cv.c("stone", 5 if hv % 5 != 0 else 6))
                elif hv % 9 == 0:
                    cv.set_px(x, y, cv.c("cream", 3))
                elif hv % 13 == 0:
                    cv.set_px(x, y, cv.c("stone", 2))
    # Bevel lip highlight along front edge of capstone top plane
    cv.line(4, 12, 11, 17, cv.c("stone", 6))
    cv.line(11, 17, 36, 16, cv.c("stone", 6))
    # Natural fracture fissure across capstone top
    cv.line(23, 6, 26, 16, cv.c("stone", 1))

    # Lush emerald moss cushions draped across capstone top-left & hanging over lip
    cv.fill_ellipse(14.0, 9.5, 6.0, 3.2, cv.c("moss", 3))
    cv.fill_ellipse(13.0, 9.0, 4.5, 2.2, cv.c("foliage", 5))
    cv.fill_ellipse(34.0, 14.5, 4.5, 2.2, cv.c("moss", 3))
    cv.fill_ellipse(33.5, 14.0, 3.0, 1.5, cv.c("green", 4))
    for mx in (12, 14, 16, 33, 35):
        cv.vline(mx, 16, 19 + (mx % 2), cv.c("foliage", 3))
    return cv


def draw_11_hollow_log_war_drums(ramps: dict[str, list[Color]]) -> Canvas:
    """11. ph-ogv2-hollow-log-war-drum-pair (2x2): Hollowed log war drums with rawhide heads & bone beaters."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 26.5, 13.0, 3.5, "asphalt")

    # Drum 1 (Back-left large war drum: cx=11, y_top=8, rx=8, ry=4, body_h=16)
    cv.cylinder34(11, 8, 8, 4, 16, "wood", rim_ramp="cream", seed=1101)
    # Taut rawhide top drumhead with red ochre spiral emblem
    cv.fill_ellipse(11.0, 8.0, 6.8, 3.0, cv.c("cream", 5))
    cv.fill_ellipse(10.2, 7.6, 4.5, 1.8, cv.c("cream", 6))
    cv.stroke_ellipse(11.0, 8.0, 3.2, 1.4, cv.c("red", 3))
    cv.set_px(11, 8, cv.c("red", 4))
    # Zigzag sinew tension cords & scalloped hide collar on large drum body
    for x in range(4, 19):
        cv.set_px(x, 11 + (x % 2), cv.c("cream", 4))
        wy = 14 + abs((x % 4) - 2)
        cv.set_px(x, wy, cv.c("straw", 4 if x < 13 else 2))
        cv.set_px(x, 20, cv.c("red", 3 if x < 13 else 2))

    # Drum 2 (Front-right medium rhythm drum: cx=22, y_top=13, rx=6, ry=3, body_h=12)
    cv.cylinder34(22, 13, 6, 3, 12, "floorwood", rim_ramp="cream", seed=1102)
    cv.fill_ellipse(22.0, 13.0, 4.8, 2.1, cv.c("yellow", 4))
    cv.fill_ellipse(21.3, 12.7, 3.0, 1.2, cv.c("cream", 6))
    cv.set_px(22, 13, cv.c("red", 4))
    for x in range(17, 28):
        cv.set_px(x, 16 + (x % 2), cv.c("cream", 4))
        wy = 18 + abs((x % 4) - 2)
        cv.set_px(x, wy, cv.c("straw", 4 if x < 23 else 2))

    # Two bone-knobbed drumsticks (one resting across big drumhead, one leaning at front)
    cv.line(6, 10, 16, 6, cv.c("floorwood", 5))
    cv.fill_ellipse(16.0, 6.0, 1.5, 1.2, cv.c("cream", 6))
    cv.line(9, 27, 17, 22, cv.c("wood", 5))
    cv.fill_ellipse(17.0, 22.0, 1.6, 1.3, cv.c("cream", 6))
    return cv


def draw_12_cycad_fern_clump(ramps: dict[str, list[Color]]) -> Canvas:
    """12. ph-ogv2-cycad-giant-fern-clump (2x2): Cone-bearing cycad & giant prehistoric ferns."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 27.0, 12.5, 3.5, "asphalt")

    # Rich jungle humus mound & mossy volcanic stones at base
    cv.fill_ellipse(16.0, 26.0, 11.0, 3.2, cv.c("soil", 1))
    cv.fill_ellipse(9.5, 25.5, 3.5, 2.0, cv.c("stone", 3))
    cv.set_px(9, 24, cv.c("moss", 4))

    # Lower-tier broad jungle fern fronds & curled fiddlehead shoots
    for ang in (150, 175, 205, 335, 5, 30):
        fern_frond(cv, 15.0, 21.0, ang, 12, bright=(ang <= 205), ramp="green")

    # Stout diamond-scaled prehistoric cycad trunk (x=11..19, y=15..26)
    cv.cylinder34(15, 15, 4, 2, 11, "wood", rim_ramp="cha", seed=1201)
    for y in range(16, 26, 2):
        for x in range(12, 19, 2):
            cv.set_px(x + ((y // 2) % 2), y, cv.c("cha", 5 if x < 16 else 3))

    # Upper rosette of arching emerald cycad fronds (back fronds first, then cone, then front fronds)
    for ang in (210, 238, 270, 302, 330):
        fern_frond(cv, 15.0, 13.0, ang, 11, bright=(ang < 285), ramp="foliage")

    # Central golden-orange scaly cycad seed cone (strobilus) in 3/4 view!
    cv.fill_ellipse(15.0, 11.5, 3.2, 4.5, cv.c("orange", 1))
    cv.fill_ellipse(15.0, 11.5, 2.4, 3.7, cv.c("orange", 4))
    for cy in range(9, 15, 2):
        cv.set_px(14, cy, cv.c("rooftile", 6))
        cv.set_px(16, cy + 1, cv.c("orange", 3))

    # Front cascading cycad fronds + bright curled lime fiddleheads
    for ang in (135, 70, 110, 45):
        fern_frond(cv, 15.0, 14.5, ang, 9, bright=(ang > 85), ramp="foliage")

    # Unfurling spiral fiddlehead fern shoots on right
    cv.line(22, 25, 25, 18, cv.c("green", 4))
    cv.fill_ellipse(25.5, 17.5, 2.0, 2.0, cv.c("green", 5))
    cv.set_px(25, 17, cv.c("foliage", 2))
    return cv


def draw_13_bone_spear_shield_rack(ramps: dict[str, list[Color]]) -> Canvas:
    """13. ph-ogv2-bone-spear-shield-rack (3x2): Log weapon rack with obsidian spears, turtle shield & axes."""
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.ground_shadow(24.0, 27.5, 20.5, 3.0, "asphalt")

    # Twin 3/4 notched timber base skids + upright A-frame posts + horizontal crossbars
    cv.box34(4, 24, 9, 3, 3, "wood", seed=1301, grain="wood")
    cv.box34(35, 24, 9, 3, 3, "wood", seed=1302, grain="wood")
    cv.cylinder34(8, 7, 2, 1, 18, "wood", rim_ramp="cedar", seed=1303)
    cv.cylinder34(39, 7, 2, 1, 18, "wood", rim_ramp="cedar", seed=1304)
    log_beam_h(cv, 5, 10, 38, thick=3, seed=1305)
    log_beam_h(cv, 5, 21, 38, thick=3, seed=1306)
    cord_lashing(cv, 6, 10, 4, 3)
    cord_lashing(cv, 37, 10, 4, 3)

    # Left section (x=11..19): Three tall obsidian & barbed-bone spears
    for idx_s, sx in enumerate((12, 16, 19)):
        cv.vline(sx, 6, 26, cv.c("floorwood", 5 if idx_s == 0 else 4))
        cv.vline(sx + 1, 6, 26, cv.c("wood", 1))
        if idx_s != 1:
            # Glossy black-blue obsidian spearhead
            cv.fill_poly([(sx, 1), (sx - 2, 6), (sx + 2, 6)], cv.c("kuro", 0))
            cv.line(sx, 2, sx - 1, 5, cv.c("glass", 5))
            cv.set_px(sx + 1, 5, cv.c("tile", 3))
        else:
            # Barbed bleached ivory harpoon spearhead
            cv.vline(sx, 1, 6, cv.c("cream", 6))
            cv.set_px(sx - 1, 3, cv.c("cream", 5))
            cv.set_px(sx + 1, 4, cv.c("cream", 4))
        cord_lashing(cv, sx - 1, 6, 3, 2)
        if idx_s == 0:
            feather_charm(cv, sx - 2, 7, 5, crimson=True)

    # Centerpiece (x=21..32, y=10..26): Convex 3/4 Giant-Tortoise Carapace Shield!
    cv.fill_ellipse(26.5, 18.0, 6.2, 7.6, cv.c("darkwood", 0))
    cv.fill_ellipse(26.5, 18.0, 5.3, 6.7, cv.c("midori", 3))
    cv.fill_ellipse(25.5, 16.5, 3.8, 4.8, cv.c("midori", 5))
    # Hexagonal tortoise scute seams + red ochre warpaint chevrons + central ivory boss
    for sy in (14, 18, 22):
        cv.hline(23, 30, sy, cv.c("midori", 1))
    cv.vline(24, 13, 23, cv.c("midori", 1))
    cv.vline(29, 13, 23, cv.c("midori", 1))
    cv.line(23, 16, 26, 13, cv.c("red", 4))
    cv.line(30, 16, 27, 13, cv.c("red", 4))
    cv.fill_ellipse(26.5, 18.0, 1.8, 1.8, cv.c("cream", 6))
    cv.set_px(26, 18, cv.c("orange", 4))

    # Right section (x=33..37): Heavy lashed basalt war-axe & jawbone club
    cv.vline(35, 7, 26, cv.c("cedar", 5))
    cv.fill_poly([(31, 6), (35, 7), (35, 10), (31, 11)], cv.c("kuro", 1))
    cv.line(31, 6, 31, 11, cv.c("stone", 5))
    cv.fill_poly([(35, 7), (39, 6), (38, 10), (35, 9)], cv.c("cream", 5))
    cord_lashing(cv, 34, 7, 3, 3)
    return cv


def draw_14_ochre_pigment_mortars(ramps: dict[str, list[Color]]) -> Canvas:
    """14. ph-ogv2-ochre-pigment-mortar-stones (2x2): Grinding slab with red/blue/gold mineral mortars."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 26.0, 13.5, 4.0, "asphalt")

    # Broad flat-topped 3/4 river-stone grinding quern slab (x=2..29, y=13..27)
    slab_top = [(6, 13), (25, 12), (29, 17), (26, 23), (5, 23), (2, 18)]
    cv.fill_poly([(x, y + 3) for x, y in slab_top], cv.c("kuro", 0))
    for dy in (2, 1):
        cv.fill_poly([(x, y + dy) for x, y in slab_top], cv.c("stone", 2 if dy == 2 else 3))
    cv.fill_poly(slab_top, cv.c("stone", 0))
    inner_slab = [(7, 14), (24, 13), (28, 17), (25, 22), (6, 22), (3, 18)]
    cv.fill_poly(inner_slab, cv.c("stone", 4))
    cv.line(6, 22, 25, 22, cv.c("stone", 5))

    # Crushed red-ochre swirl & muller stone on left side of grinding slab
    cv.fill_ellipse(9.5, 18.0, 3.8, 2.2, cv.c("red", 3))
    cv.fill_ellipse(9.0, 17.8, 2.4, 1.3, cv.c("orange", 4))
    cv.fill_ellipse(11.5, 16.5, 2.0, 1.5, cv.c("stone", 5))

    # Three 3/4 carved basalt/bone pigment mortar bowls (Red Ochre, Azurite Blue, Yellow Ochre)
    mortars = [
        (14, 9, 5, 3, 5, "red", 4, 5),     # back-center crimson ochre bowl
        (22, 12, 5, 3, 5, "teal", 4, 5),   # right turquoise-blue mineral bowl
        (17, 18, 4, 2, 4, "orange", 4, 5), # front golden-ochre bowl
    ]
    for mcx, mcy, mrx, mry, mh, p_ramp, p_lo, p_hi in mortars:
        cv.cylinder34(mcx, mcy, mrx, mry, mh, "kuro", rim_ramp="stone", seed=mcx * 7)
        cv.fill_ellipse(mcx, mcy, mrx - 1.4, max(1.0, mry - 1.0), cv.c(p_ramp, p_lo))
        cv.fill_ellipse(mcx - 0.6, mcy - 0.3, max(1.0, mrx - 2.6), max(0.8, mry - 1.5), cv.c(p_ramp, p_hi))

    # Stone pestle sticking out of red ochre mortar + bone bristle paintbrush at front
    cv.line(15, 8, 18, 4, cv.c("stone", 5), thick=2)
    cv.line(6, 26, 15, 25, cv.c("cream", 5))
    cv.fill_rect(15, 25, 3, 2, cv.c("straw", 3))
    cv.set_px(17, 25, cv.c("red", 4))
    return cv


def draw_15_sabertooth_trophy_post(ramps: dict[str, list[Color]]) -> Canvas:
    """15. ph-ogv2-sabertooth-fang-trophy-post (1x2): Timber post with sabertooth skull & feathers."""
    cv = Canvas(1, 2, ramps)  # 16x32
    cv.ground_shadow(8.0, 28.5, 6.0, 2.2, "asphalt")

    # Mossy stone collar around base of post
    basalt_plinth(cv, 2, 23, 12, 3, 5, seed=1501, mossy=True)

    # Stout peeled cedar post rising vertically
    cv.cylinder34(8, 11, 2, 1, 14, "wood", rim_ramp="cedar", seed=1502)
    # Red-ochre cloth/hide wrap & dangling feathers below skull
    cv.fill_rect(6, 15, 5, 4, cv.c("red", 3))
    cv.hline(6, 10, 16, cv.c("orange", 4))
    feather_charm(cv, 4, 13, 7, crimson=True)
    feather_charm(cv, 12, 13, 7, crimson=False)

    # Fierce 3/4 Smilodon (sabertooth cat) bleached skull (x=2..13, y=3..13)
    skull_pts = [(4, 4), (11, 4), (13, 8), (11, 12), (5, 12), (3, 8)]
    cv.fill_poly([(x, y + 1) for x, y in skull_pts], cv.c("wood", 0))
    cv.fill_poly(skull_pts, cv.c("cream", 4))
    # Lit 3/4 top cranial dome & snout bridge
    cv.fill_poly([(5, 4), (10, 4), (11, 8), (5, 8)], cv.c("cream", 6))
    cv.vline(8, 5, 11, cv.c("cream", 6))
    # Dark eye sockets & nasal cavity
    cv.fill_rect(4, 8, 2, 2, cv.c("kuro", 0))
    cv.fill_rect(10, 8, 2, 2, cv.c("kuro", 0))
    cv.set_px(8, 10, cv.c("wood", 1))

    # Iconic twin long curved ivory saber-fangs projecting downward!
    for fx, curve_dx in ((5, -1), (11, 1)):
        cv.vline(fx, 11, 17, cv.c("wood", 0))
        cv.vline(fx + curve_dx, 14, 18, cv.c("wood", 0))
        cv.vline(fx, 11, 15, cv.c("cream", 6))
        cv.vline(fx + curve_dx, 14, 17, cv.c("cream", 5))
    return cv


def draw_16_tar_pit_bone_pool(ramps: dict[str, list[Color]]) -> Canvas:
    """16. ph-ogv2-tar-pit-bubbling-bone-pool (3x2): Bubbling black tar pit with half-sunk fossil ribs."""
    cv = Canvas(3, 2, ramps)  # 48x32

    # Irregular 3/4 volcanic mud, cracked asphalt & mossy bank rim (x=2..45, y=7..30)
    cv.fill_ellipse(24.0, 20.0, 21.5, 10.2, cv.c("soil", 0))
    cv.fill_ellipse(24.0, 19.2, 20.5, 9.4, cv.c("earth", 2))
    cv.fill_ellipse(23.5, 18.5, 19.2, 8.4, cv.c("soil", 4))
    # Moss & dry grass tufts around outer bank
    fern_frond(cv, 6.0, 15.0, 195, 5, bright=True)
    fern_frond(cv, 42.0, 22.0, 345, 5, bright=False)
    for i in range(18):
        ang = (2.0 * math.pi * i) / 18.0
        bx = int(round(24.0 + 18.5 * math.cos(ang)))
        by = int(round(19.0 + 8.0 * math.sin(ang)))
        cv.fill_ellipse(bx, by, 2.2, 1.3, cv.c("stone" if i % 3 == 0 else "soil", 3 if by < 19 else 1))

    # Recessed 3/4 bank inner wall (visible at back-top y=10..15) + glossy viscous tar surface!
    cv.fill_ellipse(24.0, 19.2, 16.5, 6.8, cv.c("kuro", 2))
    cv.fill_ellipse(24.0, 20.0, 16.0, 6.0, cv.c("ink", 0))
    cv.fill_ellipse(24.0, 20.2, 14.2, 5.0, cv.c("kuro", 0))
    # Viscous oil-sheen ripples (zero #000000 — uses kuro/ink/tile!)
    cv.stroke_ellipse(22.0, 20.0, 10.5, 3.4, cv.c("tile", 1))
    cv.hline(14, 21, 18, cv.c("tile", 3))
    cv.hline(27, 34, 22, cv.c("tile", 2))

    # Half-submerged bleached fossil ribcage arcs emerging from tar (tar-stained bases)
    for rx in (15, 19, 23):
        curved_ivory_tusk(cv, [(rx, 20.0, 1.0), (rx - 1.0, 13.0, 1.2), (rx + 2.5, 9.5, 0.9)])
        # Dark tar meniscus clinging to base of each rib
        cv.fill_ellipse(rx, 20.2, 2.2, 0.9, cv.c("tile", 2))
        cv.hline(rx - 1, rx + 1, 19, cv.c("kuro", 0))

    # Half-sunk horned jawbone at right of pool
    curved_ivory_tusk(cv, [(30.0, 21.0, 1.1), (34.0, 16.5, 1.2), (36.5, 13.0, 0.8)])
    cv.hline(29, 32, 21, cv.c("kuro", 0))

    # Glossy spherical tar bubbles (curved specular highlights)
    bubbles = [(12.0, 21.0, 2.6, 2.0), (26.5, 22.5, 3.2, 2.4), (33.5, 19.5, 2.0, 1.6)]
    for bcx, bcy, brx, bry in bubbles:
        cv.fill_ellipse(bcx, bcy, brx, bry, cv.c("ink", 0))
        cv.fill_ellipse(bcx, bcy - 0.3, brx - 0.6, bry - 0.5, cv.c("tile", 1))
        cv.set_px(int(bcx - brx * 0.4), int(bcy - bry * 0.4), cv.c("coolwhite", 5))
        cv.set_px(int(bcx - brx * 0.4) + 1, int(bcy - bry * 0.4), cv.c("tile", 4))
    return cv


def draw_17_woven_reed_baskets(ramps: dict[str, list[Color]]) -> Canvas:
    """17. ph-ogv2-woven-reed-grain-baskets (2x2): Woven vine & reed baskets full of berries & nuts."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 26.5, 13.0, 3.8, "asphalt")

    def draw_basket(cx: int, y_top: int, rx: int, ry: int, bh: int, base_ramp: str) -> None:
        cv.cylinder34(cx, y_top, rx, ry, bh, base_ramp, rim_ramp="straw", seed=cx * 13)
        # Crisscross woven reed & vine texture + dyed red band
        for dy in range(2, bh):
            y = y_top + dy
            for dx in range(-rx + 1, rx):
                x = cx + dx
                if cv.get_px(x, y) != TRANSPARENT:
                    if dy == bh // 2:
                        cv.set_px(x, y, cv.c("red", 4 if dx < 0 else 2))
                    elif (dx + dy) % 2 == 0:
                        cv.set_px(x, y, cv.c("straw", 4 if dx < 1 else 2))

    # Basket 1 (Back-left tall grain/nut basket)
    draw_basket(11, 9, 7, 3, 15, "floorwood")
    # Mound of golden prehistoric nuts & seeds inside Basket 1
    cv.fill_ellipse(11.0, 8.5, 5.4, 2.4, cv.c("orange", 3))
    for nx, ny in ((9, 8), (11, 7), (13, 8), (10, 9), (12, 9)):
        cv.fill_ellipse(nx, ny, 1.3, 0.9, cv.c("yellow", 5 if nx <= 11 else 4))

    # Basket 2 (Front-right wide berry gathering basket)
    draw_basket(21, 14, 7, 3, 11, "cha")
    # Mound of glossy crimson jungle berries & green leaves
    cv.fill_ellipse(21.0, 13.5, 5.5, 2.5, cv.c("red", 2))
    for bx, by in ((18, 13), (20, 12), (22, 13), (24, 13), (19, 14), (21, 14), (23, 14)):
        cv.fill_ellipse(bx, by, 1.3, 1.1, cv.c("red", 4))
        cv.set_px(bx, by - 1, cv.c("pink", 5))
    cv.set_px(17, 13, cv.c("green", 4))
    cv.set_px(25, 13, cv.c("green", 4))

    # Basket 3 (Front-left small lidded seed pot with bone toggle)
    draw_basket(8, 18, 5, 2, 8, "straw")
    cv.fill_ellipse(8.0, 17.5, 4.2, 1.8, cv.c("straw", 5))
    cv.fill_rect(7, 16, 3, 2, cv.c("cream", 6))
    return cv


def draw_18_dugout_log_canoe(ramps: dict[str, list[Color]]) -> Canvas:
    """18. ph-ogv2-dugout-log-canoe-paddles (3x2): Fire-hollowed dugout log canoe & wooden paddles."""
    cv = Canvas(3, 2, ramps)  # 48x32
    cv.ground_shadow(24.0, 26.5, 21.0, 3.8, "asphalt")

    # Two notched riverbank log cradle trestles underneath hull
    cv.box34(10, 22, 7, 3, 4, "wood", seed=1801, grain="wood")
    cv.box34(31, 22, 7, 3, 4, "wood", seed=1802, grain="wood")

    # 44px-long 3/4 fire-hollowed dugout canoe hull (x=2..45, y=9..24)
    hull_outer = [
        (2, 13), (9, 9), (38, 9), (45, 13),
        (43, 20), (36, 23), (11, 23), (4, 20),
    ]
    cv.fill_poly([(x, y + 1) for x, y in hull_outer], cv.c("darkwood", 0))
    cv.fill_poly(hull_outer, cv.c("cedar", 4))

    # Shaded lower bark hull belly (y=16..23)
    for y in range(15, 24):
        for x in range(3, 45):
            if cv.get_px(x, y) == cv.c("cedar", 4):
                hv = h2d(x, y, 1809)
                idx = 2 if y >= 20 else (3 if x < 30 else 2)
                if (y == 17 or y == 21) and hv % 4 == 0:
                    idx = 1
                cv.set_px(x, y, cv.c("wood", idx))
    # Red ochre & cream tribal bow wave motif painted on hull prow
    cv.line(5, 15, 11, 17, cv.c("red", 4))
    cv.line(6, 17, 11, 19, cv.c("cream", 5))

    # 3/4 Gunwale rim top plane + fire-charred hollowed interior cavity!
    rim_pts = [(4, 13), (10, 10), (37, 10), (43, 13), (37, 16), (10, 16)]
    cv.fill_poly(rim_pts, cv.c("floorwood", 5))
    cavity_pts = [(7, 13), (12, 11), (35, 11), (40, 13), (35, 15), (12, 15)]
    cv.fill_poly(cavity_pts, cv.c("darkwood", 0))
    cv.hline(12, 35, 12, cv.c("kuro", 1))  # charred inner wall depth

    # Three wooden thwart seats spanning across the open dugout cavity + coiled rope
    for tx in (16, 24, 32):
        cv.fill_rect(tx - 1, 11, 3, 5, cv.c("floorwood", 4))
        cv.vline(tx, 11, 15, cv.c("cedar", 6))
    cv.fill_ellipse(10.0, 13.0, 2.0, 1.2, cv.c("straw", 4))

    # Two broad-bladed wooden canoe paddles resting diagonally across gunwales & front
    # Paddle 1 resting across top gunwale
    cv.line(13, 8, 33, 17, cv.c("floorwood", 5), thick=1)
    cv.fill_poly([(31, 16), (39, 18), (38, 21), (30, 18)], cv.c("darkwood", 0))
    cv.fill_poly([(31, 16), (38, 18), (37, 20), (31, 18)], cv.c("floorwood", 5))
    cv.line(35, 17, 34, 20, cv.c("red", 4))
    # Paddle 2 leaning in front
    cv.line(18, 27, 36, 21, cv.c("cedar", 5), thick=1)
    cv.fill_poly([(13, 27), (20, 25), (21, 28), (14, 29)], cv.c("darkwood", 0))
    cv.fill_poly([(14, 27), (19, 26), (20, 28), (14, 28)], cv.c("floorwood", 4))
    cv.vline(16, 26, 28, cv.c("red", 4))
    return cv


def draw_19_chieftain_fur_throne(ramps: dict[str, list[Color]]) -> Canvas:
    """19. ph-ogv2-chieftain-fur-throne-stump (2x3): Giant stump throne with tiger pelt & tusk armrests."""
    cv = Canvas(2, 3, ramps)  # 32x48
    cv.ground_shadow(16.0, 44.0, 13.5, 3.5, "asphalt")

    # Basalt dais & gnarled buttress tree roots flaring at base (y=32..45)
    basalt_plinth(cv, 3, 39, 26, 3, 4, seed=1901, mossy=True)
    cv.cylinder34(16, 25, 9, 4, 15, "wood", rim_ramp="floorwood", seed=1902)
    # Flared ancient buttress roots
    for rx0, ry0, rx1, ry1 in ((8, 33, 4, 41), (13, 35, 11, 43), (19, 35, 21, 43), (24, 33, 28, 41)):
        cv.line(rx0, ry0, rx1, ry1, cv.c("darkwood", 0), thick=3)
        cv.line(rx0, ry0, rx1, ry1 - 1, cv.c("wood", 4), thick=1)

    # Tall carved ancient heartwood backrest slab rising at back (x=7..24, y=6..28)
    cv.box34(7, 7, 18, 4, 20, "wood", seed=1905, grain="wood")
    # Horned beast skull & crimson plumage crowning the throne crest (y=2..9)
    cv.fill_ellipse(16.0, 6.5, 3.2, 2.4, cv.c("cream", 5))
    cv.set_px(15, 6, cv.c("kuro", 0))
    cv.set_px(17, 6, cv.c("kuro", 0))
    curved_ivory_tusk(cv, [(13.0, 6.0, 1.1), (8.5, 3.0, 0.8)])
    curved_ivory_tusk(cv, [(19.0, 6.0, 1.1), (23.5, 3.0, 0.8)])
    feather_charm(cv, 9, 8, 6, crimson=True)
    feather_charm(cv, 23, 8, 6, crimson=True)

    # Lush striped saber-tiger fur pelt draped down backrest & across wide 3/4 seat plane!
    pelt_pts = [
        (10, 10), (22, 10), (23, 23), (25, 29), (22, 35), (16, 36), (10, 35), (7, 29), (9, 23),
    ]
    cv.fill_poly([(x, y + 1) for x, y in pelt_pts], cv.c("darkwood", 0))
    cv.fill_poly(pelt_pts, cv.c("orange", 4))
    # Bright 3/4 horizontal seat cushion plane (y=24..30) vs vertical backrest (y=11..23)
    cv.fill_ellipse(16.0, 27.5, 7.5, 3.5, cv.c("rooftile", 6))
    cv.fill_ellipse(16.0, 27.5, 6.2, 2.6, cv.c("orange", 5))
    # Bold dark tiger stripes across backrest & seat drape + cream fur trim
    for sy in (13, 16, 19, 22, 27, 32):
        cv.hline(11, 14, sy, cv.c("darkwood", 0))
        cv.hline(18, 21, sy + (sy % 2), cv.c("darkwood", 0))
    for px in range(10, 23, 2):
        cv.set_px(px, 35, cv.c("cream", 5))

    # Sweeping curved mammoth ivory tusk armrests on left and right!
    curved_ivory_tusk(cv, [(7.0, 25.0, 1.8), (4.5, 22.0, 1.6), (5.5, 17.5, 1.1)], bands=(0.35,))
    curved_ivory_tusk(cv, [(25.0, 25.0, 1.8), (27.5, 22.0, 1.6), (26.5, 17.5, 1.1)], bands=(0.35,))
    cord_lashing(cv, 5, 25, 4, 3)
    cord_lashing(cv, 23, 25, 4, 3)
    return cv


def draw_20_rawhide_bone_chest(ramps: dict[str, list[Color]]) -> Canvas:
    """20. ph-ogv2-raw-hide-bone-storage-chest (2x2): Tanned hide & bone-framed clan storage chest."""
    cv = Canvas(2, 2, ramps)  # 32x32
    cv.ground_shadow(16.0, 27.0, 13.0, 3.5, "asphalt")

    # Four carved bone/wood corner feet
    for fx in (5, 24):
        cv.fill_rect(fx, 25, 3, 3, cv.c("wood", 0))
        cv.set_px(fx + 1, 25, cv.c("cream", 4))

    # Main 3/4 hide-wrapped chest box (top plane y=6..15, front face y=15..26, x=4..27)
    cv.box34(4, 7, 24, 8, 11, "cha", seed=2001, grain="wood")

    # Mottled beast-fur spots & stitched rawhide seam down center of 3/4 lid top plane
    for sx, sy in ((9, 10), (12, 12), (20, 9), (22, 12), (9, 20), (22, 21)):
        cv.fill_ellipse(sx, sy, 1.5, 1.1, cv.c("wood", 2))
    for x in range(7, 25, 2):
        cv.set_px(x, 11, cv.c("straw", 5))

    # Bleached ivory bone structural ribs & corner frame rails (3/4 top & front)
    # Left, center-strap, and right bone ribs across lid top & down front face
    for bx in (4, 26):
        cv.vline(bx, 7, 25, cv.c("wood", 0))
        cv.vline(bx + (1 if bx == 4 else -1), 7, 25, cv.c("cream", 5 if bx == 4 else 4))
    # Horizontal bone rim bars separating lid & body
    cv.hline(4, 27, 7, cv.c("cream", 5))
    cv.hline(4, 27, 14, cv.c("cream", 6))
    cv.hline(4, 27, 15, cv.c("wood", 0))
    cv.hline(4, 27, 25, cv.c("cream", 3))

    # Twin ivory bone straps over lid top & front
    for sx in (10, 21):
        cv.vline(sx, 7, 25, cv.c("cream", 5))
        cv.vline(sx + 1, 7, 25, cv.c("yellow", 3))

    # Corner sinew cord lashings
    for lx, ly in ((4, 7), (25, 7), (4, 14), (25, 14)):
        cord_lashing(cv, lx, ly, 3, 3)

    # Front red-ochre clan emblem & carved bone fang toggle clasp at center (x=14..17, y=14..22)
    cv.fill_ellipse(15.5, 20.0, 2.8, 2.5, cv.c("red", 3))
    cv.set_px(15, 20, cv.c("orange", 5))
    # Bone fang latch hanging over lid seam
    cv.fill_poly([(14, 14), (17, 14), (16, 20), (15, 20)], cv.c("wood", 0))
    cv.vline(15, 14, 19, cv.c("cream", 6))
    cv.vline(16, 14, 18, cv.c("cream", 4))
    return cv


# ---------------------------------------------------------------------------
# Metadata & Spec Registry (20 Prehistoric Props)
# ---------------------------------------------------------------------------
SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "ph-ogv2-mammoth-tusk-arch-gate",
            "name": "매머드 상아 교차 부족 관문",
            "desc": "거대한 매머드 상아 한 쌍을 밧줄과 붉은 깃털로 교차해 세운 부족 관문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["선사", "매머드", "상아", "부족관문", "아치문"],
        },
        draw_01_mammoth_tusk_arch,
    ),
    (
        {
            "id": "ph-ogv2-triceratops-skull-pedestal",
            "name": "트리케라톱스 두개골 화석 석대",
            "desc": "현무암 돌단 위에 세 뿔 달린 트리케라톱스 두개골 화석을 올린 전리품 석대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["선사", "트리케라톱스", "두개골", "화석", "현무암석대"],
        },
        draw_02_triceratops_skull_pedestal,
    ),
    (
        {
            "id": "ph-ogv2-obsidian-flint-knapping-bench",
            "name": "흑요석 돌도끼 석기 제작 작업대",
            "desc": "통나무 작업대 위에 검은 흑요석 원석과 돌도끼 창촉 사슴뿔 망치를 둔 석기 제작대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["선사", "흑요석", "석기제작", "작업대", "돌도끼"],
        },
        draw_03_obsidian_knapping_bench,
    ),
    (
        {
            "id": "ph-ogv2-dino-spotted-egg-nest",
            "name": "양치식물 얼룩 공룡알 부화 둥지",
            "desc": "양치식물과 마른 풀 둥지 속에 얼룩무늬 거대 공룡알 세 개가 담긴 부화 둥지",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["선사", "공룡알", "부화둥지", "양치식물", "원시생태"],
        },
        draw_04_dino_egg_nest,
    ),
    (
        {
            "id": "ph-ogv2-shaman-totem-spirit-pole",
            "name": "독수리와 동굴곰 조각 주술 토템 기둥",
            "desc": "독수리와 동굴곰 얼굴을 조각하고 붉은 황토 물감으로 채색한 주술 토템 기둥",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["선사", "주술토템", "나무기둥", "황토채색", "원시신앙"],
        },
        draw_05_shaman_totem_pole,
    ),
    (
        {
            "id": "ph-ogv2-mammoth-hide-stretching-rack",
            "name": "통나무 틀 매머드 가죽 건조대",
            "desc": "통나무 사각 틀에 무두질한 얼룩 가죽을 밧줄로 팽팽히 당겨 말리는 건조대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["선사", "가죽건조대", "무두질", "통나무틀", "수렵생활"],
        },
        draw_06_hide_stretching_rack,
    ),
    (
        {
            "id": "ph-ogv2-volcanic-lava-brazier-bowl",
            "name": "현무암 절구 용암 숯불 원시 화로",
            "desc": "검은 현무암 절구 화로 속에서 주홍빛 용암 숯불이 이글거리는 원시 화로",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["선사", "원시화로", "현무암", "용암숯불", "부족불씨"],
        },
        draw_07_volcanic_lava_brazier,
    ),
    (
        {
            "id": "ph-ogv2-amber-resin-totem-boulder",
            "name": "고대 곤충 갇힌 호박 결정 정글 바위",
            "desc": "고대 곤충이 갇힌 황금빛 호박 결정 덩어리가 박힌 이끼 낀 정글 바위",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["선사", "호박결정", "정글바위", "고대곤충", "화석광물"],
        },
        draw_08_amber_totem_boulder,
    ),
    (
        {
            "id": "ph-ogv2-giant-ribcage-meat-smoker",
            "name": "거대 갈비뼈 걸이 훈제 고기 구이틀",
            "desc": "돌 화덕 위 거대 짐승 갈비뼈 걸이에 훈제 고깃덩이를 매단 원시 구이틀",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["선사", "훈제구이틀", "갈비뼈", "돌화덕", "부족요리"],
        },
        draw_09_ribcage_meat_smoker,
    ),
    (
        {
            "id": "ph-ogv2-megalith-dolmen-trilithon",
            "name": "이끼 낀 거대 덮개돌 선사 고인돌",
            "desc": "이끼 낀 두 기둥 바위 위에 거대한 넓적 덮개돌을 얹은 선사 고인돌 거석",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["선사", "고인돌", "거석유적", "덮개돌", "원시성소"],
        },
        draw_10_megalith_dolmen,
    ),
    (
        {
            "id": "ph-ogv2-hollow-log-war-drum-pair",
            "name": "통나무 가죽 전투 북과 뼈 북채",
            "desc": "속을 파낸 굵은 통나무에 두꺼운 짐승 가죽을 씌우고 뼈 북채를 둔 전투 북",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["선사", "전투북", "통나무북", "가죽악기", "부족의식"],
        },
        draw_11_hollow_log_war_drums,
    ),
    (
        {
            "id": "ph-ogv2-cycad-giant-fern-clump",
            "name": "솔방울 열매 소철과 거대 양치식물 수풀",
            "desc": "둥근 솔방울 열매가 맺힌 소철과 넓은 양치식물 잎이 우거진 원시 수풀",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["선사", "소철", "양치식물", "원시수풀", "밀림식생"],
        },
        draw_12_cycad_fern_clump,
    ),
    (
        {
            "id": "ph-ogv2-bone-spear-shield-rack",
            "name": "흑요석 창과 거북 등껍질 방패 무구대",
            "desc": "통나무 가로대에 흑요석 창과 거북 등껍질 방패 돌도끼를 세운 원시 무구대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["선사", "무구대", "흑요석창", "거북방패", "돌도끼"],
        },
        draw_13_bone_spear_shield_rack,
    ),
    (
        {
            "id": "ph-ogv2-ochre-pigment-mortar-stones",
            "name": "황토와 광물 물감 분쇄 채색 작업석",
            "desc": "넓적한 분쇄석 위에 붉은 황토와 푸른 광물 물감 절구통을 늘어놓은 채색 작업석",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["선사", "황토물감", "절구통", "분쇄석", "동굴벽화"],
        },
        draw_14_ochre_pigment_mortars,
    ),
    (
        {
            "id": "ph-ogv2-sabertooth-fang-trophy-post",
            "name": "검치호 두개골과 깃털 사냥 기념주",
            "desc": "통나무 말뚝 위에 검치호 두개골과 깃털 뼈 장식을 매단 사냥 기념주",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["선사", "검치호", "사냥기념주", "두개골", "깃털장식"],
        },
        draw_15_sabertooth_trophy_post,
    ),
    (
        {
            "id": "ph-ogv2-tar-pit-bubbling-bone-pool",
            "name": "화석 뼈 잠긴 검은 역청 타르 웅덩이",
            "desc": "검은 역청 거품이 보글거리고 하얀 늑골 화석이 반쯤 잠긴 타르 웅덩이",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "organic",
            "tags": ["선사", "타르웅덩이", "역청", "화석뼈", "원시늪지"],
        },
        draw_16_tar_pit_bone_pool,
    ),
    (
        {
            "id": "ph-ogv2-woven-reed-grain-baskets",
            "name": "칡넝쿨 갈대 열매 원시 바구니 묶음",
            "desc": "칡넝쿨과 갈대로 촘촘히 엮어 붉은 열매와 견과류를 채운 원시 바구니 묶음",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["선사", "갈대바구니", "채집열매", "견과류", "보관용기"],
        },
        draw_17_woven_reed_baskets,
    ),
    (
        {
            "id": "ph-ogv2-dugout-log-canoe-paddles",
            "name": "통나무 카누 배와 나무 노 거치대",
            "desc": "통나무 속을 불로 태워 파낸 카누 배와 나무 노 두 자루를 얹은 강변 거치대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["선사", "통나무카누", "나무노", "강변거치대", "원시수상"],
        },
        draw_18_dugout_log_canoe,
    ),
    (
        {
            "id": "ph-ogv2-chieftain-fur-throne-stump",
            "name": "호랑이 가죽과 엄니 장식 족장 좌석",
            "desc": "거대 고목 그루터기 위에 호랑이 가죽과 매머드 엄니 팔걸이를 꾸민 족장 좌석",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["선사", "족장좌석", "고목그루터기", "호랑이가죽", "엄니장식"],
        },
        draw_19_chieftain_fur_throne,
    ),
    (
        {
            "id": "ph-ogv2-raw-hide-bone-storage-chest",
            "name": "무두질 가죽과 짐승 뼈 원시 보관함",
            "desc": "무두질한 두꺼운 가죽과 짐승 뼈 테두리로 엮은 원시 부족 보관함",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["선사", "보관함", "가죽상자", "뼈테두리", "부족살림"],
        },
        draw_20_rawhide_bone_chest,
    ),
]


def main() -> None:
    ramps, allowed_rgb, pal_path = load_ramps("prehistoric.json")
    items = [meta for meta, _ in SPECS]

    # Strict extra check on metadata keys, pure Korean text, desc <= 56, and forbidden words
    expected_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}
    descs: set[str] = set()
    ascii_any = re.compile(r"[A-Za-z]")
    for it in items:
        pid = it.get("id")
        if set(it.keys()) != expected_keys:
            raise RuntimeError(f"Exact key mismatch on {pid}: {set(it.keys())}")
        if len(it["desc"]) > 56:
            raise RuntimeError(f"desc exceeds 56 chars ({len(it['desc'])}) on {pid}: {it['desc']}")
        if it["desc"] in descs:
            raise RuntimeError(f"Duplicate desc: {it['desc']}")
        descs.add(it["desc"])
        if ascii_any.search(it["name"]) or ascii_any.search(it["desc"]):
            raise RuntimeError(f"ASCII letter found in name/desc on {pid}")
        for tg in it["tags"]:
            if ascii_any.search(tg):
                raise RuntimeError(f"ASCII letter in Korean tag '{tg}' ({pid})")
        hay = " ".join([it["name"], it["desc"], *it["tags"]])
        for fw in EXTRA_FORBIDDEN_WORDS:
            if fw in hay:
                raise RuntimeError(f"Forbidden word '{fw}' found in {pid}: {hay}")

    validate_worker_meta(items, 20, "prehistoric")

    results: list[dict] = []
    for meta, draw_fn in SPECS:
        cv = draw_fn(ramps)
        if (cv.w, cv.h) != (meta["w"] * 16, meta["h"] * 16):
            raise RuntimeError(f"Size mismatch for {meta['id']}: {(cv.w, cv.h)}")
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=10)
        results.append(rep)
        print(
            f"PASS | {rep['id']}.png | {rep['width']}x{rep['height']} | "
            f"colors={rep['colors']} | sha={rep['sha']} | pal={pal_path.name}"
        )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    META_PATH.write_text(json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {len(results)} sprites -> {PIECES_DIR}")
    print(f"WROTE metadata -> {META_PATH}")


if __name__ == "__main__":
    main()
