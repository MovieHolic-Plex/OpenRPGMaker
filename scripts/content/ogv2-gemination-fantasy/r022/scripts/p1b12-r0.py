import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for cols in RAMPS.values() for rgba in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def hline(
    img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]
) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(
    img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_kneeling_desk() -> Image.Image:
    """
    fa-kneeling-desk (32x32):
    A narrow oak elbow rest stands above a broad blue kneeling cushion,
    with a curved side board joining the two levels at each end.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = RAMPS["cedar"]
    blu = RAMPS["blue"]
    shd_outer = RAMPS["pavement"][0]
    shd_inner = RAMPS["ink"][0]

    # Soft opaque contact shadow under base and curved side boards
    hline(img, 3, 28, 28, shd_outer)
    hline(img, 3, 28, 29, shd_outer)
    hline(img, 5, 26, 29, shd_inner)
    hline(img, 5, 26, 30, shd_outer)

    # Recessed oak modesty / upright support panel beneath the upper elbow rest
    fill_rect(img, 6, 9, 25, 16, oak[2])
    hline(img, 6, 25, 9, oak[1])
    hline(img, 6, 25, 10, oak[1])
    # Recessed vertical carpentry panels for depth
    fill_rect(img, 8, 11, 11, 15, oak[1])
    vline(img, 12, 11, 15, oak[3])
    fill_rect(img, 14, 11, 17, 15, oak[1])
    vline(img, 18, 11, 15, oak[3])
    fill_rect(img, 20, 11, 23, 15, oak[1])

    # Lower oak kneeler plinth supporting the broad cushion
    fill_rect(img, 6, 26, 25, 28, oak[0])
    hline(img, 7, 19, 27, oak[3])
    hline(img, 20, 24, 27, oak[2])
    set_px(img, 7, 27, oak[4])

    # Broad blue kneeling cushion (y=14..26, x=6..25)
    # Deep plush top plane (y=15..22, 8px deep) + plump front face (y=23..25)
    hline(img, 7, 24, 14, blu[0])
    fill_rect(img, 7, 15, 24, 22, blu[3])
    # Top-left plush highlight zone
    fill_rect(img, 7, 15, 18, 18, blu[4])
    hline(img, 8, 14, 16, blu[5])
    set_px(img, 8, 17, blu[5])
    set_px(img, 9, 17, blu[5])
    # Right-side top shading
    fill_rect(img, 22, 15, 24, 22, blu[2])
    vline(img, 24, 16, 22, blu[1])
    # Front crown roll of cushion
    hline(img, 7, 16, 22, blu[4])
    hline(img, 8, 12, 22, blu[5])
    hline(img, 17, 22, 22, blu[3])
    # Subtle quilted tufting dimples across the broad cushion top
    for tx in (10, 16, 21):
        set_px(img, tx, 18, blu[1])
        set_px(img, tx + 1, 18, blu[2])
        set_px(img, tx, 19, blu[4] if tx < 21 else blu[3])
    # Front bolster vertical face of cushion (y=23..25)
    fill_rect(img, 7, 23, 19, 24, blu[2])
    fill_rect(img, 20, 23, 24, 24, blu[1])
    hline(img, 7, 24, 25, blu[1])
    hline(img, 7, 24, 26, blu[0])
    vline(img, 6, 15, 25, blu[0])
    vline(img, 25, 15, 25, blu[0])

    # Narrow oak elbow rest standing high above at the back/top (y=2..8, x=4..27)
    # Top plane (y=3..6, narrow 4px oak surface in 3/4 view)
    hline(img, 5, 26, 2, oak[0])
    fill_rect(img, 5, 3, 26, 6, oak[4])
    hline(img, 5, 20, 3, oak[5])
    set_px(img, 5, 3, oak[6])
    set_px(img, 6, 3, oak[6])
    set_px(img, 7, 3, oak[6])
    # Wood grain streaks on elbow rest top plane
    hline(img, 8, 13, 4, oak[5])
    hline(img, 15, 20, 5, oak[3])
    hline(img, 22, 26, 4, oak[3])
    hline(img, 23, 26, 5, oak[3])
    # Front bevel & front lip of narrow elbow rest (y=6..8)
    hline(img, 5, 19, 6, oak[5])
    hline(img, 20, 26, 6, oak[4])
    hline(img, 5, 18, 7, oak[3])
    hline(img, 19, 26, 7, oak[2])
    hline(img, 5, 26, 8, oak[0])
    vline(img, 4, 3, 7, oak[0])
    vline(img, 27, 3, 7, oak[0])

    # Curved side boards at each end joining the upper elbow rest down to the broad lower cushion
    # Profile per row y: (x_outer_offset_from_edge, x_inner_offset_from_edge)
    # Sweeps smoothly outward and forward from upper rest (y=4..8) down in an S-scroll to lower base (y=15..28)
    curve_rows = {
        4: (4, 6),
        5: (4, 6),
        6: (4, 6),
        7: (4, 6),
        8: (3, 6),
        9: (3, 6),
        10: (3, 6),
        11: (2, 6),
        12: (2, 6),
        13: (2, 6),
        14: (2, 6),
        15: (2, 6),
        16: (1, 6),
        17: (1, 6),
        18: (1, 6),
        19: (1, 6),
        20: (1, 6),
        21: (1, 6),
        22: (1, 6),
        23: (1, 6),
        24: (2, 6),
        25: (2, 6),
        26: (2, 6),
        27: (3, 6),
        28: (3, 5),
    }

    # Left curved side board (lit from top-left)
    for y, (xo, xi) in curve_rows.items():
        if y in (4, 28):
            hline(img, xo, xi, y, oak[0])
            continue
        for x in range(xo, xi + 1):
            if x == xo or x == xi:
                set_px(img, x, y, oak[0])
            else:
                # Top-facing curved sweep edge along upper-outer arc catches bright light
                if x == xo + 1 and y <= 21:
                    col = oak[6] if y in (8, 11, 16) else oak[5]
                elif y <= 14:
                    col = oak[4]
                elif y <= 23:
                    col = oak[3] if x >= xo + 2 else oak[4]
                else:
                    col = oak[2]
                set_px(img, x, y, col)
    # Carved scroll accent inside left lower cheek
    set_px(img, 3, 19, oak[2])
    set_px(img, 4, 18, oak[2])
    set_px(img, 4, 20, oak[2])
    set_px(img, 3, 21, oak[1])
    set_px(img, 4, 22, oak[1])

    # Right curved side board (mirrored, shaded slightly darker on right side)
    for y, (xo, xi) in curve_rows.items():
        rxo = 31 - xo
        rxi = 31 - xi
        if y in (4, 28):
            hline(img, rxi, rxo, y, oak[0])
            continue
        for x in range(rxi, rxo + 1):
            if x == rxi or x == rxo:
                set_px(img, x, y, oak[0])
            else:
                if x == rxi + 1 and y <= 20:
                    col = oak[5] if y <= 12 else oak[4]
                elif x == rxo - 1:
                    col = oak[2] if y <= 22 else oak[1]
                else:
                    col = oak[3] if y <= 21 else oak[2]
                set_px(img, x, y, col)
    # Carved scroll accent inside right lower cheek
    set_px(img, 28, 19, oak[1])
    set_px(img, 27, 18, oak[2])
    set_px(img, 27, 20, oak[1])
    set_px(img, 28, 21, oak[1])

    return img


def draw_crescent_harp() -> Image.Image:
    """
    fa-crescent-harp (32x48):
    A tall ivory harp curves into a crescent above a wedge-shaped walnut soundbox,
    with four thick gold strings spanning the open center.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ivo = RAMPS["cream"]
    wal = RAMPS["wood"]
    gld = RAMPS["yellow"]
    shd_outer = RAMPS["pavement"][0]
    shd_inner = RAMPS["ink"][0]

    # Wedge-shaped soft contact shadow on floor (y=42..46)
    for x in range(4, 29):
        t = (x - 4) / 24.0
        y_bot = int(round(46 - 3.0 * t))
        set_px(img, x, y_bot, shd_outer)
        set_px(img, x, y_bot - 1, shd_inner if 6 <= x <= 26 else shd_outer)

    # 1. Build crescent mask using smooth dual-ellipse subtraction for a true open crescent
    crescent_mask = [[False] * 32 for _ in range(48)]
    cx1, cy1, rx1, ry1 = 15.8, 17.8, 13.8, 15.8
    cx2, cy2, rx2, ry2_top, ry2_bot = 19.6, 18.8, 11.2, 11.5, 12.4

    for y in range(1, 35):
        for x in range(1, 30):
            d_out = ((x - cx1) / rx1) ** 2 + ((y - cy1) / ry1) ** 2
            ry2 = ry2_top if y <= cy2 else ry2_bot
            d_in = ((x - cx2) / rx2) ** 2 + ((y - cy2) / ry2) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                # Lower arm seats cleanly into the left/back of the walnut wedge soundbox
                if y >= 29 and x >= 15:
                    continue
                if y >= 32:
                    continue
                crescent_mask[y][x] = True

    # Ensure crisp graceful horn tip on upper right
    crescent_mask[10][27] = True
    crescent_mask[11][28] = True
    crescent_mask[11][27] = True

    # Render ivory crescent with 3/4 top-plane volume and top-left lighting
    for y in range(1, 35):
        for x in range(1, 30):
            if not crescent_mask[y][x]:
                continue
            up_empty = not crescent_mask[y - 1][x]
            dn_empty = not crescent_mask[y + 1][x]
            lf_empty = not crescent_mask[y][x - 1]
            rt_empty = not crescent_mask[y][x + 1]
            is_edge = up_empty or dn_empty or lf_empty or rt_empty

            if is_edge:
                set_px(img, x, y, ivo[0])
            else:
                # Check distance from upper and left outer boundaries to carve a 3/4 top plane
                up2_empty = y - 2 < 0 or not crescent_mask[y - 2][x]
                up3_empty = y - 3 < 0 or not crescent_mask[y - 3][x]
                lf2_empty = x - 2 < 0 or not crescent_mask[y][x - 2]
                dn2_empty = y + 2 >= 48 or not crescent_mask[y + 2][x]
                rt2_empty = x + 2 >= 32 or not crescent_mask[y][x + 2]

                if up2_empty or (lf2_empty and y < 22):
                    col = ivo[6] if (x <= 18 and y <= 14) else ivo[5]
                elif up3_empty and y <= 12:
                    col = ivo[5]
                elif dn2_empty or (rt2_empty and y >= 14):
                    col = ivo[2] if y <= 24 else ivo[1]
                else:
                    col = ivo[4] if (x + y < 28) else ivo[3]
                set_px(img, x, y, col)

    # Decorative carved ivory/gold collar where crescent pillar joins soundbox (x=4..12, y=28..30)
    hline(img, 5, 11, 28, ivo[2])
    hline(img, 5, 11, 29, gld[3])
    set_px(img, 5, 29, gld[0])
    set_px(img, 6, 29, gld[5])
    set_px(img, 11, 29, gld[1])

    # 2. Wedge-shaped Walnut Soundbox (y=29..45, x=4..29)
    # Broad & deep on the left (x=4..9: top plane y=30..37, front face y=38..45),
    # tapering smoothly like a wedge toward the right nose (x=27..28: top plane y=32..35, front y=36..41)
    top_back = {}
    top_front = {}
    bot_front = {}
    for x in range(4, 29):
        t = (x - 4) / 24.0
        top_back[x] = int(round(30.0 + 2.2 * t))
        top_front[x] = int(round(37.2 - 2.0 * t))
        bot_front[x] = int(round(45.0 - 3.2 * t))

    # Draw 3/4 Top Soundboard Plane of Walnut Wedge
    for x in range(4, 29):
        yb = top_back[x]
        yf = top_front[x]
        for y in range(yb, yf + 1):
            if x in (4, 28) or y == yb:
                set_px(img, x, y, wal[0])
            elif y == yf:
                # Bright front bevel separating top soundboard from vertical front face
                set_px(img, x, y, wal[6] if x <= 14 else wal[5])
            else:
                if x <= 11 and y <= yb + 2:
                    set_px(img, x, y, wal[5])
                elif x >= 23:
                    set_px(img, x, y, wal[3])
                else:
                    set_px(img, x, y, wal[4])

    # Re-blend left ivory crescent base smoothly onto top-left corner of soundboard
    fill_rect(img, 5, 29, 10, 31, ivo[3])
    hline(img, 5, 9, 29, gld[3])
    set_px(img, 6, 29, gld[5])
    vline(img, 4, 28, 31, ivo[0])
    hline(img, 5, 10, 32, ivo[0])
    set_px(img, 11, 30, ivo[0])
    set_px(img, 11, 31, ivo[0])

    # Dark resonance soundholes on the walnut top soundboard
    for sx, sy in ((13, 34), (21, 34)):
        set_px(img, sx, sy, wal[0])
        set_px(img, sx + 1, sy, wal[0])
        set_px(img, sx, sy + 1, wal[2])

    # Draw Vertical Front Face of Walnut Wedge Soundbox
    for x in range(4, 29):
        y_start = top_front[x] + 1
        y_end = bot_front[x]
        for y in range(y_start, y_end + 1):
            if x in (4, 28) or y == y_end:
                set_px(img, x, y, wal[0])
            elif y == y_start:
                set_px(img, x, y, wal[2])
            else:
                # Recessed carved panel & walnut wood grain on front wedge face
                in_panel = (7 <= x <= 25) and (y_start + 1 <= y <= y_end - 2)
                if in_panel:
                    if x == 7 or y == y_start + 1:
                        col = wal[1]
                    elif x == 25 or y == y_end - 2:
                        col = wal[4] if x < 20 else wal[3]
                    else:
                        col = wal[2] if (x + y * 2) % 5 == 0 else (wal[3] if x < 21 else wal[2])
                else:
                    col = wal[3] if x < 18 else (wal[2] if x < 25 else wal[1])
                set_px(img, x, y, col)

    # Raised walnut & gold string bridge bar across the top soundboard (x=10..25)
    for x in range(10, 26):
        by = int(round(33.0 + 0.5 * ((x - 10) / 15.0)))
        set_px(img, x, by, wal[1])
        set_px(img, x, by - 1, wal[5])

    # 3. Four thick (2px wide) gold strings spanning the open center vertically
    string_x_pairs = [(11, 12), (15, 16), (19, 20), (23, 24)]
    for idx, (sx1, sx2) in enumerate(string_x_pairs):
        # Find bottom of upper ivory crescent arch at this string column
        y_top_anchor = 6
        for y in range(4, 16):
            if crescent_mask[y][sx1] or crescent_mask[y][sx2]:
                y_top_anchor = y

        y_bot_anchor = int(round(32.0 + 0.5 * (idx / 3.0)))

        # Gold tuning peg cap mounted on the upper ivory arch
        set_px(img, sx1, y_top_anchor - 1, gld[5])
        set_px(img, sx2, y_top_anchor - 1, gld[3])
        set_px(img, sx1, y_top_anchor, gld[1])
        set_px(img, sx2, y_top_anchor, gld[0])

        # Thick 2px gleaming gold string spanning the open center
        for y in range(y_top_anchor + 1, y_bot_anchor):
            if y <= y_top_anchor + 4:
                c_left, c_right = gld[5], gld[3]
            elif y >= y_bot_anchor - 3:
                c_left, c_right = gld[3], gld[1]
            else:
                c_left, c_right = gld[4], gld[2]
            set_px(img, sx1, y, c_left)
            set_px(img, sx2, y, c_right)

        # Gold bridge pin anchor on the walnut soundboard
        set_px(img, sx1, y_bot_anchor, gld[4])
        set_px(img, sx2, y_bot_anchor, gld[1])
        set_px(img, sx1, y_bot_anchor + 1, gld[0])
        set_px(img, sx2, y_bot_anchor + 1, gld[0])

    return img


def draw_petition_slot_box() -> Image.Image:
    """
    fa-petition-slot-box (32x32):
    A squat vermilion offering box flares outward at the top, where three thick
    brass slats span a dark opening above a plain inset front panel.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ver = RAMPS["red"]
    brs = RAMPS["yellow"]
    void_dark = RAMPS["ink"][0]
    shd_outer = RAMPS["pavement"][0]

    # Soft opaque contact shadow under squat chest and corner feet (y=28..30)
    hline(img, 4, 27, 28, shd_outer)
    hline(img, 4, 27, 29, shd_outer)
    hline(img, 6, 25, 29, void_dark)
    hline(img, 6, 25, 30, shd_outer)

    # 1. Top Plane of Outward-Flared Vermilion Rim (y=5..14, x=2..29 -> 28px wide, ~42% of height)
    hline(img, 3, 28, 5, ver[0])
    set_px(img, 2, 6, ver[0])
    set_px(img, 29, 6, ver[0])
    hline(img, 3, 20, 6, ver[5])
    hline(img, 21, 28, 6, ver[4])

    # Left & right flared top rim borders (x=2..4 and x=27..29, y=7..13)
    for y in range(7, 14):
        set_px(img, 2, y, ver[0])
        set_px(img, 3, y, ver[5] if y <= 10 else ver[4])
        set_px(img, 4, y, ver[4])

        set_px(img, 27, y, ver[4] if y <= 9 else ver[3])
        set_px(img, 28, y, ver[3])
        set_px(img, 29, y, ver[0])

    # Front border of top plane & lip overhang (y=13..14)
    hline(img, 3, 16, 13, ver[5])
    hline(img, 17, 28, 13, ver[4])
    set_px(img, 2, 14, ver[0])
    hline(img, 3, 20, 14, ver[3])
    hline(img, 21, 28, 14, ver[2])
    set_px(img, 29, 14, ver[0])

    # 2. Dark Opening (x=5..26, y=7..12 -> 22px wide x 6px deep)
    fill_rect(img, 5, 7, 26, 12, void_dark)
    # Inner back-wall vermilion rim lip descending into darkness
    hline(img, 5, 26, 7, ver[1])
    # Outline frame around inner opening edge
    vline(img, 5, 7, 12, void_dark)
    vline(img, 26, 7, 12, void_dark)

    # 3. Three Thick Brass Slats spanning the dark opening (4px wide each, symmetric palindrome [2,4,3,4,3,4,2])
    slat_ranges = [(7, 10), (14, 17), (21, 24)]
    for x0, x1 in slat_ranges:
        for y in range(7, 13):
            if y == 12:
                # Front vertical thickness tucked inside opening rim
                set_px(img, x0, y, brs[2])
                set_px(img, x0 + 1, y, brs[2])
                set_px(img, x0 + 2, y, brs[1])
                set_px(img, x1, y, brs[0])
            else:
                # Lit 3/4 top brass surface with bright left highlight & right bevel
                set_px(img, x0, y, brs[5] if y <= 9 else brs[4])
                set_px(img, x0 + 1, y, brs[4])
                set_px(img, x0 + 2, y, brs[3])
                set_px(img, x1, y, brs[2] if y <= 10 else brs[1])

    # 4. Outward-Flared Collar Transition sloping inward from top (x=2..29) to squat body (x=5..26)
    # y=15: x=3..28 (26px wide), deep overhang shadow under flared rim
    set_px(img, 3, 15, ver[0])
    hline(img, 4, 27, 15, ver[1])
    set_px(img, 28, 15, ver[0])

    # y=16: x=4..27 (24px wide), sloped vermilion flare molding
    set_px(img, 4, 16, ver[0])
    hline(img, 5, 19, 16, ver[2])
    hline(img, 20, 26, 16, ver[1])
    set_px(img, 27, 16, ver[0])

    # y=17: x=5..26 (22px wide), molding seam joining flare to lower body
    set_px(img, 5, 17, ver[0])
    hline(img, 6, 25, 17, ver[1])
    set_px(img, 26, 17, ver[0])

    # 5. Squat Lower Vermilion Chest Body (y=18..28, x=5..26) with Plain Inset Front Panel
    fill_rect(img, 6, 18, 25, 26, ver[3])
    # Left lit stile & top rail
    vline(img, 6, 18, 26, ver[4])
    hline(img, 6, 18, 18, ver[4])
    # Right & bottom shaded frame
    vline(img, 24, 18, 26, ver[2])
    vline(img, 25, 18, 26, ver[2])
    hline(img, 6, 25, 26, ver[2])
    # Outer vertical & bottom outlines
    vline(img, 5, 18, 27, ver[0])
    vline(img, 26, 18, 27, ver[0])
    hline(img, 5, 26, 27, ver[0])

    # Squat sturdy corner feet (y=27..28 at left x=5..8 and right x=23..26)
    fill_rect(img, 6, 27, 7, 27, ver[2])
    set_px(img, 8, 27, ver[0])
    hline(img, 5, 8, 28, ver[0])

    fill_rect(img, 24, 27, 25, 27, ver[1])
    set_px(img, 23, 27, ver[0])
    hline(img, 23, 26, 28, ver[0])

    # Plain Inset Front Panel (x=8..23, y=19..25 -> completely plain sunken field)
    # Top and left cast shadow inside recess
    hline(img, 8, 23, 19, ver[1])
    vline(img, 8, 19, 25, ver[1])
    # Bottom and right inner bevels catching top-left light
    hline(img, 9, 20, 25, ver[4])
    hline(img, 21, 23, 25, ver[3])
    vline(img, 23, 20, 24, ver[4])
    set_px(img, 23, 24, ver[3])
    # Plain smooth matte vermilion interior (x=9..22, y=20..24) with subtle bottom-right falloff
    fill_rect(img, 9, 20, 22, 24, ver[3])
    fill_rect(img, 18, 23, 22, 24, ver[2])
    hline(img, 15, 17, 24, ver[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-kneeling-desk", (32, 32), draw_kneeling_desk()),
        ("fa-crescent-harp", (32, 48), draw_crescent_harp()),
        ("fa-petition-slot-box", (32, 32), draw_petition_slot_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(
                f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}"
            )
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()