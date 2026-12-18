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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(px, w, h, x, y, color)


def vline(px, w, h, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(px, w, h, x, y, color)


def sample_quad_bezier(p0, p1, p2, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def dist_to_polyline(px_x, px_y, pts):
    best_d2 = 1e9
    best_along = 0.0
    best_side = 0.0
    accum = 0.0
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        vx, vy = bx - ax, by - ay
        seg_len2 = vx * vx + vy * vy
        seg_len = math.sqrt(seg_len2) if seg_len2 > 1e-9 else 1e-6
        if seg_len2 > 1e-9:
            t = ((px_x - ax) * vx + (px_y - ay) * vy) / seg_len2
            t = max(0.0, min(1.0, t))
        else:
            t = 0.0
        cx = ax + t * vx
        cy = ay + t * vy
        dx = px_x - cx
        dy = px_y - cy
        d2 = dx * dx + dy * dy
        if d2 < best_d2:
            best_d2 = d2
            best_along = accum + t * seg_len
            nx, ny = -vy / seg_len, vx / seg_len
            best_side = dx * nx + dy * ny
        accum += seg_len
    return math.sqrt(best_d2), best_along, best_side


def draw_collapsed_guard_stool():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under resting edges and jutting legs
    hline(px, w, h, 3, 19, 14, ink[0])
    put_px(px, w, h, 2, 14, asphalt[0])
    put_px(px, w, h, 20, 14, asphalt[0])
    hline(px, w, h, 5, 17, 15, asphalt[0])

    hline(px, w, h, 21, 29, 12, ink[0])
    hline(px, w, h, 23, 29, 13, asphalt[0])
    hline(px, w, h, 22, 28, 6, asphalt[0])

    # 2. Third oak leg folded flat underneath the collapsed seat (x=2..19, y=10..14)
    # Turned foot block peeking out at bottom-left
    draw.rectangle([2, 10, 5, 13], outline=wood[0], fill=wood[3])
    put_px(px, w, h, 3, 11, wood[5])
    put_px(px, w, h, 4, 11, wood[4])
    put_px(px, w, h, 5, 11, wood[2])  # turned ring groove
    put_px(px, w, h, 3, 12, wood[3])
    put_px(px, w, h, 4, 12, wood[2])
    put_px(px, w, h, 5, 12, wood[1])

    # Horizontal shaft tucked underneath the oak seat apron
    for x in range(6, 19):
        put_px(px, w, h, x, 11, wood[1])
        if x in (16, 17):
            put_px(px, w, h, x, 12, wood[3])  # mortise joint block
            put_px(px, w, h, x, 13, wood[2])
        elif x <= 10:
            put_px(px, w, h, x, 12, wood[3])
            put_px(px, w, h, x, 13, wood[2])
        else:
            put_px(px, w, h, x, 12, wood[2])
            put_px(px, w, h, x, 13, wood[1])
        put_px(px, w, h, x, 14, wood[0])
    vline(px, w, h, 19, 11, 14, wood[0])

    # 3. Two oak legs jutting past the right side of the red seat
    # Upper jutting leg (x=19..29, angling slightly up-right)
    for x in range(19, 30):
        yt = 2 if x <= 24 else 1
        put_px(px, w, h, x, yt, wood[0])
        put_px(px, w, h, x, yt + 4, wood[0])
        if x == 29:
            vline(px, w, h, 29, yt + 1, yt + 3, wood[0])
        elif x == 26:  # turned ring groove near foot
            put_px(px, w, h, x, yt + 1, wood[3])
            put_px(px, w, h, x, yt + 2, wood[2])
            put_px(px, w, h, x, yt + 3, wood[1])
        elif x in (27, 28):  # square foot tip
            put_px(px, w, h, x, yt + 1, wood[5] if x == 27 else wood[4])
            put_px(px, w, h, x, yt + 2, wood[3])
            put_px(px, w, h, x, yt + 3, wood[2])
        else:
            put_px(px, w, h, x, yt + 1, wood[6] if x in (21, 22) else wood[5])
            put_px(px, w, h, x, yt + 2, wood[4] if x < 24 else wood[3])
            put_px(px, w, h, x, yt + 3, wood[2])

    # Broken cross-stretcher rung between the two jutting legs
    put_px(px, w, h, 22, 5, wood[0])
    put_px(px, w, h, 23, 5, wood[4])
    put_px(px, w, h, 24, 5, wood[0])
    put_px(px, w, h, 22, 6, wood[0])
    put_px(px, w, h, 23, 6, wood[3])
    put_px(px, w, h, 24, 6, wood[2])
    put_px(px, w, h, 25, 6, wood[0])
    put_px(px, w, h, 23, 7, wood[0])
    put_px(px, w, h, 24, 7, wood[2])
    put_px(px, w, h, 25, 7, wood[0])

    # Lower jutting leg (x=18..30, angling slightly right-forward)
    for x in range(18, 31):
        yt = 7 if x <= 24 else 8
        put_px(px, w, h, x, yt, wood[0])
        put_px(px, w, h, x, yt + 4, wood[0])
        if x == 30:
            vline(px, w, h, 30, yt + 1, yt + 3, wood[0])
        elif x == 27:  # turned ring groove
            put_px(px, w, h, x, yt + 1, wood[3])
            put_px(px, w, h, x, yt + 2, wood[2])
            put_px(px, w, h, x, yt + 3, wood[1])
        elif x in (28, 29):
            put_px(px, w, h, x, yt + 1, wood[5] if x == 28 else wood[4])
            put_px(px, w, h, x, yt + 2, wood[3])
            put_px(px, w, h, x, yt + 3, wood[1])
        else:
            put_px(px, w, h, x, yt + 1, wood[6] if x in (20, 21, 22) else wood[5])
            put_px(px, w, h, x, yt + 2, wood[4] if x < 23 else wood[3])
            put_px(px, w, h, x, yt + 3, wood[2] if x < 23 else wood[1])

    # 4. Collapsed square seat (3/4 top-down red cushion + oak apron frame)
    y_top_map = {
        5: 5, 6: 4, 7: 2, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1,
        13: 1, 14: 1, 15: 2, 16: 2, 17: 2, 18: 2, 19: 2, 20: 2,
    }
    y_bot_map = {
        5: 6, 6: 6, 7: 6, 8: 6, 9: 6, 10: 6, 11: 6, 12: 6,
        13: 7, 14: 7, 15: 7, 16: 7, 17: 7, 18: 7, 19: 5, 20: 3,
    }

    # Left vertical edge of seat cushion & frame
    vline(px, w, h, 4, 5, 7, red[0])
    vline(px, w, h, 4, 8, 10, wood[0])

    # Front face of red bolster and oak apron (x=5..18)
    for x in range(5, 19):
        yb = y_bot_map[x]
        # Front bolster of red cushion
        put_px(px, w, h, x, yb + 1, red[2] if x <= 12 else red[1])
        # Oak apron rail with brass upholstery tacks
        if x in (7, 10, 13, 16):
            put_px(px, w, h, x, yb + 2, yellow[4] if x <= 12 else yellow[3])
        else:
            put_px(px, w, h, x, yb + 2, wood[4] if x <= 11 else wood[3])
        if x == 17:
            put_px(px, w, h, x, yb + 3, darkwood[1])  # broken mortise socket
        else:
            put_px(px, w, h, x, yb + 3, wood[3] if x <= 11 else wood[2])
        put_px(px, w, h, x, yb + 4, wood[0])

    # Shaded right side face of cushion & oak frame (x=19..21)
    put_px(px, w, h, 19, 6, red[1])
    put_px(px, w, h, 19, 7, red[1])
    put_px(px, w, h, 19, 8, wood[2])
    put_px(px, w, h, 19, 9, wood[1])
    put_px(px, w, h, 19, 10, wood[0])

    put_px(px, w, h, 20, 4, red[1])
    put_px(px, w, h, 20, 5, red[1])
    put_px(px, w, h, 20, 6, wood[2])
    put_px(px, w, h, 20, 7, wood[1])
    put_px(px, w, h, 20, 8, wood[0])

    vline(px, w, h, 21, 2, 5, red[0])
    vline(px, w, h, 21, 6, 7, wood[0])

    # Top plane of square red padded cushion (3/4 perspective)
    for x, yt in y_top_map.items():
        yb = y_bot_map[x]
        for y in range(yt, yb + 1):
            if y == yt or (x == 5 and y == 5) or (x == 6 and y == 4) or (x == 7 and y == 2):
                put_px(px, w, h, x, y, red[0])
            elif x >= 19 and y == yb:
                put_px(px, w, h, x, y, red[0])
            else:
                # Top-left directional lighting across cushion dome
                if (y == yt + 1 and x <= 15) or (x <= 8 and y <= 4):
                    col = red[5] if (8 <= x <= 11 and y == 2) or (x == 8 and y == 3) else red[4]
                elif x >= 16 or y == yb:
                    col = red[2]
                else:
                    col = red[3]
                put_px(px, w, h, x, y, col)

    # 4 tufted cushion dimples on the square red seat top
    for bx, by in ((10, 3), (15, 4), (9, 5), (14, 6)):
        put_px(px, w, h, bx, by, red[1])
        put_px(px, w, h, bx - 1, by, red[4])

    return img


def draw_bell_metal_shield_sled():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    midori = PAL["midori"]
    cha = PAL["cha"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow beneath sled runners and front beam
    for y in range(27, 31):
        for x in range(4, 45):
            in_left = 4 <= x <= 12 and 28 <= y <= 30
            in_right = 35 <= x <= 44 and 28 <= y <= 30
            in_mid = 11 <= x <= 36 and 27 <= y <= 29
            if in_left or in_right or in_mid:
                edge = (y == 30) or (x in (4, 44)) or (y == 29 and 14 <= x <= 33)
                put_px(px, w, h, x, y, asphalt[0] if edge else ink[0])
    vline(px, w, h, 44, 12, 28, asphalt[0])

    # 2. Low timber sled deck planks and side runner rails (y=8..26)
    # Timber cross-planks spanning between the two runners (x=9..38)
    plank_bands = [(9, 13), (14, 18), (19, 23)]
    for py0, py1 in plank_bands:
        hline(px, w, h, 9, 38, py0, wood[0])
        for y in range(py0 + 1, py1):
            for x in range(9, 39):
                if x < 16:
                    c = wood[5] if (x + y) % 5 != 0 else wood[4]
                elif x < 31:
                    c = wood[4]
                else:
                    c = wood[3] if (x + y) % 4 != 0 else wood[2]
                put_px(px, w, h, x, y, c)
        hline(px, w, h, 9, 38, py1, wood[1])

    # Front thickness of the low timber sled bolster (y=23..26, x=9..38)
    for x in range(9, 39):
        put_px(px, w, h, x, 23, wood[4] if x < 24 else wood[3])
        put_px(px, w, h, x, 24, wood[3] if x < 20 else wood[2])
        put_px(px, w, h, x, 25, wood[2] if x < 18 else wood[1])
        put_px(px, w, h, x, 26, wood[0])

    # Back & mid rails of the left and right timber runners (y=8..19)
    # Left runner rail (x=4..10)
    hline(px, w, h, 5, 10, 8, wood[0])
    for y in range(9, 20):
        put_px(px, w, h, 4, y, wood[0])
        put_px(px, w, h, 5, y, wood[3])  # left vertical thickness
        put_px(px, w, h, 6, y, wood[6] if y < 14 else wood[5])
        put_px(px, w, h, 7, y, wood[5])
        put_px(px, w, h, 8, y, wood[4] if y % 4 != 0 else wood[3])
        put_px(px, w, h, 9, y, wood[4])
        put_px(px, w, h, 10, y, wood[0])

    # Right runner rail (x=37..43)
    hline(px, w, h, 37, 42, 8, wood[0])
    for y in range(9, 20):
        put_px(px, w, h, 37, y, wood[0])
        put_px(px, w, h, 38, y, wood[4])
        put_px(px, w, h, 39, y, wood[4] if y % 4 != 0 else wood[3])
        put_px(px, w, h, 40, y, wood[3])
        put_px(px, w, h, 41, y, wood[3])
        put_px(px, w, h, 42, y, wood[1])  # shaded right vertical thickness
        put_px(px, w, h, 43, y, wood[0])

    # Notched wooden cradle chocks + bolted steel shield-brackets supporting bell flanks
    draw.rectangle([10, 14, 14, 22], outline=steel[0], fill=steel[3])
    vline(px, w, h, 11, 15, 21, steel[5])
    put_px(px, w, h, 11, 16, steel[6])
    put_px(px, w, h, 12, 20, steel[1])

    draw.rectangle([33, 14, 37, 22], outline=steel[0], fill=steel[2])
    vline(px, w, h, 34, 15, 21, steel[4])
    put_px(px, w, h, 36, 16, steel[1])
    put_px(px, w, h, 35, 20, steel[4])

    # 3. Green bronze bell lying sideways (mouth facing forward)
    # Crown / canons (hanging loops) at the top-back apex (x=19..28, y=1..6)
    draw.rectangle([21, 1, 26, 5], outline=midori[0], fill=midori[4])
    draw.rectangle([19, 3, 21, 6], outline=midori[0], fill=midori[5])
    draw.rectangle([26, 3, 28, 6], outline=midori[0], fill=midori[2])
    hline(px, w, h, 22, 24, 1, midori[0])
    hline(px, w, h, 22, 24, 2, midori[6])
    put_px(px, w, h, 20, 4, ink[0])  # left loop opening
    put_px(px, w, h, 23, 3, midori[1])  # center canon recess
    put_px(px, w, h, 27, 4, ink[0])  # right loop opening

    # 3D coaxial elliptical bell barrel & flared sound bow (s=0 back shoulder -> s=1 front mouth)
    bell_mask = {}
    for y in range(3, 29):
        for x in range(11, 37):
            # Test front sound-bow plane (s = 1.0) first
            dx_f = (x - 23.5) / 12.1
            dy_f = (y - 21.2) / 7.3
            if dx_f * dx_f + dy_f * dy_f <= 1.0:
                bell_mask[(x, y)] = ("front", 1.0, dx_f, dy_f)
                continue

            # Otherwise find front-most barrel cross-section covering (x, y)
            best_s = None
            best_dx = 0.0
            best_dy = 0.0
            best_rib = False
            for step in range(140, -1, -1):
                s = step / 140.0
                cy = 6.5 + 14.7 * s
                rib = (0.25 <= s <= 0.32) or (0.55 <= s <= 0.62)
                scale = 0.52 + 0.28 * s + 0.20 * (s ** 2.4) + (0.038 if rib else 0.0)
                rx = 12.1 * scale
                ry = 7.3 * scale
                dx = (x - 23.5) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    best_s = s
                    best_dx = dx
                    best_dy = dy
                    best_rib = rib
                    break
            if best_s is not None:
                bell_mask[(x, y)] = ("barrel", best_s, best_dx, best_dy, best_rib)

    # Render bell pixels with midori[0] silhouette outline, patinated barrel, and dark mouth
    for (x, y), info in bell_mask.items():
        is_outline = any((x + ox, y + oy) not in bell_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outline:
            put_px(px, w, h, x, y, midori[0])
            continue

        kind = info[0]
        if kind == "barrel":
            _, s, dx, dy, rib = info
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx + dy * dy)))
            # Top-left directional light + raised bronze rib accent + subtle patina
            light = -0.58 * dx - 0.52 * dy + 0.52 * nz
            if rib:
                light += 0.14 if dy < -0.15 else -0.06
            # Subtle deterministic verdigris mottling
            mottle = (((x * 17 + y * 31) % 11) - 5) * 0.015
            val = light + mottle
            if val > 0.76:
                col = midori[7]
            elif val > 0.60:
                col = midori[6]
            elif val > 0.43:
                col = midori[5]
            elif val > 0.25:
                col = midori[4]
            elif val > 0.06:
                col = midori[3]
            elif val > -0.14:
                col = midori[2]
            else:
                col = midori[1]
            put_px(px, w, h, x, y, col)
        else:
            # Front plane: thick flared bronze sound-bow lip framing the great dark mouth
            _, _, dx_f, dy_f = info
            dx_in = (x - 23.7) / 9.0
            dy_in = (y - 21.5) / 5.0
            r_in2 = dx_in * dx_in + dy_in * dy_in

            if r_in2 > 1.0:
                # Thick bevelled bronze mouth rim
                rim_light = -0.55 * dx_f - 0.55 * dy_f + 0.35
                if 0.98 < r_in2 <= 1.24:
                    # Inner lip bevel catching light on bottom-right and shadow on top-left
                    inner_bevel = 0.35 * dx_in + 0.35 * dy_in
                    rim_light += inner_bevel
                if rim_light > 0.78:
                    col = midori[7]
                elif rim_light > 0.58:
                    col = midori[6]
                elif rim_light > 0.38:
                    col = midori[5]
                elif rim_light > 0.18:
                    col = midori[4]
                elif rim_light > -0.02:
                    col = midori[3]
                elif rim_light > -0.22:
                    col = midori[2]
                else:
                    col = midori[1]
                put_px(px, w, h, x, y, col)
            elif r_in2 > 0.84:
                # Crisp dark inner lip transition
                put_px(px, w, h, x, y, midori[0] if (dx_in + dy_in < 0.3) else midori[2])
            else:
                # Great dark hollow mouth interior
                depth = dx_in * 0.45 + dy_in * 0.55
                if depth < 0.18:
                    col = ink[0]
                elif depth < 0.46:
                    col = midori[0]
                else:
                    col = midori[1]
                put_px(px, w, h, x, y, col)

    # Heavy bronze clapper resting inside the lower center of the great dark mouth
    # Clapper rod coming out from deep throat
    put_px(px, w, h, 23, 18, cha[1])
    put_px(px, w, h, 23, 19, cha[2])
    put_px(px, w, h, 24, 19, cha[1])
    put_px(px, w, h, 23, 20, cha[4])
    put_px(px, w, h, 24, 20, cha[2])
    # Heavy rounded clapper ball (x=21..26, y=21..25)
    for cy_p in range(21, 26):
        for cx_p in range(21, 27):
            ddx = (cx_p - 23.3) / 2.6
            ddy = (cy_p - 23.1) / 2.2
            d2 = ddx * ddx + ddy * ddy
            if d2 <= 1.0:
                if d2 > 0.72:
                    put_px(px, w, h, cx_p, cy_p, cha[0])
                else:
                    l_c = -0.6 * ddx - 0.6 * ddy + 0.5
                    if l_c > 0.75:
                        c = cha[7]
                    elif l_c > 0.52:
                        c = cha[6]
                    elif l_c > 0.28:
                        c = cha[5]
                    elif l_c > 0.05:
                        c = cha[4]
                    else:
                        c = cha[2]
                    put_px(px, w, h, cx_p, cy_p, c)

    # Hemp rope lashings securing the bell waist to the sled chocks
    for step in range(18):
        t = step / 17.0
        # Left lashing strap
        lx = int(round(11 + 5.0 * t))
        ly = int(round(17 - 6.0 * math.sin(t * 1.35)))
        put_px(px, w, h, lx, ly - 1, straw[0])
        put_px(px, w, h, lx, ly, straw[4] if step % 2 == 0 else straw[3])
        put_px(px, w, h, lx, ly + 1, straw[1])
        # Right lashing strap
        rx = int(round(36 - 5.0 * t))
        ry = int(round(17 - 6.0 * math.sin(t * 1.35)))
        put_px(px, w, h, rx, ry - 1, straw[0])
        put_px(px, w, h, rx, ry, straw[3] if step % 2 == 0 else straw[2])
        put_px(px, w, h, rx, ry + 1, straw[0])

    # 4. Two upturned front sled runners framing the bell's dark mouth (x=4..11 and x=36..43)
    def draw_upturned_runner(x0, is_left):
        # x0 is 4 for left runner (x=4..11), 36 for right runner (x=36..43)
        # Raised scrolled horn tip at y=15..18 rising above the deck rail
        hline(px, w, h, x0 + 2, x0 + 5, 15, wood[0])
        for y in range(16, 29):
            indent = 1 if y in (16, 27, 28) else 0
            xa = x0 + indent
            xb = x0 + 7 - indent
            put_px(px, w, h, xa, y, wood[0])
            put_px(px, w, h, xb, y, wood[0])
            for x in range(xa + 1, xb):
                rel = x - x0
                # Central steel runner shoe / shield strip (rel in 3, 4)
                if rel in (3, 4):
                    if y == 16:
                        c = cedar[5] if is_left else wood[5]
                    elif y in (17, 18):
                        c = steel[6] if (rel == 3 and is_left) else steel[5]
                    elif y in (19, 20):
                        c = steel[5] if rel == 3 else steel[4]
                    elif y in (21, 22):
                        c = steel[4] if rel == 3 else steel[3]
                    elif y in (23, 24):
                        c = steel[3] if rel == 3 else steel[2]
                    elif y in (25, 26):
                        c = steel[2] if rel == 3 else steel[1]
                    else:
                        c = steel[1]
                else:
                    # Wooden upturned runner cheeks
                    if y in (16, 17):
                        c = cedar[5] if (rel <= 2 and is_left) else (wood[5] if rel <= 2 else wood[4])
                    elif y == 18:
                        c = wood[1] if rel in (1, 6) else (wood[5] if rel <= 2 else wood[3])
                    elif y == 21:
                        # Bolted horizontal steel shield band across runner prow
                        c = steel[5] if rel <= 2 else steel[3]
                    else:
                        if rel <= 2:
                            c = wood[5] if (is_left and y < 23) else (wood[4] if y < 25 else wood[3])
                        else:
                            c = wood[3] if (is_left and y < 23) else (wood[2] if y < 25 else wood[1])
                put_px(px, w, h, x, y, c)
        hline(px, w, h, x0 + 2, x0 + 5, 29, steel[0])
        # Steel rivets on cross-band
        put_px(px, w, h, x0 + 2, 21, steel[6] if is_left else steel[5])
        put_px(px, w, h, x0 + 5, 21, steel[2])

    draw_upturned_runner(4, True)
    draw_upturned_runner(36, False)

    return img


def draw_knotted_rope_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow at the base of the rope ball & two splayed ends
    for y in range(26, 31):
        for x in range(2, 30):
            d_mid = ((x - 15.5) / 9.8) ** 2 + ((y - 27.8) / 2.3) ** 2
            d_l = ((x - 5.2) / 3.8) ** 2 + ((y - 28.2) / 1.8) ** 2
            d_r = ((x - 25.8) / 3.8) ** 2 + ((y - 28.2) / 1.8) ** 2
            d_min = min(d_mid, d_l, d_r)
            if d_min <= 1.0:
                put_px(px, w, h, x, y, ink[0] if d_min < 0.62 else asphalt[0])

    # 2. Squat interwoven rope ball (x=4..27, y=11..27) + two splayed blunt rope ends
    # Dark interior core so crevices between thick crossing coils are rich & opaque
    for y in range(12, 27):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 19.6) / 6.9
            if dx * dx + dy * dy <= 1.0:
                put_px(px, w, h, x, y, straw[0] if (dx * dx + dy * dy > 0.82) else straw[1])

    # Define interwoven thick rope courses (3 '/' strands, 3 '\' strands, outer turnarounds, 2 splayed ends)
    segments = {
        "B_UL": sample_quad_bezier((9.5, 13.4), (4.6, 15.0), (6.5, 16.5)),
        "B_UR": sample_quad_bezier((21.5, 13.4), (26.4, 15.0), (24.5, 16.5)),
        "B_ML": sample_quad_bezier((6.2, 17.0), (4.2, 19.6), (6.2, 22.2)),
        "B_MR": sample_quad_bezier((24.8, 17.0), (26.8, 19.6), (24.8, 22.2)),
        "B_LL": sample_quad_bezier((6.5, 22.0), (4.8, 24.4), (9.8, 25.4)),
        "B_LR": sample_quad_bezier((24.5, 22.0), (26.2, 24.4), (21.2, 25.4)),
        "U0": sample_quad_bezier((5.6, 17.6), (10.8, 14.8), (17.2, 12.8)),
        "U1": sample_quad_bezier((6.2, 23.0), (15.5, 19.2), (24.8, 15.2)),
        "U2": sample_quad_bezier((13.0, 25.8), (20.2, 23.2), (25.4, 19.8)),
        "D0": sample_quad_bezier((13.8, 12.8), (20.2, 14.8), (25.4, 17.6)),
        "D1": sample_quad_bezier((6.2, 15.2), (15.5, 19.2), (24.8, 23.0)),
        "D2": sample_quad_bezier((5.6, 19.8), (10.8, 23.2), (18.0, 25.8)),
        "END_L": sample_quad_bezier((10.2, 24.8), (6.6, 25.8), (3.6, 26.5)),
        "END_R": sample_quad_bezier((20.8, 24.8), (24.4, 25.8), (27.4, 26.5)),
    }

    base_order = [
        "B_UL", "B_UR", "B_ML", "B_MR", "B_LL", "B_LR",
        "U0", "D0", "U1", "D1", "U2", "D2", "END_L", "END_R",
    ]
    rank = {name: idx for idx, name in enumerate(base_order)}

    # Explicit alternating over/under crossings for genuine basket/Turk's-head weave
    over_pairs = {
        ("U0", "D0"),
        ("D1", "U0"),
        ("D0", "U1"),
        ("U1", "D1"),
        ("D2", "U1"),
        ("D1", "U2"),
        ("U2", "D2"),
        ("END_L", "B_LL"),
        ("END_L", "D2"),
        ("END_R", "B_LR"),
        ("END_R", "U2"),
    }

    def beats(a, b):
        if (a, b) in over_pairs:
            return True
        if (b, a) in over_pairs:
            return False
        return rank[a] > rank[b]

    rope_rad = 2.38
    rope_hits = {}
    for y in range(11, 30):
        for x in range(1, 31):
            hits = []
            for name, pts in segments.items():
                d, along, side = dist_to_polyline(x, y, pts)
                if d <= rope_rad:
                    hits.append((name, d, along, side))
            if hits:
                # Pick top-most strand according to over/under weave rules
                top = hits[0]
                for cand in hits[1:]:
                    if beats(cand[0], top[0]):
                        top = cand
                rope_hits[(x, y)] = (top, len(hits) > 1)

    for (x, y), (top, has_under) in rope_hits.items():
        name, d, along, side = top
        # Outer silhouette outline of the rope assembly
        is_sil_edge = any((x + ox, y + oy) not in rope_hits for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_sil_edge or (has_under and d >= 1.82):
            put_px(px, w, h, x, y, straw[0])
            continue

        # Whipping twine binding collar near each blunt splayed rope end
        if name == "END_L" and 4.3 <= along <= 5.7:
            put_px(px, w, h, x, y, cha[5] if side < 0 else cha[2])
            continue
        if name == "END_R" and 4.3 <= along <= 5.7:
            put_px(px, w, h, x, y, cha[4] if side > 0 else cha[1])
            continue

        # Global 3D squat-sphere lighting + cylindrical strand roundness + 3-ply rope twist
        bx = (x - 15.5) / 11.5
        by = (y - 19.5) / 8.0
        bz = math.sqrt(max(0.05, 1.0 - min(0.95, bx * bx + by * by)))
        sphere_light = -0.55 * bx - 0.50 * by + 0.48 * bz

        tube_norm = side / rope_rad
        tube_crown = math.sqrt(max(0.0, 1.0 - min(1.0, tube_norm * tube_norm)))
        ply_ripple = 0.13 * math.sin(along * 1.95 + side * 1.35)

        val = 0.58 * sphere_light + 0.38 * tube_crown + ply_ripple

        # Overhanging wooden seat casts shadow onto top of rope ball (y <= 15)
        seat_sh_d = ((x - 15.8) / 10.6) ** 2 + ((y - 11.4) / 4.3) ** 2
        if seat_sh_d <= 1.0:
            val -= 0.34

        if d >= 1.62:
            val -= 0.18

        if val > 0.74:
            col = straw[5]
        elif val > 0.54:
            col = straw[4]
        elif val > 0.33:
            col = straw[3]
        elif val > 0.12:
            col = straw[2]
        else:
            col = straw[1]
        put_px(px, w, h, x, y, col)

    # Crisp blunt cut circular end-faces on the two splayed rope ends
    # Left blunt cut face at (3.2, 26.5)
    for y in range(24, 29):
        for x in range(2, 6):
            dx = (x - 3.3) / 1.55
            dy = (y - 26.4) / 2.05
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.56:
                    put_px(px, w, h, x, y, straw[0])
                else:
                    put_px(px, w, h, x, y, cream[4] if (x + y) % 2 == 0 else straw[4])

    # Right blunt cut face at (27.7, 26.5)
    for y in range(24, 29):
        for x in range(26, 30):
            dx = (x - 27.7) / 1.55
            dy = (y - 26.4) / 2.05
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.56:
                    put_px(px, w, h, x, y, straw[0])
                else:
                    put_px(px, w, h, x, y, straw[3] if (x + y) % 2 == 0 else straw[2])

    # 3. Round wooden seat resting on top (x=5..26, y=2..14) in 3/4 top-down view
    seat_mask = {}
    cx_s, cy_top, cy_bot = 15.5, 6.8, 9.6
    rx_s, ry_s = 10.5, 4.5

    for y in range(2, 15):
        for x in range(5, 27):
            dx = (x - cx_s) / rx_s
            dy_t = (y - cy_top) / ry_s
            dy_b = (y - cy_bot) / ry_s
            in_top = (dx * dx + dy_t * dy_t) <= 1.0
            in_cyl = (abs(dx) <= 1.0) and (cy_top <= y <= cy_bot + ry_s * math.sqrt(max(0.0, 1.0 - dx * dx)))
            in_bot = (dx * dx + dy_b * dy_b) <= 1.0
            if in_top or in_cyl or in_bot:
                seat_mask[(x, y)] = (in_top, dx, dy_t)

    for (x, y), (in_top, dx, dy_t) in seat_mask.items():
        is_edge = any((x + ox, y + oy) not in seat_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(px, w, h, x, y, wood[0])
            continue

        if in_top:
            r2 = dx * dx + dy_t * dy_t
            # Front bevel rim transition between top disc and vertical front edge
            if dy_t > 0.0 and r2 > 0.78:
                col = cedar[5] if dx < -0.15 else (wood[6] if dx < 0.25 else wood[4])
            else:
                # Top plane shading + subtle curved wood grain planks
                light = -0.45 * dx - 0.42 * dy_t + 0.50
                plank_seam = y in (5, 8) and abs(dx) < 0.78
                grain = math.sin(y * 1.9 + dx * 3.2) * 0.06
                v = light + grain - (0.09 if plank_seam else 0.0)
                if v > 0.74:
                    col = cedar[5]
                elif v > 0.60:
                    col = wood[6]
                elif v > 0.40:
                    col = wood[5]
                elif v > 0.22:
                    col = wood[4]
                else:
                    col = wood[3]
            put_px(px, w, h, x, y, col)
        else:
            # Vertical front cylinder rim of the round wooden seat
            if dx < -0.52:
                col = wood[5]
            elif dx < -0.10:
                col = wood[4]
            elif dx < 0.32:
                col = wood[3]
            elif dx < 0.68:
                col = wood[2]
            else:
                col = wood[1]
            # Subtle vertical end-grain ticks
            if x % 4 == 0 and col != wood[1]:
                idx = wood.index(col)
                col = wood[max(1, idx - 1)]
            put_px(px, w, h, x, y, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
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
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-collapsed-guard-stool", (32, 16), draw_collapsed_guard_stool()),
        ("fa-bell-metal-shield-sled", (48, 32), draw_bell_metal_shield_sled()),
        ("fa-knotted-rope-seat", (32, 32), draw_knotted_rope_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()