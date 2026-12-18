import math
import os
import sys
from PIL import Image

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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def validate_image(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Disallowed RGB {(r, g, b)} at pixel index {idx}")


def draw_mitten_snow_seat() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    gl = PAL["glass"]
    rd = PAL["red"]
    cr = PAL["cream"]

    # 1. Build top-plane mask of a low giant mitten lying flat in 3/4 view:
    # rounded finger dome at back, broad palm, slight wrist cinch, flared cuff at front,
    # and a bold rounded thumb projecting out to the left side with a deep V-notch.
    top_mask = [[False] * h for _ in range(w)]

    hand_spans = {
        4: (16, 24),
        5: (14, 26),
        6: (13, 28),
        7: (12, 29),
        8: (11, 29),
        9: (11, 30),
        10: (11, 30),
        11: (11, 30),
        12: (11, 30),
        13: (11, 30),
        14: (11, 30),
        15: (11, 29),
        16: (12, 28),
        17: (12, 28),
        18: (11, 29),
        19: (11, 29),
        20: (12, 28),
        21: (14, 26),
    }
    for y, (x0, x1) in hand_spans.items():
        for x in range(x0, x1 + 1):
            top_mask[x][y] = True

    thumb_spans = {
        8: (3, 6),
        9: (2, 7),
        10: (1, 8),
        11: (1, 8),
        12: (2, 9),
        13: (3, 11),
        14: (4, 11),
        15: (6, 11),
        16: (9, 12),
    }
    for y, (x0, x1) in thumb_spans.items():
        for x in range(x0, x1 + 1):
            top_mask[x][y] = True

    # 2. Extrude 3/4 vertical packed-snow front & side walls downward (low seat thickness).
    wall_mask = [[False] * h for _ in range(w)]
    for x in range(w):
        drop = 5 if x <= 10 else 6
        for y in range(h):
            if top_mask[x][y]:
                for dy in range(1, drop + 1):
                    ny = y + dy
                    if ny < h and not top_mask[x][ny]:
                        wall_mask[x][ny] = True

    # Add small organic packed-snow base mounds at ground level so it reads as sculpted snow.
    for x in (15, 16, 17, 23, 24):
        wall_mask[x][28] = True
    for x in (4, 5):
        wall_mask[x][20] = True

    body_mask = [[top_mask[x][y] or wall_mask[x][y] for y in range(h)] for x in range(w)]

    # 3. Opaque dark contact shadow directly underneath the low snow block.
    for x in range(w):
        for y in range(1, h):
            if not body_mask[x][y] and body_mask[x][y - 1] and y >= 16:
                shade = tl[1] if 13 <= x <= 26 else tl[2]
                put(px, w, h, x, y, shade)
    for x in range(14, 26):
        if not body_mask[x][28]:
            put(px, w, h, x, 28, tl[1])

    # 4. Shade 3D vertical snow walls (front face of thumb, wrist, palm bulge, and ribbed cuff).
    rib_cols = {15, 18, 21, 24, 27}
    for x in range(w):
        col_wall_ys = [y for y in range(h) if wall_mask[x][y]]
        if not col_wall_ys:
            continue
        y_top_wall = min(col_wall_ys)
        y_bot_wall = max(col_wall_ys)
        span = max(1, y_bot_wall - y_top_wall)
        for y in col_wall_ys:
            t = (y - y_top_wall) / span
            if x <= 10:
                # Projecting left thumb front face
                if x <= 4:
                    c = cw[3] if t < 0.35 else (cw[2] if t < 0.75 else cw[1])
                elif x <= 7:
                    c = cw[2] if t < 0.45 else cw[1]
                else:
                    c = cw[1] if t < 0.5 else tl[4]
            else:
                # Main palm right wall & front cuff wall
                if x >= 27:
                    c = cw[1] if t < 0.35 else (tl[4] if t < 0.75 else tl[3])
                elif x >= 23:
                    c = cw[2] if t < 0.35 else (cw[1] if t < 0.8 else tl[4])
                elif x <= 16:
                    c = cw[4] if t < 0.25 else (cw[3] if t < 0.65 else cw[2])
                else:
                    c = cw[3] if t < 0.3 else (cw[2] if t < 0.75 else cw[1])

                # Carved vertical cuff ribs on front wall
                if y >= 21 and x in rib_cols:
                    c = tl[4] if x >= 21 else cw[1]
            put(px, w, h, x, y, c)

    # Packed-snow subtle texture dimples on front wall
    for tx, ty, tc in [
        (4, 17, cw[4]),
        (6, 18, tl[4]),
        (14, 24, cw[4]),
        (16, 26, cw[1]),
        (19, 25, cw[3]),
        (28, 22, tl[3]),
    ]:
        if wall_mask[tx][ty]:
            put(px, w, h, tx, ty, tc)

    # 5. Shade broad flat top surface of the giant snow mitten (lit from top-left).
    for x in range(w):
        for y in range(h):
            if not top_mask[x][y]:
                continue
            light_val = (x - 12) * 0.45 + (y - 6) * 0.55
            if light_val < 3.8:
                c = wh[6]
            elif light_val < 9.5:
                c = cw[5]
            else:
                c = cw[4]

            # Front bevel highlight where top plane meets vertical snow wall
            if y + 1 < h and wall_mask[x][y + 1]:
                c = wh[6] if x <= 19 else (cw[5] if x <= 25 else cw[3])

            put(px, w, h, x, y, c)

    # Carved wrist furrow & puffy cuff ribs on the snow top plane
    for x in range(13, 28):
        if top_mask[x][17]:
            put(px, w, h, x, 17, cw[2] if x < 24 else cw[1])
        if top_mask[x][18]:
            put(px, w, h, x, 18, wh[6] if x <= 21 else cw[5])
    for rx in rib_cols:
        for ry in (18, 19, 20):
            if top_mask[rx][ry]:
                put(px, w, h, rx, ry, cw[3] if rx <= 21 else cw[2])

    # Subtle snow seam where thumb joins palm
    for sx, sy in [(9, 13), (10, 14), (11, 15)]:
        if top_mask[sx][sy]:
            put(px, w, h, sx, sy, cw[3])

    # 6. Carve a blue-shaded concave snow hollow scooped into the palm seat.
    cx, cy = 20.0, 11.4
    rx, ry = 5.7, 3.9
    for x in range(13, 28):
        for y in range(6, 17):
            if not top_mask[x][y]:
                continue
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if 0.86 <= d2 <= 1.22 and (nx + ny) < 0.25:
                put(px, w, h, x, y, wh[6])
            elif d2 < 0.86:
                # Concave basin: top-left inner wall is shaded icy blue, bottom-right floor catches light
                slope = nx * 0.65 + ny * 0.75
                if slope < -0.32:
                    c = gl[4]
                elif slope < 0.02:
                    c = gl[5]
                elif slope < 0.36:
                    c = gl[6]
                else:
                    c = cw[5]
                put(px, w, h, x, y, c)

    # 7. Material-matched selective outline on the snow mitten (never black).
    for x in range(w):
        for y in range(h):
            if not body_mask[x][y]:
                continue
            up_out = y == 0 or not body_mask[x][y - 1]
            left_out = x == 0 or not body_mask[x - 1][y]
            down_out = y == h - 1 or not body_mask[x][y + 1]
            right_out = x == w - 1 or not body_mask[x + 1][y]
            if up_out or left_out or down_out or right_out:
                if down_out or (right_out and not up_out):
                    oc = tl[1] if y >= 24 else tl[2]
                else:
                    oc = cw[0]
                put(px, w, h, x, y, oc)

    # 8. Folded red woolen blanket resting on the scooped seat and draping slightly over front-right cuff.
    blanket_rows = {
        10: [(19, 25, rd[0])],
        11: [(18, 18, rd[0]), (19, 19, rd[4]), (20, 22, rd[5]), (23, 24, rd[4]), (25, 25, cr[4]), (26, 26, rd[0])],
        12: [(17, 17, rd[0]), (18, 19, rd[5]), (20, 23, rd[4]), (24, 24, cr[4]), (25, 25, rd[3]), (26, 26, rd[2]), (27, 27, rd[0])],
        13: [(17, 17, rd[0]), (18, 18, rd[5]), (19, 22, rd[3]), (23, 23, cr[4]), (24, 25, rd[3]), (26, 26, rd[2]), (27, 27, rd[0])],
        14: [(17, 17, rd[0]), (18, 18, rd[4]), (19, 21, rd[1]), (22, 22, cr[3]), (23, 25, rd[3]), (26, 26, rd[2]), (27, 27, rd[0])],
        15: [(17, 17, rd[0]), (18, 19, rd[3]), (20, 22, rd[4]), (23, 23, cr[4]), (24, 25, rd[3]), (26, 26, rd[0])],
        16: [(18, 19, rd[0]), (20, 22, rd[4]), (23, 23, cr[4]), (24, 25, rd[3]), (26, 26, rd[0])],
        17: [(20, 20, rd[0]), (21, 22, rd[3]), (23, 23, cr[4]), (24, 25, rd[3]), (26, 26, rd[0])],
        18: [(20, 20, rd[0]), (21, 22, rd[4]), (23, 23, cr[5]), (24, 24, rd[4]), (25, 25, rd[3]), (26, 26, rd[0])],
        19: [(20, 20, rd[0]), (21, 22, rd[3]), (23, 23, cr[4]), (24, 25, rd[2]), (26, 26, rd[0])],
        20: [(20, 20, rd[0]), (21, 22, rd[2]), (23, 23, cr[3]), (24, 25, rd[2]), (26, 26, rd[0])],
        21: [(20, 20, rd[0]), (21, 25, rd[1]), (26, 26, rd[0])],
        22: [(20, 20, rd[0]), (21, 22, rd[2]), (23, 23, cr[3]), (24, 25, rd[1]), (26, 26, rd[0])],
        23: [(20, 26, rd[0])],
    }
    for y, segs in blanket_rows.items():
        for x0, x1, col in segs:
            for x in range(x0, x1 + 1):
                put(px, w, h, x, y, col)

    # Cast shadow beside hanging blanket flap & tiny wool fringe tassels at hem
    for sy in range(20, 24):
        put(px, w, h, 27, sy, tl[3])
    for fx, fc in [(21, cr[4]), (22, tl[3]), (23, cr[4]), (24, tl[3]), (25, cr[3])]:
        put(px, w, h, fx, 24, fc)

    return img


def draw_ski_jump_snowboard() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]

    # 1. Ground snow bed ("lying on snow") strictly at base level so upper board silhouette stays crisp.
    snow_spans = {
        1: (11, 13),
        2: (10, 14),
        3: (10, 14),
        4: (10, 14),
        5: (11, 14),
        6: (11, 14),
        7: (11, 14),
        8: (11, 14),
        9: (12, 14),
        10: (12, 14),
        11: (12, 14),
        12: (12, 14),
        13: (12, 14),
        14: (12, 14),
        15: (12, 14),
        16: (12, 13),
        17: (12, 13),
        18: (12, 14),
        19: (12, 14),
        20: (12, 14),
        21: (12, 14),
        22: (12, 14),
        23: (11, 14),
        24: (11, 14),
        25: (11, 14),
        26: (11, 14),
        27: (10, 14),
        28: (10, 14),
        29: (10, 14),
        30: (11, 13),
    }
    snow_mask = [[False] * h for _ in range(w)]
    for x, (y0, y1) in snow_spans.items():
        for y in range(y0, y1 + 1):
            snow_mask[x][y] = True

    for x in range(w):
        for y in range(h):
            if not snow_mask[x][y]:
                continue
            up_out = y == 0 or not snow_mask[x][y - 1]
            down_out = y == h - 1 or not snow_mask[x][y + 1]
            left_out = x == 0 or not snow_mask[x - 1][y]
            right_out = x == w - 1 or not snow_mask[x + 1][y]
            if down_out:
                c = tl[2] if 8 <= x <= 25 else cw[0]
            elif left_out or right_out:
                c = cw[0]
            elif up_out:
                c = cw[2] if (3 <= x <= 8 or 23 <= x <= 29) else wh[6]
            else:
                c = wh[6] if x < 18 else cw[5]
            put(px, w, h, x, y, c)

    # Crisp cast shadows on the snow directly underneath both gently upturned board tips
    for x in range(3, 9):
        put(px, w, h, x, 11, tl[3] if x >= 5 else cw[1])
        put(px, w, h, x, 12, cw[1] if x >= 5 else cw[3])
    for x in range(23, 29):
        put(px, w, h, x, 11, tl[2] if x <= 26 else tl[3])
        put(px, w, h, x, 12, cw[1])

    # 2. Wide flat light-wood board with BOTH ends gently upturned and visible plank thickness.
    # Columns x=2..29 (28px long); center x=9..22 sits flat, x=2..8 and x=23..29 curve gently upward.
    for x in range(2, 30):
        if x == 2:
            # Left upturned blunt nose edge
            put(px, w, h, 2, 3, cd[1])
            put(px, w, h, 2, 4, cd[1])
            put(px, w, h, 2, 5, cd[1])
            put(px, w, h, 2, 6, cd[0])
            put(px, w, h, 2, 7, cd[0])
            continue
        if x == 29:
            # Right upturned blunt tail edge
            for y in range(3, 8):
                put(px, w, h, 29, y, cd[0])
            continue

        if x in (3, 4):
            lift = 3
            deck_h = 4
        elif x in (5, 6):
            lift = 2
            deck_h = 5
        elif x in (7, 8):
            lift = 1
            deck_h = 5
        elif 9 <= x <= 22:
            lift = 0
            deck_h = 5
        elif x in (23, 24):
            lift = 1
            deck_h = 5
        elif x in (25, 26):
            lift = 2
            deck_h = 5
        else:  # x in (27, 28)
            lift = 3
            deck_h = 4

        y_back = 5 - lift
        # Back outline in dark cedar shade
        put(px, w, h, x, y_back, cd[1] if x <= 20 else cd[0])

        # Light-wood top face with longitudinal wood grain lines following the upturned curve
        for dy in range(deck_h):
            y = y_back + 1 + dy
            if dy == 0:
                # Top-left lit far bevel of wooden deck
                c = cd[6] if x <= 21 else cd[5]
                if x in (7, 15, 24):
                    c = cd[5]
            elif dy == 1:
                # Upper wood grain line
                if x in (6, 14, 15, 25):
                    c = cd[3]
                elif x in (9, 17, 23):
                    c = cd[5]
                else:
                    c = cd[4]
            elif dy == 2:
                # Bright light-wood center plank
                if x <= 7:
                    c = cd[6]
                elif x in (11, 12, 13, 16, 17, 24, 25):
                    c = cd[6] if x <= 17 else cd[5]
                else:
                    c = cd[5]
            elif dy == 3:
                if deck_h == 4:
                    c = cd[5] if x < 16 else cd[4]
                else:
                    # Lower wood grain line
                    if x in (5, 13, 16, 24):
                        c = cd[3]
                    elif x in (8, 18):
                        c = cd[5]
                    else:
                        c = cd[4]
            else:  # dy == 4
                c = cd[5] if x <= 17 else cd[4]
            put(px, w, h, x, y, c)

        # Front 3D wooden plank edge / curved underside of upturned tips + dark wood bottom outline
        y_edge = y_back + 1 + deck_h
        if x in (3, 4):
            put(px, w, h, x, y_edge, cd[3] if x == 4 else cd[2])
            if x == 4:
                put(px, w, h, x, y_edge + 1, cd[2])
                put(px, w, h, x, y_edge + 2, cd[0])
            else:
                put(px, w, h, x, y_edge + 1, cd[0])
        elif x in (27, 28):
            put(px, w, h, x, y_edge, cd[2] if x == 27 else cd[1])
            if x == 27:
                put(px, w, h, x, y_edge + 1, cd[1])
                put(px, w, h, x, y_edge + 2, cd[0])
            else:
                put(px, w, h, x, y_edge + 1, cd[0])
        else:
            edge_col = cd[3] if x <= 16 else (cd[2] if x <= 24 else cd[1])
            put(px, w, h, x, y_edge, edge_col)
            put(px, w, h, x, y_edge + 1, cd[0])

    # Small snow puffs lapping 1px over the resting middle edge so the board sits nestled in snow
    for sx in (14, 15, 22):
        put(px, w, h, sx, 12, wh[6] if sx < 20 else cw[5])
        put(px, w, h, sx, 13, cw[4])

    # 3. Two raised 3D arched leather foot straps across the top face with metal buckle rivets.
    for bx in (10, 20):
        # Arch crest rising 1px above the board's back edge (y=4)
        put(px, w, h, bx, 4, dw[0])
        put(px, w, h, bx + 1, 4, dw[0])

        # Row y=5: arched top of leather loop
        put(px, w, h, bx - 1, 5, dw[0])
        put(px, w, h, bx, 5, wd[4])
        put(px, w, h, bx + 1, 5, wd[4])
        put(px, w, h, bx + 2, 5, dw[0])

        # Rows y=6..8: curved leather bridge + dark shadow hollow underneath the raised loop
        put(px, w, h, bx - 1, 6, dw[1])
        put(px, w, h, bx, 6, wd[4])
        put(px, w, h, bx + 1, 6, wd[3])
        put(px, w, h, bx + 2, 6, dw[0])

        put(px, w, h, bx - 1, 7, dw[1])
        put(px, w, h, bx, 7, wd[3])
        put(px, w, h, bx + 1, 7, wd[2])
        put(px, w, h, bx + 2, 7, cd[0])
        put(px, w, h, bx + 3, 7, cd[3])

        put(px, w, h, bx - 1, 8, dw[1])
        put(px, w, h, bx, 8, wd[3])
        put(px, w, h, bx + 1, 8, wd[2])
        put(px, w, h, bx + 2, 8, cd[1])
        put(px, w, h, bx + 3, 8, cd[3])

        # Row y=9..10: front mounting strap base with gleaming steel buckle rivet
        put(px, w, h, bx, 9, dw[1])
        put(px, w, h, bx + 1, 9, st[5])
        put(px, w, h, bx + 2, 9, dw[1])

        put(px, w, h, bx, 10, dw[0])
        put(px, w, h, bx + 1, 10, wd[1])
        put(px, w, h, bx + 2, 10, dw[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-mitten-shaped-snow-seat", (32, 32), draw_mitten_snow_seat()),
        ("fa-ski-jump-snowboard", (32, 16), draw_ski_jump_snowboard()),
    ]

    for sprite_id, size, img in sprites:
        validate_image(img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()