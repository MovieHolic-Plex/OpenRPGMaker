import sys
import os
import math
from PIL import Image, ImageDraw

PALETTE_DATA = {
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

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_DATA.items()}
VALID_RGBS = set()
for cols in PAL.values():
    for c in cols:
        VALID_RGBS.add((c[0], c[1], c[2]))

def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)

def draw_oval_shadow(img, cx, cy, rx, ry, col_inner, col_outer):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.65:
                put_px(img, x, y, col_inner)
            elif d2 <= 1.0:
                put_px(img, x, y, col_outer)

def draw_wizards_music_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    
    ink = PAL["ink"]
    pave = PAL["pavement"]
    conc = PAL["concrete"]
    pink = PAL["pink"]
    yel = PAL["yellow"]
    navy = PAL["navy"]
    steel = PAL["steel"]
    asph = PAL["asphalt"]

    # Soft opaque contact shadow
    draw_oval_shadow(img, 13.5, 28.5, 11.5, 2.5, asph[0], asph[1])
    fill_rect(img, 23, 27, 27, 28, asph[1])

    # Open Lid (3/4 raised back panel, tilted slightly back)
    # x: 3..22, y: 2..12
    fill_rect(img, 4, 2, 21, 2, ink[0])  # Top lid rim outline
    fill_rect(img, 3, 3, 22, 12, ink[0]) # Side outlines
    # Outer trim bevel of lid
    fill_rect(img, 4, 3, 21, 3, pave[4]) # Top bevel highlight
    fill_rect(img, 4, 4, 4, 11, pave[3]) # Left inner bevel
    fill_rect(img, 21, 4, 21, 11, pave[1]) # Right inner bevel
    
    # Inside velvet lining of lid (deep violet/plum)
    fill_rect(img, 5, 4, 20, 11, ink[2])
    fill_rect(img, 6, 5, 19, 10, pink[1])
    fill_rect(img, 6, 5, 17, 7, pink[2]) # Top-left illuminated velvet
    # Gold decorative celestial border/crescent inside lid
    put_px(img, 8, 6, yel[4])
    put_px(img, 7, 7, yel[4])
    put_px(img, 8, 8, yel[3])
    put_px(img, 17, 6, yel[3])
    put_px(img, 18, 7, yel[2])
    # Tiny gold hinges at y=12
    fill_rect(img, 6, 11, 7, 12, yel[2])
    put_px(img, 6, 11, yel[4])
    fill_rect(img, 18, 11, 19, 12, yel[2])
    put_px(img, 18, 11, yel[3])

    # Music Box Base - Top Open Plane (3/4 view: y=12..19, 8px deep!)
    # Outer violet wood rim around the open top plane
    fill_rect(img, 2, 13, 23, 19, ink[0])
    fill_rect(img, 3, 12, 22, 12, ink[0])
    # Top wooden rim highlight (left & front-top edges)
    fill_rect(img, 3, 13, 22, 13, pave[3])
    fill_rect(img, 3, 14, 3, 18, pave[4])
    fill_rect(img, 22, 14, 22, 18, pave[1])
    fill_rect(img, 3, 19, 22, 19, conc[4]) # Front top lip catches top-left light!
    fill_rect(img, 16, 19, 22, 19, pave[3])

    # Recessed interior compartment (x: 4..21, y: 14..18)
    fill_rect(img, 4, 14, 21, 18, ink[1])
    # Left section: brass cylinder mechanism
    fill_rect(img, 5, 15, 10, 17, steel[2])
    fill_rect(img, 6, 15, 9, 16, yel[2])
    fill_rect(img, 6, 15, 8, 15, yel[4]) # Brass drum highlight
    put_px(img, 10, 16, steel[4])        # Comb teeth glint
    put_px(img, 10, 17, steel[3])
    # Right section: dark velvet well under spindle
    fill_rect(img, 12, 15, 20, 18, navy[0])
    fill_rect(img, 13, 16, 19, 17, navy[1])

    # Music Box Base - Front Face (y=20..27, 8px tall -> top plane is ~40% of base!)
    fill_rect(img, 2, 20, 23, 27, ink[0])
    # Violet wooden body shading (light from top-left)
    fill_rect(img, 3, 20, 22, 26, pave[2])
    fill_rect(img, 3, 20, 14, 25, pave[3])
    fill_rect(img, 3, 20, 6, 24, conc[3])   # Left corner light
    fill_rect(img, 18, 21, 22, 26, pave[1]) # Right shadow side
    fill_rect(img, 3, 26, 22, 26, ink[2])   # Bottom bevel shadow

    # Decorative wizard arcane inlay & gold clasp on front face
    # Gold corner brackets
    put_px(img, 3, 20, yel[4]); put_px(img, 4, 20, yel[3]); put_px(img, 3, 21, yel[3])
    put_px(img, 22, 20, yel[2]); put_px(img, 21, 20, yel[2]); put_px(img, 22, 21, yel[1])
    put_px(img, 3, 26, yel[2]); put_px(img, 22, 26, yel[1])
    # Front gold keyhole clasp
    fill_rect(img, 11, 19, 14, 22, yel[0])
    fill_rect(img, 12, 19, 13, 21, yel[3])
    put_px(img, 12, 19, yel[5])
    put_px(img, 12, 21, yel[1])
    # Subtle rune trim line across front
    fill_rect(img, 5, 23, 10, 23, pink[2])
    fill_rect(img, 15, 23, 20, 23, ink[2])
    # Little carved feet at bottom corners
    fill_rect(img, 3, 27, 5, 28, ink[0])
    put_px(img, 4, 27, yel[2])
    fill_rect(img, 20, 27, 22, 28, ink[0])
    put_px(img, 21, 27, yel[1])

    # Short Spindle & Gold Star rising out of the open compartment (centered around x=15, y=9..17)
    # Spindle base & short shaft
    fill_rect(img, 14, 16, 16, 17, yel[1])
    put_px(img, 15, 17, yel[2])
    fill_rect(img, 15, 13, 15, 16, yel[3])
    put_px(img, 14, 14, yel[0])
    put_px(img, 16, 14, yel[0])

    # Gold Star fixed to the top of the short spindle (x=11..19, y=6..14)
    # Outline in darkest gold (yel[0]) so it pops crisply against velvet & rim
    star_outline = [
        (15, 5),
        (14, 6), (16, 6),
        (14, 7), (16, 7),
        (11, 8), (12, 8), (13, 8), (17, 8), (18, 8), (19, 8),
        (10, 9), (20, 9),
        (11, 10), (12, 10), (18, 10), (19, 10),
        (12, 11), (18, 11),
        (11, 12), (14, 12), (16, 12), (19, 12),
        (11, 13), (12, 13), (13, 13), (17, 13), (18, 13), (19, 13),
        (15, 12)
    ]
    for sx, sy in star_outline:
        put_px(img, sx, sy, yel[0])

    # Star gold body pixels
    star_fill_3 = [
        (15, 6), (15, 7),
        (14, 8), (15, 8), (16, 8),
        (11, 9), (12, 9), (13, 9), (14, 9), (15, 9), (16, 9), (17, 9), (18, 9), (19, 9),
        (13, 10), (14, 10), (15, 10), (16, 10), (17, 10),
        (13, 11), (14, 11), (15, 11), (16, 11), (17, 11),
        (12, 12), (13, 12), (17, 12), (18, 12)
    ]
    for sx, sy in star_fill_3:
        put_px(img, sx, sy, yel[3])

    # Star bright highlights (top-left facets)
    for sx, sy in [(15, 6), (15, 7), (14, 8), (15, 8), (11, 9), (12, 9), (13, 9), (14, 9), (13, 10), (14, 10), (12, 12)]:
        put_px(img, sx, sy, yel[4])
    for sx, sy in [(15, 6), (12, 9), (14, 8), (14, 9)]:
        put_px(img, sx, sy, yel[5])
    # Star lower-right facets darker gold
    for sx, sy in [(17, 9), (18, 9), (19, 9), (16, 10), (17, 10), (16, 11), (17, 11), (17, 12), (18, 12)]:
        put_px(img, sx, sy, yel[2])

    # Large Butterfly-Shaped Winding Key projecting from right side (x=23..30, y=16..26)
    # Horizontal stem emerging from right side wall at y=21
    fill_rect(img, 23, 20, 26, 22, yel[0])
    fill_rect(img, 23, 21, 26, 21, yel[3])
    put_px(img, 23, 20, yel[2])
    put_px(img, 25, 21, yel[4])

    # Upper butterfly wing loop (x=25..30, y=15..20)
    upper_wing_out = [
        (26, 15), (27, 15), (28, 15), (29, 15),
        (25, 16), (30, 16),
        (25, 17), (30, 17),
        (25, 18), (30, 18),
        (26, 19), (29, 19),
        (26, 20), (28, 20)
    ]
    for kx, ky in upper_wing_out:
        put_px(img, kx, ky, yel[0])
    # Fill upper wing bow with hole inside so it clearly reads as a filigree butterfly key
    for kx, ky in [(26, 16), (27, 16), (28, 16), (29, 16), (26, 17), (29, 17), (26, 18), (29, 18), (27, 19), (28, 19)]:
        put_px(img, kx, ky, yel[4])
    put_px(img, 27, 16, yel[5])
    put_px(img, 26, 16, yel[5])
    put_px(img, 29, 18, yel[3])
    put_px(img, 28, 19, yel[3])
    # Cutout hole inside upper wing (transparent or dark outline interior)
    put_px(img, 27, 17, yel[0])
    put_px(img, 28, 17, (0, 0, 0, 0))
    put_px(img, 27, 18, yel[0])
    put_px(img, 28, 18, yel[0])

    # Lower butterfly wing loop (x=25..30, y=22..26)
    lower_wing_out = [
        (26, 22), (28, 22),
        (26, 23), (29, 23),
        (25, 24), (30, 24),
        (25, 25), (30, 25),
        (26, 26), (27, 26), (28, 26), (29, 26)
    ]
    for kx, ky in lower_wing_out:
        put_px(img, kx, ky, yel[0])
    for kx, ky in [(27, 23), (28, 23), (26, 24), (29, 24), (26, 25), (27, 25), (28, 25), (29, 25)]:
        put_px(img, kx, ky, yel[3])
    put_px(img, 26, 24, yel[4])
    put_px(img, 29, 25, yel[2])
    put_px(img, 28, 25, yel[2])
    put_px(img, 27, 24, yel[0])
    put_px(img, 28, 24, (0, 0, 0, 0))

    # Central collar node of butterfly key
    put_px(img, 26, 21, yel[5])
    put_px(img, 27, 21, yel[4])
    put_px(img, 28, 21, yel[0])

    return img


def draw_raincloud_snow_globe():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    glass = PAL["glass"]
    blue = PAL["blue"]
    cw = PAL["coolwhite"]
    steel = PAL["steel"]
    roof = PAL["rooftile"]
    cha = PAL["cha"]
    brick = PAL["brick"]
    asph = PAL["asphalt"]
    white = PAL["white"]

    # Contact shadow under flared copper foot
    draw_oval_shadow(img, 15.5, 29.2, 11.0, 2.2, asph[0], asph[1])

    # Flared Copper Foot / Pedestal (y=22..29, centered x=15.5)
    # 3/4 view pedestal: wider flared bottom ellipse, concave waist, upper collar cradling globe
    for y in range(22, 30):
        if y == 22:
            rx = 8.2
        elif y == 23:
            rx = 7.6
        elif y == 24:
            rx = 7.2
        elif y == 25:
            rx = 8.0
        elif y == 26:
            rx = 9.2
        elif y == 27:
            rx = 10.2
        elif y == 28:
            rx = 10.0
        else:
            rx = 8.0

        x_min = int(math.ceil(15.5 - rx))
        x_max = int(math.floor(15.5 + rx))
        for x in range(x_min, x_max + 1):
            # Outline edges in darkest copper/brown (cha[0])
            if x == x_min or x == x_max or y == 29 or (y == 28 and (x <= x_min + 1 or x >= x_max - 1)):
                put_px(img, x, y, cha[0])
            else:
                # Cylindrical + flared metallic copper shading (light from top-left)
                nx = (x - 15.5) / rx
                if nx < -0.55:
                    col = roof[4]
                elif nx < -0.15:
                    col = roof[5] if y in (23, 26, 27) else cha[6]
                elif nx < 0.25:
                    col = roof[4]
                elif nx < 0.6:
                    col = roof[3]
                else:
                    col = brick[2]
                # Concave neck shadow right under globe overhang
                if y == 24:
                    col = brick[2] if nx > 0 else roof[3]
                # Bright specular copper highlight on flared front-left ridge
                if y in (26, 27) and -0.45 <= nx <= -0.2:
                    col = roof[6]
                put_px(img, x, y, col)

    # Top curved rim of copper collar where globe sits (y=22..24)
    for x in range(8, 24):
        dy = int(round(1.6 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.0) ** 2))))
        ry = 22 + dy
        put_px(img, x, ry, cha[0])
        if 10 <= x <= 16:
            put_px(img, x, ry + 1, roof[5])

    # Glass Globe Sphere (center cx=15.5, cy=13.0, radius R=11.2 -> spans x=4..27, y=2..24)
    cx, cy, R = 15.5, 13.0, 11.2
    globe_mask = set()
    globe_border = set()

    for y in range(1, 25):
        for x in range(3, 29):
            dist = math.hypot(x - cx, y - cy)
            if dist <= R:
                globe_mask.add((x, y))

    for (x, y) in globe_mask:
        is_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + dx, y + dy) not in globe_mask:
                is_edge = True
                break
        if is_edge:
            globe_border.add((x, y))

    # Fill clear glass interior background (deep dark-teal/blue glass depth so light glass & cloud pop!)
    for (x, y) in globe_mask:
        if (x, y) in globe_border:
            continue
        nx = (x - cx) / R
        ny = (y - cy) / R
        # Subtle spherical refraction gradient inside clear glass
        if nx + ny < -0.5:
            col = glass[2]
        elif nx + ny < 0.35:
            col = glass[1]
        else:
            col = glass[0]
        put_px(img, x, y, col)

    # Blue Pool at bottom of globe (3/4 elliptical surface plane at y=18..21 + deep pool volume y=19..23)
    # First draw deep pool body clipped inside globe interior
    for (x, y) in globe_mask:
        if (x, y) in globe_border:
            continue
        if y >= 19:
            # Dark blue water depth shaded left-to-right
            if x < 12:
                put_px(img, x, y, blue[3])
            elif x < 19:
                put_px(img, x, y, blue[2])
            else:
                put_px(img, x, y, blue[1])

    # Top 3/4 elliptical surface of the blue pool (cx=15.5, cy=19.2, rx=8.8, ry=2.2)
    for y in range(17, 22):
        for x in range(6, 26):
            if (x, y) not in globe_mask or (x, y) in globe_border:
                continue
            dx = (x - 15.5) / 8.6
            dy = (y - 19.0) / 2.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.72 and y < 19:
                    put_px(img, x, y, blue[4]) # Back water meniscus rim against glass
                elif x < 14 and y <= 19:
                    put_px(img, x, y, blue[4])
                else:
                    put_px(img, x, y, blue[3])

    # Ripples around where the 3 solid glass rain streaks meet the pool surface
    ripple_centers = [(12, 19), (16, 20), (19, 19)]
    for rcx, rcy in ripple_centers:
        put_px(img, rcx - 1, rcy, blue[5])
        put_px(img, rcx + 1, rcy, blue[5])
        put_px(img, rcx, rcy + 1, glass[5])

    # Three Solid Glass Rain Streaks joining cloud bottom (y=12..13) to blue pool (y=19..20)
    # Angled slightly or crisp vertical/diagonal glass rods with specular glints!
    streaks = [
        # Streak 1 (left): x=12, y=12..19
        [(12, 12), (12, 13), (12, 14), (12, 15), (12, 16), (12, 17), (12, 18), (12, 19)],
        # Streak 2 (center-front): x=16, y=13..20
        [(16, 13), (16, 14), (16, 15), (16, 16), (16, 17), (16, 18), (16, 19), (16, 20)],
        # Streak 3 (right): x=19, y=12..19
        [(19, 12), (19, 13), (19, 14), (19, 15), (19, 16), (19, 17), (19, 18), (19, 19)],
    ]
    for idx, pts in enumerate(streaks):
        for i, (sx, sy) in enumerate(pts):
            # Solid 2px-wide glass rod look: bright left core + darker right glass refraction edge
            put_px(img, sx, sy, glass[6] if (i % 3 != 2) else glass[5])
            put_px(img, sx + 1, sy, glass[4] if idx < 2 else glass[3])
        # Flared glass meniscus foot where each solid streak fuses into the pool
        bx, by = pts[-1]
        put_px(img, bx - 1, by, glass[5])
        put_px(img, bx, by, white[6])
        put_px(img, bx + 1, by, glass[5])

    # Scalloped Gray Cloud enclosed in upper half of globe (x=8..23, y=6..13)
    # Built from overlapping puffs so it has unmistakable scalloped bottom & puffy 3/4 top domes
    puffs = [
        (11.2, 10.2, 3.1, 2.5), # Left scallop puff
        (15.2, 8.6, 3.8, 3.2),  # High center-left main dome
        (19.2, 10.0, 3.2, 2.6), # Right scallop puff
        (15.5, 11.0, 3.0, 2.3), # Center-front lower scallop puff
    ]
    cloud_mask = set()
    for y in range(5, 15):
        for x in range(7, 25):
            if (x, y) not in globe_mask or (x, y) in globe_border:
                continue
            for pcx, pcy, prx, pry in puffs:
                if ((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2 <= 1.0:
                    cloud_mask.add((x, y))
                    break

    for (x, y) in cloud_mask:
        # Check cloud outline
        is_c_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + dx, y + dy) not in cloud_mask:
                is_c_edge = True
                break
        if is_c_edge:
            # Dark gray storm-cloud outline (darker on bottom scallops, softer cool gray on top-left)
            if y >= 12 or x >= 21:
                put_px(img, x, y, steel[1])
            else:
                put_px(img, x, y, steel[2])
        else:
            # 3/4 volume shading on gray cloud puffs (top-left light -> bottom-right storm gray)
            if y <= 7 and x <= 16:
                put_px(img, x, y, cw[4])
            elif y <= 9 and x <= 15:
                put_px(img, x, y, cw[3])
            elif y <= 10 and x <= 18:
                put_px(img, x, y, cw[2])
            elif y == 11:
                put_px(img, x, y, steel[4])
            else:
                put_px(img, x, y, steel[3])

    # Crisp internal puff highlights to accentuate scalloped 3D lobes
    for hx, hy in [(13, 7), (14, 7), (15, 7), (10, 9), (11, 9), (18, 9)]:
        if (hx, hy) in cloud_mask:
            put_px(img, hx, hy, cw[5])
    # Scallop underside shadow cusps
    for sx, sy in [(13, 12), (17, 12)]:
        if (sx, sy) in cloud_mask:
            put_px(img, sx, sy, steel[2])

    # Glass Globe Outline & Crisp Specular Reflections
    for (x, y) in globe_border:
        # Suppress bottom border inside pedestal socket so globe sits inside copper collar
        if y >= 23 and 9 <= x <= 22:
            put_px(img, x, y, cha[0])
        elif x + y < 22:
            put_px(img, x, y, glass[2]) # Upper-left glass rim
        elif y >= 20:
            put_px(img, x, y, glass[0]) # Lower shadow rim
        else:
            put_px(img, x, y, glass[1])

    # Inner rim highlight along left/top glass curve + bright curved specular window highlight
    for (x, y) in globe_mask:
        if (x, y) in globe_border:
            continue
        dist = math.hypot(x - cx, y - cy)
        # Rim fresnel glow on bottom-right glass curvature
        if 9.3 <= dist <= 10.2 and x > 19 and 12 <= y <= 20:
            put_px(img, x, y, glass[4])

    # Primary top-left curved glass shine (signature snow-globe gloss!)
    shine_bright = [(8, 6), (9, 5), (10, 5), (7, 7), (8, 7), (7, 8), (6, 9)]
    shine_soft = [(11, 4), (9, 6), (6, 10), (8, 8)]
    for gx, gy in shine_soft:
        put_px(img, gx, gy, glass[5])
    for gx, gy in shine_bright:
        put_px(img, gx, gy, white[6])
    # Secondary small glint dot
    put_px(img, 6, 12, glass[6])

    return img


def draw_star_quilt_cape_stand():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    yel = PAL["yellow"]
    cream = PAL["cream"]
    asph = PAL["asphalt"]

    # Contact shadow under oak stand base (centered x=15.5, y=44)
    draw_oval_shadow(img, 15.5, 44.5, 9.5, 2.5, asph[0], asph[1])

    # Oak Stand Base & Lower Post (visible below the three-pointed cape hem, y=31..45)
    # 3/4 Cross/Plinth Oak Base at y=40..45: top plane clearly visible!
    # Horizontal cross-foot bar (x=7..24, y=41..45)
    fill_rect(img, 7, 42, 24, 45, wood[0])
    fill_rect(img, 8, 41, 23, 41, wood[0])
    # Top plane of horizontal oak foot (y=42..43)
    fill_rect(img, 8, 42, 23, 43, cedar[4])
    fill_rect(img, 8, 42, 14, 42, cedar[5]) # Top-left light
    fill_rect(img, 19, 43, 23, 43, wood[5])
    # Front thickness face of horizontal oak foot (y=44)
    fill_rect(img, 8, 44, 15, 44, wood[4])
    fill_rect(img, 16, 44, 23, 44, wood[3])

    # Forward-projecting 3/4 cross-foot spur (x=13..18, y=40..46)
    fill_rect(img, 13, 40, 18, 46, wood[0])
    fill_rect(img, 14, 40, 17, 43, cedar[5]) # Top plane of forward foot
    fill_rect(img, 14, 44, 17, 45, wood[4])  # Front end-grain face of forward foot
    put_px(img, 14, 44, cedar[4])
    put_px(img, 17, 45, wood[2])

    # Central Vertical Oak Post rising from base up behind cape (x=14..17, y=28..42)
    fill_rect(img, 13, 28, 18, 41, wood[0])
    fill_rect(img, 14, 28, 14, 41, cedar[4]) # Left lit edge of oak post
    fill_rect(img, 15, 28, 15, 41, wood[5])  # Center-left grain
    fill_rect(img, 16, 28, 16, 41, wood[4])  # Center-right grain
    fill_rect(img, 17, 28, 17, 41, wood[2])  # Right shadow edge
    # Cast shadow right under the cape hem onto the oak post
    fill_rect(img, 14, 28, 17, 34, wood[1])
    put_px(img, 14, 34, wood[3])

    # Forked Oak Stand Upper Yoke / Prongs spreading the cape!
    # The oak stand forks behind the upper cape and its two carved oak tips peek out at the spread corners,
    # PLUS the top forked oak neck rises slightly behind/above the peak clasp & wide shoulders!
    # Let's make the forked oak branches clearly visible extending upward-outward to spread the cape into a triangle,
    # AND visible at the top/sides so "A forked oak stand spreads a short indigo cape into a triangle" reads immediately!
    # Left & right angled oak fork arms rising from center post behind cape out to (4, 23) and (27, 23),
    # plus a pair of carved upper fork horns cradling the collar peak at (11, 5) and (20, 5) or wide Y-fork!
    # Wait: how does a forked stand spread a cape into a triangle?
    # Think about the silhouette:
    # A cape hanging from a peak clasp at the top (x=15..16, y=7) spreads DOWNWARD and OUTWARD into a wide triangle
    # (peak at top, wide base at bottom: x=3..28, y=27..35)!
    # How does a forked stand spread it into a triangle?
    # The oak post rises from the base, forks at mid-height (visible below/behind the hem or extending out past the lower corners!),
    # OR forks into two outward-angled branches whose carved oak tips project just beyond the left and right lower corners of the triangle (at x=2..4, y=27..29 and x=27..29, y=27..29) AND a top finial post holding the star clasp peak!
    # Even better: let the Y-fork split *visibly* right above the base (around y=36..38) into two sturdy diagonal oak arms going up-left and up-right behind the cape, emerging below the two outer arch cutouts of the three-pointed hem AND peeking out as carved oak pegs holding the triangle spread wide at the left/right corners, with a central vertical post tip cradling the peak!
    # Let's check: with 3 deep points along the hem (left point at x=4, center point at x=15..16, right point at x=27, and two deep arches between them at x=10 and x=21 reaching up to y=28!),
    # through those two deep hem arches (around x=9..12, y=29..36 and x=19..22, y=29..36), you ACTUALLY SEE the two diagonal branches of the forked oak stand splitting out from the main post at y=38!
    # That makes the forked oak stand 100% physically coherent and unmistakably visible!

    # Draw the Y-fork branches splitting from (15.5, 38) up-left toward (4, 26) and up-right toward (27, 26)
    for step in range(0, 14):
        # Left fork branch
        lx = int(round(14.5 - step * 0.82))
        ly = int(round(37 - step * 0.85))
        fill_rect(img, lx - 1, ly - 1, lx + 2, ly + 1, wood[0])
        put_px(img, lx, ly - 1, cedar[4])
        put_px(img, lx, ly, wood[5])
        put_px(img, lx + 1, ly, wood[3])

        # Right fork branch
        rx = int(round(16.5 + step * 0.82))
        ry = int(round(37 - step * 0.85))
        fill_rect(img, rx - 2, ry - 1, rx + 1, ry + 1, wood[0])
        put_px(img, rx - 1, ry - 1, cedar[3])
        put_px(img, rx - 1, ry, wood[4])
        put_px(img, rx, ry, wood[2])

    # Top oak post finial knob rising above the cape peak (x=14..17, y=2..6) in 3/4 top-down view
    fill_rect(img, 14, 2, 17, 6, wood[0])
    fill_rect(img, 13, 3, 18, 5, wood[0])
    # 3/4 top plane of oak knob (y=3..4)
    fill_rect(img, 14, 3, 17, 4, cedar[5])
    put_px(img, 14, 3, cedar[6])
    put_px(img, 17, 4, cedar[3])
    # Front face of oak knob (y=5)
    fill_rect(img, 14, 5, 15, 5, wood[5])
    fill_rect(img, 16, 5, 17, 5, wood[3])

    # Carved oak stretcher tips peeking out at left (x=1..3, y=25..27) & right (x=28..30, y=25..27) spreading the cape
    # Left oak peg tip (with top plane y=25, front face y=26)
    fill_rect(img, 1, 25, 3, 27, wood[0])
    fill_rect(img, 2, 24, 3, 24, wood[0])
    put_px(img, 2, 25, cedar[5]); put_px(img, 3, 25, cedar[4])
    put_px(img, 2, 26, wood[5]);  put_px(img, 3, 26, wood[4])
    # Right oak peg tip
    fill_rect(img, 28, 25, 30, 27, wood[0])
    fill_rect(img, 28, 24, 29, 24, wood[0])
    put_px(img, 28, 25, cedar[4]); put_px(img, 29, 25, cedar[3])
    put_px(img, 28, 26, wood[4]);  put_px(img, 29, 26, wood[2])

    # Short Indigo Quilt Cape spread into a Triangle (peak around x=15.5, y=6; wide hem at x=3..28, y=26..35)
    # 3/4 Top-Down View:
    # Because we look down at 3/4 angle onto a sloped conical/triangular cape spread wide by the stand,
    # its sloped upper/front surface faces upward toward the viewer, AND the collar has a visible 3/4 top opening around the post!
    # Three deep points along the hem:
    # - Left point tip at (4, 33)
    # - Deep left scallop arch rising up to (10.5, 26)
    # - Center point tip at (15.5, 35)
    # - Deep right scallop arch rising up to (20.5, 26)
    # - Right point tip at (27, 33)

    cape_mask = set()
    for y in range(6, 36):
        # Triangle left and right outer edges expanding from collar width (x=13..18 at y=6) to (x=3..28 at y=27..33)
        t = max(0.0, min(1.0, (y - 6) / 21.0))
        half_w = 2.5 + t * 10.3
        if y > 27:
            # Below y=27, outer edges taper slightly inward toward the left (x=4) and right (x=27) point tips
            half_w = 12.8 - (y - 27) * 0.22

        x_left = 15.5 - half_w
        x_right = 15.5 + half_w

        for x in range(2, 30):
            if x < x_left or x > x_right:
                continue

            # Compute bottom hem boundary y_hem(x) with THREE DEEP POINTS!
            # Normalized horizontal position u in [-1, 1] across full base width (3..28 -> center 15.5, half 12.5)
            nx = x - 15.5
            # Left point centered near nx = -10.5 (x=5), Center point at nx = 0 (x=15.5), Right point near nx = +10.5 (x=26)
            # Two deep V/arch cutouts centered at nx = -5.5 (x=10) and nx = +5.5 (x=21), cutting up to y=25!
            d_left_pt = abs(nx - (-10.2))
            d_mid_pt = abs(nx - 0.0)
            d_right_pt = abs(nx - 10.2)

            y_left_lobe = 33.2 - d_left_pt * 1.55
            y_mid_lobe = 35.2 - d_mid_pt * 1.75
            y_right_lobe = 33.2 - d_right_pt * 1.55

            y_hem = max(y_left_lobe, y_mid_lobe, y_right_lobe)

            if y <= y_hem:
                cape_mask.add((x, y))

    # Draw back lining rim just under the two deep hem arches to show 3/4 cape thickness!
    for (x, y) in list(cape_mask):
        if (x, y + 1) not in cape_mask and y >= 25:
            put_px(img, x, y + 1, navy[0])

    # Shade the Indigo Star-Quilt Cape
    for (x, y) in cape_mask:
        is_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + dx, y + dy) not in cape_mask:
                is_edge = True
                break

        if is_edge:
            put_px(img, x, y, navy[0])
            continue

        # Base 3/4 triangular drape shading:
        # Three radial ridges running from the peak (15.5, 7) down to the 3 hem points (-10, 0, +10),
        # with two recessed valleys running down to the 2 deep hem arches (-5.5, +5.5).
        dx = x - 15.5
        dy = max(1.0, y - 6.0)
        slope = dx / dy # ranges roughly from -0.55 to +0.55

        # Determine light level (top-left light + 3/4 upward-facing slope near upper half)
        if slope < -0.28:
            # Left outer ridge (strongly lit by top-left light!)
            shade = navy[4] if y < 22 else navy[3]
            if slope < -0.38 and y < 19:
                shade = blue[3]
        elif slope < -0.10:
            # Left fold valley leading to left arch
            shade = navy[2] if x < 12 else navy[1]
        elif slope < 0.04:
            # Center ridge left-facing side (lit!)
            shade = navy[4] if y < 21 else navy[3]
        elif slope < 0.16:
            # Center ridge right-facing side
            shade = navy[2]
        elif slope < 0.30:
            # Right fold valley leading to right arch (deep shadow)
            shade = navy[1]
        else:
            # Right outer wing (angled away from top-left light)
            shade = navy[3] if y < 16 else navy[2]

        # Subtle quilted diamond grid pattern ("star-quilt cape") stitched into the indigo fabric!
        # Diagonal quilt stitch lines every 5 px
        q1 = (x + y) % 6
        q2 = (x - y) % 6
        if q1 == 0 or q2 == 0:
            # Recessed quilting stitch line (1 step darker)
            if shade in (blue[3], navy[4]):
                shade = navy[3]
            elif shade == navy[3]:
                shade = navy[2]
            elif shade == navy[2]:
                shade = navy[1]

        put_px(img, x, y, shade)

    # Quilted gold/cream tiny star-stitches & gold hem trim along the 3 deep points!
    # Gold trim border 1px inside the bottom scalloped hem
    for (x, y) in cape_mask:
        if y >= 24 and (x, y + 1) not in cape_mask:
            # Outline is at y; put gold trim just above outline at y-1
            if (x, y - 1) in cape_mask:
                col_trim = yel[4] if x < 16 else yel[3]
                put_px(img, x, y - 1, col_trim)

    # Small quilted 4-point star motifs on the three main quilt panels
    quilt_stars = [
        (9, 22, yel[4], yel[3]),   # Left panel star
        (15, 21, yel[5], yel[3]),  # Center upper star
        (16, 28, yel[4], yel[2]),  # Center lower point star
        (22, 22, yel[3], yel[2]),  # Right panel star
    ]
    for sx, sy, c_hi, c_lo in quilt_stars:
        if (sx, sy) in cape_mask:
            put_px(img, sx, sy, c_hi)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if (sx + dx, sy + dy) in cape_mask:
                    put_px(img, sx + dx, sy + dy, c_lo)

    # 3/4 Collar Top Rim at peak (y=6..9, x=12..19) wrapping around the oak finial neck
    fill_rect(img, 13, 6, 18, 7, navy[0])
    fill_rect(img, 13, 7, 15, 7, navy[4])
    fill_rect(img, 16, 7, 18, 7, navy[3])

    # Gold Star Clasp at the Cape's Peak (centered at x=15..16, y=8..14)
    clasp_outline = [
        (15, 7), (16, 7),
        (14, 8), (17, 8),
        (12, 9), (13, 9), (18, 9), (19, 9),
        (11, 10), (20, 10),
        (12, 11), (13, 11), (18, 11), (19, 11),
        (13, 12), (18, 12),
        (12, 13), (15, 13), (16, 13), (19, 13),
        (13, 14), (14, 14), (17, 14), (18, 14)
    ]
    for cx_p, cy_p in clasp_outline:
        put_px(img, cx_p, cy_p, yel[0])

    clasp_fill = [
        (15, 8), (16, 8),
        (14, 9), (15, 9), (16, 9), (17, 9),
        (12, 10), (13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10), (19, 10),
        (14, 11), (15, 11), (16, 11), (17, 11),
        (14, 12), (15, 12), (16, 12), (17, 12),
        (13, 13), (14, 13), (17, 13), (18, 13)
    ]
    for cx_p, cy_p in clasp_fill:
        put_px(img, cx_p, cy_p, yel[3])

    # Clasp highlights & shading
    for cx_p, cy_p in [(15, 8), (14, 9), (15, 9), (12, 10), (13, 10), (14, 10), (15, 10), (14, 11), (13, 13)]:
        put_px(img, cx_p, cy_p, yel[4])
    for cx_p, cy_p in [(15, 8), (15, 9), (13, 10), (15, 10)]:
        put_px(img, cx_p, cy_p, yel[5])
    for cx_p, cy_p in [(17, 10), (18, 10), (19, 10), (17, 11), (16, 12), (17, 12), (17, 13), (18, 13)]:
        put_px(img, cx_p, cy_p, yel[2])

    return img


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wizards-music-box", (32, 32), draw_wizards_music_box()),
        ("fa-raincloud-snow-globe", (32, 32), draw_raincloud_snow_globe()),
        ("fa-star-quilt-cape-stand", (32, 48), draw_star_quilt_cape_stand()),
    ]

    for sprite_id, size, img in sprites:
        verify_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()