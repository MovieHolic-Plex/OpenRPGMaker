import math
import os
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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height and color is not None:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def draw_line_px(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        px(img, x, y, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_single_copper_u_handle(img, x0, y0):
    """Draw one 9x14 px U-shaped copper tub handle lying flat in 3/4 top-down view."""
    cu = PAL["orange"]
    st = PAL["steel"]
    sh = PAL["asphalt"][0]

    cmap = {
        "0": cu[0],
        "1": cu[1],
        "2": cu[2],
        "3": cu[3],
        "4": cu[4],
        "5": cu[5],
        "R": st[6],
        "r": st[2],
        "S": sh,
    }

    # Two 4x4 round riveted mounting plates at top (dy=0..3) separated by 1px gap,
    # two cylindrical copper legs with 3px open U-gap (dy=4..7),
    # and a thick 3/4-perspective bottom U-bend (top plane dy=9..10, front face dy=11).
    rows = [
        ".00...00.",
        "0530.0530",
        "04R1.04R1",
        "0210.0120",
        "040S.S040",
        "051...140",
        "041...140",
        "040...030",
        "043000330",
        "045554430",
        "034333320",
        ".0221120S",
        ".S00000S.",
        "..SSSSS..",
    ]

    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, x0 + dx, y0 + dy, cmap[ch])

    # Add subtle rivet base shading so rivets pop cleanly on the mounting plates
    px(img, x0 + 2, y0 + 1, cu[4])
    px(img, x0 + 7, y0 + 1, cu[4])
    px(img, x0 + 3, y0 + 2, st[2])
    px(img, x0 + 8, y0 + 2, st[2])


def make_copper_tub_handles():
    """fa-copper-tub-handles: exactly 32x16 px.
    Three separate U-shaped copper tub handles with round mounting plates and rivets,
    tied together with a short string, lying flat in 3/4 top-down view.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    sh = PAL["asphalt"][0]
    tw = PAL["straw"]

    # Ground contact shadow bridging under the bundled middle where string pulls them close
    for x in (10, 20):
        px(img, x, 9, sh)
        px(img, x, 10, sh)

    # Three separate U-shaped copper handles with 1px separation gaps at x=10 and x=20
    draw_single_copper_u_handle(img, 1, 1)
    draw_single_copper_u_handle(img, 11, 2)
    draw_single_copper_u_handle(img, 21, 1)

    # Back pass of the short twine loop running behind the inner legs (visible in gaps)
    for x in (9, 10, 14, 15, 16, 20, 21):
        px(img, x, 6, tw[0])
    for x in (10, 14, 15, 16, 20):
        px(img, x, 7, tw[2])

    # Front taut hemp/straw string wrapping through the three U-openings (x=7..23)
    hspan(img, 7, 23, 7, tw[0])
    hspan(img, 7, 23, 8, tw[4])
    hspan(img, 7, 23, 9, tw[0])

    # Shade twine cylindrical curvature & wrap turns around the copper legs
    for x in (7, 8, 12, 13, 17, 18, 22, 23):
        px(img, x, 8, tw[3])
    for x in (9, 11, 19, 21):
        px(img, x, 8, tw[5])
    px(img, 6, 8, tw[0])
    px(img, 24, 8, tw[0])

    # Central knot tying the short string together (x=14..16, y=6..11)
    px(img, 15, 6, tw[0])
    px(img, 14, 7, tw[3])
    px(img, 15, 7, tw[5])
    px(img, 16, 7, tw[2])
    px(img, 14, 8, tw[4])
    px(img, 15, 8, tw[5])
    px(img, 16, 8, tw[3])
    px(img, 14, 9, tw[1])
    px(img, 15, 9, tw[2])
    px(img, 16, 9, tw[1])

    # Two short loose twine ends hanging from the knot
    px(img, 14, 10, tw[3])
    px(img, 13, 10, tw[0])
    px(img, 14, 11, tw[0])
    px(img, 16, 10, tw[4])
    px(img, 17, 10, tw[0])
    px(img, 16, 11, tw[1])
    px(img, 17, 11, tw[0])

    return img


def draw_spoked_wheel_13(img, x0, y0, is_far=False):
    """Draw a 13x13 spoked iron cartwheel with 8 spokes, 3x3 hub, and 28 open gap pixels."""
    st = PAL["steel"]
    kr = PAL["kuro"]

    outline = kr[0] if is_far else st[0]
    inner_o = kr[1] if is_far else st[1]

    # "." leaves existing background untouched so open air or frame shows through spokes
    grid = [
        "....OOOOO....",
        "..OORRRRROO..",
        ".ORRo.S.oRRO.",
        ".ORoS.S.SoRO.",
        "ORo..SSS..oRO",
        "OR..SHHHS..RO",
        "ORSSSHCHSSSRO",
        "OR..SHHHS..RO",
        "ORo..SSS..oRO",
        ".ORoS.S.SoRO.",
        ".ORRo.S.oRRO.",
        "..OORRRRROO..",
        "....OOOOO....",
    ]

    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "O":
                col = outline
            elif ch == "o":
                col = inner_o
            elif ch == "R":
                # Top-left directional lighting on the iron tire/rim
                light_score = (6 - dx) + (6 - dy)
                if is_far:
                    if light_score >= 4:
                        col = st[3]
                    elif light_score >= -1:
                        col = st[2]
                    else:
                        col = st[1]
                else:
                    if light_score >= 5:
                        col = st[5]
                    elif light_score >= 1:
                        col = st[4]
                    elif light_score >= -3:
                        col = st[3]
                    else:
                        col = st[2]
            elif ch == "S":
                if is_far:
                    col = st[2] if (dx + dy) <= 12 else st[1]
                else:
                    col = st[4] if (dx + dy) <= 11 else st[3]
            elif ch == "H":
                if is_far:
                    col = st[3] if (dx <= 6 and dy <= 6) else st[1]
                else:
                    col = st[5] if (dx <= 6 and dy <= 6) else st[2]
            elif ch == "C":
                col = st[4] if is_far else st[6]
            px(img, x0 + dx, y0 + dy, col)


def make_iron_handcart_seat():
    """fa-iron-handcart-seat: exactly 32x32 px.
    Simple wooden seat bolted on top of a small iron handcart frame with two spoked
    wheels at the sides, a short push bar at the back, and a low footrest in front,
    seen from the side at an angle in 3/4 top-down perspective.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    kr = PAL["kuro"]
    wd = PAL["cedar"]
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadows on the ground under wheels, chassis & front rest skid
    hspan(img, 7, 13, 24, sh0)
    hspan(img, 8, 12, 25, sh1)
    hspan(img, 13, 21, 28, sh0)
    hspan(img, 14, 20, 29, sh0)
    hspan(img, 15, 19, 28, sh1)
    hspan(img, 24, 28, 26, sh0)
    hspan(img, 25, 27, 27, sh1)

    # 2. Far-side spoked iron wheel (13x13 at x=3..15, y=12..24; hub at (9, 18))
    draw_spoked_wheel_13(img, 3, 12, is_far=True)

    # 3. Far-side iron chassis, cross-axle & far push-bar strut (back-left)
    # Iron cross-axle connecting far hub (9, 18) to near hub (17, 22)
    draw_line_px(img, 10, 18, 16, 21, kr[0])
    draw_line_px(img, 10, 19, 16, 22, st[2])
    draw_line_px(img, 10, 20, 16, 23, kr[0])

    # Far axle hanger under seat
    draw_line_px(img, 10, 13, 9, 17, kr[0])
    draw_line_px(img, 11, 13, 10, 17, st[2])

    # Far rear push-bar upright tube: rises from (10, 10) up-left to (5, 4)
    draw_line_px(img, 5, 4, 10, 9, st[0])
    draw_line_px(img, 5, 5, 10, 10, st[3])
    draw_line_px(img, 6, 6, 10, 11, st[0])

    # 4. Projecting front iron frame, broad 3/4 footrest & front support skid (front-right)
    # Far front frame arm dropping from under seat front (19, 13) to footrest (24, 18)
    draw_line_px(img, 19, 13, 24, 18, st[0])
    draw_line_px(img, 19, 14, 24, 19, st[3])

    # Near front frame arm dropping from near iron rail (23, 16) to footrest (27, 21)
    draw_line_px(img, 22, 16, 26, 21, st[0])
    draw_line_px(img, 23, 16, 27, 21, st[4])
    draw_line_px(img, 23, 17, 26, 21, st[2])

    # 3/4 top-down footrest platform (parallelogram top plane y=18..21 + front/side lip y=22..23)
    hspan(img, 22, 27, 17, st[0])
    hspan(img, 22, 27, 18, st[4])
    px(img, 21, 18, st[0])
    px(img, 28, 18, st[0])

    hspan(img, 23, 28, 19, st[3])
    px(img, 22, 19, st[0])
    px(img, 25, 19, st[1])  # slatted tread groove
    px(img, 29, 19, st[0])

    hspan(img, 24, 29, 20, st[4])
    px(img, 23, 20, st[0])
    px(img, 26, 20, st[1])  # slatted tread groove
    px(img, 30, 20, st[0])

    hspan(img, 25, 29, 21, st[3])
    px(img, 24, 21, st[0])
    px(img, 30, 21, st[0])

    # Front/near vertical thickness edge of iron footrest
    hspan(img, 24, 29, 22, st[1])
    px(img, 23, 22, st[0])
    px(img, 30, 22, st[0])
    hspan(img, 24, 29, 23, st[0])

    # Forged iron front support leg/skid under footrest (keeps parked handcart level)
    px(img, 25, 23, st[0])
    px(img, 26, 23, st[2])
    px(img, 27, 23, st[0])
    px(img, 25, 24, st[0])
    px(img, 26, 24, st[3])
    px(img, 27, 24, st[1])
    px(img, 28, 24, st[0])
    px(img, 25, 25, st[0])
    px(img, 26, 25, st[2])
    px(img, 27, 25, st[2])
    px(img, 28, 25, st[0])
    hspan(img, 25, 28, 26, st[0])

    # 5. Near-side iron handcart chassis frame & near push-bar strut + transverse push handle
    # Near horizontal iron frame beam under the wooden seat (x=13..23, y=15..17)
    hspan(img, 13, 23, 15, st[0])
    hspan(img, 13, 23, 16, st[3])
    px(img, 12, 16, st[0])
    px(img, 24, 16, st[0])
    hspan(img, 13, 23, 17, st[1])
    px(img, 12, 17, st[0])
    px(img, 24, 17, st[0])

    # Near axle bracket arms converging down to near wheel hub (17, 22)
    draw_line_px(img, 14, 17, 16, 21, st[0])
    draw_line_px(img, 15, 17, 17, 21, st[3])
    draw_line_px(img, 20, 17, 18, 21, st[2])
    draw_line_px(img, 21, 17, 19, 21, st[0])

    # Near rear push-bar strut rising from (13, 14) up-left to (8, 8)
    draw_line_px(img, 8, 8, 13, 13, st[0])
    draw_line_px(img, 8, 9, 13, 14, st[5])
    draw_line_px(img, 8, 10, 12, 14, st[2])
    draw_line_px(img, 7, 10, 12, 15, st[0])

    # Short transverse push handle bar connecting (4, 3)..(5, 4) across to (8, 8)..(9, 9)
    px(img, 4, 3, st[0])
    px(img, 5, 3, st[0])
    px(img, 3, 4, st[0])
    px(img, 4, 4, st[6])
    px(img, 5, 4, st[5])
    px(img, 6, 4, st[0])
    px(img, 4, 5, st[0])
    px(img, 5, 5, st[4])
    px(img, 6, 5, st[5])
    px(img, 7, 5, st[0])
    px(img, 5, 6, st[0])
    px(img, 6, 6, st[3])
    px(img, 7, 6, st[5])
    px(img, 8, 6, st[0])
    px(img, 6, 7, st[0])
    px(img, 7, 7, st[3])
    px(img, 8, 7, st[6])
    px(img, 9, 7, st[0])
    px(img, 7, 8, st[0])
    px(img, 8, 8, st[4])
    px(img, 9, 8, st[3])
    px(img, 10, 8, st[0])
    px(img, 8, 9, st[0])
    px(img, 9, 9, st[0])

    # 6. Simple wooden plank seat bolted on top of the iron frame (3/4 top plane + 2px skirt)
    # Far top outline
    hspan(img, 9, 19, 8, wd[0])

    # Top plane (y=9..12): 3 distinct horizontal planks with top-left wood highlight & grain
    # Plank 1 (far plank, y=9)
    px(img, 9, 9, wd[0])
    hspan(img, 10, 19, 9, wd[5])
    px(img, 11, 9, wd[6])
    px(img, 12, 9, wd[6])
    px(img, 16, 9, wd[4])
    px(img, 20, 9, wd[0])

    # Plank seam / Plank 2 upper (y=10)
    px(img, 10, 10, wd[0])
    hspan(img, 11, 20, 10, wd[3])
    px(img, 12, 10, wd[4])
    px(img, 13, 10, wd[5])
    px(img, 18, 10, wd[2])
    px(img, 21, 10, wd[0])

    # Plank 2 lower (y=11)
    px(img, 11, 11, wd[0])
    hspan(img, 12, 21, 11, wd[4])
    px(img, 13, 11, wd[5])
    px(img, 14, 11, wd[5])
    px(img, 19, 11, wd[3])
    px(img, 22, 11, wd[0])

    # Plank 3 (near plank, y=12)
    px(img, 12, 12, wd[0])
    hspan(img, 13, 22, 12, wd[4])
    px(img, 13, 12, wd[5])
    px(img, 16, 12, wd[3])
    px(img, 17, 12, wd[3])
    px(img, 22, 12, wd[3])
    px(img, 23, 12, wd[0])

    # Left-rear visible vertical bevel of wooden seat slab (lit from top-left)
    px(img, 9, 10, wd[0])
    px(img, 10, 11, wd[3])
    px(img, 9, 11, wd[0])
    px(img, 11, 12, wd[3])
    px(img, 10, 12, wd[0])
    px(img, 12, 13, wd[2])
    px(img, 11, 13, wd[0])

    # Near-side vertical wooden plank thickness (y=13..14, outline y=15)
    hspan(img, 13, 23, 13, wd[2])
    px(img, 13, 13, wd[3])
    px(img, 14, 13, wd[3])
    px(img, 24, 13, wd[0])

    hspan(img, 13, 23, 14, wd[1])
    px(img, 12, 14, wd[0])
    px(img, 24, 14, wd[0])

    hspan(img, 13, 23, 15, wd[0])

    # Four steel carriage bolts visibly bolting the wooden seat corners onto the iron frame
    px(img, 11, 9, st[6])
    px(img, 18, 9, st[5])
    px(img, 14, 12, st[6])
    px(img, 21, 12, st[5])

    # Two iron bolt clamps along the near side joining wooden seat to iron chassis rail
    px(img, 15, 14, st[4])
    px(img, 15, 15, st[2])
    px(img, 21, 14, st[4])
    px(img, 21, 15, st[2])

    # 7. Near-side spoked iron wheel in foreground (13x13 at x=11..23, y=16..28; hub at (17, 22))
    draw_spoked_wheel_13(img, 11, 16, is_far=False)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-tub-handles", (32, 16), make_copper_tub_handles()),
        ("fa-iron-handcart-seat", (32, 32), make_iron_handcart_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()