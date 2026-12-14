"""Standalones 1..8 (`bd-life-*`, 4-frame native pixel-art animations)."""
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


def draw_bakery_brick_oven(frame: int = 0) -> Image.Image:
    """2x3 (32x48) Outdoor brick baker's oven with smoking chimney & glowing hearth (4fps)."""
    cv = new_canvas(2, 3)
    # Stone lower foundation (y=26..44) with arched firewood storage niche
    ashlar_box(cv, 3, 26, 26, 6, 12, mat="stone", course=4, blen=7, seed=201)
    cv.R(11, 35, 10, 8, "ink", 1)
    # Split oak firewood logs stacked inside lower niche
    for lx, ly in ((12, 39), (16, 39), (14, 37)):
        cv.R(lx, ly, 4, 3, "oak", 5)
        cv.P(lx + 1, ly + 1, "pine", 6)

    # Domed terracotta-brick oven chamber (y=13..28)
    ashlar_box(cv, 4, 14, 24, 6, 9, mat="brick", course=3, blen=6, seed=202)
    cv.R(7, 11, 18, 4, "brick", 5)
    cv.HL(9, 10, 14, "brick", 6)

    # Brick chimney flue on back-left (x=7..14, y=7..14) + rising smoke puffs in top cell
    ashlar_box(cv, 7, 8, 7, 3, 5, mat="brick", course=3, blen=4, seed=203)
    cv.R(8, 8, 5, 2, "ink", 1)
    draw_smoke_puff(cv, 10, 8, frame, mat="linen")
    # Secondary right roof vent cap so top-right cell (1,0) is also solidly part of the oven structure
    ashlar_box(cv, 19, 11, 6, 2, 3, mat="stone", seed=204)

    # Arched glowing oven mouth on front face (x=11..21, y=20..27)
    cv.R(10, 19, 12, 8, "stone", 4)
    cv.R(12, 21, 8, 6, "ink", 1)
    draw_flame(cv, 16, 26, 6, 4, frame, sparks=False)

    # Wooden baker's peel resting at front-right with golden baked loaves
    cv.VL(26, 24, 19, "pine", 5)
    cv.R(24, 39, 5, 4, "pine", 5)
    cv.R(6, 27, 4, 2, "straw", 5)  # cooling golden loaf on stone ledge
    cv.HL(7, 27, 2, "straw", 6)

    cv.foot_shadow(3, 44, 26, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_mill_waterwheel(frame: int = 0) -> Image.Image:
    """3x3 (48x48) Turning wooden mill waterwheel in stone flume with splash foam (4fps)."""
    cv = new_canvas(3, 3)
    # Stone mill-race wall & upper aqueduct trough across top-left -> center
    ashlar_box(cv, 2, 6, 18, 5, 32, mat="stone", course=4, blen=7, seed=211)
    # Tailrace stone basin across bottom width (x=4..44, y=32..44)
    ashlar_box(cv, 4, 32, 40, 5, 7, mat="stone", course=4, blen=8, seed=212)
    draw_water_ellipse(cv, 25, 35, 17, 3, frame, rim_rings=True)

    # Upper wooden sluice chute pouring water onto wheel top (occupies (0,0), (1,0), (2,0))
    plank_box(cv, 3, 4, 34, 4, 3, mat="oak", top_t=5, front_t=3, seed=213)
    for wx in range(5, 35):
        t = 5 if ((wx - frame * 2) % 4 == 0) else 4
        cv.HL(wx, 5, 1, "water", t)

    # Turning 3/4 foreshortened oak waterwheel (center cx=28, cy=22, rx=13, ry=13)
    cx, cy, r_out, r_in = 28, 22, 13, 9
    for dy in range(-r_out, r_out + 1):
        for dx in range(-r_out, r_out + 1):
            dist = math.hypot(dx, dy)
            if r_in <= dist <= r_out:
                lit = 5 if (dx < 0 and dy < 0) else (4 if dx <= 2 else 2)
                # 3/4 rim thickness offset (+2px right-back wheel rim)
                cv.P(cx + dx + 2, cy + dy, "oak", max(1, lit - 2))
                cv.P(cx + dx, cy + dy, "oak", lit)

    # 8 rotating spokes & paddle buckets advancing 11.25 deg per frame (8-fold symmetry -> seamless 4-frame loop!)
    base_deg = frame * (45.0 / 4.0)
    for k in range(8):
        ang = math.radians(base_deg + k * 45.0)
        x1 = int(round(cx + math.cos(ang) * (r_out + 1)))
        y1 = int(round(cy + math.sin(ang) * (r_out + 1)))
        cv.line(cx, cy, x1, y1, "pine", 5 if math.sin(ang) < 0 else 3)
        # Wooden paddle cross-board at rim
        cv.R(x1 - 1, y1 - 1, 3, 2, "oak", 5 if math.cos(ang) < 0.3 else 2)

    # Heavy iron axle hub & front timber A-frame bearing post
    cv.R(cx - 2, cy - 2, 5, 5, "iron", 5)
    cv.P(cx, cy, "copper", 6)
    cv.post(27, 22, 38, "oak", w=3, t=4)

    # Cascading waterfall stream off right side of sluice & churning foam splash at bottom
    for wy in range(8, 35):
        band = (wy - frame * 2) % 4
        wt = 6 if band == 0 else (5 if band == 1 else 4)
        wx = 36 + (1 if wy > 16 else 0) + (1 if wy > 25 else 0)
        cv.HL(wx, wy, 3, "water", wt)
    for fx, fy in ((24, 34), (30, 35), (36, 34), (39, 35)):
        if (fx + frame) % 2 == 0:
            cv.R(fx, fy, 2, 2, "water", 6)

    cv.foot_shadow(2, 44, 43, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_harbor_skiff_bob(frame: int = 0) -> Image.Image:
    """3x2 (48x32) Moored wooden rowing skiff gently rocking in harbor water wake (3fps)."""
    cv = new_canvas(3, 2)
    # Harbor water ripple bed spanning all 6 cells cleanly
    draw_water_ellipse(cv, 24, 19, 21, 10, frame, rim_rings=True)
    # Timber mooring bollard at top-left corner (cell 0,0) with rope tied to bow
    plank_box(cv, 3, 3, 6, 4, 8, mat="oak", top_t=5, front_t=3, seed=221)
    cv.HL(3, 6, 6, "iron", 4)

    bob_y = (0, 1, 0, -1)[frame % 4]
    trim_x = (0, 0, 1, 0)[frame % 4]
    cy = 15 + bob_y

    # Clinker-planked double-ended 3/4 rowing skiff hull (x=8..43)
    for dx in range(-17, 18):
        nx = abs(dx) / 17.0
        half_h = max(1, int(round(6.2 * (1.0 - nx ** 1.75))))
        px = 26 + dx + trim_x
        # Hull exterior planking below gunwale
        for sy in range(half_h, half_h + 4):
            plank_t = 4 if sy == half_h + 1 else (3 if dx < 5 else 2)
            cv.P(px, cy + sy, "oak", plank_t)
        # Interior hull ribs & floorboards
        for iy in range(-half_h + 1, half_h):
            it = 3 if (dx % 4 == 0) else (4 if iy < 0 else 2)
            cv.P(px, cy + iy, "pine", it)
        # Bright oak gunwale top rim
        cv.P(px, cy - half_h, "pine", 6 if dx < 6 else 5)
        cv.P(px, cy + half_h, "pine", 5)

    # Two transverse rowing thwarts (benches) & stowed wooden oars
    for tx in (19 + trim_x, 31 + trim_x):
        cv.R(tx, cy - 4, 3, 9, "oak", 5)
    cv.line(15 + trim_x, cy - 1, 37 + trim_x, cy - 2, "pine", 6)
    cv.line(15 + trim_x, cy + 2, 37 + trim_x, cy + 1, "pine", 5)

    # Mooring line from bollard to skiff bow + warm bow lantern in cell (2,0)
    cv.line(7, 9, 10 + trim_x, cy, "straw", 5)
    cv.R(40 + trim_x, cy - 5, 3, 4, "fire", 5 + (frame % 2))
    cv.HL(40 + trim_x, cy - 6, 3, "copper", 5)

    selective_outline(cv)
    return cv.to_image()


def draw_plaza_lion_fountain(frame: int = 0) -> Image.Image:
    """3x3 (48x48) Tiered limestone lion-head plaza fountain splashing (4fps)."""
    cv = new_canvas(3, 3)
    # Wide octagonal/stepped 3/4 limestone outer basin (x=3..45, y=20..43)
    ashlar_box(cv, 3, 22, 42, 12, 10, mat="stone", course=4, blen=8, seed=231)
    # Sunken shimmering teal water pool inside outer basin
    draw_water_ellipse(cv, 24, 28, 17, 5, frame, rim_rings=True)

    # Central carved pedestal & upper bowl occupying top-center & flanking mist/urn finials
    ashlar_box(cv, 17, 14, 14, 5, 13, mat="warmstone", course=4, blen=6, seed=232)
    # Flanking carved stone corner finials on back basin rim so cells (0,0) and (2,0) are occupied
    ashlar_box(cv, 6, 12, 6, 3, 8, mat="stone", seed=233)
    ashlar_box(cv, 36, 12, 6, 3, 8, mat="stone", seed=234)

    # Upper tier stone crown & carved golden-limestone lion head relief
    ashlar_box(cv, 18, 5, 12, 4, 9, mat="stone", seed=235)
    cv.R(21, 9, 6, 5, "warmstone", 5)
    cv.P(22, 10, "ink", 2)
    cv.P(25, 10, "ink", 2)
    cv.R(23, 12, 2, 2, "copper", 5)  # bronze lion spout mouth

    # Top fountain jet + twin arcing water streams splashing into lower basin
    jet_h = 3 + (frame % 2)
    cv.R(23, 5 - jet_h, 2, jet_h, "water", 6)
    cv.P(22, 6 - jet_h, "water", 5)
    cv.P(25, 6 - jet_h, "water", 5)

    # Front lion-mouth cascade + left/right side jets
    for wy in range(14, 29):
        wt = 6 if ((wy - frame * 2) % 3 == 0) else 4
        cv.R(23, wy, 2, 1, "water", wt)
    for side in (-1, 1):
        for step in range(8):
            jx = 24 + side * (5 + step)
            jy = 13 + int((step * step) * 0.25)
            wt = 6 if ((step - frame) % 3 == 0) else 5
            cv.P(jx, jy, "water", wt)
        # Splash foam crown where side jet hits pool
        if frame % 2 == (0 if side < 0 else 1):
            cv.R(24 + side * 12 - 1, 27, 3, 2, "water", 6)

    cv.foot_shadow(3, 44, 42, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_town_wash_trough(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Stone spring wash-trough with bronze spout & rippling water (3fps)."""
    cv = new_canvas(2, 2)
    # Low back spring-head masonry wall across back (x=3..22, y=3..16)
    ashlar_box(cv, 3, 3, 18, 4, 11, mat="stone", seed=241)
    cv.R(10, 8, 4, 3, "copper", 5)  # bronze water spout

    # Wide 3/4 hollowed limestone wash-trough basin (x=2..30, y=13..28)
    ashlar_box(cv, 2, 13, 28, 7, 8, mat="warmstone", course=4, blen=7, seed=242)
    cv.R(5, 15, 22, 4, "water", 3)
    draw_water_ellipse(cv, 16, 17, 10, 2, frame, rim_rings=True)

    # Pouring stream from bronze spout into trough + splash glint
    for wy in range(10, 17):
        cv.R(11, wy, 2, 1, "water", 6 if (wy - frame) % 2 == 0 else 4)
    cv.HL(10, 16, 4, "water", 6 if frame % 2 == 0 else 5)

    # Slanted wooden washboard & folded white linen cloth on right stone rim (occupies cell 1,0 too)
    plank_box(cv, 22, 9, 7, 4, 6, mat="pine", top_t=5, front_t=4, pitch=2, seed=243)
    cv.R(23, 19, 5, 4, "linen", 6)
    cv.HL(23, 22, 5, "royal", 4)

    cv.foot_shadow(2, 28, 28, h=2)
    selective_outline(cv)
    return cv.to_image()


def _draw_hanging_signpost_frame(cv, *, wood_mat: str = "oak", stone_mat: str = "stone", seed: int = 250) -> None:
    ashlar_box(cv, 2, 23, 7, 3, 4, mat=stone_mat, seed=seed)
    cv.post(4, 2, 24, wood_mat, w=3, t=4)
    cv.HL(3, 2, 5, "copper", 5)
    # Wrought-iron horizontal scroll bracket arm extending right (x=7..14, y=4..7)
    cv.HL(7, 5, 8, "iron", 5)
    cv.HL(7, 6, 7, "iron", 3)
    cv.P(7, 7, "iron", 4)
    cv.P(8, 8, "iron", 3)


def draw_sign_tavern_ale(frame: int = 0) -> Image.Image:
    """1x2 (16x32) Swaying wrought-iron tavern frothy ale-mug signpost (3fps)."""
    cv = new_canvas(1, 2)
    _draw_hanging_signpost_frame(cv, wood_mat="oak", stone_mat="stone", seed=251)
    sway = (-1, 0, 1, 0)[frame % 4]
    sx = 8 + max(0, sway)
    # Twin iron hanging chains
    cv.VL(9, 6, 3, "iron", 4)
    cv.VL(13, 6, 3, "iron", 4)
    # Framed oak tavern plaque with golden frothy ale mug icon
    cv.R(sx, 9, 6, 8, "oak", 3)
    cv.R(sx + 1, 11, 3, 5, "copper", 5)
    cv.P(sx + 4, 12, "copper", 4)  # mug handle
    cv.P(sx + 4, 14, "copper", 4)
    cv.HL(sx + 1, 10, 4, "linen", 6)  # white beer foam head
    if frame == 2:
        cv.P(sx + 2, 12, "fire", 6)  # brass glint
    cv.foot_shadow(2, 29, 9, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_sign_potion_alch(frame: int = 0) -> Image.Image:
    """1x2 (16x32) Swaying glowing potion-flask hanging signpost (3fps)."""
    cv = new_canvas(1, 2)
    _draw_hanging_signpost_frame(cv, wood_mat="oak", stone_mat="warmstone", seed=252)
    sway = (0, 1, 0, -1)[frame % 4]
    sx = 8 + max(0, sway)
    cv.VL(10, 6, 3, "iron", 4)
    cv.VL(13, 6, 3, "iron", 4)
    # Round-bottom glass alchemist flask signboard glowing cyan & gold
    glow_t = (4, 5, 6, 5)[frame % 4]
    cv.R(sx + 2, 9, 2, 2, "straw", 5)  # cork & glass neck
    cv.R(sx, 11, 6, 6, "plum", 3)
    cv.R(sx + 1, 12, 4, 4, "water", glow_t)
    cv.P(sx + 2, 13, "water", 6)
    cv.foot_shadow(2, 29, 9, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_sign_smithy_anvil(frame: int = 0) -> Image.Image:
    """1x2 (16x32) Swaying crossed-sword & anvil hanging smithy signpost (3fps)."""
    cv = new_canvas(1, 2)
    _draw_hanging_signpost_frame(cv, wood_mat="pine", stone_mat="stone", seed=253)
    sway = (-1, 0, 1, 0)[frame % 4]
    sx = 8 + max(0, sway)
    cv.VL(9, 6, 3, "iron", 4)
    cv.VL(13, 6, 3, "iron", 4)
    # Crimson shield plaque with silver crossed blade & dark-iron horn anvil
    cv.R(sx, 9, 6, 8, "crimson", 3)
    cv.line(sx + 1, 10, sx + 4, 13, "stone", 6 if frame == 1 else 5)
    cv.line(sx + 4, 10, sx + 1, 13, "stone", 5)
    cv.HL(sx + 1, 14, 5, "iron", 5)  # anvil horn top
    cv.R(sx + 2, 15, 3, 2, "iron", 3)
    cv.foot_shadow(2, 29, 9, h=2)
    selective_outline(cv)
    return cv.to_image()
