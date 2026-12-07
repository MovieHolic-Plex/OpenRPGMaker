import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color ({r},{g},{b}) at ({x},{y}) not in palette")


def draw_folded_ice_chair():
    """
    16x32 px: A low red canvas ice-fishing chair stands open on crossed ash legs,
    with snow along its straight backrest and a deep sag in the front of the seat.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    red = PAL["red"]
    ash = PAL["cedar"]
    snow = PAL["coolwhite"]
    white = PAL["white"]
    steel = PAL["steel"]
    shd = PAL["tile"]

    # Soft opaque contact shadow on snow/ice ground (y=26..30)
    hline(img, 3, 12, 27, shd[2])
    hline(img, 2, 13, 28, shd[1])
    hline(img, 2, 13, 29, shd[1])
    hline(img, 4, 11, 30, shd[2])
    # Center deeper shadow under crossed legs
    hline(img, 4, 11, 28, shd[0])
    hline(img, 5, 10, 29, shd[0])

    # Rear ash wood posts rising behind seat into backrest (x=2..3 left, x=12..13 right)
    # Left upright post (lit from top-left)
    for y in range(5, 16):
        put(img, 1, y, ash[0])
        put(img, 2, y, ash[5] if y < 11 else ash[4])
        put(img, 3, y, ash[0])
    # Right upright post (slightly more shaded)
    for y in range(5, 16):
        put(img, 12, y, ash[0])
        put(img, 13, y, ash[4] if y < 11 else ash[3])
        put(img, 14, y, ash[0])

    # Straight red canvas backrest slung between rear posts (y=5..13, x=3..12)
    for y in range(6, 14):
        for x in range(3, 13):
            if y == 13:
                col = red[0]
            elif y == 6:
                col = red[4]
            elif x <= 5 and y <= 9:
                col = red[4]
            elif x >= 11 or y >= 11:
                col = red[2]
            else:
                col = red[3]
            put(img, x, y, col)
    # Canvas pocket wraps around wood posts at y=6..12
    for y in range(6, 13):
        put(img, 1, y, red[0])
        put(img, 2, y, red[4] if y < 10 else red[3])
        put(img, 13, y, red[2] if y < 10 else red[1])
        put(img, 14, y, red[0])
    # Subtle fold tension lines across backrest
    put(img, 5, 8, red[4])
    put(img, 6, 9, red[4])
    put(img, 7, 9, red[2])
    put(img, 8, 10, red[2])
    put(img, 9, 10, red[1])
    put(img, 10, 9, red[2])

    # Snow resting along the straight top edge of the backrest (y=3..6)
    hline(img, 2, 13, 3, snow[0])
    put(img, 1, 4, snow[0])
    put(img, 14, 4, snow[0])
    # Snow top highlights & volume
    hline(img, 2, 13, 4, white[6])
    put(img, 12, 4, snow[4])
    put(img, 13, 4, snow[3])
    hline(img, 2, 13, 5, snow[4])
    put(img, 2, 5, white[6])
    put(img, 3, 5, snow[5])
    put(img, 4, 5, white[6])
    put(img, 8, 5, snow[5])
    put(img, 12, 5, snow[2])
    put(img, 13, 5, snow[2])
    # Clinging snow drips along backrest top seam (y=6)
    put(img, 3, 6, snow[3])
    put(img, 4, 6, snow[2])
    put(img, 5, 6, snow[1])
    put(img, 9, 6, snow[2])
    put(img, 10, 6, snow[1])
    put(img, 1, 5, snow[0])
    put(img, 14, 5, snow[0])

    # Exposed lower rear ash frame & crossbar behind legs (y=19..27)
    # Rear legs going down-backwards slightly inboard
    for i, y in enumerate(range(20, 28)):
        put(img, 3, y, ash[0])
        put(img, 4, y, ash[3] if y < 25 else ash[2])
        put(img, 11, y, ash[2] if y < 25 else ash[1])
        put(img, 12, y, ash[0])

    # Crossed ash legs in front/sides (X-frame visible beneath sagging seat, y=18..29)
    # Back X brace bar
    hline(img, 4, 11, 25, ash[1])
    hline(img, 4, 11, 26, ash[0])

    # Front X-crossed ash legs: diagonal 1 (top-left x=2,y=19 -> bottom-right x=13,y=29)
    # diagonal 2 (top-right x=13,y=19 -> bottom-left x=2,y=29)
    # Draw shadow/back diagonal first (top-right to bottom-left)
    for step in range(11):
        y = 19 + step
        x = 13 - step
        put(img, x - 1, y, ash[0])
        put(img, x, y, ash[4] if step > 5 else ash[3])
        put(img, x + 1, y, ash[0])

    # Draw foreground diagonal (top-left to bottom-right, lit from top-left)
    for step in range(11):
        y = 19 + step
        x = 2 + step
        put(img, x - 1, y, ash[0])
        put(img, x, y, ash[5] if step < 6 else ash[4])
        if step < 4:
            put(img, x, y, ash[6])
        put(img, x + 1, y, ash[2])
        if x + 2 <= 14:
            put(img, x + 2, y, ash[0])

    # Steel pivot rivet where the ash legs cross (around x=7..8, y=24)
    put(img, 7, 24, steel[5])
    put(img, 8, 24, steel[2])

    # Clean up leg feet resting on ground at y=28..29
    put(img, 1, 29, ash[0])
    put(img, 2, 29, ash[4])
    put(img, 3, 29, ash[0])
    put(img, 12, 29, ash[0])
    put(img, 13, 29, ash[3])
    put(img, 14, 29, ash[0])

    # Front wooden seat dowel ends poking out at left/right corners of front seat rail (y=18..19)
    rect(img, 1, 18, 2, 19, ash[0])
    put(img, 1, 18, ash[5])
    put(img, 2, 18, ash[6])
    put(img, 2, 19, ash[3])
    put(img, 0, 18, ash[0])
    put(img, 0, 19, ash[0])

    rect(img, 13, 18, 14, 19, ash[0])
    put(img, 13, 18, ash[4])
    put(img, 14, 18, ash[3])
    put(img, 13, 19, ash[2])
    put(img, 15, 18, ash[0])
    put(img, 15, 19, ash[0])

    # Seat top plane (3/4 top-down clearly visible! y=14..20)
    # Rear edge meets bottom of backrest at y=14, side edges angle forward from x=2..13 down to x=1..14 at y=18
    # And the center sags deeply down to y=22!
    # First draw the seat top bowl/concavity:
    for x in range(2, 14):
        # Distance from center (7.5)
        dist = abs(x - 7.5)
        # Front lip curve: high at sides (y=18), sagging deep in center (y=21)
        sag = int(round(3.2 * (1.0 - (dist / 6.0) ** 2)))
        front_top_y = 18 + sag
        rear_y = 14 + int(round(0.8 * (1.0 - (dist / 6.0) ** 2)))

        for y in range(14, front_top_y + 1):
            if y < rear_y:
                # Gap or dark recess under backrest
                col = red[0]
            else:
                # Shading inside sagging canvas bowl:
                # Left inner slope catches top-left light on its right-facing/upward slope,
                # deep center pocket is shaded, outer edges catch rim light
                if dist > 4.5:
                    col = red[4] if x < 8 else red[3]
                elif y == rear_y:
                    col = red[1]
                elif y >= front_top_y - 1:
                    col = red[3] if x <= 8 else red[2]
                else:
                    # Deep center concavity shadow vs lit inner right slope
                    if x in (5, 6, 7):
                        col = red[1]
                    elif x in (8, 9, 10):
                        col = red[2] if y < 17 else red[3]
                    else:
                        col = red[3]
            put(img, x, y, col)

        # Left and right canvas side hems (3/4 perspective side borders)
        put(img, 1, 16, red[0])
        put(img, 1, 17, red[0])
        put(img, 2, 15, red[4])
        put(img, 2, 16, red[5])
        put(img, 2, 17, red[4])

        put(img, 13, 15, red[2])
        put(img, 13, 16, red[3])
        put(img, 13, 17, red[2])
        put(img, 14, 16, red[0])
        put(img, 14, 17, red[0])

    # Deep sagging front apron / front edge thickness of canvas seat (y=18..23)
    # Gives strong 3D front face reading to the sag in the front of the seat
    for x in range(2, 14):
        dist = abs(x - 7.5)
        sag = int(round(3.2 * (1.0 - (dist / 6.0) ** 2)))
        lip_y = 18 + sag
        # Top highlight of front canvas lip
        if x <= 6:
            put(img, x, lip_y - 1, red[4])
            put(img, x, lip_y, red[3])
        elif x <= 9:
            # Deepest sag center highlight & thickness
            put(img, x, lip_y - 1, red[2])
            put(img, x, lip_y, red[4] if x == 7 else red[3])
        else:
            put(img, x, lip_y - 1, red[2])
            put(img, x, lip_y, red[1])
        # Front face thickness below lip + dark red outline
        put(img, x, lip_y + 1, red[1] if x <= 8 else red[0])
        put(img, x, lip_y + 2, red[0])

    # Add a tiny wisp of snow caught in the deep seat hollow / corner for icy atmosphere
    put(img, 7, 19, snow[3])
    put(img, 8, 19, snow[2])

    return img


def draw_snow_plough_scoop():
    """
    32x32 px: A broad red snow scoop rests mouth-forward, its squared U-shaped handle
    rising behind the pan and a thick line of snow clinging to the steel front lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    aka = PAL["aka"]
    steel = PAL["steel"]
    snow = PAL["coolwhite"]
    white = PAL["white"]
    shd = PAL["tile"]
    dark_s = PAL["kuro"]

    # Ground contact shadow beneath wide scoop pan (y=25..30)
    for y in range(25, 31):
        pad = 2 + (y - 25) if y > 27 else 3
        hline(img, pad, 31 - pad, y, shd[1] if y < 30 else shd[2])
    hline(img, 5, 26, 29, shd[0])
    hline(img, 3, 28, 28, shd[0])

    # Squared U-shaped steel tube handle rising behind the pan (y=1..14, x=7..24)
    # Top horizontal grip bar of squared U-handle (y=1..3, x=8..23)
    hline(img, 9, 22, 1, steel[0])
    hline(img, 8, 23, 2, steel[5])
    # Specular highlight on top-left of handle bar
    hline(img, 9, 17, 2, steel[6])
    # Dark grip sleeve or center wrap in dark steel/kuro for realism & readability
    hline(img, 12, 19, 1, dark_s[0])
    hline(img, 12, 19, 2, dark_s[4])
    hline(img, 13, 16, 2, dark_s[5])
    hline(img, 8, 23, 3, steel[2])
    hline(img, 12, 19, 3, dark_s[1])
    hline(img, 9, 22, 4, steel[0])

    # Squared corners of U-handle (x=7..9 and x=22..24 at y=2..4)
    put(img, 8, 1, steel[0])
    put(img, 7, 2, steel[0])
    put(img, 7, 3, steel[0])
    put(img, 8, 3, steel[5])
    put(img, 9, 3, steel[3])

    put(img, 23, 1, steel[0])
    put(img, 24, 2, steel[0])
    put(img, 24, 3, steel[0])
    put(img, 23, 3, steel[3])
    put(img, 22, 3, steel[2])

    # Left and right vertical/angled tubular uprights descending into back of scoop pan (y=4..13)
    for y in range(4, 14):
        # Left tube (x=7..9)
        put(img, 7, y, steel[0])
        put(img, 8, y, steel[5] if y < 10 else steel[4])
        put(img, 9, y, steel[2])
        put(img, 10, y, steel[0])
        # Right tube (x=21..24)
        put(img, 21, y, steel[0])
        put(img, 22, y, steel[4] if y < 9 else steel[3])
        put(img, 23, y, steel[2])
        put(img, 24, y, steel[0])

    # Center reinforcement cross-strut / bracket behind pan top (y=8..9)
    hline(img, 10, 21, 8, steel[0])
    hline(img, 10, 21, 9, steel[3])
    hline(img, 10, 15, 9, steel[4])
    hline(img, 10, 21, 10, steel[0])

    # Broad red snow scoop pan resting mouth-forward (3/4 top-down view, y=10..27)
    # Rear hood/backwall top plane (y=10..13, x=6..25) curving forward into flared side walls
    # Pan widens toward the front mouth: x=6..25 at back (y=11), widening to x=2..29 at front mouth (y=24)

    # First fill the interior floor & back wall of the open mouth-forward scoop pan
    for y in range(11, 26):
        t = (y - 11) / 14.0  # 0.0 at back, 1.0 at front mouth
        half_w = int(round(9.5 + 4.0 * t))
        cx_l = 15 - half_w
        cx_r = 16 + half_w

        for x in range(cx_l, cx_r + 1):
            # Outline of pan exterior sides
            if x == cx_l or x == cx_r:
                put(img, x, y, red[0])
            elif x == cx_l + 1:
                # Left thick rolled rim of pan (brightly lit from top-left)
                put(img, x, y, red[5] if y < 20 else red[4])
            elif x == cx_r - 1:
                # Right thick rolled rim of pan (medium lit top, shaded outer)
                put(img, x, y, red[3] if y < 19 else red[2])
            else:
                # Inside pan cavity!
                # Back wall drops steeply from y=12..16, then pan floor slopes forward to y=24
                if y <= 12:
                    # Top rear rim of scoop hood
                    col = red[4] if x < 18 else red[3]
                elif y <= 16:
                    # Steep curved inner back wall (in shadow under rear lip, deeper on left due to top-left light blocked by left wall)
                    if x < cx_l + 5:
                        col = red[1]
                    elif x > cx_r - 4:
                        col = red[3]
                    else:
                        col = red[2] if y > 14 else red[1]
                else:
                    # Sloping scoop floor catching top-left light toward center-right
                    if x < cx_l + 4:
                        # Cast shadow from left side wall inside scoop
                        col = red[1]
                    elif x < 14:
                        col = red[2]
                    elif x < 23:
                        col = red[3] if y < 22 else red[4]
                    else:
                        # Inner face of right wall catches top-left light!
                        col = red[4]
                put(img, x, y, col)

    # Top rear outline of scoop hood (y=10..11)
    hline(img, 6, 25, 10, red[0])
    hline(img, 7, 19, 11, red[5])
    hline(img, 20, 24, 11, red[4])
    hline(img, 7, 24, 12, red[3])
    # Front underside shadow of rear rolled rim inside scoop (y=13)
    hline(img, 7, 24, 13, red[0])

    # Handle mounting sockets / steel brackets bolted onto rear hood top (x=8..10, x=21..23, y=11..12)
    rect(img, 8, 11, 9, 12, steel[3])
    put(img, 8, 11, steel[5])
    put(img, 7, 11, steel[0])
    put(img, 10, 11, steel[0])

    rect(img, 22, 11, 23, 12, steel[2])
    put(img, 22, 11, steel[4])
    put(img, 21, 11, steel[0])
    put(img, 24, 11, steel[0])

    # Molded structural ribs stamped into the scoop floor (classic snow scoop detail!)
    # 3 longitudinal ribs running forward from y=15..23
    for rx in (11, 16, 21):
        for ry in range(15, 24):
            # Left side of rib lit, right side shaded
            put(img, rx - 1, ry, red[3] if rx == 11 else red[4])
            put(img, rx, ry, red[4] if rx == 11 else red[5])
            put(img, rx + 1, ry, red[1] if rx <= 16 else red[2])

    # Exterior side walls visible in 3/4 view (left wall slight outer edge, right wall shaded outer face)
    for y in range(13, 26):
        t = (y - 11) / 14.0
        half_w = int(round(9.5 + 4.0 * t))
        cx_l = 15 - half_w
        cx_r = 16 + half_w
        # Outer left wall bevel
        put(img, cx_l - 1, y, red[0])
        put(img, cx_l, y, red[3] if y < 21 else red[2])
        put(img, cx_l + 1, y, red[5])
        put(img, cx_l + 2, y, red[2])  # inner rim edge
        # Outer right wall face (shaded right side)
        put(img, cx_r - 2, y, red[3])  # top of right rim
        put(img, cx_r - 1, y, red[1])  # shaded right outer wall
        put(img, cx_r, y, red[1])
        put(img, cx_r + 1, y, red[0])

    # Residual frost/snow patches inside back corners of pan
    put(img, 8, 15, snow[2])
    put(img, 9, 15, snow[3])
    put(img, 8, 16, snow[3])
    put(img, 22, 15, snow[2])
    put(img, 23, 16, snow[1])

    # Heavy riveted steel wear-strip along the front lip of the mouth (y=24..28, x=2..29)
    # Drawn first, then thick clinging snow layered across most of it while keeping gleaming steel visible!
    hline(img, 2, 29, 24, steel[1])
    hline(img, 2, 29, 25, steel[4])
    hline(img, 3, 18, 25, steel[5])
    hline(img, 2, 29, 26, steel[3])
    hline(img, 20, 29, 26, steel[2])
    hline(img, 2, 29, 27, steel[1])
    hline(img, 3, 28, 28, steel[0])
    put(img, 1, 25, steel[0])
    put(img, 1, 26, steel[0])
    put(img, 30, 25, steel[0])
    put(img, 30, 26, steel[0])
    # Rivets along steel blade
    for rx in (5, 10, 15, 20, 25):
        put(img, rx, 25, steel[6])

    # Thick line of snow clinging to the steel front lip (y=22..28 across front mouth)
    # Chunky uneven ridge of packed snow overlapping the steel edge, leaving corners & lower steel bevel peeking out
    snow_heights = [
        # (x, top_y, bot_y)
        (3, 24, 26), (4, 23, 27), (5, 23, 27), (6, 22, 27), (7, 22, 28),
        (8, 23, 28), (9, 23, 27), (10, 22, 27), (11, 22, 28), (12, 22, 28),
        (13, 23, 28), (14, 23, 27), (15, 24, 26),  # small dip showing steel at y=27
        (16, 23, 27), (17, 22, 28), (18, 22, 28), (19, 22, 28), (20, 23, 27),
        (21, 23, 27), (22, 22, 28), (23, 23, 28), (24, 23, 27), (25, 24, 27),
        (26, 24, 26), (27, 25, 26)
    ]
    for sx, sy1, sy2 in snow_heights:
        # Dark snow outline on top back edge where needed against red floor
        put(img, sx, sy1 - 1, snow[1] if sx < 18 else snow[0])
        for sy in range(sy1, sy2 + 1):
            if sy == sy1:
                col = white[6] if sx < 21 else snow[5]
            elif sy == sy1 + 1:
                col = snow[5] if sx < 19 else snow[4]
            elif sy == sy2:
                col = snow[2] if sx < 16 else snow[1]
            else:
                col = snow[3] if sx < 18 else snow[2]
            put(img, sx, sy, col)
        # Bottom dark outline of overhanging snow clumps at y=28
        if sy2 == 28:
            put(img, sx, 29, snow[0])

    # Crisp bright specular snow peaks on left/center clumps
    for px, py in [(6, 22), (7, 22), (10, 22), (11, 22), (17, 22), (18, 22)]:
        put(img, px, py, white[6])

    # Make sure corners of steel lip clearly gleam at left (x=2..3) and right (x=27..29) and bottom gap (x=14..16)
    put(img, 2, 25, steel[6])
    put(img, 3, 25, steel[5])
    put(img, 2, 26, steel[4])
    put(img, 14, 27, steel[3])
    put(img, 15, 26, steel[5])
    put(img, 15, 27, steel[2])
    put(img, 27, 26, steel[3])
    put(img, 28, 25, steel[4])
    put(img, 28, 26, steel[2])
    put(img, 29, 25, steel[3])
    put(img, 29, 26, steel[1])

    return img


def draw_ptarmigan_snow_hollow():
    """
    16x16 px: A low oval mound of wind-packed snow has a bird-sized blue hollow
    opening toward the viewer and three large splayed tracks stamped into its front lip.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    snow = PAL["coolwhite"]
    white = PAL["white"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    tile = PAL["tile"]

    # Low oval mound of wind-packed snow filling most of 16x16 (x=0..15, y=2..14)
    # Soft contact shadow under front/right base of mound (y=13..15)
    hline(img, 3, 12, 14, tile[1])
    hline(img, 5, 11, 15, tile[2])

    # Build oval snow mound silhouette & 3/4 top-down shading (light from top-left)
    cx, cy = 7.5, 8.2
    rx, ry = 7.6, 5.8
    mound_mask = set()
    for y in range(2, 15):
        for x in range(0, 16):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                mound_mask.add((x, y))

    for (x, y) in mound_mask:
        # Check if border pixel of mound
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mound_mask:
                is_border = True
                break
        if is_border:
            # Top-left outline slightly softer cool dark, bottom-right darkest cool outline
            if y <= 5 and x <= 9:
                put(img, x, y, snow[1])
            elif y >= 13:
                put(img, x, y, tile[1])
            else:
                put(img, x, y, snow[0])
        else:
            # 3/4 top-down lighting across wind-packed snow dome + wind-ripple texture
            light_val = (7.5 - x) * 0.4 + (7.5 - y) * 0.9
            if light_val > 2.2:
                col = white[6]
            elif light_val > 0.6:
                col = snow[5]
            elif light_val > -1.0:
                col = snow[4]
            elif light_val > -2.5:
                col = snow[3]
            else:
                col = snow[2]
            put(img, x, y, col)

    # Wind-packed ridge ripples across upper left/top crust of mound
    hline(img, 3, 8, 3, white[6])
    hline(img, 2, 10, 4, white[6])
    put(img, 10, 4, snow[5])
    put(img, 11, 4, snow[4])
    # Subtle wind drift crest shadow line
    put(img, 3, 5, snow[4])
    put(img, 4, 5, snow[4])
    put(img, 11, 5, snow[3])
    put(img, 12, 6, snow[3])

    # Overhanging snow brow arch above the bird-sized hollow (y=4..6, x=4..11)
    hline(img, 5, 10, 4, white[6])
    put(img, 4, 5, white[6])
    put(img, 11, 5, snow[4])

    # Bird-sized blue hollow opening toward the viewer (center-upper front: x=4..11, y=5..9)
    # Recessed cave opening: deepest dark blue under top overhang, glowing ice-blue bounce toward base
    hollow_rows = {
        5: (5, 10),
        6: (4, 11),
        7: (4, 11),
        8: (4, 11),
        9: (5, 10),
    }
    for hy, (hx1, hx2) in hollow_rows.items():
        for hx in range(hx1, hx2 + 1):
            if hy == 5:
                # Uppermost roof shadow line under snow lip
                col = blue[0] if hx < 9 else blue[1]
            elif hy == 6:
                if hx == hx1:
                    col = blue[0]
                elif hx == hx2:
                    col = blue[2]
                else:
                    col = blue[1] if hx <= 8 else blue[2]
            elif hy == 7:
                # Deep interior pocket (left side darker from top-left overhang, right inner wall catches blue scatter)
                if hx in (4, 5):
                    col = blue[1]
                elif hx in (6, 7, 8):
                    col = blue[2]
                else:
                    col = blue[3]
            elif hy == 8:
                # Floor of the roost hollow curving out toward the front lip
                if hx == 4:
                    col = blue[2]
                elif hx in (5, 6, 7):
                    col = blue[3]
                elif hx in (8, 9, 10):
                    col = blue[4]
                else:
                    col = blue[3]
            else:  # hy == 9
                # Transitions over the threshold lip
                col = blue[4] if hx <= 7 else blue[5]
            put(img, hx, hy, col)

    # Rim shading around hollow opening so it looks carved smoothly into packed snow
    put(img, 4, 5, snow[2])
    put(img, 11, 5, snow[3])
    put(img, 3, 6, snow[4])
    put(img, 3, 7, snow[4])
    put(img, 3, 8, snow[3])
    put(img, 12, 6, snow[3])
    put(img, 12, 7, snow[2])
    put(img, 12, 8, snow[2])

    # Crisp snow threshold front lip below the hollow (y=9..13, x=2..13) where tracks are stamped
    hline(img, 3, 12, 10, snow[4])
    hline(img, 4, 8, 10, snow[5])
    hline(img, 2, 13, 11, snow[3])
    hline(img, 3, 7, 11, snow[4])
    hline(img, 3, 12, 12, snow[2])
    hline(img, 4, 11, 13, snow[1])

    # Three large splayed ptarmigan tracks stamped clearly into the front lip!
    # Each track has 3 forward-splayed toes (left, center, right) stamped as crisp recessed blue-grey/blue prints
    # with a 1px bright snow rim highlight on the bottom/right edge where snow was pushed up.
    # Track 1: Left front lip (centered at x=3, y=11)
    # Heel at (3,12), splayed toes up-outward to (2,10), (3,10), (4,11)
    put(img, 3, 12, blue[2])
    put(img, 2, 10, blue[3])
    put(img, 2, 11, blue[2])
    put(img, 3, 10, blue[2])
    put(img, 3, 11, blue[1])
    put(img, 4, 11, blue[3])
    # Displaced snow highlight under left track
    put(img, 2, 12, snow[5])
    put(img, 4, 12, snow[4])

    # Track 2: Center-front threshold lip (largest, prominent right in front of hollow: centered at x=7..8, y=11..12)
    # Heel at (7,12), three distinct splayed toes: left (6,11), middle (7,10), right (9,11)
    put(img, 7, 12, blue[1])
    put(img, 7, 11, blue[1])
    put(img, 6, 11, blue[2])
    put(img, 6, 10, blue[3])
    put(img, 7, 10, blue[2])
    put(img, 8, 11, blue[2])
    put(img, 9, 11, blue[3])
    # Raised bright snow rim pushed up around center track
    put(img, 6, 12, snow[5])
    put(img, 7, 13, snow[4])
    put(img, 8, 12, white[6])
    put(img, 9, 12, snow[4])

    # Track 3: Right front lip (centered at x=12, y=11)
    # Heel at (12,12), splayed toes at (11,11), (12,10), (13,11)
    put(img, 12, 12, blue[1])
    put(img, 12, 11, blue[1])
    put(img, 11, 11, blue[2])
    put(img, 12, 10, blue[2])
    put(img, 13, 10, blue[3])
    put(img, 13, 11, blue[2])
    # Raised snow edge below right track
    put(img, 11, 12, snow[4])
    put(img, 13, 12, snow[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-folded-ice-chair": (draw_folded_ice_chair(), (16, 32)),
        "fa-snow-plough-scoop": (draw_snow_plough_scoop(), (32, 32)),
        "fa-ptarmigan-snow-hollow": (draw_ptarmigan_snow_hollow(), (16, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()