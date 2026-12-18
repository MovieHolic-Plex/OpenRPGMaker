#!/usr/bin/env python3
"""Worker W12 — `fantasy-ogv2-280` Track 3C (`pirate_isles`):
Buccaneer Harbor, Shipwreck Cove & Captain's Quarters (20 sprites).

Palette lock: `pirate-isles.json` via `load_ramps("pirate-isles.json")`.
All 20 sprites strictly pass `save_and_verify(..., min_colors=8)` (`pv=0`, `av=0`,
`#000000=0px`, binary alpha 0/255, material-native dark contours, zero Latin text/numbers)
and `validate_worker_meta(items, 20, "pirate_isles")`.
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
    h2d,
    load_ramps,
    save_and_verify,
    validate_worker_meta,
)

OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-280" / "track3-pirate"
PIECES_DIR = OUT_DIR / "pieces"
META_PATH = OUT_DIR / "meta_w12.json"


# ---------------------------------------------------------------------------
# Shared Pirate Isles Craft Helpers
# ---------------------------------------------------------------------------
def coral_plinth(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    seed: int = 11,
    tide_stain: bool = True,
) -> None:
    """Sun-bleached Caribbean coral-limestone 3/4 plinth with tide moss & coral pits."""
    cv.box34(x0, y0, w, top_h, front_h, "cream", seed=seed, grain="stone")
    # Warm kinari & cool stone block variations + damp turquoise/moss tide base
    y_bot = y0 + top_h + front_h - 1
    for y in range(y0 + top_h + 1, y_bot):
        for x in range(x0 + 1, x0 + w - 1):
            hv = h2d(x, y, seed + 5)
            if hv % 11 == 0:
                cv.set_px(x, y, cv.c("kinari", 3))
            elif hv % 17 == 0:
                cv.set_px(x, y, cv.c("stone", 2))
            if tide_stain and y >= y_bot - 3 and (hv % 3 != 0):
                cv.set_px(x, y, cv.c("moss", 2 if y == y_bot - 1 else 3))
                if hv % 7 == 0:
                    cv.set_px(x, y, cv.c("teal", 1))


def rope_coil_small(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """3/4 hemp hawser coil on deck or dock."""
    cv.fill_ellipse(cx + 1, cy + 1, rx, ry, cv.c("asphalt", 0))
    cv.fill_ellipse(cx, cy, rx, ry, cv.c("darkwood", 1))
    cv.fill_ellipse(cx, cy, max(1.5, rx - 0.8), max(1.2, ry - 0.6), cv.c("straw", 2))
    cv.fill_ellipse(cx - 0.3, cy - 0.3, max(1.2, rx - 1.6), max(1.0, ry - 1.2), cv.c("straw", 4))
    cv.fill_ellipse(cx, cy - 0.3, max(1.0, rx * 0.35), max(0.8, ry * 0.35), cv.c("wood", 1))
    for dx in range(-rx + 2, rx - 1, 2):
        cv.set_px(cx + dx, cy - 1, cv.c("straw", 5 if dx <= 0 else 3))


def horizontal_cask(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    skull_mark: bool = False,
    spigot: bool = False,
    seed: int = 23,
) -> None:
    """3/4 horizontal oak rum cask with curved staves, forged iron hoops, and circular front head."""
    head_rx = max(3, h // 2 - 1)
    head_ry = max(3, h // 2 - 1)
    head_cx = x0 + w - head_rx - 2
    cy = y0 + h // 2

    # Barrel body extending left-back from front head
    body_x0 = x0 + 1
    body_x1 = head_cx
    for x in range(body_x0, body_x1 + 1):
        t = (x - body_x0) / max(1.0, float(body_x1 - body_x0))
        bulge = math.sin(t * math.pi) * 1.2
        ry = max(2.5, head_ry - 0.5 + bulge)
        ya = int(round(cy - ry))
        yb = int(round(cy + ry))
        is_hoop = x in (body_x0 + 2, body_x0 + 3, body_x1 - 3, body_x1 - 2)
        for y in range(ya, yb + 1):
            if y == ya or y == yb or x == body_x0:
                cv.set_px(x, y, cv.c("darkwood", 0))
            else:
                v = (y - cy) / max(1.0, ry)
                if is_hoop:
                    idx = 5 if v < -0.35 else (3 if v < 0.25 else 1)
                    cv.set_px(x, y, cv.c("steel", idx))
                else:
                    if (y - ya) % 3 == 0:
                        cv.set_px(x, y, cv.c("wood", 2 if v < 0 else 1))
                    elif v < -0.4:
                        cv.set_px(x, y, cv.c("cedar", 5))
                    elif v < 0.05:
                        cv.set_px(x, y, cv.c("cha", 5 if (h2d(x, y, seed) % 5) else 6))
                    elif v < 0.45:
                        cv.set_px(x, y, cv.c("wood", 3))
                    else:
                        cv.set_px(x, y, cv.c("wood", 1))

    # Front circular/elliptical head with recessed chime
    cv.fill_ellipse(head_cx, cy, head_rx + 1, head_ry, cv.c("darkwood", 0))
    cv.fill_ellipse(head_cx, cy, head_rx, max(2, head_ry - 1), cv.c("steel", 2))
    cv.fill_ellipse(head_cx, cy, max(2, head_rx - 1), max(2, head_ry - 1.5), cv.c("wood", 4))
    cv.fill_ellipse(head_cx - 0.5, cy - 0.5, max(1.5, head_rx - 2), max(1.5, head_ry - 2), cv.c("cedar", 4))

    if skull_mark:
        # Tiny painted pirate skull emblem (no letters)
        cv.fill_rect(head_cx - 1, cy - 2, 3, 2, cv.c("cream", 6))
        cv.set_px(head_cx - 1, cy - 1, cv.c("darkwood", 0))
        cv.set_px(head_cx + 1, cy - 1, cv.c("darkwood", 0))
        cv.hline(head_cx - 1, head_cx + 1, cy, cv.c("cream", 4))

    if spigot:
        # Brass tap spigot jutting forward-right
        cv.fill_rect(head_cx, cy + 1, 3, 2, cv.c("yellow", 4))
        cv.set_px(head_cx + 1, cy, cv.c("orange", 5))
        cv.set_px(head_cx + 2, cy + 3, cv.c("orange", 4))


def draw_skull_cap(cv: Canvas, cx: int, cy: int, horned: bool = False) -> None:
    """Crisp bleached pirate skull motif without text."""
    if horned:
        cv.line(cx - 3, cy - 1, cx - 6, cy - 3, cv.c("cha", 5))
        cv.set_px(cx - 6, cy - 4, cv.c("cream", 5))
        cv.line(cx + 3, cy - 1, cx + 6, cy - 3, cv.c("cha", 4))
        cv.set_px(cx + 6, cy - 4, cv.c("cream", 4))
    cv.fill_ellipse(cx, cy - 1, 3.6, 3.0, cv.c("darkwood", 0))
    cv.fill_ellipse(cx, cy - 1.2, 2.8, 2.2, cv.c("cream", 5))
    cv.hline(cx - 2, cx + 1, cy - 3, cv.c("white", 6))
    cv.fill_rect(cx - 2, cy + 1, 5, 2, cv.c("cream", 4))
    cv.set_px(cx - 1, cy - 1, cv.c("darkwood", 0))
    cv.set_px(cx + 1, cy - 1, cv.c("darkwood", 0))
    cv.set_px(cx, cy + 2, cv.c("darkwood", 1))


# ---------------------------------------------------------------------------
# 1. pi-ogv2-gilded-mermaid-figurehead (2x3 = 32x48)
# ---------------------------------------------------------------------------
def draw_01_mermaid_figurehead(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 12, 3, "asphalt")

    # Stepped coral-limestone reef plinth (x=4..27, y=31..45)
    coral_plinth(cv, 4, 34, 24, 4, 8, seed=14)
    coral_plinth(cv, 7, 29, 18, 3, 6, seed=29)

    # Branching red/pink reef coral on left + sea-kelp & sea-foam spray
    cv.line(5, 36, 3, 30, cv.c("red", 3))
    cv.line(4, 33, 2, 31, cv.c("red", 4))
    cv.line(5, 32, 7, 29, cv.c("pink", 4))
    cv.set_px(3, 29, cv.c("pink", 5))

    for sx, sy in ((22, 41), (24, 39), (25, 36), (23, 34)):
        cv.set_px(sx, sy, cv.c("foliage", 3))
        cv.set_px(sx + 1, sy - 1, cv.c("teal", 4))
    # Sea-foam splash cresting around base
    for fx, fy, col in (
        (5, 43, "glass"), (7, 44, "white"), (24, 43, "white"),
        (26, 42, "glass"), (21, 44, "white"), (9, 35, "glass"),
    ):
        cv.fill_rect(fx, fy, 2, 2, cv.c(col, 5))
    cv.set_px(8, 44, cv.c("white", 6))
    cv.set_px(25, 42, cv.c("white", 6))

    # Angled dark-teak ship stempost knee supporting the figurehead
    cv.fill_poly([(9, 30), (16, 30), (20, 16), (14, 15)], cv.c("darkwood", 0))
    cv.fill_poly([(10, 29), (15, 29), (19, 17), (15, 16)], cv.c("wood", 3))
    cv.line(11, 28, 15, 17, cv.c("cedar", 4))

    # Coiled turquoise-emerald mermaid fish tail & flared caudal fin (x=6..18, y=18..31)
    cv.fill_poly([(17, 19), (22, 21), (17, 28), (10, 28), (9, 24)], cv.c("teal", 0))
    cv.fill_poly([(17, 20), (21, 21), (16, 27), (11, 27), (10, 24)], cv.c("teal", 3))
    # Shimmering scale highlights along top of tail
    for tx, ty in ((16, 21), (14, 23), (12, 25), (18, 22), (15, 25)):
        cv.set_px(tx, ty, cv.c("teal", 5))
        cv.set_px(tx + 1, ty + 1, cv.c("foliage", 4))
    # Flared turquoise tail fin on left
    cv.fill_poly([(10, 25), (5, 21), (7, 26), (5, 30), (11, 27)], cv.c("teal", 0))
    cv.fill_poly([(10, 25), (6, 22), (8, 26), (6, 29), (10, 27)], cv.c("teal", 4))
    cv.set_px(7, 23, cv.c("foliage", 6))

    # Carved gilded mermaid torso, flowing hair, crown & outstretched conch arms (x=10..27, y=4..20)
    # Streaming golden hair sweeping left-back
    cv.fill_poly([(18, 6), (10, 9), (8, 14), (15, 15), (19, 11)], cv.c("orange", 0))
    cv.fill_poly([(18, 7), (11, 9), (9, 13), (15, 14), (18, 11)], cv.c("orange", 4))
    cv.line(11, 10, 17, 8, cv.c("yellow", 5))
    cv.line(10, 12, 16, 11, cv.c("orange", 3))

    # Head + golden tiara crown
    cv.fill_ellipse(19, 8, 3.0, 3.0, cv.c("orange", 0))
    cv.fill_ellipse(19, 8, 2.2, 2.2, cv.c("yellow", 4))
    cv.set_px(19, 7, cv.c("yellow", 5))
    cv.hline(17, 21, 5, cv.c("orange", 5))
    cv.set_px(18, 4, cv.c("yellow", 5))
    cv.set_px(20, 4, cv.c("yellow", 5))
    cv.set_px(19, 5, cv.c("red", 4))

    # Sculpted gilded torso arching forward-right
    cv.fill_poly([(16, 11), (22, 11), (23, 19), (16, 20)], cv.c("orange", 0))
    cv.fill_poly([(17, 11), (21, 12), (22, 18), (17, 19)], cv.c("orange", 4))
    cv.vline(18, 12, 17, cv.c("yellow", 5))
    cv.set_px(19, 13, cv.c("white", 6))
    cv.vline(21, 13, 18, cv.c("orange", 2))

    # Outstretched gilded arms holding a pearl-pink sea conch at prow tip (x=21..28, y=10..15)
    cv.line(21, 12, 26, 11, cv.c("orange", 0), thick=2)
    cv.line(21, 12, 25, 11, cv.c("yellow", 5))
    cv.fill_ellipse(26, 11, 2.2, 1.8, cv.c("red", 1))
    cv.fill_ellipse(26, 11, 1.5, 1.2, cv.c("pink", 4))
    cv.set_px(26, 10, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 2. pi-ogv2-shattered-galleon-prow-wreck (4x3 = 64x48)
# ---------------------------------------------------------------------------
def draw_02_galleon_prow_wreck(ramps: dict) -> Canvas:
    cv = Canvas(4, 3, ramps)
    # Wet beach sand bank & shallow turquoise surf pool at base
    cv.fill_ellipse(30, 41, 26, 5.5, cv.c("asphalt", 0))
    cv.fill_ellipse(28, 39, 25, 5.5, cv.c("earth", 1))
    cv.fill_ellipse(26, 38, 22, 4.5, cv.c("earth", 4))
    cv.fill_ellipse(22, 38, 16, 3.2, cv.c("cream", 3))
    # Turquoise tide puddle at front-right
    cv.fill_ellipse(43, 41, 11, 3.5, cv.c("teal", 1))
    cv.fill_ellipse(42, 41, 9, 2.5, cv.c("teal", 3))
    cv.hline(35, 48, 39, cv.c("white", 5))

    # Shattered tilted galleon hull (x=5..49, y=13..40)
    hull_pts = [(7, 25), (20, 17), (47, 14), (43, 33), (28, 39), (10, 37)]
    cv.fill_poly(hull_pts, cv.c("darkwood", 0))

    # Curved hull strakes on front-right broadside (y=21..38)
    for y in range(21, 39):
        t = (y - 21) / 18.0
        xa = int(11 + t * 2)
        xb = int(46 - t * 9)
        for x in range(xa, xb + 1):
            if cv.get_px(x, y)[3] == 0:
                continue
            if x in (xa, xb) or y == 38:
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif (y - 21) % 4 == 0:
                cv.set_px(x, y, cv.c("darkwood", 1))
            else:
                shade = 4 if x < 26 and y < 29 else (3 if x < 36 else 2)
                if (x + y) % 9 == 0:
                    shade = max(1, shade - 1)
                cv.set_px(x, y, cv.c("wood", shade))

    # Visible 3/4 tilted upper forecastle deck plane (x=9..45, y=15..25)
    deck_pts = [(9, 24), (20, 17), (46, 15), (39, 23), (17, 26)]
    cv.fill_poly(deck_pts, cv.c("darkwood", 0))
    inner_deck = [(11, 24), (21, 18), (44, 16), (38, 22), (18, 25)]
    cv.fill_poly(inner_deck, cv.c("floorwood", 4))
    for py in range(17, 25, 2):
        for px in range(12, 44):
            if cv.get_px(px, py) == cv.c("floorwood", 4):
                cv.set_px(px, py, cv.c("cedar", 5 if (px + py) % 5 else 3))

    # Jagged shattered hull ribs sticking up at stern-left break (x=6..18, y=16..34)
    for rx, ry_top in ((8, 19), (12, 16), (16, 15), (20, 24)):
        cv.line(rx, ry_top, rx + 2, ry_top + 11, cv.c("darkwood", 0), thick=2)
        cv.line(rx, ry_top, rx + 2, ry_top + 10, cv.c("wood", 4))

    # Square gunport & gilded scroll trim along prow
    cv.fill_rect(25, 27, 5, 5, cv.c("darkwood", 0))
    cv.fill_rect(26, 28, 3, 3, cv.c("kuro", 0))
    cv.line(35, 22, 45, 16, cv.c("yellow", 4))
    cv.line(36, 23, 44, 18, cv.c("orange", 3))

    # Broken angled bowsprit spar jutting up-right (x=41..61, y=4..18)
    cv.line(40, 18, 60, 5, cv.c("darkwood", 0), thick=4)
    cv.line(40, 17, 59, 5, cv.c("wood", 4), thick=2)
    cv.line(41, 16, 58, 5, cv.c("cedar", 5))
    # Splintered tip & trailing rigging ropes
    cv.line(59, 5, 62, 4, cv.c("cedar", 5))
    cv.line(58, 7, 61, 7, cv.c("wood", 3))
    cv.line(54, 9, 46, 26, cv.c("straw", 3))
    cv.line(50, 12, 39, 24, cv.c("straw", 4))

    # Stump of broken foremast (x=26..31, y=6..21)
    cv.fill_rect(26, 8, 5, 13, cv.c("darkwood", 0))
    cv.fill_rect(27, 9, 3, 11, cv.c("wood", 4))
    cv.vline(27, 9, 19, cv.c("cedar", 5))
    cv.set_px(27, 7, cv.c("cedar", 5))
    cv.set_px(29, 6, cv.c("wood", 3))

    # Torn crimson sail rag draped over foredeck & spar (x=28..48, y=12..30)
    sail_pts = [(29, 13), (46, 12), (43, 24), (37, 29), (34, 24), (30, 27)]
    cv.fill_poly(sail_pts, cv.c("red", 0))
    sail_in = [(30, 14), (45, 13), (42, 23), (37, 27), (34, 23), (31, 25)]
    cv.fill_poly(sail_in, cv.c("red", 3))
    cv.line(31, 15, 43, 14, cv.c("red", 4))
    cv.line(33, 18, 41, 21, cv.c("red", 1))

    # Hanging seaweed & barnacles along hull
    for kx, ky, kh in ((15, 31, 6), (22, 33, 6), (33, 31, 7), (41, 26, 7)):
        cv.vline(kx, ky, ky + kh, cv.c("foliage", 2))
        cv.vline(kx + 1, ky + 1, ky + kh - 2, cv.c("teal", 3))
    for bx, by in ((18, 35), (19, 36), (30, 36), (31, 35), (38, 33)):
        cv.set_px(bx, by, cv.c("cream", 5))
    return cv


# ---------------------------------------------------------------------------
# 3. pi-ogv2-captain-brass-helm-binnacle (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_03_helm_binnacle(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(3, 24, 25, 6, "asphalt")

    # Teak grating platform (x=3..28, y=22..29)
    cv.box34(3, 22, 25, 4, 4, "floorwood", seed=9, grain="wood")
    # Brass corner brackets on platform
    for bx in (4, 26):
        cv.fill_rect(bx, 23, 2, 2, cv.c("yellow", 4))

    # Rear-right A-frame helm stand (x=15..25, y=13..24)
    cv.fill_rect(16, 13, 8, 11, cv.c("darkwood", 0))
    cv.fill_rect(17, 14, 6, 9, cv.c("wood", 3))
    cv.vline(18, 14, 22, cv.c("cedar", 4))

    # Large 8-spoked wooden steering wheel in 3/4 perspective (cx=20, cy=13)
    wcx, wcy, wrx, wry = 20, 13, 7, 8
    # Outer spoke handles jutting past wheel rim
    angles = [i * math.pi / 4.0 for i in range(8)]
    for ang in angles:
        sx0 = int(round(wcx + 1.5 * math.cos(ang)))
        sy0 = int(round(wcy + 1.5 * math.sin(ang)))
        sx1 = int(round(wcx + (wrx + 2.2) * math.cos(ang)))
        sy1 = int(round(wcy + (wry + 2.2) * math.sin(ang)))
        cv.line(sx0, sy0, sx1, sy1, cv.c("darkwood", 0), thick=2)
        cv.line(sx0, sy0, sx1, sy1, cv.c("cha", 5))
        cv.set_px(sx1, sy1, cv.c("yellow", 5))

    # Thick wooden wheel ring
    for i in range(64):
        ang = 2.0 * math.pi * i / 64.0
        for rr in (0.85, 1.0, 1.12):
            px = int(round(wcx + wrx * rr * math.cos(ang)))
            py = int(round(wcy + wry * rr * math.sin(ang)))
            if rr > 1.05 or rr < 0.9:
                cv.set_px(px, py, cv.c("darkwood", 0))
            else:
                lit = (math.cos(ang) + math.sin(ang)) < 0.2
                cv.set_px(px, py, cv.c("cha", 6 if lit else 3))

    # Gleaming brass wheel hub
    cv.fill_ellipse(wcx, wcy, 2.3, 2.3, cv.c("darkwood", 0))
    cv.fill_ellipse(wcx, wcy, 1.5, 1.5, cv.c("yellow", 5))
    cv.set_px(wcx - 1, wcy - 1, cv.c("white", 6))

    # Front-left Teak Binnacle Column & Brass Compass Hood (x=4..14, y=8..25)
    cv.box34(6, 15, 7, 2, 9, "wood", seed=17, grain="wood")
    cv.hline(6, 12, 19, cv.c("yellow", 4))  # brass waist band

    # Side quadrantal compensating spheres (red & green/teal painted iron balls)
    cv.fill_ellipse(4, 13, 1.8, 1.8, cv.c("darkwood", 0))
    cv.set_px(4, 13, cv.c("red", 4))
    cv.fill_ellipse(14, 13, 1.8, 1.8, cv.c("darkwood", 0))
    cv.set_px(14, 13, cv.c("teal", 4))

    # Domed brass binnacle helmet (x=6..12, y=8..15)
    cv.fill_ellipse(9, 12, 3.8, 4.0, cv.c("orange", 0))
    cv.fill_ellipse(9, 12, 3.0, 3.2, cv.c("orange", 4))
    cv.fill_ellipse(8.5, 11, 2.0, 2.0, cv.c("yellow", 5))
    cv.set_px(8, 9, cv.c("white", 6))
    # Glowing cyan glass compass dial window
    cv.fill_rect(7, 12, 5, 3, cv.c("kuro", 0))
    cv.fill_rect(8, 12, 3, 2, cv.c("glass", 5))
    cv.set_px(9, 12, cv.c("red", 4))
    cv.set_px(8, 13, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 4. pi-ogv2-heavy-naval-cannon-carriage (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_04_naval_cannon(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(4, 24, 25, 6, "asphalt")

    # Back carriage wheels (partially visible above cheek base)
    for wx in (9, 20):
        cv.fill_ellipse(wx, 24, 2.8, 2.8, cv.c("darkwood", 0))
        cv.fill_ellipse(wx, 24, 1.8, 1.8, cv.c("cha", 4))

    # Stepped crimson-painted wooden naval gun carriage (x=6..25, y=13..25)
    # Lower carriage bed + stepped cheek side with 3/4 lit top ledges
    cv.box34(6, 15, 12, 3, 8, "red", seed=21, grain="wood")
    cv.box34(15, 17, 7, 3, 6, "red", seed=22, grain="wood")
    cv.box34(19, 19, 6, 2, 4, "red", seed=23, grain="wood")
    # Iron carriage bolts
    for bx, by in ((8, 19), (12, 19), (17, 21)):
        cv.set_px(bx, by, cv.c("steel", 5))

    # Front wooden truck wheels with iron rims & brass linchpins
    for wx in (9, 20):
        cv.fill_ellipse(wx, 25, 3.2, 3.2, cv.c("kuro", 0))
        cv.fill_ellipse(wx, 25, 2.3, 2.3, cv.c("cha", 5))
        cv.set_px(wx, 25, cv.c("yellow", 4))

    # Heavy tapered cast-iron cannon barrel pointing left-forward (x=2..28, y=7..16)
    barrel_pts = [(3, 8), (25, 9), (26, 15), (3, 14)]
    cv.fill_poly(barrel_pts, cv.c("kuro", 0))
    for x in range(4, 25):
        half_h = 2 if x < 12 else 3
        cy = 11 + (1 if x >= 15 else 0)
        is_ring = x in (5, 11, 18, 24)
        for y in range(cy - half_h, cy + half_h + 1):
            if y == cy - half_h or y == cy + half_h:
                cv.set_px(x, y, cv.c("kuro", 0))
            elif y == cy - half_h + 1:
                cv.set_px(x, y, cv.c("steel", 5 if is_ring else 4))
            elif y == cy:
                cv.set_px(x, y, cv.c("kuro", 4 if is_ring else 3))
            else:
                cv.set_px(x, y, cv.c("kuro", 1))
    # Flared muzzle & dark bore at left (x=1..4, y=7..14)
    cv.fill_ellipse(3, 11, 2.0, 3.5, cv.c("kuro", 0))
    cv.fill_ellipse(3, 11, 1.3, 2.6, cv.c("steel", 3))
    cv.fill_rect(2, 10, 2, 3, cv.c("ink", 0))
    # Breech cascabel knob at right (x=26..29, y=10..14) + glowing touchhole fuse
    cv.fill_ellipse(27, 12, 2.0, 2.0, cv.c("kuro", 0))
    cv.set_px(27, 11, cv.c("steel", 4))
    cv.set_px(23, 8, cv.c("orange", 5))
    cv.set_px(24, 7, cv.c("yellow", 5))

    # Thick hemp breeching rope looping from cascabel to deck ring
    cv.line(27, 13, 24, 22, cv.c("straw", 4))
    cv.line(24, 22, 15, 25, cv.c("straw", 3))

    # Pyramid of 6 dark iron cannonballs at front-right (x=22..30, y=22..29)
    balls = [(24, 27), (27, 27), (29, 27), (25, 25), (28, 25), (26, 23)]
    for bx, by in balls:
        cv.fill_ellipse(bx, by, 2.0, 2.0, cv.c("kuro", 0))
        cv.fill_ellipse(bx, by, 1.2, 1.2, cv.c("kuro", 3))
        cv.set_px(bx - 1, by - 1, cv.c("steel", 5))
    return cv


# ---------------------------------------------------------------------------
# 5. pi-ogv2-overflowing-doubloon-chest-pile (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_05_doubloon_chest_pile(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.fill_ellipse(24, 26, 21, 5, cv.c("asphalt", 0))

    # Glittering mound of spilled golden doubloons (x=3..44, y=17..29)
    cv.fill_ellipse(24, 24, 20, 5.5, cv.c("orange", 0))
    cv.fill_ellipse(24, 24, 19, 4.6, cv.c("orange", 3))
    cv.fill_ellipse(22, 23, 15, 3.8, cv.c("yellow", 4))

    # Crisp individual coin discs & gem glints across the mound
    for cy in range(19, 29, 2):
        span = int(19 * math.sqrt(max(0.1, 1.0 - ((cy - 24) / 6.0) ** 2)))
        for cx in range(24 - span, 24 + span, 3):
            hv = h2d(cx, cy, 41)
            ox = (hv % 2) - 1
            cv.fill_rect(cx + ox, cy, 2, 2, cv.c("orange", 2 if cy > 25 else 4))
            cv.set_px(cx + ox, cy, cv.c("yellow", 5 if hv % 3 == 0 else 4))
            if hv % 11 == 0:
                cv.set_px(cx + ox, cy, cv.c("white", 6))
            elif hv % 13 == 0:
                cv.set_px(cx + ox, cy, cv.c("red", 4))
            elif hv % 17 == 0:
                cv.set_px(cx + ox, cy, cv.c("teal", 4))

    # Open Iron-Bound Pirate Treasure Chest (x=10..31, y=4..24)
    # Tilted-back arched lid (y=4..13) showing crimson velvet interior
    cv.fill_poly([(10, 12), (12, 5), (29, 5), (31, 12)], cv.c("darkwood", 0))
    cv.fill_poly([(11, 11), (13, 6), (28, 6), (30, 11)], cv.c("wood", 3))
    cv.fill_rect(13, 8, 15, 4, cv.c("red", 2))
    cv.hline(13, 27, 6, cv.c("cedar", 5))
    # Iron straps on lid
    for sx in (12, 20, 28):
        cv.vline(sx, 5, 12, cv.c("steel", 4))

    # Chest lower box + overflowing gold & gems inside (x=10..31, y=12..23)
    cv.box34(10, 12, 22, 4, 8, "wood", seed=33, grain="wood")
    # Overflowing interior gold & jewels on chest 3/4 rim
    cv.fill_ellipse(21, 13, 8.5, 2.5, cv.c("orange", 4))
    cv.fill_ellipse(20, 13, 6.5, 1.8, cv.c("yellow", 5))
    for gx, gy, gr in ((16, 13, "red"), (21, 12, "teal"), (25, 13, "blue"), (19, 14, "white")):
        cv.set_px(gx, gy, cv.c(gr, 5 if gr != "white" else 6))
    # Iron chest bands & brass front lock escutcheon
    for sx in (12, 29):
        cv.vline(sx, 12, 22, cv.c("steel", 3))
        cv.set_px(sx, 15, cv.c("steel", 5))
    cv.fill_rect(19, 16, 4, 4, cv.c("yellow", 4))
    cv.set_px(20, 16, cv.c("white", 6))
    cv.set_px(20, 18, cv.c("darkwood", 0))

    # Ruby & pearl necklace spilling over chest front-left
    for nx, ny in ((14, 15), (13, 17), (13, 19), (14, 21), (16, 22)):
        cv.set_px(nx, ny, cv.c("red" if (nx + ny) % 2 == 0 else "white", 4 if (nx + ny) % 2 == 0 else 6))

    # Jeweled golden royal crown at right (x=33..42, y=15..23)
    cv.fill_poly([(33, 22), (33, 16), (35, 18), (37, 15), (40, 18), (42, 16), (41, 22)], cv.c("orange", 0))
    cv.fill_poly([(34, 21), (34, 17), (36, 19), (37, 16), (39, 19), (41, 17), (40, 21)], cv.c("yellow", 5))
    cv.hline(34, 40, 21, cv.c("orange", 4))
    cv.set_px(35, 20, cv.c("red", 4))
    cv.set_px(37, 20, cv.c("teal", 4))
    cv.set_px(39, 20, cv.c("red", 4))

    # Emerald-set gold goblet at front-left (x=4..9, y=18..26)
    cv.fill_rect(4, 18, 6, 4, cv.c("orange", 0))
    cv.fill_rect(5, 18, 4, 3, cv.c("yellow", 5))
    cv.hline(5, 8, 18, cv.c("red", 2))
    cv.set_px(6, 20, cv.c("foliage", 5))
    cv.vline(6, 22, 24, cv.c("orange", 4))
    cv.hline(5, 8, 25, cv.c("yellow", 4))
    return cv


# ---------------------------------------------------------------------------
# 6. pi-ogv2-rum-barrel-pyramid-tap (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_06_rum_barrel_pyramid(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 6, "asphalt")

    # Heavy dock timber skids under pyramid (x=3..38, y=24..29)
    cv.box34(3, 24, 35, 2, 4, "darkwood", seed=5, grain="wood")
    cv.hline(4, 36, 25, cv.c("wood", 4))

    # Bottom row: 3 horizontal iron-hooped rum casks
    horizontal_cask(cv, 3, 14, 13, 12, seed=11)
    horizontal_cask(cv, 24, 14, 13, 12, seed=12)
    horizontal_cask(cv, 13, 15, 14, 12, skull_mark=True, spigot=True, seed=13)

    # Upper row: 2 horizontal rum casks nestled in pyramid saddle
    horizontal_cask(cv, 8, 4, 14, 12, seed=14)
    horizontal_cask(cv, 19, 4, 14, 12, skull_mark=True, seed=15)

    # Wooden drip bucket under center brass tap (x=22..28, y=24..30)
    cv.cylinder34(25, 25, 3, 2, 4, "wood", liquid_ramp="orange", seed=61)

    # Small upright barrel table & two foamy pewter tankards at right (x=36..45, y=16..29)
    cv.cylinder34(40, 20, 4, 2, 8, "wood", rim_ramp="cedar", seed=62)
    cv.hline(37, 43, 23, cv.c("steel", 3))
    cv.hline(37, 43, 26, cv.c("steel", 2))
    # Two pewter mugs with white foam heads
    for mx, my in ((37, 15), (41, 16)):
        cv.fill_rect(mx, my, 4, 5, cv.c("steel", 0))
        cv.fill_rect(mx + 1, my + 1, 2, 3, cv.c("steel", 4))
        cv.set_px(mx + 1, my + 2, cv.c("steel", 6))
        cv.hline(mx + 1, mx + 2, my, cv.c("white", 6))
        cv.set_px(mx + 4, my + 2, cv.c("steel", 3))
    return cv


# ---------------------------------------------------------------------------
# 7. pi-ogv2-shark-jaw-trophy-arch (3x3 = 48x48, mode="arch")
# ---------------------------------------------------------------------------
def draw_07_shark_jaw_arch(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Walkable arch: ground bases ONLY at left (x=2..13) & right (x=34..45); center x=14..33 open!
    cv.ground_shadow(8, 44, 6, 2.5, "asphalt")
    cv.ground_shadow(40, 44, 6, 2.5, "asphalt")

    # Left & right coral-stone plinths + driftwood posts
    coral_plinth(cv, 2, 37, 11, 3, 6, seed=71)
    coral_plinth(cv, 35, 37, 11, 3, 6, seed=72)

    for px in (4, 37):
        cv.fill_rect(px, 14, 7, 25, cv.c("darkwood", 0))
        for y in range(15, 38):
            for x in range(px + 1, px + 6):
                idx = 5 if x <= px + 2 else (3 if x <= px + 4 else 2)
                if (x + y * 3) % 7 == 0:
                    idx = max(1, idx - 1)
                cv.set_px(x, y, cv.c("wood", idx))
        # Hemp rope lashings around posts
        for ly in (18, 19, 29, 30, 35):
            cv.hline(px, px + 6, ly, cv.c("straw", 4 if ly % 2 == 0 else 2))
            cv.set_px(px + 2, ly, cv.c("straw", 5))

    # Giant Bleached Shark Jawbone Archway spanning x=4..43, y=3..38
    # Lower mandible arms curving up inside/around posts (leaving x=14..33 clear below y=17)
    for i in range(28):
        t = i / 27.0
        # Left mandible from (7, 36) curving up to jaw joint (7, 18)
        lx = int(round(8 - 2.5 * math.sin(t * math.pi)))
        ly = int(round(36 - t * 18))
        cv.fill_ellipse(lx, ly, 2.6, 2.0, cv.c("cream", 0))
        cv.fill_ellipse(lx, ly, 1.8, 1.3, cv.c("cream", 4))
        # Right mandible from (40, 36) curving up to jaw joint (40, 18)
        rx = int(round(39 + 2.5 * math.sin(t * math.pi)))
        ry = ly
        cv.fill_ellipse(rx, ry, 2.6, 2.0, cv.c("cream", 0))
        cv.fill_ellipse(rx, ry, 1.8, 1.3, cv.c("cream", 4))

    # Massive arched upper maxilla spanning x=6..41, apex at y=4..10
    for i in range(64):
        ang = math.pi * (i / 63.0)  # 0 (right) .. pi (left)
        cx = 23.5 + 16.5 * math.cos(ang)
        cy = 20.0 - 14.5 * math.sin(ang)
        thick = 3.2 + 1.2 * math.sin(ang)
        cv.fill_ellipse(cx, cy, thick, thick * 0.85, cv.c("cream", 0))

    for i in range(64):
        ang = math.pi * (i / 63.0)
        cx = 23.5 + 16.5 * math.cos(ang)
        cy = 20.0 - 14.5 * math.sin(ang)
        thick = 2.3 + 1.0 * math.sin(ang)
        cv.fill_ellipse(cx, cy, thick, thick * 0.8, cv.c("cream", 5))
        cv.fill_ellipse(cx - 0.5, cy - 0.8, max(1.0, thick * 0.55), max(1.0, thick * 0.45), cv.c("white", 6))

    # Serrated triangular white shark teeth pointing inward along upper arch!
    for i in range(5, 59, 5):
        ang = math.pi * (i / 63.0)
        bx = 23.5 + 14.2 * math.cos(ang)
        by = 20.5 - 12.2 * math.sin(ang)
        # Inward normal toward (23.5, 24)
        nx = (23.5 - bx) * 0.24
        ny = (24.0 - by) * 0.24
        tx, ty = int(round(bx + nx)), int(round(by + ny))
        ix, iy = int(round(bx)), int(round(by))
        cv.line(ix - 1, iy, tx, ty, cv.c("cream", 0))
        cv.line(ix + 1, iy, tx, ty, cv.c("cream", 0))
        cv.line(ix, iy, tx, ty, cv.c("white", 6))

    # Lower jaw inward teeth on left & right sides (x<=12 and x>=35)
    for ty in (23, 27, 31):
        cv.line(9, ty, 12, ty - 1, cv.c("white", 6))
        cv.set_px(12, ty - 1, cv.c("cream", 5))
        cv.line(38, ty, 35, ty - 1, cv.c("white", 6))
        cv.set_px(35, ty - 1, cv.c("cream", 5))

    # Apex crimson pirate rag & iron anchor chains on side posts
    cv.fill_rect(21, 3, 6, 3, cv.c("red", 3))
    cv.hline(22, 25, 3, cv.c("red", 4))
    cv.line(19, 2, 28, 9, cv.c("steel", 4))
    cv.line(28, 2, 19, 9, cv.c("steel", 5))

    # Heavy chain drapes & two glowing amber lanterns hanging at left/right haunches (x=11, x=36)
    for lx in (11, 36):
        cv.vline(lx, 15, 19, cv.c("steel", 3))
        cv.fill_rect(lx - 2, 19, 5, 6, cv.c("kuro", 0))
        cv.hline(lx - 2, lx + 2, 19, cv.c("yellow", 4))
        cv.fill_rect(lx - 1, 20, 3, 4, cv.c("orange", 4))
        cv.set_px(lx, 21, cv.c("yellow", 5))
        cv.set_px(lx, 22, cv.c("white", 6))

    # Kelp strands on outer posts
    cv.vline(3, 26, 36, cv.c("foliage", 3))
    cv.vline(44, 25, 36, cv.c("teal", 3))
    return cv


# ---------------------------------------------------------------------------
# 8. pi-ogv2-barnacle-giant-anchor-chain (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_08_giant_anchor_chain(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(16, 27, 13, 4, "asphalt")

    # Top forged iron shackle ring (cx=15, cy=4)
    cv.fill_ellipse(15, 4, 3.2, 2.5, cv.c("kuro", 0))
    cv.fill_ellipse(15, 4, 2.2, 1.6, cv.c("steel", 4))
    cv.fill_rect(14, 4, 3, 1, TRANSPARENT)

    # Heavy banded wooden Admiralty stock crossbar (x=5..25, y=6..11)
    cv.box34(5, 6, 21, 2, 4, "wood", seed=81, grain="wood")
    for sx in (8, 12, 18, 22):
        cv.vline(sx, 6, 11, cv.c("steel", 3))
        cv.set_px(sx, 7, cv.c("steel", 5))

    # Thick forged iron central shank (x=13..17, y=5..26)
    cv.fill_rect(13, 5, 5, 21, cv.c("kuro", 0))
    for y in range(6, 26):
        cv.set_px(14, y, cv.c("steel", 4 if y % 4 else 5))
        cv.set_px(15, y, cv.c("steel", 3))
        cv.set_px(16, y, cv.c("kuro", 2))

    # Wide curved iron crown & twin arms (x=3..27, y=17..28)
    for i in range(41):
        ang = math.pi * (0.12 + 0.76 * i / 40.0)
        ax = 15.0 + 11.0 * math.cos(ang)
        ay = 16.5 + 9.5 * math.sin(ang)
        cv.fill_ellipse(ax, ay, 2.4, 2.2, cv.c("kuro", 0))
    for i in range(41):
        ang = math.pi * (0.12 + 0.76 * i / 40.0)
        ax = 15.0 + 11.0 * math.cos(ang)
        ay = 16.5 + 9.5 * math.sin(ang)
        cv.fill_ellipse(ax, ay - 0.3, 1.5, 1.3, cv.c("steel", 3 if ax > 15 else 4))

    # Broad triangular anchor flukes/bills at left (x=2..9, y=16..23) & right (x=21..28, y=16..23)
    cv.fill_poly([(4, 16), (9, 19), (6, 24), (2, 21)], cv.c("kuro", 0))
    cv.fill_poly([(4, 17), (8, 19), (6, 23), (3, 21)], cv.c("steel", 4))
    cv.set_px(4, 18, cv.c("steel", 6))

    cv.fill_poly([(26, 16), (28, 21), (24, 24), (21, 19)], cv.c("kuro", 0))
    cv.fill_poly([(26, 17), (27, 21), (24, 23), (22, 19)], cv.c("steel", 3))
    cv.set_px(25, 18, cv.c("steel", 5))

    # Heavy chain links coiled around shank & pooled at bottom-right
    chain_pts = [(16, 12), (18, 14), (14, 16), (17, 19), (20, 23), (23, 26), (27, 27), (29, 26)]
    for cx, cy in chain_pts:
        cv.fill_ellipse(cx, cy, 2.2, 1.6, cv.c("kuro", 0))
        cv.hline(cx - 1, cx + 1, cy, cv.c("steel", 5 if cx < 22 else 4))

    # Pale calcareous barnacle clusters + wet turquoise sea-kelp ribbons
    for bx, by in ((6, 22), (7, 23), (12, 24), (13, 25), (15, 26), (23, 22)):
        cv.fill_rect(bx, by, 2, 2, cv.c("cream", 4))
        cv.set_px(bx, by, cv.c("white", 6))
    for kx, ky, kh in ((8, 8, 6), (9, 9, 5), (19, 10, 5), (11, 21, 5)):
        cv.vline(kx, ky, ky + kh, cv.c("foliage", 2))
        cv.vline(kx + 1, ky + 1, ky + kh - 1, cv.c("teal", 4))
    return cv


# ---------------------------------------------------------------------------
# 9. pi-ogv2-smuggler-rowboat-supply-load (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_09_smuggler_rowboat(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.fill_ellipse(25, 26, 20, 4.5, cv.c("asphalt", 0))

    # Clinker-built wooden jolly boat hull (pointed bow at left x=4, transom stern at right x=44)
    hull_outer = [(4, 17), (14, 11), (42, 11), (45, 16), (42, 25), (15, 27), (6, 22)]
    cv.fill_poly(hull_outer, cv.c("darkwood", 0))

    # Exterior overlapping hull strakes (y=17..26)
    for y in range(17, 27):
        for x in range(5, 45):
            if cv.get_px(x, y)[3] == 0:
                continue
            if y == 26 or cv.get_px(x, y + 1)[3] == 0 or cv.get_px(x - 1, y)[3] == 0 or cv.get_px(x + 1, y)[3] == 0:
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif (y - 17) % 3 == 0:
                cv.set_px(x, y, cv.c("darkwood", 2))
            else:
                idx = 4 if x < 24 and y < 22 else (3 if x < 35 else 2)
                cv.set_px(x, y, cv.c("wood", idx))

    # Open 3/4 boat interior & lit cedar gunwale rail (y=11..19)
    gunwale = [(6, 17), (15, 12), (41, 12), (43, 16), (39, 19), (15, 20)]
    cv.fill_poly(gunwale, cv.c("cedar", 5))
    interior = [(9, 17), (16, 13), (40, 13), (41, 16), (38, 18), (16, 19)]
    cv.fill_poly(interior, cv.c("darkwood", 2))
    # Thwart benches inside hull
    for tx in (15, 26, 37):
        cv.vline(tx, 13, 18, cv.c("floorwood", 4))

    # Smuggler cargo inside boat: turquoise-tarped crate + wooden crate + small rum keg
    cv.box34(16, 8, 10, 3, 6, "teal", seed=91, grain="wood")
    # Criss-cross rope lashing over tarped crate
    cv.line(17, 9, 24, 15, cv.c("straw", 4))
    cv.line(24, 9, 17, 15, cv.c("straw", 4))

    cv.box34(25, 10, 8, 3, 5, "cedar", seed=92, grain="wood")
    horizontal_cask(cv, 32, 8, 9, 9, seed=93)

    # Pair of long wooden oars resting diagonally across gunwale (x=11..39, y=15..25)
    cv.line(12, 16, 36, 23, cv.c("darkwood", 0), thick=2)
    cv.line(12, 16, 36, 23, cv.c("cedar", 5))
    cv.fill_poly([(33, 22), (40, 23), (39, 25), (32, 24)], cv.c("cha", 6))

    cv.line(14, 19, 34, 26, cv.c("darkwood", 0), thick=2)
    cv.line(14, 19, 34, 26, cv.c("cedar", 4))
    cv.fill_poly([(31, 25), (38, 26), (37, 28), (30, 27)], cv.c("cha", 5))

    # Iron bow bracket & warm glowing amber bow lantern at prow (x=2..7, y=9..17)
    cv.line(6, 16, 4, 10, cv.c("steel", 4))
    cv.fill_rect(2, 11, 4, 5, cv.c("kuro", 0))
    cv.hline(2, 5, 11, cv.c("yellow", 4))
    cv.fill_rect(3, 12, 2, 3, cv.c("orange", 4))
    cv.set_px(3, 12, cv.c("white", 6))
    return cv


# ---------------------------------------------------------------------------
# 10. pi-ogv2-harbor-crane-cargo-net (3x3 = 48x48)
# ---------------------------------------------------------------------------
def draw_10_harbor_crane(ramps: dict) -> Canvas:
    cv = Canvas(3, 3, ramps)
    # Crane plinth shadow at left + suspended cargo net drop shadow at right
    cv.rect_shadow(3, 39, 21, 7, "asphalt")
    cv.ground_shadow(36, 44, 8, 2.5, "asphalt")

    # Heavy coral-stone & bolted timber wharf crane base (x=3..23, y=34..45)
    coral_plinth(cv, 3, 36, 20, 3, 7, seed=101)
    cv.box34(5, 33, 16, 3, 4, "wood", seed=102, grain="wood")

    # Diagonal timber knee braces supporting main mast
    cv.line(6, 34, 11, 22, cv.c("darkwood", 0), thick=3)
    cv.line(6, 34, 11, 22, cv.c("wood", 4))
    cv.line(19, 34, 14, 22, cv.c("darkwood", 0), thick=3)
    cv.line(19, 34, 14, 22, cv.c("wood", 3))

    # Sturdy vertical timber mast post (x=10..15, y=5..35)
    cv.fill_rect(10, 5, 6, 30, cv.c("darkwood", 0))
    for y in range(6, 35):
        cv.set_px(11, y, cv.c("cedar", 5))
        cv.set_px(12, y, cv.c("wood", 4))
        cv.set_px(13, y, cv.c("wood", 3))
        cv.set_px(14, y, cv.c("wood", 2))
    # Iron mast collars
    for cy in (8, 18, 28):
        cv.hline(10, 15, cy, cv.c("steel", 4))
        cv.set_px(11, cy, cv.c("steel", 6))

    # Iron-geared rope winch drum & crank wheel at mast waist (x=6..19, y=26..32)
    cv.cylinder34(17, 27, 3, 2, 4, "straw", rim_ramp="steel", seed=103)
    cv.stroke_ellipse(8, 28, 3, 3, cv.c("steel", 4))
    cv.set_px(8, 28, cv.c("yellow", 4))

    # Angled heavy jib boom (x=12..42, y=4..16) + diagonal knee strut + top stay rope
    cv.line(12, 15, 41, 7, cv.c("darkwood", 0), thick=4)
    cv.line(12, 14, 41, 6, cv.c("wood", 4), thick=2)
    cv.line(13, 13, 40, 6, cv.c("cedar", 5))

    cv.line(15, 24, 30, 11, cv.c("darkwood", 0), thick=3)
    cv.line(15, 24, 30, 11, cv.c("wood", 3))
    # Tension stay rope from masthead (13, 5) to jib tip (40, 6)
    cv.line(13, 5, 40, 6, cv.c("straw", 4))

    # Iron pulley tackle block & hoist cables at x=37..41, y=8..23
    cv.fill_rect(37, 8, 5, 5, cv.c("kuro", 0))
    cv.fill_rect(38, 9, 3, 3, cv.c("steel", 4))
    cv.set_px(39, 10, cv.c("yellow", 4))
    cv.vline(38, 13, 21, cv.c("straw", 3))
    cv.vline(40, 13, 21, cv.c("straw", 4))
    # Forged iron cargo hook (x=38..40, y=21..24)
    cv.vline(39, 21, 24, cv.c("steel", 5))
    cv.set_px(38, 24, cv.c("steel", 4))

    # Suspended Rope Cargo Net filled with 3/4 Crates & Turquoise Jug (x=27..45, y=24..40)
    # Sling ropes fanning from hook (39, 23) to net corners
    for nx in (28, 34, 40, 44):
        cv.line(39, 23, nx, 28, cv.c("straw", 4 if nx < 39 else 3))

    # Cargo crates & jar inside net
    cv.box34(28, 28, 10, 3, 8, "cedar", seed=104, grain="wood")
    cv.box34(36, 29, 8, 3, 7, "floorwood", seed=105, grain="wood")
    cv.cylinder34(35, 26, 3, 1, 4, "teal", rim_ramp="cream", seed=106)

    # Criss-cross hemp diamond net mesh wrapping the suspended load
    for d in range(-6, 12, 4):
        cv.line(max(28, 28 + d), 28, min(44, 38 + d), 38, cv.c("straw", 4))
        cv.line(min(44, 42 - d), 28, max(28, 32 - d), 38, cv.c("straw", 3))
    cv.hline(29, 43, 39, cv.c("straw", 2))
    return cv


# ---------------------------------------------------------------------------
# 11. pi-ogv2-pirate-jolly-roger-mast (2x4 = 32x64)
# ---------------------------------------------------------------------------
def draw_11_jolly_roger_mast(ramps: dict) -> Canvas:
    cv = Canvas(2, 4, ramps)
    cv.ground_shadow(16, 59, 12, 3.5, "asphalt")

    # Deck mast partner collar & fife rail with belaying pins (x=5..26, y=51..61)
    cv.box34(5, 52, 22, 4, 6, "floorwood", seed=111, grain="wood")
    for px in (8, 11, 20, 23):
        cv.vline(px, 50, 53, cv.c("yellow", 4))
        cv.set_px(px, 50, cv.c("yellow", 5))
    rope_coil_small(cv, 9, 59, 4, 2)

    # Tall tapered mainmast & topmast (x=13..18, y=3..55)
    for y in range(4, 55):
        w = 4 if y < 22 else 6
        x0 = 16 - w // 2
        for dx in range(w):
            x = x0 + dx
            if dx == 0 or dx == w - 1:
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif dx == 1:
                cv.set_px(x, y, cv.c("cedar", 5))
            elif dx == 2:
                cv.set_px(x, y, cv.c("cha", 5))
            else:
                cv.set_px(x, y, cv.c("wood", 3))
    # Brass masthead truck ball
    cv.fill_ellipse(16, 3, 2.0, 1.5, cv.c("yellow", 5))

    # Rope shroud ratlines (rope ladders) from deck channels up to crow's nest (y=30..53)
    for side, sx_bot, sx_top in ((-1, 4, 10), (1, 27, 21)):
        cv.line(sx_bot, 53, sx_top, 30, cv.c("straw", 3))
        cv.line(sx_bot + (2 if side < 0 else -2), 53, sx_top + (1 if side < 0 else -1), 30, cv.c("straw", 2))
        for ry in range(33, 52, 4):
            t = (ry - 30) / 23.0
            xa = int(round(sx_top + t * (sx_bot - sx_top)))
            xb = xa + (2 if side < 0 else -2)
            cv.hline(xa, xb, ry, cv.c("straw", 4))

    # 3/4 Wooden Crow's Nest Lookout Tub (x=8..23, y=20..31)
    # Trestle platform beneath tub
    cv.fill_rect(7, 30, 18, 2, cv.c("darkwood", 0))
    cv.hline(8, 23, 30, cv.c("wood", 4))
    cv.cylinder34(15, 22, 7, 3, 8, "wood", rim_ramp="cedar", seed=112)
    # Dark interior hollow of lookout tub + iron hoops
    cv.fill_ellipse(15, 22, 5, 1.8, cv.c("darkwood", 1))
    cv.hline(9, 21, 25, cv.c("steel", 4))
    cv.hline(9, 21, 28, cv.c("steel", 3))
    # Brass spyglass resting on crow's nest rim pointing left!
    cv.line(6, 20, 12, 22, cv.c("yellow", 5), thick=2)
    cv.set_px(6, 20, cv.c("glass", 6))

    # Billowing Dark Jolly Roger Banner (x=16..30, y=5..18)
    for x in range(16, 31):
        wave = int(round(math.sin((x - 16) * 0.5) * 1.2))
        ya = 5 + wave
        yb = 16 + wave - (1 if x >= 28 else 0)
        if x >= 29 and (yb - ya) > 5:
            # Forked swallowtail tip
            mid = (ya + yb) // 2
            for y in range(ya, yb + 1):
                if abs(y - mid) <= 1:
                    continue
                cv.set_px(x, y, cv.c("kuro", 0 if y in (ya, yb) else 1))
        else:
            for y in range(ya, yb + 1):
                if y in (ya, yb) or x == 16:
                    cv.set_px(x, y, cv.c("kuro", 0))
                else:
                    shade = 2 if (x - 16) % 6 in (1, 2) else 1
                    cv.set_px(x, y, cv.c("kuro", shade))

    # Crisp White Skull & Crossed Silver Cutlasses on Banner (x=19..27, y=7..15)
    cv.line(19, 14, 27, 8, cv.c("steel", 5))
    cv.line(19, 8, 27, 14, cv.c("steel", 6))
    cv.set_px(19, 14, cv.c("yellow", 4))
    cv.set_px(27, 14, cv.c("yellow", 4))
    cv.fill_rect(22, 8, 3, 3, cv.c("white", 6))
    cv.set_px(22, 9, cv.c("kuro", 0))
    cv.set_px(24, 9, cv.c("kuro", 0))
    cv.hline(22, 24, 11, cv.c("cream", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. pi-ogv2-cutlass-flintlock-armory-rack (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_12_armory_rack(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(3, 25, 42, 6, "asphalt")

    # Sturdy 3/4 Teak Gun-Deck Armory Rack
    # Lower storage box tray (x=3..44, y=20..29)
    cv.box34(3, 20, 42, 4, 6, "floorwood", seed=121, grain="wood")
    # Dark interior tray slot
    cv.fill_rect(6, 21, 36, 2, cv.c("darkwood", 1))

    # Left & right vertical standards + back slats + notched top bar
    for sx in (4, 41):
        cv.fill_rect(sx, 5, 4, 17, cv.c("darkwood", 0))
        cv.fill_rect(sx + 1, 6, 2, 15, cv.c("wood", 4))
    # Horizontal back panel slats for pistol mounting (x=8..41, y=11..18)
    cv.fill_rect(7, 11, 35, 3, cv.c("darkwood", 0))
    cv.hline(8, 40, 12, cv.c("wood", 3))
    cv.fill_rect(7, 16, 35, 3, cv.c("darkwood", 0))
    cv.hline(8, 40, 17, cv.c("wood", 3))

    # Top notched crossbar (x=3..44, y=4..8) with brass corner plates
    cv.box34(3, 4, 42, 2, 3, "wood", seed=122, grain="wood")
    for bx in (4, 42):
        cv.fill_rect(bx, 5, 2, 2, cv.c("yellow", 4))

    # Four Curved Brass-Hilted Steel Cutlasses on left (x=9..23, y=7..22)
    for cx in (9, 13, 17, 21):
        # Curved steel blade
        for dy in range(11):
            bx = cx + (1 if dy < 4 else 0)
            y = 11 + dy
            cv.set_px(bx, y, cv.c("steel", 6 if dy % 4 == 0 else 5))
            cv.set_px(bx + 1, y, cv.c("steel", 2))
        # Brass basket D-guard & grip at top (y=7..10)
        cv.fill_rect(cx - 1, 8, 3, 3, cv.c("yellow", 4))
        cv.set_px(cx - 1, 9, cv.c("orange", 5))
        cv.set_px(cx, 7, cv.c("darkwood", 2))

    # Two Angled Brass-Mounted Flintlock Pistols at center-right (x=25..35)
    for py in (9, 15):
        # Angled walnut stock + steel barrel + brass butt-cap & lockplate
        cv.line(25, py + 2, 33, py, cv.c("kuro", 0), thick=2)
        cv.line(28, py + 1, 34, py, cv.c("steel", 5))
        cv.fill_rect(25, py + 1, 3, 3, cv.c("cha", 4))
        cv.set_px(25, py + 3, cv.c("yellow", 5))
        cv.set_px(29, py + 1, cv.c("yellow", 4))

    # Steel Boarding Axe at right (x=37..41, y=7..22)
    cv.vline(38, 7, 22, cv.c("wood", 5))
    cv.vline(39, 7, 22, cv.c("darkwood", 1))
    cv.fill_poly([(35, 8), (38, 9), (38, 12), (35, 13)], cv.c("steel", 5))
    cv.vline(35, 8, 13, cv.c("white", 6))

    # Curved ivory/brass powder horn hanging at right + cannon shot in tray
    cv.line(42, 13, 45, 17, cv.c("cream", 5), thick=2)
    cv.set_px(42, 13, cv.c("yellow", 4))
    cv.set_px(43, 11, cv.c("red", 3))
    return cv


# ---------------------------------------------------------------------------
# 13. pi-ogv2-tropical-macaw-perch-cage (1x2 = 16x32)
# ---------------------------------------------------------------------------
def draw_13_macaw_perch(ramps: dict) -> Canvas:
    cv = Canvas(1, 2, ramps)
    cv.ground_shadow(8, 28, 5, 2, "asphalt")

    # Turned mahogany pedestal base & shaft (x=3..12, y=16..29)
    cv.cylinder34(8, 26, 4, 2, 3, "floorwood", rim_ramp="cedar", seed=131)
    cv.vline(7, 16, 26, cv.c("wood", 4))
    cv.vline(8, 16, 26, cv.c("darkwood", 1))
    cv.hline(6, 9, 21, cv.c("yellow", 4))

    # Gleaming circular brass ring hoop (cx=8, cy=11, rx=6, ry=6)
    cv.stroke_ellipse(8, 11, 6, 6, cv.c("orange", 1))
    for i in range(36):
        ang = 2.0 * math.pi * i / 36.0
        rx = int(round(8 + 5.6 * math.cos(ang)))
        ry = int(round(11 + 5.6 * math.sin(ang)))
        cv.set_px(rx, ry, cv.c("yellow", 5 if (math.cos(ang) + math.sin(ang)) < 0 else 3))
    # Top hanging brass finial
    cv.set_px(8, 4, cv.c("yellow", 5))

    # Wooden crossbar perch + brass fruit cup on right
    cv.hline(2, 13, 15, cv.c("cedar", 5))
    cv.hline(2, 13, 16, cv.c("darkwood", 0))
    cv.fill_rect(11, 13, 3, 3, cv.c("yellow", 4))
    cv.set_px(12, 12, cv.c("foliage", 5))
    cv.set_px(11, 12, cv.c("orange", 5))

    # Vivid Scarlet-and-Teal Macaw Parrot perched at center (x=5..10, y=6..24)
    # Long streaming blue & scarlet tail feathers hanging below perch (y=17..24)
    cv.vline(7, 17, 24, cv.c("red", 3))
    cv.vline(8, 17, 23, cv.c("blue", 4))
    cv.set_px(7, 24, cv.c("teal", 4))

    # Parrot body & folded multicolour wing (y=9..15)
    cv.fill_ellipse(7.5, 12, 2.5, 3.2, cv.c("red", 0))
    cv.fill_ellipse(7.5, 12, 1.8, 2.5, cv.c("red", 4))
    # Yellow-gold upper wing covert + turquoise/blue primary feathers
    cv.fill_rect(6, 11, 2, 2, cv.c("yellow", 5))
    cv.fill_rect(6, 13, 2, 2, cv.c("teal", 4))
    cv.set_px(6, 14, cv.c("blue", 4))

    # Scarlet head, white cheek patch & hooked ivory/dark beak (y=6..9)
    cv.fill_rect(6, 6, 4, 4, cv.c("red", 4))
    cv.set_px(7, 6, cv.c("red", 5))
    cv.fill_rect(8, 7, 2, 2, cv.c("white", 6))
    cv.set_px(8, 7, cv.c("kuro", 0))  # eye
    cv.fill_rect(10, 7, 2, 2, cv.c("cream", 5))  # upper curved beak
    cv.set_px(10, 9, cv.c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 14. pi-ogv2-kraken-tentacle-totem-stone (2x3 = 32x48)
# ---------------------------------------------------------------------------
def draw_14_kraken_totem(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 12, 3, "asphalt")

    # Stepped damp sea-stone altar plinth (x=4..27, y=35..45)
    cv.box34(4, 36, 24, 3, 6, "kawara", seed=141, grain="stone")
    for x in range(5, 27):
        if x % 3 != 0:
            cv.set_px(x, 43, cv.c("moss", 2))
            cv.set_px(x, 42, cv.c("teal", 2))

    # Monolithic carved deep-sea totem shaft & bulbous kraken head (x=8..23, y=9..37)
    cv.cylinder34(16, 12, 7, 3, 24, "kawara", rim_ramp="stone", seed=142)

    # Coral & glowing cyan sea-crystal crown atop kraken head (x=7..24, y=3..12)
    cv.crystal_spire(16, 12, 3, 8, "teal", tilt=0)
    cv.crystal_spire(11, 13, 2, 6, "red", tilt=-1)
    cv.crystal_spire(21, 13, 2, 6, "pink", tilt=1)

    # Fierce carved stone brow & glowing cyan sea-gem eyes (y=16..22)
    cv.hline(10, 21, 16, cv.c("kuro", 0))
    cv.hline(11, 20, 15, cv.c("kawara", 6))
    for ex in (12, 19):
        cv.fill_rect(ex - 1, 17, 3, 3, cv.c("kuro", 0))
        cv.fill_rect(ex - 1, 17, 2, 2, cv.c("teal", 5))
        cv.set_px(ex - 1, 17, cv.c("white", 6))

    # Bioluminescent cyan carved rune groove on forehead & chest
    cv.vline(16, 13, 15, cv.c("glass", 6))
    cv.hline(14, 18, 22, cv.c("teal", 4))

    # Four curling carved kraken tentacles wrapping column & spilling onto plinth!
    # Left upper & lower curling tentacles
    left_tent = [(12, 21), (8, 23), (5, 27), (6, 32), (9, 34), (6, 37)]
    for i in range(len(left_tent) - 1):
        x0, y0 = left_tent[i]
        x1, y1 = left_tent[i + 1]
        cv.line(x0, y0, x1, y1, cv.c("kuro", 0), thick=4)
        cv.line(x0, y0, x1, y1, cv.c("kawara", 5), thick=2)
    # Right upper & lower curling tentacles
    right_tent = [(20, 21), (24, 23), (27, 27), (26, 32), (23, 34), (26, 37)]
    for i in range(len(right_tent) - 1):
        x0, y0 = right_tent[i]
        x1, y1 = right_tent[i + 1]
        cv.line(x0, y0, x1, y1, cv.c("kuro", 0), thick=4)
        cv.line(x0, y0, x1, y1, cv.c("kawara", 4), thick=2)
    # Front inner pair of tentacles
    cv.line(14, 22, 11, 36, cv.c("kuro", 0), thick=3)
    cv.line(14, 22, 11, 36, cv.c("kawara", 5))
    cv.line(18, 22, 21, 36, cv.c("kuro", 0), thick=3)
    cv.line(18, 22, 21, 36, cv.c("kawara", 4))

    # Pale suction-cup dots & glowing teal coral nodes
    for sx, sy in ((6, 27), (7, 31), (12, 28), (11, 33), (25, 27), (25, 31), (20, 28), (21, 33)):
        cv.set_px(sx, sy, cv.c("kinari", 4))
    for gx, gy in ((7, 37), (25, 37), (16, 26)):
        cv.set_px(gx, gy, cv.c("teal", 5))
    return cv


# ---------------------------------------------------------------------------
# 15. pi-ogv2-shipwright-tar-caulking-pot (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_15_tar_caulking_pot(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.ground_shadow(9, 27, 7, 3, "asphalt")
    cv.rect_shadow(15, 24, 15, 6, "asphalt")

    # Left: Stone fire ring with glowing red/orange embers (x=3..15, y=21..28)
    cv.cylinder34(9, 23, 6, 2, 4, "stone", liquid_ramp="orange", seed=151)
    for ex, ey in ((7, 23), (9, 24), (11, 23), (8, 25)):
        cv.set_px(ex, ey, cv.c("yellow", 5 if (ex + ey) % 2 == 0 else 4))
        cv.set_px(ex, ey + 1, cv.c("red", 4))

    # Squat cast-iron caulking pot suspended on 3 iron legs over fire (x=3..15, y=11..22)
    cv.vline(5, 20, 25, cv.c("kuro", 0))
    cv.vline(13, 20, 25, cv.c("kuro", 0))
    cv.cylinder34(9, 13, 6, 3, 8, "kuro", rim_ramp="steel", seed=152)
    # Glossy bubbling black pitch/tar inside pot (dark navy/ink + cyan/grey sheen)
    cv.fill_ellipse(9, 13, 4.5, 1.8, cv.c("ink", 0))
    cv.set_px(7, 13, cv.c("steel", 4))
    cv.set_px(10, 12, cv.c("glass", 4))
    # Wooden tar-stirring paddle sticking up-left (x=3..8, y=5..13)
    cv.line(4, 6, 8, 13, cv.c("cedar", 5), thick=2)
    cv.line(4, 6, 8, 13, cv.c("wood", 4))

    # Right: Sturdy 3/4 Shipwright Workbench (x=15..30, y=12..28)
    # Four stout timber legs + stretcher bar
    for lx in (16, 27):
        cv.fill_rect(lx, 18, 3, 10, cv.c("darkwood", 0))
        cv.vline(lx + 1, 18, 27, cv.c("wood", 3))
    cv.hline(17, 28, 23, cv.c("wood", 2))
    # Thick oak benchtop (x=15..30, y=12..18)
    cv.box34(15, 12, 15, 4, 3, "cedar", seed=153, grain="wood")

    # Oakum hemp rope coil on bench + wooden caulking mallet + wood plane
    rope_coil_small(cv, 20, 13, 3, 2)
    # Caulking mallet (T-head)
    cv.fill_rect(25, 10, 4, 3, cv.c("wood", 4))
    cv.hline(25, 28, 10, cv.c("cha", 6))
    cv.line(26, 13, 24, 15, cv.c("cedar", 5))
    # Carpenter wood plane & golden shavings on floor below bench
    cv.fill_rect(20, 25, 5, 3, cv.c("floorwood", 4))
    cv.set_px(22, 24, cv.c("steel", 5))
    cv.set_px(18, 28, cv.c("yellow", 4))
    cv.set_px(26, 28, cv.c("straw", 5))
    return cv


# ---------------------------------------------------------------------------
# 16. pi-ogv2-lobster-trap-buoy-stack (2x2 = 32x32)
# ---------------------------------------------------------------------------
def draw_16_lobster_trap_stack(ramps: dict) -> Canvas:
    cv = Canvas(2, 2, ramps)
    cv.rect_shadow(2, 24, 28, 6, "asphalt")

    # Bottom wide 3/4 slatted wooden lobster trap (x=2..23, y=16..28)
    cv.box34(2, 16, 21, 4, 8, "cedar", seed=161, grain="wood")
    # Slatted cage openings revealing dark hollow & white funnel net
    for sx in range(5, 20, 3):
        cv.vline(sx, 21, 26, cv.c("darkwood", 0))
        cv.vline(sx, 17, 19, cv.c("wood", 2))
    cv.fill_ellipse(21, 23, 1.5, 2.5, cv.c("straw", 5))
    cv.set_px(21, 23, cv.c("darkwood", 0))

    # Upper stacked arched bamboo/slatted lobster pot (x=4..19, y=6..16)
    cv.box34(4, 7, 15, 4, 6, "cha", seed=162, grain="wood")
    for sx in range(6, 17, 3):
        cv.vline(sx, 11, 15, cv.c("darkwood", 0))
        cv.vline(sx, 8, 10, cv.c("wood", 3))
    # Rope handle on top trap
    cv.hline(9, 13, 6, cv.c("straw", 4))

    # Draped turquoise fishing net across right side & foreground (x=17..30, y=12..29)
    net_pts = [(18, 12), (25, 14), (30, 22), (28, 29), (18, 29)]
    cv.fill_poly(net_pts, cv.c("teal", 1))
    for y in range(13, 29):
        for x in range(18, 30):
            if cv.get_px(x, y) == cv.c("teal", 1) and (x + y) % 2 == 0:
                cv.set_px(x, y, cv.c("teal", 3 if (x - y) % 4 == 0 else 2))

    # Three hand-blown glass fishing floats in rope mesh (2 cyan-turquoise, 1 crimson-amber)
    floats = [
        (24, 18, 3.5, "glass", "teal"),
        (26, 25, 3.8, "teal", "glass"),
        (19, 25, 3.2, "red", "orange"),
    ]
    for fx, fy, fr, r_main, r_hi in floats:
        cv.fill_ellipse(fx, fy, fr, fr, cv.c("kuro", 0))
        cv.fill_ellipse(fx, fy, fr - 0.8, fr - 0.8, cv.c(r_main, 3))
        cv.fill_ellipse(fx - 0.6, fy - 0.6, fr * 0.55, fr * 0.55, cv.c(r_hi, 5))
        cv.set_px(int(fx - 1), int(fy - 1), cv.c("white", 6))
        # Criss-cross rope harness knot
        cv.set_px(int(fx + 1), int(fy + 1), cv.c("straw", 4))
    return cv


# ---------------------------------------------------------------------------
# 17. pi-ogv2-captain-globe-sextant-table (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_17_captain_table(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    cv.rect_shadow(4, 25, 40, 6, "asphalt")

    # Carved mahogany baluster legs (y=22..29)
    for lx in (5, 16, 29, 40):
        cv.fill_rect(lx, 22, 3, 7, cv.c("darkwood", 0))
        cv.vline(lx + 1, 22, 28, cv.c("floorwood", 3))
        cv.set_px(lx + 1, 25, cv.c("yellow", 4))

    # Wide 3/4 Carved Cabin Tabletop & Drawer Apron (x=3..44, y=9..23)
    cv.box34(3, 9, 42, 9, 5, "floorwood", seed=171, grain="wood")
    # Brass corner inlays & drawer pulls on front apron
    for bx in (4, 42):
        cv.fill_rect(bx, 10, 2, 2, cv.c("yellow", 4))
    for dx in (10, 22, 34):
        cv.fill_rect(dx, 19, 5, 3, cv.c("darkwood", 1))
        cv.hline(dx + 1, dx + 3, 20, cv.c("yellow", 5))

    # Center: Unrolled Sea Chart with Compass Rose Star & Islands (NO Latin letters!)
    cv.fill_rect(15, 10, 17, 7, cv.c("wood", 1))
    cv.fill_rect(16, 11, 15, 5, cv.c("cream", 5))
    # Scroll rolled edges left & right
    cv.vline(16, 10, 16, cv.c("cream", 6))
    cv.vline(30, 10, 16, cv.c("cream", 4))
    # Blue ocean patch, green isle & 4-point red/gold compass rose star
    cv.fill_rect(18, 12, 6, 3, cv.c("glass", 4))
    cv.fill_rect(19, 13, 2, 2, cv.c("foliage", 4))
    cv.set_px(27, 13, cv.c("yellow", 5))
    cv.set_px(27, 12, cv.c("red", 4))
    cv.set_px(27, 14, cv.c("red", 3))
    cv.set_px(26, 13, cv.c("orange", 4))
    cv.set_px(28, 13, cv.c("orange", 4))

    # Left: Terrestrial Brass-Cradled Globe (x=6..14, y=3..15)
    cv.fill_rect(9, 13, 3, 2, cv.c("yellow", 4))
    cv.hline(8, 13, 15, cv.c("orange", 4))
    # Brass meridian ring
    cv.stroke_ellipse(10, 8, 4.5, 4.5, cv.c("yellow", 5))
    # Ocean & continent sphere
    cv.fill_ellipse(10, 8, 3.5, 3.5, cv.c("blue", 3))
    cv.fill_ellipse(9.5, 7.5, 2.2, 1.5, cv.c("foliage", 4))
    cv.fill_rect(10, 9, 2, 2, cv.c("earth", 4))
    cv.set_px(8, 6, cv.c("white", 6))

    # Front-center: Brass Spyglass (x=19..29, y=16..17)
    cv.line(19, 17, 28, 16, cv.c("yellow", 5))
    cv.set_px(28, 16, cv.c("glass", 6))

    # Right: Gleaming Triangular Brass Sextant (x=32..38, y=11..16)
    cv.fill_poly([(35, 11), (32, 16), (38, 16)], cv.c("orange", 1))
    cv.line(35, 11, 32, 15, cv.c("yellow", 5))
    cv.line(35, 11, 38, 15, cv.c("yellow", 4))
    cv.hline(32, 38, 16, cv.c("orange", 4))
    cv.set_px(35, 13, cv.c("glass", 6))

    # Back-right: Skull Candleholder with Burning Wax Candle (x=38..43, y=3..12)
    draw_skull_cap(cv, 40, 10, horned=False)
    cv.vline(40, 6, 8, cv.c("cream", 6))
    cv.flame(40, 6, 4, "orange", "yellow")
    return cv


# ---------------------------------------------------------------------------
# 18. pi-ogv2-lighthouse-fresnel-beacon-brazier (2x3 = 32x48)
# ---------------------------------------------------------------------------
def draw_18_lighthouse_beacon(ramps: dict) -> Canvas:
    cv = Canvas(2, 3, ramps)
    cv.ground_shadow(16, 44, 12, 3, "asphalt")

    # Craggy coral-limestone reef base (x=3..28, y=35..45)
    coral_plinth(cv, 3, 36, 26, 3, 7, seed=181)

    # Tapered octagonal coral-ashlar lighthouse tower with red daymark band (x=7..24, y=19..37)
    for y in range(19, 37):
        t = (y - 19) / 18.0
        rx = int(round(6.5 + t * 2.0))
        cx = 16
        is_red_band = 25 <= y <= 29
        ramp = "red" if is_red_band else "cream"
        for dx in range(-rx, rx + 1):
            x = cx + dx
            if abs(dx) == rx:
                cv.set_px(x, y, cv.c("stone" if not is_red_band else "red", 0))
            else:
                u = dx / max(1.0, float(rx))
                idx = 5 if u < -0.3 else (4 if u < 0.25 else 2)
                if not is_red_band and (y % 4 == 0 or (dx + (y // 4) * 3) % 5 == 0):
                    idx = max(1, idx - 1)
                cv.set_px(x, y, cv.c(ramp, min(len(ramps[ramp]) - 1, idx)))
    # Narrow slit window & iron ladder rungs on tower
    cv.fill_rect(15, 31, 2, 4, cv.c("kuro", 0))
    cv.set_px(15, 32, cv.c("orange", 4))

    # Corbelled stone & iron lantern gallery platform (x=5..26, y=16..20)
    cv.box34(5, 16, 22, 2, 2, "steel", seed=182, grain="metal")
    for rx in range(6, 26, 3):
        cv.vline(rx, 14, 16, cv.c("steel", 4))
    cv.hline(6, 25, 14, cv.c("steel", 5))

    # Brass & Cyan-Glass Fresnel Reflector Lens Cage + Blazing Signal Flame (x=8..23, y=4..16)
    cv.fill_rect(8, 6, 16, 10, cv.c("kuro", 0))
    # Concentric cyan glass Fresnel prism rings
    cv.fill_rect(9, 7, 14, 8, cv.c("glass", 4))
    cv.hline(9, 22, 8, cv.c("glass", 6))
    cv.hline(9, 22, 13, cv.c("glass", 5))

    # Blazing coastal signal flame core inside Fresnel lens!
    cv.flame(16, 15, 8, "orange", "yellow")
    cv.fill_rect(15, 10, 2, 3, cv.c("white", 6))

    # Brass vertical & diagonal lens cage ribs
    for bx in (8, 12, 19, 23):
        cv.vline(bx, 6, 15, cv.c("yellow", 4 if bx > 15 else 5))
    cv.hline(8, 23, 6, cv.c("yellow", 5))
    cv.hline(8, 23, 15, cv.c("orange", 4))

    # Vented copper-brass cupola dome & wind vane finial (y=2..6)
    cv.fill_poly([(7, 6), (16, 2), (24, 6)], cv.c("orange", 0))
    cv.fill_poly([(9, 6), (16, 3), (23, 6)], cv.c("rooftile", 5))
    cv.line(10, 5, 16, 3, cv.c("yellow", 5))
    cv.set_px(16, 1, cv.c("yellow", 5))
    return cv


# ---------------------------------------------------------------------------
# 19. pi-ogv2-driftwood-skull-lantern-post (1x3 = 16x48)
# ---------------------------------------------------------------------------
def draw_19_skull_lantern_post(ramps: dict) -> Canvas:
    cv = Canvas(1, 3, ramps)
    cv.ground_shadow(8, 44, 5.5, 2.5, "asphalt")

    # Coral-stone & kelp reef base (x=2..13, y=39..45)
    coral_plinth(cv, 2, 39, 11, 2, 5, seed=191)
    cv.vline(12, 37, 42, cv.c("teal", 3))
    cv.set_px(13, 39, cv.c("foliage", 4))

    # Crooked S-curved sun-bleached driftwood post (y=9..40)
    for y in range(9, 41):
        cx = int(round(6.5 + 1.2 * math.sin((y - 9) * 0.18)))
        for dx in (-2, -1, 0, 1):
            x = cx + dx
            if dx in (-2, 1):
                cv.set_px(x, y, cv.c("darkwood", 0))
            elif dx == -1:
                cv.set_px(x, y, cv.c("cedar", 5 if y % 5 else 6))
            else:
                cv.set_px(x, y, cv.c("wood", 4 if y % 3 else 3))

    # Jutting driftwood side branch arm extending right (x=7..14, y=13..17)
    cv.line(7, 16, 14, 13, cv.c("darkwood", 0), thick=3)
    cv.line(7, 16, 14, 13, cv.c("cedar", 5))
    # Criss-cross hemp rope lashing at joint
    cv.fill_rect(5, 15, 4, 3, cv.c("straw", 4))
    cv.set_px(6, 16, cv.c("straw", 5))
    cv.hline(5, 8, 28, cv.c("straw", 3))

    # Horned bleached pirate skull cap perched atop post (cx=7, cy=7)
    draw_skull_cap(cv, 7, 7, horned=True)

    # Hanging amber ship lantern on iron chain from branch tip (x=10..15, y=15..27)
    cv.vline(12, 15, 18, cv.c("steel", 4))
    cv.fill_poly([(10, 20), (12, 18), (15, 20)], cv.c("kuro", 0))
    cv.hline(10, 14, 20, cv.c("yellow", 4))
    cv.fill_rect(10, 21, 5, 5, cv.c("kuro", 0))
    cv.fill_rect(11, 21, 3, 4, cv.c("orange", 4))
    cv.fill_rect(11, 22, 2, 2, cv.c("yellow", 5))
    cv.set_px(12, 22, cv.c("white", 6))
    cv.hline(10, 14, 26, cv.c("yellow", 3))
    return cv


# ---------------------------------------------------------------------------
# 20. pi-ogv2-beach-roast-boar-bonfire (3x2 = 48x32)
# ---------------------------------------------------------------------------
def draw_20_beach_roast_bonfire(ramps: dict) -> Canvas:
    cv = Canvas(3, 2, ramps)
    # Warm beach sand pad & firepit shadow
    cv.fill_ellipse(24, 24, 21, 6, cv.c("asphalt", 0))
    cv.fill_ellipse(24, 23, 19, 5.2, cv.c("earth", 3))

    # Ring of coastal fire-stones & crossed charred driftwood logs (x=10..37, y=18..28)
    for ang_i in range(14):
        ang = 2.0 * math.pi * ang_i / 14.0
        sx = int(round(24 + 12.0 * math.cos(ang)))
        sy = int(round(23 + 3.8 * math.sin(ang)))
        cv.fill_ellipse(sx, sy, 2.5, 1.8, cv.c("stone", 0))
        cv.fill_ellipse(sx, sy - 0.3, 1.7, 1.2, cv.c("stone", 4 if sy < 23 else 3))

    # Crossed driftwood logs & glowing ember bed
    cv.line(13, 25, 34, 20, cv.c("darkwood", 1), thick=2)
    cv.line(14, 20, 35, 25, cv.c("wood", 2), thick=2)
    cv.fill_ellipse(24, 22, 8.5, 2.5, cv.c("red", 3))
    cv.fill_ellipse(24, 22, 6.0, 1.8, cv.c("orange", 4))

    # Crackling multi-tongue beach bonfire flames (x=16..31, y=12..23)
    cv.flame(20, 22, 8, "orange", "yellow")
    cv.flame(28, 22, 8, "orange", "yellow")
    cv.flame(24, 23, 10, "orange", "yellow")
    # Rising ember sparks
    cv.set_px(18, 6, cv.c("orange", 5))
    cv.set_px(29, 5, cv.c("yellow", 5))

    # Twin Y-forked wooden spit stakes at left (x=7) & right (x=40)
    for sx in (7, 40):
        cv.vline(sx, 11, 27, cv.c("darkwood", 0))
        cv.vline(sx + 1, 11, 27, cv.c("wood", 4))
        cv.line(sx, 12, sx - 2, 8, cv.c("wood", 4))
        cv.line(sx + 1, 12, sx + 3, 8, cv.c("cedar", 5))

    # Horizontal iron spit rod spanning across fire (x=5..43, y=10)
    cv.hline(5, 43, 10, cv.c("steel", 4))
    cv.hline(5, 43, 11, cv.c("kuro", 1))

    # Crispy Glazed Spiced Roast Boar Haunch on Spit (x=15..32, y=6..14)
    # Protruding ivory shank bone ends
    cv.fill_rect(13, 9, 3, 2, cv.c("cream", 6))
    cv.fill_rect(32, 9, 3, 2, cv.c("cream", 5))
    cv.fill_ellipse(23.5, 10, 8.0, 4.2, cv.c("brick", 0))
    cv.fill_ellipse(23.5, 10, 7.0, 3.3, cv.c("brick", 4))
    cv.fill_ellipse(22.5, 9, 5.2, 2.2, cv.c("cha", 6))
    # Crispy score marks & golden-amber glaze highlight
    for mx in (19, 22, 25, 28):
        cv.line(mx, 8, mx + 1, 12, cv.c("brick", 2))
    cv.hline(20, 25, 8, cv.c("orange", 5))

    # Foreground left: Two halved coconuts showing white inner flesh (x=3..10, y=24..29)
    for cx, cy in ((5, 26), (9, 28)):
        cv.fill_ellipse(cx, cy, 2.5, 2.0, cv.c("soil", 0))
        cv.fill_ellipse(cx, cy + 0.3, 1.8, 1.3, cv.c("soil", 2))
        cv.fill_ellipse(cx, cy - 0.4, 1.7, 1.0, cv.c("white", 6))
        cv.set_px(cx, cy - 0.4, cv.c("glass", 5))

    # Foreground right: Corked two-tone stoneware rum jug (x=40..46, y=20..29)
    cv.cylinder34(43, 23, 3, 2, 5, "cha", rim_ramp="cream", seed=201)
    cv.fill_rect(42, 20, 3, 2, cv.c("cream", 4))
    cv.set_px(43, 19, cv.c("orange", 3))  # cork
    return cv


# ---------------------------------------------------------------------------
# Metadata & Execution Entry
# ---------------------------------------------------------------------------
SPECS: list[tuple[dict, object]] = [
    (
        {
            "id": "pi-ogv2-gilded-mermaid-figurehead",
            "name": "산호초 암초 황금 인어 범선 선수상",
            "desc": "산호 석회암 암초 받침 위에 청록 비늘 꼬리와 물보라를 두른 황금 인어 선수상",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["해적", "선수상", "인어", "산호초", "조각상"],
        },
        draw_01_mermaid_figurehead,
    ),
    (
        {
            "id": "pi-ogv2-shattered-galleon-prow-wreck",
            "name": "부러진 돛대 해변 좌초 갤리온 뱃머리",
            "desc": "모래톱에 반쯤 파묻힌 채 찢어진 진홍 돛천과 해초가 엉킨 난파 갤리온 뱃머리",
            "w": 4,
            "h": 3,
            "foot_h": 2,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["해적", "난파선", "갤리온", "뱃머리", "해변"],
        },
        draw_02_galleon_prow_wreck,
    ),
    (
        {
            "id": "pi-ogv2-captain-brass-helm-binnacle",
            "name": "황동 나침반과 큰 조타륜 갑판 조타대",
            "desc": "여덟 살 티크 조타륜과 반짝이는 황동 나침반 덮개 기둥을 갖춘 함선 조타대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["해적", "조타륜", "나침반", "갑판", "항해기구"],
        },
        draw_03_helm_binnacle,
    ),
    (
        {
            "id": "pi-ogv2-heavy-naval-cannon-carriage",
            "name": "붉은 포차 바퀴와 포탄 해적 함포",
            "desc": "진홍색 계단형 목재 포차에 얹힌 주철 함포와 완충 밧줄, 포탄 더미",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["해적", "함포", "대포", "포탄", "갑판"],
        },
        draw_04_naval_cannon,
    ),
    (
        {
            "id": "pi-ogv2-overflowing-doubloon-chest-pile",
            "name": "금화와 루비 왕관 쏟아진 해적 보물산",
            "desc": "쏟아진 황금 금화 더미 위로 열린 철제 보물상자와 루비 목걸이, 황금 왕관",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["해적", "보물상자", "금화", "왕관", "전리품"],
        },
        draw_05_doubloon_chest_pile,
    ),
    (
        {
            "id": "pi-ogv2-rum-barrel-pyramid-tap",
            "name": "해골 문양 럼주 오크통 피라미드",
            "desc": "받침목 위에 다섯 단으로 쌓은 해골 문양 럼주 오크통과 황동 꼭지, 주석 잔",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["해적", "럼주", "오크통", "선술집", "부두"],
        },
        draw_06_rum_barrel_pyramid,
    ),
    (
        {
            "id": "pi-ogv2-shark-jaw-trophy-arch",
            "name": "거대 백상아리 턱뼈 해적소굴 아치문",
            "desc": "유목 기둥에 쇠사슬과 호박등으로 결박해 밑으로 지나가는 백상아리 턱뼈 아치문",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "arch",
            "gate_kind": "structure",
            "tags": ["해적", "상어턱뼈", "아치문", "소굴", "입구"],
        },
        draw_07_shark_jaw_arch,
    ),
    (
        {
            "id": "pi-ogv2-barnacle-giant-anchor-chain",
            "name": "따개비와 해초 엉킨 거대 무쇠 닻",
            "desc": "굵은 쇠사슬과 청록 해초, 하얀 따개비가 잔뜩 엉겨 붙은 대형 무쇠 닻",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["해적", "무쇠닻", "쇠사슬", "따개비", "부두"],
        },
        draw_08_giant_anchor_chain,
    ),
    (
        {
            "id": "pi-ogv2-smuggler-rowboat-supply-load",
            "name": "노 한 쌍과 밀수품 실은 상륙 조각배",
            "desc": "방수포 화물상자와 럼주 작은 통과 노 한 쌍, 뱃머리 등불을 실은 상륙 조각배",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["해적", "조각배", "밀수품", "나룻배", "상륙정"],
        },
        draw_09_smuggler_rowboat,
    ),
    (
        {
            "id": "pi-ogv2-harbor-crane-cargo-net",
            "name": "그물망 화물 들어올리는 부두 기중기",
            "desc": "쇠도르래와 밧줄 그물망으로 나무 화물상자를 매달아 올리는 목재 부두 기중기",
            "w": 3,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["해적", "기중기", "부두", "화물망", "항구"],
        },
        draw_10_harbor_crane,
    ),
    (
        {
            "id": "pi-ogv2-pirate-jolly-roger-mast",
            "name": "해골 교차검 검은 깃발 까마귀 망루돛대",
            "desc": "밧줄 사다리와 원통 망루 위로 해골 교차검 검은 해적기가 휘날리는 감시 돛대",
            "w": 2,
            "h": 4,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["해적", "돛대", "망루", "해적기", "감시탑"],
        },
        draw_11_jolly_roger_mast,
    ),
    (
        {
            "id": "pi-ogv2-cutlass-flintlock-armory-rack",
            "name": "커틀러스 곡도와 화승총 선실 무기고대",
            "desc": "황동 코등이 커틀러스 곡도와 화승총, 도선 도끼와 화약뿔을 거치한 선실 무기고대",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["해적", "무기고", "커틀러스", "화승총", "선실"],
        },
        draw_12_armory_rack,
    ),
    (
        {
            "id": "pi-ogv2-tropical-macaw-perch-cage",
            "name": "붉은 금강앵무 앉은 황동 고리 횃대",
            "desc": "깎은 목재 기둥과 황동 고리 횃대 위에 진홍빛 날개 금강앵무가 앉은 선실 소품",
            "w": 1,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["해적", "앵무새", "횃대", "금강앵무", "선실"],
        },
        draw_13_macaw_perch,
    ),
    (
        {
            "id": "pi-ogv2-kraken-tentacle-totem-stone",
            "name": "문어 촉수 조각과 야광산호 심해 석상",
            "desc": "휘감긴 거대 문어 촉수와 청록 야광 보석 눈, 산호 왕관이 돋보이는 심해 석상",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["해적", "석상", "촉수", "야광산호", "심해"],
        },
        draw_14_kraken_totem,
    ),
    (
        {
            "id": "pi-ogv2-shipwright-tar-caulking-pot",
            "name": "역청 가마솥과 밧줄 선박 수리 작업대",
            "desc": "잉걸불 위 끓는 검은 역청 솥과 삼베 밧줄 타래, 나무망치와 대패를 둔 수리대",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["해적", "조선소", "역청솥", "작업대", "선박수리"],
        },
        draw_15_tar_caulking_pot,
    ),
    (
        {
            "id": "pi-ogv2-lobster-trap-buoy-stack",
            "name": "대나무 가재 통발과 유리부표 어망더미",
            "desc": "나무 살 가재 통발 두 단 옆에 청록과 주홍 유리 부표와 어망을 걸친 어구 더미",
            "w": 2,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "container",
            "tags": ["해적", "통발", "유리부표", "어망", "부두"],
        },
        draw_16_lobster_trap_stack,
    ),
    (
        {
            "id": "pi-ogv2-captain-globe-sextant-table",
            "name": "황동 육분의와 지구본 해적 작전탁",
            "desc": "황동 지구본과 육분의, 망원경과 해골 촛대, 방위별 해도를 펼친 선실 작전탁",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["해적", "작전탁", "지구본", "육분의", "선실"],
        },
        draw_17_captain_table,
    ),
    (
        {
            "id": "pi-ogv2-lighthouse-fresnel-beacon-brazier",
            "name": "회전 반사경 해안 암초 등대 화로탑",
            "desc": "붉은 띠 산호석 탑 위에 황동 회전 반사경 유리창과 주황 봉화를 밝힌 등대 화로탑",
            "w": 2,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "structure",
            "tags": ["해적", "등대", "봉화대", "암초", "항로표지"],
        },
        draw_18_lighthouse_beacon,
    ),
    (
        {
            "id": "pi-ogv2-driftwood-skull-lantern-post",
            "name": "유목 기둥 해골 호박등 항로 표식주",
            "desc": "밧줄 감은 구부러진 유목 기둥 꼭대기에 뿔 달린 해골과 호박등을 매단 표식주",
            "w": 1,
            "h": 3,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "tall_furniture",
            "tags": ["해적", "유목기둥", "호박등", "해골장식", "표식주"],
        },
        draw_19_skull_lantern_post,
    ),
    (
        {
            "id": "pi-ogv2-beach-roast-boar-bonfire",
            "name": "유목 모닥불과 꼬치구이 해변 연회불",
            "desc": "유목 모닥불 위 갈래 나무 걸이에 노릇한 고기 꼬치를 굽고 야자 열매를 둔 연회불",
            "w": 3,
            "h": 2,
            "foot_h": 1,
            "mode": "prop",
            "gate_kind": "low_furniture",
            "tags": ["해적", "모닥불", "꼬치구이", "해변연회", "야자열매"],
        },
        draw_20_beach_roast_bonfire,
    ),
]


def main() -> None:
    ramps, allowed_rgb, pal_path = load_ramps("pirate-isles.json")
    items = [meta for meta, _ in SPECS]

    # Strict extra check on metadata keys, Korean tags, and unique desc
    expected_keys = {"id", "name", "desc", "w", "h", "foot_h", "mode", "gate_kind", "tags"}
    descs: set[str] = set()
    ascii_any = re.compile(r"[A-Za-z]")
    for it in items:
        if set(it.keys()) != expected_keys:
            raise RuntimeError(f"Exact key mismatch on {it.get('id')}: {set(it.keys())}")
        if it["desc"] in descs:
            raise RuntimeError(f"Duplicate desc: {it['desc']}")
        descs.add(it["desc"])
        for tg in it["tags"]:
            if ascii_any.search(tg):
                raise RuntimeError(f"ASCII letter in Korean tag '{tg}' ({it['id']})")

    validate_worker_meta(items, 20, "pirate_isles")

    results: list[dict] = []
    for meta, draw_fn in SPECS:
        cv = draw_fn(ramps)
        if (cv.w, cv.h) != (meta["w"] * 16, meta["h"] * 16):
            raise RuntimeError(f"Size mismatch for {meta['id']}: {(cv.w, cv.h)}")
        rep = save_and_verify(cv, PIECES_DIR, meta["id"], allowed_rgb, min_colors=8)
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
