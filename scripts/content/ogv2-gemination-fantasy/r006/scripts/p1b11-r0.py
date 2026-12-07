import sys
import os
import math
from PIL import Image

PALETTE_DICT = {
    "ink":["#1a1226","#2b203f","#3d2f52"],
    "concrete":["#3a3452","#544c68","#706a80","#908a94","#b0aaa6","#cdc8ba","#e6e2d0"],
    "pavement":["#2a2640","#403a56","#5a546c","#767084","#948e98","#b2aca8","#cec8bc"],
    "asphalt":["#1c1a2c","#2a2838","#3a3848","#4c4a5a","#615f6e","#787684"],
    "steel":["#1c1c2c","#30303f","#484a58","#646874","#848a92","#a8aeb0","#cdd2d0"],
    "tile":["#1e2440","#2c3858","#3e5070","#546a88","#7088a0","#92a8b8","#b8c8d0"],
    "glass":["#0e1630","#162a4a","#224868","#346a86","#5490a8","#86b8c8","#c4e0e4"],
    "white":["#6e6a84","#9490a4","#b4b0be","#d0ccd4","#e4e0e2","#f2eeea","#fcfaf4"],
    "coolwhite":["#5c6480","#8088a0","#a4acbe","#c4cad6","#dde2e8","#eef2f2"],
    "cream":["#5e4f5c","#857466","#ab9a78","#cdbd92","#e4d6a8","#f2e8c4","#faf3dc"],
    "kinari":["#6e5a6a","#94808a","#b8a49e","#d6c4b4","#ecd6c6","#f6ead8"],
    "stone":["#2b203f","#4a3a52","#6d6363","#928484","#aa9a94","#c4b8ac","#dcd4c4"],
    "flagstone":["#2a2a30","#44443e","#605f52","#7e7c68","#9c9a82","#bab8a0"],
    "wood":["#1e1420","#33202a","#4a2e2c","#633f2e","#7e5536","#9b6f44","#b88c5c"],
    "cedar":["#3b2634","#5a3b38","#7a543e","#9a7048","#b88e5c","#d2ac78","#e6c898"],
    "darkwood":["#140c14","#22141c","#331e22","#462a28","#5c3a30","#744e3c"],
    "floorwood":["#3c1e24","#5c3020","#804818","#a4662c","#c48a48","#dcb070"],
    "rooftile":["#2b203f","#562945","#7a3440","#a04a38","#c67832","#e0a04c","#ecdb95"],
    "brick":["#2e1830","#4a2236","#6b2c2b","#893437","#a8503e","#c47452","#dc9c74"],
    "soil":["#2a1a24","#44282a","#604034","#7e5c44","#9c7a5a","#b89a78"],
    "straw":["#3c3020","#5f5230","#857644","#aa9c5c","#cabe7c","#e4dca4"],
    "foliage":["#0e2024","#163428","#204c2c","#2f6a36","#4b8c3c","#73b83e","#a4d468"],
    "moss":["#232a1c","#3a4526","#566432","#768644","#98a85e","#bcc884"],
    "red":["#3a1030","#641a30","#8e2a30","#b84434","#d86a44","#ee9a6a"],
    "orange":["#4a2028","#783420","#a85420","#d07a2c","#e8a448","#f6cc7c"],
    "yellow":["#4a3020","#7a5420","#aa8024","#d4ac38","#ecd060","#f8eca0"],
    "green":["#0e2a2c","#164838","#247048","#3c9858","#68bc74","#a0dca0"],
    "blue":["#101a40","#1c3068","#2c4c90","#4470b0","#6c98cc","#a0c0e0"],
    "navy":["#0e1030","#181c4c","#262e6c","#3a468c","#5a68a8","#8690c4"],
    "teal":["#0c2a34","#144a50","#20706c","#3c9888","#6cbca0","#a4dcc0"],
    "pink":["#3c1c38","#6a3050","#984c6a","#c47088","#e09aa8","#f4c8cc"],
    "maple":["#2c1024","#4c1428","#701c2c","#942c30","#b44c3c","#d07850"],
    "lawn":["#163428","#2f6a36","#3d7b39","#4b8c3c","#5c9c3d","#73b83e"],
    "earth":["#604034","#7e5c44","#8d6b4f","#9c7a5a","#a98866","#b89a78"],
    "tarmac":["#2a2838","#3a3848","#434151","#4c4a5a","#565464","#615f6e"],
    "lane":["#6f6a7c","#7c7786","#85808d","#8d8894","#969199","#a09ba1"],
    "kawara":["#1b1a33","#2a2c4a","#3b4263","#51597c","#6a7592","#8a94a8","#adb3ba","#d2d2cc"],
    "ibushi":["#1f1c2e","#302e42","#464558","#5f5f70","#7c7d88","#9c9ca0","#bdbcb6","#dcd9cc"],
    "kuro":["#14121f","#201e30","#2f2e42","#414257","#575a6c","#727685","#949aa2","#b9bdbc"],
    "cha":["#24142a","#3d1f30","#5a2e33","#77423a","#95593f","#b47a4c","#d0a068","#e8c890"],
    "midori":["#12222c","#1c3638","#2a4e48","#3d6a5a","#588868","#7ea67e","#a8c49a","#d0dcb8"],
    "aka":["#2b1430","#4a1c34","#6e2a36","#8e3c38","#ac5640","#c87850","#e0a070","#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_DICT.items()}
VALID_RGBS = set()
for ramp in PAL.values():
    for c in ramp:
        VALID_RGBS.add(c[:3])

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)

def validate_and_save(img, path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y}) in {path}")
    img.save(path, "PNG")


def draw_forge_flywheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    wd = PAL["wood"]
    ku = PAL["kuro"]
    ink = PAL["ink"]
    yw = PAL["yellow"]

    # Ground contact shadow
    for y in range(26, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 14.0
            dy = (y - 28.0) / 2.8
            if dx*dx + dy*dy <= 1.0:
                set_px(img, x, y, ink[0] if dx*dx + dy*dy < 0.65 else ink[1])

    # Back oak chock beam (behind back wheel)
    fill_rect(img, 4, 17, 27, 22, wd[0])
    fill_rect(img, 5, 18, 26, 19, wd[4])
    fill_rect(img, 5, 20, 26, 21, wd[2])

    def render_wheel(cx, cy, rx, ry, is_front):
        # 3D rim depth offset (+2x, +1y) for heavy iron thickness
        for y in range(32):
            for x in range(32):
                for ox, oy in ((2, 1), (1, 1), (2, 0), (1, 0), (0, 1)):
                    dx = (x - (cx + ox)) / rx
                    dy = (y - (cy + oy)) / ry
                    d = math.sqrt(dx*dx + dy*dy)
                    if 0.66 <= d <= 1.02:
                        if d >= 0.90 or ox == 2 or oy == 1:
                            set_px(img, x, y, st[0] if is_front else ku[0])
                        else:
                            set_px(img, x, y, st[1] if is_front else ku[1])

        # Wheel face (rim, 3 broad spokes, hub)
        angles = [math.radians(-90), math.radians(30), math.radians(150)]
        for y in range(32):
            for x in range(32):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d = math.sqrt(dx*dx + dy*dy)

                in_rim = (0.66 <= d <= 1.0)
                in_hub = (d <= 0.30)
                in_spoke = False
                spoke_edge = False

                if 0.25 < d < 0.72:
                    ang = math.atan2(y - cy, x - cx)
                    for sa in angles:
                        diff = (ang - sa + math.pi) % (2 * math.pi) - math.pi
                        perp = abs(math.sin(diff)) * d * rx
                        if math.cos(diff) > 0 and perp <= 2.35:
                            in_spoke = True
                            if perp > 1.35:
                                spoke_edge = True

                if in_rim or in_hub or in_spoke:
                    if is_front:
                        if d > 0.90:
                            c = st[0]
                        elif in_rim and d < 0.75:
                            c = st[0] if (dx + dy < 0) else st[2]
                        elif in_rim:
                            # Broad top-left rim bevel & specular highlight
                            if dy < -0.55 and dx < 0.35:
                                c = st[5] if (dx < -0.15 and dy < -0.72) else st[4]
                            elif dx + dy < -0.2:
                                c = st[4]
                            elif dx + dy < 0.45:
                                c = st[3]
                            else:
                                c = st[2]
                        elif in_hub:
                            if d > 0.23:
                                c = st[0]
                            elif d < 0.11:
                                c = st[1]
                            else:
                                c = st[5] if (dx + dy < -0.1) else st[3]
                        else:
                            if spoke_edge:
                                c = st[0]
                            else:
                                c = st[4] if (dx + dy < 0) else st[3]
                    else:
                        # Back wheel slightly darker ramp so separation reads clearly
                        if d > 0.90:
                            c = ku[0]
                        elif in_rim and d < 0.75:
                            c = ku[0]
                        elif in_rim:
                            if dy < -0.55 and dx < 0.35:
                                c = st[4]
                            elif dx + dy < 0.1:
                                c = ku[4]
                            else:
                                c = ku[2]
                        elif in_hub:
                            c = ku[1] if d > 0.20 else ku[3]
                        else:
                            c = ku[0] if spoke_edge else ku[2]
                    set_px(img, x, y, c)

    # Back flywheel (top-right shifted so clear gap between upper rims)
    render_wheel(18.5, 11.5, 9.5, 9.5, is_front=False)

    # Heavy iron axle and brass journal connecting wheels
    fill_rect(img, 12, 11, 19, 15, st[0])
    fill_rect(img, 13, 12, 18, 13, st[4])
    fill_rect(img, 13, 14, 18, 14, st[2])

    # Front flywheel (bottom-left shifted, showing 3 clear broad spokes)
    render_wheel(12.5, 14.5, 9.8, 9.8, is_front=True)

    # Protruding front axle cap + brass bearing ring
    fill_rect(img, 10, 13, 13, 16, st[0])
    fill_rect(img, 11, 14, 12, 15, yw[3])
    set_px(img, 11, 14, yw[4])

    # Front oak chock cradle (3/4 top-down timber frame holding wheels upright)
    # Left & right vertical chock blocks
    for bx0, bx1 in ((3, 8), (21, 26)):
        fill_rect(img, bx0, 19, bx1, 27, wd[0])
        # Top plane of chock post
        fill_rect(img, bx0 + 1, 20, bx1 - 1, 22, wd[5])
        fill_rect(img, bx0 + 1, 20, bx1 - 2, 20, wd[6])
        # Front face of chock post
        fill_rect(img, bx0 + 1, 23, bx1 - 1, 26, wd[3])
        fill_rect(img, bx0 + 1, 25, bx1 - 1, 26, wd[2])

    # Main front horizontal oak tie-beam across bottom
    fill_rect(img, 2, 22, 28, 28, wd[0])
    # Top plane of beam (25-40% height)
    fill_rect(img, 3, 23, 27, 24, wd[5])
    for x in range(4, 26, 4):
        set_px(img, x, 23, wd[6])
        set_px(img, x + 1, 24, wd[4])
    # Front face of beam with wood grain & iron bolts
    fill_rect(img, 3, 25, 27, 27, wd[3])
    fill_rect(img, 3, 27, 27, 27, wd[1])
    for x in range(5, 26, 5):
        set_px(img, x, 26, wd[2])
        set_px(img, x + 1, 26, wd[2])

    # Iron bolts clamping the oak chocks
    for bx in (5, 24):
        fill_rect(img, bx, 25, bx + 1, 26, st[1])
        set_px(img, bx, 25, st[5])

    return img


def draw_chain_heap():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kw = PAL["kawara"]
    ku = PAL["kuro"]
    ink = PAL["ink"]

    # Low wide contact shadow under heap
    for y in range(6, 15):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.8
            dy = (y - 10.8) / 4.2
            if dx*dx + dy*dy <= 1.0:
                set_px(img, x, y, ink[0] if dx*dx + dy*dy < 0.75 else ink[1])

    def draw_oval_link(cx, cy, rx, ry, tilt, hole_rx, hole_ry, z_boost=0):
        ca = math.cos(tilt)
        sa = math.sin(tilt)
        # Draw 1px drop thickness first
        for y in range(16):
            for x in range(32):
                dx = (x - cx) * ca + (y - (cy + 1.0)) * sa
                dy = -(x - cx) * sa + (y - (cy + 1.0)) * ca
                do = math.sqrt((dx / rx)**2 + (dy / ry)**2)
                di = math.sqrt((dx / hole_rx)**2 + (dy / hole_ry)**2)
                if do <= 1.05 and di >= 0.88:
                    set_px(img, x, y, kw[0])

        # Draw main link body with cylindrical top-left lighting
        for y in range(16):
            for x in range(32):
                dx = (x - cx) * ca + (y - cy) * sa
                dy = -(x - cx) * sa + (y - cy) * ca
                do = math.sqrt((dx / rx)**2 + (dy / ry)**2)
                di = math.sqrt((dx / hole_rx)**2 + (dy / hole_ry)**2)
                if do <= 1.05 and di >= 0.88:
                    if do >= 0.86 or di <= 1.12:
                        c = kw[0]
                    else:
                        # Normal on torus tube cross-section
                        mid_r = 0.5 * (1.0 + (hole_rx / rx))
                        tube_pos = (do - mid_r) / (1.0 - mid_r)
                        light = -(dx / rx) * 0.45 - (dy / ry) * 0.65 - tube_pos * 0.25
                        idx = 2 + z_boost
                        if light > 0.38:
                            idx = min(6, 4 + z_boost)
                        elif light > 0.12:
                            idx = min(5, 3 + z_boost)
                        elif light < -0.25:
                            idx = 1
                        c = kw[idx]
                    set_px(img, x, y, c)

    # Back-row oversized blue-black links forming the base of the low heap
    draw_oval_link(6.5, 6.2, 5.2, 2.8, -0.15, 2.1, 1.0, z_boost=0)
    draw_oval_link(25.0, 6.5, 5.2, 2.8, 0.18, 2.1, 1.0, z_boost=0)
    draw_oval_link(15.5, 5.5, 5.5, 2.7, 0.0, 2.2, 0.9, z_boost=0)

    # Side heavy lugs at heap ends
    draw_oval_link(4.5, 9.8, 3.8, 2.5, 0.25, 1.3, 0.8, z_boost=0)
    draw_oval_link(27.2, 9.8, 3.8, 2.5, -0.25, 1.3, 0.8, z_boost=0)

    # Front left link with wide clear opening #1
    draw_oval_link(10.5, 10.5, 6.2, 3.6, 0.06, 2.7, 1.35, z_boost=1)

    # Front right link with wide clear opening #2 (interlocked with left link)
    draw_oval_link(21.0, 10.5, 6.2, 3.6, -0.06, 2.7, 1.35, z_boost=1)

    # Over-under interlock weaving between front links at x=15..17
    fill_rect(img, 14, 8, 17, 10, kw[0])
    fill_rect(img, 14, 9, 16, 9, kw[4])
    set_px(img, 15, 8, kw[5])

    # Explicitly carve out the two clear interlocked openings along the front
    # so the dark inner floor/shadow inside both front links is 100% unmistakable at 1x
    for ox, oy in ((9, 10), (10, 10), (11, 10), (9, 11), (10, 11), (11, 11),
                   (20, 10), (21, 10), (22, 10), (20, 11), (21, 11), (22, 11)):
        set_px(img, ox, oy, ink[0])
    # Inner bottom rim highlight below each opening
    for ox in (9, 10, 11, 20, 21, 22):
        set_px(img, ox, 12, kw[3])
        set_px(img, ox, 9, kw[0])

    # Top oval link tipped up proudly on top of the heap (centered ~x=15.5, y=5.2)
    draw_oval_link(15.5, 5.2, 5.6, 3.5, -0.22, 2.2, 1.25, z_boost=2)
    # Clear dark hole inside the tipped top link
    for ox, oy in ((15, 5), (16, 5), (15, 6)):
        set_px(img, ox, oy, ku[0])
    # Crisp specular highlights on the tipped-up top link
    set_px(img, 12, 3, kw[6])
    set_px(img, 13, 3, kw[6])
    set_px(img, 14, 2, kw[5])
    set_px(img, 11, 4, kw[5])

    return img


def draw_punch_press():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tl = PAL["tile"]
    bl = PAL["blue"]
    st = PAL["steel"]
    ink = PAL["ink"]
    yw = PAL["yellow"]

    # Contact shadow under heavy press base
    for y in range(26, 31):
        for x in range(3, 29):
            dx = (x - 16.0) / 13.0
            dy = (y - 28.2) / 2.6
            if dx*dx + dy*dy <= 1.0:
                set_px(img, x, y, ink[0] if dx*dx + dy*dy < 0.7 else ink[1])

    # 1. Projecting Lower Jaw & Base Platen (3/4 top-down view)
    # Base footprint: x=5..26, y=19..29
    fill_rect(img, 5, 19, 26, 28, tl[0])
    # Top plane of lower jaw/bed (y=20..24, clearly visible top surface)
    fill_rect(img, 6, 20, 25, 24, tl[3])
    fill_rect(img, 6, 20, 24, 21, tl[4])
    fill_rect(img, 7, 20, 18, 20, tl[5])
    # Front face of lower jaw (y=25..27)
    fill_rect(img, 6, 25, 25, 27, tl[2])
    fill_rect(img, 6, 27, 25, 27, tl[1])
    # Right side shaded plane of base
    fill_rect(img, 24, 21, 25, 27, tl[1])

    # Projecting front bolster tongue (x=9..21, y=21..29)
    fill_rect(img, 9, 21, 21, 29, tl[0])
    fill_rect(img, 10, 21, 20, 25, tl[4])
    fill_rect(img, 10, 21, 19, 22, tl[5])
    fill_rect(img, 10, 26, 20, 28, tl[2])
    fill_rect(img, 10, 28, 20, 28, tl[1])

    # Machined steel die plate & clear round die hole on projecting lower jaw
    # Die bolster ring centered at (15, 23)
    for y in range(20, 27):
        for x in range(11, 20):
            dx = (x - 15.0) / 3.8
            dy = (y - 23.0) / 2.4
            d = math.sqrt(dx*dx + dy*dy)
            if d <= 1.0:
                if d > 0.78:
                    set_px(img, x, y, st[0])
                elif d > 0.48:
                    set_px(img, x, y, st[5] if (dx + dy < 0) else st[3])
                else:
                    # Deep round die hole!
                    set_px(img, x, y, ink[0] if dy < 0.1 else st[0])

    # Ensure the round die hole is super crisp at 1x
    fill_rect(img, 14, 22, 16, 24, ink[0])
    set_px(img, 15, 24, st[1])
    set_px(img, 13, 22, st[5])
    set_px(img, 14, 21, st[5])

    # 2. Blue Iron C-Frame Spine (left/back heavy column arching over the bed)
    # Column sits on left-rear (x=5..13, y=6..23), throat opens to the right
    fill_rect(img, 5, 7, 13, 23, tl[0])
    # Top/left illuminated face of C-frame spine
    fill_rect(img, 6, 8, 10, 22, bl[3])
    fill_rect(img, 6, 8, 7, 21, bl[4])
    # Side web & recessed cast-iron panel inside C-frame
    fill_rect(img, 8, 11, 11, 20, tl[1])
    fill_rect(img, 9, 12, 11, 19, tl[2])
    # Inner throat wall around y=14..20 (C-gap visible to the right of x=12)
    fill_rect(img, 12, 13, 13, 20, tl[0])

    # Upper overhanging head of the C-frame (arches from x=5 to x=19 at y=6..14)
    fill_rect(img, 5, 6, 19, 13, tl[0])
    # Top 3/4 plane of the C-frame head (y=7..9)
    fill_rect(img, 6, 7, 18, 9, bl[4])
    fill_rect(img, 6, 7, 16, 7, bl[5])
    # Front face of the C-frame head (y=10..12)
    fill_rect(img, 6, 10, 18, 12, bl[2])
    fill_rect(img, 12, 10, 18, 13, bl[2])
    fill_rect(img, 13, 13, 18, 13, tl[0])

    # 3. Vertical Punch Ram & Guide Boss above the round die hole (centered at x=15)
    # Guide sleeve boss on front of C-frame head (x=12..18, y=9..16)
    fill_rect(img, 12, 9, 18, 16, tl[0])
    fill_rect(img, 13, 10, 17, 11, bl[4])
    fill_rect(img, 13, 12, 17, 15, bl[3])
    fill_rect(img, 16, 12, 17, 15, bl[1])
    # Brass collar bushing at top of boss
    fill_rect(img, 13, 7, 17, 8, yw[3])
    set_px(img, 14, 7, yw[5])

    # Vertical steel punch shaft descending from head toward die hole (y=16..20)
    fill_rect(img, 13, 16, 17, 19, st[0])
    fill_rect(img, 14, 16, 14, 19, st[5])
    fill_rect(img, 15, 16, 15, 19, st[4])
    fill_rect(img, 16, 16, 16, 19, st[2])
    # Tapered punch tip at y=20 just above die hole at y=22 (1px air gap shows poised punch)
    fill_rect(img, 14, 20, 16, 20, st[0])
    set_px(img, 15, 20, st[4])

    # Vertical screw spindle above head (x=13..17, y=3..6)
    fill_rect(img, 13, 3, 17, 6, st[0])
    for sy in range(3, 7):
        c_l = st[5] if sy % 2 == 0 else st[3]
        c_m = st[4] if sy % 2 == 0 else st[2]
        set_px(img, 14, sy, c_l)
        set_px(img, 15, sy, c_m)
        set_px(img, 16, sy, st[1])

    # 4. Crossbar with Heavy Ball Ends at top (spanning from (4,6) to (26,4))
    # Draw iron crossbar arm first
    for t in range(25):
        bx = 4 + (22 * t) / 24.0
        by = 6.0 - (2.0 * t) / 24.0
        ix, iy = int(round(bx)), int(round(by))
        fill_rect(img, ix - 1, iy - 1, ix + 1, iy + 2, st[0])
    for t in range(25):
        bx = 4 + (22 * t) / 24.0
        by = 6.0 - (2.0 * t) / 24.0
        ix, iy = int(round(bx)), int(round(by))
        set_px(img, ix, iy, st[5])
        set_px(img, ix, iy + 1, st[3])

    # Central crossbar hub sitting at (15, 5)
    fill_rect(img, 12, 3, 18, 7, st[0])
    fill_rect(img, 13, 4, 17, 5, st[4])
    fill_rect(img, 13, 6, 17, 6, st[2])
    set_px(img, 14, 4, st[6])

    # Heavy spherical ball ends at left (4, 6) and right (26, 4)
    for bcx, bcy, r in ((4.2, 6.2, 3.6), (26.0, 4.2, 3.6)):
        for y in range(0, 12):
            for x in range(0, 32):
                dx = (x - bcx) / r
                dy = (y - bcy) / r
                d = math.sqrt(dx*dx + dy*dy)
                if d <= 1.0:
                    if d >= 0.78:
                        c = st[0]
                    else:
                        light = -dx * 0.6 - dy * 0.65
                        if light > 0.35:
                            c = st[6]
                        elif light > 0.08:
                            c = st[5]
                        elif light > -0.22:
                            c = st[4]
                        elif light > -0.48:
                            c = st[2]
                        else:
                            c = st[1]
                    set_px(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-forge-flywheel": draw_forge_flywheel(),
        "fa-chain-heap": draw_chain_heap(),
        "fa-punch-press": draw_punch_press(),
    }

    for name, img in sprites.items():
        validate_and_save(img, os.path.join(out_dir, f"{name}.png"))

if __name__ == "__main__":
    main()