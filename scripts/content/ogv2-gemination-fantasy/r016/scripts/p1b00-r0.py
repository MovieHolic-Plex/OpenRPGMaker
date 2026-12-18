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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(w - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def draw_contact_shadow(img, cx, cy, rx, ry):
    fill_ellipse(img, cx, cy, rx, ry, PAL["pavement"][0])
    if rx > 1.5 and ry > 0.9:
        fill_ellipse(img, cx, cy, max(1.0, rx - 1.3), max(0.8, ry - 0.7), PAL["asphalt"][0])


def draw_trip_hammer():
    """48x48 px: Thick oak beam balanced on squat iron pivot, square black
    hammerhead at left end, broad three-lobed cam beneath right end."""
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadows on floor
    draw_contact_shadow(img, 8.0, 42.0, 4.8, 1.9)
    draw_contact_shadow(img, 21.5, 41.8, 8.2, 2.8)
    draw_contact_shadow(img, 37.0, 42.2, 7.2, 2.4)

    # 2. Rear trunnion ear peeking behind the oak beam
    rect(img, 19, 8, 24, 11, steel[0])
    hline(img, 20, 23, 9, steel[4])
    hline(img, 20, 23, 10, steel[2])

    # 3. Thick oak beam (x=2..45, y=10..23) in 3/4 top-down perspective
    # Top plane y=11..15 (5px), front face y=16..22 (7px) -> ~42% top plane
    rect(img, 3, 10, 44, 23, wood[0])
    rect(img, 2, 11, 45, 22, wood[0])

    # Oak beam top plane
    rect(img, 3, 11, 44, 15, wood[5])
    hline(img, 3, 39, 11, wood[6])
    hline(img, 3, 43, 15, wood[6])
    rect(img, 42, 11, 44, 14, wood[4])
    # Top wood grain details
    hline(img, 14, 18, 12, wood[4])
    hline(img, 26, 31, 13, wood[4])
    hline(img, 35, 41, 12, wood[4])
    hline(img, 15, 18, 14, wood[4])
    hline(img, 34, 39, 14, wood[4])
    px(img, 28, 13, wood[3])

    # Oak beam front face
    rect(img, 3, 16, 44, 17, wood[4])
    rect(img, 3, 18, 44, 20, wood[3])
    rect(img, 3, 21, 44, 22, wood[2])
    hline(img, 25, 44, 22, wood[1])
    vline(img, 44, 15, 22, wood[1])
    vline(img, 43, 16, 21, wood[2])
    # Protruding left beam nose beyond hammerhead
    vline(img, 3, 12, 15, wood[6])
    vline(img, 3, 16, 19, wood[4])
    # Front wood grain streaks & knot
    hline(img, 15, 18, 17, wood[3])
    hline(img, 26, 30, 17, wood[5])
    hline(img, 15, 18, 19, wood[2])
    hline(img, 25, 29, 19, wood[4])
    hline(img, 35, 41, 18, wood[2])
    hline(img, 34, 42, 20, wood[2])
    hline(img, 26, 33, 21, wood[1])
    px(img, 27, 19, wood[1])
    px(img, 28, 19, wood[2])

    # Iron wear-shoe / striker plate under right end of beam where cam lifts it
    rect(img, 34, 22, 43, 24, steel[0])
    hline(img, 35, 42, 23, steel[3])
    hline(img, 35, 39, 23, steel[4])

    # Forged iron reinforcing band near right side of beam (x=31..33)
    rect(img, 31, 10, 33, 23, steel[0])
    vline(img, 32, 11, 14, steel[4])
    px(img, 32, 11, steel[5])
    px(img, 32, 15, steel[6])
    vline(img, 32, 16, 18, steel[3])
    vline(img, 32, 19, 21, steel[2])
    px(img, 32, 22, steel[1])
    px(img, 32, 18, steel[5])

    # 4. Square black hammerhead (x=3..13, y=6..31) at left end of beam
    # Top square plane y=7..13 (7px), front square-block face y=14..30 (17px)
    rect(img, 3, 6, 13, 31, kuro[0])

    # Top square plane of hammerhead
    rect(img, 4, 7, 12, 12, kuro[3])
    hline(img, 4, 11, 7, kuro[5])
    vline(img, 4, 7, 12, kuro[5])
    px(img, 4, 7, kuro[6])
    px(img, 5, 7, kuro[6])
    vline(img, 12, 8, 12, kuro[2])
    # Front top arris of square head
    hline(img, 4, 11, 13, kuro[4])
    px(img, 4, 13, kuro[5])
    px(img, 12, 13, kuro[2])

    # Wedged oak tenon & iron wedge in top eye of hammerhead
    rect(img, 6, 8, 10, 11, wood[0])
    rect(img, 7, 9, 9, 10, wood[4])
    px(img, 7, 9, wood[5])
    hline(img, 7, 9, 10, steel[4])
    px(img, 8, 9, steel[5])

    # Front block face of square black hammerhead
    rect(img, 4, 14, 12, 30, kuro[2])
    vline(img, 4, 14, 29, kuro[3])
    vline(img, 4, 14, 20, kuro[4])
    vline(img, 5, 14, 17, kuro[3])
    vline(img, 11, 15, 30, kuro[1])
    vline(img, 12, 14, 30, kuro[1])
    hline(img, 4, 12, 30, kuro[1])
    # Subtle forged fuller groove above square striking face
    hline(img, 5, 11, 26, kuro[1])
    hline(img, 4, 10, 27, kuro[3])
    px(img, 4, 27, kuro[4])
    # Forged black iron texture glints & pits
    px(img, 7, 17, kuro[3])
    px(img, 6, 21, kuro[3])
    px(img, 9, 19, kuro[1])
    px(img, 8, 23, kuro[1])

    # Iron collar band right behind hammerhead (x=14..16)
    rect(img, 14, 10, 16, 23, steel[0])
    vline(img, 15, 11, 14, steel[4])
    px(img, 15, 11, steel[5])
    px(img, 15, 15, steel[6])
    vline(img, 15, 16, 18, steel[3])
    vline(img, 15, 19, 21, steel[2])
    px(img, 15, 22, steel[1])

    # 5. Squat iron pivot (center, x=15..28, y=10..43)
    # Iron trunnion saddle clamping over beam
    rect(img, 19, 10, 24, 23, steel[0])
    rect(img, 20, 11, 23, 14, steel[4])
    hline(img, 20, 22, 11, steel[5])
    hline(img, 20, 23, 15, steel[6])
    px(img, 20, 13, steel[6])
    px(img, 23, 13, steel[5])

    # Squat flanged iron baseplate on floor
    rect(img, 15, 35, 28, 42, steel[0])
    hline(img, 16, 27, 43, steel[0])
    # Baseplate top plane (y=36..38)
    rect(img, 16, 36, 27, 38, steel[3])
    hline(img, 16, 24, 36, steel[4])
    vline(img, 16, 36, 38, steel[5])
    # Corner anchor bolts
    px(img, 17, 37, steel[6])
    px(img, 17, 38, steel[1])
    px(img, 26, 37, steel[5])
    px(img, 26, 38, steel[1])
    # Baseplate front face (y=39..42)
    hline(img, 16, 26, 39, steel[4])
    px(img, 27, 39, steel[2])
    rect(img, 16, 40, 21, 41, steel[3])
    rect(img, 22, 40, 27, 41, steel[2])
    hline(img, 16, 21, 42, steel[2])
    hline(img, 22, 27, 42, steel[1])
    vline(img, 27, 40, 42, steel[1])

    # Squat front iron trunnion pedestal / stanchion
    for y in range(18, 38):
        t = (y - 18) / 19.0
        xl = int(round(19 - 2 * t))
        xr = int(round(24 + 2 * t))
        px(img, xl, y, steel[0])
        px(img, xr, y, steel[0])
        for x in range(xl + 1, xr):
            if x <= xl + 2:
                px(img, x, y, steel[3])
            elif x >= xr - 1:
                px(img, x, y, steel[1])
            else:
                px(img, x, y, steel[2])
    hline(img, 20, 23, 17, steel[0])
    hline(img, 20, 23, 18, steel[5])
    hline(img, 18, 25, 38, steel[1])
    px(img, 17, 38, steel[0])
    px(img, 26, 38, steel[0])
    # Central cast iron rib on stanchion
    vline(img, 21, 25, 36, steel[4])
    vline(img, 22, 25, 36, steel[2])

    # Round pivot axle boss on front of stanchion
    rect(img, 20, 19, 23, 24, steel[0])
    rect(img, 19, 20, 24, 23, steel[0])
    rect(img, 20, 20, 23, 23, steel[3])
    px(img, 20, 20, steel[6])
    px(img, 21, 20, steel[5])
    px(img, 20, 21, steel[5])
    px(img, 23, 22, steel[1])
    px(img, 22, 23, steel[1])
    px(img, 23, 23, steel[1])
    px(img, 21, 21, steel[4])
    px(img, 22, 22, steel[2])

    # 6. Broad three-lobed cam beneath right end of oak beam (x=29..44, y=24..43)
    # Low iron pillow-block bearing foot under cam shaft
    rect(img, 34, 39, 40, 43, steel[0])
    rect(img, 35, 40, 39, 42, steel[2])
    vline(img, 35, 40, 42, steel[3])
    vline(img, 39, 40, 42, steel[1])
    hline(img, 35, 39, 42, steel[1])

    # Extruded 3D three-lobed cam barrel (cy=31..35 gives 4px broad 3/4 top surface)
    cx_cam = 37.0
    theta0 = math.radians(-75.0)

    def in_cam(x, y, cy):
        dx = x - cx_cam
        dy = (y - cy) / 0.88
        r = math.hypot(dx, dy)
        theta = math.atan2(dy, dx)
        r_max = 4.9 + 2.45 * math.cos(3.0 * (theta - theta0))
        return r <= r_max

    barrel_pts = set()
    front_pts = set()
    for y in range(23, 45):
        for x in range(28, 46):
            if in_cam(x, y, 35.0):
                front_pts.add((x, y))
            for cy_step in (31.0, 32.0, 33.0, 34.0, 35.0):
                if in_cam(x, y, cy_step):
                    barrel_pts.add((x, y))
                    break

    # 1px steel[0] outline around entire cam silhouette
    for x, y in barrel_pts:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in barrel_pts:
                px(img, nx, ny, steel[0])

    # Paint broad 3/4 top barrel plane and front 3-lobed face
    for x, y in barrel_pts:
        if (x, y) not in front_pts:
            # Broad 3/4 top barrel surface of the 3 lobes
            if x <= 34:
                col = steel[5] if y <= 33 else steel[4]
            elif x <= 39:
                col = steel[6] if (y <= 26 and x <= 38) else steel[5]
            else:
                col = steel[4] if y <= 36 else steel[3]
            px(img, x, y, col)
        else:
            # Front face of three-lobed cam
            if (x, y - 1) in barrel_pts and (x, y - 1) not in front_pts:
                # Crisp 3/4 front arris edge separating top barrel from front face
                col = steel[5] if x <= 39 else steel[4]
            else:
                d_shade = (x - 37) * 0.7 + (y - 35) * 0.9
                if d_shade < -2.2:
                    col = steel[4]
                elif d_shade < 1.8:
                    col = steel[3]
                elif d_shade < 4.5:
                    col = steel[2]
                else:
                    col = steel[1]
            px(img, x, y, col)

    # Central drive-shaft hub on cam front
    rect(img, 36, 33, 38, 37, steel[0])
    rect(img, 35, 34, 39, 36, steel[0])
    rect(img, 36, 34, 38, 36, steel[3])
    px(img, 36, 34, steel[6])
    px(img, 37, 34, steel[5])
    px(img, 36, 35, steel[5])
    px(img, 38, 35, steel[2])
    px(img, 37, 36, steel[2])
    px(img, 38, 36, steel[1])

    return img


def draw_leg_vise():
    """32x32 px: Two blunt iron jaws rising above an oak mounting block,
    thick screw hub on the front, single tapered iron leg reaching floor."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadows under oak block and tapered leg foot
    draw_contact_shadow(img, 15.5, 24.5, 11.2, 2.2)
    draw_contact_shadow(img, 15.5, 29.3, 3.8, 1.5)

    # 2. Oak mounting block (x=5..26, y=10..24) in 3/4 top-down view
    # Top plane y=11..15 (5px), front face y=16..23 (8px) -> ~38% top plane
    rect(img, 5, 10, 26, 24, wood[0])

    # Top plane of oak mounting block
    rect(img, 6, 11, 25, 15, wood[5])
    hline(img, 6, 23, 11, wood[6])
    vline(img, 6, 11, 15, wood[6])
    hline(img, 6, 24, 15, wood[6])
    rect(img, 23, 11, 25, 14, wood[4])
    # Top oak grain & shadow behind vise mount
    hline(img, 7, 10, 13, wood[4])
    hline(img, 21, 24, 13, wood[3])
    hline(img, 21, 23, 12, wood[4])

    # Front face of oak mounting block
    rect(img, 6, 16, 25, 17, wood[4])
    rect(img, 6, 18, 25, 20, wood[3])
    rect(img, 6, 21, 25, 22, wood[2])
    hline(img, 6, 25, 23, wood[1])
    vline(img, 25, 16, 23, wood[1])
    vline(img, 24, 18, 22, wood[2])
    # Timber grain checks on oak block front
    vline(img, 8, 17, 21, wood[2])
    vline(img, 9, 16, 19, wood[5])
    vline(img, 22, 17, 22, wood[2])
    px(img, 11, 20, wood[2])
    px(img, 11, 21, wood[1])
    # Cast shadow from front leg/hub onto oak block
    rect(img, 19, 16, 20, 23, wood[1])
    vline(img, 21, 18, 22, wood[2])

    # Iron mounting U-strap bolting vise to oak block
    rect(img, 10, 11, 21, 15, steel[0])
    rect(img, 11, 12, 20, 14, steel[4])
    hline(img, 11, 19, 12, steel[5])
    px(img, 11, 13, steel[6])
    px(img, 20, 13, steel[5])
    # Front bolster plate & side bolts on oak block
    rect(img, 9, 15, 22, 18, steel[0])
    rect(img, 10, 16, 21, 17, steel[3])
    px(img, 10, 16, steel[5])
    px(img, 11, 16, steel[4])
    px(img, 20, 16, steel[2])
    px(img, 21, 17, steel[1])

    # 3. Two blunt iron jaws rising above oak mounting block
    # Rear stationary blunt jaw (x=9..22, y=2..6)
    rect(img, 9, 2, 22, 5, steel[0])
    # Blunt flat top plane of rear jaw (y=3..4)
    hline(img, 10, 16, 3, steel[6])
    hline(img, 17, 21, 3, steel[5])
    hline(img, 10, 17, 4, steel[5])
    hline(img, 18, 21, 4, steel[4])
    # Inner cheek of rear jaw & recessed clamping gap at y=5..6
    rect(img, 10, 5, 21, 6, steel[0])
    hline(img, 11, 16, 5, steel[3])
    hline(img, 17, 20, 5, steel[2])

    # Front movable blunt jaw (x=8..23, y=6..13) with clear gap notch at y=5..6
    rect(img, 8, 6, 23, 10, steel[0])
    rect(img, 9, 10, 22, 11, steel[0])
    rect(img, 10, 11, 21, 12, steel[0])
    # Dark clamping throat line separating rear jaw from front jaw
    hline(img, 10, 21, 6, steel[0])
    # Blunt flat top plane of front jaw (y=7..8)
    hline(img, 9, 16, 7, steel[6])
    hline(img, 17, 22, 7, steel[5])
    hline(img, 9, 18, 8, steel[5])
    hline(img, 19, 22, 8, steel[4])
    # Thick blunt front face of front jaw (y=9..12)
    hline(img, 9, 15, 9, steel[4])
    hline(img, 16, 20, 9, steel[3])
    hline(img, 21, 22, 9, steel[2])
    hline(img, 10, 15, 10, steel[3])
    hline(img, 16, 19, 10, steel[2])
    hline(img, 20, 21, 10, steel[1])
    hline(img, 11, 15, 11, steel[3])
    hline(img, 16, 20, 11, steel[2])

    # 4. Single tapered iron leg reaching the floor (x=12..19 -> 14..17, y=13..29)
    # Upper leg section (y=18..20, 6px wide x=13..18)
    for y in range(18, 22):
        px(img, 13, y, steel[0])
        px(img, 14, y, steel[4])
        px(img, 15, y, steel[3])
        px(img, 16, y, steel[2])
        px(img, 17, y, steel[1])
        px(img, 18, y, steel[0])
    # Small leaf spring peek on left side of leg
    px(img, 12, 19, steel[0])
    px(img, 12, 20, steel[4])
    px(img, 12, 21, steel[0])
    # Mid-lower tapered leg section projecting past oak block (y=22..26, 4px wide x=14..17)
    for y in range(22, 28):
        px(img, 14, y, steel[0])
        px(img, 15, y, steel[4] if y < 26 else steel[3])
        px(img, 16, y, steel[2] if y < 26 else steel[1])
        px(img, 17, y, steel[0])
    # Tapered blunt iron foot touching the floor (y=28..29)
    px(img, 14, 28, steel[0])
    px(img, 15, 28, steel[3])
    px(img, 16, 28, steel[1])
    px(img, 17, 28, steel[0])
    hline(img, 15, 16, 29, steel[0])

    # 5. Thick screw hub on the front (x=12..19, y=12..18) + short tommy bar
    # Left & right tommy-bar handle ends passing through screw hub
    rect(img, 8, 13, 11, 16, steel[0])
    px(img, 9, 14, steel[6])
    px(img, 10, 14, steel[5])
    px(img, 9, 15, steel[4])
    px(img, 10, 15, steel[3])
    px(img, 11, 15, steel[4])

    rect(img, 20, 16, 23, 19, steel[0])
    px(img, 20, 17, steel[3])
    px(img, 21, 17, steel[4])
    px(img, 22, 17, steel[5])
    px(img, 21, 18, steel[2])
    px(img, 22, 18, steel[2])

    # Thick projecting cylindrical screw hub boss
    rect(img, 12, 12, 19, 18, steel[0])
    # 3/4 top curved barrel plane of hub (y=13..14)
    hline(img, 13, 15, 13, steel[6])
    hline(img, 16, 18, 13, steel[5])
    hline(img, 13, 16, 14, steel[5])
    hline(img, 17, 18, 14, steel[4])
    # Front hub face & screw eye boss (y=15..17)
    rect(img, 13, 15, 18, 17, steel[3])
    vline(img, 13, 15, 17, steel[4])
    vline(img, 18, 15, 17, steel[1])
    hline(img, 14, 18, 17, steel[1])
    # Center protruding screw head eye
    px(img, 14, 15, steel[6])
    px(img, 15, 15, steel[5])
    px(img, 16, 15, steel[4])
    px(img, 14, 16, steel[4])
    px(img, 15, 16, steel[0])
    px(img, 16, 16, steel[2])

    return img


def draw_pouring_ladle():
    """48x32 px: Deep black pouring bowl resting between two low iron forks,
    orange metal visible inside its pinched lip, thick counterweight behind."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadows under bowl, low forks, and counterweight
    draw_contact_shadow(img, 18.5, 27.6, 11.2, 2.5)
    draw_contact_shadow(img, 38.5, 27.2, 5.8, 1.6)

    # 2. Rear low iron fork peeking behind the black bowl (x=14..22, y=2..8)
    rect(img, 14, 2, 16, 7, steel[0])
    px(img, 15, 3, steel[5])
    vline(img, 15, 4, 6, steel[3])

    rect(img, 20, 2, 22, 7, steel[0])
    px(img, 21, 3, steel[5])
    vline(img, 21, 4, 6, steel[2])

    rect(img, 16, 5, 20, 7, steel[0])
    hline(img, 16, 20, 6, steel[3])

    # Rear trunnion pin nestled in rear fork
    rect(img, 17, 3, 19, 6, steel[0])
    px(img, 18, 4, steel[5])
    px(img, 18, 5, steel[3])

    # Connecting base bar of stand peeking under left side of bowl
    rect(img, 12, 24, 15, 26, steel[0])
    hline(img, 13, 14, 25, steel[2])

    # 3. Deep black pouring bowl (x=3..29, y=6..26) with left pinched lip
    bowl_spans = {
        6: (11, 25),
        7: (8, 27),
        8: (6, 28),
        9: (4, 29),
        10: (3, 29),
        11: (3, 29),
        12: (4, 29),
        13: (5, 29),
        14: (6, 29),
        15: (6, 29),
        16: (7, 29),
        17: (7, 28),
        18: (8, 28),
        19: (8, 27),
        20: (9, 27),
        21: (10, 26),
        22: (11, 25),
        23: (12, 24),
        24: (14, 22),
        25: (16, 20),
    }

    bowl_pts = set()
    for y, (xl, xr) in bowl_spans.items():
        for x in range(xl, xr + 1):
            bowl_pts.add((x, y))

    # Fill exterior black bowl belly and 1px kuro[0] material outline
    for x, y in bowl_pts:
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in bowl_pts:
                is_border = True
                break
        if is_border:
            px(img, x, y, kuro[0])
        else:
            xl, xr = bowl_spans[y]
            if y <= 14:
                # Top plane of thick black bowl rim
                if y <= 8:
                    col = kuro[4] if x <= 18 else kuro[3]
                elif x <= 8:
                    col = kuro[5]
                elif y >= 13 and x <= 21:
                    col = kuro[5] if x <= 15 else kuro[4]
                else:
                    col = kuro[3]
            else:
                # Deep curved black front belly
                if x <= xl + 3 and y <= 20:
                    col = kuro[4] if (8 <= x <= 10 and 15 <= y <= 16) else kuro[3]
                elif x >= xr - 4 or y >= 22:
                    col = kuro[1]
                else:
                    col = kuro[2]
            px(img, x, y, col)

    # Extra crisp pinched-lip rim highlights
    px(img, 5, 9, kuro[4])
    px(img, 6, 8, kuro[4])
    px(img, 4, 11, kuro[5])
    px(img, 5, 12, kuro[5])
    px(img, 6, 13, kuro[5])

    # Interior back wall of bowl (y=8) + glowing molten orange metal (y=9..13)
    # y=8: dark inner rear wall above liquid surface showing bowl depth
    hline(img, 10, 12, 8, kuro[1])
    hline(img, 13, 22, 8, orange[0])
    hline(img, 23, 25, 8, kuro[1])

    # y=9: upper molten meniscus
    hline(img, 7, 8, 9, kuro[1])
    hline(img, 9, 10, 9, orange[1])
    hline(img, 11, 13, 9, orange[2])
    hline(img, 14, 21, 9, orange[3])
    hline(img, 22, 24, 9, orange[2])
    hline(img, 25, 26, 9, orange[1])

    # y=10: molten orange metal extending right into the pinched lip (x=4..8)
    px(img, 4, 10, orange[4])
    px(img, 5, 10, orange[5])
    px(img, 6, 10, yellow[4])
    px(img, 7, 10, orange[5])
    hline(img, 8, 11, 10, orange[4])
    hline(img, 12, 21, 10, orange[5])
    hline(img, 14, 17, 10, yellow[4])
    hline(img, 22, 24, 10, orange[3])
    hline(img, 25, 26, 10, orange[1])

    # y=11: lower channel of pinched lip & bright central pool
    hline(img, 5, 7, 11, orange[4])
    hline(img, 8, 11, 11, orange[3])
    hline(img, 12, 21, 11, orange[4])
    hline(img, 15, 19, 11, orange[5])
    hline(img, 22, 24, 11, orange[3])
    hline(img, 25, 26, 11, orange[2])

    # y=12: front molten pool
    hline(img, 9, 11, 12, orange[2])
    hline(img, 12, 21, 12, orange[3])
    hline(img, 14, 18, 12, orange[4])
    hline(img, 22, 25, 12, orange[2])

    # y=13: front meniscus meeting black front rim at y=14
    hline(img, 12, 13, 13, orange[1])
    hline(img, 14, 20, 13, orange[2])
    hline(img, 21, 23, 13, orange[1])
    # Crisp front top rim highlight right below molten pool
    hline(img, 8, 15, 14, kuro[5])
    hline(img, 16, 23, 14, kuro[4])

    # Forged iron trunnion ring / belly band wrapping around the black bowl
    for x in range(8, 28):
        yb = 16 if (x <= 10 or x >= 25) else 17
        if x <= 13:
            c_top, c_bot = steel[4], steel[2]
        elif x <= 23:
            c_top, c_bot = steel[3], steel[1]
        else:
            c_top, c_bot = steel[2], steel[1]
        px(img, x, yb, c_top)
        px(img, x, yb + 1, c_bot)
    px(img, 11, 17, steel[5])
    px(img, 25, 16, steel[4])

    # 4. Front low iron fork cradling the bowl (x=14..25, y=15..29)
    # Flanged floor base
    rect(img, 14, 26, 25, 29, steel[0])
    hline(img, 15, 20, 27, steel[4])
    hline(img, 21, 24, 27, steel[3])
    px(img, 15, 27, steel[5])
    hline(img, 15, 19, 28, steel[2])
    hline(img, 20, 24, 28, steel[1])

    # Low vertical stem
    rect(img, 18, 23, 21, 26, steel[0])
    vline(img, 19, 23, 26, steel[4])
    vline(img, 20, 23, 26, steel[2])

    # Two upright U-fork prongs
    rect(img, 15, 15, 17, 22, steel[0])
    px(img, 16, 16, steel[6])
    vline(img, 16, 17, 21, steel[4])

    rect(img, 22, 15, 24, 22, steel[0])
    px(img, 23, 16, steel[5])
    vline(img, 23, 17, 21, steel[3])

    # U-saddle bottom bar
    hline(img, 16, 23, 23, steel[0])
    hline(img, 17, 22, 21, steel[0])
    hline(img, 16, 19, 22, steel[4])
    hline(img, 20, 23, 22, steel[2])

    # Front trunnion pin resting snugly inside the front fork
    rect(img, 18, 17, 21, 21, steel[0])
    px(img, 19, 18, steel[6])
    px(img, 20, 18, steel[4])
    px(img, 19, 19, steel[4])
    px(img, 20, 19, steel[2])
    px(img, 19, 20, steel[3])
    px(img, 20, 20, steel[1])

    # 5. Thick counterweight projecting behind the bowl (x=28..46, y=8..21)
    # Stout connecting iron shank
    rect(img, 28, 12, 33, 18, steel[0])
    hline(img, 29, 33, 13, steel[5])
    hline(img, 29, 33, 14, steel[4])
    hline(img, 29, 33, 15, steel[3])
    hline(img, 29, 33, 16, steel[2])
    hline(img, 29, 33, 17, steel[1])

    # Protruding tail end stub on far right of counterweight
    rect(img, 44, 12, 46, 17, steel[0])
    px(img, 45, 13, steel[5])
    px(img, 45, 14, steel[4])
    px(img, 45, 15, steel[2])
    px(img, 45, 16, steel[1])

    # Heavy 3/4 block counterweight (x=33..44, y=8..21)
    # Top plane y=9..13 (5px), front face y=14..20 (7px) -> ~42% top plane
    rect(img, 33, 8, 44, 21, steel[0])

    # Counterweight top plane
    rect(img, 34, 9, 43, 13, steel[4])
    hline(img, 34, 42, 9, steel[5])
    vline(img, 34, 9, 13, steel[5])
    px(img, 34, 9, steel[6])
    hline(img, 34, 42, 13, steel[5])
    px(img, 34, 13, steel[6])
    px(img, 43, 13, steel[3])
    # Top locking bolt/pin securing counterweight
    px(img, 38, 10, steel[6])
    px(img, 39, 10, steel[3])
    px(img, 38, 11, steel[2])
    px(img, 39, 11, steel[0])

    # Counterweight front face
    rect(img, 34, 14, 43, 16, steel[3])
    rect(img, 34, 17, 43, 19, steel[2])
    hline(img, 34, 43, 20, steel[1])
    vline(img, 43, 14, 20, steel[1])
    vline(img, 34, 14, 18, steel[4])
    # Recessed cast-iron pocket on front of counterweight
    hline(img, 36, 41, 15, steel[1])
    vline(img, 36, 15, 18, steel[1])
    rect(img, 37, 16, 41, 18, steel[2])
    hline(img, 37, 41, 18, steel[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-forge-trip-hammer", (48, 48), draw_trip_hammer()),
        ("fa-forge-leg-vise", (32, 32), draw_leg_vise()),
        ("fa-forge-pouring-ladle", (48, 32), draw_pouring_ladle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()