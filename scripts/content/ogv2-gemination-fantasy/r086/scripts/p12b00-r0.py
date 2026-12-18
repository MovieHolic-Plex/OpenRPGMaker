import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        set_px(px, x, y, color)


def vline(px, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        set_px(px, x, y, color)


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_single_coach_lantern(px, lx, ly):
    c_cu = RAMPS["orange"]
    c_gl = RAMPS["glass"]
    c_cr = RAMPS["cream"]
    c_yl = RAMPS["yellow"]

    # Top copper vent finial (dy = 0..2)
    set_px(px, lx + 4, ly + 0, c_cu[0])
    set_px(px, lx + 5, ly + 0, c_cu[4])
    set_px(px, lx + 6, ly + 0, c_cu[0])

    row_cap = [c_cu[0], c_cu[5], c_cu[4], c_cu[2], c_cu[0]]
    for i, col in enumerate(row_cap):
        set_px(px, lx + 3 + i, ly + 1, col)

    set_px(px, lx + 4, ly + 2, c_cu[0])
    set_px(px, lx + 5, ly + 2, c_cu[3])
    set_px(px, lx + 6, ly + 2, c_cu[0])

    # Peaked 3D copper roof in 3/4 oblique perspective (dy = 3..8)
    roof_rows = {
        3: (3, [c_cu[0], c_cu[5], c_cu[4], c_cu[2], c_cu[0]]),
        4: (2, [c_cu[0], c_cu[5], c_cu[4], c_cu[3], c_cu[3], c_cu[1], c_cu[0]]),
        5: (1, [c_cu[0], c_cu[5], c_cu[4], c_cu[3], c_cu[3], c_cu[4], c_cu[2], c_cu[1], c_cu[0]]),
        6: (0, [c_cu[0], c_cu[5], c_cu[4], c_cu[4], c_cu[3], c_cu[3], c_cu[4], c_cu[2], c_cu[1], c_cu[0]]),
        7: (0, [c_cu[0], c_cu[5], c_cu[5], c_cu[4], c_cu[4], c_cu[3], c_cu[4], c_cu[1], c_cu[0]]),
        8: (0, [c_cu[0], c_cu[1], c_cu[2], c_cu[2], c_cu[1], c_cu[1], c_cu[2], c_cu[0]]),
    }
    for dy, (dx_start, cols) in roof_rows.items():
        for i, col in enumerate(cols):
            set_px(px, lx + dx_start + i, ly + dy, col)

    # Tall square glass box (front pane dx=2..5, corner mullion dx=6, oblique side pane dx=7)
    vline(px, lx + 1, ly + 9, ly + 17, c_cu[0])
    vline(px, lx + 6, ly + 9, ly + 13, c_cu[3])
    vline(px, lx + 6, ly + 14, ly + 16, c_cu[2])
    vline(px, lx + 8, ly + 7, ly + 16, c_cu[0])

    # Front glass pane fill (dx = 2..5, dy = 9..16)
    for dy in range(9, 17):
        for dx in range(2, 6):
            if dy == 9:
                shade = c_gl[1]
            elif dx == 2:
                shade = c_gl[3]
            elif dx == 5:
                shade = c_gl[1]
            else:
                shade = c_gl[2]
            set_px(px, lx + dx, ly + dy, shade)

    # Specular glass reflection streaks
    set_px(px, lx + 2, ly + 10, c_gl[6])
    set_px(px, lx + 2, ly + 11, c_gl[5])
    set_px(px, lx + 3, ly + 10, c_gl[4])
    set_px(px, lx + 2, ly + 14, c_gl[4])

    # Tall white/cream candle stick inside glass box (dx = 3..4, dy = 13..16)
    set_px(px, lx + 3, ly + 13, c_cr[6])
    set_px(px, lx + 4, ly + 13, c_cr[4])
    set_px(px, lx + 3, ly + 14, c_cr[6])
    set_px(px, lx + 4, ly + 14, c_cr[4])
    set_px(px, lx + 3, ly + 15, c_cr[5])
    set_px(px, lx + 4, ly + 15, c_cr[3])
    set_px(px, lx + 3, ly + 16, c_cr[4])
    set_px(px, lx + 4, ly + 16, c_cr[2])

    # Small pointed candle flame (dy = 11..12)
    set_px(px, lx + 3, ly + 11, c_cu[4])
    set_px(px, lx + 3, ly + 12, c_yl[5])
    set_px(px, lx + 4, ly + 12, c_cu[4])

    # Oblique right-side glass pane (dx = 7, dy = 8..15)
    side_pane = [
        c_gl[1],
        c_gl[5],
        c_gl[3],
        c_cu[3],
        c_gl[2],
        c_cr[3],
        c_cr[2],
        c_gl[1],
    ]
    for i, col in enumerate(side_pane):
        set_px(px, lx + 7, ly + 8 + i, col)

    # Lower copper sill, base pan, and mounting foot on board (dy = 16..20)
    set_px(px, lx + 7, ly + 16, c_cu[2])
    set_px(px, lx + 8, ly + 16, c_cu[0])

    sill_17 = [c_cu[0], c_cu[5], c_cu[4], c_cu[4], c_cu[3], c_cu[4], c_cu[1], c_cu[0]]
    for i, col in enumerate(sill_17):
        set_px(px, lx + 1 + i, ly + 17, col)

    plinth_18 = [c_cu[0], c_cu[3], c_cu[2], c_cu[2], c_cu[1], c_cu[2], c_cu[0]]
    for i, col in enumerate(plinth_18):
        set_px(px, lx + 1 + i, ly + 18, col)

    foot_19 = [c_cu[0], c_cu[3], c_cu[2], c_cu[1], c_cu[0]]
    for i, col in enumerate(foot_19):
        set_px(px, lx + 2 + i, ly + 19, col)

    hline(px, lx + 2, lx + 6, ly + 20, c_cu[0])


def make_copper_coach_lamps():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    c_wd = RAMPS["cedar"]
    c_st = RAMPS["steel"]
    c_sh1 = RAMPS["ink"][0]
    c_sh2 = RAMPS["pavement"][0]

    # Opaque contact shadow beneath pine board
    hline(px, 2, 27, 30, c_sh2)
    hline(px, 4, 25, 30, c_sh1)
    set_px(px, 28, 29, c_sh1)
    set_px(px, 29, 29, c_sh2)
    set_px(px, 29, 27, c_sh1)
    set_px(px, 30, 27, c_sh2)
    set_px(px, 30, 25, c_sh2)

    # 3/4 top-down pine board (top plane y = 20..25, front thickness y = 26..29, oblique right end x = 28..30)
    hline(px, 4, 30, 20, c_wd[0])
    top_bounds = {
        21: (3, 29),
        22: (3, 29),
        23: (2, 28),
        24: (2, 28),
        25: (1, 27),
    }
    for y, (x0, x1) in top_bounds.items():
        set_px(px, x0, y, c_wd[0])
        for x in range(x0 + 1, x1 + 1):
            if y == 25:
                col = c_wd[6] if x < 16 else c_wd[5]
            elif x < 12:
                col = c_wd[5]
            else:
                col = c_wd[4]
            set_px(px, x, y, col)

    # Pine top grain lines and subtle knots
    hline(px, 6, 14, 21, c_wd[6])
    hline(px, 12, 18, 22, c_wd[3])
    hline(px, 5, 9, 23, c_wd[3])
    hline(px, 13, 20, 24, c_wd[3])
    set_px(px, 15, 23, c_wd[2])
    set_px(px, 16, 23, c_wd[3])

    # Pine board front face (y = 26..29, x = 1..27)
    for x in range(2, 27):
        set_px(px, x, 26, c_wd[3] if x % 7 != 0 else c_wd[4])
        set_px(px, x, 27, c_wd[2] if (x + 3) % 6 != 0 else c_wd[3])
        set_px(px, x, 28, c_wd[1])
    vline(px, 1, 25, 29, c_wd[0])
    vline(px, 27, 25, 28, c_wd[1])
    hline(px, 1, 27, 29, c_wd[0])

    # Pine board oblique right end-grain face
    vline(px, 28, 25, 27, c_wd[1])
    set_px(px, 28, 28, c_wd[0])
    vline(px, 29, 23, 25, c_wd[1])
    set_px(px, 29, 26, c_wd[0])
    vline(px, 30, 20, 24, c_wd[0])

    # Cast shadows from lanterns onto pine board top plane
    hline(px, 10, 14, 24, c_wd[2])
    hline(px, 11, 13, 23, c_wd[3])
    hline(px, 24, 28, 22, c_wd[2])
    hline(px, 25, 28, 21, c_wd[3])

    # Draw back-right lantern (lx=18, ly=2) and front-left lantern (lx=4, ly=4) staggered in depth
    draw_single_coach_lantern(px, 18, 2)
    draw_single_coach_lantern(px, 4, 4)

    # Stout wrought-iron mounting arm projecting left from front-left lantern (x = 1..4, y = 14..19)
    hline(px, 3, 4, 15, c_st[0])
    set_px(px, 3, 16, c_st[5])
    set_px(px, 4, 16, c_st[4])
    set_px(px, 3, 17, c_st[2])
    set_px(px, 4, 17, c_st[2])
    hline(px, 3, 4, 18, c_st[0])
    vline(px, 1, 14, 19, c_st[0])
    set_px(px, 2, 14, c_st[0])
    set_px(px, 2, 15, c_st[5])
    set_px(px, 2, 16, c_st[4])
    set_px(px, 2, 17, c_st[3])
    set_px(px, 2, 18, c_st[1])
    set_px(px, 2, 19, c_st[0])

    # Stout wrought-iron mounting arm projecting right from back-right lantern (x = 27..30, y = 12..17)
    hline(px, 27, 28, 13, c_st[0])
    set_px(px, 27, 14, c_st[4])
    set_px(px, 28, 14, c_st[3])
    set_px(px, 27, 15, c_st[2])
    set_px(px, 28, 15, c_st[1])
    hline(px, 27, 28, 16, c_st[0])
    set_px(px, 29, 12, c_st[0])
    set_px(px, 29, 13, c_st[4])
    set_px(px, 29, 14, c_st[3])
    set_px(px, 29, 15, c_st[2])
    set_px(px, 29, 16, c_st[1])
    set_px(px, 29, 17, c_st[0])
    vline(px, 30, 12, 17, c_st[0])

    return img


def make_iron_bench_with_bucket_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    c_ir = RAMPS["kuro"]
    c_bk = RAMPS["ibushi"]
    c_st = RAMPS["steel"]
    c_sh1 = RAMPS["ink"][0]
    c_sh2 = RAMPS["pavement"][0]

    # Contact shadows under each of the four straight legs
    hline(px, 3, 6, 30, c_sh2)
    hline(px, 3, 5, 30, c_sh1)
    set_px(px, 6, 29, c_sh2)

    hline(px, 8, 10, 26, c_sh2)
    set_px(px, 8, 26, c_sh1)
    set_px(px, 10, 25, c_sh2)

    hline(px, 23, 26, 30, c_sh2)
    hline(px, 23, 25, 30, c_sh1)
    set_px(px, 26, 29, c_sh2)

    hline(px, 28, 30, 26, c_sh2)
    set_px(px, 28, 26, c_sh1)
    set_px(px, 30, 25, c_sh2)

    # Back-left straight iron leg (x = 7..9, y = 21..25)
    for y in range(21, 25):
        set_px(px, 7, y, c_ir[0])
        set_px(px, 8, y, c_ir[2] if y > 21 else c_ir[1])
        set_px(px, 9, y, c_ir[0])
    hline(px, 7, 9, 25, c_ir[0])

    # Back-right straight iron leg (x = 27..29, y = 16..25)
    for y in range(16, 25):
        set_px(px, 27, y, c_ir[0])
        set_px(px, 28, y, c_ir[2] if y > 18 else c_ir[1])
        set_px(px, 29, y, c_ir[0])
    hline(px, 27, 29, 25, c_ir[0])

    # Front-left straight iron leg (x = 2..5, y = 21..29)
    for y in range(21, 29):
        set_px(px, 2, y, c_ir[0])
        set_px(px, 3, y, c_ir[3] if y == 21 else c_ir[4])
        set_px(px, 4, y, c_ir[1] if y == 21 else c_ir[2])
        set_px(px, 5, y, c_ir[0])
    hline(px, 2, 5, 29, c_ir[0])

    # Front-right straight iron leg (x = 22..25, y = 21..29)
    for y in range(21, 29):
        set_px(px, 22, y, c_ir[0])
        set_px(px, 23, y, c_ir[2] if y == 21 else c_ir[4])
        set_px(px, 24, y, c_ir[1] if y == 21 else c_ir[2])
        set_px(px, 25, y, c_ir[0])
    hline(px, 22, 25, 29, c_ir[0])

    # Long low iron work bench 3/4 top slab (y = 13..18, x = 2..29)
    hline(px, 6, 29, 13, c_ir[0])
    slab_rows = {
        14: (5, 28),
        15: (4, 27),
        16: (3, 26),
        17: (3, 26),
        18: (2, 25),
    }
    for y, (x0, x1) in slab_rows.items():
        set_px(px, x0, y, c_ir[0])
        for x in range(x0 + 1, x1 + 1):
            if y == 18:
                if x < 8:
                    col = c_ir[7]
                elif x < 21:
                    col = c_ir[6]
                else:
                    col = c_ir[4]
            elif x == x0 + 1:
                col = c_ir[5]
            elif x < 14:
                col = c_ir[4]
            else:
                col = c_ir[3]
            set_px(px, x, y, col)

    # Machined workbench slot and plate rivets on exposed left top surface
    hline(px, 6, 9, 15, c_ir[2])
    hline(px, 6, 9, 16, c_ir[5])
    set_px(px, 5, 17, c_ir[2])
    set_px(px, 7, 14, c_ir[2])

    # Cast shadow from upturned bucket onto right side of bench top
    hline(px, 23, 27, 15, c_ir[2])
    hline(px, 23, 26, 16, c_ir[1])
    hline(px, 22, 25, 17, c_ir[2])

    # Bench front iron apron with industrial rivets (y = 19..20, x = 2..25)
    set_px(px, 2, 19, c_ir[0])
    for x in range(3, 25):
        set_px(px, x, 19, c_ir[3] if x < 15 else c_ir[2])
    for rx in (4, 9, 14, 19, 23):
        set_px(px, rx, 19, c_ir[5])
    set_px(px, 25, 19, c_ir[1])
    hline(px, 2, 25, 20, c_ir[0])

    # Bench oblique right end apron (x = 26..29)
    set_px(px, 26, 17, c_ir[3])
    set_px(px, 26, 18, c_ir[2])
    set_px(px, 26, 19, c_ir[0])

    set_px(px, 27, 16, c_ir[3])
    set_px(px, 27, 17, c_ir[1])
    set_px(px, 27, 18, c_ir[0])

    set_px(px, 28, 15, c_ir[2])
    set_px(px, 28, 16, c_ir[1])
    set_px(px, 28, 17, c_ir[0])

    vline(px, 29, 13, 16, c_ir[0])

    # Upturned galvanized metal bucket bolted on top as seat (x = 10..24, y = 3..17)
    # 1. Oval top plane (upturned flat bottom of bucket with rolled chime rim, y = 3..7)
    hline(px, 14, 20, 3, c_bk[0])

    bucket_rows = {
        4: (13, [c_bk[0], c_bk[7], c_bk[7], c_bk[5], c_bk[5], c_bk[5], c_bk[4], c_bk[5], c_bk[0]]),
        5: (12, [c_bk[0], c_bk[7], c_bk[6], c_bk[6], c_bk[6], c_bk[5], c_bk[5], c_bk[5], c_bk[4], c_bk[3], c_bk[0]]),
        6: (12, [c_bk[0], c_bk[6], c_bk[7], c_bk[6], c_bk[6], c_bk[6], c_bk[5], c_bk[5], c_bk[4], c_bk[3], c_bk[0]]),
        7: (12, [c_bk[0], c_bk[6], c_bk[7], c_bk[7], c_bk[7], c_bk[7], c_bk[5], c_bk[5], c_bk[4], c_bk[2], c_bk[0]]),
        # 2. Outward-flaring cylindrical bucket walls with horizontal corrugated bead (y = 8..16)
        8: (12, [c_bk[0], c_bk[5], c_bk[6], c_bk[6], c_bk[4], c_bk[4], c_bk[3], c_bk[3], c_bk[2], c_bk[1], c_bk[0]]),
        9: (12, [c_bk[0], c_bk[5], c_bk[7], c_bk[7], c_bk[6], c_bk[5], c_bk[4], c_bk[3], c_bk[2], c_bk[1], c_bk[0]]),
        10: (11, [c_bk[0], c_bk[5], c_bk[6], c_bk[7], c_bk[7], c_bk[6], c_bk[4], c_bk[4], c_bk[3], c_bk[3], c_bk[2], c_bk[1], c_bk[0]]),
        11: (11, [c_bk[0], c_bk[3], c_bk[4], c_bk[7], c_bk[7], c_bk[6], c_bk[4], c_bk[4], c_bk[3], c_bk[3], c_bk[1], c_bk[1], c_bk[0]]),
        12: (11, [c_bk[0], c_bk[6], c_bk[7], c_bk[4], c_bk[4], c_bk[4], c_bk[3], c_bk[3], c_bk[2], c_bk[2], c_bk[3], c_bk[2], c_bk[0]]),
        13: (11, [c_bk[0], c_bk[5], c_bk[6], c_bk[7], c_bk[7], c_bk[7], c_bk[5], c_bk[5], c_bk[4], c_bk[4], c_bk[2], c_bk[1], c_bk[0]]),
        14: (10, [c_bk[0], c_bk[5], c_bk[6], c_bk[7], c_bk[7], c_bk[7], c_bk[5], c_bk[5], c_bk[4], c_bk[4], c_bk[3], c_bk[3], c_bk[2], c_bk[1], c_bk[0]]),
        15: (10, [c_bk[0], c_bk[6], c_bk[6], c_bk[7], c_bk[7], c_bk[7], c_bk[5], c_bk[5], c_bk[4], c_bk[4], c_bk[2], c_bk[2], c_bk[2], c_bk[1], c_bk[0]]),
        16: (11, [c_bk[0], c_bk[5], c_bk[7], c_bk[7], c_bk[7], c_bk[7], c_bk[5], c_bk[5], c_bk[5], c_bk[3], c_bk[3], c_bk[1], c_bk[0]]),
    }
    for y, (x_start, cols) in bucket_rows.items():
        for i, col in enumerate(cols):
            set_px(px, x_start + i, y, col)

    hline(px, 12, 22, 17, c_bk[0])

    # Four bolted hold-down clamps securing the bucket's flared bottom rim to the bench top
    # Left clamp
    set_px(px, 9, 15, c_ir[0])
    set_px(px, 9, 16, c_ir[0])
    set_px(px, 10, 16, c_st[6])

    # Front-left clamp
    set_px(px, 13, 16, c_st[4])
    set_px(px, 14, 16, c_st[6])
    set_px(px, 13, 17, c_ir[0])
    set_px(px, 14, 17, c_ir[0])

    # Front-right clamp
    set_px(px, 20, 16, c_st[5])
    set_px(px, 21, 16, c_st[2])
    set_px(px, 20, 17, c_ir[0])
    set_px(px, 21, 17, c_ir[0])

    # Right clamp
    set_px(px, 24, 16, c_st[4])
    set_px(px, 25, 15, c_ir[0])
    set_px(px, 25, 16, c_ir[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-coach-lamps": make_copper_coach_lamps(),
        "fa-iron-bench-with-bucket-seat": make_iron_bench_with_bucket_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()