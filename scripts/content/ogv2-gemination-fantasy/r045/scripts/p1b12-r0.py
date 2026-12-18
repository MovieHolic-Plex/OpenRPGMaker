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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x},{y})")


def draw_heel_of_bread_doorstop():
    """16x16 px: Single wedge of painted stone resembling the heel of a brown loaf,
    with a domed crust, a flat cream cut face and a square resting base."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    w = PAL["wood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    cr = PAL["cream"]
    st = PAL["stone"]
    ink = PAL["ink"]

    # Explicit pixel map for 16x16 precision
    tokens = {
        ".": None,
        # Crust outline & brown loaf dome
        "o": w[0],
        "1": w[1],
        "2": w[2],
        "3": w[3],
        "4": w[4],
        "5": w[5],
        "f": fw[4],
        "h": cd[5],
        "H": cd[6],
        # Flat cream cut face (wedge front)
        "c": cr[1],
        "p": cr[2],
        "d": cr[3],
        "m": cr[4],
        "l": cr[5],
        "L": cr[6],
        # Painted stone base rim & chipped paint spot
        "s": st[0],
        "a": st[1],
        "b": st[3],
        "g": st[4],
        "G": st[5],
        # Contact shadow
        "x": ink[0],
        "y": ink[1],
    }

    grid = [
        "................",  # 0
        ".....oooooo.....",  # 1: top outline of domed crust
        "...oohhHf55oo...",  # 2: top-left lit domed crust
        "..ohHHff55433o..",  # 3: broad domed top plane
        ".o5ff555443322o.",  # 4: loaf dome overhang
        ".o443333332221o.",  # 5: upper crust ridge above wedge cut face
        ".o43pLLLlllp21o.",  # 6: crust rim framing top of flat cream cut face
        "..o4LLLdlllm2o..",  # 7: flat cream cut face with crumb pores
        "..o4llmlmplm2o..",  # 8: sloped wedge cut face
        "..o3lpmdmmdd1o..",  # 9: mid-lower cream cut face
        "..o3mmmlpdpd1o..",  # 10: lower cream face + pores
        "..o2mmGgbddp1o..",  # 11: tiny chipped stone paint spot near door-bump toe
        "..s2ppbbcccc1s..",  # 12: cut face meeting square resting base
        "..sgggbbbaa11sx.",  # 13: flat square stone resting base + right shadow
        "...yxxxxxxxxxy..",  # 14: soft opaque contact shadow
        "................",  # 15
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = tokens[ch]
            if col is not None:
                put(img, x, y, col)

    return img


def draw_tankard_wash_tub():
    """32x32 px: Blue half-tub holding one oversized pewter tankard tipped sideways,
    with its hollow mouth facing forward and its loop handle hooked over the rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    bl = PAL["blue"]
    nv = PAL["navy"]
    st = PAL["steel"]
    ib = PAL["ibushi"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the tub
    for y in range(24, 31):
        for x in range(3, 29):
            dx = (x - 15.2) / 12.0
            dy = (y - 27.2) / 3.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, ink[0] if d2 < 0.72 else ink[1])

    # 2. Blue half-tub exterior (swept coopered truncated cone in 3/4 view)
    cx_tub = 14.5
    cy_top, rx_top, ry_top = 13.5, 12.5, 5.5
    cy_bot, rx_bot, ry_bot = 25.5, 10.3, 3.5

    tub_mask = {}
    for y in range(7, 30):
        for x in range(1, 30):
            best_t = None
            best_nx = 0.0
            # Sweep cross-section ellipses from top (t=0) to flat bottom (t=1)
            for step in range(51):
                t = step / 50.0
                cy = cy_top + (cy_bot - cy_top) * t
                rx = rx_top + (rx_bot - rx_top) * t
                ry = ry_top + (ry_bot - ry_top) * t
                nx = (x - cx_tub) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    if best_t is None or t > best_t:
                        best_t = t
                        best_nx = nx
            if best_t is not None:
                tub_mask[(x, y)] = (best_t, best_nx)

    # Color exterior staves & iron hoops
    for (x, y), (t, nx) in tub_mask.items():
        # Check if on outer boundary of tub silhouette
        is_edge = any(
            (x + dx, y + dy) not in tub_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        in_top_ellipse = (
            ((x - cx_tub) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2 <= 1.0
        )

        if not in_top_ellipse:
            is_hoop = (0.24 <= t <= 0.37) or (0.70 <= t <= 0.83)
            if is_edge:
                put(img, x, y, st[0] if is_hoop else bl[0])
            elif is_hoop:
                # Curved iron barrel hoop
                if nx < -0.55:
                    col = st[3]
                elif nx < 0.05:
                    col = st[4]
                elif nx < 0.50:
                    col = st[2]
                else:
                    col = st[1]
                # Small metallic rivets on hoops
                if abs(nx + 0.42) < 0.06 or abs(nx - 0.38) < 0.06:
                    col = st[5]
                put(img, x, y, col)
            else:
                # Coopered vertical blue wooden staves
                stave_pos = (nx + 1.0) * 4.5
                is_seam = abs(stave_pos - round(stave_pos)) < 0.11
                if is_seam:
                    col = nv[1] if nx > 0.2 else bl[1]
                elif nx < -0.72:
                    col = bl[3]
                elif nx < -0.10:
                    col = bl[4]
                elif nx < 0.38:
                    col = bl[3]
                elif nx < 0.72:
                    col = bl[2]
                else:
                    col = bl[1]
                put(img, x, y, col)

    # 3. Tub top rim (back & sides) and interior soapy water
    rx_in, ry_in = 10.8, 4.1
    cy_in = 13.7
    for y in range(7, 20):
        for x in range(1, 29):
            d_out = ((x - cx_tub) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
            d_in = ((x - cx_tub) / rx_in) ** 2 + ((y - cy_in) / ry_in) ** 2
            if d_out <= 1.0:
                if d_in > 1.0:
                    # Wooden blue-painted top rim plane
                    is_outer = any(
                        (((x + dx - cx_tub) / rx_top) ** 2 + ((y + dy - cy_top) / ry_top) ** 2 > 1.0)
                        and ((x + dx, y + dy) not in tub_mask)
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                    if is_outer:
                        put(img, x, y, bl[0])
                    else:
                        if x + y < 25:
                            put(img, x, y, bl[5])
                        elif x < 18:
                            put(img, x, y, bl[4])
                        else:
                            put(img, x, y, bl[3])
                else:
                    # Inside tub cavity: inner wall above water + soapy wash water
                    d_water = ((x - cx_tub) / 10.4) ** 2 + ((y - 14.8) / 3.6) ** 2
                    if d_water > 1.0 and y < 15:
                        # Inner coopered blue staves (inner-left shaded, inner-right lit)
                        stave_seam = (x % 3 == 0)
                        if stave_seam:
                            put(img, x, y, bl[0])
                        elif x < 12:
                            put(img, x, y, bl[1])
                        elif x < 19:
                            put(img, x, y, bl[2])
                        else:
                            put(img, x, y, bl[3])
                    else:
                        # Soapy blue-teal wash water
                        if y < 13:
                            put(img, x, y, gl[2])
                        elif x < 13:
                            put(img, x, y, gl[4])
                        elif x < 21:
                            put(img, x, y, gl[3])
                        else:
                            put(img, x, y, gl[2])

    # Soap suds & water ripples on left and right of tub interior
    suds = [
        (6, 14, cw[4]), (7, 14, cw[5]), (8, 15, gl[6]), (7, 15, gl[5]),
        (8, 16, cw[4]), (9, 16, gl[5]), (21, 15, gl[5]), (22, 14, cw[4]),
        (23, 14, cw[5]), (22, 15, gl[6]), (20, 16, cw[4]),
    ]
    for sx, sy, scol in suds:
        put(img, sx, sy, scol)

    # 4. Oversized Pewter Tankard tipped sideways inside the tub
    # Swept cylinder from back base (cx0, cy0) forward to front mouth (cx1, cy1)
    cx0, cy0, rx0, ry0 = 11.6, 8.0, 4.9, 4.4
    cx1, cy1, rx1, ry1 = 15.0, 13.0, 5.5, 4.9

    tankard_body = {}
    for y in range(2, 20):
        for x in range(5, 23):
            best_s = None
            best_vec = (0.0, 0.0)
            for step in range(41):
                s = step / 40.0
                cx = cx0 + (cx1 - cx0) * s
                cy = cy0 + (cy1 - cy0) * s
                rx = rx0 + (rx1 - rx0) * s
                ry = ry0 + (ry1 - ry0) * s
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    if best_s is None or s > best_s:
                        best_s = s
                        best_vec = (nx, ny)
            if best_s is not None:
                tankard_body[(x, y)] = (best_s, best_vec)

    for (x, y), (s, (nx, ny)) in tankard_body.items():
        is_edge = any(
            (x + dx, y + dy) not in tankard_body
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, st[0])
        else:
            # Cylindrical top-left metallic pewter shading
            light = -(nx * 0.68 + ny * 0.73)
            is_band = (0.14 <= s <= 0.25) or (0.72 <= s <= 0.82)
            if light > 0.62:
                idx = 6
            elif light > 0.28:
                idx = 5
            elif light > -0.12:
                idx = 4
            elif light > -0.48:
                idx = 3
            else:
                idx = 2
            if is_band:
                idx = min(6, idx + 1) if light > -0.2 else max(1, idx - 1)
            put(img, x, y, st[idx])

    # 5. Forward-facing hollow mouth of the tankard
    for y in range(7, 19):
        for x in range(9, 22):
            d_lip = ((x - cx1) / rx1) ** 2 + ((y - cy1) / ry1) ** 2
            if d_lip <= 1.0:
                d_inner = ((x - (cx1 + 0.1)) / 3.7) ** 2 + ((y - (cy1 + 0.1)) / 3.3) ** 2
                if d_lip > 0.76 and any(
                    ((x + dx - cx1) / rx1) ** 2 + ((y + dy - cy1) / ry1) ** 2 > 1.0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                ):
                    put(img, x, y, st[0])
                elif d_inner > 1.0:
                    # Thick flared pewter mouth rim
                    nx = (x - cx1) / rx1
                    ny = (y - cy1) / ry1
                    light = -(nx * 0.7 + ny * 0.7)
                    if light > 0.35:
                        put(img, x, y, st[6])
                    elif light > -0.15:
                        put(img, x, y, st[5])
                    elif light > -0.55:
                        put(img, x, y, st[4])
                    else:
                        put(img, x, y, st[3])
                else:
                    # Deep hollow concave pewter cavity facing viewer
                    hx = (x - (cx1 + 0.1)) / 3.7
                    hy = (y - (cy1 + 0.1)) / 3.3
                    if hx + hy < 0.05:
                        put(img, x, y, st[0])
                    elif hx + hy < 0.65:
                        put(img, x, y, st[1])
                    elif hx + hy < 1.05:
                        put(img, x, y, ib[2])
                    else:
                        put(img, x, y, st[2])

    # Small trickle of soapy water & foam at bottom lip of tipped mouth
    for wx, wy, wcol in [
        (14, 16, gl[4]), (15, 16, gl[5]), (16, 16, cw[4]),
        (13, 17, cw[5]), (14, 17, gl[5]), (15, 17, gl[6]), (16, 17, gl[4]), (17, 17, cw[4]),
    ]:
        put(img, wx, wy, wcol)

    # 6. Redraw front arc of tub rim (y >= 18) so bottom chin of tankard sits tucked inside
    for y in range(17, 20):
        for x in range(4, 26):
            d_out = ((x - cx_tub) / rx_top) ** 2 + ((y - cy_top) / ry_top) ** 2
            d_in = ((x - cx_tub) / rx_in) ** 2 + ((y - cy_in) / ry_in) ** 2
            if d_out <= 1.0 and d_in > 1.0 and y >= 18:
                is_front_border = (((x - cx_tub) / rx_top) ** 2 + ((y + 1 - cy_top) / ry_top) ** 2 > 1.0)
                if is_front_border:
                    put(img, x, y, bl[1])
                elif x < 14:
                    put(img, x, y, bl[5])
                elif x < 20:
                    put(img, x, y, bl[4])
                else:
                    put(img, x, y, bl[3])

    # 7. Pewter loop handle arching from tankard right flank and hooking over right tub rim
    # Cast shadow on outer blue staves below hooked handle tip
    for sx, sy in [(25, 19), (26, 19), (27, 19), (24, 18)]:
        if (sx, sy) in tub_mask:
            put(img, sx, sy, nv[0])

    handle_core = [
        # Thumb spur
        (21, 7, st[6]), (21, 8, st[5]),
        # Upper arch emerging from tankard side and crossing over tub rim
        (19, 10, st[5]), (20, 9, st[6]), (21, 9, st[6]), (22, 9, st[6]),
        (23, 9, st[6]), (24, 9, st[6]), (25, 9, st[5]), (26, 10, st[5]),
        (27, 11, st[5]),
        # Outer loop descending outside the blue tub wall
        (28, 12, st[5]), (28, 13, st[5]), (29, 14, st[4]), (29, 15, st[4]),
        (29, 16, st[4]), (28, 17, st[4]),
        # Hook curl returning inward against exterior rim
        (27, 18, st[3]), (26, 18, st[3]), (25, 17, st[4]),
    ]
    handle_inner_shade = [
        (20, 10, st[3]), (21, 10, st[3]), (22, 10, st[3]), (23, 10, st[3]),
        (24, 10, st[3]), (25, 10, st[2]), (26, 11, st[2]), (27, 12, st[2]),
        (28, 14, st[2]), (28, 15, st[2]), (28, 16, st[2]), (27, 17, st[2]),
    ]

    handle_set = {(x, y) for x, y, _ in handle_core} | {(x, y) for x, y, _ in handle_inner_shade}
    # Outline handle in steel[0] without blocking inner tub-rim hole (x=22..26, y=12..16)
    for hx, hy in handle_set:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = hx + dx, hy + dy
            if (nx_p, ny_p) not in handle_set and not (18 <= nx_p <= 19 and 9 <= ny_p <= 12):
                put(img, nx_p, ny_p, st[0])

    for hx, hy, hcol in handle_inner_shade:
        put(img, hx, hy, hcol)
    for hx, hy, hcol in handle_core:
        put(img, hx, hy, hcol)

    return img


def draw_fiddle_back_settle():
    """48x32 px: Broad fiddle-shaped oak back rising behind a two-person bench,
    with deep waist notches at either side and a low red seat between block feet."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    w = PAL["wood"]
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    rd = PAL["red"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under block feet and low seat rail
    for x in range(3, 46):
        put(img, x, 30, ink[0] if 4 <= x <= 44 else ink[1])
    for x in range(10, 38):
        # 1px floor-clearance shadow directly beneath low red seat rail
        put(img, x, 29, ink[0])
    put(img, 45, 29, ink[1])

    # 2. Broad Fiddle-Shaped Oak Back with deep C-bout waist notches at either side
    fiddle_spans = {
        1: (15, 32),   # Crown top
        2: (9, 38),    # Broad sweeping upper shoulders
        3: (4, 43),    # Upper bout
        4: (2, 45),    # Broad 44px upper bout
        5: (2, 45),
        6: (2, 45),
        7: (3, 44),
        8: (4, 43),    # Upper C-bout violin corners
        9: (10, 37),   # Sharp cut inward into waist notch
        10: (12, 35),  # Deep 10px waist notches on both sides
        11: (12, 35),
        12: (10, 37),  # Curving back outward
        13: (4, 43),   # Lower C-bout violin corners
        14: (2, 45),   # Broad 44px lower bout
        15: (2, 45),
        16: (3, 44),
        17: (4, 43),
        18: (5, 42),
    }

    fiddle_pixels = {
        (x, y)
        for y, (xl, xr) in fiddle_spans.items()
        for x in range(xl, xr + 1)
    }

    for (x, y) in sorted(fiddle_pixels, key=lambda p: (p[1], p[0])):
        is_outline = any(
            (x + dx, y + dy) not in fiddle_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(img, x, y, w[0])
            continue

        # 3/4 top-down thickness plane along upper crest & lower-bout waist notch shelves
        up1_out = (x, y - 1) not in fiddle_pixels
        up2_out = (x, y - 2) not in fiddle_pixels
        up3_out = (x, y - 3) not in fiddle_pixels

        if up1_out or up2_out:
            # Horizontal top thickness plane of carved oak backrest
            if x < 20:
                put(img, x, y, cd[5])
            elif x < 34:
                put(img, x, y, cd[4])
            else:
                put(img, x, y, w[5])
        elif up3_out:
            # Front bevel highlight separating top plane from front face
            put(img, x, y, cd[6] if x < 26 else cd[5])
        else:
            # Vertical front face of oak fiddle back with warm wood grain & top-left light
            xl, xr = fiddle_spans[y]
            if x == xl + 1:
                col = cd[5]
            elif x == xr - 1:
                col = w[2]
            else:
                grain = ((x // 4) + y) % 3
                shade_val = x + y * 1.1
                if shade_val < 27:
                    col = cd[5] if grain == 0 else cd[4]
                elif shade_val < 40:
                    col = fw[4] if grain == 0 else w[5]
                elif shade_val < 50:
                    col = w[4] if grain != 2 else fw[3]
                else:
                    col = w[3]
            put(img, x, y, col)

    # Carved fiddle purfling groove & twin f-scroll motifs for two-person oak back
    for y in range(5, 17):
        xl, xr = fiddle_spans[y]
        gl_x = xl + 3
        gr_x = xr - 3
        if gl_x < gr_x - 2 and (gl_x, y - 3) in fiddle_pixels:
            put(img, gl_x, y, w[2])
            put(img, gl_x + 1, y, cd[5])
        if gr_x > gl_x + 2 and (gr_x, y - 3) in fiddle_pixels:
            put(img, gr_x, y, w[2])

    # Central two-person divider stile on oak back
    for y in range(5, 17):
        put(img, 23, y, w[3])
        put(img, 24, y, cd[5] if y < 12 else cd[4])

    # Twin carved fiddle f-scrolls (left & right seats)
    f_scroll_offsets = [(-1, 6), (0, 7), (0, 8), (0, 9), (0, 10), (0, 11), (1, 12)]
    for cx_s in (16, 31):
        for dx, sy in f_scroll_offsets:
            put(img, cx_s + dx, sy, w[1])
            put(img, cx_s + dx + 1, sy, cd[5] if cx_s < 24 else cd[4])
        put(img, cx_s - 1, 9, w[2])
        put(img, cx_s + 1, 9, w[2])

    # 3. Sturdy Oak Block Feet flanking either end (left: x=3..9, right: x=38..44)
    for side_idx, (fx0, fx1) in enumerate(((3, 9), (38, 44))):
        is_left = (side_idx == 0)
        for y in range(16, 30):
            for x in range(fx0, fx1 + 1):
                is_border = (
                    y in (16, 29)
                    or x == (fx0 if is_left else fx1)
                    or (x == (fx1 if is_left else fx0) and (y <= 17 or y >= 23))
                )
                if is_border:
                    put(img, x, y, w[0])
                elif x == (fx1 if is_left else fx0):
                    # Inner edge bordering the low red seat
                    put(img, x, y, w[1])
                elif 17 <= y <= 21:
                    # 3/4 top plane of square oak block foot (5px deep)
                    if is_left:
                        col = cd[5] if (x + y) % 4 != 0 else cd[4]
                    else:
                        col = cd[4] if (x + y) % 4 != 0 else w[5]
                    put(img, x, y, col)
                elif y == 22:
                    # Crisp horizontal top-front bevel of block foot
                    put(img, x, y, cd[6] if is_left else cd[5])
                else:
                    # Front square block face (y=23..28) resting on ground at y=29
                    rel_x = x - fx0
                    if rel_x == 1:
                        col = w[5] if is_left else w[4]
                    elif rel_x <= 3:
                        col = fw[3] if is_left else w[4]
                    elif rel_x == 4:
                        col = w[4] if is_left else w[3]
                    else:
                        col = w[2]
                    # Subtle recessed end-grain block detail
                    if 25 <= y <= 27 and 2 <= rel_x <= 4:
                        col = w[3] if is_left else w[2]
                    if y == 25 and 2 <= rel_x <= 4:
                        col = w[2] if is_left else w[1]
                    put(img, x, y, col)

    # 4. Low Red Two-Person Seat nestled between the block feet (x=10..37, y=17..28)
    for x in range(10, 38):
        # Back crease where cushion tucks beneath oak fiddle back
        put(img, x, 17, rd[0])

        # 3/4 Top plane of the red cushioned seat (y=18..23)
        for y in range(18, 24):
            if x == 10:
                # Cast shadow from left oak block foot (top-left light)
                col = rd[1]
            elif x == 11 or y == 18:
                col = rd[2] if x < 26 else rd[1]
            elif x == 37:
                col = rd[1]
            elif x == 23:
                # Center two-person cushion division seam
                col = rd[2]
            elif x == 24:
                col = rd[4] if y >= 20 else rd[3]
            else:
                if x < 23:
                    # Left seat top plane (closer to top-left light)
                    col = rd[4] if (13 <= x <= 21 and y >= 20) else rd[3]
                else:
                    # Right seat top plane
                    col = rd[3] if (25 <= x <= 33 and y >= 20) else rd[2]
            put(img, x, y, col)

        # Rounded front cushion welt highlight (y=24)
        if x in (10, 37):
            put(img, x, 24, rd[1])
        elif x == 11 or x == 36:
            put(img, x, 24, rd[2])
        elif x == 23:
            put(img, x, 24, rd[3])
        elif x < 23:
            put(img, x, 24, rd[5])
        else:
            put(img, x, 24, rd[4])

        # Front vertical cushion face (y=25..26) + red piping outline (y=27)
        for y in (25, 26):
            if x in (10, 37):
                put(img, x, y, rd[0])
            elif x == 23:
                put(img, x, y, rd[1])
            elif x < 23:
                put(img, x, y, rd[3] if (y == 25 and 12 <= x <= 21) else rd[2])
            else:
                put(img, x, y, rd[2] if (y == 25 and 25 <= x <= 33) else rd[1])

        put(img, x, 27, rd[0])

        # Slim low oak under-seat stretcher rail at y=28 (1px above floor line y=29)
        if x in (10, 37):
            put(img, x, 28, w[0])
        elif x < 24:
            put(img, x, 28, w[2])
        else:
            put(img, x, 28, w[1])

    # Tufted upholstery dimples on left and right seats
    for bx, by, hi in [(15, 21, rd[5]), (19, 21, rd[5]), (28, 21, rd[4]), (32, 21, rd[4])]:
        put(img, bx, by, rd[1])
        put(img, bx + 1, by + 1, hi)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-heel-of-bread-doorstop", (16, 16), draw_heel_of_bread_doorstop()),
        ("fa-tankard-wash-tub", (32, 32), draw_tankard_wash_tub()),
        ("fa-fiddle-back-settle", (48, 32), draw_fiddle_back_settle()),
    ]

    for sprite_id, size, img in sprites:
        validate_image(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()