import math
import os
import pathlib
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {
    ramp: [hex_to_rgb(c) + (255,) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    hex_to_rgb(c)
    for colors in PALETTE_HEX.values()
    for c in colors
}


def C(ramp, idx):
    return PALETTE[ramp][idx]


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None):
        if fill is not None:
            self.draw.rectangle([x0, y0, x1, y1], fill=fill)
        if outline is not None:
            self.draw.rectangle([x0, y0, x1, y1], outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_whale_spout_bookrack():
    """
    fa-library-whale-spout-bookrack: 32x48 px.
    A blue wooden bookrack splits into two outward curls at the top,
    with upright cream-spined volumes filling the deep V between them.
    """
    cv = SpriteCanvas(32, 48)

    # 1. Grounded contact shadow beneath scalloped bracket-foot pedestal
    cv.hline(6, 25, 43, C("pavement", 0))
    cv.hline(4, 27, 44, C("pavement", 0))
    cv.hline(6, 25, 44, C("ink", 0))
    cv.hline(5, 26, 45, C("pavement", 0))
    cv.hline(6, 12, 45, C("ink", 0))
    cv.hline(19, 25, 45, C("ink", 0))
    cv.hline(6, 12, 46, C("pavement", 0))
    cv.hline(19, 25, 46, C("pavement", 0))

    # 2. Carved blue wooden pedestal base (3/4 top plane y=35..39, front y=40..44)
    cv.hline(8, 23, 35, C("blue", 0))
    # Top plane rows
    for y, (lx, rx) in [(36, (7, 24)), (37, (6, 25)), (38, (5, 26)), (39, (5, 26))]:
        cv.px(lx, y, C("blue", 0))
        cv.px(rx, y, C("blue", 0))
        for x in range(lx + 1, rx):
            if y == 39:
                shade = 5 if x <= 16 else (4 if x <= 22 else 3)
            elif y == 36:
                shade = 5 if x <= 15 else 4
            else:
                shade = 5 if x <= 11 else (4 if x <= 21 else 3)
            cv.px(x, y, C("blue", shade))
    # Subtle wood grain on pedestal top plane
    cv.hline(8, 10, 37, C("tile", 5))
    cv.hline(18, 21, 38, C("tile", 4))

    # Pedestal front molding & twin bracket feet
    cv.px(5, 40, C("blue", 0))
    cv.px(26, 40, C("blue", 0))
    for x in range(6, 26):
        cv.px(x, 40, C("blue", 3 if x <= 13 else (2 if x <= 20 else 1)))

    cv.px(5, 41, C("blue", 0))
    cv.px(26, 41, C("blue", 0))
    for x in range(6, 26):
        cv.px(x, 41, C("blue", 4 if x <= 13 else (3 if x <= 20 else 2)))

    cv.px(5, 42, C("blue", 0))
    cv.px(26, 42, C("blue", 0))
    for x in range(6, 12):
        cv.px(x, 42, C("blue", 3 if x <= 9 else 2))
    cv.hline(12, 19, 42, C("blue", 0))  # Carved arch cutout
    for x in range(20, 26):
        cv.px(x, 42, C("blue", 2 if x <= 22 else 1))

    # Left and right bracket feet at y=43..44
    cv.px(5, 43, C("blue", 0))
    cv.hline(6, 9, 43, C("blue", 2))
    cv.hline(10, 11, 43, C("blue", 1))
    cv.px(12, 43, C("blue", 0))
    cv.hline(6, 11, 44, C("blue", 0))

    cv.px(19, 43, C("blue", 0))
    cv.hline(20, 22, 43, C("blue", 2))
    cv.hline(23, 25, 43, C("blue", 1))
    cv.px(26, 43, C("blue", 0))
    cv.hline(20, 25, 44, C("blue", 0))

    # 3. Fluted central spout column planted onto pedestal top plane (y=26..38)
    # Contact shadow of column onto pedestal top
    cv.hline(11, 22, 38, C("blue", 2))
    cv.px(21, 37, C("blue", 2))
    cv.px(22, 37, C("blue", 3))

    stem_bounds = {
        26: (9, 22),
        27: (9, 22),
        28: (10, 21),
        29: (10, 21),
        30: (10, 21),
        31: (11, 20),
        32: (11, 20),
        33: (11, 20),
        34: (11, 20),
        35: (11, 20),
        36: (10, 21),
        37: (10, 21),
    }
    for y, (lx, rx) in stem_bounds.items():
        cv.px(lx, y, C("blue", 0))
        cv.px(rx, y, C("blue", 0))
        for x in range(lx + 1, rx):
            if y == 36:
                # Turned base collar ring
                sh = 5 if x <= 14 else (4 if x <= 18 else 2)
                cv.px(x, y, C("blue", sh))
            elif y == 37:
                sh = 3 if x <= 14 else (2 if x <= 18 else 1)
                cv.px(x, y, C("blue", sh))
            else:
                # Carved vertical spout fluting
                if x in (lx + 1, lx + 2):
                    cv.px(x, y, C("blue", 4 if y >= 30 else 5))
                elif x == 14:
                    cv.px(x, y, C("blue", 2))
                elif x in (15, 16):
                    cv.px(x, y, C("blue", 3))
                elif x == 17:
                    cv.px(x, y, C("blue", 1))
                elif x == 18:
                    cv.px(x, y, C("blue", 2))
                else:
                    cv.px(x, y, C("blue", 1))
    cv.hline(11, 20, 38, C("blue", 0))

    # 4. Rear V-cradle back wall behind books
    cv.rect(6, 4, 25, 12, fill=C("blue", 1))
    cv.hline(6, 25, 3, C("blue", 0))

    # 5. Five upright cream-spined volumes filling the deep V (x=6..25)
    # V-cradle inner upper line y_inner[x] so volumes nest cleanly into the V
    y_inner = {
        6: 13, 7: 14, 8: 15,
        9: 17,
        10: 18, 11: 19, 12: 21,
        13: 22,
        14: 23, 15: 24, 16: 24, 17: 23,
        18: 22,
        19: 21, 20: 19, 21: 18,
        22: 17,
        23: 15, 24: 14, 25: 13,
    }

    books = [
        # (x0, x1, top_back, top_front, label_color, rib_ys)
        (6, 8, 4, 8, C("red", 3), (10,)),
        (10, 12, 3, 7, C("tile", 2), (9, 14)),
        (14, 17, 4, 8, C("rooftile", 4), (11, 16, 20)),
        (19, 21, 3, 7, C("red", 2), (9, 14)),
        (23, 25, 4, 8, C("tile", 2), (10,)),
    ]

    # Vertical dark seams between adjacent upright volumes
    for sx, top_y in [(9, 3), (13, 3), (18, 3), (22, 3)]:
        cv.vline(sx, top_y, y_inner[sx], C("cream", 0))
        # Slightly softer lower seam shadow inside cream row
        for sy in range(top_y + 5, y_inner[sx]):
            if sy % 3 == 0:
                cv.px(sx, sy, C("cream", 1))

    for bx0, bx1, t_back, t_front, lbl_col, rib_ys in books:
        # Back cover outline
        cv.hline(bx0, bx1, t_back, C("cream", 0))
        # 3/4 Top plane: parchment page block framed by cream vellum boards
        for ty in range(t_back + 1, t_front):
            for bx in range(bx0, bx1 + 1):
                if ty == t_back + 1:
                    cv.px(bx, ty, C("kinari", 3) if bx < bx1 else C("kinari", 2))
                else:
                    if bx == bx0:
                        cv.px(bx, ty, C("cream", 5))
                    elif bx == bx1:
                        cv.px(bx, ty, C("cream", 4))
                    else:
                        cv.px(bx, ty, C("white", 5) if (ty + bx) % 2 == 0 else C("kinari", 4))
        # Rounded front crown of the cream spine
        for bx in range(bx0, bx1 + 1):
            crown_sh = 6 if bx < bx1 else 5
            cv.px(bx, t_front, C("cream", crown_sh))

        # Upright front cream spine descending into the V
        for bx in range(bx0, bx1 + 1):
            rel = bx - bx0
            width = bx1 - bx0 + 1
            max_y = y_inner[bx]
            for sy in range(t_front + 1, max_y + 1):
                # Cylindrical + top-left to bottom-right cream shading
                depth_drop = 1 if sy >= 18 else 0
                right_drop = 1 if bx >= 19 and sy >= 15 else 0
                if rel == 0:
                    sh = 6 if sy <= t_front + 3 else 5
                elif rel == width - 1:
                    sh = 3
                else:
                    sh = 5 if sy <= t_front + 2 else 4
                sh = max(2, sh - depth_drop - right_drop)
                cv.px(bx, sy, C("cream", sh))

            # Raised binding ribs on cream spine
            for ry in rib_ys:
                if ry + 1 < max_y:
                    rib_sh = 6 if rel < width - 1 else 4
                    cv.px(bx, ry, C("cream", rib_sh))
                    cv.px(bx, ry + 1, C("cream", 2 if rel == width - 1 else 3))

        # Small 2px library title label near upper spine
        lbl_y = t_front + 3
        for lx in range(bx0 + 1 if (bx1 - bx0) >= 3 else bx0, bx1):
            if lbl_y < y_inner[lx] - 1:
                cv.px(lx, lbl_y, lbl_col)

    # 6. Front blue wooden V-cradle arms & twin outward whale-spout curls
    # Draw V-cradle arms (x=6..25)
    for x in range(6, 26):
        yi = y_inner[x]
        yo = min(28, yi + 5)
        cv.px(x, yi, C("blue", 0))  # Crisp inner V outline
        if x <= 15:
            # Left V-arm catches direct top-left light on its upper bevel
            cv.px(x, yi + 1, C("blue", 5))
            cv.px(x, yi + 2, C("blue", 4))
            for y in range(yi + 3, yo):
                cv.px(x, y, C("blue", 3 if (x + y) % 4 != 0 else 2))
            if x <= 10:
                cv.px(x, yo, C("blue", 0))
            elif x <= 13 and yo >= 26:
                cv.px(x, yo, C("blue", 0))
        else:
            # Right V-arm: beveled top-inner edge lit, outer/lower front shaded
            cv.px(x, yi + 1, C("blue", 4 if x <= 21 else 3))
            cv.px(x, yi + 2, C("blue", 3 if x <= 20 else 2))
            for y in range(yi + 3, yo):
                cv.px(x, y, C("blue", 2 if x <= 21 else 1))
            if x >= 21:
                cv.px(x, yo, C("blue", 0))
            elif x >= 18 and yo >= 26:
                cv.px(x, yo, C("blue", 0))

    # Central V keystone/join detail where V meets stem (x=13..18, y=24..27)
    cv.hline(15, 16, 25, C("blue", 5))
    cv.hline(14, 17, 26, C("blue", 4))
    cv.px(13, 27, C("blue", 0))
    cv.px(18, 27, C("blue", 0))
    # Subtle painted wood grain streaks along V-arms
    cv.px(8, 17, C("tile", 4))
    cv.px(9, 19, C("tile", 4))
    cv.px(11, 21, C("tile", 4))
    cv.px(21, 21, C("tile", 2))
    cv.px(23, 18, C("tile", 2))

    # Left Outward Spout Curl (x=1..6, y=4..20) - 3/4 top plane + spiral scroll front
    left_curl_rows = {
        4: (3, [0, 0, 0, 0]),
        5: (2, [0, 5, 5, 5, 4, 0]),
        6: (1, [0, 5, 5, 5, 4, 0]),
        7: (1, [0, 5, 5, 4, 4, 0]),
        8: (1, [0, 4, 5, 5, 4, 0]),
        9: (1, [0, 4, 5, 5, 4, 0]),
        10: (1, [0, 3, 4, 5, 5, 0]),
        11: (1, [0, 3, 4, 4, 3, 0]),
        12: (1, [0, 3, 4, 3, 2, 0]),
        13: (1, [0, 3, 4, 3, 2, 0]),
        14: (1, [0, 3, 4, 0, 3, 4]),
        15: (1, [0, 3, 4, 1, 0, 3]),
        16: (1, [0, 2, 3, 4, 3, 0]),
        17: (1, [0, 2, 3, 3, 2, 0]),
        18: (2, [0, 1, 2, 0]),
        19: (2, [0, 0, 0]),
    }
    for y, (sx, shades) in left_curl_rows.items():
        for i, sh in enumerate(shades):
            cv.px(sx + i, y, C("blue", sh))
    # Wood sheen on left curl top plane
    cv.px(3, 6, C("tile", 6))
    cv.px(4, 7, C("tile", 6))

    # Right Outward Spout Curl (x=25..30, y=4..19) - top-left lit 3/4 top plane + shaded scroll
    right_curl_rows = {
        4: (25, [0, 0, 0, 0]),
        5: (24, [0, 5, 4, 4, 3, 0]),
        6: (25, [0, 5, 4, 4, 3, 0]),
        7: (25, [0, 5, 4, 3, 3, 0]),
        8: (25, [0, 4, 4, 4, 3, 0]),
        9: (25, [0, 4, 4, 3, 3, 0]),
        10: (25, [0, 4, 4, 3, 2, 0]),
        11: (25, [0, 3, 3, 2, 2, 0]),
        12: (25, [0, 2, 3, 2, 1, 0]),
        13: (25, [0, 2, 3, 2, 1, 0]),
        14: (25, [3, 2, 0, 2, 1, 0]),
        15: (25, [2, 0, 1, 2, 1, 0]),
        16: (25, [0, 2, 2, 2, 1, 0]),
        17: (25, [0, 1, 2, 1, 1, 0]),
        18: (26, [0, 1, 1, 0]),
        19: (27, [0, 0, 0]),
    }
    for y, (sx, shades) in right_curl_rows.items():
        for i, sh in enumerate(shades):
            cv.px(sx + i, y, C("blue", sh))

    return cv.img


def draw_saddlebag_folio_stand():
    """
    fa-library-saddlebag-folio-stand: 48x32 px.
    A broad leather saddlebag straddles a low oak trestle, with a square blue folio
    jutting from one pocket and a taller ochre folio from the other.
    """
    cv = SpriteCanvas(48, 32)

    # 1. Grounded contact shadows under back legs, front legs, and low stretcher/bags
    # Back feet shadows (y=25..26)
    cv.hline(2, 6, 25, C("pavement", 0))
    cv.hline(2, 5, 26, C("ink", 0))
    cv.hline(41, 45, 25, C("pavement", 0))
    cv.hline(42, 45, 26, C("ink", 0))
    # Front feet & center ambient contact shadow (y=28..30)
    cv.hline(3, 44, 28, C("pavement", 0))
    cv.hline(11, 36, 28, C("ink", 0))
    cv.hline(3, 9, 29, C("pavement", 0))
    cv.hline(4, 8, 29, C("ink", 0))
    cv.hline(10, 37, 29, C("pavement", 0))
    cv.hline(13, 34, 29, C("ink", 0))
    cv.hline(38, 44, 29, C("pavement", 0))
    cv.hline(39, 43, 29, C("ink", 0))
    cv.hline(4, 8, 30, C("pavement", 0))
    cv.hline(39, 43, 30, C("pavement", 0))

    # 2. Low Oak Trestle (cedar ramp) - back legs, lower stretcher, horizontal top beam, front legs
    # Lower longitudinal stretcher bar (x=5..42, y=23..26)
    cv.hline(5, 42, 23, C("cedar", 0))
    for x in range(6, 42):
        # Shaded in center beneath hanging saddlebag, brighter oak near trestle ends
        top_sh = 4 if (x <= 9 or x >= 38) else 2
        mid_sh = 3 if (x <= 9 or x >= 38) else 1
        cv.px(x, 24, C("cedar", top_sh))
        cv.px(x, 25, C("cedar", mid_sh))
    cv.hline(5, 42, 26, C("cedar", 0))

    # Back-left splayed trestle leg (y=13..25, sloping out-left)
    for dy in range(13):
        y = 13 + dy
        lx = 5 - (dy * 3) // 12
        cv.px(lx, y, C("cedar", 0))
        cv.px(lx + 1, y, C("cedar", 4))
        cv.px(lx + 2, y, C("cedar", 3))
        cv.px(lx + 3, y, C("cedar", 0))
    cv.hline(2, 5, 25, C("cedar", 0))

    # Back-right splayed trestle leg (y=13..25, sloping out-right)
    for dy in range(13):
        y = 13 + dy
        rx = 39 + (dy * 3) // 12
        cv.px(rx, y, C("cedar", 0))
        cv.px(rx + 1, y, C("cedar", 3))
        cv.px(rx + 2, y, C("cedar", 2))
        cv.px(rx + 3, y, C("cedar", 0))
    cv.hline(42, 45, 25, C("cedar", 0))

    # Side cross-apron braces connecting back and front legs (y=18..20)
    cv.hline(3, 8, 18, C("cedar", 0))
    cv.hline(3, 8, 19, C("cedar", 5))
    cv.hline(3, 8, 20, C("cedar", 3))
    cv.hline(3, 8, 21, C("cedar", 0))

    cv.hline(39, 44, 18, C("cedar", 0))
    cv.hline(39, 44, 19, C("cedar", 4))
    cv.hline(39, 44, 20, C("cedar", 2))
    cv.hline(39, 44, 21, C("cedar", 0))

    # Horizontal top oak ridge beam (x=4..43, y=10..15)
    # 3/4 Top plane (y=10..12)
    cv.hline(4, 43, 10, C("cedar", 0))
    cv.px(4, 11, C("cedar", 0))
    cv.hline(5, 24, 11, C("cedar", 6))
    cv.hline(25, 42, 11, C("cedar", 5))
    cv.px(43, 11, C("cedar", 0))

    cv.px(4, 12, C("cedar", 0))
    cv.hline(5, 38, 12, C("cedar", 5))
    cv.hline(39, 42, 12, C("cedar", 4))
    cv.px(43, 12, C("cedar", 0))

    # Beam front face & end-grain joints (y=13..15)
    for y, sh_l, sh_r in [(13, 4, 3), (14, 3, 2)]:
        cv.px(4, y, C("cedar", 0))
        cv.hline(5, 24, y, C("cedar", sh_l))
        cv.hline(25, 40, y, C("cedar", sh_r))
        # Shaded right end-grain block
        cv.px(41, y, C("cedar", 0))
        cv.px(42, y, C("cedar", 2 if y == 13 else 1))
        cv.px(43, y, C("cedar", 0))
    # Wood peg & grain details on exposed beam ends
    cv.px(6, 13, C("cedar", 5))
    cv.px(7, 14, C("cedar", 2))
    cv.px(39, 13, C("cedar", 4))
    cv.hline(4, 43, 15, C("cedar", 0))

    # Front-left splayed oak leg (y=15..29)
    for dy in range(15):
        y = 15 + dy
        lx = 6 - (dy * 2) // 14
        cv.px(lx, y, C("cedar", 0))
        cv.px(lx + 1, y, C("cedar", 5 if dy < 10 else 4))
        cv.px(lx + 2, y, C("cedar", 4 if dy < 10 else 3))
        cv.px(lx + 3, y, C("cedar", 2))
        cv.px(lx + 4, y, C("cedar", 0))
    cv.hline(4, 8, 29, C("cedar", 0))

    # Front-right splayed oak leg (y=15..29)
    for dy in range(15):
        y = 15 + dy
        rx = 37 + (dy * 2) // 14
        cv.px(rx, y, C("cedar", 0))
        cv.px(rx + 1, y, C("cedar", 4 if dy < 8 else 3))
        cv.px(rx + 2, y, C("cedar", 3 if dy < 8 else 2))
        cv.px(rx + 3, y, C("cedar", 1))
        cv.px(rx + 4, y, C("cedar", 0))
    cv.hline(39, 43, 29, C("cedar", 0))

    # 3. Broad Leather Saddlebag Rear Drape & Top Saddle Bridge (x=9..38, y=8..14)
    cv.hline(10, 37, 8, C("wood", 0))
    for y, sh in [(9, 4), (10, 5), (11, 5), (12, 4)]:
        cv.px(9, y, C("wood", 0))
        cv.hline(10, 37, y, C("wood", sh))
        cv.px(38, y, C("wood", 0))
    # Top-left & center bridge leather sheen
    cv.hline(10, 14, 9, C("wood", 5))
    cv.hline(10, 12, 10, C("wood", 6))
    cv.hline(22, 25, 9, C("wood", 5))
    cv.hline(23, 24, 10, C("wood", 6))

    # Open dark pocket cavities before inserting folios
    cv.rect(10, 11, 21, 14, fill=C("wood", 0))
    cv.rect(26, 11, 37, 14, fill=C("wood", 0))

    # 4. Two Jutting Folios (drawn inside open pockets)
    # 4a. Square Blue Folio jutting from left pocket (x=11..21, y=5..14)
    cv.hline(11, 20, 5, C("blue", 0))
    # 3/4 Top page block (y=6..7)
    cv.px(11, 6, C("blue", 0))
    cv.px(12, 6, C("blue", 4))
    cv.hline(13, 19, 6, C("cream", 6))
    cv.px(20, 6, C("cream", 4))
    cv.px(21, 6, C("blue", 0))

    cv.px(11, 7, C("blue", 0))
    cv.px(12, 7, C("blue", 5))
    cv.hline(13, 19, 7, C("cream", 5))
    cv.px(15, 7, C("cream", 3))
    cv.px(18, 7, C("cream", 3))
    cv.px(20, 7, C("cream", 4))
    cv.px(21, 7, C("blue", 0))

    # Front cover top bevel (y=8)
    cv.px(11, 8, C("blue", 0))
    cv.hline(12, 18, 8, C("blue", 5))
    cv.px(19, 8, C("blue", 4))
    cv.px(20, 8, C("cream", 3))
    cv.px(21, 8, C("blue", 0))

    # Square blue cover face & right page fore-edge (y=9..14)
    for y in range(9, 15):
        cv.px(11, y, C("blue", 0))
        cv.px(12, y, C("blue", 5 if y <= 10 else 4))  # Rounded spine
        cv.px(13, y, C("blue", 2))  # Hinge groove
        for x in range(14, 19):
            cv.px(x, y, C("blue", 4 if (x + y <= 25) else 3))
        cv.px(19, y, C("blue", 2))
        cv.px(20, y, C("cream", 3 if y <= 11 else 2))  # Right page thickness
        cv.px(21, y, C("blue", 0))
    # Embossed square emblem on blue folio cover
    cv.hline(15, 17, 10, C("blue", 5))
    cv.px(15, 11, C("blue", 5))
    cv.px(16, 11, C("cream", 5))
    cv.px(17, 11, C("blue", 2))

    # 4b. Taller Ochre Folio jutting from right pocket (x=27..36, y=1..14)
    cv.hline(27, 35, 1, C("yellow", 0))
    # 3/4 Top page block (y=2..3)
    cv.px(27, 2, C("yellow", 0))
    cv.px(28, 2, C("yellow", 4))
    cv.hline(29, 34, 2, C("cream", 6))
    cv.px(35, 2, C("cream", 4))
    cv.px(36, 2, C("yellow", 0))

    cv.px(27, 3, C("yellow", 0))
    cv.px(28, 3, C("yellow", 5))
    cv.hline(29, 34, 3, C("cream", 5))
    cv.px(31, 3, C("cream", 3))
    cv.px(33, 3, C("cream", 3))
    cv.px(35, 3, C("cream", 4))
    cv.px(36, 3, C("yellow", 0))

    # Front ochre cover top bevel (y=4)
    cv.px(27, 4, C("yellow", 0))
    cv.hline(28, 33, 4, C("yellow", 5))
    cv.px(34, 4, C("yellow", 4))
    cv.px(35, 4, C("cream", 3))
    cv.px(36, 4, C("yellow", 0))

    # Taller ochre folio front board & right page fore-edge (y=5..14)
    for y in range(5, 15):
        cv.px(27, y, C("yellow", 0))
        # Spine with raised binding bands
        if y in (7, 10):
            cv.px(28, y, C("yellow", 2))
        else:
            cv.px(28, y, C("yellow", 5 if y <= 8 else 4))
        cv.px(29, y, C("yellow", 2))  # Hinge groove
        for x in range(30, 34):
            if y <= 6 and x <= 32:
                cv.px(x, y, C("yellow", 4))
            elif y >= 11 and x >= 32:
                cv.px(x, y, C("orange", 3))
            else:
                cv.px(x, y, C("yellow", 3))
        cv.px(34, y, C("yellow", 2))
        cv.px(35, y, C("cream", 3 if y <= 9 else 2))
        cv.px(36, y, C("yellow", 0))
    # Too-led ochre cover frame / clasp accent
    cv.rect(31, 7, 32, 9, outline=C("yellow", 5))
    cv.px(32, 9, C("yellow", 1))

    # 5. Front Plump Leather Saddlebag Pockets, Central Yoke, Stitching & Buckles
    def draw_pocket(px0, px1):
        # Rolled upper pocket mouth lip at y=13..14
        cv.hline(px0 + 1, px1 - 1, 13, C("wood", 0))
        cv.px(px0, 13, C("wood", 0))
        cv.px(px1, 13, C("wood", 0))
        cv.px(px0, 14, C("wood", 0))
        cv.px(px1, 14, C("wood", 0))
        for x in range(px0 + 1, px1):
            lip_sh = 5 if x < (px0 + px1) // 2 + 2 else 4
            cv.px(x, 14, C("wood", lip_sh))
        cv.px(px0 + 2, 14, C("wood", 6))

        # Plump leather pouch body (y=15..26, rounded bottom y=27)
        for y in range(15, 27):
            lx = px0 + (1 if y == 26 else 0)
            rx = px1 - (1 if y == 26 else 0)
            cv.px(lx, y, C("wood", 0))
            cv.px(rx, y, C("wood", 0))
            for x in range(lx + 1, rx):
                dx = x - px0
                dy = y - 15
                if dx <= 4 and dy <= 5:
                    sh = 4
                elif dx >= (px1 - px0 - 3) or dy >= 9:
                    sh = 1 if (dx >= px1 - px0 - 2 and dy >= 8) else 2
                else:
                    sh = 3
                cv.px(x, y, C("wood", sh))
            # Specular swell & saddle stitching along left edge
            if 16 <= y <= 19:
                cv.px(px0 + 2, y, C("wood", 5))
            if y in (16, 18, 20, 22, 24):
                cv.px(px0 + 1, y, C("wood", 5 if y <= 20 else 4))
        cv.hline(px0 + 2, px1 - 2, 27, C("wood", 0))
        cv.px(px0 + 1, 26, C("wood", 0))
        cv.px(px1 - 1, 26, C("wood", 0))

        # Vertical cinch strap & iron/steel buckle
        sx = (px0 + px1) // 2
        for y in range(14, 26):
            cv.px(sx, y, C("wood", 2 if y >= 22 else 4))
            cv.px(sx + 1, y, C("wood", 1 if y >= 22 else 2))
        # Crisp 4x3 steel buckle at y=19..21
        cv.rect(sx - 1, 19, sx + 2, 21, outline=C("steel", 5))
        cv.px(sx - 1, 19, C("steel", 6))
        cv.px(sx + 2, 21, C("steel", 2))
        cv.px(sx, 20, C("steel", 1))
        cv.px(sx + 1, 20, C("steel", 6))

    draw_pocket(9, 22)
    draw_pocket(25, 38)

    # Central leather saddle-yoke straddling between pockets (x=22..25, y=11..24)
    for y in range(11, 25):
        cv.px(22, y, C("wood", 0))
        cv.px(25, y, C("wood", 0))
        yoke_l = 5 if y <= 14 else (4 if y <= 19 else 2)
        yoke_r = 4 if y <= 14 else (3 if y <= 19 else 1)
        cv.px(23, y, C("wood", yoke_l))
        cv.px(24, y, C("wood", yoke_r))
    cv.hline(23, 24, 24, C("wood", 0))
    # Rivets on center saddle yoke
    cv.px(23, 12, C("steel", 6))
    cv.px(24, 12, C("steel", 3))
    cv.px(23, 17, C("steel", 5))
    cv.px(24, 17, C("steel", 2))

    return cv.img


def draw_seal_tail_bookends():
    """
    fa-library-seal-tail-bookends: 48x32 px.
    Two slate seal statues balance nose-down on flat stone feet,
    their raised flippers bracketing three upright red books.
    """
    cv = SpriteCanvas(48, 32)

    # 1. Grounded contact shadow beneath stone feet and upright red books (y=28..30)
    cv.hline(2, 45, 28, C("pavement", 0))
    cv.hline(2, 45, 29, C("pavement", 0))
    cv.hline(3, 44, 29, C("ink", 0))
    cv.hline(3, 44, 30, C("pavement", 0))
    cv.hline(4, 14, 30, C("ink", 0))
    cv.hline(17, 30, 30, C("ink", 0))
    cv.hline(33, 43, 30, C("ink", 0))

    # 2. Flat Stone Feet (stone ramp) - 3/4 top surface y=22..26, front face y=27..29
    # Left stone foot (x=2..15)
    cv.hline(4, 15, 22, C("stone", 0))
    for y, lx in [(23, 3), (24, 2), (25, 2), (26, 2)]:
        cv.px(lx, y, C("stone", 0))
        for x in range(lx + 1, 16):
            if y == 26:
                sh = 6 if x <= 10 else 5
            elif y == 23:
                sh = 6 if x <= 9 else 5
            else:
                sh = 5 if x <= 11 else 4
            cv.px(x, y, C("stone", sh))
    # Cast shadow on left stone top directly under balancing seal nose
    cv.hline(6, 11, 24, C("stone", 2))
    cv.hline(6, 11, 25, C("stone", 2))
    cv.hline(8, 10, 25, C("stone", 1))
    # Left stone foot front face (y=27..29)
    cv.px(2, 27, C("stone", 0))
    for x in range(3, 16):
        cv.px(x, 27, C("stone", 4 if x <= 9 else (3 if x <= 13 else 2)))
    cv.px(6, 27, C("stone", 2))  # Chisel texture nick
    cv.px(2, 28, C("stone", 0))
    for x in range(3, 16):
        cv.px(x, 28, C("stone", 3 if x <= 8 else (2 if x <= 13 else 1)))
    cv.hline(2, 15, 29, C("stone", 0))

    # Right stone foot (x=32..45)
    cv.hline(32, 43, 22, C("stone", 0))
    for y, rx in [(23, 44), (24, 45), (25, 45), (26, 45)]:
        cv.px(rx, y, C("stone", 0))
        for x in range(32, rx):
            if x <= 33 and y <= 25:
                sh = 3  # Book 3 cast shadow onto right plinth top
            elif y == 26:
                sh = 5 if x <= 39 else 4
            else:
                sh = 5 if x <= 40 else 4
            cv.px(x, y, C("stone", sh))
    # Cast shadow on right stone top directly under right seal nose
    cv.hline(37, 42, 24, C("stone", 2))
    cv.hline(37, 42, 25, C("stone", 2))
    cv.hline(39, 41, 25, C("stone", 1))
    # Right stone foot front face (y=27..29)
    cv.px(45, 27, C("stone", 0))
    for x in range(32, 45):
        cv.px(x, 27, C("stone", 4 if x <= 37 else (3 if x <= 41 else 2)))
    cv.px(41, 27, C("stone", 1))
    cv.px(45, 28, C("stone", 0))
    for x in range(32, 45):
        cv.px(x, 28, C("stone", 3 if x <= 36 else (2 if x <= 41 else 1)))
    cv.hline(32, 45, 29, C("stone", 0))

    # 3. Three Upright Red Books in Center (x=16..31, y=4..29)
    red_books = [
        # (x_int_start, x_int_end, y_back, y_crown, ramp_main, gold_ys)
        (17, 20, 5, 10, "red", (14, 24)),
        (22, 25, 4, 9, "maple", (13, 23)),
        (27, 30, 5, 10, "red", (14, 24)),
    ]
    # Vertical cover outlines & seams
    cv.vline(16, 5, 29, C("red", 0))
    cv.vline(21, 4, 29, C("maple", 0))
    cv.vline(26, 4, 29, C("maple", 0))
    cv.vline(31, 5, 29, C("red", 0))

    for x0, x1, yb, yc, rmp, gold_ys in red_books:
        cv.hline(x0, x1, yb, C(rmp, 0))
        # 3/4 Top plane: red cover boards on sides + cream page block in middle
        for ty in range(yb + 1, yc):
            if ty == yb + 1:
                cv.px(x0, ty, C(rmp, 4))
                cv.px(x0 + 1, ty, C("cream", 4))
                cv.px(x0 + 2, ty, C("cream", 4))
                cv.px(x1, ty, C(rmp, 3))
            else:
                cv.px(x0, ty, C(rmp, 4))
                cv.px(x0 + 1, ty, C("cream", 6 if ty % 2 == 0 else 5))
                cv.px(x0 + 2, ty, C("cream", 5 if ty % 2 == 0 else 4))
                cv.px(x1, ty, C(rmp, 2))
        # Rounded front spine headcap at y_crown
        cv.px(x0, yc, C("red", 5) if rmp == "red" else C("maple", 5))
        cv.px(x0 + 1, yc, C("red", 5) if rmp == "red" else C("maple", 5))
        cv.px(x0 + 2, yc, C(rmp, 4))
        cv.px(x1, yc, C(rmp, 3))

        # Upright front red spine (yc+1 .. 28)
        for sy in range(yc + 1, 29):
            low = 1 if sy >= 20 else 0
            s0 = 5 if sy <= yc + 3 else max(2, 4 - low)
            s1 = max(2, 4 - low)
            s2 = max(1, 3 - low)
            s3 = max(1, 2 - low)
            cv.px(x0, sy, C(rmp, s0))
            cv.px(x0 + 1, sy, C("red", s1) if rmp == "maple" and sy <= 18 else C(rmp, s1))
            cv.px(x0 + 2, sy, C(rmp, s2))
            cv.px(x1, sy, C(rmp, s3))

        # Gold-leaf spine bands & raised binding ribs
        for gy in gold_ys:
            cv.px(x0, gy, C("yellow", 4))
            cv.px(x0 + 1, gy, C("yellow", 5))
            cv.px(x0 + 2, gy, C("yellow", 3))
            cv.px(x1, gy, C("yellow", 2))
            cv.px(x0, gy + 1, C(rmp, 2))
            cv.px(x0 + 1, gy + 1, C(rmp, 2))
            cv.px(x0 + 2, gy + 1, C(rmp, 1))
            cv.px(x1, gy + 1, C(rmp, 1))

        cv.hline(x0, x1, 29, C(rmp, 0))

    # 4. Two Slate Seal Statues (kawara ramp) balancing nose-down on stone feet
    # Left Seal scanlines (x=2..15, y=2..25): forked raised tail flippers at top y=2..12
    # pressing against Book 1 (x=16), arched plump body, pectoral fins, nose at (7..8, 25)
    left_seal = {
        2: [(6, [0, 0, 0, 0])],
        3: [(5, [0, 5, 6, 6, 5, 0]), (12, [0, 0, 0])],
        4: [(5, [0, 5, 6, 5, 4, 0]), (12, [0, 5, 6, 0])],
        5: [(6, [0, 4, 5, 4, 3, 0]), (12, [4, 5, 5, 0])],
        6: [(7, [0, 4, 5, 4, 4, 5, 4, 3, 0])],
        7: [(9, [0, 5, 6, 5, 4, 3, 0])],
        8: [(8, [0, 5, 6, 5, 4, 3, 2, 0])],
        9: [(7, [0, 5, 6, 5, 4, 3, 2, 1, 0])],
        10: [(6, [0, 5, 6, 5, 4, 3, 2, 2, 1, 0])],
        11: [(5, [0, 5, 6, 5, 4, 4, 3, 2, 1, 1, 0])],
        12: [(5, [0, 5, 6, 5, 4, 3, 2, 1, 0, 0])],
        13: [(4, [0, 5, 6, 5, 4, 4, 3, 2, 1, 0])],
        14: [(4, [0, 5, 6, 5, 4, 3, 3, 2, 0])],
        15: [(3, [0, 5, 5, 5, 4, 4, 3, 2, 1, 0])],
        16: [(2, [0, 5, 4, 5, 5, 4, 3, 3, 2, 1, 0])],
        17: [(2, [0, 4, 0, 5, 5, 4, 3, 2, 2, 0, 0])],
        18: [(2, [0, 0]), (5, [0, 5, 5, 4, 3, 2, 3, 2, 0])],
        19: [(5, [0, 5, 6, 4, 3, 2, 0, 1, 0])],
        20: [(5, [0, 5, 0, 4, 4, 3, 0])],
        21: [(5, [0, 4, 5, 4, 3, 2, 0])],
        22: [(5, [0, 4, 4, 3, 2, 0])],
        23: [(6, [0, 4, 3, 2, 0])],
        24: [(6, [0, 3, 2, 0])],
        25: [(7, [0, 0])],
    }
    for y, spans in left_seal.items():
        for sx, shades in spans:
            for i, sh in enumerate(shades):
                cv.px(sx + i, y, C("kawara", sh))

    # Right Seal scanlines (x=32..45, y=2..25): exact symmetric silhouette (rx = 47 - lx),
    # shaded independently for true top-left light source!
    right_seal = {
        2: [(37, [0, 0, 0, 0])],
        3: [(33, [0, 0, 0]), (37, [0, 6, 6, 5, 4, 0])],
        4: [(32, [0, 5, 5, 0]), (37, [0, 5, 6, 5, 3, 0])],
        5: [(32, [0, 4, 5, 4]), (36, [0, 4, 5, 4, 3, 0])],
        6: [(32, [0, 3, 5, 5, 4, 4, 4, 3, 0])],
        7: [(32, [0, 3, 5, 5, 4, 3, 0])],
        8: [(32, [0, 3, 5, 5, 4, 3, 2, 0])],
        9: [(32, [0, 2, 4, 5, 4, 4, 3, 2, 0])],
        10: [(32, [0, 2, 3, 5, 5, 4, 3, 2, 1, 0])],
        11: [(32, [0, 2, 3, 4, 5, 4, 4, 3, 2, 1, 0])],
        12: [(33, [0, 0, 4, 5, 4, 4, 3, 2, 1, 0])],
        13: [(34, [0, 5, 5, 4, 4, 3, 3, 2, 1, 0])],
        14: [(35, [0, 5, 5, 4, 4, 3, 2, 1, 0])],
        15: [(35, [0, 5, 4, 4, 4, 3, 2, 2, 1, 0])],
        16: [(35, [0, 5, 4, 4, 3, 3, 2, 1, 3, 2, 0])],
        17: [(35, [0, 0, 4, 4, 4, 3, 2, 1, 0, 2, 0])],
        18: [(34, [0, 4, 3, 4, 4, 3, 2, 1, 0]), (44, [0, 0])],
        19: [(34, [0, 3, 0, 4, 4, 4, 5, 2, 0])],
        20: [(36, [0, 4, 4, 3, 0, 2, 0])],
        21: [(36, [0, 4, 4, 3, 3, 1, 0])],
        22: [(37, [0, 4, 3, 2, 1, 0])],
        23: [(37, [0, 4, 3, 1, 0])],
        24: [(38, [0, 3, 1, 0])],
        25: [(39, [0, 0])],
    }
    for y, spans in right_seal.items():
        for sx, shades in spans:
            for i, sh in enumerate(shades):
                cv.px(sx + i, y, C("kawara", sh))

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-whale-spout-bookrack", (32, 48), draw_whale_spout_bookrack()),
        ("fa-library-saddlebag-folio-stand", (48, 32), draw_saddlebag_folio_stand()),
        ("fa-library-seal-tail-bookends", (48, 32), draw_seal_tail_bookends()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()