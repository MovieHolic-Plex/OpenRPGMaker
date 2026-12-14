"""Standalones 17..24 (`bd-life-*`, 4-frame animations + static lobster pots)."""
from __future__ import annotations

import math
from PIL import Image

from .common import (
    ashlar_box,
    draw_cart_wheel,
    draw_water_ellipse,
    new_canvas,
    plank_box,
    selective_outline,
)


def draw_windmill_sail_post(frame: int = 0) -> Image.Image:
    """2x3 (32x48) Compact farmstead grain wind-pump post with 4 rotating canvas vanes (4fps)."""
    cv = new_canvas(2, 3)
    # Stone plinth + tapered timber lattice wind-post tower (y=18..44)
    ashlar_box(cv, 7, 36, 18, 4, 5, mat="stone", seed=321)
    plank_box(cv, 11, 16, 10, 4, 21, mat="oak", top_t=5, front_t=3, seed=322)
    # Wooden cap & grain sack at base
    ashlar_box(cv, 10, 13, 12, 3, 4, mat="pine", seed=323)
    cv.cyl3(6, 39, 3, 2, 5, "linen", top_t=5, seed=324)

    # 4-vane canvas & oak rotor centered at (cx=16, cy=15), radius=13 (occupies all top & mid cells!)
    # 90-deg symmetry -> 4 frames of 22.5 deg steps loop with 100% geometric perfection!
    cx, cy = 16, 15
    base_deg = 15.0 + frame * 22.5
    for k in range(4):
        ang = math.radians(base_deg + k * 90.0)
        ca, sa = math.cos(ang), math.sin(ang)
        px, py = -sa, ca  # perpendicular sail offset
        # Sail cloth rectangle offset to one side of wooden spar (r = 3..13, width = 3px)
        for r_step in range(3, 13):
            sx = cx + ca * r_step
            sy = cy + sa * r_step
            for w_off in (1, 2, 3):
                qx = int(round(sx + px * w_off))
                qy = int(round(sy + py * w_off))
                cv.P(qx, qy, "linen", 6 if sy < cy else 5)
        # Wooden spar arm on top
        x_end = int(round(cx + ca * 13))
        y_end = int(round(cy + sa * 13))
        cv.line(cx, cy, x_end, y_end, "oak", 5 if sa < 0 else 3)

    cv.R(cx - 2, cy - 2, 4, 4, "iron", 5)
    cv.P(cx, cy, "copper", 6)
    cv.foot_shadow(5, 45, 22, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_harbor_crane_pulley(frame: int = 0) -> Image.Image:
    """2x3 (32x48) Dockside timber cargo hoist crane with swaying iron hook & rope (2fps)."""
    cv = new_canvas(2, 3)
    # Heavy stone pier foundation & oak mast column on left (x=4..14)
    ashlar_box(cv, 3, 35, 15, 4, 6, mat="stone", seed=331)
    cv.post(6, 5, 36, "oak", w=5, t=4)
    # Diagonal jib boom & top horizontal tie-beam projecting right into column 1 (x=9..28, y=4..16)
    cv.tube(6, 28, 5, "oak", t=4, th=3)
    cv.line(10, 18, 25, 7, "oak", 5)
    cv.line(10, 19, 25, 8, "oak", 3)
    # Iron winch gear & coiled rope drum attached to mast
    cv.cyl3(13, 27, 3, 2, 4, "straw", top_t=5, seed=332)
    cv.R(11, 25, 2, 6, "iron", 5)
    # Small wooden dock bollard / crate on right base so cell (1,2) is grounded too
    plank_box(cv, 20, 36, 9, 4, 5, mat="pine", top_t=5, front_t=3, seed=333)

    # Pulley wheel at jib tip (x=25, y=8) & swaying hoist rope + iron cargo hook across cells (1,0) & (1,1)
    cv.R(24, 8, 3, 3, "iron", 5)
    sway = (-1, 0, 1, 0)[frame % 4]
    hx = 25 + sway
    cv.line(25, 11, hx, 24, "straw", 5)
    # Pulley block & curved wrought-iron cargo hook
    cv.R(hx - 1, 24, 3, 3, "iron", 5)
    cv.P(hx, 27, "iron", 5)
    cv.P(hx + 1, 28, "iron", 4)
    cv.P(hx, 29, "iron", 5)
    cv.P(hx - 1, 28, "iron", 6)

    cv.foot_shadow(3, 45, 26, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_bell_chapel_frame(frame: int = 0) -> Image.Image:
    """2x3 (32x48) Timber village bell-frame with gently glinting bronze bell & pull-rope (2fps)."""
    cv = new_canvas(2, 3)
    # Stepped carved limestone base
    ashlar_box(cv, 3, 36, 26, 4, 5, mat="stone", seed=341)
    # Twin heavy oak uprights & 3/4 pitched slate roof hood with visible rectangular top deck (y=3..13)
    cv.post(6, 12, 37, "oak", w=4, t=4)
    cv.post(22, 12, 37, "oak", w=4, t=4)
    plank_box(cv, 4, 3, 24, 6, 4, mat="oak", top_t=5, front_t=3, seed=343)
    ashlar_box(cv, 3, 2, 26, 6, 3, mat="stone", course=3, blen=6, seed=344)

    # Cast bronze chapel bell suspended in upper-mid belfry (cx=16, y=14..25)
    bell_shift = 1 if frame == 2 else 0
    bx = 16 + bell_shift
    cv.R(bx - 2, 13, 4, 2, "iron", 4)  # iron yoke
    cv.cyl3(bx, 16, 4, 2, 6, "copper", top_t=5, seed=342)
    cv.HL(bx - 5, 22, 11, "copper", 5)  # flared bell lip
    cv.HL(bx - 5, 23, 11, "copper", 3)
    cv.R(bx - 1, 24, 2, 2, "copper", 6)  # clapper ball
    # Traveling golden specular glint across bronze bell curvature
    gx = bx - 2 + (frame % 4)
    cv.VL(gx, 17, 5, "copper", 6)

    # Braided hemp bell-ringer rope hanging down right side
    for ry in range(14, 35):
        rx = 20 + (1 if (frame in (1, 2) and ry > 22) else 0)
        cv.P(rx, ry, "straw", 5)

    cv.foot_shadow(3, 45, 26, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_alchemist_alembic_table(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Courtyard oak table with copper alembic retort bubbling cyan & gold (4fps)."""
    cv = new_canvas(2, 2)
    # Sturdy 3/4 oak workbench table (x=3..29, y=15..28)
    plank_box(cv, 3, 15, 26, 6, 4, mat="oak", top_t=5, front_t=3, seed=351)
    cv.post(5, 23, 28, "oak", w=3, t=3)
    cv.post(24, 23, 28, "oak", w=3, t=3)

    # Left: brass spirit-burner flame + copper boiler cucurbit + curved gooseneck alembic dome (y=4..17)
    cv.R(7, 15, 6, 3, "iron", 4)
    cv.R(9, 15, 2, 2, "fire", 5 + (frame % 2))
    cv.cyl3(10, 9, 4, 2, 5, "copper", top_t=5, seed=352)
    cv.R(9, 6, 3, 3, "copper", 6)
    # Gooseneck copper/glass condenser tube arcing over to right receiver flask
    cv.line(11, 6, 21, 10, "copper", 5)
    # Traveling glowing distillate droplet along condenser tube across 4 frames
    drop_pts = [(13, 7), (16, 8), (19, 9), (21, 12)]
    dx, dy = drop_pts[frame % 4]
    cv.P(dx, dy, "water", 6)

    # Right: round glass receiver flask bubbling cyan + smaller golden elixir vial
    cv.cyl3(21, 11, 4, 2, 5, "water", top_t=4, seed=353)
    bub_y = 14 - (frame % 3)
    cv.P(20 + (frame % 2), bub_y, "water", 6)
    cv.cyl3(26, 13, 2, 1, 4, "copper", top_t=6, seed=354)

    cv.foot_shadow(3, 28, 26, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_horse_water_hitch(frame: int = 0) -> Image.Image:
    """3x2 (48x32) Timber horse hitching post & rippling stone water trough (3fps)."""
    cv = new_canvas(3, 2)
    # Left & center mortised oak hitching rail (x=3..27, y=4..27)
    ashlar_box(cv, 3, 22, 6, 3, 4, mat="stone", seed=361)
    ashlar_box(cv, 21, 22, 6, 3, 4, mat="stone", seed=362)
    cv.post(4, 4, 23, "oak", w=4, t=4)
    cv.post(22, 4, 23, "oak", w=4, t=4)
    cv.tube(3, 27, 7, "oak", t=4, th=3)
    # Iron hitch rings & gently swaying leather/hemp lead rope
    for rx in (10, 17):
        cv.R(rx, 10, 2, 2, "iron", 5)
    rope_sway = 1 if frame == 2 else 0
    for ry in range(12, 21):
        cv.P(11 + (rope_sway if ry >= 16 else 0), ry, "straw", 5)

    # Right & center-right 3/4 hollowed stone/oak horse water trough (x=24..45, y=13..28) + wooden bucket top-right
    cv.post(40, 5, 15, "oak", w=3, t=4)  # water-pump/lantern peg post in cell (2,0)
    cv.R(38, 8, 3, 4, "copper", 5)
    ashlar_box(cv, 24, 14, 21, 6, 8, mat="stone", seed=363)
    draw_water_ellipse(cv, 34, 17, 8, 2, frame, rim_rings=True)

    cv.foot_shadow(3, 29, 42, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_street_musician_stand(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Wooden sheet-music stand with fluttering ribbon, resting lute & coin hat (3fps)."""
    cv = new_canvas(2, 2)
    # Left: 3/4 slanted oak music stand + open cream parchment score (x=4..15, y=4..27)
    cv.HL(5, 25, 9, "oak", 4)
    cv.VL(9, 13, 13, "oak", 4)
    plank_box(cv, 4, 5, 11, 5, 4, mat="oak", top_t=5, front_t=3, seed=371)
    cv.R(5, 6, 9, 4, "linen", 6)  # open sheet music pages
    cv.HL(6, 7, 3, "ink", 3)
    cv.HL(10, 8, 3, "ink", 3)
    # Fluttering crimson ribbon tied to top of music stand
    rib_y = (0, -1, 0, 1)[frame % 4]
    cv.HL(15, 7, 3, "crimson", 5)
    cv.HL(17, 7 + rib_y, 3, "crimson", 4)

    # Right: Small wooden performer's stool + resting pear-bodied wooden lute (occupies cells 1,0 & 1,1)
    plank_box(cv, 19, 17, 10, 4, 6, mat="pine", top_t=5, front_t=3, seed=372)
    # Lute neck extending into top-right cell (1,0) + warm rounded pine soundboard
    cv.line(25, 5, 22, 16, "oak", 5)
    cv.R(24, 4, 3, 2, "copper", 5)  # tuning pegs
    cv.cyl3(21, 18, 4, 3, 5, "pine", top_t=5, seed=373)
    cv.R(20, 18, 2, 2, "ink", 2)  # rosette soundhole

    # Front-center upturned plum felt busker hat glinting with gold coins
    cv.cyl3(13, 23, 4, 2, 3, "plum", top_t=3, seed=374)
    cv.P(12 + (frame % 2), 23, "copper", 6)
    cv.P(14, 23, "copper", 5)

    cv.foot_shadow(4, 28, 25, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_cart_flower_vendor(frame: int = 0) -> Image.Image:
    """3x2 (48x32) Two-wheeled wooden flower handcart overflowing with blossoms & ribbon (2fps)."""
    cv = new_canvas(3, 2)
    # Tiered 3/4 oak handcart bed (x=6..38, y=10..23) + push handles extending right into cell (2,0)/(2,1)
    plank_box(cv, 6, 11, 31, 6, 7, mat="oak", top_t=5, front_t=3, seed=381)
    cv.tube(36, 45, 13, "oak", t=4, th=2)  # twin wooden push-handles
    cv.post(9, 22, 28, "oak", w=2, t=4)    # front support prop leg

    # Upper stepped flower display rack spanning cols 0, 1, 2 in top row (y=3..13)
    plank_box(cv, 7, 5, 28, 4, 5, mat="pine", top_t=5, front_t=3, seed=382)
    # Lush multi-color flower bouquets & foliage mounds overflowing both tiers
    cv.blob([(10, 6, 4.0), (17, 5, 4.5), (24, 5, 4.5), (31, 6, 4.0), (13, 12, 4.0), (22, 12, 4.2), (30, 12, 4.0)], "foliage", base=4, s=383, rim=1)
    bouquets = [
        (8, 4, "crimson"), (15, 3, "copper"), (22, 3, "plum"), (29, 4, "petal"),
        (11, 10, "petal"), (19, 10, "crimson"), (27, 10, "royal"), (33, 11, "copper"),
    ]
    for idx, (bx, by, bmat) in enumerate(bouquets):
        ox = 1 if (frame == 2 and idx % 2 == 0) else 0
        cv.R(bx + ox, by, 3, 2, bmat, 5)
        cv.P(bx + ox, by, bmat, 6)

    # Swaying crimson-and-gold vendor ribbon on right push-handle (occupies cell 2,0 cleanly)
    ry_off = (0, 1, 0, -1)[frame % 4]
    cv.R(40, 8, 3, 5, "crimson", 5)
    cv.HL(42, 10 + ry_off, 3, "crimson", 4)
    cv.P(41, 7, "copper", 6)

    # Large spoked iron-rimmed wooden cart wheel in front-center
    draw_cart_wheel(cv, 23, 23, 6, 5, wood_mat="oak")
    cv.foot_shadow(6, 29, 36, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_harbor_lobster_pots(frame: int = 0) -> Image.Image:
    """2x2 (32x32) Stacked wicker/wooden crab & lobster traps, cork float & rope coils (static)."""
    cv = new_canvas(2, 2)
    def lobster_trap(x: int, y: int, w: int, top_h: int, front_h: int, seed: int) -> None:
        plank_box(cv, x, y, w, top_h, front_h, mat="straw", top_t=5, front_t=3, pitch=2, seed=seed)
        # Woven slat ribs & dark circular funnel net entrance
        for sx in range(x + 2, x + w - 2, 3):
            cv.VL(sx, y + 1, top_h + front_h - 2, "oak", 3)
        cv.R(x + w // 2 - 1, y + top_h + 2, 3, 3, "ink", 1)
        cv.HL(x + w // 2 - 1, y + top_h + 1, 3, "linen", 5)

    # Two base lobster pots side-by-side + upper stacked trap spanning top cells
    lobster_trap(2, 14, 14, 5, 8, 391)
    lobster_trap(16, 15, 14, 5, 7, 392)
    lobster_trap(7, 4, 15, 5, 7, 393)

    # Red-and-white painted harbor marker float & coiled hemp hawser rope on top-right
    cv.cyl3(25, 8, 3, 2, 5, "straw", top_t=5, seed=394)
    cv.R(23, 5, 4, 3, "crimson", 5)
    cv.HL(23, 6, 4, "linen", 6)

    cv.foot_shadow(2, 28, 28, h=2)
    selective_outline(cv)
    return cv.to_image()
