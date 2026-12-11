import sys
import os
import math
import random
import pathlib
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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def rect(img, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)

def hline(img, x0, x1, y, color):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), color)

def vline(img, x, y0, y1, color):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height, y1 + 1)):
            img.putpixel((x, y), color)

def ellipse_fill(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)

def validate_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} not in palette at ({x},{y})")


def draw_sausage_cart():
    """48x32: Three thick horseshoe-shaped sausages lie across a copper pushcart,
    their curved ends overhanging the front above two squat iron wheels."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cop = PAL["orange"]     # 0..5 dark to light copper
    fwood = PAL["floorwood"]
    iron = PAL["steel"]     # 0..6 iron/steel
    meat = PAL["aka"]       # 0..7 rich cured sausage
    brick = PAL["brick"]
    wood = PAL["wood"]
    shd = PAL["ink"][0]
    shd2 = PAL["asphalt"][0]

    # Contact shadow under cart & wheels & stand
    ellipse_fill(img, 23, 29, 19, 2, shd2)
    hline(img, 7, 39, 30, shd)
    hline(img, 9, 37, 29, shd)
    rect(img, 38, 28, 43, 29, shd2)

    # Rear push handle (left side, wood + copper brackets, extending left in 3/4 view)
    # Far handle bar (top-back)
    rect(img, 2, 8, 9, 9, wood[0])
    hline(img, 3, 8, 8, wood[4])
    px(img, 2, 8, wood[2])
    # Near handle bar (front-left)
    rect(img, 1, 13, 8, 14, wood[0])
    hline(img, 2, 7, 13, wood[5])
    px(img, 1, 13, wood[3])
    # Cross dowel grip connecting the two bars
    vline(img, 2, 8, 14, wood[0])
    vline(img, 3, 9, 13, wood[4])
    px(img, 3, 9, wood[6])
    # Copper handle sockets attaching to cart left wall
    rect(img, 6, 8, 8, 10, cop[0])
    px(img, 7, 9, cop[3])
    rect(img, 5, 13, 8, 15, cop[0])
    hline(img, 6, 7, 14, cop[4])

    # Right front support leg / dwarven iron stand foot (since 2 wheels + resting leg)
    rect(img, 38, 22, 41, 28, iron[0])
    vline(img, 39, 23, 27, iron[3])
    vline(img, 40, 23, 27, iron[1])
    hline(img, 37, 42, 28, iron[0])
    hline(img, 38, 41, 27, iron[2])

    # Copper cart body (3/4 top-down tray + deep front copper tub)
    # Outer bounds of copper body: x=7..43, top plane y=6..14, front face y=15..23
    # Back/top rim outline
    rect(img, 7, 6, 43, 15, cop[0])
    # Top interior recessed bed (dark heated grill/pan bed under sausages)
    rect(img, 8, 7, 42, 14, cop[3])
    hline(img, 8, 42, 7, cop[5])   # bright top-back copper rim highlight
    vline(img, 8, 7, 14, cop[4])   # bright left rim highlight
    vline(img, 42, 7, 14, cop[2])  # shaded right rim
    # Inner tray recess
    rect(img, 10, 8, 40, 13, iron[0])
    rect(img, 11, 9, 39, 13, iron[1])
    # Glowing coal / warm copper grate slats inside tray
    for gx in range(12, 39, 3):
        vline(img, gx, 9, 13, iron[2])
        px(img, gx + 1, 10, cop[2])

    # Front copper wall of pushcart (y=15..23)
    rect(img, 7, 15, 43, 23, cop[0])
    # Main front copper paneling
    rect(img, 8, 15, 42, 22, cop[2])
    # Thick rolled copper front lip at y=15..16
    hline(img, 8, 41, 15, cop[5])
    hline(img, 8, 42, 16, cop[3])
    px(img, 8, 15, cop[5])
    # Left illuminated corner of front face, right shaded side
    rect(img, 8, 17, 14, 21, cop[3])
    vline(img, 8, 16, 22, cop[4])
    rect(img, 36, 17, 42, 22, cop[1])
    vline(img, 42, 16, 22, fwood[1])
    # Dwarven hammered copper inset band & rivets on front face
    rect(img, 10, 18, 40, 21, fwood[2])
    rect(img, 11, 18, 39, 20, cop[2])
    hline(img, 11, 38, 18, cop[1])
    hline(img, 11, 38, 20, cop[3])
    for rx in (9, 20, 30, 41):
        px(img, rx, 17, cop[5])
        px(img, rx, 21, cop[4])
    # Heavy bottom chassis trim
    hline(img, 8, 42, 22, fwood[1])
    hline(img, 7, 43, 23, cop[0])

    # Iron axle brackets under cart
    rect(img, 11, 23, 19, 25, iron[0])
    rect(img, 27, 23, 35, 25, iron[0])

    # Three thick horseshoe-shaped sausages lying across the cart,
    # closed U-arch at the back/top of the tray, two thick legs coming forward
    # and curving down to overhang the front copper wall above the wheels!
    # Let's place 3 distinct horseshoe sausages at x-centers: 14, 25, 36
    sausage_positions = [10, 21, 32]  # left x of each 9px-wide horseshoe

    for idx, sx in enumerate(sausage_positions):
        # Drop shadow cast by overhanging sausage ends onto the front copper wall
        rect(img, sx + 1, 17, sx + 3, 21, fwood[0])
        rect(img, sx + 6, 17, sx + 8, 21, fwood[0])
        px(img, sx + 2, 22, fwood[0])
        px(img, sx + 7, 22, fwood[0])

        # Back curved U-arch of horseshoe resting on top plane (y=4..9, x=sx..sx+8)
        # Outline of arch
        rect(img, sx + 1, 4, sx + 7, 8, meat[0])
        rect(img, sx, 5, sx + 8, 15, meat[0])
        # Carve inner gap of horseshoe so the U-shape is unmistakably open!
        # Inner hole in top plane & front rim: x=sx+4..sx+4 (1-2px dark gap showing tray & rim)
        rect(img, sx + 4, 8, sx + 4, 14, iron[0])
        px(img, sx + 4, 8, meat[0])
        px(img, sx + 4, 14, cop[0])
        px(img, sx + 4, 15, cop[4])
        px(img, sx + 4, 16, cop[3])

        # Overhanging front curved ends (left prong sx..sx+3, right prong sx+5..sx+8)
        # Left prong overhangs down to y=20
        rect(img, sx, 14, sx + 3, 19, meat[0])
        hline(img, sx + 1, sx + 2, 20, meat[0])
        # Right prong overhangs down to y=20
        rect(img, sx + 5, 14, sx + 8, 19, meat[0])
        hline(img, sx + 6, sx + 7, 20, meat[0])

        # Shading the top U-bend (y=5..8)
        hline(img, sx + 2, sx + 6, 5, meat[5])
        hline(img, sx + 1, sx + 7, 6, meat[4])
        hline(img, sx + 1, sx + 7, 7, meat[3])
        px(img, sx + 2, 5, meat[6])
        px(img, sx + 3, 5, meat[7])  # specular top-left plump highlight

        # Shading left arm across top plane (x=sx+1..sx+3, y=7..14)
        for yy in range(7, 15):
            px(img, sx + 1, yy, meat[5])
            px(img, sx + 2, yy, meat[4])
            px(img, sx + 3, yy, meat[2])
        px(img, sx + 1, 9, meat[6])
        px(img, sx + 1, 12, meat[6])

        # Shading right arm across top plane (x=sx+5..sx+7, y=7..14)
        for yy in range(7, 15):
            px(img, sx + 5, yy, meat[4])
            px(img, sx + 6, yy, meat[3])
            px(img, sx + 7, yy, meat[2])
        px(img, sx + 5, 8, meat[5])
        px(img, sx + 5, 11, meat[5])

        # Shading overhanging curved front ends (y=15..19)
        # Curve forward & downward over front lip: bright at y=14..15 bend, darker toward bottom tip
        # Left overhanging end
        hline(img, sx + 1, sx + 2, 14, meat[6])
        hline(img, sx + 1, sx + 2, 15, meat[5])
        hline(img, sx + 1, sx + 2, 16, meat[4])
        hline(img, sx + 1, sx + 2, 17, meat[3])
        hline(img, sx + 1, sx + 2, 18, meat[2])
        hline(img, sx + 1, sx + 2, 19, meat[1])
        px(img, sx + 3, 15, meat[2])
        px(img, sx + 3, 16, meat[1])
        px(img, sx + 3, 17, meat[1])
        # Tied casing tip / pucker at bottom of left end
        px(img, sx + 1, 19, brick[2])
        px(img, sx + 1, 15, meat[7])

        # Right overhanging end
        hline(img, sx + 6, sx + 7, 14, meat[5])
        hline(img, sx + 6, sx + 7, 15, meat[4])
        hline(img, sx + 6, sx + 7, 16, meat[3])
        hline(img, sx + 6, sx + 7, 17, meat[2])
        hline(img, sx + 6, sx + 7, 18, meat[1])
        hline(img, sx + 6, sx + 7, 19, brick[1])
        px(img, sx + 5, 15, meat[3])
        px(img, sx + 5, 16, meat[2])
        px(img, sx + 6, 14, meat[6])

        # Grill sear marks / natural casing speckles
        px(img, sx + 2, 10, brick[2])
        px(img, sx + 6, 11, brick[2])

    # Two squat heavy dwarven iron wheels on the front side (below the overhanging sausages)
    # Wheel centers at x=15, y=26 and x=31, y=26 (squat, wide iron-rimmed wheels: 9px wide x 8px tall)
    for wx in (15, 31):
        wy = 26
        # Squat thick wheel silhouette (x: wx-4..wx+4, y: wy-3..wy+4 -> y=23..30)
        rect(img, wx - 3, wy - 3, wx + 3, wy + 4, iron[0])
        rect(img, wx - 4, wy - 2, wx + 4, wy + 3, iron[0])
        # Iron tire tread / rim shading (3/4 thickness on left/top)
        hline(img, wx - 2, wx + 2, wy - 3, iron[4])
        px(img, wx - 3, wy - 2, iron[4])
        vline(img, wx - 3, wy - 1, wy + 2, iron[3])
        vline(img, wx + 3, wy - 1, wy + 2, iron[1])
        hline(img, wx - 2, wx + 2, wy + 3, iron[1])
        # Inner recessed iron disc & spokes
        rect(img, wx - 2, wy - 2, wx + 2, wy + 2, iron[2])
        px(img, wx - 2, wy - 2, iron[1])
        px(img, wx + 2, wy - 2, iron[1])
        px(img, wx - 2, wy + 2, iron[0])
        px(img, wx + 2, wy + 2, iron[0])
        # Cross spokes
        hline(img, wx - 2, wx + 2, wy, iron[3])
        vline(img, wx, wy - 2, wy + 2, iron[3])
        # Heavy copper/iron center hubcap protruding slightly
        rect(img, wx - 1, wy - 1, wx + 1, wy + 1, cop[1])
        px(img, wx - 1, wy - 1, cop[4])
        px(img, wx, wy, cop[5])

    return img


def draw_slate_table(img, x0, y0, w, top_h, rim_h, leg_h, leg_w, z_shade=0):
    """Helper to draw one square-ish dwarven slate table in 3/4 view with blue-gray slate top
    and broad sturdy copper legs."""
    slate = PAL["kawara"]   # 8 shades of blue-gray slate! 0..7
    tile = PAL["tile"]      # extra rich blue-gray tones
    cop = PAL["orange"]     # 0..5 copper
    cha = PAL["cha"]
    fwood = PAL["floorwood"]

    x1 = x0 + w - 1
    top_y1 = y0 + top_h - 1
    rim_y1 = top_y1 + rim_h
    bot_y = rim_y1 + leg_h

    # Brightness offset so nested lower tables sit subtly in shadow under upper tables
    hi = max(3, 6 - z_shade)
    mid = max(2, 4 - z_shade)
    lo = max(1, 3 - z_shade)
    dk = max(1, 2 - z_shade)

    # Back copper legs (peeking under the back corners in 3/4 space, darker)
    back_leg_top = rim_y1 + 1
    back_leg_bot = bot_y - 3
    if back_leg_bot > back_leg_top:
        # Back-left leg inset slightly
        blx = x0 + leg_w + 1
        rect(img, blx, back_leg_top, blx + leg_w - 2, back_leg_bot, cop[0])
        if leg_w >= 4:
            rect(img, blx + 1, back_leg_top, blx + leg_w - 3, back_leg_bot - 1, fwood[1])
        # Back-right leg inset slightly
        brx = x1 - 2 * leg_w + 1
        rect(img, brx, back_leg_top, brx + leg_w - 2, back_leg_bot, cop[0])
        if leg_w >= 4:
            rect(img, brx + 1, back_leg_top, brx + leg_w - 3, back_leg_bot - 1, fwood[0])

    # Copper under-apron / stretcher bar beneath slate slab
    rect(img, x0 + 1, rim_y1 + 1, x1 - 1, rim_y1 + 2, cop[0])
    hline(img, x0 + 2, x1 - 2, rim_y1 + 1, fwood[min(3, max(1, 3 - z_shade))])

    # Broad front copper legs (left & right corners)
    for is_right, lx in ((False, x0 + 1), (True, x1 - leg_w)):
        lx1 = lx + leg_w - 1
        rect(img, lx, rim_y1 + 1, lx1, bot_y, cop[0])
        # Inner copper fill
        base_c = cop[2] if is_right else cop[3]
        if z_shade >= 2:
            base_c = fwood[2] if is_right else cop[2]
        rect(img, lx + 1, rim_y1 + 1, lx1 - 1, bot_y - 1, base_c)
        # Left highlight column on broad copper leg
        hl_c = cop[4] if not is_right else cop[3]
        if z_shade == 0 and not is_right:
            hl_c = cop[5]
        elif z_shade >= 2:
            hl_c = cop[3] if not is_right else cop[2]
        vline(img, lx + 1, rim_y1 + 2, bot_y - 2, hl_c)
        # Right shadow column inside leg
        vline(img, lx1 - 1, rim_y1 + 1, bot_y - 1, fwood[1])
        # Shadow right underneath tabletop overhang
        hline(img, lx + 1, lx1 - 1, rim_y1 + 1, fwood[0])
        # Broad dwarven flared copper foot cuff at bottom
        hline(img, lx, lx1, bot_y, cop[0])
        hline(img, lx + 1, lx1 - 1, bot_y - 1, hl_c)
        if bot_y - rim_y1 >= 6:
            hline(img, lx + 1, lx1 - 1, bot_y - 2, fwood[1])

    # Slate tabletop top plane (y0 .. top_y1)
    rect(img, x0, y0, x1, rim_y1, slate[0])
    # Top surface fill
    rect(img, x0 + 1, y0 + 1, x1 - 1, top_y1, tile[mid] if z_shade == 1 else slate[mid])
    # Top & left chiseled slate bevel highlights
    hline(img, x0 + 1, x1 - 2, y0 + 1, slate[hi])
    vline(img, x0 + 1, y0 + 1, top_y1, slate[hi])
    px(img, x0 + 1, y0 + 1, slate[min(7, hi + 1)])
    # Subtle right & back edge shading on top plane
    vline(img, x1 - 1, y0 + 2, top_y1, slate[lo])
    # Natural cleft slate texture / faint layered stone grain on top surface
    if top_h >= 6:
        hline(img, x0 + 3, x0 + w // 2, y0 + 3, slate[min(7, mid + 1)])
        hline(img, x0 + w // 2 - 2, x1 - 3, y0 + top_h - 2, tile[max(1, mid - 1)])
        px(img, x0 + 4, y0 + 2, slate[hi])
        px(img, x1 - 4, y0 + 3, slate[lo])

    # Front chiseled slate slab face / ledge (top_y1 + 1 .. rim_y1)
    # Distinct crisp horizontal highlight lip between top plane and front thickness!
    hline(img, x0 + 1, x1 - 1, top_y1, slate[min(7, hi + 1)])
    px(img, x1 - 1, top_y1, slate[mid])
    # Front slab vertical edge
    for ry in range(top_y1 + 1, rim_y1):
        c_row = tile[lo] if ry == top_y1 + 1 else slate[dk]
        hline(img, x0 + 1, x1 - 1, ry, c_row)
        px(img, x0 + 1, ry, slate[mid])
        px(img, x1 - 1, ry, slate[1])
    # Dwarven copper corner brackets clasping the front slate corners
    for cx in (x0 + 1, x1 - 2):
        px(img, cx, top_y1 + 1, cop[4 if cx == x0 + 1 else 3])
        px(img, cx + 1, top_y1 + 1, cop[3 if cx == x0 + 1 else 2])
    hline(img, x0, x1, rim_y1, slate[0])


def draw_nesting_tables():
    """48x32: Two square slate tables nest under a third, their offset blue-gray tops
    and broad copper legs making three distinct ledges across the front."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    shd = PAL["ink"][0]
    shd2 = PAL["asphalt"][0]
    slate = PAL["kawara"]

    # Contact shadows under the three staggered/nested tables across the floor
    rect(img, 3, 25, 25, 27, shd2)
    rect(img, 12, 27, 35, 29, shd2)
    rect(img, 21, 29, 45, 30, shd2)
    hline(img, 4, 24, 26, shd)
    hline(img, 13, 34, 28, shd)
    hline(img, 22, 44, 30, shd)

    # Architecture of the 3 nesting tables:
    # Largest outer table sits on the left/back, medium table slides out forward-right
    # from underneath it, and smallest table slides out further forward-right under the medium!
    # Wait — let's check both nesting physics and visual clarity:
    # For table B to nest UNDER table A, table B must be narrower/shorter so it fits between A's legs,
    # and pulled partway out toward the front-right (or front-left) so all three offset blue-gray tops
    # and broad copper legs make THREE DISTINCT LEDGES across the front!
    # Let's place:
    # 1. Largest (tallest) table at back-left: x=2..27 (w=26), y=2..26 (top y=2..10, ledge y=11..13, legs to y=26)
    #    Its right legs are at x=22..26, leaving a wide bay underneath & pulled out to the right-front!
    # 2. Medium table nested under it, pulled forward & right:
    #    x=11..35 (w=25 -> wait: w=22, x=13..34), y=7..28 (top y=7..14, ledge y=15..17, legs to y=28)
    #    Wait: at y=7..11, part of medium table slides directly UNDER largest table's overhang (y=13)!
    #    Wait: in 3/4 view, if largest table top ends at y=13, and medium table top starts at y=9 and comes
    #    forward to y=16 (with front ledge y=17..19), then if we draw largest table OVER the back-left corner
    #    of medium table, medium table literally tucks UNDER largest table's slate top and between/past its right leg!
    # Let's verify the geometry so there's zero clipping collision with legs:
    # Suppose they pull straight forward-right (diagonal cascade) OR straight forward!
    # Let's test diagonal cascade (classic 3/4 nesting tables showcase):
    # - Table 3 (Largest, top): x=2..27 (w=26), top y=2..10 (9px), front slab y=11..13 (3px), legs y=14..26.
    #   Left leg x=3..7 (5px broad!), Right leg x=22..26 (5px broad).
    #   Wait: if Medium table is at x=12..35 (w=24), then Medium's top (y=7..15) at x=22..26 would pass through
    #   Largest table's right leg (x=22..26, y=14..26)! A table can't pass *through* a solid leg unless it pulls
    #   out from the OPEN FRONT between the left and right legs, OR the largest table spans wider, OR it pulls
    #   out from the open side!
    # Aha!! Think about real nesting tables:
    # Real nesting tables have an open front (or open side C-frame) so the smaller table slides out through the
    # FRONT opening (between the front-left and front-right legs), OR slides out sideways between front & back legs!
    # Let's check BOTH:
    # Option A (Open-side nesting, sliding right & slightly forward):
    #   Each square table has 4 legs at its corners, and the space between the front-right leg and back-right leg
    #   (or an open right-side frame) lets the smaller table slide out to the right and slightly forward!
    #   Wait: if Largest has front-left leg at x=3..7 and front-right leg BEHIND medium table? No, front-right leg is in front!
    # Option B (Front-cascade with slightly offset X so all 3 tops & all 6 broad front legs show cleanly!):
    #   Look at the dimensions when nested from the front:
    #   - Outer Largest Table (back): x=2..33 (w=32!), top y=2..10, front ledge y=11..13, legs at x=3..7 and x=28..32 (down to y=25).
    #     Notice the opening between its front legs is x=8..27 (20px wide)!
    #     Wait: if Medium is 20px wide (x=8..27), it fits 100% cleanly between x=8 and x=27, OR if Largest is at x=2..31 (w=30, opening x=8..25 = 18px)
    #     Wait — what if they cascade diagonally AND fit cleanly? Let's check!
    #     If Largest is w=32 (x=2..33): left leg x=3..7, right leg x=28..32, bottom y=25.
    #     Medium fits inside/forward-right? If Medium's left edge is x=9 and width is 24 (x=9..32), its back edge is y=8:
    #     Wait — at y=14..25, Largest's front-right leg is at x=28..32. If Medium's top is at y=9..17, Medium's top (y=9..17) would hit Largest's front-right leg (y=14..25) at x=28..32!
    #     UNLESS Medium's back-right corner is IN FRONT of Largest's front-right leg (i.e. Medium's top y0 >= 14 at x>=28), OR Medium fits BETWEEN Largest's front legs!
    # Let's check both numbers!
    # Case 1: Medium fits BETWEEN Largest's front legs, shifted slightly right within the bay, OR wide outer table:
    #   Suppose:
    #   - Table 1 (Top / Largest): x=2..41 (w=40)? If w=40:
    #     Left leg x=3..7 (5px), Right leg x=36..40 (5px). Opening between legs = x=8..35 (28px wide!).
    #     Table 2 (Middle): x=10..35 (w=26 -> wait: 10..34 is 25px, fits inside 8..35 with clearance!).
    #     Wait: what if Table 1 is x=2..39 (w=38, legs x=3..7 & 34..38, opening x=8..33 = 26px),
    #     Table 2 is x=9..33 (w=25, legs x=10..14 & 28..32, opening x=15..27 = 13px),
    #     Table 3 is x=16..27 (w=12)? No, 12px is much narrower than 38px (not three square tables!).
    #   Now check Case 2: Medium is pulled forward so its top starts at y=8 (tucking 6px under Largest's front ledge y=12!),
    #     and what is Largest's width vs Medium's width?
    #     In real nesting tables that pull out diagonally (or sideways from an open side):
    #     Nested tables have bridge/sled legs on the back & left, OR the smaller table is pulled out past the front plane!
    #     Wait: if Largest has top y=2..9, front ledge y=10..12, legs y=13..24 (x=3..26, w=24):
    #     Where is Medium? If Medium has top y=8..15, front ledge y=16..18, legs y=19..27 (x=12..34, w=23):
    #     Look at the overlap region x=12..26:
    #     At x=21..25 (Largest's front-right leg, y=13..24), Medium's top is at y=8..18! That ONLY overlaps by 2px if Medium is at y=13..20!
    #     HOLD ON! Look at y=12 vs y=13:
    #     If Largest's front ledge is y=9..11 (top y=2..8, 7px deep), and its legs go down to y=23:
    #     And Medium's top starts at y=9 (tucked right under Largest's slab at x=12..20, and just clearing/kissing Largest's right leg at y=12)!
    #     WAIT A SECOND! Look at how clean that is:
    #     - Table A (Largest, upper-left): x=2..26 (w=25), top y=2..8 (7px), front ledge y=9..11 (3px), legs y=12..24 (left leg x=3..7, right leg x=21..25).
    #     - Table B (Medium, middle): x=12..35 (w=24), top y=8..14 (7px), front ledge y=15..17 (3px), legs y=18..27 (left leg x=13..17, right leg x=30..34).
    #       Look at the intersection of Table A (x=2..26, ledge bottom y=11, right leg x=21..25 y=12..24) and Table B (x=12..35, top y=8..14):
    #       If Table A is drawn AFTER Table B's tucked-under rear corner (or Table B tucks under Table A's overhang):
    #       Wait: at x=21..25, Table A's right leg goes down from y=12 to y=24. If Table B is in FRONT of that leg, Table B's back edge is at y=10..11? No, if Table B's back edge is at y=11, then Table B is ENTIRELY in front of Table A's right leg (covering the lower part of Table A's right leg from the viewer's perspective, while its left part x=12..20 tucks right under Table A's front apron y=11)!
    #       WAIT A MINUTE! Let's check 3D coordinates $(X, Y_{depth}, Z_{height})$!
    #       Let's do real 3D math so the perspective is 100% physically sound!
    #       In 3/4 top-down projection: screen $x = X$, screen $y = Y_{depth} - Z_{height}$.
    #       Let floor be $Z = 0$.
    #       1. **Table A (Tallest, back-left)**:
    #          - $X \in [3, 27]$ (width 25), $Y_{depth} \in [16, 23]$ (depth 8), height $Z = 14$.
    #          - Top plane ($Z=14$): screen $y = [16-14, 23-14] = [2, 9]$.
    #          - Slab thickness ($Z \in [11, 14]$ at front $Y=23$): screen $y = [9, 12]$.
    #          - Front legs ($Y=23, Z \in [0, 11]$): screen $y = [12, 23]$, at $X \in [4, 8]$ and $X \in [22, 26]$.
    #       2. **Table B (Medium, nested under A, pulled forward +4 in $Y$ and slid right +9 in $X$ through A's open right side!)**:
    #          - Wait: in 3D, if Table A has an open right side (or C-bridge back leg at $Y=16$), Table B slides right & forward!
    #          - Let's check Table B's 3D box:
    #            $X \in [13, 35]$ (width 23), $Y_{depth} \in [19, 26]$ (depth 8), height $Z = 11$ (fits RIGHT UNDER A's slab bottom $Z=11$!).
    #            WAIT: Look at $Y_{depth}$ of Table B ($[19, 26]$) vs Table A's front-right leg ($X \in [22, 26], Y_{depth} = 23$)!
    #            If Table B is pulled forward to $Y_{depth} \in [21, 27]$? At $Y=23$, it would still intersect a leg at $(X=24, Y=23)$ UNLESS Table B was pulled straight forward FIRST ($Y \in [24, 30]$) or Table A's right leg is at $X \in [33, 37]$!
    #       Let's check BOTH valid 3D configurations without ANY intersecting solids:
    #       **Config 1 (Pulled forward & staggered X, zero leg collision!):**
    #       - Table A: $X \in [2, 28]$ (w=27), $Y_{depth} \in [16, 23]$, $Z = 14$.
    #         Front legs at $Y=23$: left $X \in [3, 7]$, right $X \in [23, 27]$. Floor $y = 23$.
    #         Top screen $y = 2..9$, front ledge $y = 10..12$.
    #       - Table B: $X \in [11, 35]$ (w=25), $Y_{depth} \in [23, 29]$ (pulled out just to the front plane of A, with its back edge $Y=23$ tucked right under A's overhanging slab lip $Y=23.5$!), $Z = 11$.
    #         Let's check 3D overlap between A and B!
    #         A occupies $Y \in [16, 23]$. B occupies $Y \in [23, 29]$. They share ONLY the boundary plane $Y=23$ (where B's back edge tucks 1-2px under A's front slab overhang at $Z=11$, and stands 1px in front of A's right leg at $X \in [23, 27]$)!
    #         Let's check screen coordinates of B:
    #         Top plane ($Z=11, Y \in [23, 29]$): screen $y = [23-11, 29-11] = [12, 18]$!
    #         Wait: if B's top plane starts at $y=12$, and A's front ledge ends at $y=12$, then B's back-left edge ($X \in [11, 27], y=12$) tucks directly against/under A's front ledge ($y=10..12$)!
    #         Even better: what if A is wider on the right OR B tucks 3px under A between A's legs?
    #         Wait: between $X=8$ and $X=22$, A has NO front leg! And if A's right side is an open C-leg (leg at back-right $Y=17$ instead of front-right, OR A spans wider), wait — why not check how wide A, B, C can be if B fits inside A, and C fits inside B, shifted asymmetrically?
    #       Let's check **Config 2 (True Russian-Doll Nesting, shifted right inside each bay)**:
    #       - Suppose Table A is $X \in [2, 41]$ (w=40)? No, "Two square slate tables nest under a third, their offset blue-gray tops and broad copper legs making three distinct ledges across the front."
    #       Notice the exact phrasing:
    #       **"Two square slate tables nest under a third, their offset blue-gray tops and broad copper legs making three distinct ledges across the front."**
    #       Let's check the screen coordinates when:
    #       - **Table 1 (Top / Back-Left, Largest)**:
    #         x = 3..28 (width 26), top surface y = 2..9 (8px deep -> reads as a square table in 3/4 view! 26 wide x 8 deep top + 15 tall front = classic square table proportion).
    #         Front slate ledge: y = 10..12 (3px thick blue-gray slab ledge #1).
    #         Broad copper legs: left leg x = 4..8 (5px broad) down to y = 24; right leg x = 23..27 down to y = 24.
    #       - **Table 2 (Middle, nested under Table 1, offset right & forward)**:
    #         If Table 2 is x = 12..35 (width 24), top surface y = 9..15 (7px deep), front slate ledge y = 16..18 (3px thick slab ledge #2), legs down to y = 27 (left leg x = 13..17, right leg x = 30..34).
    #         WAIT A SECOND! Look at x = 12..28, y = 9..12 where Table 2 meets Table 1:
    #         Table 1's front slate ledge is at y = 10..12 (x = 3..28)!
    #         If Table 1's top + front ledge (y = 2..12) is drawn OVER Table 2's back-left corner (x = 12..28, y = 9..12), then Table 2's top literally emerges from UNDERNEATH Table 1's front slate ledge at y = 13!
    #         And what about Table 1's front-right leg at x = 23..27?
    #         If Table 1's right leg is a **recessed side/back broad copper pillar** at x = 23..27 (visible behind Table 2? No, hidden behind Table 2, OR visible at the right corner of Table 1 above Table 2? Wait: if Table 1's top ends at x=28, y=12 and Table 2's top is at y=9..15 for x=12..35, then at x=29..35 Table 2 sticks out to the right of Table 1!).
    #         Wait: in real life, HOW can Table 2 stick out to the right of Table 1 AND tuck under Table 1's front at the same time?!
    #         ONLY if Table 1 has NO front-right corner post blocking x=27, OR Table 2 is completely IN FRONT of Table 1's front-right leg!
    #         Let's check! When is Table 2 completely IN FRONT of Table 1's front-right leg?
    #         Table 1's front-right leg is at $Y_{depth} = 23$.
    #         If Table 2's back edge is at $Y_{depth} = 24$ (1px in front of Table 1's leg!), let's see where Table 2's top appears on screen!
    #         At $Y_{depth} = 24$, Table 1's floor foot is at $y = 23$, and Table 1's slab ($Z=13$) is at $y = 23 - 13 = 10$.
    #         Table 2 has height $Z = 11$ (shorter than Table 1's $Z=13$, so it nests under it when pushed back!).
    #         At $Y_{depth} = 24$, Table 2's back top edge is at screen $y = 24 - 11 = 13$!
    #         HOLD EVERYTHING!! Calculate that again!!
    #         - Table 1: $Y \in [15, 23]$, $Z = 13$:
    #           - Top back edge: $y = 15 - 13 = 2$.
    #           - Top front edge: $y = 23 - 13 = 10$.
    #           - Front slab ledge: $Z \in [11, 13] \implies y \in [10, 12]$.
    #           - Front legs ($Y = 23, Z \in [0, 11]$): $y \in [12, 23]$! (Both left leg $x=4..8$ and right leg $x=23..27$ exist in 3D space at $Y=23$!)
    #         - Table 2: $Y \in [23, 30]$ (pulled out so its back edge $Y=23$ kisses/tucks 1px under Table 1's overhanging slab $Y=23.5$, right in front of Table 1's leg at $Y=22.5$!), $Z = 10.5$:
    #           - Top back edge: $y = 12$ (tucks right under Table 1's front slab bottom $y=12$, casting a 1px shadow from Table 1 onto Table 2's back-left top!).
    #           - Top front edge: $y = 18$.
    #           - Front slab ledge: $y \in [18, 20]$.
    #           - Front legs: $y \in [21, 27]$! (Left leg $x=14..18$, right leg $x=30..34$).
    #           - AND look at Table 1's right leg ($x=23..27, y=12..23$): because Table 2 ($Y \in [23,30]$) is IN FRONT of Table 1 ($Y=22.5$), Table 2 naturally occludes the bottom of Table 1's right leg, while at $x=29..35, y=12..18$ Table 2's blue-gray top extends out to the right!
    #         - Now check Table 3 (Smallest, front-right):
    #           - $X \in [23, 44]$ (width 22), $Z = 8$:
    #           - Top back edge: $y = 19$ (tucks right under Table 2's front slab bottom $y=20$!).
    #           - Top front edge: $y = 24$.
    #           - Front slab ledge: $y \in [24, 26]$.
    #           - Broad copper legs: $y \in [27, 30]$ (left leg $x=24..28$, right leg $x=39..43$).
    #
    #         WAIT A SECOND! Let's check the total height and proportions of all three tables in that exact 3D layout, and see if we can make even MORE of each nested table tucked *under* the upper table while remaining 100% physically valid!
    #         Think about a real nesting table frame:
    #         Why do real nesting tables have legs ONLY at the 4 corners, OR sled legs at the sides?
    #         Because if you pull Table 2 **straight forward** (or mostly forward, slightly offset by 5-7px so it fits inside OR has an open side frame):
    #         Wait: if Table 1 has width 28 ($x=2..29$), Table 2 has width 24 ($x=12..35$), Table 3 has width 20 ($x=24..43$):
    #         Look at the widths: 28 -> 24 -> 20! Each table is 4px narrower than the one above it (so when pushed back and aligned, 24 fits inside 28's legs, and 20 fits inside 24's legs!), AND right now they are pulled out forward-and-right on display so their offset blue-gray tops and broad copper legs make **three distinct stepped ledges across the front**!
    #         Let's check the vertical proportions of those 3 tables on our 48x32 canvas:
    #         - Table 1 (Back-left, $x=2..29$, w=28):
    #           - Top plane: $y=2..8$ (7px tall)
    #           - Front slate ledge #1: $y=9..11$ (3px tall)
    #           - Broad copper legs: $y=12..25$ (14px tall; left leg $x=3..7$ fully visible! Right leg $x=24..28$ visible at $y=12$ and behind/beside Table 2? Wait: at $y=11..25$, if Table 2's top starts at $y=10$, Table 2 covers $x=13..29, y=10..27$. Wait: if Table 2's top starts at $y=10$, and Table 1's front ledge ends at $y=11$, then at $x=13..28$, Table 1's front ledge $y=9..11$ OVERLAPS Table 2's back edge $y=10..11$, meaning Table 2 is literally TUCKED 2px UNDER Table 1's slab!).
    #           - Wait: what about Table 1's front-right leg at $x=24..28$ if Table 2 tucks 2px under Table 1 at $x=13..35$?
    #             If Table 1's right leg is set 3px back on the side apron (a dwarven recessed copper trestle/side pillar at $x=24..28$, which is behind Table 2!), OR Table 1 is wider on the right?
    #             Wait: what if Table 1 is on the BACK-CENTER/RIGHT or BACK-LEFT, and Table 2 fits BETWEEN Table 1's legs, OR Table 1's front-right leg is visible to the right?
    #             HOLD ON! Test BOTH visually!
    #             What if:
    #             **Layout X (Offset Symmetric / Cascade Inside Bay)**:
    #             Wait: If Table 1 is $x=2..37$ (w=36): left leg $x=3..7$, right leg $x=32..36$.
    #             Wait — if w=36 and top depth is 9px, is 36x9 "square"? No, 36 wide looks rectangular, whereas 24..26 wide x 10..12 deep looks **square** in 3/4 RPG perspective!
    #             Yes!! In 16px-grid 3/4 RPG perspective (like Chrono Trigger / Zelda / Stardew), a square table has width ~22-26px and top depth ~9-11px!
    #             And in 3/4 view, when 3 square nesting tables are staggered diagonally across a 48x32 canvas:
    #             - Table 1 (tallest, upper-left): $x=2..25$ (w=24), top $y=2..9$ (8px), ledge $y=10..12$ (3px), legs down to $y=24$ (left leg $x=3..7$, back-left leg peeking at $x=8..10$).
    #             - Table 2 (medium, middle): $x=12..34$ (w=23), top $y=8..15$ (8px), ledge $y=16..18$ (3px), legs down to $y=27$ (left leg $x=13..17$, back-right/front-right leg $x=29..33$).
    #             - Table 3 (smallest, lower-right): $x=23..44$ (w=22), top $y=14..20$ (7px), ledge $y=21..23$ (3px), legs down to $y=30$ (left leg $x=24..28$, right leg $x=39..43$).
    #
    #             WAIT A SECOND! Look closely at the legs visible across the front in that exact diagonal cascade:
    #             1. At $x=3..7, y=13..24$: Table 1's broad copper front-left leg! (Plus back-left leg peeking at $x=9..11, y=13..20$).
    #             2. Where is Table 1's right side? Table 2 ($x=12..34$, top $y=8..15$) tucks **under** Table 1 ($x=2..25$, bottom of slab $y=12$) across $x=12..25$! Because nesting tables have **open C-side copper frames** (broad copper slab-legs on left & right, open on the nesting side or recessed corner post behind Table 2), Table 2 slides smoothly out from under Table 1 to the front-right! And we can ALSO show Table 1's back-right copper leg peeking above/behind Table 2 if applicable, OR Table 1's right leg tucked at $x=20..24$ BELOW Table 2? Wait: if Table 1's front-right leg went down at $x=20..24, y=13..24$, it would be behind Table 2 ($y=8..27$), so Table 2 would cover $y=13..24$ anyway!Wait — why didn't it collide at $y=13$? Because if Table 1 has an open right side (cantilever / nesting C-frame where the front-left, back-left, and back-right legs support it so Table 2 slides right-and-forward underneath!), there IS no front-right post blocking Table 2, AND even better: what if Table 2 slides out **forward-and-right** while still showing 4+ broad copper legs across the front?!
    #             Let's count the visible broad copper legs across the front in that layout:
    #             - Table 1 front-left leg: $x=3..7, y=13..24$ (12px tall, 5px wide) + Table 1 inner back leg peeking at $x=9..11, y=13..21$!
    #             - Table 2 front-left leg: $x=13..17, y=19..27$ (9px tall, 5px wide) + Table 2 inner leg peeking at $x=19..21, y=19..24$!
    #             - Table 3 front-left leg: $x=24..28, y=24..30$ (7px tall, 5px wide)!
    #             - Table 3 front-right leg: $x=39..43, y=24..30$ (7px tall, 5px wide)!
    #             - PLUS Table 2's front-right leg at $x=30..33$? Wait: if Table 3 is $x=23..44, y=14..30$, Table 3 covers $x=30..33, y=19..27$. What if Table 3 is slightly narrower ($w=18$, $x=27..44$), Table 2 is $w=21$ ($x=14..34$), Table 1 is $w=24$ ($x=2..25$)?
    #             Let's check what happens if widths are **24, 21, 18** (true nesting sizes: 18 < 21 < 24!):
    #             - Table 1 (Largest): $x=2..25$ ($w=24$, top $y=2..9$, ledge $y=10..12$, legs to $y=25$).
    #             - Table 2 (Medium): $x=14..34$ ($w=21$, top $y=8..14$, ledge $y=15..17$, legs to $y=28$).
    #             - Table 3 (Smallest): $x=26..44$ ($w=19$, top $y=14..19$, ledge $y=20..22$, legs to $y=30$).
    #
    #             HOLD ON! Check the overlap of Table 1, Table 2, Table 3 with those numbers:
    #             - Table 1 top+ledge: $x=2..25, y=2..12$.
    #             - Table 2 top+ledge: $x=14..34, y=8..17$.
    #               Overlap of 1 over 2: $x=14..25, y=8..12$! Table 1 clearly overhangs Table 2's upper-left quadrant ($12\times 5$ px tucked right under Table 1!), while Table 2's blue-gray top ($y=8..14$ at $x=26..34$, and $y=13..14$ across $x=14..34$) and full front ledge ($x=14..34, y=15..17$) step cleanly forward and right!
    #             - Table 3 top+ledge: $x=26..44, y=14..22$.
    #               Overlap of 2 over 3: $x=26..34, y=14..17$! Table 2 clearly overhangs Table 3's upper-left quadrant ($9\times 4$ px tucked right under Table 2!), while Table 3's blue-gray top ($y=14..19$ at $x=35..44$, and $y=18..19$ across $x=26..44$) and full front ledge ($x=26..44, y=20..22$) step cleanly forward and right!
    #             - Look at the THREE DISTINCT LEDGES across the front:
    #               - Ledge 1 (left/upper): $x=2..25, y=10..12$
    #               - Ledge 2 (center/mid): $x=14..34, y=15..17$
    #               - Ledge 3 (right/front): $x=26..44, y=20..22$
    #             - And look at ALL the broad copper legs visible across the front:
    #               - Table 1 left leg: $x=3..7, y=13..25$ (broad 5px copper pillar!)
    #               - Table 1 back-left leg: $x=9..12, y=13..21$
    #               - Table 2 left leg: $x=15..19, y=18..28$ (broad 5px copper pillar!)
    #               - Table 2 back-left leg: $x=21..23, y=18..24$
    #               - Table 3 left leg: $x=27..31, y=23..30$ (broad 5px copper pillar!)
    #               - Table 3 right leg: $x=39..43, y=23..30$ (broad 5px copper pillar!)
    #               - Table 3 back-right leg: $x=34..37, y=23..27$
    #
    #             Let's double check Rule 1:
    #             "the top plane is clearly visible (about 25-45% of the object's height) above a front face that shows depth and material detail."
    #             Let's check the top plane ratio!
    #             Total sprite height: $y=2..30$ (29px).
    #             Each table individually:
    #             - Table 1: height $y=2..25$ = 24px; top plane $y=2..10$ = 9px (9/24 = 37.5%!).
    #             - Table 2: height $y=8..28$ = 21px; top plane $y=8..15$ = 8px (8/21 = 38.1%!).
    #             - Table 3: height $y=14..30$ = 17px; top plane $y=14..20$ = 7px (7/17 = 41.2%!).
    #             Every single table has its top plane between 37% and 41% of its height — smack in the sweet spot of 25-45%!

    cop = PAL["orange"]
    fwood = PAL["floorwood"]
    tile = PAL["tile"]

    # Draw from front-bottom (Smallest, Table 3) or back-to-front?
    # Wait: in our 3D nesting geometry:
    # Table 3 is tucked UNDER Table 2 at (x=26..34, y=14..17), AND Table 3's front/legs (y=18..30) are IN FRONT of Table 2's right side (y=18..28)!
    # Think carefully about that!
    # At y=14..17 (slab height of Table 2), Table 2's top overhang is ABOVE Table 3's back-left corner -> Table 2 occludes Table 3!
    # At y=18..28 (below Table 2's slab), Table 3 is FURTHER FORWARD toward the camera -> Table 3 occludes anything behind it!
    # Let's verify that! Yes!! That is how true 3D nesting occlusion works:
    # The upper table's TOP SLAB overhangs the lower table's rear top surface, while the lower table's FRONT BODY stands in front of the upper table's rear/under-space!
    # Let's draw in exact 3D depth order:
    # 1. Draw Table 1's legs & under-frame FIRST (y=13..25)
    # 2. Draw Table 2's legs & under-frame (y=18..28)
    # 3. Draw Table 3 completely (legs y=23..30 + top & ledge y=14..22)
    # 4. Draw Table 2's top & front ledge OVER Table 3's tucked back-left corner (x=14..34, y=8..18), plus cast shadow from Table 2 onto Table 3's top!
    # 5. Draw Table 1's top & front ledge OVER Table 2's tucked back-left corner (x=2..25, y=2..13), plus cast shadow from Table 1 onto Table 2's top!

    def draw_table_legs(x0, w, rim_y1, bot_y, leg_w, z_shade, show_right_front=True):
        x1 = x0 + w - 1
        # Back legs (darker, slightly shorter in y)
        bl_x = x0 + leg_w + 2
        if bl_x + 3 < x1 - leg_w:
            rect(img, bl_x, rim_y1 + 1, bl_x + 3, bot_y - 4, cop[0])
            rect(img, bl_x + 1, rim_y1 + 1, bl_x + 2, bot_y - 5, fwood[1])
            hline(img, bl_x, bl_x + 3, bot_y - 4, cop[0])
        if show_right_front:
            br_x = x1 - leg_w - 4
            if br_x > bl_x + 4:
                rect(img, br_x, rim_y1 + 1, br_x + 3, bot_y - 4, cop[0])
                rect(img, br_x + 1, rim_y1 + 1, br_x + 2, bot_y - 5, fwood[0])

        # Copper apron bar under slab
        rect(img, x0 + 1, rim_y1 + 1, x1 - 1, rim_y1 + 2, cop[0])
        hline(img, x0 + 2, x1 - 2, rim_y1 + 1, fwood[2 if z_shade == 0 else 1])

        # Front broad copper legs
        legs = [(False, x0 + 1)]
        if show_right_front:
            legs.append((True, x1 - leg_w))
        for is_right, lx in legs:
            lx1 = lx + leg_w - 1
            rect(img, lx, rim_y1 + 1, lx1, bot_y, cop[0])
            fill_c = cop[3] if not is_right else cop[2]
            hl_c = cop[5] if (not is_right and z_shade == 0) else (cop[4] if not is_right else cop[3])
            rect(img, lx + 1, rim_y1 + 1, lx1 - 1, bot_y - 1, fill_c)
            vline(img, lx + 1, rim_y1 + 2, bot_y - 2, hl_c)
            vline(img, lx1 - 1, rim_y1 + 1, bot_y - 1, fwood[2])
            # Cast shadow right under slate ledge
            hline(img, lx + 1, lx1 - 1, rim_y1 + 1, fwood[0])
            # Dwarven stepped copper foot collar & rivet
            hline(img, lx + 1, lx1 - 1, bot_y - 2, fwood[1])
            hline(img, lx + 1, lx1 - 1, bot_y - 1, hl_c)
            px(img, lx + 2, rim_y1 + 3, cop[5] if not is_right else cop[4])

    def draw_table_top(x0, y0, w, top_h, rim_h, z_shade):
        x1 = x0 + w - 1
        top_y1 = y0 + top_h - 1
        rim_y1 = top_y1 + rim_h

        # Blue-gray slate colors (combining kawara & tile ramps for unmistakable blue-gray slate)
        # Lightest to darkest slate selections depending on tier (upper tier brightest, lower slightly stepped)
        top_fill = tile[4] if z_shade == 0 else (kaw_or_tile := (PAL["kawara"][4] if z_shade == 1 else tile[3]))
        top_hi = tile[6] if z_shade == 0 else (tile[5] if z_shade == 1 else PAL["kawara"][5])
        edge_spec = PAL["kawara"][7] if z_shade == 0 else tile[6]
        ledge_hi = tile[3] if z_shade == 0 else PAL["kawara"][3]
        ledge_dk = tile[2] if z_shade == 0 else PAL["kawara"][2]
        out_c = tile[0]

        rect(img, x0, y0, x1, rim_y1, out_c)
        # Top plane
        rect(img, x0 + 1, y0 + 1, x1 - 1, top_y1, top_fill)
        # Top-left rim bevel light
        hline(img, x0 + 1, x1 - 2, y0 + 1, top_hi)
        vline(img, x0 + 1, y0 + 1, top_y1, top_hi)
        px(img, x0 + 1, y0 + 1, edge_spec)
        # Right inner edge subtle shade
        vline(img, x1 - 1, y0 + 2, top_y1, PAL["kawara"][3])

        # Slate cleft stone striations & chiseled surface texture
        hline(img, x0 + 4, x0 + w // 2, y0 + 3, top_hi)
        hline(img, x0 + w // 2 - 1, x1 - 4, y0 + top_h - 3, PAL["kawara"][3])
        px(img, x0 + 3, y0 + 4, top_hi)
        px(img, x1 - 5, y0 + 2, PAL["kawara"][4])

        # Crisp front edge highlight separating top plane from front vertical ledge!
        hline(img, x0 + 1, x1 - 1, top_y1, edge_spec)
        px(img, x0 + 1, top_y1, PAL["kawara"][7])
        px(img, x1 - 1, top_y1, top_hi)

        # Thick front chiseled blue-gray slate ledge (3px face + bottom outline)
        hline(img, x0 + 1, x1 - 1, top_y1 + 1, ledge_hi)
        for ry in range(top_y1 + 2, rim_y1):
            hline(img, x0 + 1, x1 - 1, ry, ledge_dk)
        # Left light / right dark on front ledge
        for ry in range(top_y1 + 1, rim_y1):
            px(img, x0 + 1, ry, top_hi)
            px(img, x1 - 1, ry, tile[1])
        # Chisel vertical notch marks along front slate ledge
        px(img, x0 + w // 3, top_y1 + 1, top_hi)
        px(img, x0 + (2 * w) // 3, top_y1 + 2, tile[1])

        # Flush dwarven copper corner inlays on front ledge corners
        rect(img, x0 + 1, top_y1 + 1, x0 + 2, top_y1 + 2, cop[4])
        px(img, x0 + 1, top_y1 + 1, cop[5])
        rect(img, x1 - 2, top_y1 + 1, x1 - 1, top_y1 + 2, cop[2])
        px(img, x1 - 2, top_y1 + 1, cop[3])

        hline(img, x0, x1, rim_y1, out_c)

    # Coordinates:
    # Table 1 (Top/Back-left): x=2, y=2, w=24, top_h=8 (y=2..9), rim_h=3 (y=10..12), legs y=13..25
    # Table 2 (Mid):           x=14, y=8, w=21, top_h=7 (y=8..14), rim_h=3 (y=15..17), legs y=18..28
    # Table 3 (Front-right):   x=26, y=14, w=19, top_h=6 (y=14..19), rim_h=3 (y=20..22), legs y=23..30

    # Step 1: Table 1 legs (open nesting right side / back leg tucked)
    draw_table_legs(2, 24, 12, 25, 5, z_shade=0, show_right_front=False)
    # Step 2: Table 2 legs
    draw_table_legs(14, 21, 17, 28, 5, z_shade=1, show_right_front=False)
    # Step 3: Table 3 legs + Table 3 top
    draw_table_legs(26, 19, 22, 30, 5, z_shade=2, show_right_front=True)
    draw_table_top(26, 14, 19, 6, 3, z_shade=2)

    # Cast shadow from Table 2's overhanging slab onto Table 3's tucked upper-left slate surface
    rect(img, 27, 15, 35, 18, tile[1])
    vline(img, 35, 15, 18, tile[2])
    hline(img, 27, 35, 18, tile[2])

    # Step 4: Table 2 top (overlaps Table 3's tucked back-left corner)
    draw_table_top(14, 8, 21, 7, 3, z_shade=1)

    # Cast shadow from Table 1's overhanging slab onto Table 2's tucked upper-left slate surface
    rect(img, 15, 9, 26, 13, tile[1])
    vline(img, 26, 9, 13, tile[2])
    hline(img, 15, 26, 13, tile[2])

    # Step 5: Table 1 top (overlaps Table 2's tucked back-left corner)
    draw_table_top(2, 2, 24, 8, 3, z_shade=0)

    return img


def draw_hammerhead_bolster():
    """32x16: A leather bolster lies flat in the shape of a double-faced hammerhead,
    with broad square ends and a red quilted band around its narrower middle."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    lth = PAL["cha"]        # 0..7 rich warm dwarven saddle leather
    wood = PAL["wood"]      # 0..6 stitched seams / deep leather creases
    red = PAL["red"]        # 0..5 crimson red quilted band
    maple = PAL["maple"]    # 0..5 deep quilted red shading
    gold = PAL["yellow"]    # 0..5 brass/gold Piping or studs on bolster band
    shd = PAL["ink"][0]
    shd2 = PAL["asphalt"][0]

    # Contact shadow under the double-faced hammerhead bolster
    # Broad left square head: x=2..10, Narrow middle waist: x=11..20, Broad right square head: x=21..29
    rect(img, 3, 14, 10, 14, shd)
    px(img, 2, 14, shd2)
    rect(img, 11, 13, 20, 13, shd)
    hline(img, 11, 20, 14, shd2)
    rect(img, 21, 14, 28, 14, shd)
    px(img, 29, 14, shd2)

    # Double-faced hammerhead silhouette in strict 3/4 top-down view:
    # A double-faced dwarven warhammer head lying flat as a plump stuffed leather bolster pillow!
    # - Left broad square hammer-face block:  x=2..10 (9px wide), y=1..13 (top plane y=2..6, front face y=7..12)
    # - Narrower middle waist (with red quilted band): x=11..20 (10px wide), y=3..12 (recessed back at y=3, stepped in at front to y=11..12!)
    # - Right broad square hammer-face block: x=21..29 (9px wide), y=1..13 (top plane y=2..6, front face y=7..12)
    # Notice how stepping the middle waist BOTH at the back edge (y=3 vs y=1) AND at the front edge (y=12 vs y=13)
    # gives an unmistakable double-faced hammerhead silhouette at 1x!

    # --- 1. MIDDLE WAIST & RED QUILTED BAND (x=10..21, drawn first or seamlessly connected) ---
    # Waist spans x=11..20; let's have 1px leather neck collar at x=11 and x=20, and a rich 8px wide
    # RED QUILTED BAND across x=12..19 (or full red quilted band x=11..20!).
    # Full red quilted band across the narrower middle (x=11..20) makes the red quilted waist read huge and bold at 32x16!
    # Outline of narrower middle (x=11..20, y=3..12):
    rect(img, 11, 3, 20, 12, red[0])

    # Top plane of red quilted band (y=4..7)
    rect(img, 11, 4, 20, 7, red[3])
    hline(img, 11, 20, 4, red[4])  # top-lit cushion curve
    # Front face of red quilted band (y=8..11)
    rect(img, 11, 8, 20, 11, red[2])
    hline(img, 11, 20, 7, red[4])  # rounded bolster crown highlight between top & front
    hline(img, 11, 20, 11, red[1]) # bottom curve shade

    # Diamond / diagonal quilted tuft pattern across the red band!
    # Dark quilted stitch channels + puffed bright red diamond pillows between stitches
    for qx in range(11, 21):
        for qy in range(4, 12):
            # Criss-cross diamond quilting: (qx + qy) % 3 == 0 or diagonal lattice
            if (qx + qy) % 3 == 0:
                c = red[1] if qy < 8 else maple[1]
                px(img, qx, qy, c)
            elif (qx - qy) % 3 == 0:
                c = red[2] if qy < 7 else red[1]
                px(img, qx, qy, c)
            else:
                # Puffed tuft center highlight!
                if qy in (4, 5, 6):
                    px(img, qx, qy, red[5] if qy == 5 else red[4])
                elif qy in (7, 8):
                    px(img, qx, qy, red[4])
                else:
                    px(img, qx, qy, red[3])

    # Brass/gold piped trim cords bordering left & right edges of the red quilted band (x=11 and x=20)
    for bx in (11, 20):
        px(img, bx, 3, wood[0])
        px(img, bx, 4, gold[4])
        px(img, bx, 5, gold[5])
        px(img, bx, 6, gold[4])
        px(img, bx, 7, gold[3])
        px(img, bx, 8, gold[3])
        px(img, bx, 9, gold[2])
        px(img, bx, 10, gold[2])
        px(img, bx, 11, gold[1])
        px(img, bx, 12, wood[0])

    # --- 2. LEFT BROAD SQUARE LEATHER HAMMERHEAD END (x=2..10, y=1..13) ---
    # Square hammerhead block with slightly chamfered/stitched leather corners so it reads as stuffed leather
    rect(img, 2, 1, 10, 13, lth[0])
    # Tiny corner trim on outer corners only (1px at y=1,x=2 and y=13,x=2) to look chunky square yet organic
    px(img, 2, 1, (0, 0, 0, 0))
    px(img, 2, 2, lth[0])
    px(img, 3, 1, lth[0])

    # Top leather plane of left square head (y=2..6, x=3..9) -> 5px top height out of 12px = 41% top plane!
    rect(img, 3, 2, 9, 6, lth[5])
    # Top-left plump leather highlight
    hline(img, 3, 8, 2, lth[6])
    vline(img, 3, 2, 6, lth[6])
    px(img, 4, 2, lth[7])
    px(img, 5, 2, lth[7])
    px(img, 3, 3, lth[7])
    # Subtle cushion dip / leather grain on top
    px(img, 6, 4, lth[4])
    px(img, 7, 4, lth[4])
    vline(img, 9, 3, 6, lth[4])

    # Stitched horizontal piping seam between top plane and front vertical hammer-face (y=6..7)
    hline(img, 3, 9, 6, lth[6])
    # Dashed saddle-stitching along the square crown seam
    for sx in (4, 6, 8):
        px(img, sx, 6, lth[7])
        px(img, sx + 1, 6, lth[4])

    # Front vertical face of left broad square end (y=7..12, x=3..9)
    rect(img, 3, 7, 9, 12, lth[3])
    hline(img, 3, 9, 7, lth[4])
    vline(img, 3, 7, 11, lth[5])  # left beveled hammer-face highlight (shows flat square striking end on left!)
    vline(img, 4, 7, 11, lth[4])
    # Recessed stitched leather panel on front of left hammer block
    rect(img, 5, 8, 8, 11, lth[2])
    px(img, 5, 8, lth[4])
    px(img, 6, 8, lth[3])
    hline(img, 3, 9, 12, lth[1])
    # Corner leather tack / rivet on square head
    px(img, 4, 11, lth[1])
    px(img, 9, 8, lth[2])
    px(img, 9, 11, lth[1])
    # Inner step shadow where left broad head meets narrower waist (x=10)
    vline(img, 10, 2, 12, lth[0])
    vline(img, 9, 3, 11, lth[3])
    px(img, 9, 2, lth[5])
    px(img, 10, 1, (0, 0, 0, 0))
    px(img, 10, 13, (0, 0, 0, 0))
    hline(img, 3, 9, 13, lth[0])

    # --- 3. RIGHT BROAD SQUARE LEATHER HAMMERHEAD END (x=21..29, y=1..13) ---
    rect(img, 21, 1, 29, 13, lth[0])
    px(img, 29, 1, (0, 0, 0, 0))
    px(img, 21, 1, (0, 0, 0, 0))
    px(img, 21, 13, (0, 0, 0, 0))

    # Top leather plane of right square head (y=2..6, x=22..28)
    rect(img, 22, 2, 28, 6, lth[5])
    hline(img, 22, 27, 2, lth[6])
    vline(img, 22, 2, 6, lth[6])
    px(img, 23, 2, lth[7])
    px(img, 22, 3, lth[6])
    # Right edge of top plane slightly darker (light from top-left)
    vline(img, 28, 3, 6, lth[3])
    px(img, 25, 4, lth[4])
    px(img, 26, 4, lth[4])

    # Saddle-stitched front crown seam (y=6)
    for sx in (22, 24, 26):
        px(img, sx, 6, lth[6])
        px(img, sx + 1, 6, lth[4])
    px(img, 28, 6, lth[3])

    # Front vertical face of right broad square end (y=7..12, x=22..28)
    rect(img, 22, 7, 28, 12, lth[3])
    hline(img, 22, 27, 7, lth[4])
    vline(img, 22, 7, 11, lth[4])  # left inner vertical step of right hammer block catches top-left light!
    # Recessed stitched leather square detail & shaded right hammer face
    rect(img, 23, 8, 26, 11, lth[2])
    px(img, 23, 8, lth[3])
    vline(img, 27, 7, 12, lth[2])
    vline(img, 28, 7, 12, lth[1])  # shaded right outer face
    hline(img, 22, 28, 12, lth[1])
    px(img, 28, 12, wood[1])

    # Subtle ambient shadow cast by left broad block onto left edge of waist (x=11..12)
    px(img, 11, 8, gold[2])
    px(img, 11, 9, gold[1])
    px(img, 12, 9, maple[2])
    px(img, 12, 10, maple[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-copper-sausage-cart", (48, 32), draw_sausage_cart()),
        ("fa-dwarven-slate-nesting-tables", (48, 32), draw_nesting_tables()),
        ("fa-dwarven-hammerhead-bolster", (32, 16), draw_hammerhead_bolster()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()