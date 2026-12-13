import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    ix, iy = int(x), int(y)
    if 0 <= ix < img.width and 0 <= iy < img.height:
        img.putpixel((ix, iy), color)


def hspan(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(int(x0), int(x1) + 1):
        px(img, x, y, color)


def vspan(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(int(y0), int(y1) + 1):
        px(img, x, y, color)


def line_px(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def mask_border(mask):
    border = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def draw_wood_beam(img, x0, y0, x1, y1, ramp):
    # Draws a 3px-thick angled wooden handle with top highlight and dark ramp[0] outline
    pts = set()
    steps = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
    for i in range(steps + 1):
        t = i / float(steps)
        cx = round(x0 + (x1 - x0) * t)
        cy = round(y0 + (y1 - y0) * t)
        for oy in (-1, 0, 1):
            for ox in (0, 1):
                pts.add((cx + ox, cy + oy))
    bdr = mask_border(pts)
    for x, y in pts:
        if (x, y) in bdr:
            px(img, x, y, ramp[0])
        else:
            if (x, y - 1) in bdr:
                px(img, x, y, ramp[5])
            elif (x, y + 1) in bdr:
                px(img, x, y, ramp[2])
            else:
                px(img, x, y, ramp[4])


def build_scallop_scoop_cart():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    straw = PAL["straw"]

    # 1. Ground contact shadows (opaque dark ramp pixels)
    hspan(img, 2, 7, 24, ink[1])
    hspan(img, 3, 5, 24, ink[0])
    hspan(img, 3, 6, 25, ink[1])

    hspan(img, 3, 9, 28, ink[1])
    hspan(img, 4, 7, 28, ink[0])
    hspan(img, 4, 8, 29, ink[1])

    hspan(img, 16, 37, 28, ink[1])
    hspan(img, 19, 38, 29, ink[1])
    hspan(img, 22, 35, 29, ink[0])
    hspan(img, 23, 35, 30, ink[1])
    hspan(img, 25, 33, 30, ink[0])

    # 2. Far wooden handle (rests on ground at left, behind fan) & crossbar
    draw_wood_beam(img, 13, 17, 3, 23, wood)
    px(img, 3, 22, wood[4])
    px(img, 2, 23, wood[0])
    px(img, 3, 23, wood[3])
    px(img, 3, 24, wood[0])
    # Crossbar linking the two handles in 3/4 view
    draw_wood_beam(img, 6, 21, 8, 25, wood)

    # 3. Fan-shaped scalloped wooden back rising behind the open scoop
    def fan_field(px_x, px_y):
        dx = px_x - 17.0
        dy = px_y - 15.5
        if dy > 0.5:
            return False, 0.0, 0.0
        r = math.hypot(dx * 0.90, dy * 1.0)
        u = math.degrees(math.atan2(dy, dx))
        if u < -170.0 or u > -26.0:
            return False, r, 0.0
        t = (u - (-170.0)) / 24.0  # 6 scallop lobes across 144 degrees
        k = int(math.floor(t))
        if k < 0 or k >= 6:
            return False, r, t
        frac = t - k
        lobe_arch = 1.0 - 4.0 * (frac - 0.5) ** 2
        r_base = 10.6 + 1.4 * math.sin(math.pi * (t / 6.0))
        r_max = r_base + 2.1 * lobe_arch
        return (r <= r_max), r, t

    front_fan = {}
    for y in range(1, 18):
        for x in range(5, 28):
            inside, r, t = fan_field(x, y)
            if inside:
                front_fan[(x, y)] = (r, t)

    # Shift up-left for 3D wooden plank thickness in 3/4 view
    back_bevel = set()
    for fx, fy in front_fan:
        for ox, oy in ((-1, -1), (-2, -1), (-1, -2), (-1, 0), (0, -1)):
            back_bevel.add((fx + ox, fy + oy))

    fan_all = set(front_fan.keys()) | back_bevel
    fan_outline = mask_border(fan_all)
    front_outline = mask_border(set(front_fan.keys()))

    for x, y in fan_all:
        if (x, y) in fan_outline:
            px(img, x, y, wood[0])
        elif (x, y) not in front_fan:
            # Top-left 3D thickness edge of scalloped fan
            px(img, x, y, cedar[6] if (x + y) < 22 else cedar[5])
        else:
            r, t = front_fan[(x, y)]
            lobe_idx = min(5, max(0, int(math.floor(t))))
            nearest_rib = round(t)
            rib_dist = abs(t - nearest_rib)
            if (x, y) in front_outline and ((x - 1, y - 1) in back_bevel):
                # Crisp bevel ridge separating top thickness from front face
                px(img, x, y, cedar[5] if lobe_idx <= 3 else cedar[4])
            elif 1 <= nearest_rib <= 5 and r > 3.2 and rib_dist < 0.095:
                # Deep radiating scallop rib groove
                px(img, x, y, wood[1])
            elif 1 <= nearest_rib <= 5 and r > 3.5 and 0.095 <= (t - nearest_rib) < 0.19:
                # Rib catch-light on right side of groove
                px(img, x, y, cedar[5] if lobe_idx <= 3 else wood[6])
            elif 4.8 <= r <= 5.6:
                # Decorative carved inner shell arch
                px(img, x, y, wood[2] if r < 5.2 else cedar[4])
            else:
                # Directional top-left wood plank shading across the 6 fan lobes
                if lobe_idx <= 1:
                    col = cedar[4] if r > 8.5 else (wood[6] if r > 5.5 else wood[4])
                elif lobe_idx <= 3:
                    col = cedar[5] if r > 9.8 else (wood[6] if r > 6.5 else wood[4])
                else:
                    col = wood[5] if r > 9.0 else (wood[4] if r > 5.5 else wood[3])
                # Subtle wood grain texture
                if (x + y * 2) % 7 == 0 and col == wood[6]:
                    col = cedar[4]
                elif (x * 3 + y) % 9 == 0 and col == wood[4]:
                    col = wood[3]
                px(img, x, y, col)

    # 4. Blue open scoop body (3/4 top-down open interior + exterior front wall)
    # Interior mouth polygon (far rim -> open slanted lip -> near rim)
    mouth_poly = [(19, 9), (39, 10), (46, 15), (42, 21), (35, 16), (14, 15)]
    draw.polygon(mouth_poly, fill=blue[2])

    # Shade open interior: far inner wall (top-lit) vs rear fan shadow vs floor
    for y in range(9, 22):
        for x in range(14, 47):
            if img.getpixel((x, y)) == blue[2]:
                floor_y = 13.0 + (x - 19) * 0.06
                if x < 20 and y > 9 + (20 - x):
                    # Cast shadow inside rear of scoop behind tall wooden fan
                    px(img, x, y, blue[1])
                elif y < floor_y:
                    # Far interior side wall catching top-left light
                    px(img, x, y, blue[3] if y <= 12 else blue[2])
                else:
                    # Open scoop floor getting brighter near open front mouth
                    if x >= 38:
                        px(img, x, y, blue[3] if (x + y) % 2 == 0 else blue[2])
                    elif x >= 27:
                        px(img, x, y, blue[2])
                    else:
                        px(img, x, y, blue[1])

    # Interior far-wall vertical rib seams
    for rx in (27, 34):
        vspan(img, rx, 11, 14, blue[1])
        vspan(img, rx + 1, 11, 13, blue[4])

    # Small leftover drift of golden sand inside the open scoop corner
    sand_pts = [
        (19, 14, straw[3]), (20, 14, straw[4]), (21, 14, straw[5]), (22, 14, straw[4]), (23, 14, straw[3]),
        (18, 15, straw[2]), (19, 15, straw[4]), (20, 15, straw[5]), (21, 15, straw[4]), (22, 15, straw[3]),
        (23, 15, straw[4]), (24, 15, straw[3]), (25, 15, straw[2]), (27, 15, straw[3]),
        (20, 16, straw[2]), (21, 16, straw[3]), (22, 16, straw[2]), (31, 16, straw[4]), (38, 16, straw[4]),
    ]
    for sx, sy, scol in sand_pts:
        px(img, sx, sy, scol)

    # Far rim dark outer outline & bright top bevel
    line_px(img, 19, 9, 39, 10, blue[0])
    line_px(img, 39, 10, 46, 15, blue[0])
    line_px(img, 20, 10, 38, 11, blue[4])
    line_px(img, 39, 11, 45, 15, blue[4])
    line_px(img, 14, 15, 19, 9, wood[0])

    # Exterior front wall of blue scoop
    front_wall_poly = [(14, 15), (35, 16), (42, 21), (36, 24), (16, 23)]
    draw.polygon(front_wall_poly, fill=blue[3])

    for y in range(15, 25):
        for x in range(14, 43):
            if img.getpixel((x, y)) == blue[3]:
                if y <= 17 and x <= 35:
                    px(img, x, y, blue[1])
                elif y >= 22 or x >= 37:
                    px(img, x, y, blue[2])
                elif x <= 23 and y <= 19:
                    px(img, x, y, blue[4])
                else:
                    px(img, x, y, blue[3])

    # Exterior vertical panel seams & rivets on blue scoop
    for rx in (20, 34):
        vspan(img, rx, 17, 22, blue[1])
        px(img, rx + 1, 18, blue[5])
        px(img, rx + 1, 21, blue[4])

    # Crisp rolled near top rim of open scoop + steel-edged front scoop mouth
    line_px(img, 15, 14, 35, 15, blue[0])
    line_px(img, 14, 15, 32, 16, blue[5])
    line_px(img, 32, 16, 35, 16, blue[4])
    line_px(img, 35, 16, 42, 21, blue[5])
    line_px(img, 45, 15, 41, 20, steel[5])
    line_px(img, 46, 15, 42, 21, blue[0])

    # Bottom/left outline of blue scoop tub
    line_px(img, 14, 15, 16, 23, blue[0])
    line_px(img, 16, 23, 36, 24, blue[0])
    line_px(img, 36, 24, 42, 21, blue[0])

    # Iron corner bracket joining wooden fan back to blue scoop
    draw.rectangle([14, 14, 17, 17], fill=steel[2], outline=steel[0])
    px(img, 15, 15, steel[5])
    px(img, 16, 15, steel[3])

    # 5. Near wooden handle resting on ground + angled brace
    draw_wood_beam(img, 20, 23, 11, 25, wood)
    draw_wood_beam(img, 17, 21, 4, 27, wood)
    px(img, 4, 26, wood[5])
    px(img, 5, 26, wood[6])
    px(img, 3, 27, wood[0])
    px(img, 4, 27, wood[4])
    px(img, 4, 28, wood[0])
    px(img, 5, 28, wood[0])

    # 6. One broad wheel visible in front (3D extruded wide tread + spoked face)
    wheel_all = set()
    wheel_front = set()
    for y in range(17, 31):
        for x in range(20, 37):
            # Extrude cylinder from back tread face (27.0, 23.0) to front face (29.2, 24.0)
            for s in (0.0, 0.25, 0.5, 0.75, 1.0):
                cx = 27.0 + 2.2 * s
                cy = 23.0 + 1.0 * s
                d = ((x - cx) / 5.7) ** 2 + ((y - cy) / 5.1) ** 2
                if d <= 1.0:
                    wheel_all.add((x, y))
                    if s == 1.0:
                        wheel_front.add((x, y))

    wheel_outline = mask_border(wheel_all)
    for x, y in wheel_all:
        if (x, y) in wheel_outline:
            px(img, x, y, steel[0])
        elif (x, y) not in wheel_front:
            # Broad tire tread surface in 3/4 perspective
            if y <= 21:
                col = steel[5] if (x + y) % 3 != 0 else steel[3]
            elif y <= 24:
                col = steel[4] if (x + y) % 3 != 0 else steel[2]
            else:
                col = steel[2] if (x + y) % 2 == 0 else steel[1]
            px(img, x, y, col)
        else:
            # Front wheel face: iron tire rim, wooden spokes, protruding hub
            dx = x - 29.2
            dy = y - 24.0
            rn = math.hypot(dx / 5.7, dy / 5.1)
            if rn >= 0.68:
                # Outer iron rim
                px(img, x, y, steel[4] if (dx + dy) < -1.0 else (steel[3] if dy < 1.5 else steel[2]))
            elif rn >= 0.57:
                # Inner rim shadow ring
                px(img, x, y, wood[0])
            elif rn >= 0.28:
                # Wooden wheel core & spokes
                on_spoke = abs(dx) < 0.85 or abs(dy) < 0.85 or abs( abs(dx) - abs(dy) ) < 0.8
                if on_spoke:
                    px(img, x, y, wood[5] if (dx + dy) <= 0 else wood[3])
                else:
                    px(img, x, y, wood[1])
            else:
                # Iron axle hub
                px(img, x, y, steel[3])

    # Crisp axle hub cap detail
    px(img, 28, 24, steel[0])
    px(img, 30, 25, steel[0])
    px(img, 29, 23, steel[5])
    px(img, 29, 24, steel[4])
    px(img, 30, 24, steel[2])

    return img


def build_sailors_straw_mattress():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    navy = PAL["navy"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]

    # 1. Soft contact shadow beneath mattress and spilled straw
    hspan(img, 1, 41, 14, ink[1])
    hspan(img, 3, 39, 14, ink[0])
    hspan(img, 38, 45, 14, straw[0])

    # Three crosswise tuft base positions dividing mattress into 4 bolsters
    tufts = (11, 21, 31)

    # 2. Narrow indigo mattress in 3/4 top-down view (top plane y=1..7, front face y=8..13)
    for y in range(1, 14):
        # 3/4 perspective horizontal slant across top plane (y=1..7)
        sx = round((7 - y) * 2.0 / 6.0) if y <= 7 else 0
        x_left = 2 + sx
        x_right = 39 + sx

        for x in range(x_left, x_right + 1):
            bx = x - sx  # Normalized longitudinal coordinate (2..39)
            dist_tuft = min(abs(bx - tx) for tx in tufts)
            near_end = (bx <= 3) or (bx >= 38)

            # Pinch top & bottom silhouettes by 1px at the 3 deep crosswise tufts
            top_y = 2 if (dist_tuft == 0 or near_end) else 1
            bot_y = 12 if (dist_tuft == 0 or bx == 2) else 13
            if y < top_y or y > bot_y:
                continue

            # Outer indigo outline
            if x == x_left or x == x_right or y == top_y or y == bot_y:
                px(img, x, y, navy[0])
                continue

            # Determine closest crosswise tuft signed offset
            signed_tuft = min((bx - tx for tx in tufts), key=lambda d: abs(d))

            if y <= 6:
                # Top plane of mattress (clearly visible ~45% height)
                if signed_tuft == 0:
                    # Deep crosswise tuft trench + tied button/twine knot at center
                    if y == 4:
                        px(img, x, y, cream[3])
                    elif y == 5:
                        px(img, x, y, cream[1])
                    else:
                        px(img, x, y, navy[0])
                elif signed_tuft == -1:
                    # Left slope dropping into crosswise tuft
                    px(img, x, y, navy[0] if y in (4, 5) else navy[1])
                elif signed_tuft == 1:
                    # Right slope rising out of tuft, catching top-left light
                    px(img, x, y, navy[5] if y <= 4 else navy[4])
                elif signed_tuft == 2 and y <= 4:
                    px(img, x, y, navy[5] if y <= 3 else navy[4])
                else:
                    # Plump quilted bolster top with subtle woven ticking texture
                    if y == 2:
                        col = navy[5] if (bx % 10) in (3, 4, 5, 6) else navy[4]
                    elif y == 3:
                        col = navy[4] if (bx + y) % 2 == 0 else navy[5]
                    elif y <= 5:
                        col = navy[3] if (bx % 2 == 0) else navy[4]
                    else:
                        col = navy[2] if signed_tuft < 0 else navy[3]
                    px(img, x, y, col)
            elif y == 7:
                # Corded front welt/piping separating top plane from front face (dips at tufts)
                if signed_tuft == 0:
                    px(img, x, y, navy[0])
                elif abs(signed_tuft) == 1:
                    px(img, x, y, navy[2])
                else:
                    px(img, x, y, navy[5] if (bx % 10) in (3, 4, 5, 6) else navy[4])
            else:
                # Front vertical face showing thickness, bolster volume & tuft creases
                if signed_tuft == 0:
                    px(img, x, y, navy[4] if y == 8 else (navy[0] if y >= 10 else navy[1]))
                elif signed_tuft == -1:
                    px(img, x, y, navy[1])
                elif signed_tuft == 1 and y in (9, 10):
                    px(img, x, y, navy[3])
                else:
                    if y == 8:
                        col = navy[1] if abs(signed_tuft) > 1 else navy[2]
                    elif y in (9, 10):
                        col = navy[3] if (bx % 10) in (2, 3, 4, 5) else navy[2]
                    else:
                        col = navy[1]
                    px(img, x, y, col)

    # Fill contact shadow into the 3 bottom tuft pinches
    for tx in tufts:
        px(img, tx, 13, ink[0])

    # Receding 3/4 right end of mattress above the split corner
    for y in range(3, 8):
        rx = 39 + round((7 - y) * 2.0 / 6.0)
        px(img, rx - 1, y, navy[1])
        px(img, rx, y, navy[0])

    # 3. Split front-right corner (peeled indigo flaps + dark ripped seam)
    # Upper curled fabric flap
    px(img, 36, 6, navy[5])
    px(img, 37, 6, navy[5])
    px(img, 38, 6, navy[4])
    px(img, 39, 6, navy[0])
    px(img, 35, 7, navy[4])
    px(img, 36, 7, cream[2])  # Exposed inner ticking thread along rip
    # Lower curled fabric flap
    px(img, 35, 12, navy[2])
    px(img, 36, 12, cream[1])
    px(img, 35, 13, navy[0])
    px(img, 36, 13, navy[0])
    # Dark split cavity inside corner
    for cy in range(8, 12):
        for cx in range(36, 40):
            px(img, cx, cy, navy[0])

    # 4. Fistful of golden straw poking from the split front corner
    stalks = [
        [(38, 8), (40, 7), (42, 6), (44, 5)],
        [(37, 9), (40, 8), (43, 7), (45, 7)],
        [(37, 9), (41, 9), (44, 8), (46, 8)],
        [(37, 10), (41, 10), (44, 10), (46, 10)],
        [(37, 11), (40, 11), (43, 11), (45, 12)],
        [(37, 11), (39, 12), (42, 13), (44, 13)],
    ]

    straw_mask = set()
    stalk_cores = []
    for idx, pts in enumerate(stalks):
        core = set()
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
            for s in range(steps + 1):
                t = s / float(steps)
                cx = round(x0 + (x1 - x0) * t)
                cy = round(y0 + (y1 - y0) * t)
                core.add((cx, cy))
                for ox, oy in ((0, 0), (-1, 0), (0, -1), (0, 1)):
                    if cx + ox >= 36:
                        straw_mask.add((cx + ox, cy + oy))
        stalk_cores.append(core)

    # Outline only where straw touches external background or non-mattress tear
    straw_bdr = mask_border(straw_mask)
    for x, y in straw_mask:
        if (x, y) in straw_bdr and x >= 38:
            px(img, x, y, straw[0] if (x + y) % 2 == 0 else yellow[0])
        else:
            px(img, x, y, yellow[3])

    # Paint crisp bright golden stalks & crevices inside the fistful
    stalk_shades = [yellow[5], straw[5], yellow[4], yellow[5], straw[4], yellow[3]]
    for idx, core in enumerate(stalk_cores):
        col = stalk_shades[idx]
        for x, y in sorted(core):
            if (x, y) in straw_bdr and x >= 45:
                px(img, x, y, straw[0])
            else:
                px(img, x, y, yellow[4] if x < 39 else col)

    # Add dark golden crevices between individual stalks so they read cleanly at 1x
    crevices = [(39, 8, yellow[1]), (41, 8, straw[1]), (40, 10, yellow[2]), (42, 11, yellow[1]), (39, 11, straw[1]), (43, 9, yellow[5]), (41, 7, yellow[5])]
    for cx, cy, ccol in crevices:
        px(img, cx, cy, ccol)

    return img


def build_ropemakers_kneeling_statue():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pave = PAL["pavement"]
    conc = PAL["concrete"]
    stone = PAL["stone"]
    white = PAL["white"]

    # 1. Soft contact shadow under plinth
    hspan(img, 3, 28, 30, pave[0])
    hspan(img, 6, 25, 30, ink[0])

    # 2. Square plinth in 3/4 top-down perspective (top plane y=21..24, front face y=25..29)
    # Top horizontal plane of plinth
    hspan(img, 5, 26, 21, pave[0])
    for y, xl, xr in ((22, 4, 27), (23, 3, 28), (24, 3, 28)):
        px(img, xl, y, pave[0])
        px(img, xr, y, pave[0])
        for x in range(xl + 1, xr):
            if y == 24:
                col = pave[6] if x <= 16 else (pave[5] if x <= 24 else pave[4])
            elif x <= 11:
                col = pave[6] if (x + y) % 3 == 0 else pave[5]
            elif x <= 21:
                col = pave[5]
            else:
                col = pave[4]
            px(img, x, y, col)

    # Cast shadow on plinth top directly under kneeling sailor & rope base
    hspan(img, 6, 25, 22, pave[3])
    hspan(img, 7, 23, 23, pave[2])
    hspan(img, 19, 27, 23, pave[3])

    # Plinth front architectural face (cornice, carved tablet shaft, stepped base)
    # y=25 cornice
    px(img, 3, 25, pave[0])
    px(img, 28, 25, pave[0])
    for x in range(4, 28):
        px(img, x, 25, pave[4] if x <= 15 else (pave[3] if x <= 23 else pave[2]))

    # y=26..27 recessed block shaft with carved front panel
    for y in (26, 27):
        px(img, 4, y, pave[0])
        px(img, 27, y, pave[0])
        for x in range(5, 27):
            if y == 26:
                col = pave[2] if x <= 19 else pave[1]
            else:
                col = pave[3] if x <= 16 else pave[2]
            px(img, x, y, col)
    # Recessed front plaque detail
    hspan(img, 8, 23, 26, pave[1])
    for x in range(9, 23):
        px(img, x, 27, pave[4] if x % 3 != 0 else pave[2])

    # y=28 lower flared base molding & y=29 dark plinth outline
    px(img, 3, 28, pave[0])
    px(img, 28, 28, pave[0])
    for x in range(4, 28):
        px(img, x, 28, pave[5] if x <= 12 else (pave[4] if x <= 21 else pave[3]))
    hspan(img, 3, 28, 29, pave[0])

    # 3. Sailor's far upper arm reaching to top-left of rope loop
    draw.rectangle([13, 8, 19, 11], fill=conc[4], outline=conc[0])
    hspan(img, 14, 18, 9, conc[6])
    hspan(img, 14, 18, 10, conc[4])

    # 4. Thick upright carved rope loop (x=18..29, y=8..22) with transparent daylight center
    hole_pixels = set()
    rope_pixels = set()
    for y in range(8, 23):
        for x in range(18, 30):
            d_out = ((x - 23.5) / 5.8) ** 2 + ((y - 15.0) / 7.3) ** 2
            d_in = ((x - 23.5) / 2.2) ** 2 + ((y - 15.0) / 3.8) ** 2
            if d_in < 1.0:
                hole_pixels.add((x, y))
            elif d_out <= 1.0:
                rope_pixels.add((x, y))

    rope_outline = mask_border(rope_pixels)
    for x, y in rope_pixels:
        if (x, y) in rope_outline:
            px(img, x, y, stone[0])
        else:
            # 2px-thick sculpted rope strand core with twisted diagonal lay grooves
            is_top_left = (x <= 24 and y <= 13) or (x <= 20 and y <= 17)
            twist_groove = ((x + y) % 3 == 0) if (11 <= y <= 19) else ((x - y) % 3 == 0)
            if twist_groove:
                col = stone[3] if is_top_left else stone[2]
            else:
                if y <= 10 and x <= 25:
                    col = conc[6]
                elif is_top_left:
                    col = stone[6]
                elif y == 20 and 22 <= x <= 25:
                    # Daylight passing through hole catches inner bottom rim of rope loop
                    col = conc[5]
                else:
                    col = stone[5] if x <= 26 else stone[4]
            px(img, x, y, col)

    # Eye-splice whipping collar at bottom-left of loop & carved rope tail on plinth
    px(img, 20, 20, conc[5])
    px(img, 21, 20, stone[2])
    px(img, 21, 21, conc[5])
    px(img, 22, 21, stone[3])
    # Short rope tail coiling onto right side of plinth top
    hspan(img, 24, 28, 22, stone[5])
    px(img, 26, 22, stone[2])
    px(img, 28, 22, stone[0])
    hspan(img, 24, 28, 23, stone[0])

    # Upper hand fingers wrapping over top-left arc of rope loop
    px(img, 18, 8, conc[0])
    px(img, 19, 8, conc[0])
    px(img, 20, 8, conc[0])
    px(img, 18, 9, conc[6])
    px(img, 19, 9, conc[6])
    px(img, 20, 9, conc[5])
    px(img, 20, 10, conc[0])
    px(img, 19, 10, conc[3])

    # 5. Pale granite sailor's kneeling rear leg & upright tucked boot (left side)
    # Tucked rear boot at x=4..6, y=18..23
    draw.rectangle([4, 18, 6, 23], fill=conc[3], outline=conc[0])
    px(img, 5, 19, conc[5])
    px(img, 5, 20, conc[4])
    px(img, 5, 21, conc[3])
    px(img, 5, 22, conc[2])
    # Kneeling thigh & shin on plinth (x=6..12, y=16..23)
    kneel_leg = set()
    for y in range(16, 24):
        for x in range(6, 13):
            if y >= 19 or x >= 7:
                if not (x == 6 and y < 20):
                    kneel_leg.add((x, y))
    kl_bdr = mask_border(kneel_leg)
    for x, y in kneel_leg:
        if (x, y) in kl_bdr:
            px(img, x, y, conc[0])
        else:
            col = conc[5] if (x <= 9 and y <= 20) else (conc[4] if y <= 21 else conc[3])
            px(img, x, y, col)

    # 6. Sailor's torso & broad middie flap collar (x=6..15, y=8..16)
    torso = set()
    for y in range(8, 17):
        xl = 7 if y == 8 else 6
        xr = 14 if y <= 9 else 15
        for x in range(xl, xr + 1):
            torso.add((x, y))
    torso_bdr = mask_border(torso)
    for x, y in torso:
        if (x, y) in torso_bdr:
            px(img, x, y, conc[0])
        else:
            if y == 9:
                # Top-lit 3/4 shoulder & sailor collar plane
                col = conc[6] if x <= 11 else conc[5]
            elif y == 10 and x <= 11:
                col = conc[6] if x <= 9 else conc[5]
            elif y == 11 and 8 <= x <= 12:
                # Carved sailor collar trim groove
                col = conc[3]
            elif x >= 13 and y in (10, 11):
                # Front kerchief knot
                col = conc[5] if y == 10 else conc[2]
            elif y == 15:
                # Carved belt
                col = conc[2] if x >= 11 else conc[3]
            else:
                col = conc[5] if x <= 8 else (conc[4] if x <= 12 else conc[3])
            px(img, x, y, col)

    # 7. Raised forward leg & knee bracing firmly against left side of rope loop (x=18)
    brace_leg = set()
    # Bent forward thigh & knee cap pressing into x=18, y=15..18
    for y in range(15, 19):
        for x in range(11, 19):
            if not (y == 15 and x == 11):
                brace_leg.add((x, y))
    # Vertical shin & planted stone boot on plinth (x=14..18, y=18..23)
    for y in range(18, 24):
        xr = 18 if y >= 21 else 17
        for x in range(13, xr + 1):
            brace_leg.add((x, y))

    bl_bdr = mask_border(brace_leg)
    for x, y in brace_leg:
        if (x, y) in bl_bdr:
            px(img, x, y, conc[0])
        else:
            if y == 16 and 12 <= x <= 17:
                # Top plane of bent thigh & bracing knee catching top-left light
                col = conc[6] if x <= 15 else conc[5]
            elif y == 22 and x >= 16:
                # Top of planted boot toe
                col = conc[5]
            elif x == 17 and 16 <= y <= 18:
                col = conc[5]
            else:
                col = conc[4] if x <= 15 else conc[3]
            px(img, x, y, col)

    # 8. Front muscular carved arm & hand gripping/bracing rope loop at x=17..20, y=12..14
    front_arm = set()
    # Upper arm from left shoulder down to elbow
    for y in range(10, 15):
        for x in range(7, 11):
            front_arm.add((x, y))
    # Horizontal forearm & gripping hand reaching across to x=20 (stopping outside hole x>=22)
    for y in range(12, 15):
        for x in range(9, 21):
            front_arm.add((x, y))

    fa_bdr = mask_border(front_arm)
    for x, y in front_arm:
        if (x, y) in fa_bdr:
            # Keep soft blend at top shoulder joint (8..9, 10)
            if y == 10 and x in (8, 9):
                px(img, x, y, conc[6])
            else:
                px(img, x, y, conc[0])
        else:
            if y == 11 and x in (8, 9):
                col = conc[6]
            elif y == 13 and x >= 10:
                # Bright top-lit forearm & gripping knuckles
                col = conc[6] if x != 13 else conc[3]  # Rolled cuff crease at x=13
            else:
                col = conc[4]
            px(img, x, y, col)
    # Extra top highlight along upper ridge of extended forearm/hand
    hspan(img, 11, 19, 12, conc[0])
    hspan(img, 11, 19, 13, conc[6])
    px(img, 13, 13, conc[3])
    px(img, 18, 13, conc[6])
    px(img, 19, 13, conc[5])

    # 9. Pale granite head, beard & round-crowned sailor hat (x=8..16, y=1..8)
    # Round sailor hat with 3/4 top crown visible
    hspan(img, 10, 14, 1, conc[0])
    px(img, 9, 2, conc[0])
    px(img, 10, 2, white[5])
    px(img, 11, 2, conc[6])
    px(img, 12, 2, conc[6])
    px(img, 13, 2, conc[5])
    px(img, 14, 2, conc[5])
    px(img, 15, 2, conc[0])

    px(img, 9, 3, conc[0])
    px(img, 10, 3, conc[6])
    px(img, 11, 3, conc[5])
    px(img, 12, 3, conc[2])  # Carved hatband ribbon
    px(img, 13, 3, conc[2])
    px(img, 14, 3, conc[3])
    px(img, 15, 3, conc[0])

    # Curved hat brim
    px(img, 8, 4, conc[0])
    px(img, 9, 4, conc[6])
    px(img, 10, 4, conc[6])
    px(img, 11, 4, conc[5])
    px(img, 12, 4, conc[5])
    px(img, 13, 4, conc[5])
    px(img, 14, 4, conc[4])
    px(img, 15, 4, conc[4])
    px(img, 16, 4, conc[0])

    # Carved granite face & sailor beard looking toward the rope loop
    px(img, 9, 5, conc[0])
    px(img, 10, 5, conc[3])
    px(img, 11, 5, conc[3])
    px(img, 12, 5, conc[3])
    px(img, 13, 5, conc[2])
    px(img, 14, 5, conc[3])
    px(img, 15, 5, conc[0])

    px(img, 9, 6, conc[0])
    px(img, 10, 6, conc[3])
    px(img, 11, 6, conc[5])
    px(img, 12, 6, conc[4])
    px(img, 13, 6, conc[1])  # Deep carved eye socket
    px(img, 14, 6, conc[5])
    px(img, 15, 6, conc[6])  # Lit granite nose bridge
    px(img, 16, 6, conc[0])

    px(img, 10, 7, conc[0])
    px(img, 11, 7, conc[3])
    px(img, 12, 7, conc[4])
    px(img, 13, 7, conc[5])
    px(img, 14, 7, conc[4])
    px(img, 15, 7, conc[0])

    px(img, 11, 8, conc[2])
    px(img, 12, 8, conc[3])
    px(img, 13, 8, conc[4])
    px(img, 14, 8, conc[2])

    # Subtle granite mineral flecks on statue & plinth
    px(img, 8, 12, white[5])
    px(img, 10, 14, conc[3])
    px(img, 14, 17, white[5])
    px(img, 8, 20, conc[4])

    # 10. Guarantee unobstructed transparent daylight through center of rope loop
    for hx, hy in hole_pixels:
        px(img, hx, hy, (0, 0, 0, 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-scallop-backed-scoop-cart", (48, 32), build_scallop_scoop_cart()),
        ("fa-sailors-straw-mattress", (48, 16), build_sailors_straw_mattress()),
        ("fa-ropemakers-kneeling-statue", (32, 32), build_ropemakers_kneeling_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()