"""Trios 1..6 (`bd-life-*`, each with distinct v1, v2, v3 sibling forms & 4-frame animations)."""
from __future__ import annotations

from PIL import Image

from .common import (
    ashlar_box,
    draw_flame,
    draw_water_ellipse,
    new_canvas,
    plank_box,
    selective_outline,
)


def draw_forge_hearth_coal(variant: int = 1, frame: int = 0) -> Image.Image:
    """2x2 (32x32) Smithy stone forge hearth with bellows & glowing coals (5fps)."""
    cv = new_canvas(2, 2)
    if variant == 1:
        # Left oak-and-leather bellows + right heavy ashlar hearth block
        ashlar_box(cv, 10, 4, 20, 9, 16, mat="stone", course=4, blen=6, seed=11)
        # Recessed coal pit on top face
        cv.R(13, 6, 14, 5, "ink", 1)
        cv.HL(13, 5, 14, "stone", 2)
        draw_flame(cv, 20, 10, 10, 5, frame, sparks=True)
        # Front arched ash vent glow
        cv.R(17, 19, 6, 6, "ink", 1)
        cv.R(18, 22, 4, 3, "fire", 3 + (frame % 2))
        # Left bellows (pumps slightly on frame 1/2)
        b_top = 11 + (1 if frame in (1, 2) else 0)
        cv.R(2, b_top + 2, 7, 6, "crimson", 3)
        plank_box(cv, 2, b_top, 7, 4, 3, mat="oak", top_t=5, front_t=3, seed=4)
        cv.R(9, 14, 3, 2, "iron", 4)  # tuyere nozzle into hearth
        # Iron tongs resting on front stone rim
        cv.line(13, 13, 18, 16, "iron", 5)
        cv.line(14, 13, 17, 16, "iron", 3)
        cv.foot_shadow(2, 27, 28, h=2)
    elif variant == 2:
        # Wide brick-trimmed stone hearth left + right double bellows & anvil hammer
        ashlar_box(cv, 2, 4, 20, 9, 16, mat="stone", course=4, blen=7, seed=22)
        cv.R(4, 5, 16, 7, "brick", 3)
        cv.R(6, 6, 12, 5, "ink", 1)
        draw_flame(cv, 12, 10, 10, 5, frame, sparks=True)
        # Arched brick firebox opening in front
        cv.R(8, 18, 8, 7, "brick", 4)
        cv.R(9, 19, 6, 6, "ink", 1)
        cv.R(10, 22, 4, 3, "fire", 4 if frame % 2 == 0 else 3)
        # Right bellows + hammer
        b_top = 10 + (1 if frame in (2, 3) else 0)
        cv.R(23, b_top + 3, 7, 6, "plum", 3)
        plank_box(cv, 23, b_top, 7, 4, 3, mat="pine", top_t=5, front_t=3, seed=19)
        cv.R(20, 14, 3, 2, "iron", 4)
        cv.R(16, 12, 3, 2, "iron", 5)  # hammer head on stone lip
        cv.VL(17, 14, 4, "oak", 5)
        cv.foot_shadow(2, 27, 28, h=2)
    else:
        # Variant 3: Twin-hooded central smith hearth + copper tuyere + glowing coal bucket
        ashlar_box(cv, 4, 6, 22, 8, 15, mat="warmstone", course=4, blen=6, seed=33)
        # Back stone chimney hood curb at top
        ashlar_box(cv, 7, 2, 16, 4, 3, mat="stone", seed=35)
        cv.R(8, 8, 14, 5, "ink", 1)
        draw_flame(cv, 15, 12, 11, 5, frame, sparks=True)
        # Copper tuyere pipe on left + iron coal bucket on right
        cv.R(1, 14, 4, 4, "copper", 4)
        cv.HL(1, 14, 4, "copper", 6)
        cv.cyl3(27, 19, 3, 2, 6, "iron", top_t=4, seed=9)
        cv.P(27, 19, "fire", 4 + (frame % 2))
        cv.P(26, 19, "fire", 3)
        cv.foot_shadow(3, 27, 27, h=2)

    selective_outline(cv)
    return cv.to_image()


def draw_laundry_breeze_line(variant: int = 1, frame: int = 0) -> Image.Image:
    """3x2 (48x32) Village clothesline with fluttering garments & basket/tub (3fps)."""
    cv = new_canvas(3, 2)
    # Two tall timber posts spanning left & right tiles so all 6 cells are occupied cleanly
    lx, rx = (4, 41) if variant != 2 else (5, 40)
    ashlar_box(cv, lx - 2, 21, 6, 3, 5, mat="stone", seed=10 + variant)
    ashlar_box(cv, rx - 2, 21, 6, 3, 5, mat="stone", seed=20 + variant)
    cv.post(lx, 4, 22, "oak", w=3, t=4)
    cv.post(rx, 4, 22, "oak", w=3, t=4)
    # Cross pegs
    cv.HL(lx - 1, 6, 5, "oak", 5)
    cv.HL(rx - 1, 6, 5, "oak", 5)

    # Sagging hemp clothesline rope across all 3 columns
    for x in range(lx + 2, rx + 1):
        norm = (x - (lx + rx) / 2.0) / ((rx - lx) / 2.0)
        ry = 6 + int(round((1.0 - norm * norm) * 2.2))
        cv.P(x, ry, "straw", 4)

    def hang_cloth(x0: int, w: int, h: int, mat: str, phase: int, striped: bool = False) -> None:
        norm = ((x0 + w / 2.0) - (lx + rx) / 2.0) / ((rx - lx) / 2.0)
        y0 = 7 + int(round((1.0 - norm * norm) * 2.0))
        # Wooden clothespins
        cv.P(x0 + 1, y0 - 1, "pine", 5)
        cv.P(x0 + w - 2, y0 - 1, "pine", 5)
        kick = (-1, 0, 1, 0)[(frame + phase) % 4]
        for dy in range(h):
            shift = kick if dy >= h - 3 else (1 if (kick > 0 and dy >= h // 2) else 0)
            for dx in range(w):
                m = "royal" if (striped and (dy // 2) % 2 == 1) else mat
                fold = ((dx + frame + phase) % 4 == 0)
                tone = 6 if (dy < 2 or fold) else (5 if dx < w - 2 else 3)
                if dy == h - 1:
                    tone = 3
                cv.P(x0 + dx + shift, y0 + dy, m, tone)

    if variant == 1:
        hang_cloth(9, 10, 13, "linen", 0)
        hang_cloth(21, 8, 11, "royal", 1)
        hang_cloth(31, 8, 12, "crimson", 2)
        # Wicker laundry basket at left-center ground
        plank_box(cv, 10, 22, 10, 3, 5, mat="straw", top_t=5, front_t=3, pitch=2, seed=7)
        cv.R(11, 21, 8, 2, "linen", 6)
    elif variant == 2:
        hang_cloth(9, 9, 12, "linen", 1, striped=True)
        hang_cloth(20, 9, 13, "plum", 2)
        hang_cloth(31, 7, 10, "linen", 0)
        # Wooden wash-tub with soapy water on right-center ground
        cv.cyl3(33, 23, 5, 2, 5, "oak", top_t=4, seed=15)
        draw_water_ellipse(cv, 33, 23, 4, 1, frame, rim_rings=False)
    else:
        hang_cloth(9, 11, 13, "crimson", 2)
        hang_cloth(22, 7, 10, "foliage", 0)
        hang_cloth(31, 8, 12, "linen", 1)
        # Center small oak wash-stool & soap bucket
        plank_box(cv, 20, 23, 8, 3, 4, mat="pine", top_t=5, front_t=3, seed=29)
        cv.cyl3(14, 24, 3, 1, 4, "iron", top_t=4, seed=3)

    cv.foot_shadow(lx - 2, 29, rx - lx + 7, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_brazier_iron_fire(variant: int = 1, frame: int = 0) -> Image.Image:
    """1x2 (16x32) Wrought-iron plaza/gate fire brazier (5fps)."""
    cv = new_canvas(1, 2)
    if variant == 1:
        ashlar_box(cv, 3, 22, 10, 3, 5, mat="stone", seed=5)
        # Tripod iron legs
        cv.VL(4, 16, 7, "iron", 4)
        cv.VL(7, 17, 6, "iron", 5)
        cv.VL(11, 16, 7, "iron", 2)
        # Wrought-iron rib basket
        cv.cyl3(8, 12, 5, 2, 5, "iron", top_t=4, seed=11)
        for rx_off in (-3, 0, 3):
            cv.VL(8 + rx_off, 12, 5, "iron", 5 if rx_off <= 0 else 2)
        draw_flame(cv, 8, 12, 8, 8, frame, sparks=True)
    elif variant == 2:
        # Fluted goblet brazier with brass ring on limestone plinth
        ashlar_box(cv, 2, 21, 12, 4, 5, mat="warmstone", seed=16)
        cv.post(6, 15, 22, "iron", w=4, t=4)
        cv.HL(5, 18, 6, "copper", 5)
        cv.cyl3(8, 11, 5, 2, 5, "iron", top_t=5, seed=21)
        cv.HL(4, 13, 8, "copper", 5)
        draw_flame(cv, 8, 11, 8, 7, frame, sparks=True)
    else:
        # Spiked heavy gate brazier with firewood logs stacked under base
        plank_box(cv, 2, 23, 12, 3, 4, mat="oak", top_t=5, front_t=3, seed=31)
        cv.VL(4, 15, 9, "iron", 4)
        cv.VL(11, 15, 9, "iron", 2)
        cv.HL(4, 19, 8, "iron", 4)
        cv.cyl3(8, 11, 5, 2, 5, "iron", top_t=4, seed=37)
        cv.P(3, 10, "iron", 5)
        cv.P(13, 10, "iron", 3)
        draw_flame(cv, 8, 11, 8, 8, frame, sparks=True)

    cv.foot_shadow(2, 29, 12, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_harbor_beacon_post(variant: int = 1, frame: int = 0) -> Image.Image:
    """1x3 (16x48) Harbor stone & timber lantern beacon post (3fps)."""
    cv = new_canvas(1, 3)
    glow_t = (5, 6, 5, 4)[frame % 4]
    sway = (-1, 0, 1, 0)[frame % 4] if variant != 2 else 0

    if variant == 1:
        # Stepped harbor stone bollard base + tall stone/oak post + right scroll lantern
        ashlar_box(cv, 2, 35, 10, 4, 7, mat="stone", seed=12)
        cv.post(5, 7, 36, "stone", w=4, t=4)
        cv.HL(4, 7, 6, "stone", 6)
        # Coiled rope at base
        cv.R(9, 41, 5, 4, "straw", 4)
        cv.HL(10, 41, 3, "straw", 5)
        # Iron scroll arm projecting right in top cell
        cv.HL(8, 9, 6, "iron", 4)
        cv.P(10, 10, "iron", 3)
        lx = 11 + (1 if sway > 0 else 0)
        cv.R(lx - 2, 11, 5, 2, "copper", 4)
        cv.R(lx - 2, 13, 5, 5, "fire", glow_t)
        cv.P(lx, 15, "fire", 6)
        cv.HL(lx - 2, 18, 5, "copper", 3)
    elif variant == 2:
        # Top-mounted octagonal brass harbor beacon on banded pier timber post
        ashlar_box(cv, 3, 36, 10, 3, 7, mat="warmstone", seed=22)
        cv.post(6, 14, 37, "oak", w=4, t=4)
        cv.HL(5, 20, 6, "iron", 4)
        cv.HL(5, 28, 6, "iron", 4)
        # Octagonal brass lantern crown in top tile (y=3..14)
        cv.R(4, 12, 8, 2, "copper", 4)
        cv.R(4, 6, 8, 6, "fire", glow_t)
        cv.R(6, 7, 4, 4, "fire", 6 if frame % 2 == 1 else 5)
        cv.VL(4, 6, 6, "iron", 3)
        cv.VL(11, 6, 6, "iron", 2)
        cv.R(5, 4, 6, 2, "copper", 5)
        cv.R(7, 2, 2, 2, "copper", 6)
    else:
        # Twin-arm harbor lantern post + small blue harbor pennant
        ashlar_box(cv, 3, 35, 10, 4, 7, mat="stone", seed=32)
        cv.post(6, 6, 36, "oak", w=4, t=4)
        cv.HL(2, 9, 12, "iron", 4)
        # Left & right mini brass lanterns
        for lx in (3, 12):
            cv.R(lx - 1, 10, 3, 1, "copper", 5)
            cv.R(lx - 1, 11, 3, 4, "fire", glow_t if lx == 3 else (6 if glow_t == 5 else 5))
            cv.HL(lx - 1, 15, 3, "copper", 3)
        # Small harbor blue pennant near mid-top
        w_len = 4 + (frame % 2)
        cv.R(10, 19, w_len, 4, "royal", 4)
        cv.HL(10, 19, w_len, "royal", 5)

    cv.foot_shadow(2, 45, 12, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_harbor_mooring_buoy(variant: int = 1, frame: int = 0) -> Image.Image:
    """2x2 (32x32) Floating harbor mooring buoy in rippling water wake (3fps)."""
    cv = new_canvas(2, 2)
    # Rippling elliptical water wake spanning all 4 cells
    draw_water_ellipse(cv, 16, 19, 14, 10, frame, rim_rings=True)
    bob = (0, -1, 0, 1)[frame % 4]

    if variant == 1:
        # Classic red-and-cream striped harbor cask buoy with iron mooring ring
        by = 10 + bob
        cv.cyl3(16, by, 6, 3, 9, "crimson", top_t=5, seed=8)
        cv.R(11, by + 3, 11, 3, "linen", 5)
        cv.HL(11, by + 3, 11, "linen", 6)
        # Top iron mooring ring
        cv.R(14, by - 4, 4, 3, "iron", 5)
        cv.P(15, by - 3, "water", 2)
    elif variant == 2:
        # Slatted timber conical bell-buoy with glinting bronze harbor bell
        by = 12 + bob
        cv.cyl3(16, by + 2, 7, 3, 6, "oak", top_t=5, seed=18)
        # Iron cage frame & bronze bell on top
        cv.VL(12, by - 5, 7, "iron", 4)
        cv.VL(20, by - 5, 7, "iron", 2)
        cv.HL(12, by - 5, 9, "iron", 5)
        cv.R(14, by - 3, 5, 4, "copper", 5 if frame % 2 == 0 else 6)
        cv.P(16, by + 1, "copper", 3)
    else:
        # Twin cork-and-blue channel floats linked by rope to central iron float
        by = 12 + bob
        cv.cyl3(12, by + 1, 4, 2, 6, "royal", top_t=5, seed=28)
        cv.cyl3(21, by - 1, 4, 2, 6, "straw", top_t=5, seed=29)
        cv.line(13, by, 20, by - 1, "linen", 5)
        cv.R(11, by - 2, 3, 2, "iron", 5)
        cv.R(20, by - 4, 3, 2, "crimson", 5)

    # Foam splash highlights around waterline
    for fx, fy in ((9, 20), (23, 20), (15, 22), (18, 16)):
        if (fx + frame) % 2 == 0:
            cv.HL(fx, fy, 2, "water", 6)
    selective_outline(cv)
    return cv.to_image()


def draw_guild_banner_pole(variant: int = 1, frame: int = 0) -> Image.Image:
    """1x3 (16x48) Royal/Harbor guild heraldic banner pole with waving pennant (4fps)."""
    cv = new_canvas(1, 3)
    ashlar_box(cv, 2, 36, 9, 4, 6, mat="stone" if variant != 2 else "warmstone", seed=40 + variant)
    cv.post(5, 4, 37, "oak", w=3, t=4)
    # Brass finial spear/orb at top
    cv.R(5, 2, 3, 2, "copper", 6)

    main_mat = "royal" if variant == 1 else ("crimson" if variant == 2 else "plum")
    trim_mat = "copper" if variant != 2 else "linen"

    # Crossbar & hanging swallowtail banner (x=7..14, y=7..31) with 4-frame traveling cloth wave
    cv.HL(4, 6, 11, "copper", 5)
    for dy in range(23):
        wave = ((dy // 4) - frame) % 4
        dx_off = 1 if wave == 1 else (0 if wave in (0, 2) else -1)
        x_start = max(7, 8 + min(0, dx_off))
        w = 6 + (1 if wave == 1 else 0)
        # Swallowtail V-notch at bottom 4 rows
        for i in range(w):
            px = min(14, x_start + i)
            py = 7 + dy
            if dy >= 19 and 2 <= i <= 3:
                continue
            is_border = i in (0, w - 1) or dy in (0, 22)
            m = trim_mat if is_border else main_mat
            tone = 4 if wave in (0, 1) else (2 if wave == 2 else 3)
            if is_border:
                tone = 6 if wave in (0, 1) else 5
            cv.P(px, py, m, tone)
        # Embroidered gold crest emblem in middle of banner
        if 6 <= dy <= 11:
            cx = 10 + (1 if wave == 1 else 0)
            cv.HL(cx, 7 + dy, 2, "copper", 6)

    cv.foot_shadow(2, 45, 11, h=2)
    selective_outline(cv)
    return cv.to_image()
