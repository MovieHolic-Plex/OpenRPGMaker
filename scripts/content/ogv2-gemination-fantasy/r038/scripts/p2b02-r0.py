import sys
import os
import math
import random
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 999
            dy = (y - cy) / ry if ry > 0 else 999
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def draw_pail(img, x, y):
    """Draws a 6x8 square copper lunch pail with 3/4 top lid & stout upright iron handle."""
    cop = PAL["orange"]
    irn = PAL["kuro"]
    gld = PAL["yellow"]

    # Upright iron handle arching over the lid (rows y..y+1)
    hline(img, x + 1, x + 4, y, irn[0])
    put_px(img, x + 2, y, irn[5])
    put_px(img, x + 3, y, irn[3])
    put_px(img, x + 1, y + 1, irn[2])
    put_px(img, x + 4, y + 1, irn[0])

    # Top lid plane (rows y+2..y+3) - clearly visible 3/4 top surface
    hline(img, x + 1, x + 4, y + 2, cop[0])
    put_px(img, x, y + 3, cop[0])
    put_px(img, x + 5, y + 3, cop[0])
    put_px(img, x + 1, y + 2, cop[5])
    put_px(img, x + 2, y + 2, cop[5])
    put_px(img, x + 3, y + 2, cop[4])
    put_px(img, x + 4, y + 2, cop[3])
    put_px(img, x + 1, y + 3, cop[4])
    put_px(img, x + 2, y + 3, cop[4])
    put_px(img, x + 3, y + 3, cop[3])
    put_px(img, x + 4, y + 3, cop[2])

    # Lid seam / rim shadow (row y+4)
    put_px(img, x, y + 4, cop[0])
    put_px(img, x + 1, y + 4, cop[2])
    put_px(img, x + 2, y + 4, gld[4])  # Brass clasp highlight
    put_px(img, x + 3, y + 4, gld[2])  # Brass clasp shadow
    put_px(img, x + 4, y + 4, cop[1])
    put_px(img, x + 5, y + 4, cop[0])

    # Front copper face (rows y+5..y+6) shaded top-left to bottom-right
    for dy, row_shades in enumerate([(4, 3, 2, 1), (3, 2, 2, 1)]):
        ry = y + 5 + dy
        put_px(img, x, ry, cop[0])
        for ix, s in enumerate(row_shades):
            put_px(img, x + 1 + ix, ry, cop[s])
        put_px(img, x + 5, ry, cop[0])

    # Bottom outline (row y+7)
    hline(img, x, x + 5, y + 7, cop[0])


def make_pyramid_lunch_locker():
    """32x48 px: Triangular iron rack widening in 3 tiers of cubbies, each with a copper lunch pail."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    irn = PAL["steel"]
    drk = PAL["kuro"]
    shd = PAL["ink"]
    gld = PAL["yellow"]

    # Contact shadow under feet and base bar (y=43..46)
    fill_ellipse(img, 16.0, 45.0, 14.2, 2.0, shd[0])
    hline(img, 4, 28, 45, shd[1])

    # Back interior shadow panels for the three cubby tiers before shelves/dividers
    # Tier 1 interior (1 cubby): x=12..19, y=10..19
    fill_rect(img, 12, 10, 19, 19, drk[1])
    hline(img, 12, 19, 10, drk[0])
    # Tier 2 interior (2 cubbies): x=8..23, y=21..30
    fill_rect(img, 8, 21, 23, 30, drk[1])
    hline(img, 8, 23, 21, drk[0])
    # Tier 3 interior (3 cubbies): x=4..27, y=32..41
    fill_rect(img, 4, 32, 27, 41, drk[1])
    hline(img, 4, 27, 32, drk[0])

    # 3/4 Top-down Apex Cap & Top Shelf Planes (clearly showing top thickness of rack)
    # Apex iron cap (y=2..9, x widens from 13..18 down to 10..21)
    # Top small finial plate (y=2..4)
    hline(img, 14, 17, 2, irn[0])
    hline(img, 13, 18, 3, irn[4])
    put_px(img, 13, 3, irn[0])
    put_px(img, 18, 3, irn[0])
    put_px(img, 14, 3, irn[5])
    hline(img, 12, 19, 4, irn[3])
    put_px(img, 12, 4, irn[0])
    put_px(img, 19, 4, irn[0])

    # Sloped triangular gable roof/top plane of Tier 1 (y=5..8, clearly visible 3/4 top surface)
    for ry, (lx, rx, s_l, s_m, s_r) in enumerate([
        (11, 20, 5, 4, 3),
        (10, 21, 5, 4, 3),
        (10, 21, 4, 3, 2),
        (10, 21, 2, 2, 1),
    ], start=5):
        put_px(img, lx, ry, irn[0])
        for xx in range(lx + 1, rx):
            if xx < 15:
                put_px(img, xx, ry, irn[s_l])
            elif xx <= 17:
                put_px(img, xx, ry, irn[s_m])
            else:
                put_px(img, xx, ry, irn[s_r])
        put_px(img, rx, ry, irn[0])

    # Front header beam of Tier 1 with dwarven brass rivet (y=9)
    hline(img, 10, 21, 9, irn[0])
    hline(img, 11, 20, 9, irn[2])
    put_px(img, 15, 7, gld[4])
    put_px(img, 16, 7, gld[2])

    # Shelf 1 (between Tier 1 and Tier 2): y=18..20, widens out to Tier 2 shoulders (x=6..25)
    # Visible top ledge of Tier 2 shoulders + shelf floor
    hline(img, 7, 24, 18, irn[0])
    hline(img, 8, 23, 18, irn[4])
    put_px(img, 8, 18, irn[5])
    put_px(img, 9, 18, irn[5])
    hline(img, 6, 25, 19, irn[3])
    put_px(img, 6, 19, irn[0])
    put_px(img, 25, 19, irn[0])
    put_px(img, 7, 19, irn[5])
    hline(img, 6, 25, 20, irn[1])
    put_px(img, 6, 20, irn[0])
    put_px(img, 25, 20, irn[0])
    # Rivets on Shelf 1 front edge
    for rx in (9, 15, 16, 22):
        put_px(img, rx, 20, irn[4])

    # Shelf 2 (between Tier 2 and Tier 3): y=29..31, widens out to Tier 3 shoulders (x=2..29)
    hline(img, 3, 28, 29, irn[0])
    hline(img, 4, 27, 29, irn[4])
    put_px(img, 4, 29, irn[5])
    put_px(img, 5, 29, irn[5])
    hline(img, 2, 29, 30, irn[3])
    put_px(img, 2, 30, irn[0])
    put_px(img, 29, 30, irn[0])
    put_px(img, 3, 30, irn[5])
    hline(img, 2, 29, 31, irn[1])
    put_px(img, 2, 31, irn[0])
    put_px(img, 29, 31, irn[0])
    for rx in (5, 11, 16, 20, 26):
        put_px(img, rx, 31, irn[4])

    # Bottom Base Shelf & Floor Plinth (y=40..43, x=1..30)
    hline(img, 2, 29, 40, irn[4])
    put_px(img, 1, 40, irn[0])
    put_px(img, 30, 40, irn[0])
    hline(img, 1, 30, 41, irn[3])
    put_px(img, 1, 41, irn[0])
    put_px(img, 30, 41, irn[0])
    put_px(img, 2, 41, irn[5])
    hline(img, 1, 30, 42, irn[1])
    put_px(img, 1, 42, irn[0])
    put_px(img, 30, 42, irn[0])
    for rx in (4, 10, 15, 16, 21, 27):
        put_px(img, rx, 41, irn[4])
    hline(img, 1, 30, 43, irn[0])

    # Heavy iron corner feet (y=43..45)
    for fx in (2, 27):
        fill_rect(img, fx, 43, fx + 2, 45, irn[0])
        put_px(img, fx + 1, 43, irn[3])
        put_px(img, fx + 1, 44, irn[2])

    # Diagonal / Stepped Iron Frame Struts framing the triangular silhouette
    # Tier 1 side walls (x=10..11 left, x=20..21 right, y=9..18)
    for ry in range(9, 19):
        put_px(img, 10, ry, irn[0])
        put_px(img, 11, ry, irn[4] if ry < 14 else irn[3])
        put_px(img, 20, ry, irn[2])
        put_px(img, 21, ry, irn[0])

    # Tier 2 side walls (x=6..7 left, x=24..25 right, y=20..29) + center vertical divider (x=15..16)
    for ry in range(20, 30):
        put_px(img, 6, ry, irn[0])
        put_px(img, 7, ry, irn[4] if ry < 25 else irn[3])
        put_px(img, 15, ry, irn[3])
        put_px(img, 16, ry, irn[1])
        put_px(img, 24, ry, irn[2])
        put_px(img, 25, ry, irn[0])

    # Tier 3 side walls (x=2..3 left, x=28..29 right, y=31..40) + 2 inner dividers (x=11, x=20)
    for ry in range(31, 41):
        put_px(img, 2, ry, irn[0])
        put_px(img, 3, ry, irn[4] if ry < 36 else irn[3])
        put_px(img, 11, ry, irn[3])
        put_px(img, 12, ry, irn[0])
        put_px(img, 19, ry, irn[3])
        put_px(img, 20, ry, irn[0])
        put_px(img, 28, ry, irn[2])
        put_px(img, 29, ry, irn[0])

    # Diagonal outer iron gusset braces reinforcing the pyramid slope
    # Brace between Tier 1 & Tier 2 (y=14..18)
    for i, ry in enumerate(range(14, 19)):
        lx = 9 - (i // 2)
        rx = 22 + (i // 2)
        put_px(img, lx, ry, irn[0])
        put_px(img, lx + 1, ry, irn[4])
        put_px(img, rx - 1, ry, irn[2])
        put_px(img, rx, ry, irn[0])
    # Brace between Tier 2 & Tier 3 (y=25..29)
    for i, ry in enumerate(range(25, 30)):
        lx = 5 - (i // 2)
        rx = 26 + (i // 2)
        put_px(img, lx, ry, irn[0])
        put_px(img, lx + 1, ry, irn[4])
        put_px(img, rx - 1, ry, irn[2])
        put_px(img, rx, ry, irn[0])

    # Draw 6 Square Copper Lunch Pails nestled into the 3 tiers of cubbies (1 + 2 + 3 = 6)
    # Tier 1 cubby (x=12..19, floor at y=18 -> pail y=11..18, x=13..18)
    draw_pail(img, 13, 11)

    # Tier 2 cubbies: Left (x=8..14 -> pail x=8, y=22), Right (x=17..23 -> pail x=18, y=22)
    draw_pail(img, 8, 22)
    draw_pail(img, 18, 22)

    # Tier 3 cubbies: Left (x=4..10 -> pail x=4, y=33), Mid (x=13..18 -> pail x=13, y=33), Right (x=21..27 -> pail x=21, y=33)
    draw_pail(img, 4, 33)
    draw_pail(img, 13, 33)
    draw_pail(img, 21, 33)

    return img


def make_beer_jug_fountain():
    """32x32 px: Belly-shaped amber beer jug tilting forward in forked iron cradle over a copper mug."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    shd = PAL["ink"]
    irn = PAL["steel"]
    drk = PAL["kuro"]
    amb = PAL["floorwood"]
    gld = PAL["yellow"]
    cop = PAL["orange"]
    crm = PAL["cream"]

    # Contact shadow under iron stand & copper mug (y=27..30)
    fill_ellipse(img, 15.5, 28.5, 13.0, 2.2, shd[0])
    hline(img, 5, 26, 28, shd[1])

    # Iron Stand Base Plate / Drip Tray in 3/4 view (x=3..28, y=25..29)
    # Outer rim outline
    fill_ellipse(img, 15.5, 27.0, 12.5, 2.5, drk[0])
    # Top iron base surface
    fill_ellipse(img, 15.5, 26.5, 11.5, 1.8, irn[2])
    fill_ellipse(img, 14.5, 26.2, 9.5, 1.2, irn[3])
    hline(img, 7, 17, 25, irn[4])

    # Back Iron Fork Post (left-rear upright, x=6..8, y=10..26)
    for ry in range(11, 26):
        put_px(img, 6, ry, drk[0])
        put_px(img, 7, ry, irn[3] if ry < 18 else irn[2])
        put_px(img, 8, ry, drk[0])
    # Forked Y-yoke at top of back post (y=9..12)
    put_px(img, 5, 9, drk[0])
    put_px(img, 6, 9, irn[4])
    put_px(img, 9, 9, drk[0])
    put_px(img, 5, 10, drk[0])
    put_px(img, 6, 10, irn[3])
    put_px(img, 8, 10, irn[2])
    put_px(img, 9, 10, drk[0])

    # Curved iron cradle cross-strap passing under the jug's belly (y=17..20)
    for xx in range(7, 19):
        yy = 19 if 10 <= xx <= 15 else 18
        put_px(img, xx, yy, drk[0])
        put_px(img, xx, yy + 1, irn[1])

    # Tilted Belly-Shaped Amber Beer Jug (tilted forward-right toward x=21, y=17)
    # Jug center around (12.5, 13.0), tilted axis pointing down-right toward lip (21, 16)
    # Draw belly body using rotated elliptical equation + neck + thick lip
    angle = 0.52  # ~30 degrees forward-right tilt
    ca, sa = math.cos(angle), math.sin(angle)

    jug_pixels = set()
    for y in range(4, 22):
        for x in range(4, 23):
            # Transform relative to belly center (12.0, 12.5)
            dx = x - 12.0
            dy = y - 12.5
            u = dx * ca + dy * sa      # along tilt axis (toward spout is +u)
            v = -dx * sa + dy * ca     # perpendicular to tilt axis (-v is top/upper side)

            # Belly bulb (-6.0 <= u <= 4.5)
            in_belly = (u / 5.6) ** 2 + (v / 4.8) ** 2 <= 1.0
            # Narrowing neck (3.5 <= u <= 7.2)
            in_neck = (3.2 <= u <= 7.2) and (abs(v - 0.3) <= 2.2)
            # Flared thick pouring lip at front end (6.8 <= u <= 8.8)
            in_lip = (6.8 <= u <= 8.8) and (-2.4 <= v <= 2.8)

            if in_belly or in_neck or in_lip:
                jug_pixels.add((x, y))

    # Shade jug interior and outline with amber/darkwood/yellow highlight ramp
    for (x, y) in jug_pixels:
        is_edge = any((x + nx, y + ny) not in jug_pixels for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        dx = x - 12.0
        dy = y - 12.5
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca

        if is_edge:
            # Outline with darkest shade of amber ramp
            put_px(img, x, y, amb[0])
        else:
            # 3/4 top-left lighting across the rounded amber ceramic/glass belly
            # Upper-left top plane is bright golden-amber; lower-right belly is deep rich amber
            light = -0.55 * (x - 12.0) - 0.75 * (y - 12.0)
            if u > 6.6:
                # Thick ceramic/amber lip shading
                col = amb[4] if v < 0 else amb[2]
            elif light > 3.2:
                col = gld[4]  # Specular gleam on upper-left top plane of belly
            elif light > 1.4:
                col = amb[5]
            elif light > -0.6:
                col = amb[4]
            elif light > -2.5:
                col = amb[3]
            elif light > -4.2:
                col = amb[2]
            else:
                col = amb[1]
            put_px(img, x, y, col)

    # Decorative dwarven copper/brass neck band around tilted jug neck
    for (x, y) in jug_pixels:
        dx = x - 12.0
        dy = y - 12.5
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        if 3.6 <= u <= 4.7 and abs(v - 0.2) <= 2.3:
            is_edge = any((x + nx, y + ny) not in jug_pixels for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if not is_edge:
                put_px(img, x, y, gld[4] if v < 0 else gld[2])

    # Thick lip dark spout opening & amber beer trickle poised over the mug (around x=20..21, y=15..18)
    put_px(img, 20, 15, amb[0])
    put_px(img, 20, 16, amb[1])
    put_px(img, 21, 15, amb[5])  # Thick upper lip highlight
    put_px(img, 21, 16, amb[3])  # Thick lower lip spout
    put_px(img, 21, 17, amb[0])
    # Golden beer stream/droplet pouring straight into the copper mug below
    put_px(img, 21, 18, gld[4])
    put_px(img, 21, 19, amb[4])
    put_px(img, 21, 20, gld[5])

    # Loop Handle Uppermost on top ridge of the tilted jug (x=10..16, y=2..6)
    handle_arc = [
        (10, 6, amb[0]), (10, 5, amb[0]), (11, 4, amb[0]), (12, 3, amb[0]),
        (13, 3, amb[0]), (14, 3, amb[0]), (15, 4, amb[0]), (16, 5, amb[0]), (16, 6, amb[0]),
        # Inner loop thickness with top-left highlight
        (11, 5, amb[5]), (12, 4, gld[4]), (13, 4, amb[5]), (14, 4, amb[4]), (15, 5, amb[3]),
        (11, 6, amb[4]), (15, 6, amb[2]),
    ]
    for hx, hy, hc in handle_arc:
        put_px(img, hx, hy, hc)

    # Front Iron Fork Post & Trunnion Pivot (x=13..15, y=12..27) overlapping front of jug cradle
    # Trunnion pivot boss bolted to cradle strap on jug's side (x=13..15, y=12..14)
    fill_rect(img, 13, 12, 15, 14, drk[0])
    put_px(img, 14, 13, gld[4])  # Brass pivot pin
    # Forked Y-arms holding the pivot (y=13..16)
    put_px(img, 12, 13, drk[0])
    put_px(img, 12, 14, irn[4])
    put_px(img, 13, 15, irn[3])
    put_px(img, 16, 13, drk[0])
    put_px(img, 16, 14, irn[2])
    put_px(img, 15, 15, irn[2])
    # Upright front iron column down to base (x=13..15, y=16..27)
    for ry in range(16, 27):
        put_px(img, 13, ry, drk[0])
        put_px(img, 14, ry, irn[4] if ry < 21 else irn[3])
        put_px(img, 15, ry, drk[0])
    # Flanged post foot at y=27
    hline(img, 12, 16, 27, drk[0])
    put_px(img, 13, 27, irn[3])
    put_px(img, 14, 27, irn[2])

    # Copper Mug positioned directly under the jug's thick lip (x=18..26, y=19..27)
    # 3/4 Top open rim of mug with foamy beer head (y=19..21, x=18..24)
    hline(img, 19, 23, 19, cop[0])
    put_px(img, 18, 20, cop[0])
    put_px(img, 24, 20, cop[0])
    # Foamy cream beer head visible inside the 3/4 top opening
    put_px(img, 19, 20, crm[6])
    put_px(img, 20, 20, crm[6])
    put_px(img, 21, 20, crm[5])
    put_px(img, 22, 20, crm[5])
    put_px(img, 23, 20, crm[4])
    # Front copper rim lip (y=21)
    put_px(img, 18, 21, cop[0])
    put_px(img, 19, 21, cop[5])
    put_px(img, 20, 21, cop[4])
    put_px(img, 21, 21, crm[6])  # Tiny foam drip over rim
    put_px(img, 22, 21, cop[3])
    put_px(img, 23, 21, cop[2])
    put_px(img, 24, 21, cop[0])

    # Cylindrical copper mug body (y=22..26, x=18..24)
    for ry in range(22, 27):
        put_px(img, 18, ry, cop[0])
        put_px(img, 19, ry, cop[5] if ry != 24 else gld[4])
        put_px(img, 20, ry, cop[4] if ry != 24 else cop[5])
        put_px(img, 21, ry, cop[3])
        put_px(img, 22, ry, cop[2])
        put_px(img, 23, ry, cop[1])
        put_px(img, 24, ry, cop[0])
    hline(img, 19, 23, 27, cop[0])

    # Copper mug side D-handle on the right (x=25..26, y=22..25)
    put_px(img, 25, 22, cop[0])
    put_px(img, 26, 22, cop[0])
    put_px(img, 26, 23, cop[3])
    put_px(img, 27, 23, cop[0])
    put_px(img, 26, 24, cop[2])
    put_px(img, 27, 24, cop[0])
    put_px(img, 25, 25, cop[0])
    put_px(img, 26, 25, cop[0])

    return img


def make_copper_wash_boiler():
    """32x32 px: Broad oval copper wash boiler on 4 stubby feet, square iron handles, cream linen over rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    shd = PAL["ink"]
    cop = PAL["orange"]
    brz = PAL["rooftile"]
    irn = PAL["steel"]
    drk = PAL["kuro"]
    wat = PAL["glass"]
    crm = PAL["cream"]

    # Soft opaque contact shadow beneath boiler & 4 stubby feet (y=26..29)
    fill_ellipse(img, 15.5, 27.8, 12.5, 2.2, shd[0])
    fill_ellipse(img, 15.5, 27.5, 9.5, 1.4, shd[1])

    # Back two stubby iron/copper feet peeking slightly under rear-side curves (y=25..26)
    # Back-left foot (x=6..8, y=25..26) & Back-right foot (x=23..25, y=25..26)
    fill_rect(img, 6, 25, 8, 26, drk[0])
    put_px(img, 7, 25, irn[2])
    fill_rect(img, 23, 25, 25, 26, drk[0])
    put_px(img, 24, 25, irn[1])

    # Square Iron Side Handles sticking out left (x=1..4, y=12..17) and right (x=27..30, y=12..17)
    # Left square iron handle + mounting bracket
    fill_rect(img, 1, 12, 4, 17, drk[0])
    hline(img, 2, 4, 12, irn[4])
    vline(img, 1, 13, 16, irn[4])
    put_px(img, 1, 12, drk[0])
    put_px(img, 1, 17, drk[0])
    # Hollow inside of square iron loop
    fill_rect(img, 2, 14, 3, 15, (0, 0, 0, 0))
    put_px(img, 2, 13, irn[2])
    put_px(img, 3, 13, irn[2])
    put_px(img, 2, 16, irn[3])
    put_px(img, 3, 16, irn[2])

    # Right square iron handle + mounting bracket
    fill_rect(img, 27, 12, 30, 17, drk[0])
    hline(img, 27, 29, 12, irn[3])
    vline(img, 30, 13, 16, irn[2])
    put_px(img, 30, 12, drk[0])
    put_px(img, 30, 17, drk[0])
    fill_rect(img, 28, 14, 29, 15, (0, 0, 0, 0))
    put_px(img, 28, 13, irn[1])
    put_px(img, 29, 13, irn[1])
    put_px(img, 28, 16, irn[2])
    put_px(img, 29, 16, irn[1])

    # Broad Oval Copper Wash Boiler Body (x=4..27, top ellipse centered at (15.5, 10.5), rx=11.5, ry=5.2)
    # Bottom curve centered at (15.5, 22.0), rx=10.5, ry=4.5
    body_pixels = set()
    for y in range(5, 27):
        for x in range(4, 28):
            # Top ellipse test
            top_d = ((x - 15.5) / 11.5) ** 2 + ((y - 10.5) / 5.2) ** 2
            # Bottom ellipse test
            bot_d = ((x - 15.5) / 10.5) ** 2 + ((y - 22.0) / 4.5) ** 2
            # Tapered side walls between y=10.5 and y=22.0
            if 10.5 <= y <= 22.0:
                t = (y - 10.5) / 11.5
                rx_y = 11.5 * (1.0 - t) + 10.5 * t
                in_mid = abs(x - 15.5) <= rx_y
            else:
                in_mid = False

            if top_d <= 1.0 or (y >= 10.5 and bot_d <= 1.0) or in_mid:
                body_pixels.add((x, y))

    # Draw copper body front & lower wall first
    for (x, y) in body_pixels:
        is_edge = any((x + nx, y + ny) not in body_pixels for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put_px(img, x, y, cop[0])
        else:
            # Cylindrical horizontal shading across broad oval copper wall (light from top-left)
            nx = (x - 15.5) / 11.5
            # Specular vertical sheen band around x=8..11
            if -0.68 <= nx <= -0.35:
                shade = 5 if y < 19 else 4
            elif nx < -0.68:
                shade = 3
            elif nx < 0.05:
                shade = 4 if y < 20 else 3
            elif nx < 0.45:
                shade = 3 if y < 21 else 2
            elif nx < 0.75:
                shade = 2
            else:
                shade = 1
            put_px(img, x, y, cop[shade])

    # Decorative hammered waist rib & rivets around middle of copper boiler (around y=17..20 following oval curve)
    for x in range(5, 27):
        dx_norm = (x - 15.5) / 11.0
        if abs(dx_norm) <= 0.96:
            ry = int(round(17.2 + 2.6 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
            if (x, ry) in body_pixels and (x, ry + 1) in body_pixels:
                # Upper bright crease & lower shadow crease of rolled copper bead
                put_px(img, x, ry, cop[5] if x < 17 else cop[3])
                put_px(img, x, ry + 1, brz[2] if x < 18 else cop[0])

    # Iron handle mounting plates riveted onto left/right sides of copper tub
    for mx, s_hi in [(4, 3), (5, 4), (26, 2), (27, 1)]:
        for my in range(13, 17):
            put_px(img, mx, my, drk[0] if mx in (4, 27) else irn[s_hi])

    # 3/4 Top Open Rim & Soapy Wash Water Interior (centered at 15.5, 10.5)
    # Rolled outer & inner copper rim (rx=11.5->9.6, ry=5.2->3.8)
    for y in range(5, 17):
        for x in range(4, 28):
            outer_d = ((x - 15.5) / 11.5) ** 2 + ((y - 10.5) / 5.2) ** 2
            inner_d = ((x - 15.5) / 9.6) ** 2 + ((y - 10.5) / 3.7) ** 2
            if outer_d <= 1.0:
                if outer_d > 0.83:
                    put_px(img, x, y, cop[0])  # Outer rim outline
                elif inner_d > 1.0:
                    # Rolled copper rim top surface (bright on top-left & front-left, shaded right)
                    if x + y < 25:
                        put_px(img, x, y, cop[5])
                    elif x < 20:
                        put_px(img, x, y, cop[4])
                    else:
                        put_px(img, x, y, cop[3])
                elif inner_d > 0.80:
                    # Inner rim lip dividing copper wall from interior
                    put_px(img, x, y, cop[0] if y < 11 else cop[2])
                else:
                    # Inside boiler: shaded rear copper inner wall at top, warm soapy water below y >= 9
                    water_d = ((x - 15.5) / 9.0) ** 2 + ((y - 11.3) / 3.0) ** 2
                    if water_d <= 1.0 and y >= 8:
                        # Soapy wash water surface with suds highlights
                        if (x + y) % 5 == 0 and 8 <= x <= 21 and 9 <= y <= 12:
                            put_px(img, x, y, PAL["coolwhite"][4])
                        elif x < 15 and y < 12:
                            put_px(img, x, y, wat[5])
                        elif x < 20:
                            put_px(img, x, y, wat[4])
                        else:
                            put_px(img, x, y, wat[3])
                    else:
                        # Inner back copper wall above waterline (lit on right from top-left light!)
                        put_px(img, x, y, cop[1] if x < 14 else (cop[2] if x < 19 else cop[3]))

    # Front two stubby riveted iron feet supporting the lower oval base (y=24..28)
    # Front-left foot (x=8..11, y=24..28)
    fill_rect(img, 8, 25, 11, 28, drk[0])
    put_px(img, 9, 25, irn[4])
    put_px(img, 10, 25, irn[3])
    put_px(img, 9, 26, irn[4])
    put_px(img, 10, 26, irn[2])
    put_px(img, 9, 27, irn[3])
    put_px(img, 10, 27, irn[2])

    # Front-right foot (x=20..23, y=24..28)
    fill_rect(img, 20, 25, 23, 28, drk[0])
    put_px(img, 21, 25, irn[3])
    put_px(img, 22, 25, irn[2])
    put_px(img, 21, 26, irn[3])
    put_px(img, 22, 26, irn[1])
    put_px(img, 21, 27, irn[2])
    put_px(img, 22, 27, irn[1])

    # Length of Cream Linen Folded Over the Open Front-Right Rim (x=15..23, y=10..23)
    # Starts dipped/tucked just inside the open rim (y=10..13), arches smoothly over the front copper lip (y=13..15),
    # and hangs down the curved front face in two layered folds to y=23.
    linen_mask = {}
    # Inner tail draped over inner rim edge (y=10..13, x=16..22)
    for y in range(10, 14):
        for x in range(16, 23):
            if y == 10 and (x == 16 or x == 22):
                continue
            linen_mask[(x, y)] = "top_fold"
    # Front hanging cloth panel (y=14..22, x=15..22, slightly wider softly pleated bottom hem)
    for y in range(14, 23):
        x_start = 15 if y >= 15 else 16
        x_end = 22
        if y == 22:
            # Wavy pleated hem
            for x in range(15, 23):
                if x not in (19,):
                    linen_mask[(x, y)] = "hem"
        else:
            for x in range(x_start, x_end + 1):
                linen_mask[(x, y)] = "front"
    # Extra lower left drape pleat at y=23, x=16..18
    for x in range(16, 19):
        linen_mask[(x, 23)] = "hem"

    # Cast soft contact shadow of hanging linen onto copper boiler body (1px right & 1px below)
    for (lx, ly) in linen_mask:
        if ly >= 15:
            for sx, sy in [(lx + 1, ly), (lx, ly + 1), (lx + 1, ly + 1)]:
                if (sx, sy) not in linen_mask and (sx, sy) in body_pixels:
                    put_px(img, sx, sy, cop[1] if sx < 24 else cop[0])

    # Render cream linen with darkest cream ramp outline (crm[0]) and 5 shades of soft folds
    for (lx, ly), part in linen_mask.items():
        is_edge = any((lx + nx, ly + ny) not in linen_mask for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put_px(img, lx, ly, crm[0])
        else:
            if ly <= 12:
                # Inner slope dipping toward tub interior
                put_px(img, lx, ly, crm[4] if lx < 19 else crm[3])
            elif ly in (13, 14):
                # Brightest top-lit crest where linen folds over the rounded rim
                put_px(img, lx, ly, crm[6] if lx < 20 else crm[5])
            else:
                # Vertical pleat folds hanging down front of boiler
                if lx in (16, 17):
                    put_px(img, lx, ly, crm[6] if ly < 19 else crm[5])
                elif lx == 18:
                    # Vertical fold crease
                    put_px(img, lx, ly, crm[3] if ly < 20 else crm[2])
                elif lx in (19, 20):
                    # Second pleat ridge
                    put_px(img, lx, ly, crm[5] if ly < 19 else crm[4])
                else:
                    # Right shaded edge of cloth
                    put_px(img, lx, ly, crm[3] if ly < 19 else crm[2])

    # Woven stripe accent near the bottom hem of the dwarven wash-linen (y=20..21)
    for lx in range(16, 22):
        wy = 21 if lx <= 18 else 20
        if (lx, wy) in linen_mask:
            is_edge = any((lx + nx, wy + ny) not in linen_mask for nx, ny in [(-1, 0), (1, 0), (0, -1), (0, 1)])
            if not is_edge:
                put_px(img, lx, wy, crm[2] if lx == 18 else crm[3])

    return img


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-pyramid-lunch-locker", (32, 48), make_pyramid_lunch_locker()),
        ("fa-dwarven-beer-jug-fountain", (32, 32), make_beer_jug_fountain()),
        ("fa-dwarven-copper-wash-boiler", (32, 32), make_copper_wash_boiler()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()