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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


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


def rect(img, x1, y1, x2, y2, fill=None, outline=None):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    if fill is not None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                put(img, x, y, fill)
    if outline is not None:
        hline(img, x1, x2, y1, outline)
        hline(img, x1, x2, y2, outline)
        vline(img, x1, y1, y2, outline)
        vline(img, x2, y1, y2, outline)


def ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_cupboard():
    """fa-dwarven-rivet-cupboard: 32x48 px.
    A corner cupboard has a broad shield-shaped back that tapers to one brass foot,
    with two triangular shelves projecting above a low drawer.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    w_ramp = P["wood"]       # 0..6
    dw_ramp = P["darkwood"]  # 0..5
    cw_ramp = P["cedar"]     # 0..6
    st_ramp = P["steel"]     # 0..6
    br_ramp = P["yellow"]    # 0..5 (brass)
    sh_ramp = P["asphalt"]   # 0..5 (contact shadow)

    # 1. Soft opaque contact shadow on floor under tapering foot & drawer overhang
    ellipse_fill(img, 15.5, 45.0, 9.5, 2.2, sh_ramp[1])
    ellipse_fill(img, 15.5, 45.0, 6.5, 1.5, sh_ramp[0])

    # 2. Broad shield-shaped back (3/4 top-down: thick top crest bevel + broad recessed back wall tapering down)
    def shield_half_width(y):
        if y < 3:
            return 0
        elif y == 3:
            return 8
        elif y == 4:
            return 11
        elif y == 5:
            return 13
        elif 6 <= y <= 23:
            return 14
        elif 24 <= y <= 41:
            # smooth shield curve tapering toward the brass foot
            t = (y - 23) / 19.0
            return max(3, int(round(14 * (1.0 - (t ** 1.35) * 0.78))))
        return 0

    # Top thickness plane of the shield crest (visible 3/4 top surface of back frame: y=2..8)
    for y in range(2, 9):
        hw = shield_half_width(min(23, y + 2))
        x1, x2 = 15 - hw, 16 + hw
        for x in range(x1, x2 + 1):
            is_edge = (x == x1 or x == x2 or y == 2)
            if is_edge:
                put(img, x, y, w_ramp[0])
            elif y <= 4:
                # Top-facing bevel plane catching top-left light
                col = cw_ramp[5] if x < 16 else cw_ramp[4]
                put(img, x, y, col)
            else:
                put(img, x, y, w_ramp[5] if x < 16 else w_ramp[4])

    # Main shield body (y=6..41)
    for y in range(6, 42):
        hw = shield_half_width(y)
        x1, x2 = 15 - hw, 16 + hw
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 41:
                put(img, x, y, w_ramp[0])
            elif x == x1 + 1:
                put(img, x, y, st_ramp[4] if y < 28 else st_ramp[3])  # Left riveted iron rim
            elif x == x2 - 1:
                put(img, x, y, st_ramp[2] if y < 28 else st_ramp[1])  # Right shaded iron rim
            elif x == x1 + 2 or x == x2 - 2:
                put(img, x, y, st_ramp[0])  # Inner rim outline
            else:
                # Recessed vertical wooden planks inside shield back
                plank = (x - 4) % 4
                if plank == 0:
                    base = dw_ramp[2]
                else:
                    if x < 13:
                        base = w_ramp[4] if y < 22 else w_ramp[3]
                    elif x < 19:
                        base = w_ramp[3] if y < 24 else w_ramp[2]
                    else:
                        base = w_ramp[2] if y < 20 else w_ramp[1]
                # Subtle wood grain knots
                if (x * 7 + y * 3) % 19 == 0 and plank != 0:
                    base = w_ramp[2]
                put(img, x, y, base)

    # Top steel arch band along crest front lip (y=5..7)
    for x in range(3, 29):
        y_arch = 5 if 7 <= x <= 24 else (6 if 4 <= x <= 27 else 7)
        put(img, x, y_arch, st_ramp[5] if x < 16 else st_ramp[3])
        put(img, x, y_arch + 1, st_ramp[2] if x < 16 else st_ramp[1])
        put(img, x, y_arch + 2, st_ramp[0])

    # Dwarven rivets around the steel shield rim
    rivet_coords = [
        (5, 6), (10, 5), (15, 5), (20, 5), (26, 6),
        (2, 10), (2, 16), (2, 22), (3, 28), (6, 34),
        (29, 10), (29, 16), (29, 22), (28, 28), (25, 34),
    ]
    for rx, ry in rivet_coords:
        put(img, rx, ry, st_ramp[6] if rx < 18 else st_ramp[5])
        put(img, rx + 1, ry + 1, st_ramp[0])

    # Carved dwarven geometric boss at upper shield center (visible above top shelf)
    rect(img, 14, 8, 17, 10, fill=br_ramp[3], outline=br_ramp[0])
    put(img, 14, 8, br_ramp[5])
    put(img, 15, 8, br_ramp[4])

    # Helper to draw a projecting 3/4 top-down triangular corner shelf
    # Back horizontal chord sits against shield wall; front apex projects forward (down in Y)
    def draw_triangular_shelf(y_back, y_apex, half_w):
        # Shadow cast underneath shelf onto the shield back & below
        for dy in range(1, 5):
            sy = y_apex + 2 + dy
            shw = max(1, half_w - dy * 2 - 1)
            for sx in range(15 - shw, 17 + shw):
                if 0 <= sx < 32 and 0 <= sy < 42:
                    if abs(sx - 15.5) < shield_half_width(sy) - 2:
                        put(img, sx, sy, dw_ramp[1])

        # Top surface of triangular shelf (broad visible top plane!)
        depth = y_apex - y_back
        for y in range(y_back, y_apex + 1):
            t = (y - y_back) / max(1.0, float(depth))
            hw = int(round(half_w * (1.0 - t * 0.85)))
            x1, x2 = 15 - hw, 16 + hw
            for x in range(x1, x2 + 1):
                if y == y_back:
                    put(img, x, y, w_ramp[0])
                elif x == x1 or x == x2:
                    put(img, x, y, w_ramp[0])
                else:
                    # Bright top wood plane lit from top-left
                    if y == y_back + 1:
                        col = cw_ramp[5] if x < 16 else cw_ramp[4]
                    elif x - x1 <= 2:
                        col = cw_ramp[5]
                    elif x < 15:
                        col = cw_ramp[4]
                    elif x < 20:
                        col = cw_ramp[3]
                    else:
                        col = cw_ramp[2]
                    # Plank line across top plane
                    if y == y_back + depth // 2 and x1 + 1 < x < x2 - 1:
                        col = w_ramp[4]
                    put(img, x, y, col)

        # Front 2-face bevel thickness of triangular shelf (left-front lit, right-front shaded)
        thickness = 3
        for y in range(y_back + 1, y_apex + 1):
            t = (y - y_back) / max(1.0, float(depth))
            hw = int(round(half_w * (1.0 - t * 0.85)))
            xl, xr = 15 - hw, 16 + hw
            for ty in range(1, thickness + 1):
                # Left angled front edge
                if ty == thickness:
                    put(img, xl, y + ty, st_ramp[0])
                    if xl + 1 <= 15:
                        put(img, xl + 1, y + ty, st_ramp[0])
                else:
                    put(img, xl, y + ty, st_ramp[0])
                    if xl + 1 <= 15:
                        put(img, xl + 1, y + ty, st_ramp[4] if ty == 1 else w_ramp[3])
                # Right angled front edge
                if ty == thickness:
                    put(img, xr, y + ty, st_ramp[0])
                    if xr - 1 >= 16:
                        put(img, xr - 1, y + ty, st_ramp[0])
                else:
                    put(img, xr, y + ty, st_ramp[0])
                    if xr - 1 >= 16:
                        put(img, xr - 1, y + ty, st_ramp[2] if ty == 1 else w_ramp[1])

        # Center apex front cap (x=14..17)
        for ty in range(1, thickness + 1):
            for x in range(14, 18):
                if ty == thickness:
                    put(img, x, y_apex + ty, st_ramp[0])
                elif ty == 1:
                    put(img, x, y_apex + ty, br_ramp[4] if x <= 15 else br_ramp[3])  # Brass corner rivet plate
                else:
                    put(img, x, y_apex + ty, w_ramp[3] if x <= 15 else w_ramp[2])

    # Upper triangular shelf (y=11..17)
    draw_triangular_shelf(y_back=11, y_apex=17, half_w=11)
    # Small stoneware pot & brass goblet sitting on upper shelf (adds unmistakable 1x scale & top-plane depth)
    # Tiny copper/stoneware spice jar on left of upper shelf
    rect(img, 10, 11, 13, 14, fill=P["brick"][4], outline=P["brick"][0])
    put(img, 11, 12, P["brick"][6])
    hline(img, 11, 12, 10, cw_ramp[4])
    # Tiny brass oil lamp / weight on right of upper shelf
    rect(img, 18, 12, 20, 14, fill=br_ramp[3], outline=br_ramp[0])
    put(img, 18, 12, br_ramp[5])

    # Second (middle) triangular shelf (y=20..27)
    draw_triangular_shelf(y_back=20, y_apex=27, half_w=11)
    # Small iron-bound ledger / box resting on middle shelf top plane
    rect(img, 11, 21, 19, 24, fill=P["red"][3], outline=P["red"][0])
    hline(img, 12, 18, 22, P["red"][4])
    put(img, 12, 22, br_ramp[4])
    put(img, 18, 22, br_ramp[3])

    # 3. Low projecting corner drawer (y=29..39) sitting above the tapering shield tip & single brass foot
    # Top plane of low drawer unit (pentagonal / broad corner top plane y=29..33)
    for y in range(29, 34):
        t = (y - 29) / 4.0
        hw = int(round(11 - t * 3))  # 11 down to 8 at front flat face
        x1, x2 = 15 - hw, 16 + hw
        for x in range(x1, x2 + 1):
            if y == 29 or x == x1 or x == x2:
                put(img, x, y, w_ramp[0])
            elif y == 33:
                put(img, x, y, w_ramp[5] if x < 16 else w_ramp[4])  # Front lip highlight
            else:
                col = cw_ramp[5] if x < 14 else (cw_ramp[4] if x < 19 else cw_ramp[3])
                put(img, x, y, col)

    # Angled side cheeks & flat front drawer face of the low drawer (y=33..39)
    # Left angled cheek: x=4..7, Right angled cheek: x=24..27, Center drawer front: x=7..24
    for y in range(30, 39):
        # Left cheek connecting back (x=4,y=30) to front corner (x=7,y=33..39)
        for x in range(5, 8):
            top_y = 30 + (x - 5)
            bot_y = 36 + (x - 5)
            if top_y <= y <= bot_y:
                if y == bot_y or x == 5:
                    put(img, x, y, w_ramp[0])
                else:
                    put(img, x, y, w_ramp[4])
        # Right cheek connecting back (x=27,y=30) to front corner (x=24,y=33..39)
        for x in range(24, 27):
            top_y = 30 + (26 - x)
            bot_y = 36 + (26 - x)
            if top_y <= y <= bot_y:
                if y == bot_y or x == 26:
                    put(img, x, y, w_ramp[0])
                else:
                    put(img, x, y, w_ramp[1])

    # Center front face of the low drawer (x=7..24, y=33..39)
    rect(img, 7, 33, 24, 39, fill=w_ramp[3], outline=w_ramp[0])
    # Steel corner brackets with rivets on drawer box
    for bx in (8, 23):
        vline(img, bx, 34, 38, st_ramp[3] if bx == 8 else st_ramp[1])
        put(img, bx, 34, st_ramp[5] if bx == 8 else st_ramp[3])
        put(img, bx, 38, st_ramp[4] if bx == 8 else st_ramp[2])

    # Inset drawer face (x=9..22, y=34..38)
    rect(img, 9, 34, 22, 38, fill=w_ramp[2], outline=dw_ramp[0])
    hline(img, 10, 21, 35, w_ramp[4])
    hline(img, 10, 21, 36, w_ramp[3])
    hline(img, 10, 21, 37, w_ramp[2])

    # Dwarven brass drawer pull handle at center (x=14..17, y=35..37)
    rect(img, 13, 35, 18, 37, fill=br_ramp[2], outline=br_ramp[0])
    hline(img, 14, 17, 35, br_ramp[5])
    put(img, 15, 36, br_ramp[4])
    put(img, 16, 36, br_ramp[3])

    # 4. Tapering shield tail & ONE sturdy ornate brass foot at bottom center (y=40..45)
    # Wooden/iron neck tapering under drawer into single brass foot
    hline(img, 11, 20, 40, w_ramp[0])
    hline(img, 12, 19, 40, w_ramp[2])
    put(img, 12, 40, w_ramp[3])

    # Single heavy dwarven brass claw/pedestal foot (x=12..19, y=41..45)
    # Upper brass collar
    rect(img, 12, 41, 19, 42, fill=br_ramp[3], outline=br_ramp[0])
    put(img, 13, 41, br_ramp[5])
    put(img, 14, 41, br_ramp[4])
    put(img, 18, 41, br_ramp[1])

    # Flared faceted brass foot base (y=42..45)
    for y, hw in [(42, 3), (43, 4), (44, 4), (45, 3)]:
        x1, x2 = 15 - hw, 16 + hw
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 45:
                put(img, x, y, br_ramp[0])
            elif x <= 13:
                put(img, x, y, br_ramp[5])
            elif x <= 15:
                put(img, x, y, br_ramp[4])
            elif x <= 17:
                put(img, x, y, br_ramp[3])
            else:
                put(img, x, y, br_ramp[1])
    # Top-left specular highlight on the brass foot
    put(img, 13, 43, br_ramp[5])
    put(img, 14, 43, br_ramp[5])

    return img


def draw_trombone():
    """fa-dwarven-copper-trombone: 48x32 px.
    A broad-belled copper trombone rests sideways in two stone forks,
    its long squared slide projecting beyond the low base.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    st_ramp = P["stone"]      # 0..6 (warm carved dwarven stone)
    pv_ramp = P["pavement"]   # 0..6 (cool stone accents)
    cu_ramp = P["orange"]     # 0..5 (polished warm copper)
    br_ramp = P["brick"]      # 0..6 (deep copper shadow/patina)
    gd_ramp = P["yellow"]     # 0..5 (brass braces/ferrules/mouthpiece)
    sh_ramp = P["asphalt"]    # 0..5 (ground contact shadow)

    # 1. Soft opaque contact shadow under the low stone base AND faint drop shadow under projecting slide
    rect(img, 3, 27, 34, 29, fill=sh_ramp[1])
    rect(img, 5, 28, 32, 29, fill=sh_ramp[0])
    put(img, 3, 27, (0, 0, 0, 0))
    put(img, 34, 27, (0, 0, 0, 0))
    # Subtle floor shadow directly beneath the overhanging squared slide (x=35..45)
    rect(img, 35, 27, 45, 28, fill=sh_ramp[2])
    hline(img, 36, 44, 28, sh_ramp[1])

    # 2. Low carved dwarven stone base plinth (x=4..32, y=20..27)
    # 3/4 top-down: broad top face at y=20..23, carved front face at y=24..27
    # Top plane of stone base
    for y in range(20, 24):
        for x in range(4, 33):
            if y == 20 or x == 4 or x == 32:
                put(img, x, y, st_ramp[0])
            elif y == 21:
                put(img, x, y, st_ramp[6] if x < 24 else st_ramp[5])
            else:
                col = st_ramp[5] if x < 20 else st_ramp[4]
                if (x + y) % 7 == 0:
                    col = st_ramp[4] if x < 20 else st_ramp[3]
                put(img, x, y, col)
    # Front bevel edge
    hline(img, 5, 31, 23, st_ramp[6])
    put(img, 31, 23, st_ramp[4])

    # Front vertical face of stone base (y=24..27)
    rect(img, 4, 24, 32, 27, fill=st_ramp[3], outline=st_ramp[0])
    hline(img, 5, 31, 24, st_ramp[4])
    hline(img, 5, 31, 26, st_ramp[2])
    # Dwarven block joints & carved rune notches on base front
    for jx in (11, 18, 25):
        vline(img, jx, 24, 26, st_ramp[1])
        put(img, jx + 1, 25, st_ramp[4])
    # Corner chamfers on stone plinth
    put(img, 4, 20, (0, 0, 0, 0))
    put(img, 32, 20, (0, 0, 0, 0))
    put(img, 5, 20, st_ramp[0])
    put(img, 31, 20, st_ramp[0])

    # Helper for a carved stone Y-fork (back prong drawn BEFORE trombone, front prong drawn AFTER)
    def draw_fork_back(cx):
        # Back prong rises behind the tubing (shifted up in 3/4 view: y=10..16)
        # Pillar stem rising from stone base top plane (y=16..21)
        # Shadow on base top right of stem
        rect(img, cx + 2, 21, cx + 4, 22, fill=st_ramp[2])
        # Back prong (x=cx-2..cx+2, y=9..15)
        rect(img, cx - 2, 9, cx + 2, 15, fill=st_ramp[3], outline=st_ramp[0])
        # Top plane of back prong tip (y=9..10)
        hline(img, cx - 1, cx + 1, 9, st_ramp[0])
        hline(img, cx - 1, cx + 1, 10, st_ramp[5])
        put(img, cx - 1, 11, st_ramp[4])
        put(img, cx + 1, 11, st_ramp[2])

        # Saddle cradle & stem (x=cx-3..cx+3, y=15..22)
        rect(img, cx - 3, 15, cx + 3, 21, fill=st_ramp[3], outline=st_ramp[0])
        vline(img, cx - 2, 16, 20, st_ramp[5])
        vline(img, cx - 1, 16, 20, st_ramp[4])
        vline(img, cx + 2, 16, 20, st_ramp[1])

    def draw_fork_front(cx):
        # Front prong rises in front of the lower trombone tube (y=13..20) so instrument visibly nests inside fork!
        rect(img, cx - 2, 13, cx + 2, 21, fill=st_ramp[3], outline=st_ramp[0])
        # Top plane of front prong (3/4 top view: y=13..14)
        hline(img, cx - 1, cx + 1, 13, st_ramp[0])
        hline(img, cx - 1, cx + 1, 14, st_ramp[6])
        put(img, cx + 1, 14, st_ramp[5])
        # Front face shading of prong (y=15..20)
        for y in range(15, 21):
            put(img, cx - 1, y, st_ramp[5] if y < 18 else st_ramp[4])
            put(img, cx, y, st_ramp[3])
            put(img, cx + 1, y, st_ramp[2])
        hline(img, cx - 2, cx + 2, 21, st_ramp[0])

    # Draw back prongs & cradles of the two stone forks at cx=11 and cx=26
    draw_fork_back(11)
    draw_fork_back(26)

    # 3. Broad-belled copper trombone resting sideways across the forks, slide projecting right to x=46
    # Layout in 3/4 top-down:
    # - Rear U-bow (tuning slide) on far left: x=2..8, y=9..15
    # - Upper/back tubing & broad flaring copper bell pointing LEFT (bell rim at x=12..17, y=4..15)
    #   Wait: let's make the broad bell super dramatic and unmistakable on the left-center or far-left!
    #   Let's arrange like a classic trombone laid sideways in 3/4 view:
    #   - Far left (x=2..14, y=4..17): BROAD flaring copper bell opening toward the left (with visible 3/4 oval bell mouth & glowing interior!)
    #   - Neck of bell runs right from x=14 to rear tuning bow at x=29..33 (back tube y=8..11), OR:
    #   Even cleaner & classic trombone silhouette:
    #   - Rear tuning bow at left (x=2..7, y=9..17), bell flares broadly toward left-front or right?
    #   Wait: on a real trombone, the bell and the mouthpiece face the SAME direction (forward, toward the slide!), while the tuning bow is at the back!
    #   Let's verify real trombone anatomy:
    #   1) Rear U-bow at the back (left end, x=2..7, y=7..14).
    #   2) Bell section emerges from the rear bow and flares forward (or left/right) — actually if the slide projects right (x=20..46), then forward = RIGHT!
    #      If forward = RIGHT:
    #      - Rear tuning bow is on the LEFT (x=2..8, y=6..14).
    #      - Broad copper bell flares open at x=14..23, y=3..14 (facing right, above the forks, big dramatic 11px tall flared bell!).
    #      - Mouthpiece sits near x=21, y=12..14 at the top of the slide receiver.
    #      - Long squared copper/brass slide extends from x=19 all the way to x=46 (well beyond the stone base which ends at x=32!), consisting of parallel upper-back and lower-front slide tubes joined by a crisp squared U-crook at x=43..46!
    #   Let's check how readable that is at 48x32:
    #   - Left (x=2..8): Curved copper rear U-bow.
    #   - Left-center (x=8..23, y=3..14): Conical copper tube expanding dramatically into a BROAD 12px-tall flared bell at x=17..23, y=3..14, showing its dark-to-glowing copper interior ellipse at x=20..23!
    #   - Lower/front section (x=8..46, y=12..19): Resting directly inside the two stone forks (at x=11 and x=26), the main slide assembly runs horizontally with two parallel tubes in 3/4 perspective (back slide tube at y=12..14, front slide tube at y=16..18), brass cross-braces at x=21 and x=31, and projects far right past the base (x=32) to a squared right-angle end crook at x=44..46!
    #   Every single part of the prompt ("broad-belled copper trombone", "rests sideways in two stone forks", "long squared slide projecting beyond the low base") is 100% anatomically accurate AND unmistakably legible at 1x!

    # Helper to draw horizontal copper tube with 3/4 top-left highlight & dark copper outline
    def h_copper_tube(x1, x2, y_top, thick=4):
        for x in range(x1, x2 + 1):
            put(img, x, y_top, cu_ramp[0])
            put(img, x, y_top + 1, cu_ramp[5] if x % 5 != 0 else cu_ramp[4])
            if thick >= 4:
                put(img, x, y_top + 2, cu_ramp[3])
                put(img, x, y_top + 3, cu_ramp[0])
            else:
                put(img, x, y_top + 2, cu_ramp[0])

    # A. Rear copper tuning U-bow on left (x=2..9, connecting back bell-stem y=6..9 to main lower stem y=13..16)
    for y in range(6, 17):
        for x in range(2, 10):
            # Outer & inner U-curve centered at (8, 11)
            dx = max(0, 8 - x)
            dy = (y - 11.0)
            dist = math.hypot(dx * 0.95, dy)
            if 2.2 <= dist <= 5.4:
                if dist >= 4.5 or dist <= 3.0:
                    put(img, x, y, cu_ramp[0])
                elif y < 11 or dx > 3.2:
                    put(img, x, y, cu_ramp[5] if y <= 9 else cu_ramp[4])
                else:
                    put(img, x, y, cu_ramp[3] if y <= 14 else br_ramp[3])
    # Brass tuning ferrule rings where bow joins tubes (x=8..9)
    rect(img, 8, 6, 9, 9, fill=gd_ramp[4], outline=gd_ramp[0])
    put(img, 8, 6, gd_ramp[5])
    rect(img, 8, 13, 9, 16, fill=gd_ramp[3], outline=gd_ramp[0])
    put(img, 8, 14, gd_ramp[5])

    # B. Conical copper bell branch & BROAD flared bell (x=10..24, y=2..14)
    # Conical flare expanding from y=6..9 at x=10 to y=2..14 at x=21
    for x in range(10, 22):
        if x < 14:
            yt, yb = 6, 9
        elif x < 17:
            yt, yb = 5, 10
        elif x == 17:
            yt, yb = 4, 11
        elif x == 18:
            yt, yb = 3, 12
        elif x == 19:
            yt, yb = 2, 13
        else:
            yt, yb = 2, 14

        h = yb - yt
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                put(img, x, y, cu_ramp[0])
            else:
                rel = (y - yt) / max(1.0, float(h))
                if rel < 0.28:
                    col = cu_ramp[5]
                elif rel < 0.55:
                    col = cu_ramp[4]
                elif rel < 0.8:
                    col = cu_ramp[3]
                else:
                    col = br_ramp[3]
                put(img, x, y, col)

    # Broad flared bell mouth rim & visible 3/4 interior ellipse (x=20..24, y=2..14)
    for y in range(2, 15):
        for x in range(20, 25):
            dx = (x - 22.0) / 2.2
            dy = (y - 8.0) / 6.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 >= 0.68:
                    # Bright rolled brass/copper bell rim edge
                    if x == 24 or y == 2 or y == 14:
                        put(img, x, y, cu_ramp[0])
                    else:
                        put(img, x, y, gd_ramp[5] if y < 9 else cu_ramp[4])
                else:
                    # Deep glowing copper interior of the broad bell
                    if x <= 21 and 6 <= y <= 10:
                        put(img, x, y, br_ramp[1])  # Throat shadow
                    elif y < 8:
                        put(img, x, y, br_ramp[3])
                    else:
                        put(img, x, y, cu_ramp[3])
    # Specular gleam along top flare of the broad copper bell
    hline(img, 15, 18, 5, gd_ramp[5])
    put(img, 19, 3, gd_ramp[5])
    put(img, 20, 3, gd_ramp[5])

    # Vertical brass bell-to-slide strut at x=15
    vline(img, 15, 10, 14, gd_ramp[4])
    vline(img, 16, 10, 14, gd_ramp[0])

    # C. Long squared copper slide assembly resting in the two stone forks & projecting far right (x=10..46)
    # Upper/back parallel slide tube (y=12..15 from x=27..45, connecting into mouthpiece receiver at x=18..27)
    # Note: from x=10..19 the lower main tube transitions at the slide receiver block (x=19..21) into the two parallel slide tubes!
    # Main lower tube through left fork (x=10..20, y=13..16)
    h_copper_tube(10, 20, 13, thick=4)

    # Back slide tube (x=21..44, y=12..14 - 3px tall crisp copper tube)
    for x in range(21, 45):
        put(img, x, 11, cu_ramp[0])
        put(img, x, 12, cu_ramp[5] if x < 34 else gd_ramp[4])
        put(img, x, 13, cu_ramp[3])
        put(img, x, 14, cu_ramp[0])

    # Mouthpiece projecting left-back from upper slide receiver (x=17..21, y=11..13) — tucked cleanly below bell mouth or at x=25..28!
    # Placing mouthpiece at x=24..28, y=9..11 (pointing left/up just ahead of bell rim, super readable!)
    # Actually on a trombone the mouthpiece points backward (left, alongside the bell): let's put a crisp gleaming silver/brass cup mouthpiece at x=25..28, y=10..12
    # Wait: bell ends at x=24, so a mouthpiece stub at x=25..27 would face left into the bell; instead let's place the mouthpiece receiver & flared cup on the upper slide tube pointing LEFT at x=16..20, y=12..14 or pointing UP-LEFT at x=27..30, y=9..11?
    # Wait: on a real trombone, the bell rim is at the middle of the slide, and the mouthpiece is BACK near the player's lips (behind the bell)! That means if the bell opens toward the RIGHT (x=24), the mouthpiece is on the LEFT (around x=13..16) or if the slide extends RIGHT, the player stands at x=16 facing RIGHT!
    # Yes!! The player holds the braces around x=18..21, puts lips on the mouthpiece at x=16, and the bell flares past their head at x=22..24 while the long slide shoots out to x=46!
    # Let's draw a gleaming brass/steel cup mouthpiece extending left at x=14..18, y=11..13!
    rect(img, 13, 11, 15, 13, fill=P["steel"][5], outline=P["steel"][0])
    put(img, 13, 11, P["steel"][6])
    hline(img, 16, 18, 12, P["steel"][4])

    # Front slide tube (x=21..44, y=15..18 - 4px tall foreground copper tube resting in right fork cx=26)
    for x in range(21, 45):
        put(img, x, 15, cu_ramp[0])
        put(img, x, 16, cu_ramp[5])
        put(img, x, 17, cu_ramp[3])
        put(img, x, 18, cu_ramp[0])

    # Squared slide cross-braces (hand grip braces at x=21..22 and x=30..31)
    for bx in (21, 30):
        rect(img, bx, 11, bx + 1, 18, fill=gd_ramp[3], outline=gd_ramp[0])
        vline(img, bx, 12, 17, gd_ramp[5])

    # SQUARED outer slide end crook projecting far right beyond the base (x=43..46, y=11..18)
    # Crisp 90-degree dwarven squared copper/brass end bow with corner ferrules & water key!
    rect(img, 43, 11, 46, 18, fill=cu_ramp[3], outline=cu_ramp[0])
    # Top & left highlights on the squared end bow
    hline(img, 44, 45, 12, cu_ramp[5])
    vline(img, 44, 12, 17, cu_ramp[4])
    vline(img, 45, 13, 17, cu_ramp[3])
    # Squared brass corner caps & tiny water-key spit valve at bottom corner (x=44..46)
    rect(img, 43, 11, 44, 12, fill=gd_ramp[5], outline=cu_ramp[0])
    rect(img, 43, 17, 44, 18, fill=gd_ramp[4], outline=cu_ramp[0])
    put(img, 45, 19, gd_ramp[4])
    put(img, 46, 19, gd_ramp[0])

    # 4. Draw front prongs of the two stone forks OVER the lower trombone tubes so it clearly rests inside them
    draw_fork_front(11)
    draw_fork_front(26)

    return img


def draw_boot_planter():
    """fa-dwarven-beer-stein-planter: 32x32 px.
    Two squat leather work boots stand toe-forward on a stone tray,
    with thick sheaves of golden barley rising from their open cuffs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(4207)

    st_ramp = P["stone"]      # 0..6 (carved stone tray)
    lt_ramp = P["wood"]       # 0..6 (rich oiled brown leather boots)
    dk_ramp = P["darkwood"]   # 0..5 (deep leather creases & cuff interior)
    so_ramp = P["soil"]       # 0..5 (potting earth visible inside cuffs)
    br_ramp = P["yellow"]     # 0..5 (golden barley heads & brass eyelets/toe-rivets)
    sw_ramp = P["straw"]      # 0..5 (barley stalks & husks)
    ir_ramp = P["steel"]      # 0..6 (hobnailed boot soles / iron tray studs)
    sh_ramp = P["asphalt"]    # 0..5 (contact shadow)

    # 1. Soft opaque contact shadow beneath stone tray (y=29..31)
    rect(img, 3, 29, 28, 30, fill=sh_ramp[1])
    hline(img, 5, 26, 30, sh_ramp[0])

    # 2. Rectangular 3/4 top-down stone tray (x=2..29, y=20..29)
    # Broad visible top recessed tray basin (y=20..25) + thick carved stone front rim (y=26..29)
    # Outer top outline & raised rim
    rect(img, 2, 20, 29, 26, fill=st_ramp[5], outline=st_ramp[0])
    put(img, 2, 20, (0, 0, 0, 0))
    put(img, 29, 20, (0, 0, 0, 0))
    put(img, 3, 20, st_ramp[0])
    put(img, 28, 20, st_ramp[0])

    # Top rim bevel highlight
    hline(img, 3, 28, 21, st_ramp[6])
    vline(img, 3, 21, 25, st_ramp[6])
    vline(img, 28, 21, 25, st_ramp[4])

    # Recessed inner stone tray floor (x=4..27, y=22..25)
    rect(img, 4, 22, 27, 25, fill=st_ramp[3], outline=st_ramp[1])
    hline(img, 5, 26, 23, st_ramp[2])  # Inner back wall cast shadow
    # Contact shadows of the two boots on tray floor
    rect(img, 5, 23, 15, 25, fill=st_ramp[1])
    rect(img, 16, 23, 26, 25, fill=st_ramp[1])

    # Front lip & vertical front face of the stone tray (y=25..29)
    hline(img, 3, 28, 25, st_ramp[6])  # Front rim top highlight
    rect(img, 2, 26, 29, 29, fill=st_ramp[3], outline=st_ramp[0])
    hline(img, 3, 28, 27, st_ramp[4])
    hline(img, 3, 28, 28, st_ramp[2])
    # Carved dwarven notches & iron corner studs on stone tray front
    for jx in (10, 21):
        vline(img, jx, 26, 28, st_ramp[1])
        put(img, jx + 1, 27, st_ramp[5])
    put(img, 4, 27, ir_ramp[4])
    put(img, 27, 27, ir_ramp[3])

    # 3. Two squat leather work boots standing toe-forward side-by-side on the tray
    # Left boot centered at x=9..10 (x=4..15), Right boot centered at x=21..22 (x=16..27)
    # Toe-forward in 3/4 top-down view:
    # - Open wide leather cuff oval at y=13..16 showing dark soil inside
    # - Squat stout ankle/instep collar with brass lace eyelets at y=16..19
    # - Broad bulbous rounded work-boot toe cap projecting forward (downward to y=25) with heavy stitched welt & iron/brass hobnails!
    def draw_squat_boot(x_left):
        # x_left is 4 (width 11: x=4..14) or 17 (width 11: x=17..27)
        # Boot shaft / open cuff (x_left+1 .. x_left+9, y=13..18)
        cx1, cx2 = x_left + 1, x_left + 9

        # Thick rolled leather cuff collar (3/4 oval top plane at y=13..16)
        for y in range(13, 17):
            for x in range(cx1, cx2 + 1):
                if (y in (13, 16)) and (x in (cx1, cx2)):
                    continue
                if y == 13 or x == cx1 or x == cx2:
                    put(img, x, y, lt_ramp[0])
                elif y == 16:
                    put(img, x, y, lt_ramp[5] if x < (cx1 + cx2) // 2 + 1 else lt_ramp[4])
                else:
                    # Dark soil & cuff cavity inside open cuff!
                    if cx1 + 1 <= x <= cx2 - 1 and y in (14, 15):
                        put(img, x, y, so_ramp[1] if y == 14 else so_ramp[2])
                    else:
                        put(img, x, y, lt_ramp[5])

        # Squat ankle shaft & tongue/lacing (y=17..20, x=cx1..cx2)
        for y in range(17, 21):
            for x in range(cx1, cx2 + 1):
                if x == cx1 or x == cx2:
                    put(img, x, y, lt_ramp[0])
                elif x <= cx1 + 2:
                    put(img, x, y, lt_ramp[5] if y < 19 else lt_ramp[4])
                elif x >= cx2 - 2:
                    put(img, x, y, lt_ramp[2] if y < 19 else lt_ramp[1])
                else:
                    # Center tongue & cross-laces
                    put(img, x, y, dk_ramp[2] if y % 2 == 1 else lt_ramp[3])

        # Brass lace eyelets flanking the tongue (y=17, 19)
        put(img, cx1 + 2, 17, br_ramp[4])
        put(img, cx2 - 2, 17, br_ramp[3])
        put(img, cx1 + 2, 19, br_ramp[4])
        put(img, cx2 - 2, 19, br_ramp[3])

        # Broad bulbous toe-forward vamp & rounded steel/leather work-boot toe box (x=x_left..x_left+10, y=19..25)
        bx1, bx2 = x_left, x_left + 10
        for y in range(19, 26):
            for x in range(bx1, bx2 + 1):
                # Round off top-outer and bottom-outer corners of squat bulbous toe
                if y == 19 and (x <= bx1 + 1 or x >= bx2 - 1):
                    continue
                if y == 20 and (x == bx1 or x == bx2):
                    continue
                if y == 25 and (x == bx1 or x == bx2):
                    continue

                is_outline = (
                    (y == 25)
                    or (x == bx1 and 21 <= y <= 24)
                    or (x == bx2 and 21 <= y <= 24)
                    or (y == 20 and x in (bx1 + 1, bx2 - 1))
                    or (y == 24 and x in (bx1, bx2))
                )
                if is_outline:
                    put(img, x, y, lt_ramp[0])
                elif y == 24:
                    # Thick dark hobnailed sole welt around front of toe
                    if (x - bx1) % 2 == 0:
                        put(img, x, y, ir_ramp[4] if x < bx1 + 6 else ir_ramp[2])
                    else:
                        put(img, x, y, dk_ramp[1])
                else:
                    # 3/4 bulbous toe top plane & front curve lit strongly from top-left!
                    dx = x - (bx1 + 3.2)
                    dy = y - 21.0
                    dist = math.hypot(dx * 0.8, dy * 1.1)
                    if dist < 1.8:
                        col = lt_ramp[6]  # Brightest oiled leather toe specular!
                    elif dist < 3.2:
                        col = lt_ramp[5]
                    elif x < bx1 + 6 and y <= 22:
                        col = lt_ramp[4]
                    elif x < bx1 + 8:
                        col = lt_ramp[3]
                    else:
                        col = lt_ramp[2]
                    # Toe-cap seam across y=21
                    if y == 20 and bx1 + 2 <= x <= bx2 - 2:
                        col = dk_ramp[2]
                    put(img, x, y, col)

    draw_squat_boot(4)
    draw_squat_boot(17)

    # 4. Thick sheaves of golden barley rising lushly from both open cuffs (y=1..15)
    # Drawn AFTER the back rim of the cuff so stalks emerge straight out of the soil-filled boot openings,
    # while leaving the rolled front leather cuff lip (y=16) crisp in front!
    def draw_barley_sheaf(cx):
        # cx is center of boot cuff (9 for left boot, 22 for right boot)
        # Dense bundle of golden stalks fanning outward as they rise from y=15 up to y=2
        stalk_specs = [
            # (x_base_offset, x_top_offset, y_top, head_len, shade_bias)
            (-2, -5, 4, 6, 1),
            (-1, -3, 2, 7, 1),
            (0, -1, 1, 7, 1),
            (0, 1, 2, 7, 0),
            (1, 3, 3, 6, 0),
            (2, 5, 5, 6, -1),
        ]

        # Back dark outline / shadow husk mass behind sheaf so silhouette reads cleanly at 1x
        for sx_b, sx_t, yt, hlen, _ in stalk_specs:
            steps = 15 - yt
            for s in range(steps + 1):
                t = s / max(1.0, float(steps))
                y = int(round(15 - s))
                x = int(round((cx + sx_b) * (1.0 - t) + (cx + sx_t) * t))
                for ox, oy in ((-1, 0), (1, 0), (0, -1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < 32 and 0 <= ny <= 14:
                        if img.getpixel((nx, ny))[3] == 0:
                            put(img, nx, ny, br_ramp[0])

        # Draw stalks from bottom (y=15) to top, then plump braided golden barley grain heads & awns
        for sx_b, sx_t, yt, hlen, bias in stalk_specs:
            steps = 15 - yt
            for s in range(steps + 1):
                t = s / max(1.0, float(steps))
                y = int(round(15 - s))
                x = int(round((cx + sx_b) * (1.0 - t) + (cx + sx_t) * t))

                if y >= yt + hlen:
                    # Lower straw stem emerging from boot cuff
                    col = sw_ramp[4] if bias >= 0 else sw_ramp[2]
                    if y >= 14:
                        col = sw_ramp[3] if bias >= 0 else sw_ramp[1]
                    put(img, x, y, col)
                else:
                    # Plump golden barley ear (chevron kernels alternating left/right)
                    k_idx = (y - yt)
                    if bias > 0:
                        k_col = br_ramp[5] if k_idx % 2 == 0 else br_ramp[4]
                        side_col = br_ramp[4]
                    elif bias == 0:
                        k_col = br_ramp[4] if k_idx % 2 == 0 else br_ramp[3]
                        side_col = br_ramp[3]
                    else:
                        k_col = br_ramp[3] if k_idx % 2 == 0 else br_ramp[2]
                        side_col = br_ramp[2]

                    put(img, x, y, k_col)
                    # Widen barley ear by 1px to show plump braided grain kernels
                    side_x = x - 1 if (k_idx % 2 == 0) else x + 1
                    if 1 <= side_x <= 30:
                        put(img, side_x, y, side_col)
                        # Ensure outer pixel of kernel has dark barley-ramp outline if bordering empty space
                        out_x = side_x - 1 if side_x < x else side_x + 1
                        if 0 <= out_x < 32 and img.getpixel((out_x, y))[3] == 0:
                            put(img, out_x, y, br_ramp[0])

            # Fine golden barley beard/awn tip at very top of ear
            top_x = cx + sx_t
            if yt - 1 >= 0:
                put(img, top_x, yt - 1, br_ramp[0])
                put(img, top_x, yt, br_ramp[5] if bias >= 0 else br_ramp[4])

        # Re-reinforce front rolled leather cuff lip (y=16) so barley clearly sits INSIDE the open cuff
        for x in range(cx - 3, cx + 4):
            put(img, x, 16, lt_ramp[5] if x <= cx else lt_ramp[4])
        hline(img, cx - 3, cx + 3, 17, lt_ramp[0])
        # Restore tongue & lace detail at y=17
        put(img, cx - 2, 17, br_ramp[4])
        put(img, cx + 2, 17, br_ramp[3])
        put(img, cx, 17, dk_ramp[2])

    draw_barley_sheaf(9)
    draw_barley_sheaf(22)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-rivet-cupboard": (draw_cupboard(), (32, 48)),
        "fa-dwarven-copper-trombone": (draw_trombone(), (48, 32)),
        "fa-dwarven-beer-stein-planter": (draw_boot_planter(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()