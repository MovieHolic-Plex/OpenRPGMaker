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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: invalid palette RGB {(r, g, b)} at ({x}, {y})")


def draw_dwarven_beard_washstand():
    """32x48 stone pedestal washstand with round water basin, folded towel on left, comb on hook on right."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    st = PAL["stone"]
    gl = PAL["glass"]
    wh = PAL["white"]
    bl = PAL["blue"]
    sl = PAL["steel"]
    wd = PAL["wood"]
    fw = PAL["floorwood"]
    pv = PAL["pavement"]
    ap = PAL["asphalt"]

    # 1. Soft ground contact shadow (opaque dark ramp shades)
    for y in range(41, 47):
        for x in range(4, 29):
            dx = (x - 16.2) / 11.8
            dy = (y - 43.8) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, ap[0] if d < 0.58 else pv[0])

    # 2. Stepped carved stone pedestal base (y=34..44)
    # Lower octagonal plinth top plane (y=37..39)
    hline(img, 7, 24, 37, st[0])
    hline(img, 8, 15, 37, st[5])
    hline(img, 16, 23, 37, st[4])

    put_px(img, 6, 38, st[0])
    hline(img, 7, 13, 38, st[6])
    hline(img, 14, 19, 38, st[5])
    hline(img, 20, 24, 38, st[4])
    put_px(img, 25, 38, st[0])

    put_px(img, 5, 39, st[0])
    hline(img, 6, 12, 39, st[6])
    hline(img, 13, 18, 39, st[5])
    hline(img, 19, 23, 39, st[3])
    hline(img, 24, 25, 39, st[2])
    put_px(img, 26, 39, st[0])

    # Lower plinth front carved stone blocks (y=40..43)
    for y in range(40, 44):
        x_min, x_max = (5, 26) if y < 43 else (6, 25)
        put_px(img, x_min, y, st[0])
        put_px(img, x_max, y, st[0])
        for x in range(x_min + 1, x_max):
            if x <= 10:
                c = st[5] if x <= 8 else st[4]
            elif x == 11:
                c = st[2] if y <= 41 else st[1]
            elif x <= 19:
                c = st[4] if x <= 15 else st[3]
            elif x == 20:
                c = st[1]
            else:
                c = st[2] if x <= 23 else st[1]
            put_px(img, x, y, c)

    # Dwarven carved recess panel on center plinth block
    hline(img, 14, 17, 41, st[2])
    put_px(img, 14, 42, st[2])
    hline(img, 15, 17, 42, st[4])
    put_px(img, 17, 41, st[1])

    # Bottom outline of plinth
    hline(img, 7, 24, 44, st[0])

    # Upper base collar (y=34..37)
    hline(img, 9, 22, 34, st[0])
    hline(img, 10, 15, 34, st[5])
    hline(img, 16, 21, 34, st[4])

    put_px(img, 8, 35, st[0])
    hline(img, 9, 13, 35, st[6])
    hline(img, 14, 17, 35, st[5])
    hline(img, 18, 22, 35, st[3])
    put_px(img, 23, 35, st[0])

    put_px(img, 8, 36, st[0])
    hline(img, 9, 13, 36, st[4])
    hline(img, 14, 18, 36, st[3])
    hline(img, 19, 21, 36, st[2])
    put_px(img, 22, 36, st[1])
    put_px(img, 23, 36, st[0])

    hline(img, 9, 15, 37, st[2])
    hline(img, 16, 22, 37, st[1])
    put_px(img, 8, 37, st[0])
    put_px(img, 23, 37, st[0])

    # 3. Stone pillar shaft (x=10..21, y=21..34)
    col_shades = [st[0], st[3], st[5], st[5], st[4], st[4], st[3], st[3], st[2], st[1], st[1], st[0]]
    for y in range(21, 35):
        for i, x in enumerate(range(10, 22)):
            c = col_shades[i]
            if i == 2 and y in (25, 26, 30, 31, 32):
                c = st[6]
            if y in (21, 22) and 0 < i < 11:
                c = st[1] if i < 6 else st[0]
            elif y == 23 and 0 < i < 11:
                c = st[2] if i < 5 else st[1]
            elif y == 29 and 0 < i < 11:
                # Subtle cast shadow below middle collar band
                idx = max(1, st.index(c) - 1)
                c = st[idx]
            put_px(img, x, y, c)

    # Carved mid-pillar stone band (y=27..28, x=9..22)
    put_px(img, 9, 27, st[0])
    hline(img, 10, 13, 27, st[6])
    hline(img, 14, 17, 27, st[5])
    hline(img, 18, 20, 27, st[3])
    put_px(img, 21, 27, st[2])
    put_px(img, 22, 27, st[0])

    put_px(img, 9, 28, st[0])
    hline(img, 10, 13, 28, st[4])
    hline(img, 14, 17, 28, st[3])
    hline(img, 18, 20, 28, st[2])
    put_px(img, 21, 28, st[1])
    put_px(img, 22, 28, st[0])

    # 4. Round stone water basin (y=2..20)
    # Bowl exterior underside (y=9..20)
    bowl_spans = {
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (4, 27),
        14: (4, 27),
        15: (5, 26),
        16: (5, 26),
        17: (6, 25),
        18: (7, 24),
        19: (8, 23),
        20: (9, 22),
    }
    for y, (x1, x2) in bowl_spans.items():
        hw = max(1.0, (x2 - x1) / 2.0)
        cx_row = (x1 + x2) / 2.0
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or (y == 20 and (x <= 10 or x >= 21)):
                put_px(img, x, y, st[0])
                continue
            # Also ensure outline continuity when row below narrows
            if y < 20:
                nx1, nx2 = bowl_spans[y + 1]
                if x < nx1 or x > nx2:
                    put_px(img, x, y, st[0])
                    continue

            nx = (x - cx_row) / hw
            ny = (y - 9.0) / 11.0
            # Lighting from top-left
            light = -0.65 * nx - 0.45 * ny + 0.35
            if nx < -0.78:
                light -= 0.25  # Wrap cylinder edge on far left
            if light > 0.62:
                c = st[6]
            elif light > 0.38:
                c = st[5]
            elif light > 0.14:
                c = st[4]
            elif light > -0.10:
                c = st[3]
            elif light > -0.34:
                c = st[2]
            else:
                c = st[1]

            # Carved horizontal rim groove & stone block seam texture
            if y == 15 and x1 + 1 < x < x2 - 1:
                idx = max(1, st.index(c) - 1)
                c = st[idx]
            elif y in (12, 13, 14) and x in (11, 19):
                idx = max(1, st.index(c) - 1)
                c = st[idx]

            put_px(img, x, y, c)

    # Top plane of thick round stone rim (3/4 ellipse centered at 15.5, 8.5)
    cx, cy = 15.5, 8.5
    rx_out, ry_out = 12.6, 6.2
    rx_in, ry_in = 9.2, 4.1
    for y in range(2, 16):
        for x in range(2, 30):
            dx = x - cx
            dy = y - cy
            d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
            if d_out <= 1.0:
                # Check if outer 1px perimeter of the top rim ellipse
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox) - cx
                    ndy = (y + oy) - cy
                    if (ndx / rx_out) ** 2 + (ndy / ry_out) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    # Top/back/sides get crisp outline; front lip blends as bright bevel over dark line
                    if y <= 10 or x <= 4 or x >= 27:
                        put_px(img, x, y, st[0])
                    else:
                        put_px(img, x, y, st[2] if x > 18 else st[3])
                else:
                    # Flat carved stone top plane lit from top-left
                    ang_light = (-dx / rx_out) * 0.55 + (-dy / ry_out) * 0.45
                    if ang_light > 0.22:
                        c = st[6]
                    elif ang_light > -0.22:
                        c = st[5]
                    else:
                        c = st[4]
                    # Subtle radial carved stone joints on rim
                    if (x == 15 and y in (3, 13)) or (y == 8 and x in (4, 26)):
                        c = st[3]
                    put_px(img, x, y, c)

    # Inner basin wall & water pool
    for y in range(4, 14):
        for x in range(6, 26):
            dx = x - cx
            dy = y - cy
            d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2
            if d_in <= 1.0:
                # Check inner rim lip
                is_inner_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox) - cx
                    ndy = (y + oy) - cy
                    if (ndx / rx_in) ** 2 + (ndy / ry_in) ** 2 > 1.0:
                        is_inner_edge = True
                        break
                if is_inner_edge:
                    put_px(img, x, y, st[1] if (dx + dy * 1.5 < 1.0) else st[2])
                else:
                    # 1px inner vertical back stone wall before water level
                    ndy_up = (y - 1) - cy
                    if (dx / rx_in) ** 2 + (ndy_up / ry_in) ** 2 > 0.84 and y <= 6:
                        put_px(img, x, y, st[1] if x < 16 else st[2])
                    else:
                        # Clear water shaded with depth & refraction
                        w_val = (dx / rx_in) * 0.45 + (dy / ry_in) * 0.65
                        if w_val < -0.35:
                            wc = gl[1]
                        elif w_val < -0.05:
                            wc = gl[2]
                        elif w_val < 0.25:
                            wc = gl[3]
                        elif w_val < 0.52:
                            wc = gl[4]
                        else:
                            wc = gl[5]
                        put_px(img, x, y, wc)

    # Crisp water surface ripples & top-left specular glints
    for px, py in ((10, 7), (11, 7), (12, 6), (13, 6)):
        put_px(img, px, py, gl[6])
    for px, py in ((14, 6), (17, 10), (18, 10), (19, 9), (12, 9), (13, 10)):
        put_px(img, px, py, gl[5])
    put_px(img, 16, 8, gl[6])

    # 5. Folded linen towel draped neatly over the LEFT rim (x=1..7, y=8..23)
    # Cast shadow from towel onto left side of stone bowl
    for y in range(11, 20):
        bx1, _ = bowl_spans[y]
        if 8 >= bx1:
            put_px(img, 8, y, st[1] if y < 16 else st[0])

    # Top folded section resting across the left stone rim (y=8..11, x=2..7)
    hline(img, 3, 6, 8, wh[0])
    put_px(img, 2, 9, wh[0])
    hline(img, 3, 5, 9, wh[6])
    put_px(img, 6, 9, wh[5])
    put_px(img, 7, 9, wh[0])

    put_px(img, 2, 10, wh[0])
    hline(img, 3, 5, 10, wh[6])
    put_px(img, 6, 10, wh[4])
    put_px(img, 7, 10, wh[0])

    # Hanging folded towel front panel (x=1..7, y=11..23)
    put_px(img, 1, 11, wh[0])
    hline(img, 2, 4, 11, wh[5])
    hline(img, 5, 6, 11, wh[4])
    put_px(img, 7, 11, wh[0])

    for y in range(12, 22):
        put_px(img, 1, y, wh[0])
        put_px(img, 7, y, wh[0])
        if y in (18, 19):
            # Decorative blue woven towel stripe
            put_px(img, 2, y, bl[4])
            put_px(img, 3, y, bl[4] if y == 18 else bl[3])
            put_px(img, 4, y, bl[2])
            put_px(img, 5, y, bl[3])
            put_px(img, 6, y, bl[3] if y == 18 else bl[2])
        else:
            put_px(img, 2, y, wh[6])
            put_px(img, 3, y, wh[5])
            put_px(img, 4, y, wh[3])  # Soft vertical fold crease
            put_px(img, 5, y, wh[5])
            put_px(img, 6, y, wh[4])

    # Layered lower towel hem & second inner fold peeking below
    put_px(img, 1, 21, wh[0])
    hline(img, 2, 6, 21, wh[0])
    put_px(img, 2, 22, wh[0])
    hline(img, 3, 5, 22, wh[3])
    put_px(img, 6, 22, wh[2])
    put_px(img, 7, 22, wh[0])
    hline(img, 3, 6, 23, wh[0])

    # 6. Forged iron hook & wooden grooming comb hanging on the RIGHT side (x=24..30, y=16..30)
    # Iron mounting bracket & hook on right flank of basin
    put_px(img, 26, 16, sl[1])
    put_px(img, 26, 17, sl[3])
    put_px(img, 27, 17, sl[2])
    put_px(img, 28, 18, sl[4])
    put_px(img, 28, 17, sl[6])  # Upward hook tip glint

    # Top hanging tab of wooden comb hooking onto (28, 18)
    put_px(img, 27, 18, wd[0])
    put_px(img, 29, 18, wd[0])
    put_px(img, 27, 19, wd[0])
    put_px(img, 28, 19, fw[4])
    put_px(img, 29, 19, fw[3])
    put_px(img, 30, 19, wd[0])

    # Comb top shoulder & bottom guard outlines
    hline(img, 25, 29, 20, wd[0])
    put_px(img, 28, 20, fw[4])
    put_px(img, 29, 20, fw[3])
    put_px(img, 30, 20, wd[0])

    # Comb vertical spine (x=27..30) and 5 horizontal teeth (y=21, 23, 25, 27, 29) with 1px air gaps
    for y in range(21, 30):
        put_px(img, 30, y, wd[0])
        put_px(img, 29, y, fw[3] if y < 28 else fw[2])
        put_px(img, 28, y, fw[5] if y < 26 else fw[4])
        if y in (21, 23, 25, 27, 29):
            # Tooth pointing left into open transparent air
            put_px(img, 24, y, wd[0] if y in (21, 29) else fw[1])
            put_px(img, 25, y, fw[5] if y < 29 else fw[4])
            put_px(img, 26, y, fw[5] if y < 27 else fw[4])
            put_px(img, 27, y, fw[4] if y < 29 else fw[3])
        else:
            # 1px transparent gap between teeth (x=24..26 stays transparent), dark notch base at x=27
            put_px(img, 27, y, wd[0])

    hline(img, 25, 29, 30, wd[0])

    return img


def draw_giants_chalk_slate():
    """32x16 leaning black slate chalkboard in thick wooden frame, chalk scribbles, felt eraser & chalk stick on ledge."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    ap = PAL["asphalt"]
    kr = PAL["kuro"]
    wh = PAL["white"]
    br = PAL["brick"]
    sl = PAL["steel"]
    pv = PAL["pavement"]

    # 1. Ground contact shadow (y=14..15)
    hline(img, 2, 3, 15, pv[0])
    hline(img, 4, 28, 15, ap[0])
    hline(img, 29, 30, 15, pv[0])
    put_px(img, 30, 14, pv[0])

    # 2. Rear darkwood easel brace peeking on the right to show leaning upright posture (x=29..30, y=5..13)
    for y in range(5, 14):
        put_px(img, 30, y, dw[0])
        if y < 13:
            put_px(img, 29, y, dw[3] if y < 9 else dw[2])
        else:
            put_px(img, 29, y, dw[0])

    # 3. Thick oak top beam in 3/4 top-down perspective (y=0..3, x=2..29)
    hline(img, 4, 27, 0, wd[0])

    # Top horizontal plane of frame (y=1..2)
    put_px(img, 3, 1, wd[0])
    hline(img, 4, 15, 1, cd[5])
    hline(img, 16, 24, 1, wd[6])
    hline(img, 25, 27, 1, wd[5])
    put_px(img, 28, 1, wd[0])

    put_px(img, 2, 2, wd[0])
    put_px(img, 3, 2, wd[6])
    hline(img, 4, 7, 2, cd[6])  # Top-left corner specular bevel
    hline(img, 8, 16, 2, wd[6])
    hline(img, 17, 24, 2, wd[5])
    hline(img, 25, 27, 2, wd[4])
    put_px(img, 28, 2, wd[0])

    # Front vertical face of top timber rail (y=3)
    put_px(img, 2, 3, wd[0])
    put_px(img, 3, 3, wd[5])
    put_px(img, 4, 3, wd[6])
    hline(img, 5, 13, 3, wd[4])
    hline(img, 14, 21, 3, wd[3])
    hline(img, 22, 25, 3, wd[2])
    put_px(img, 10, 3, wd[2])  # Subtle wood grain knot
    put_px(img, 11, 3, wd[2])
    put_px(img, 26, 3, wd[4])
    put_px(img, 27, 3, wd[3])
    put_px(img, 28, 3, wd[1])  # Visible right side thickness of frame
    put_px(img, 29, 3, wd[0])

    # Left & right vertical wooden stiles (y=4..10)
    for y in range(4, 11):
        # Left stile (x=2..4)
        put_px(img, 2, y, wd[0])
        put_px(img, 3, y, cd[5] if y <= 6 else wd[6])
        put_px(img, 4, y, wd[4] if y <= 7 else wd[3])
        # Right stile with lit inner bevel & shaded right side thickness (x=26..29)
        put_px(img, 26, y, wd[5] if y <= 7 else wd[4])
        put_px(img, 27, y, wd[3] if y <= 7 else wd[2])
        put_px(img, 28, y, wd[1])
        put_px(img, 29, y, wd[0])

    # 4. Recessed black slate board surface (x=5..25, y=4..10)
    for y in range(4, 11):
        for x in range(5, 26):
            if y == 4 or x == 5:
                c = kr[0]  # Cast shadow under frame overhang
            else:
                if x + y <= 15:
                    c = ap[2]
                elif x + y >= 28:
                    c = ap[0]
                else:
                    c = ap[1]
            put_px(img, x, y, c)

    # Top-left slate sheen & faint chalk smudge texture
    for px, py in ((6, 5), (7, 5), (8, 5), (6, 6), (13, 6), (18, 8)):
        put_px(img, px, py, ap[3])

    # White chalk scribbles on the black slate:
    # Left: Giant's crossed tally marks (x=6..12, y=5..8)
    for tx in (7, 9, 11):
        put_px(img, tx, 5, wh[5])
        put_px(img, tx, 6, wh[6])
        put_px(img, tx, 7, wh[5])
        put_px(img, tx, 8, wh[3])
    for px, py, sh in ((6, 7, wh[4]), (8, 7, wh[6]), (10, 6, wh[6]), (12, 5, wh[5])):
        put_px(img, px, py, sh)

    # Right: Chalk wave scribble, underline dash & 'X' mark (x=15..24, y=5..8)
    wave_pts = [
        (15, 6, wh[4]),
        (16, 5, wh[6]),
        (17, 5, wh[5]),
        (18, 6, wh[6]),
        (19, 6, wh[4]),
        (20, 5, wh[6]),
        (21, 5, wh[3]),
        (16, 8, wh[5]),
        (17, 8, wh[6]),
        (18, 8, wh[3]),
        (22, 6, wh[5]),
        (24, 6, wh[4]),
        (23, 7, wh[6]),
        (22, 8, wh[4]),
        (24, 8, wh[5]),
    ]
    for px, py, sh in wave_pts:
        put_px(img, px, py, sh)

    # 5. Forward-projecting wooden chalk ledge / tray (x=1..29, y=11..14)
    # Ledge top plane (y=11..12)
    put_px(img, 1, 11, wd[0])
    hline(img, 2, 14, 11, wd[6])
    hline(img, 15, 25, 11, wd[5])
    hline(img, 26, 27, 11, wd[4])
    put_px(img, 28, 11, wd[2])
    put_px(img, 29, 11, wd[0])

    put_px(img, 1, 12, wd[0])
    hline(img, 2, 13, 12, cd[5])
    hline(img, 14, 23, 12, wd[6])
    hline(img, 24, 27, 12, wd[4])
    put_px(img, 28, 12, wd[2])
    put_px(img, 29, 12, wd[0])

    # Ledge front vertical apron (y=13) & bottom wood outline (y=14)
    put_px(img, 1, 13, wd[0])
    hline(img, 2, 11, 13, wd[4])
    hline(img, 12, 21, 13, wd[3])
    hline(img, 22, 26, 13, wd[2])
    hline(img, 27, 28, 13, wd[1])
    put_px(img, 29, 13, wd[0])

    hline(img, 2, 28, 14, wd[0])

    # 6. Blocky felt eraser resting on the left-center ledge (x=7..13, y=9..12)
    # Warm lacquered-wood handle top plane & front grip (y=9..10)
    put_px(img, 7, 9, br[1])
    hline(img, 8, 9, 9, br[6])
    hline(img, 10, 11, 9, br[5])
    put_px(img, 12, 9, br[4])
    put_px(img, 13, 9, br[0])

    put_px(img, 7, 10, br[0])
    hline(img, 8, 9, 10, br[4])
    hline(img, 10, 11, 10, br[3])
    put_px(img, 12, 10, br[2])
    put_px(img, 13, 10, br[0])

    # Grey wool felt pad with white chalk-dusted bottom edge (y=11..12)
    put_px(img, 7, 11, sl[0])
    put_px(img, 8, 11, sl[4])
    put_px(img, 9, 11, sl[3])
    put_px(img, 10, 11, sl[4])
    put_px(img, 11, 11, sl[2])
    put_px(img, 12, 11, sl[1])
    put_px(img, 13, 11, sl[0])

    put_px(img, 7, 12, sl[0])
    put_px(img, 8, 12, wh[5])
    put_px(img, 9, 12, wh[4])
    put_px(img, 10, 12, wh[5])
    put_px(img, 11, 12, wh[3])
    put_px(img, 12, 12, sl[2])
    put_px(img, 13, 12, wd[1])  # Contact shadow on ledge
    put_px(img, 14, 12, wd[3])

    # 7. White chalk stick & small broken chalk piece on the right ledge (x=16..26, y=11..12)
    put_px(img, 16, 11, wh[0])
    hline(img, 17, 19, 11, wh[6])
    put_px(img, 20, 11, wh[5])
    put_px(img, 21, 11, wh[4])
    put_px(img, 22, 11, wh[2])
    put_px(img, 23, 11, wh[0])
    hline(img, 17, 22, 12, wd[2])  # Crisp contact shadow beneath chalk stick

    # Small chalk nub
    put_px(img, 25, 11, wh[6])
    put_px(img, 26, 11, wh[3])
    hline(img, 25, 26, 12, wd[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-beard-washstand", (32, 48), draw_dwarven_beard_washstand()),
        ("fa-giants-chalk-slate", (32, 16), draw_giants_chalk_slate()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()