import os
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(draw, x0, x1, y, color):
    if x0 <= x1:
        draw.line([(x0, y), (x1, y)], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_pumpkin_seed_loaf():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]
    W = PAL["wood"]

    # 1. Soft opaque contact shadow under round wooden board and side handles
    for y in range(11, 16):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.4) ** 2 + ((y - 9.5) / 5.9) ** 2
            if d <= 1.0:
                px(img, x, y, SH0 if d <= 0.85 else SH1)
    hspan(draw, 1, 2, 10, SH1)
    hspan(draw, 29, 30, 10, SH0)

    # 2. Low round wooden serving board in 3/4 view (front rim thickness + top plane + side tab handles)
    def in_rim(x, y):
        return ((x - 15.5) / 12.9) ** 2 + ((y - 8.4) / 5.7) ** 2 <= 1.0

    def in_top(x, y):
        return ((x - 15.5) / 12.9) ** 2 + ((y - 7.3) / 5.1) ** 2 <= 1.0

    for y in range(2, 15):
        for x in range(2, 30):
            if in_rim(x, y):
                is_edge = not (
                    in_rim(x - 1, y)
                    and in_rim(x + 1, y)
                    and in_rim(x, y - 1)
                    and in_rim(x, y + 1)
                )
                if is_edge:
                    px(img, x, y, W[0])
                else:
                    px(img, x, y, W[2] if x < 14 else W[1])

    for y in range(2, 14):
        for x in range(2, 30):
            if in_top(x, y):
                outer_edge = not (
                    (in_top(x - 1, y) or in_rim(x - 1, y))
                    and (in_top(x + 1, y) or in_rim(x + 1, y))
                    and (in_top(x, y - 1) or in_rim(x, y - 1))
                )
                front_lip = not in_top(x, y + 1)
                if outer_edge:
                    px(img, x, y, W[0])
                elif front_lip:
                    px(img, x, y, W[5] if x < 15 else W[3])
                else:
                    val = x + y * 1.4
                    if val < 20:
                        c = W[5]
                    elif val < 31:
                        c = W[4]
                    else:
                        c = W[3]
                    d_top = ((x - 15.5) / 12.9) ** 2 + ((y - 7.3) / 5.1) ** 2
                    if d_top > 0.70 and x < 11 and y < 8:
                        c = W[6]
                    elif y in (5, 8, 10) and (x + y) % 4 != 0:
                        c = W[3] if c == W[4] else (W[4] if c == W[5] else W[2])
                    px(img, x, y, c)

    # Left and right carved board handles
    hspan(draw, 1, 3, 6, W[0])
    px(img, 0, 7, W[0])
    px(img, 1, 7, W[6])
    px(img, 2, 7, W[5])
    px(img, 3, 7, W[5])
    px(img, 0, 8, W[0])
    px(img, 1, 8, W[3])
    px(img, 2, 8, W[3])
    px(img, 3, 8, W[4])
    hspan(draw, 1, 3, 9, W[0])

    hspan(draw, 28, 30, 6, W[0])
    px(img, 28, 7, W[4])
    px(img, 29, 7, W[4])
    px(img, 30, 7, W[3])
    px(img, 31, 7, W[0])
    px(img, 28, 8, W[2])
    px(img, 29, 8, W[1])
    px(img, 30, 8, W[1])
    px(img, 31, 8, W[0])
    hspan(draw, 28, 30, 9, W[0])

    # 3. Golden Sunflower Bread Loaf (10 scalloped golden petal buns + dark seeded center + pulled front petal)
    palette_map = {
        "#": PAL["orange"][0],    # darkest baked crust outline & deep radial score creases
        "1": PAL["orange"][1],    # deep baked front-bottom crust shadow
        "2": PAL["orange"][2],    # medium-dark golden brown front face / right shade
        "3": PAL["orange"][3],    # rich golden crust midtone
        "4": PAL["orange"][4],    # warm golden top crust
        "5": PAL["yellow"][4],    # bright sunny golden petal dome
        "6": PAL["orange"][5],    # top-left golden glaze highlight
        "c": PAL["cream"][3],     # shaded soft torn bread crumb
        "C": PAL["cream"][5],     # lit soft torn bread crumb on pulled-forward petal
        "s": PAL["darkwood"][0],  # dark sunken seed center recess
        "d": PAL["darkwood"][1],  # dark roasted seed bed
        "m": PAL["moss"][0],      # dark roasted seed shadow
        "g": PAL["moss"][3],      # olive-green pumpkin seed (pepita)
        "G": PAL["moss"][4],      # bright green pepita highlight
        "t": PAL["straw"][4],     # toasted pale seed fleck
    }

    loaf_rows = [
        ".....###.####.###.....",  # y=0: scalloped back sunflower petals
        "....#654#6554#543#....",  # y=1: upper petal domes + radial score lines
        ".####543#5443#443####.",  # y=2: upper-side petals emerge
        "#6654#43ssgsds33#4432#",  # y=3: dark seed circle top rim
        "#55444#sdGgstdds#4332#",  # y=4: wide golden side petals + dark seed circle
        ".######sgsdGgms######.",  # y=5: deep horizontal sunflower petal score creases + notches
        "#55443#sdtgmsGs#44332#",  # y=6: lower-side petals + dark seed circle
        "#4332#4#ssdgss#3#3322#",  # y=7: lower seed rim + diagonal score creases
        ".####554#ssss#443####.",  # y=8: front-left/right domes + pull gap behind front bun
        "...#4443#CCcc#4332#...",  # y=9: exposed pale crumb on pulled-forward front petal
        "...#2221#6543#2211#...",  # y=10: 3/4 vertical front crust on side buns + pulled bun dome
        "....#####4432#####....",  # y=11: side front buns rest on board; pulled bun projects forward
        "........#2211#........",  # y=12: 3/4 vertical baked front face of pulled-forward petal
        ".........####.........",  # y=13: pulled-forward petal front outline on board rim
    ]
    # Verify exact row width (22 cols: x=5..26)
    loaf_rows[4] = "#55444#sdGgstds#43332#"

    for y, row in enumerate(loaf_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 5 + dx, y, palette_map[ch])

    # Board contact shadow directly under front petals for crisp grounding
    hspan(draw, 9, 12, 12, W[1])
    hspan(draw, 19, 22, 12, W[1])
    hspan(draw, 14, 17, 14, W[0])

    return img


def draw_garlic_bulb_left(img, x0, y0):
    """Draws a small separate 5x5 pointed-tip lobed white garlic bulb branching left (x0..x0+4, y0..y0+4)."""
    G = PAL["white"]
    K = PAL["kinari"]
    SR = PAL["straw"]
    grid = [
        ("..", "0", ".."),
        (".", "0", "6", "k", "s"),
        ("0", "6", "5", "2", "4"),
        ("0", "5", "2", "4", "0"),
        (".", "0", "r", "0", "."),
    ]
    cmap = {
        "0": G[0],
        "2": G[2],
        "3": G[3],
        "4": G[4],
        "5": G[5],
        "6": G[6],
        "k": K[4],
        "r": K[0],
        "s": SR[3],
    }
    rows = [
        "..0..",
        ".06ks",
        "06524",
        "05240",
        ".0r0.",
    ]
    _ = grid
    for dy, rstr in enumerate(rows):
        for dx, ch in enumerate(rstr):
            if ch != ".":
                px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_garlic_bulb_right(img, x0, y0):
    """Draws a small separate 5x5 pointed-tip lobed white garlic bulb branching right (x0..x0+4, y0..y0+4)."""
    G = PAL["white"]
    K = PAL["kinari"]
    SR = PAL["straw"]
    cmap = {
        "0": G[0],
        "2": G[2],
        "3": G[3],
        "4": G[4],
        "5": G[5],
        "6": G[6],
        "k": K[4],
        "r": K[0],
        "s": SR[2],
    }
    rows = [
        "..0..",
        "sk60.",
        "46240",
        "05230",
        ".0r0.",
    ]
    for dy, rstr in enumerate(rows):
        for dx, ch in enumerate(rstr):
            if ch != ".":
                px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_garlic_plait_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    SH0 = PAL["ink"][0]
    SH1 = PAL["pavement"][0]
    W = PAL["wood"]
    ST = PAL["steel"]
    SR = PAL["straw"]
    G = PAL["white"]
    K = PAL["kinari"]

    # 1. Contact shadows beneath the three splayed tripod feet and lowest resting bulb
    hspan(draw, 4, 7, 29, SH0)
    px(img, 3, 29, SH1)
    px(img, 8, 29, SH1)

    hspan(draw, 24, 27, 29, SH0)
    px(img, 23, 29, SH1)
    px(img, 28, 29, SH1)

    hspan(draw, 9, 12, 30, SH1)
    hspan(draw, 13, 18, 30, SH0)
    px(img, 19, 30, SH1)
    hspan(draw, 14, 17, 31, SH0)

    # 2. Tall Three-Legged Oak Stand: splayed left & right legs with 3/4 top bevels
    left_leg_rows = {
        23: (11, [W[0], W[0], W[5]]),
        24: (9, [W[0], W[0], W[5], W[4], W[3]]),
        25: (7, [W[0], W[0], W[5], W[4], W[3], W[2], W[0]]),
        26: (5, [W[0], W[5], W[5], W[4], W[3], W[2], W[0], W[0]]),
        27: (4, [W[0], W[4], W[3], W[2], W[1], W[0], W[0]]),
        28: (4, [W[0], W[0], W[0], W[0], W[0]]),
    }
    for y, (x_start, cols) in left_leg_rows.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    right_leg_rows = {
        23: (18, [W[4], W[0], W[0]]),
        24: (18, [W[3], W[4], W[4], W[0], W[0]]),
        25: (18, [W[0], W[2], W[3], W[4], W[4], W[0], W[0]]),
        26: (19, [W[0], W[0], W[1], W[2], W[3], W[4], W[4], W[0]]),
        27: (21, [W[0], W[0], W[1], W[1], W[2], W[3], W[0]]),
        28: (23, [W[0], W[0], W[0], W[0], W[0]]),
    }
    for y, (x_start, cols) in right_leg_rows.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    # 3. Central vertical oak post (x=14..17, y=6..23)
    for y in range(6, 22):
        px(img, 14, y, W[0])
        px(img, 15, y, W[5] if y < 14 else W[4])
        px(img, 16, y, W[3] if y < 14 else W[2])
        px(img, 17, y, W[0])
    # Subtle wood grain on post
    px(img, 15, 10, W[4])
    px(img, 16, 12, W[4])
    px(img, 15, 17, W[3])

    # Forged iron tripod hub collar (x=13..18, y=22..23)
    hub_22 = [ST[0], ST[4], ST[5], ST[3], ST[2], ST[0]]
    hub_23 = [ST[0], ST[2], ST[3], ST[1], ST[1], ST[0]]
    for i in range(6):
        px(img, 13 + i, 22, hub_22[i])
        px(img, 13 + i, 23, hub_23[i])

    # Dark front oak foot projecting forward in 3/4 perspective (x=13..18, y=24..30)
    front_foot = {
        24: (14, [W[0], W[5], W[4], W[0]]),
        25: (13, [W[0], W[5], W[5], W[4], W[3], W[0]]),
        26: (13, [W[0], W[4], W[5], W[4], W[3], W[0]]),
        27: (13, [W[0], W[3], W[4], W[3], W[2], W[0]]),
        28: (13, [W[0], W[2], W[2], W[1], W[1], W[0]]),
        29: (13, [W[0], W[1], W[1], W[1], W[0], W[0]]),
        30: (14, [W[0], W[0], W[0], W[0]]),
    }
    for y, (x_start, cols) in front_foot.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    # 4. Top horizontal oak crossbar in strict 3/4 view (top plane y=3, front face y=4..5)
    hspan(draw, 4, 27, 2, W[0])
    px(img, 3, 3, W[0])
    hspan(draw, 4, 11, 3, W[6])
    hspan(draw, 12, 20, 3, W[5])
    hspan(draw, 21, 27, 3, W[4])
    px(img, 28, 3, W[0])

    px(img, 3, 4, W[0])
    hspan(draw, 4, 13, 4, W[4])
    hspan(draw, 14, 21, 4, W[3])
    hspan(draw, 22, 27, 4, W[2])
    px(img, 28, 4, W[0])
    px(img, 10, 4, W[3])
    px(img, 19, 4, W[2])

    px(img, 3, 5, W[0])
    hspan(draw, 4, 13, 5, W[2])
    hspan(draw, 14, 27, 5, W[1])
    px(img, 28, 5, W[0])

    hspan(draw, 4, 27, 6, W[0])

    # Post finial cap projecting through top center of crossbar (x=14..17, y=1..4)
    hspan(draw, 14, 17, 1, W[0])
    px(img, 14, 2, W[0])
    px(img, 15, 2, W[6])
    px(img, 16, 2, W[5])
    px(img, 17, 2, W[0])
    px(img, 14, 3, W[0])
    px(img, 15, 3, W[4])
    px(img, 16, 3, W[3])
    px(img, 17, 3, W[0])

    # Two forged iron hanging hooks on the top crossbar (left x=7..8, right x=23..24)
    for hx in (7, 23):
        px(img, hx, 3, ST[0])
        px(img, hx + 1, 3, ST[0])
        px(img, hx, 4, ST[4])
        px(img, hx + 1, 4, ST[2])
        px(img, hx, 5, ST[5])
        px(img, hx + 1, 5, ST[1])
        px(img, hx, 6, ST[3])
        px(img, hx + 1, 6, ST[0])

    # 5. Dry braided golden straw stems hanging from both hooks
    def draw_straw_braid(cx, y_top, y_bot):
        # Twine loop over iron hook
        px(img, cx - 1, y_top, SR[0])
        px(img, cx, y_top, SR[5])
        px(img, cx + 1, y_top, SR[3])
        px(img, cx + 2, y_top, SR[0])
        # Dry stem wisp near top knot
        px(img, cx - 1, y_top + 1, SR[4])
        px(img, cx - 2, y_top + 1, SR[0])
        # Diagonal woven stem braid spine
        for y in range(y_top + 1, y_bot):
            px(img, cx - 1, y, SR[0])
            px(img, cx + 2, y, SR[0])
            phase = (y - y_top) % 3
            if phase == 0:
                px(img, cx, y, SR[5])
                px(img, cx + 1, y, SR[2])
            elif phase == 1:
                px(img, cx, y, SR[3])
                px(img, cx + 1, y, SR[4])
            else:
                px(img, cx, y, SR[1])
                px(img, cx + 1, y, SR[3])

    draw_straw_braid(7, 5, 25)
    # Left braid bottom dry straw tassel
    px(img, 6, 25, SR[0])
    px(img, 7, 25, SR[4])
    px(img, 8, 25, SR[2])
    px(img, 6, 26, SR[0])
    px(img, 7, 26, SR[3])
    px(img, 8, 26, SR[0])
    px(img, 7, 27, SR[0])

    draw_straw_braid(23, 5, 23)
    # Right braid bottom dry straw tassel
    px(img, 22, 23, SR[0])
    px(img, 23, 23, SR[4])
    px(img, 24, 23, SR[1])
    px(img, 25, 23, SR[0])
    px(img, 23, 24, SR[2])
    px(img, 24, 24, SR[0])

    # 6. Small separate pointed-tip white garlic bulbs staggered along both visible straw braids
    # Left plait bulbs (spaced with full transparent gaps between bulbs so each pointed tip stands out)
    for by in (7, 13, 19):
        draw_garlic_bulb_left(img, 2, by)
    for by in (9, 16):
        draw_garlic_bulb_right(img, 9, by)

    # Lowest plump 3-lobed garlic bulb draping inward to rest against the dark front oak foot
    lowest_bulb = [
        ".s0...",
        ".06k0.",
        "065240",
        "062520",
        "042430",
        ".00r0.",
    ]
    lb_map = {
        "0": G[0],
        "2": G[2],
        "3": G[3],
        "4": G[4],
        "5": G[5],
        "6": G[6],
        "k": K[4],
        "r": K[0],
        "s": SR[3],
    }
    for dy, rstr in enumerate(lowest_bulb):
        for dx, ch in enumerate(rstr):
            if ch != ".":
                px(img, 8 + dx, 24 + dy, lb_map[ch])

    # Right plait bulbs
    for by in (8, 14, 20):
        draw_garlic_bulb_left(img, 18, by)
    for by in (7, 13, 19):
        draw_garlic_bulb_right(img, 25, by)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pumpkin-seed-loaf", (32, 16), draw_pumpkin_seed_loaf()),
        ("fa-market-garlic-plait-stand", (32, 32), draw_garlic_plait_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()