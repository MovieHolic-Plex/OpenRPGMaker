import math
import os
import sys
from PIL import Image

PALETTE = {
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(img, x, y, color)


def verify_sprite(img, sprite_id, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: wrong size {img.size}, expected {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: wrong mode {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: semi-transparent pixel alpha={a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} not in palette at ({x},{y})")


def draw_melon_sling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asph = RAMP["asphalt"]
    red = RAMP["red"]
    aka = RAMP["aka"]
    wood = RAMP["wood"]
    straw = RAMP["straw"]
    yel = RAMP["yellow"]
    org = RAMP["orange"]
    fol = RAMP["foliage"]

    # Soft opaque contact shadow on ground
    fill_ellipse(img, 15.5, 28.5, 13.5, 2.3, asph[2])
    fill_ellipse(img, 15.5, 28.2, 11.2, 1.7, asph[1])
    fill_ellipse(img, 15.5, 28.0, 8.0, 1.1, asph[0])

    # Red wooden feet (3/4 perspective blocks: top plane y=24..25, front face y=26..29)
    for fx0, fx1 in ((1, 10), (21, 30)):
        rect(img, fx0, 24, fx1, 29, red[0])  # outer dark outline
        rect(img, fx0 + 1, 24, fx1 - 1, 25, red[4])  # lit top plane
        px(img, fx0 + 1, 24, red[5])
        px(img, fx0 + 2, 24, red[5])
        px(img, fx1 - 1, 25, red[3])
        rect(img, fx0 + 1, 26, fx1 - 1, 28, red[2])  # front elevation face
        for x in range(fx0 + 1, fx1 - 2):
            px(img, x, 26, red[3])  # top-front bevel edge
        px(img, fx1 - 1, 27, red[1])
        px(img, fx1 - 1, 28, red[1])
        # mortise join shadow under post
        mid = (fx0 + fx1) // 2
        px(img, mid - 1, 25, aka[1])
        px(img, mid, 25, aka[1])
        px(img, mid + 1, 25, aka[1])

    # Low wooden stretcher rail connecting the two red feet
    rect(img, 10, 25, 21, 27, red[0])
    for x in range(11, 21):
        px(img, x, 25, red[3])
        px(img, x, 26, red[1])

    # Back rope of sling (drawn behind posts & melon)
    for x in range(7, 25):
        sag = int(round(2.5 * (1.0 - ((x - 15.5) / 9.0) ** 2)))
        ry = 14 + sag
        px(img, x, ry - 1, straw[0])
        px(img, x, ry, straw[2])
        px(img, x, ry + 1, straw[0])

    # Short forked wooden posts (left center x=5..6, right center x=25..26)
    def draw_forked_post(cx, is_left):
        # Vertical trunk y=14..24
        rect(img, cx - 2, 14, cx + 2, 24, wood[0])
        for y in range(14, 24):
            px(img, cx - 1, y, wood[5] if is_left else wood[4])
            px(img, cx, y, wood[4] if is_left else wood[3])
            px(img, cx + 1, y, wood[2] if is_left else wood[1])
        # Wood grain accents
        px(img, cx - 1, 18, wood[6])
        px(img, cx, 21, wood[2])
        # Y-fork prongs y=9..14: inner/back prong & outer/front prong
        # Left prong
        rect(img, cx - 3, 10, cx - 1, 14, wood[0])
        px(img, cx - 2, 11, wood[5])
        px(img, cx - 2, 12, wood[4])
        px(img, cx - 2, 13, wood[4])
        px(img, cx - 2, 10, wood[6])  # top plane of prong
        px(img, cx - 1, 10, wood[5])
        # Right prong
        rect(img, cx + 1, 10, cx + 3, 14, wood[0])
        px(img, cx + 2, 11, wood[4])
        px(img, cx + 2, 12, wood[3])
        px(img, cx + 2, 13, wood[2])
        px(img, cx + 1, 10, wood[5])  # top plane of prong
        px(img, cx + 2, 10, wood[4])
        # Fork notch shadow
        px(img, cx, 12, wood[0])
        px(img, cx, 13, wood[1])

    draw_forked_post(5, True)
    draw_forked_post(26, False)

    # Golden ribbed melon sitting snugly in the deep sling
    mcx, mcy = 15.5, 16.0
    mrx, mry = 8.4, 7.6
    melon_mask = set()
    for y in range(7, 25):
        for x in range(6, 26):
            dx = (x - mcx) / mrx
            dy = (y - mcy) / mry
            # Slight meridian lobing for ribbed silhouette
            angle = math.atan2(dy, dx)
            lobe = 1.0 + 0.035 * math.cos(6 * angle)
            if dx * dx + dy * dy <= lobe * lobe:
                melon_mask.add((x, y))

    for (x, y) in melon_mask:
        is_edge = any(
            (x + ox, y + oy) not in melon_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, yel[0])
            continue

        # 3/4 top-down lighting from top-left + meridian ribs curving in perspective
        nx = (x - mcx) / mrx
        ny = (y - mcy) / mry
        # Top plane crown centered around (mcx - 1.2, mcy - 3.0)
        light = -0.55 * nx - 0.72 * ny + 0.25

        # Curved vertical meridian rib grooves
        # Perspective bulge: ribs converge toward stem crown at (15.5, 10.5) and bottom pole
        pole_scale = max(0.35, math.sqrt(max(0.05, 1.0 - (ny * 0.88) ** 2)))
        lon = nx / pole_scale
        # Rib valleys at lon = -0.78, -0.28, +0.26, +0.78
        rib_dist = min(abs(lon - rpos) for rpos in (-0.82, -0.28, 0.28, 0.82))
        is_groove = rib_dist < 0.11

        if is_groove:
            if light > 0.35:
                col = org[3]
            elif light > -0.05:
                col = yel[2]
            else:
                col = yel[1]
        else:
            if light > 0.58:
                col = yel[5]
            elif light > 0.28:
                col = yel[4]
            elif light > -0.08:
                col = yel[3]
            elif light > -0.38:
                col = org[3]
            else:
                col = yel[1]
        px(img, x, y, col)

    # Extra crisp specular highlight on top-left melon lobe & blossom dimple shadow
    px(img, 12, 11, yel[5])
    px(img, 13, 11, yel[5])
    px(img, 12, 12, yel[5])
    # Stem calyx basin on top plane (clearly shows 3/4 top plane at ~30% down from top)
    rect(img, 14, 10, 17, 11, fol[1])
    px(img, 15, 10, fol[3])
    px(img, 16, 10, fol[2])
    px(img, 15, 11, fol[0])
    px(img, 16, 11, fol[1])

    # Curved stem rising above the melon and red wooden feet (reaches y=3..10)
    stem_pts = [
        (15, 10), (15, 9), (15, 8), (16, 7), (16, 6),
        (17, 5), (18, 4), (19, 4), (20, 5), (20, 6)
    ]
    # Stem dark outline first
    for sx, sy in stem_pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            px(img, sx + ox, sy + oy, fol[0])
    # Stem volume shading
    for i, (sx, sy) in enumerate(stem_pts):
        if i in (5, 6, 7):
            px(img, sx, sy, fol[5])
        elif i < 5:
            px(img, sx, sy, fol[4])
        else:
            px(img, sx, sy, fol[3])
    # Cut stem tip highlight
    px(img, 20, 6, fol[5])

    # Deep front rope sling cradling the lower half of the melon from fork to fork
    # Rope loops wrapped around fork notches at (5, 12) and (26, 12)
    for lx in (4, 5, 6):
        px(img, lx, 12, straw[0])
        px(img, lx, 13, straw[4] if lx < 6 else straw[3])
        px(img, lx, 14, straw[2])
        px(img, lx, 15, straw[0])
    for rx_p in (25, 26, 27):
        px(img, rx_p, 12, straw[0])
        px(img, rx_p, 13, straw[3] if rx_p < 27 else straw[2])
        px(img, rx_p, 14, straw[1])
        px(img, rx_p, 15, straw[0])

    # Upper & lower cradled rope strands + woven cross-ties forming a deep sling pouch
    upper_y = {}
    lower_y = {}
    for x in range(6, 26):
        t = (x - 15.5) / 10.0
        uy = int(round(13.2 + 7.2 * (1.0 - t * t)))  # dips to y=20
        ly = int(round(13.8 + 10.4 * (1.0 - t * t)))  # dips deep to y=24
        upper_y[x] = uy
        lower_y[x] = ly

    # Draw net mesh / vertical cross-cords inside the deep sling
    for x in range(8, 24, 3):
        for y in range(upper_y[x], lower_y[x] + 1):
            px(img, x - 1, y, straw[0])
            px(img, x, y, straw[3] if x < 16 else straw[2])
            px(img, x + 1, y, straw[0])

    # Draw upper & lower thick twisted ropes with diagonal plait texture
    for rope_map, is_lower in ((upper_y, False), (lower_y, True)):
        for x, ry in rope_map.items():
            px(img, x, ry - 1, straw[0])
            twist_bright = (x % 2 == 0)
            if x < 14:
                c_main = straw[5] if (twist_bright and not is_lower) else straw[4]
            elif x < 20:
                c_main = straw[4] if twist_bright else straw[3]
            else:
                c_main = straw[3] if twist_bright else straw[2]
            px(img, x, ry, c_main)
            px(img, x, ry + 1, straw[2] if x < 16 else straw[1])
            px(img, x, ry + 2, straw[0])

    return img


def draw_star_biscuit(img, cx, cy, radius, angle_offset, yel, org):
    # 5-pointed plump golden biscuit with dark golden-brown crust outline and baked thickness
    pts = set()
    crust = set()
    r_i = int(math.ceil(radius + 2))
    for y in range(int(cy - r_i), int(cy + r_i) + 1):
        for x in range(int(cx - r_i), int(cx + r_i) + 1):
            dx = x - cx
            dy = (y - cy) * 1.12  # slight 3/4 foreshortening
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx) - angle_offset
            # Smooth 5-pointed star radius envelope
            star_r = radius * (0.68 + 0.32 * math.cos(5.0 * ang))
            if dist <= star_r:
                pts.add((x, y))
            elif dist <= star_r + 0.95:
                crust.add((x, y))

    # Add 1px baked lower thickness rim
    lower_rim = set()
    for (x, y) in pts | crust:
        if (x, y + 1) not in pts and (x, y + 1) not in crust:
            lower_rim.add((x, y + 1))

    for (x, y) in lower_rim:
        px(img, x, y, yel[0])

    all_body = pts | crust
    for (x, y) in all_body:
        is_edge = any(
            (x + ox, y + oy) not in all_body
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, yel[0])
            continue

        nx = (x - cx) / max(1.0, radius)
        ny = (y - cy) / max(1.0, radius)
        light = -0.55 * nx - 0.65 * ny
        if (x, y) in crust:
            px(img, x, y, org[3] if light < 0 else yel[3])
        else:
            if light > 0.30:
                px(img, x, y, yel[5])
            elif light > -0.05:
                px(img, x, y, yel[4])
            elif light > -0.35:
                px(img, x, y, yel[3])
            else:
                px(img, x, y, org[3])

    # Tiny docked fork holes / sugar crystal sparkle in center of star biscuit
    px(img, int(round(cx)), int(round(cy)), org[2])
    px(img, int(round(cx - 1)), int(round(cy - 1)), yel[5])


def draw_biscuit_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asph = RAMP["asphalt"]
    blue = RAMP["blue"]
    navy = RAMP["navy"]
    steel = RAMP["steel"]
    cw = RAMP["coolwhite"]
    yel = RAMP["yellow"]
    org = RAMP["orange"]

    # Contact shadow under drum and leaning lid
    fill_ellipse(img, 14.0, 28.5, 11.5, 2.5, asph[2])
    fill_ellipse(img, 24.5, 28.5, 5.8, 2.0, asph[2])
    fill_ellipse(img, 15.5, 28.3, 11.0, 1.8, asph[1])
    fill_ellipse(img, 15.0, 28.0, 8.5, 1.2, asph[0])

    # Squat blue tin cylinder body
    # Top opening ellipse centered at (13.0, 12.0), rx=10.0, ry=4.5 -> y=7..17
    # Bottom base ellipse centered at (13.0, 25.0), rx=10.0, ry=4.2 -> y=25..29
    tcx, tcy = 13.0, 12.5
    trx, try_ = 10.0, 4.5
    bcy = 24.8

    # 1. Draw cylindrical front wall + rounded bottom
    drum_pixels = set()
    for y in range(12, 30):
        for x in range(2, 25):
            dx = (x - tcx) / trx
            if abs(dx) <= 1.0:
                bot_y = bcy + try_ * math.sqrt(max(0.0, 1.0 - dx * dx))
                if y <= bot_y + 0.35:
                    drum_pixels.add((x, y))

    for (x, y) in drum_pixels:
        is_edge = (
            (x - 1, y) not in drum_pixels
            or (x + 1, y) not in drum_pixels
            or (x, y + 1) not in drum_pixels
        )
        if is_edge:
            px(img, x, y, blue[0])
            continue

        nx = (x - tcx) / trx  # -1.0 (left) to +1.0 (right)
        # Cylindrical specular highlight on front-left, deep blue shade on right
        if -0.68 <= nx <= -0.35:
            col = blue[4]
        elif -0.85 <= nx < -0.68 or -0.35 < nx <= 0.05:
            col = blue[3]
        elif 0.05 < nx <= 0.50:
            col = blue[2]
        else:
            col = blue[1]

        # Decorative embossed horizontal bead/rib midway down the squat drum & gold/cream tin label stripe
        dx_norm = (x - tcx) / trx
        mid_curve_y = int(round(19.2 + 3.8 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        bot_rim_y = int(round(bcy + try_ * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm)))) - 1

        if y == mid_curve_y - 1:
            col = blue[5] if nx < 0.0 else (blue[4] if nx < 0.45 else blue[2])
        elif y == mid_curve_y:
            col = blue[1] if nx < 0.3 else blue[0]
        elif y == bot_rim_y:
            # Rolled steel bottom chime rim
            col = steel[4] if nx < -0.1 else (steel[3] if nx < 0.4 else steel[1])

        px(img, x, y, col)

    # 2. Draw open tin interior cavity (top plane ellipse before biscuits)
    rim_outer = set()
    rim_inner = set()
    for y in range(6, 19):
        for x in range(2, 25):
            d_out = ((x - tcx) / trx) ** 2 + ((y - tcy) / try_) ** 2
            d_in = ((x - tcx) / (trx - 1.5)) ** 2 + ((y - tcy) / (try_ - 1.2)) ** 2
            if d_out <= 1.05:
                rim_outer.add((x, y))
            if d_in <= 1.0:
                rim_inner.add((x, y))

    # Back rim & dark tin interior wall (shaded opposite to outer cylinder: dark on left, lit on inner right)
    for (x, y) in rim_outer:
        is_outer_edge = any(
            (x + ox, y + oy) not in rim_outer and (x + ox, y + oy) not in drum_pixels
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_edge and y <= tcy:
            px(img, x, y, blue[0])
        elif (x, y) not in rim_inner:
            # Back half of metal rim
            px(img, x, y, cw[4] if x < tcx else cw[3])
        else:
            # Deep interior cavity of tin + lower biscuit bed shadow
            if y > tcy + 0.5:
                px(img, x, y, yel[1])
            else:
                px(img, x, y, steel[1] if x < tcx - 1 else (steel[2] if x < tcx + 4 else steel[3]))

    # Lower layer hint of packed biscuits deep inside tin
    fill_ellipse(img, 12.5, 13.5, 6.8, 2.0, org[1])
    fill_ellipse(img, 10.5, 13.8, 3.0, 1.3, yel[2])
    fill_ellipse(img, 15.5, 13.8, 3.0, 1.3, org[2])

    # 3. Three large golden star biscuits rising clearly above the bright front rim!
    # Back-left star biscuit (rises high to y=4)
    draw_star_biscuit(img, 9.2, 8.8, 4.9, -0.35, yel, org)
    # Back-right star biscuit (rises high to y=4)
    draw_star_biscuit(img, 16.8, 9.0, 4.8, 0.25, yel, org)
    # Front-center hero star biscuit nestled forward, rising prominently above front rim
    draw_star_biscuit(img, 13.0, 10.6, 5.1, -math.pi / 2.0, yel, org)

    # 4. Redraw the bright rolled front rim overlapping the bases of the biscuits!
    # Front arc of rim: y >= tcy + 0.6 and outside rim_inner
    for y in range(int(tcy), 19):
        for x in range(2, 25):
            if (x, y) in rim_outer and (x, y) not in rim_inner and y >= tcy + 0.8:
                dx_n = (x - tcx) / trx
                # Top edge of bright front rim
                is_inner_lip = (x, y - 1) in rim_inner
                is_bottom_lip = (x, y + 1) not in rim_outer
                if is_bottom_lip:
                    px(img, x, y, blue[1] if dx_n > 0.2 else blue[2])
                elif is_inner_lip or dx_n < 0.25:
                    # Bright metallic rolled front rim highlight!
                    px(img, x, y, cw[5] if dx_n < -0.15 else cw[4])
                else:
                    px(img, x, y, cw[3] if dx_n < 0.65 else steel[4])

    # Ensure outer left/right vertical contour of front rim stays cleanly outlined
    px(img, 3, 12, blue[0])
    px(img, 3, 13, blue[0])
    px(img, 23, 12, blue[0])
    px(img, 23, 13, blue[0])

    # Cast shadow from leaning round lid onto right side of blue drum
    for y in range(15, 28):
        for x in range(18, 24):
            if (x, y) in drum_pixels and x >= 19:
                cur = img.getpixel((x, y))
                if cur != blue[0]:
                    px(img, x, y, navy[1])

    # 5. Round blue lid leaning against the right side of the tin (x=19..30, y=12..29)
    # Drawn as a tilted 3D circular disc in 3/4 view (thickness rim on left, round blue face visible)
    lcx, lcy = 25.0, 21.0
    # Tilted ellipse axes: semi-major a=7.8 tilted slightly, semi-minor b=4.6
    tilt = -0.24
    cos_t, sin_t = math.cos(tilt), math.sin(tilt)

    def lid_dist(px_x, px_y, off_x=0.0, off_y=0.0):
        dx = px_x - (lcx + off_x)
        dy = px_y - (lcy + off_y)
        rx_l = dx * cos_t + dy * sin_t
        ry_l = -dx * sin_t + dy * cos_t
        return (rx_l / 4.6) ** 2 + (ry_l / 7.6) ** 2

    lid_back = set()
    lid_front = set()
    for y in range(12, 30):
        for x in range(18, 31):
            if lid_dist(x, y, -1.3, -0.3) <= 1.0:
                lid_back.add((x, y))
            if lid_dist(x, y, 0.0, 0.0) <= 1.0:
                lid_front.add((x, y))

    lid_all = lid_back | lid_front
    for (x, y) in lid_all:
        is_edge = any(
            (x + ox, y + oy) not in lid_all
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, blue[0])
            continue

        if (x, y) not in lid_front:
            # Rolled flange thickness edge facing top-left light (bright silver/blue rim)
            px(img, x, y, cw[4] if y < 21 else steel[4])
        else:
            # Outer round face of the blue tin lid with concentric stamped ring
            d_face = lid_dist(x, y, 0.0, 0.0)
            light_l = -(x - lcx) * 0.12 - (y - lcy) * 0.09
            if 0.52 <= d_face <= 0.74:
                # Stamped circular groove/ridge on round lid
                px(img, x, y, blue[5] if light_l > 0 else blue[1])
            else:
                if light_l > 0.35:
                    px(img, x, y, blue[4])
                elif light_l > -0.15:
                    px(img, x, y, blue[3])
                else:
                    px(img, x, y, blue[2])

    return img


def draw_scalloped_fabric_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    asph = RAMP["asphalt"]
    wood = RAMP["wood"]
    red = RAMP["red"]
    cream = RAMP["cream"]
    navy = RAMP["navy"]

    # Ground contact shadow along y=15
    for x in range(2, 30):
        px(img, x, 15, asph[1] if 5 <= x <= 26 else asph[2])

    # Low wooden display board at base (y=12..14, x=1..30)
    # 3/4 view: narrow visible board lip + front thickness with short block feet
    rect(img, 1, 12, 30, 14, wood[0])
    for x in range(2, 30):
        px(img, x, 12, wood[5] if x < 24 else wood[4])  # top lip of low board
        px(img, x, 13, wood[3] if x < 22 else wood[2])  # front face of board
    # Subtle wood grain & end feet notches on board
    for gx in (6, 13, 19, 25):
        px(img, gx, 13, wood[4])
    # Clear center span under board between low block feet (x=8..23 at y=14 becomes shadow)
    for x in range(8, 24):
        px(img, x, 14, asph[0])
    # Left & right low feet highlights
    for x in range(3, 7):
        px(img, x, 14, wood[2])
    for x in range(25, 29):
        px(img, x, 14, wood[1])

    # Four thick folded felt lengths stacked in 3/4 top-down perspective,
    # with staggered scalloped edges making broad red, cream, and indigo (navy) bands across the front.
    # Order from bottom (layer 0) to top (layer 3):
    # Layer 0 (bottom): Indigo/Navy felt
    # Layer 1 (2nd):    Cream felt
    # Layer 2 (3rd):    Red felt
    # Layer 3 (top):    Indigo/Navy or Red? Using Red (top), Cream (3rd), Indigo (2nd), Red (bottom)
    # -> Let's check: Four thick folded felt lengths making broad red, cream and indigo bands:
    # Bottom=Indigo, 2nd=Red, 3rd=Cream, Top=Red gives wide unmistakable bands of Red, Cream, and Indigo,
    # OR Bottom=Red, 2nd=Indigo, 3rd=Cream, Top=Red! Let's inspect vertical visibility:
    # With 16px height:
    # Top plane of top felt (y=1..5 -> 5px tall = 36% of 14px object height! Strict 25-45% 3/4 rule!)
    # Front scalloped bands staggered vertically from y=5 down to y=12:
    # - Top layer (Layer 3 - Red): top plane y=1..5, scalloped front apron hangs to y=6..7
    # - Layer 2 (Cream): peeks out below Red, scalloped front apron hangs to y=8..9
    # - Layer 1 (Indigo / Navy): peeks out below Cream, scalloped front apron hangs to y=10..11
    # - Layer 0 (Bottom - Red/Cream -> Cream or Red): sits on board y=11..12!
    # Wait: if Top=Red (y=1..7), Layer 2=Cream (y=7..9), Layer 1=Indigo (y=9..11), Layer 0=Cream/Red (y=11..12),
    # all 4 thick folded lengths are distinctly countable on the sides AND across the staggered scalloped front!

    # Scallop wave helper: broad rounded 6px-period scallops, staggered by 3px per layer
    def scallop_drop(x, phase):
        pos = (x + phase) % 6
        # Rounded lobe profile: 0, 1, 2, 2, 1, 0
        if pos in (2, 3):
            return 2
        if pos in (1, 4):
            return 1
        return 0

    # Define the 4 thick folded felt layers from bottom to top:
    # Each tuple: (ramp, x0, x1, back_y, front_lip_y, phase)
    layers = [
        (cream, 2, 29, 7, 10, 0),   # Layer 0 (bottom): Cream felt resting on wooden board (hangs to y=12)
        (navy,  3, 28, 5, 8,  3),   # Layer 1 (2nd):    Broad Indigo felt band (hangs to y=10)
        (cream, 3, 28, 3, 6,  0),   # Layer 2 (3rd):    Broad Cream felt band (hangs to y=8)
        (red,   4, 27, 1, 4,  3),   # Layer 3 (top):    Broad Red felt top plane (y=1..5) + front band (hangs to y=6..7)
    ]

    for idx, (rmp, x0, x1, back_y, lip_y, phase) in enumerate(layers):
        # Paint solid top plane & folded side return for each felt length
        # Right side shows folded loop thickness in 3/4 light (darker on right)
        for x in range(x0, x1 + 1):
            drop = scallop_drop(x, phase)
            bot_y = min(12, lip_y + 1 + drop)

            for y in range(back_y, bot_y + 1):
                is_left = (x == x0)
                is_right = (x == x1)
                is_back = (y == back_y)
                is_bot = (y == bot_y)

                # Check if adjacent x has a shorter scallop so side of scallop lobe needs dark outline
                prev_bot = min(12, lip_y + 1 + scallop_drop(x - 1, phase)) if x > x0 else -1
                next_bot = min(12, lip_y + 1 + scallop_drop(x + 1, phase)) if x < x1 else -1
                is_lobe_side = (y > prev_bot) or (y > next_bot)

                if is_left or is_right or is_back or is_bot:
                    px(img, x, y, rmp[0])
                elif y < lip_y:
                    # Top plane of the folded felt (primarily visible on top layer, and side edges of lower layers)
                    if x < 10:
                        c = rmp[5]
                    elif x < 21:
                        c = rmp[4]
                    else:
                        c = rmp[3]
                    # Subtle woven felt fleck texture on top plane
                    if idx == 3 and (x + y * 3) % 7 == 0 and x < 22:
                        c = rmp[5] if c == rmp[4] else rmp[3]
                    px(img, x, y, c)
                elif y == lip_y:
                    # Rounded folded front crease catching top-left light!
                    px(img, x, y, rmp[5] if x < 19 else rmp[4])
                else:
                    # Thick hanging scalloped front band face
                    if is_lobe_side and x > x0 + 1 and x < x1 - 1:
                        # Subtle lateral contour shading on each rounded scallop lobe
                        if y > prev_bot:
                            c = rmp[4]  # left side of scallop lobe catches top-left light
                        else:
                            c = rmp[1]  # right side of scallop lobe falls into shadow
                    else:
                        c = rmp[3] if x < 18 else rmp[2]
                    px(img, x, y, c)

        # Add folded U-bend crease detail on the left & right ends so each length clearly reads as folded felt
        fold_y = min(11, lip_y)
        px(img, x0 + 1, fold_y, rmp[2])
        px(img, x1 - 1, fold_y, rmp[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-melon-sling", (32, 32), draw_melon_sling()),
        ("fa-market-biscuit-drum", (32, 32), draw_biscuit_drum()),
        ("fa-market-scalloped-fabric-stack", (32, 16), draw_scalloped_fabric_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()