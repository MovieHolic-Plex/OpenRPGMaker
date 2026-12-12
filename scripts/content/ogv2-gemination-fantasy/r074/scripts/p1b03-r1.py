import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid palette color {(r, g, b)} at ({x},{y})")


def draw_sand_buried_copper_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sand = RAMP["cream"]
    soil = RAMP["soil"]
    ochre = RAMP["yellow"]
    leather = RAMP["floorwood"]
    wood = RAMP["wood"]
    copper = RAMP["aka"]

    # Base sand mound & contact shadow (half burying lower paddle & accordion base)
    hline(img, 4, 26, 14, sand[1])
    hline(img, 7, 23, 15, sand[0])
    draw.polygon([(2, 12), (9, 10), (19, 10), (28, 8), (30, 10), (27, 13), (18, 14), (5, 14)], fill=sand[3])
    hline(img, 3, 10, 11, sand[4])
    hline(img, 20, 28, 9, sand[4])
    hline(img, 22, 27, 8, sand[5])
    hline(img, 4, 18, 13, sand[2])
    hline(img, 19, 27, 12, sand[2])
    hline(img, 2, 4, 13, sand[1])
    hline(img, 27, 29, 11, sand[1])

    # Contact shadow of bellows pressing into sand trench
    hline(img, 5, 21, 12, soil[1])
    hline(img, 7, 19, 13, soil[0])
    hline(img, 21, 26, 9, soil[1])

    # Lower wooden handle half buried in sand on the left
    hline(img, 1, 5, 11, wood[0])
    hline(img, 2, 5, 10, wood[2])
    px(img, 1, 10, wood[0])

    # Thick ochre leather accordion folds at the broad end (visible 3/4 side depth)
    # Drawn as stacked V/pleat ridges between top & buried bottom board (x=6..21, y=6..12)
    draw.polygon([(6, 7), (21, 6), (21, 10), (16, 12), (7, 12)], fill=ochre[1])

    # 3 distinct thick accordion pleats with highlight ridges and deep fold creases
    # Fold 1 (upper pleat under top board)
    hline(img, 7, 15, 8, ochre[3])
    hline(img, 16, 20, 7, ochre[3])
    hline(img, 8, 14, 7, ochre[4])
    # Crease 1
    hline(img, 6, 15, 9, leather[0])
    hline(img, 16, 20, 8, leather[0])
    # Fold 2 (middle thick pleat)
    hline(img, 7, 16, 10, ochre[3])
    hline(img, 17, 20, 9, ochre[2])
    hline(img, 8, 13, 10, ochre[4])
    # Crease 2
    hline(img, 7, 16, 11, leather[0])
    hline(img, 17, 20, 10, leather[0])
    # Fold 3 (lowest pleat emerging from sand)
    hline(img, 8, 15, 12, ochre[2])
    hline(img, 16, 19, 11, ochre[1])

    # Left & right vertical accordion zigzag outline edges
    for y_pleat, x_off in [(7, 6), (8, 5), (9, 6), (10, 5), (11, 6), (12, 7)]:
        px(img, x_off, y_pleat, leather[0])
        if x_off == 5:
            px(img, 6, y_pleat, ochre[4])

    # Copper nozzle pointing uphill (top-right, x=21..30, y=2..8)
    # Tapered conical pipe angled up-right
    # Outline
    draw.polygon([(20, 5), (29, 1), (30, 2), (30, 4), (22, 9), (20, 8)], fill=copper[0])
    # Copper body shading (top-left lit, bottom-right shaded)
    hline(img, 21, 24, 5, copper[5])
    hline(img, 24, 27, 4, copper[5])
    hline(img, 26, 29, 3, copper[4])
    hline(img, 28, 29, 2, copper[6])
    px(img, 23, 4, copper[6])
    px(img, 25, 3, copper[6])
    # Midtone & underside shadow along tapered nozzle
    hline(img, 21, 24, 6, copper[4])
    hline(img, 24, 27, 5, copper[3])
    hline(img, 27, 29, 4, copper[2])
    hline(img, 21, 23, 7, copper[2])
    hline(img, 23, 25, 6, copper[2])
    px(img, 21, 8, copper[1])
    px(img, 30, 2, copper[1])
    px(img, 30, 3, copper[0])
    # Copper collar band joining bellows neck to nozzle (x=20..22, y=4..8)
    vline(img, 20, 4, 8, copper[0])
    vline(img, 21, 4, 8, copper[5])
    px(img, 21, 4, copper[6])
    px(img, 21, 7, copper[3])
    px(img, 21, 8, copper[1])
    vline(img, 22, 5, 8, copper[1])

    # Upper wooden handle (left, tilted slightly up from half-open bellows, x=1..6, y=3..6)
    draw.polygon([(1, 4), (6, 4), (6, 6), (1, 6)], fill=wood[0])
    hline(img, 2, 6, 4, wood[5])
    hline(img, 2, 6, 5, wood[3])
    px(img, 1, 4, wood[0])
    px(img, 1, 5, wood[0])

    # Upper bellows paddle / ochre leather-clad top plane (3/4 top plane clearly visible, y=2..7, x=6..20)
    # Broad rounded shield/teardrop tapering right into copper collar
    draw.polygon([(6, 3), (11, 1), (16, 2), (20, 4), (20, 6), (15, 7), (9, 7), (6, 6)], fill=leather[0])
    # Top ochre leather surface fill
    hline(img, 10, 15, 2, ochre[4])
    hline(img, 7, 17, 3, ochre[4])
    hline(img, 7, 19, 4, ochre[3])
    hline(img, 7, 19, 5, ochre[3])
    hline(img, 8, 16, 6, ochre[2])
    # Top-left bright ochre highlight on top plane
    hline(img, 10, 14, 2, ochre[5])
    hline(img, 7, 12, 3, ochre[5])
    px(img, 7, 4, ochre[4])
    # Center air-valve leather flap / dark vent hole on top plane
    px(img, 12, 4, leather[0])
    px(img, 13, 4, leather[1])
    px(img, 12, 3, ochre[5])
    # Copper tacks/studs around the upper bellows rim
    for rx, ry in [(8, 3), (11, 2), (15, 3), (18, 4), (15, 6), (10, 6)]:
        px(img, rx, ry, copper[6])

    # Sand drift lapping up slightly over the lower-front edge for buried integration
    hline(img, 4, 11, 13, sand[4])
    hline(img, 5, 9, 12, sand[5])
    hline(img, 13, 21, 13, sand[3])
    hline(img, 15, 19, 12, sand[4])
    px(img, 10, 12, sand[3])
    px(img, 22, 11, sand[4])
    px(img, 23, 10, sand[5])
    px(img, 24, 10, sand[4])
    px(img, 22, 12, sand[3])

    return img


def draw_oasis_melon_lantern():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = RAMP["soil"]
    brass = RAMP["yellow"]
    copper = RAMP["aka"]
    amber = RAMP["orange"]
    cream = RAMP["cream"]
    stem = RAMP["kuro"]
    moss = RAMP["moss"]

    # Ground contact shadow (y=26..30)
    draw.ellipse([5, 26, 26, 30], fill=soil[0])
    draw.ellipse([7, 27, 24, 29], fill=soil[1])
    # Warm amber bounce light in center of contact shadow
    hline(img, 12, 19, 28, amber[0])

    # Squat ribbed melon body dimensions: x=4..27 (width 24), y=8..26 (height 19)
    cx, cy = 15.5, 17.0
    rx, ry = 11.8, 9.2

    # Back-right / third brass foot peeking slightly behind right-center or back-left?
    # Let's place THREE clearly readable brass feet in 3/4 view:
    # 1) Front-left foot (x=6..10, y=25..29)
    # 2) Front-right foot (x=21..25, y=25..29)
    # 3) Center-front / offset third tripod foot (x=14..17, y=26..30) so all 3 tripod feet stand clearly!
    # Wait: if 3 feet are arranged in a tripod (front-left x=6..9 y=24..28, front-right x=22..25 y=24..28, front-center x=14..17 y=26..30),
    # all three feet are 100% distinct and unmistakable at 1x!

    # First draw the squat amber glass melon body + copper ribs
    for y in range(8, 27):
        for x in range(3, 29):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Add gentle melon lobe scalloping along horizontal profile
            angle = math.atan2(dy, dx)
            dist = dx * dx + dy * dy
            if dist <= 1.0:
                # Outline border
                dx_n = ((x - cx) / (rx - 1.15)) ** 2 + ((y - cy) / (ry - 1.15)) ** 2
                if dx_n > 1.0:
                    px(img, x, y, copper[0])
                else:
                    # Determine amber glow based on distance from warm inner flame center (14.5, 17.5)
                    g_dist = math.hypot((x - 14.2) / 9.0, (y - 16.8) / 7.2)
                    if g_dist < 0.28:
                        col = cream[6]
                    elif g_dist < 0.48:
                        col = brass[5]
                    elif g_dist < 0.68:
                        col = amber[5]
                    elif g_dist < 0.85:
                        col = amber[4]
                    elif g_dist < 1.02:
                        col = amber[3]
                    else:
                        col = amber[2]
                    # Top plane subtle glass reflection vs lower-right shade
                    if y < 12 and x < 16 and g_dist >= 0.48:
                        col = amber[5]
                    elif x > 22 and y > 20:
                        col = amber[1]
                    px(img, x, y, col)

    # Thick curved copper meridian ribs from top collar (y=9) down to bottom base ring (y=25)
    # Rib longitudinal positions (fractions across horizontal width at equator, curving inward at poles)
    rib_offsets = [-0.84, -0.46, -0.04, 0.42, 0.82]
    for ro in rib_offsets:
        for y in range(9, 26):
            ty = (y - cy) / ry
            if abs(ty) >= 0.96:
                continue
            half_w = rx * math.sqrt(max(0.0, 1.0 - ty * ty))
            rx_pos = int(round(cx + ro * half_w))
            # Each rib is 2px thick so it reads as a thick copper rib with light showing between ribs
            for ox in (0, 1):
                px_x = rx_pos + ox
                # Shade copper rib with 3/4 top-left lighting
                if ox == 0:
                    if y < 14 and ro < 0.5:
                        r_col = copper[6]
                    elif ro < 0.3:
                        r_col = copper[5]
                    else:
                        r_col = copper[3]
                else:
                    if y < 13 and ro < 0.1:
                        r_col = copper[4]
                    elif ro > 0.4 or y > 22:
                        r_col = copper[1]
                    else:
                        r_col = copper[2]
                # Keep inside outer outline
                if 4 <= px_x <= 27:
                    px(img, px_x, y, r_col)

    # Top plane rib convergence ring (3/4 top ellipse of copper rim around y=8..13, x=8..23)
    # Shows the 3/4 top plane of the melon lantern clearly
    draw.ellipse([8, 7, 23, 13], outline=copper[0])
    draw.ellipse([9, 8, 22, 12], outline=copper[4])
    hline(img, 10, 16, 8, copper[6])
    hline(img, 17, 21, 12, copper[2])

    # Bottom copper/brass base collar ring in 3/4 perspective (x=8..23, y=24..26)
    hline(img, 8, 23, 25, copper[0])
    hline(img, 9, 22, 24, copper[3])
    hline(img, 10, 15, 24, copper[5])
    hline(img, 10, 21, 26, copper[0])

    # Three sturdy brass feet standing beneath the lantern:
    # Foot 1: Left brass scroll/paw foot (x=5..9, y=24..28)
    draw.polygon([(6, 24), (9, 24), (9, 27), (7, 28), (5, 28), (5, 26)], fill=brass[0])
    px(img, 6, 25, brass[4])
    px(img, 7, 25, brass[5])
    px(img, 8, 25, brass[3])
    px(img, 6, 26, brass[5])
    px(img, 7, 26, brass[3])
    px(img, 6, 27, brass[4])
    px(img, 8, 26, brass[2])

    # Foot 2: Right brass scroll/paw foot (x=22..26, y=24..28)
    draw.polygon([(22, 24), (25, 24), (26, 26), (26, 28), (24, 28), (22, 27)], fill=brass[0])
    px(img, 23, 25, brass[4])
    px(img, 24, 25, brass[3])
    px(img, 23, 26, brass[3])
    px(img, 24, 26, brass[2])
    px(img, 25, 26, brass[2])
    px(img, 25, 27, brass[1])
    px(img, 24, 27, brass[2])

    # Foot 3: Front-center brass foot (x=14..17, y=25..29)
    draw.polygon([(14, 25), (17, 25), (17, 29), (14, 29)], fill=brass[0])
    px(img, 15, 25, brass[4])
    px(img, 16, 25, brass[3])
    px(img, 15, 26, brass[5])
    px(img, 16, 26, brass[3])
    px(img, 15, 27, brass[4])
    px(img, 16, 27, brass[2])
    px(img, 15, 28, brass[3])
    px(img, 16, 28, brass[1])

    # Dark stem-shaped cap sitting on top of the melon (x=9..22, y=2..12)
    # Scalloped dark iron/patinated calyx disk in 3/4 view (x=9..22, y=6..12)
    draw.ellipse([9, 6, 22, 11], fill=stem[0])
    draw.ellipse([10, 7, 21, 10], fill=stem[2])
    # Calyx leaf lobes radiating onto top of melon
    for lx, ly in [(9, 9), (11, 11), (15, 12), (19, 11), (22, 9)]:
        px(img, lx, ly, stem[0])
        px(img, lx, ly - 1, stem[2])
    # Top-left highlight on dark cap dome
    hline(img, 11, 16, 7, stem[4])
    hline(img, 12, 15, 8, stem[3])
    hline(img, 16, 20, 9, stem[1])
    hline(img, 13, 19, 10, stem[1])

    # Curved melon stem finial rising from center of cap (x=14..19, y=2..7)
    # Thick base of stem at (14..17, 5..7) curving right-up to tip at (18..19, 2..3)
    draw.polygon([(14, 7), (14, 4), (16, 2), (19, 2), (19, 4), (17, 4), (17, 7)], fill=stem[0])
    px(img, 15, 6, stem[3])
    px(img, 15, 5, stem[4])
    px(img, 15, 4, stem[4])
    px(img, 16, 3, stem[5])
    px(img, 17, 3, stem[4])
    px(img, 18, 3, stem[2])
    px(img, 16, 6, stem[2])
    px(img, 16, 5, stem[2])
    # Tiny subtle moss/patina fleck on dark melon stem cap
    px(img, 13, 8, moss[1])
    px(img, 17, 8, moss[0])

    return img


def draw_paddle(img, cx, cy, rx, ry, sand_ramp, thickness=2, carved_dots=True):
    """Draws a flat 3/4 top-down paddle-shaped carved sandstone slab with top/right thickness."""
    # Right/bottom 3D stone thickness extruded by +thickness in x
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + thickness + 2)):
            dx_back = (x - (cx + thickness)) / rx
            dy_back = (y - cy) / ry
            if dx_back * dx_back + dy_back * dy_back <= 1.0:
                dx_in = (x - (cx + thickness)) / (rx - 1.1)
                dy_in = (y - cy) / (ry - 1.1)
                if dx_in * dx_in + dy_in * dy_in > 1.0:
                    px(img, x, y, sand_ramp[0])
                else:
                    px(img, x, y, sand_ramp[2] if y < cy else sand_ramp[1])

    # Front flat carved sandstone paddle face
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            # Slight obovate cactus-paddle taper (narrower near bottom base)
            taper = 1.0 - max(0.0, (y - cy) / (ry * 3.2))
            eff_rx = rx * taper
            dx = (x - cx) / eff_rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dx_in = (x - cx) / max(1.0, eff_rx - 1.15)
                dy_in = (y - cy) / max(1.0, ry - 1.15)
                d2_in = dx_in * dx_in + dy_in * dy_in
                if d2_in > 1.0:
                    # Outer outline (top-left slightly lighter dark or darkest ramp[0])
                    px(img, x, y, sand_ramp[0])
                elif d2_in > 0.70:
                    # Beveled stone rim: bright top-left highlight, shaded bottom-right bevel
                    if (x - cx) + (y - cy) < -1.5:
                        px(img, x, y, sand_ramp[5])
                    elif (x - cx) + (y - cy) < 2.5:
                        px(img, x, y, sand_ramp[4])
                    else:
                        px(img, x, y, sand_ramp[2])
                else:
                    # Inner recessed carved panel
                    if (x - cx) + (y - cy) < 0:
                        px(img, x, y, sand_ramp[4])
                    else:
                        px(img, x, y, sand_ramp[3])

    # Carved sandstone cactus grooves / decorative desert notches & areole dimples
    if carved_dots:
        # Central vertical carved rib line
        vline(img, int(cx), int(cy - ry + 4), int(cy + ry - 3), sand_ramp[2])
        vline(img, int(cx + 1), int(cy - ry + 4), int(cy + ry - 3), sand_ramp[5])
        # Symmetrical carved cactus areole notches
        offsets = [(-3, -3), (3, -3), (-4, 1), (3, 1), (-2, -6), (2, -6)]
        for ox, oy in offsets:
            ax, ay = int(cx + ox), int(cy + oy)
            if abs(ox) < rx - 2 and abs(oy) < ry - 2:
                px(img, ax, ay, sand_ramp[1])
                px(img, ax, ay + 1, sand_ramp[5])


def draw_sandstone_cactus_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sandstone = RAMP["cream"]
    soil = RAMP["soil"]
    ochre = RAMP["yellow"]
    terracotta = RAMP["floorwood"]
    cha = RAMP["cha"]

    # Soft ground contact shadow beneath bench legs & slab (x=4..45, y=27..30)
    rect(img, 6, 28, 43, 29, soil[0])
    hline(img, 5, 44, 29, soil[0])
    hline(img, 8, 41, 30, soil[0])
    hline(img, 7, 42, 27, soil[1])

    # Two flat paddle-shaped sandstone backrests rising behind the low ochre bench
    # Left backrest paddle (centered around x=17, y=10, rx=7.2, ry=8.5)
    draw_paddle(img, 16.5, 10.5, 7.2, 8.5, sandstone, thickness=2, carved_dots=True)
    # Small decorative cactus notch in top-left rim of left paddle
    px(img, 11, 4, sandstone[0])
    px(img, 12, 5, sandstone[1])

    # Right backrest paddle (centered around x=33, y=10, rx=7.2, ry=8.5)
    draw_paddle(img, 32.5, 10.5, 7.2, 8.5, sandstone, thickness=2, carved_dots=True)
    # Small weathered notch in right paddle rim
    px(img, 38, 5, sandstone[0])
    px(img, 37, 6, sandstone[2])

    # Bench block legs underneath the low ochre seat (two sturdy carved pillar blocks)
    # Left leg (x=8..15, y=24..29)
    rect(img, 8, 24, 15, 29, terracotta[0])
    rect(img, 9, 25, 13, 28, ochre[2])
    vline(img, 9, 25, 28, ochre[3])
    vline(img, 14, 25, 28, terracotta[1])

    # Right leg (x=34..41, y=24..29)
    rect(img, 34, 24, 41, 29, terracotta[0])
    rect(img, 35, 25, 39, 28, ochre[2])
    vline(img, 35, 25, 28, ochre[3])
    vline(img, 40, 25, 28, terracotta[1])

    # Center recessed stretcher / shadow apron under bench slab (x=15..34, y=25..27)
    rect(img, 16, 25, 33, 26, terracotta[0])
    hline(img, 16, 33, 25, terracotta[1])

    # Low ochre bench seat in strict 3/4 top-down view:
    # Top plane: y=16..21 (6px deep flat seating surface, ~30% of bench height, angled slightly with 3/4 perspective)
    # Front face: y=22..25 (4px thick heavy carved ochre slab front)
    # Right side face: x=42..44 (3/4 thickness on right end)

    # Top plane of ochre bench (x=7..43, y=16..21)
    draw.polygon([(9, 16), (42, 16), (44, 18), (44, 21), (7, 21), (7, 18)], fill=terracotta[0])
    # Fill top plane with rich warm ochre
    draw.polygon([(10, 17), (41, 17), (43, 18), (43, 21), (8, 21), (8, 18)], fill=ochre[3])

    # Cast shadow from the two sandstone backrests onto the back of the ochre seat top plane (y=17..18)
    hline(img, 11, 23, 17, terracotta[2])
    hline(img, 12, 22, 18, ochre[2])
    hline(img, 27, 39, 17, terracotta[2])
    hline(img, 28, 38, 18, ochre[2])

    # Bright top-left sunlit ochre highlights along the front-left & exposed top plane of bench
    hline(img, 9, 42, 20, ochre[4])
    hline(img, 9, 36, 19, ochre[4])
    # Specular bevel edge between top plane and front face (y=21)
    hline(img, 8, 42, 21, ochre[5])
    hline(img, 38, 43, 21, ochre[4])

    # Subtle stone masonry seams & desert chisel texture on ochre seat top
    px(img, 24, 18, ochre[2])
    px(img, 24, 19, ochre[2])
    px(img, 24, 20, terracotta[2])
    px(img, 25, 19, ochre[5])
    px(img, 16, 20, ochre[5])
    px(img, 32, 19, ochre[3])

    # Front face of the low ochre bench (x=7..43, y=22..25)
    rect(img, 7, 22, 44, 25, terracotta[0])
    rect(img, 8, 22, 41, 24, ochre[2])
    # Front face top-left warm mid-highlight and lower edge shade
    hline(img, 8, 38, 22, ochre[3])
    hline(img, 8, 41, 24, terracotta[2])
    # Right thickness face of bench slab (x=42..43, y=18..24) shaded darker
    rect(img, 42, 19, 43, 24, terracotta[1])
    vline(img, 44, 18, 25, terracotta[0])
    vline(img, 41, 22, 24, terracotta[0])

    # Carved decorative groove / ochre relief band on front face of bench
    for bx in range(11, 39, 6):
        hline(img, bx, bx + 3, 23, terracotta[2])
        px(img, bx + 1, 23, terracotta[1])

    # Smaller carved sandstone paddle serving as the LEFT ARMREST (x=2..12, y=10..24)
    # Positioned at the left end of the bench seat, rising above the seat top plane in 3/4 view!
    # Cast shadow of left armrest onto the left side of the ochre bench seat
    rect(img, 9, 18, 13, 21, terracotta[2])
    vline(img, 13, 19, 20, ochre[2])
    rect(img, 9, 22, 12, 24, terracotta[1])

    # Draw smaller carved armrest paddle (cx=6.5, cy=16.5, rx=4.2, ry=6.2)
    draw_paddle(img, 6.5, 16.5, 4.3, 6.2, sandstone, thickness=2, carved_dots=False)

    # Custom crisp carved cactus motif on the smaller left armrest paddle so it reads unmistakably at 1x
    vline(img, 6, 13, 20, sandstone[2])
    vline(img, 7, 13, 20, sandstone[5])
    # Side carved ribs/dimples on small paddle
    px(img, 5, 14, sandstone[1])
    px(img, 5, 15, sandstone[5])
    px(img, 8, 15, sandstone[1])
    px(img, 8, 16, sandstone[4])
    px(img, 5, 18, sandstone[1])
    px(img, 5, 19, sandstone[4])
    # Clean joint where left armrest meets/anchors into the bench corner (y=22..24)
    hline(img, 4, 9, 23, sandstone[0])
    hline(img, 5, 8, 22, sandstone[2])

    # Extra crisp sandstone dust / warm ochre bounce pixel accents where backrests meet seat
    hline(img, 12, 21, 16, sandstone[0])
    hline(img, 28, 37, 16, sandstone[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sand-buried-copper-bellows": (draw_sand_buried_copper_bellows(), (32, 16)),
        "fa-oasis-melon-lantern": (draw_oasis_melon_lantern(), (32, 32)),
        "fa-sandstone-cactus-bench": (draw_sandstone_cactus_bench(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()