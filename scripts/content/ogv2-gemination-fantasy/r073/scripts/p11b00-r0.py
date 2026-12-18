import math
import os
from pathlib import Path
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_copper_boot_bath() -> Image.Image:
    """32x32 3/4 top-down open-topped copper work-boot footbath tub."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cop = PAL["orange"]   # 0:#4a2028 .. 5:#f6cc7c (hammered copper)
    brz = PAL["cha"]      # 0:#24142a .. 7:#e8c890 (dark bronze sole & trim)
    wat = PAL["glass"]    # 0:#0e1630 .. 6:#c4e0e4 (bath water)
    shd = PAL["asphalt"]  # 0:#1c1a2c, 1:#2a2838 (grounded contact shadow)

    # 1. Soft opaque contact shadow under heel, arch, and angled squared toe
    for x in range(6, 14):
        set_px(img, x, 29, shd[0] if 7 <= x <= 12 else shd[1])
    set_px(img, 5, 28, shd[1])
    set_px(img, 13, 28, shd[1])
    for x in (14, 15):
        set_px(img, x, 27, shd[1])
    for x in range(16, 26):
        set_px(img, x, 29, shd[0] if 18 <= x <= 25 else shd[1])
    set_px(img, 26, 28, shd[0])
    set_px(img, 27, 28, shd[1])
    set_px(img, 28, 27, shd[1])
    set_px(img, 29, 26, shd[1])

    # 2. Boot geometry tables by column x (x = 5..29)
    # Subtle ankle curve at back (x=6 for y=16..19), heel block, arch notch, squared toe
    y_top_map = {
        5: 7, 6: 7, 7: 7, 8: 7, 9: 7, 10: 7, 11: 7, 12: 7,
        13: 7, 14: 7, 15: 7, 16: 7, 17: 7, 18: 7, 19: 8,
        20: 13, 21: 13, 22: 14, 23: 14, 24: 14, 25: 15,
        26: 15, 27: 15, 28: 16, 29: 16,
    }
    y_bot_map = {
        5: 27, 6: 28, 7: 28, 8: 28, 9: 28, 10: 28, 11: 28, 12: 28,
        13: 26, 14: 26, 15: 26,  # distinct boot arch step-up
        16: 27, 17: 28, 18: 28, 19: 28, 20: 28, 21: 28, 22: 28,
        23: 28, 24: 28, 25: 28,
        26: 27, 27: 27, 28: 26, 29: 25,  # 3/4 angled squared front toe base
    }
    y_sole_map = {
        5: 25, 6: 25, 7: 25, 8: 25, 9: 25, 10: 25, 11: 25, 12: 25,
        13: 25, 14: 25, 15: 25,
        16: 26, 17: 26, 18: 26, 19: 26, 20: 26, 21: 26, 22: 26,
        23: 26, 24: 26, 25: 26,
        26: 25, 27: 25, 28: 24, 29: 23,
    }
    # Near ridge separating the 3/4 top deck of the vamp/squared toe from side & front faces
    y_ridge_map = {
        16: 15, 17: 16, 18: 16, 19: 17, 20: 17, 21: 18, 22: 18,
        23: 19, 24: 19, 25: 19, 26: 18, 27: 18, 28: 17,
    }

    # 3. Fill copper upper boot body (shaft + 3/4 toe top deck + side face + squared front toe face)
    for x in range(5, 30):
        yt = y_top_map[x]
        ys = y_sole_map[x]
        for y in range(yt, ys):
            # Ergonomic inward ankle taper on back spine at y=16..19
            if x == 5 and 16 <= y <= 19:
                continue

            # Outer boundary checks for copper upper
            is_left_outline = (x == 5) or (x == 6 and 16 <= y <= 19)
            is_right_shaft_outline = (x == 19 and 8 <= y <= 12)
            is_far_vamp_outline = (x >= 20 and y == yt) or (x == 19 and y == 12)
            is_front_toe_outline = (x == 29)

            if is_left_outline or is_right_shaft_outline or is_far_vamp_outline or is_front_toe_outline:
                set_px(img, x, y, cop[0])
                continue

            # Region A: 3/4 Top Plane of the instep & projecting squared toe (x=17..28)
            if x in y_ridge_map and y <= y_ridge_map[x] and (x >= 19 or y >= 13):
                yr = y_ridge_map[x]
                if y == yr:
                    # Bright bevel ridge catching top-left light
                    set_px(img, x, y, cop[5] if x <= 24 else cop[4])
                elif y == yt + 1 and x >= 24:
                    set_px(img, x, y, cop[3])
                else:
                    set_px(img, x, y, cop[4] if x <= 25 else cop[3])
                continue

            # Region B: Squared Front Face of the toe (x=25..28, below top ridge)
            if x >= 25 and y > y_ridge_map.get(x, 19):
                if x == 25:
                    # Vertical front-corner bevel turning from side face to front toe face
                    set_px(img, x, y, cop[3] if y <= 22 else cop[2])
                elif x in (26, 27):
                    set_px(img, x, y, cop[2] if y <= 21 else cop[1])
                else:
                    set_px(img, x, y, cop[1])
                continue

            # Region C: Ankle shaft & forefoot near side wall
            if x <= 18:
                # Cylindrical top-left lighting across vertical shaft
                if x in (6, 7):
                    c = cop[2] if x == 6 else cop[3]
                elif x in (8, 9, 10):
                    c = cop[4]
                    if x == 9 and 13 <= y <= 16:
                        c = cop[5]
                elif x in (11, 13, 14):
                    c = cop[3] if y <= 20 else cop[2]
                elif x == 12:
                    c = cop[1]  # vertical riveted shaft seam
                elif x == 15:
                    c = cop[2]
                else:
                    # Transition toward instep throat & ankle flex shadow
                    c = cop[2] if y <= 18 else cop[1]
                if y == ys - 1:
                    c = cop[1]
                set_px(img, x, y, c)
            else:
                # Forefoot side face (x=19..24, below y_ridge)
                yr = y_ridge_map[x]
                if y == yr + 1:
                    c = cop[3]
                elif y == ys - 1:
                    c = cop[1]
                else:
                    c = cop[2]
                set_px(img, x, y, c)

    # 4. Riveted copper plate seams (shaft seam, curved ankle-vamp seam, squared toe-cap seam)
    # Rivets along shaft vertical seam (x=11 next to x=12 seam)
    for ry in (13, 16, 19, 22):
        set_px(img, 11, ry, cop[5])
        set_px(img, 11, ry + 1, cop[2])

    # Curved ankle-to-vamp seam + rivets
    vamp_seam = [(18, 13), (17, 14), (16, 15), (16, 16), (16, 17), (16, 18), (16, 19), (16, 20), (16, 21), (16, 22), (16, 23), (16, 24)]
    for sx, sy in vamp_seam:
        set_px(img, sx, sy, cop[1])
    for rx, ry in [(17, 17), (17, 20), (17, 23)]:
        set_px(img, rx, ry, cop[4])

    # Work-boot squared toe-cap seam across top deck & down side face
    for sy in range(15, 19):
        set_px(img, 22, sy, cop[2])
    for sy in range(19, 25):
        set_px(img, 21, sy, cop[1])
    set_px(img, 23, 16, cop[5])
    set_px(img, 23, 18, cop[5])
    set_px(img, 22, 21, cop[4])
    set_px(img, 22, 23, cop[4])

    # 5. Heavy dark-bronze boot heel & sole flange (brz ramp)
    for x in range(5, 30):
        ys = y_sole_map[x]
        yb = y_bot_map[x]
        for y in range(ys, yb + 1):
            is_edge = (
                x == 5
                or x == 29
                or y == yb
                or (x == 12 and y >= 27)
                or (x == 16 and y == 27)
            )
            if is_edge:
                set_px(img, x, y, brz[0])
            elif y == ys:
                # Upper sole welt highlight on lit near/left side
                if x <= 11:
                    set_px(img, x, y, brz[4] if 7 <= x <= 10 else brz[3])
                elif x <= 15:
                    set_px(img, x, y, brz[2])
                elif x <= 24:
                    set_px(img, x, y, brz[4] if 18 <= x <= 22 else brz[3])
                else:
                    set_px(img, x, y, brz[2])
            else:
                if x <= 11:
                    set_px(img, x, y, brz[3] if x <= 8 else brz[2])
                elif x <= 24:
                    set_px(img, x, y, brz[2])
                else:
                    set_px(img, x, y, brz[1])

    # 6. Small riveted copper side/back carry handle on upper-left shaft (x=2..5, y=9..15)
    # Mounting flange on shaft at x=6
    for hy in range(9, 16):
        set_px(img, 5, hy, cop[0])
    set_px(img, 6, 10, cop[5])
    set_px(img, 6, 14, cop[4])
    # Outer loop with crisp 1x3 transparent cutout at x=4, y=11..13
    set_px(img, 3, 9, cop[0])
    set_px(img, 4, 9, cop[0])
    set_px(img, 3, 15, cop[0])
    set_px(img, 4, 15, cop[0])
    for hy in range(10, 15):
        set_px(img, 2, hy, cop[0])
    set_px(img, 3, 10, cop[5])
    set_px(img, 4, 10, cop[4])
    set_px(img, 3, 11, cop[5])
    set_px(img, 3, 12, cop[4])
    set_px(img, 3, 13, cop[3])
    set_px(img, 3, 14, cop[2])
    set_px(img, 4, 14, cop[2])
    for hy in (11, 12, 13):
        img.putpixel((4, hy), (0, 0, 0, 0))

    # 7. Wide 3/4 top-down oval open ankle collar & rippling bath water (x=5..19, y=3..11)
    # Overhang shadow under rolled copper collar on shaft
    for x in range(8, 17):
        set_px(img, x, 11, cop[0] if 10 <= x <= 14 else cop[1])

    outer_spans = {
        3: (9, 15),
        4: (7, 17),
        5: (6, 18),
        6: (5, 19),
        7: (5, 19),
        8: (5, 19),
        9: (6, 18),
        10: (8, 16),
    }
    inner_spans = {
        5: (8, 16),
        6: (7, 17),
        7: (7, 17),
        8: (7, 17),
        9: (8, 16),
    }

    # Draw rolled copper rim around the open top
    for y, (xl, xr) in outer_spans.items():
        for x in range(xl, xr + 1):
            if y == 3:
                set_px(img, x, y, cop[0])
            elif y == 10:
                # Front rolled copper rim lip
                if x == xl or x == xr:
                    set_px(img, x, y, cop[1])
                elif x <= 11:
                    set_px(img, x, y, cop[4])
                elif x <= 14:
                    set_px(img, x, y, cop[3])
                else:
                    set_px(img, x, y, cop[2])
            else:
                if x == xl or x == xr:
                    # Keep outer boundary dark copper; blend front rim smoothly into shaft
                    if y == 9 and xl < x < xr:
                        pass
                    set_px(img, x, y, cop[0] if y <= 8 else cop[1])
                elif y == 4:
                    set_px(img, x, y, cop[5] if x <= 13 else cop[4])
                else:
                    # Left rim brighter, right rim mid-copper
                    set_px(img, x, y, cop[5] if x < 10 and y <= 7 else (cop[4] if x < 12 else cop[3]))

    # Draw inner back copper tub wall (y=5) and sparkling blue-teal water (y=6..9)
    for y, (ixl, ixr) in inner_spans.items():
        for x in range(ixl, ixr + 1):
            if y == 5:
                # Visible inner copper back rim above the waterline
                if x <= 10:
                    set_px(img, x, y, cop[1])
                elif x <= 13:
                    set_px(img, x, y, cop[2])
                else:
                    set_px(img, x, y, cop[3])
            elif y == 6:
                # Deep water near back shadow + first bright ripple
                if x in (ixl, ixl + 1):
                    set_px(img, x, y, wat[2])
                elif 9 <= x <= 11:
                    set_px(img, x, y, wat[6])
                elif x <= 13:
                    set_px(img, x, y, wat[3])
                else:
                    set_px(img, x, y, wat[4])
            elif y == 7:
                if x == ixl:
                    set_px(img, x, y, wat[2])
                elif 13 <= x <= 15:
                    set_px(img, x, y, wat[6])
                elif x <= 10:
                    set_px(img, x, y, wat[4])
                else:
                    set_px(img, x, y, wat[5])
            elif y == 8:
                if x == ixl:
                    set_px(img, x, y, wat[3])
                elif x in (10, 11):
                    set_px(img, x, y, wat[6])
                elif x <= 14:
                    set_px(img, x, y, wat[5])
                else:
                    set_px(img, x, y, wat[4])
            elif y == 9:
                # Front water meniscus catching top-left light against front inner lip
                set_px(img, x, y, wat[6] if 10 <= x <= 13 else wat[5])

    # Unused draw handle referenced intentionally for clean PIL usage
    _ = draw
    return img


def draw_pretzel_cake_tin() -> Image.Image:
    """32x16 3/4 top-down round dark-iron cake/biscuit tin with embossed golden pretzel & crumbs."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    irn = PAL["kuro"]     # 0:#14121f .. 7:#b9bdbc (dark cast/sheet iron tin)
    gld = PAL["yellow"]   # 0:#4a3020 .. 5:#f8eca0 (golden brass/baked pretzel & crumbs)
    shd = PAL["asphalt"]  # 0:#1c1a2c, 1:#2a2838 (contact shadow)

    # 1. Cylindrical tin bottom contour (x = 3..24) & soft contact shadow
    cyl_bot = {}
    for x in range(3, 25):
        if x in (3, 24):
            cyl_bot[x] = 11
        elif x in (4, 23):
            cyl_bot[x] = 12
        elif x in (5, 6, 21, 22):
            cyl_bot[x] = 13
        else:
            cyl_bot[x] = 14

    for x in range(5, 24):
        sy = cyl_bot[x] + 1
        if sy < 16:
            set_px(img, x, sy, shd[0] if 8 <= x <= 20 else shd[1])
    set_px(img, 23, 13, shd[1])
    set_px(img, 24, 12, shd[1])

    # 2. Cylindrical iron front body (x = 3..24, y = 6..cyl_bot[x])
    for x in range(3, 25):
        yb = cyl_bot[x]
        for y in range(6, yb + 1):
            if x in (3, 24) or y == yb:
                set_px(img, x, y, irn[0])
            elif x == 4:
                set_px(img, x, y, irn[2])
            elif x in (5, 6):
                set_px(img, x, y, irn[3])
            elif x in (7, 8):
                # Left-front vertical metallic specular reflection
                set_px(img, x, y, irn[5])
            elif x in (9, 10):
                set_px(img, x, y, irn[4])
            elif 11 <= x <= 14:
                set_px(img, x, y, irn[3])
            elif 15 <= x <= 18:
                set_px(img, x, y, irn[2])
            else:
                set_px(img, x, y, irn[1])

    # Subtle rolled base-bead highlight on cylinder front left
    for x in range(6, 15):
        by = cyl_bot[x] - 1
        set_px(img, x, by, irn[4] if 7 <= x <= 9 else irn[3])

    # 3. Fitted round overhanging iron lid in 3/4 oval perspective (x = 2..25, y = 1..9)
    lid_spans = {
        1: (8, 19),
        2: (5, 22),
        3: (3, 24),
        4: (2, 25),
        5: (2, 25),
        6: (3, 24),
        7: (5, 22),
        8: (8, 19),
    }

    # Find front-most y of lid top deck per x to render the 1px vertical lid skirt & overhang shadow
    lid_front_y: dict[int, int] = {}
    for y, (xl, xr) in lid_spans.items():
        for x in range(xl, xr + 1):
            if y >= 4:
                lid_front_y[x] = max(lid_front_y.get(x, 0), y)

    # Draw lid overhang shadow (y_front + 2) and vertical fitted lid lip (y_front + 1)
    for x, yf in lid_front_y.items():
        # Dark overhang shadow cast onto the cylinder wall directly under lid lip
        if 4 <= x <= 23 and yf + 2 <= cyl_bot.get(x, 0):
            set_px(img, x, yf + 2, irn[0] if 7 <= x <= 21 else irn[1])
        # Vertical fitted lid rim band
        ry = yf + 1
        if x in (2, 25):
            set_px(img, x, ry, irn[0])
        elif x in (3, 4):
            set_px(img, x, ry, irn[3])
        elif 5 <= x <= 9:
            set_px(img, x, ry, irn[6] if 6 <= x <= 8 else irn[5])
        elif 10 <= x <= 14:
            set_px(img, x, ry, irn[4])
        elif 15 <= x <= 19:
            set_px(img, x, ry, irn[2])
        else:
            set_px(img, x, ry, irn[1])

    # Draw broad oval lid top plane (y = 1..8, ~45% of tin height)
    for y, (xl, xr) in lid_spans.items():
        for x in range(xl, xr + 1):
            if y == 1 or x == xl or x == xr:
                if y >= 6 and xl < x < xr:
                    pass
                else:
                    set_px(img, x, y, irn[0])
                    continue
            if y == lid_front_y.get(x, -1):
                # Subtle top-front bevel edge of lid
                set_px(img, x, y, irn[4] if x <= 12 else (irn[3] if x <= 17 else irn[2]))
            else:
                # Smooth top-left lit iron lid surface
                dist_tl = (x - 7) * 0.7 + (y - 2) * 1.4
                if dist_tl < 3.5:
                    set_px(img, x, y, irn[4])
                elif dist_tl < 9.5:
                    set_px(img, x, y, irn[3])
                else:
                    set_px(img, x, y, irn[2])

    # 4. Big embossed golden/brass 3-hole pretzel on the broad oval lid (x = 6..21, y = 2..6)
    # 16x5 pixel map: '#' = raised golden pretzel strand, 'H' = interior dark pretzel loop hole
    pretzel_rows = [
        "..####....####..",  # y=2: twin rounded upper arches
        ".##HHH####HHH##.",  # y=3: wide left & right loop holes + central twist
        ".##HHHH##HHHH##.",  # y=4: wide open holes + tight central knot
        "..#####HH#####..",  # y=5: lower crossed arms + 3rd bottom-center hole
        "..#..######..#..",  # y=6: bottom pretzel U-arch + two protruding dough tail ends
    ]

    pretzel_coords: set[tuple[int, int]] = set()
    hole_coords: set[tuple[int, int]] = set()
    for r_idx, row_str in enumerate(pretzel_rows):
        py = 2 + r_idx
        for c_idx, ch in enumerate(row_str):
            px_x = 6 + c_idx
            if ch == "#":
                pretzel_coords.add((px_x, py))
            elif ch == "H":
                hole_coords.add((px_x, py))

    # Crisp dark iron shading inside the 3 enclosed pretzel holes so the loops pop cleanly
    for hx, hy in hole_coords:
        top_blocked = (hx, hy - 1) in pretzel_coords
        left_blocked = (hx - 1, hy) in pretzel_coords
        set_px(img, hx, hy, irn[0] if (top_blocked and left_blocked) else irn[1])

    # 1px warm dark-bronze emboss relief shadow (gld[0]) directly below/right of raised pretzel
    for px_x, py in pretzel_coords:
        if (px_x, py + 1) not in pretzel_coords and (px_x, py + 1) not in hole_coords:
            if py + 1 <= 7:
                set_px(img, px_x, py + 1, gld[0])
        if (px_x + 1, py) not in pretzel_coords and (px_x + 1, py) not in hole_coords:
            if px_x + 1 <= 21:
                set_px(img, px_x + 1, py, gld[0])

    # Shade raised golden pretzel strands with top-left light, twist crossover crease & glints
    for px_x, py in sorted(pretzel_coords):
        # Under-strand tuck pixels at the central pretzel knot so the twist is readable
        if (px_x, py) in ((15, 3), (12, 5)):
            set_px(img, px_x, py, gld[1])
        # Over-strand bright highlight across the central twist & top-left of both arches
        elif (px_x, py) in ((8, 2), (9, 2), (16, 2), (17, 2), (12, 3), (13, 4)):
            set_px(img, px_x, py, gld[5])
        elif py == 2 or (py == 3 and px_x in (7, 8, 13, 14, 19)):
            set_px(img, px_x, py, gld[4])
        elif py in (3, 4):
            set_px(img, px_x, py, gld[3] if px_x < 20 else gld[2])
        elif py == 5:
            set_px(img, px_x, py, gld[4] if px_x in (9, 10, 15, 16) else gld[3])
        else:
            # Bottom arch & little protruding pretzel tail tips at y=6
            if px_x in (8, 19):
                set_px(img, px_x, py, gld[2])
            elif px_x <= 13:
                set_px(img, px_x, py, gld[3])
            else:
                set_px(img, px_x, py, gld[2])

    # 5. Golden pretzel/cake crumbs scattered beside the tin on the right (x = 25..30, y = 10..15)
    # Crumb cluster 1 (larger chunk at x=27..29, y=12..14)
    set_px(img, 27, 14, shd[0])
    set_px(img, 28, 14, shd[0])
    set_px(img, 27, 12, gld[5])
    set_px(img, 28, 12, gld[3])
    set_px(img, 27, 13, gld[2])
    set_px(img, 28, 13, gld[1])
    set_px(img, 29, 13, gld[0])

    # Crumb 2 (upper-right crumb at x=29..30, y=10..11)
    set_px(img, 29, 10, gld[4])
    set_px(img, 30, 10, gld[2])
    set_px(img, 29, 11, gld[0])
    set_px(img, 30, 11, shd[1])

    # Crumb 3 (small front crumb at x=25..26, y=14..15)
    set_px(img, 25, 14, gld[4])
    set_px(img, 26, 14, gld[1])
    set_px(img, 25, 15, shd[0])
    set_px(img, 26, 15, shd[1])

    _ = draw
    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Ensure math is referenced cleanly without side effects
    _ = math.pi

    sprites = [
        ("fa-dwarven-copper-boot-bath", (32, 32), draw_copper_boot_bath()),
        ("fa-dwarven-pretzel-cake-tin", (32, 16), draw_pretzel_cake_tin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()