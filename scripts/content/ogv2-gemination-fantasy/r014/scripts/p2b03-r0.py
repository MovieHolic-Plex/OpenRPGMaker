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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def vline(img, x, y0, y1, col):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height, y1 + 1)):
            img.putpixel((x, y), col)


def draw_shanty_seat():
    """fa-ice-fishing-shanty-seat: 32x32 px.
    Square blue tackle box stool, thick red wool seat pad on top, wide pull-out bait drawer in front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    b = PAL["blue"]
    r = PAL["red"]
    s = PAL["steel"]
    asph = PAL["asphalt"]
    g = PAL["green"]
    y = PAL["yellow"]
    o = PAL["orange"]
    w = PAL["wood"]

    # Soft opaque contact shadow on ground
    hline(img, 5, 27, 29, asph[2])
    hline(img, 3, 28, 30, asph[1])
    hline(img, 6, 26, 31, asph[2])
    px(img, 28, 28, asph[2])
    px(img, 29, 29, asph[2])

    # Main square blue tackle box body (x: 4..27, y: 10..27)
    rect(img, 4, 11, 27, 27, b[2])

    # Box blue top rim visible around red wool pad (y: 9..13)
    rect(img, 4, 9, 27, 13, b[4])
    hline(img, 5, 26, 9, b[0])
    px(img, 4, 10, b[0])
    px(img, 27, 10, b[0])

    # Box front face shading & paneling (y: 14..27)
    # Top bevel highlight of box front
    hline(img, 5, 26, 13, b[0])
    hline(img, 5, 25, 14, b[4])
    # Left lit vertical edge, right shaded edge
    vline(img, 4, 11, 26, b[0])
    vline(img, 5, 14, 25, b[3])
    vline(img, 26, 14, 26, b[1])
    vline(img, 27, 11, 26, b[0])
    # Bottom outline & corner rubber/steel feet
    hline(img, 5, 26, 27, b[0])
    rect(img, 5, 27, 7, 28, s[1])
    px(img, 6, 27, s[3])
    rect(img, 24, 27, 26, 28, s[0])
    px(img, 25, 27, s[2])

    # Side carry handles / latches on left and right sides of box
    rect(img, 3, 15, 4, 19, s[1])
    px(img, 3, 16, s[4])
    px(img, 3, 17, s[3])
    rect(img, 27, 15, 28, 19, s[0])
    px(img, 28, 16, s[2])
    px(img, 28, 17, s[1])

    # Upper tackle box seam & steel corner clasps (y: 14..17)
    rect(img, 6, 14, 8, 16, s[1])
    px(img, 7, 14, s[5])
    px(img, 7, 15, s[3])
    rect(img, 23, 14, 25, 16, s[0])
    px(img, 24, 14, s[4])
    px(img, 24, 15, s[2])

    # Thick Red Wool Seat Pad on top (3/4 top-down: top plane y: 3..10, front thickness y: 11..13)
    # Outline in red[0]
    hline(img, 7, 24, 2, r[0])
    hline(img, 6, 25, 3, r[0])
    rect(img, 5, 4, 26, 12, r[0])
    hline(img, 6, 25, 13, r[0])

    # Wool pad top plane (y: 3..10) - lit from top-left
    rect(img, 7, 3, 24, 9, r[3])
    rect(img, 6, 4, 25, 9, r[3])
    # Top-left bright wool highlight
    hline(img, 7, 22, 3, r[4])
    hline(img, 6, 18, 4, r[4])
    px(img, 8, 3, r[5])
    px(img, 9, 3, r[5])
    px(img, 7, 4, r[5])
    # Woven wool texture & quilted tuft buttons on top plane
    for wx in range(8, 24, 2):
        px(img, wx, 5, r[4])
        px(img, wx + 1, 7, r[2])
    # 4 quilted dimples on cushion top
    for tx, ty in [(10, 5), (21, 5), (10, 8), (21, 8)]:
        px(img, tx, ty, r[1])
        px(img, tx + 1, ty, r[4])
    # Right side slight roll-off shadow on top plane
    vline(img, 25, 4, 9, r[2])
    hline(img, 7, 24, 10, r[4])  # front rounded bolster crest
    px(img, 24, 10, r[2])
    px(img, 25, 10, r[1])

    # Thick front vertical face of wool cushion (y: 11..12)
    hline(img, 6, 25, 11, r[2])
    hline(img, 6, 25, 12, r[1])
    # Knit ribbing vertical stitches along thick front edge
    for kx in range(7, 25, 2):
        px(img, kx, 11, r[3])
    px(img, 24, 11, r[1])
    px(img, 25, 11, r[1])

    # Dark cavity opening inside tackle box where drawer pulls out (x: 6..25, y: 17..23)
    rect(img, 6, 17, 25, 23, b[0])
    hline(img, 6, 25, 16, b[1])

    # Wide Pull-Out Bait Drawer jutting forward (3/4 projection: x: 5..26, y: 18..29)
    # Drawer side rails receding into box
    vline(img, 6, 18, 21, s[2])
    vline(img, 25, 18, 21, s[0])

    # Exposed open top plane of pull-out bait drawer (x: 6..25, y: 18..22) showing compartments & lures!
    rect(img, 6, 18, 25, 22, w[1])  # dark tray interior floor
    # Wood/plastic tray dividers (3 compartments across)
    vline(img, 12, 18, 22, s[3])
    vline(img, 19, 18, 22, s[3])
    hline(img, 6, 25, 18, s[2])

    # Left compartment: colorful jig lures (bright green & yellow)
    rect(img, 7, 19, 11, 21, b[1])
    px(img, 8, 19, g[4])
    px(img, 9, 20, g[5])
    px(img, 10, 20, y[4])
    px(img, 8, 21, y[3])

    # Center compartment: red/white bobbers & waxworm bait
    rect(img, 13, 19, 18, 21, w[2])
    px(img, 14, 19, r[4])
    px(img, 15, 19, PAL["white"][6])
    px(img, 16, 20, o[4])
    px(img, 17, 20, o[5])
    px(img, 14, 21, o[3])
    px(img, 16, 21, r[3])

    # Right compartment: shiny brass spoons & ice hooks
    rect(img, 20, 19, 24, 21, b[1])
    px(img, 21, 19, y[5])
    px(img, 22, 20, y[4])
    px(img, 23, 19, s[6])
    px(img, 21, 21, s[5])
    px(img, 23, 21, y[3])

    # Drawer front face (wide blue face pulled forward: x: 5..26, y: 22..28)
    rect(img, 5, 22, 26, 28, b[0])  # outer dark blue outline
    rect(img, 6, 23, 25, 27, b[3])  # drawer front main blue
    hline(img, 6, 24, 22, b[5])     # bright top lip of drawer front catching top-left light
    px(img, 5, 22, b[0])
    px(img, 25, 22, b[3])
    hline(img, 6, 25, 23, b[4])
    hline(img, 6, 25, 27, b[1])     # bottom shadow of drawer front
    vline(img, 25, 23, 27, b[1])    # right shadow of drawer front
    vline(img, 6, 23, 26, b[4])     # left highlight

    # Wide steel pull handle centered on bait drawer front (x: 11..20, y: 24..26)
    rect(img, 11, 24, 20, 26, s[0])
    hline(img, 12, 19, 24, s[5])
    px(img, 12, 24, s[6])
    px(img, 12, 25, s[3])
    px(img, 19, 25, s[2])
    rect(img, 13, 25, 18, 26, b[1])  # shadow under handle grip bar

    return img


def draw_sap_bucket_maple():
    """fa-sap-bucket-maple: 48x48 px.
    Short leafless maple forks into thick snow-lined limbs, blue pail resting at roots beneath spout in amber trunk.
    """
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    fw = PAL["floorwood"]  # rich amber trunk ramp!
    wd = PAL["wood"]       # deep bark crevices
    cw = PAL["coolwhite"]  # snow ramp
    wh = PAL["white"]      # bright snow highlights
    bl = PAL["blue"]       # blue sap pail
    st = PAL["steel"]      # metal spile spout & bucket rim/bail
    asph = PAL["asphalt"]  # ground contact shadow
    gl = PAL["glass"]      # sap droplet / sheen

    # 1. Ground snow patch & soft opaque contact shadow under roots and pail (y: 38..46)
    for y in range(39, 46):
        half_w = int(19 - abs(y - 42) * 2.2)
        hline(img, 23 - half_w, 25 + half_w, y, asph[2])
    hline(img, 10, 39, 43, asph[1])
    hline(img, 12, 38, 44, asph[1])
    # Snow patches nestled between roots on the ground
    rect(img, 8, 39, 15, 42, cw[3])
    hline(img, 9, 14, 39, wh[6])
    hline(img, 8, 15, 42, cw[1])
    rect(img, 17, 42, 24, 44, cw[2])
    hline(img, 18, 23, 42, cw[4])

    # Helper to stamp circular/oval bark cross-sections with 3/4 top-left amber lighting & dark bark outline
    def draw_limb_disk(cx, cy, rx, ry, is_snow_topped=False):
        x0, x1 = int(cx - rx - 1), int(cx + rx + 1)
        y0, y1 = int(cy - ry - 1), int(cy + ry + 1)
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                dx = (xx - cx) / max(0.5, rx)
                dy = (yy - cy) / max(0.5, ry)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Edge outline
                    if d2 >= 0.72:
                        col = fw[0]
                    else:
                        # Lighting from top-left (-0.5, -0.6)
                        lit = -dx * 0.55 - dy * 0.55
                        if lit > 0.32:
                            col = fw[5]
                        elif lit > 0.06:
                            col = fw[4]
                        elif lit > -0.22:
                            col = fw[3]
                        elif lit > -0.48:
                            col = fw[2]
                        else:
                            col = fw[1]
                    px(img, xx, yy, col)

    def draw_branch_seg(x0, y0, r0, x1, y1, r1, steps=20):
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rr = r0 + (r1 - r0) * t
            draw_limb_disk(cx, cy, rr, rr * 0.92)

    # 2. Spreading Maple Roots (y: 35..44)
    # Far-left root
    draw_branch_seg(19, 36, 4.2, 8, 41, 1.8, 16)
    # Front-left root
    draw_branch_seg(20, 37, 4.0, 14, 44, 2.0, 14)
    # Center-front root tucking beside pail
    draw_branch_seg(23, 37, 4.0, 22, 44, 2.1, 14)
    # Right root wrapping behind/under pail
    draw_branch_seg(26, 36, 4.0, 38, 41, 1.8, 16)

    # 3. Short Thick Amber Maple Trunk (center x ~22, y: 20..38, radius ~6.5)
    draw_branch_seg(22, 37, 6.8, 22, 29, 6.0, 14)
    draw_branch_seg(22, 29, 6.0, 21.5, 21, 6.4, 14)

    # 4. Forking Thick Leafless Limbs (3/4 top-down crown depth: back branches & front branches)
    # Left primary thick limb forking outward and up
    draw_branch_seg(19, 21, 5.2, 11, 14, 3.8, 18)
    draw_branch_seg(11, 14, 3.6, 5, 9, 2.1, 14)     # upper-left outer bough
    draw_branch_seg(11, 14, 3.2, 4, 16, 1.8, 14)    # lower-left lateral bough
    draw_branch_seg(14, 16, 2.8, 12, 6, 1.7, 14)    # upper-left vertical fork

    # Center-back stout limb rising backward in 3/4 view
    draw_branch_seg(22, 19, 4.6, 22, 9, 3.1, 16)
    draw_branch_seg(22, 9, 2.9, 18, 3, 1.7, 12)
    draw_branch_seg(22, 9, 2.8, 27, 4, 1.7, 12)

    # Right primary thick limb overhanging the sap bucket side
    draw_branch_seg(25, 21, 5.2, 34, 14, 3.8, 18)
    draw_branch_seg(34, 14, 3.6, 42, 9, 2.1, 14)    # upper-right outer bough
    draw_branch_seg(34, 14, 3.2, 43, 16, 1.8, 14)   # lower-right lateral bough
    draw_branch_seg(31, 16, 2.8, 34, 6, 1.7, 14)    # upper-right vertical fork

    # 5. Clean up & enrich amber bark furrow texture on trunk and limbs
    # Vertical/curving amber bark ridges & dark crevices so trunk reads warmly amber & gnarled
    bark_furrows = [
        (18, 23, 17, 36, fw[5]),
        (19, 24, 19, 38, fw[4]),
        (20, 22, 20, 39, fw[1]),
        (21, 25, 22, 37, fw[4]),
        (23, 21, 23, 36, fw[1]),
        (24, 24, 25, 37, fw[3]),
        (26, 23, 27, 35, fw[1]),
    ]
    for x0, y0, x1, y1, col in bark_furrows:
        for i in range(13):
            t = i / 12
            xx = int(round(x0 + (x1 - x0) * t))
            yy = int(round(y0 + (y1 - y0) * t))
            if img.getpixel((xx, yy))[3] == 255 and img.getpixel((xx, yy)) != fw[0]:
                px(img, xx, yy, col)

    # Crotch shadow where main limbs fork (y: 18..21)
    px(img, 20, 19, fw[1])
    px(img, 21, 20, fw[0])
    px(img, 22, 20, fw[1])
    px(img, 24, 19, fw[1])

    # 6. Thick Snow Lining Upper Planes of All Limbs & Fork Crotch (3/4 top plane clearly visible!)
    def add_snow_cap(points):
        for sx, sy, thickness in points:
            # Top crisp white highlight, middle coolwhite, lower coolwhite shadow edge + outline
            px(img, sx, sy - 1, cw[0])
            px(img, sx, sy, wh[6])
            if thickness >= 2:
                px(img, sx, sy + 1, cw[4])
            if thickness >= 3:
                px(img, sx, sy + 2, cw[2])
            if thickness >= 4:
                px(img, sx, sy + 3, cw[1])
            # Ensure left/right ends of snow cap have dark coolwhite outline if over transparent
            for oy in range(sy, sy + thickness):
                for ox in (sx - 1, sx + 1):
                    if 0 <= ox < 48 and 0 <= oy < 48:
                        if img.getpixel((ox, oy))[3] == 0:
                            px(img, ox, oy, cw[0])

    snow_strips = []
    # Snow along left upper bough (x: 4..19)
    for sx in range(5, 19):
        sy = int(round(7 + (sx - 5) * 0.72))
        th = 3 if 9 <= sx <= 17 else 2
        snow_strips.append((sx, sy, th))
    # Snow along lower-left twig (x: 4..10)
    for sx in range(4, 10):
        sy = int(round(14 - (sx - 4) * 0.25))
        snow_strips.append((sx, sy, 2))
    # Snow along left-vertical fork (x: 11..14)
    for sx in range(11, 15):
        sy = int(round(5 + (sx - 11) * 1.3))
        snow_strips.append((sx, sy, 2))
    # Thick snow pillow sitting inside central main trunk fork saddle (x: 18..26, y: 17..20)
    for sx in range(18, 27):
        sy = 17 + int(abs(sx - 22) * 0.25)
        th = 4 if 20 <= sx <= 24 else 3
        snow_strips.append((sx, sy, th))
    # Snow on center-back forked limbs (x: 17..28)
    for sx in range(17, 23):
        sy = int(round(2 + (sx - 17) * 0.85))
        snow_strips.append((sx, sy, 2))
    for sx in range(23, 29):
        sy = int(round(7 - (sx - 23) * 0.75))
        snow_strips.append((sx, sy, 2))
    # Snow along right primary thick limb (x: 26..42)
    for sx in range(26, 43):
        sy = int(round(18 - (sx - 26) * 0.62))
        th = 3 if 27 <= sx <= 37 else 2
        snow_strips.append((sx, sy, th))
    # Snow along lower-right lateral twig (x: 36..44)
    for sx in range(37, 44):
        sy = int(round(13 + (sx - 37) * 0.35))
        snow_strips.append((sx, sy, 2))
    # Snow on right-vertical fork (x: 32..36)
    for sx in range(32, 36):
        sy = int(round(9 - (sx - 32) * 1.1))
        snow_strips.append((sx, sy, 2))
    # Snow dusting on left root flare
    for sx in range(9, 15):
        sy = int(round(38 - (sx - 9) * 0.3))
        snow_strips.append((sx, sy, 2))

    add_snow_cap(snow_strips)

    # 7. Tap Spout (Steel Spile) driven into right-front of Amber Trunk (x: 25..32, y: 27..30)
    # Dark tap hole collar on amber trunk
    rect(img, 25, 27, 27, 29, fw[0])
    # Steel spile jutting out to x=32 over the blue pail
    hline(img, 26, 32, 27, st[0])
    hline(img, 26, 32, 28, st[5])
    px(img, 27, 28, st[6])
    px(img, 28, 28, st[6])
    hline(img, 26, 31, 29, st[2])
    hline(img, 27, 31, 30, st[0])
    px(img, 32, 29, st[0])  # curved spout lip pointing down
    # Glistening golden/amber sap drop falling from spout tip into pail!
    px(img, 32, 31, fw[5])
    px(img, 32, 32, PAL["yellow"][5])

    # 8. Blue Pail Resting at the Roots Beneath the Spout (center x=32, y: 32..44)
    # 3/4 top-down cylinder: elliptical open top mouth (x: 26..38, y: 32..36) + tapered blue body (y: 35..44)
    # Pail body outline & shading
    for yy in range(34, 45):
        t = (yy - 34) / 10.0
        half_w = int(round(6.2 - t * 1.0))  # tapers slightly from 6 down to 5
        x_left = 32 - half_w
        x_right = 32 + half_w
        for xx in range(x_left, x_right + 1):
            if xx == x_left or xx == x_right or yy == 44:
                px(img, xx, yy, bl[0])
            elif yy == 43 and (xx <= x_left + 1 or xx >= x_right - 1):
                px(img, xx, yy, bl[0])
            else:
                # Cylindrical top-left lighting across blue bucket front
                rel = (xx - 32) / max(1.0, half_w)
                if rel < -0.45:
                    col = bl[3]
                elif rel < -0.05:
                    col = bl[4]  # bright specular vertical band on left-front
                elif rel < 0.35:
                    col = bl[2]
                else:
                    col = bl[1]  # dark shaded right side
                px(img, xx, yy, col)

    # Horizontal galvanized rib band mid-bucket (y: 39)
    hline(img, 27, 37, 39, bl[1])
    px(img, 29, 39, bl[5])
    px(img, 30, 39, bl[4])
    px(img, 31, 39, bl[3])

    # Pail elliptical top rim & golden sap liquid visible inside (3/4 top plane y: 32..36)
    # Outer rim outline
    hline(img, 28, 36, 32, bl[0])
    hline(img, 26, 38, 33, bl[0])
    hline(img, 26, 38, 34, bl[0])
    hline(img, 26, 38, 35, bl[0])
    hline(img, 28, 36, 36, bl[0])

    # Rim highlight & interior sap pool
    hline(img, 28, 36, 33, bl[5])
    px(img, 27, 34, bl[5])
    px(img, 37, 34, bl[3])
    # Clear/amber sap filling interior of pail (x: 28..36, y: 34..35)
    hline(img, 28, 36, 34, gl[4])
    hline(img, 28, 36, 35, gl[5])
    # Ripple ring where sap droplet lands at x=32, y=34
    px(img, 31, 34, wh[6])
    px(img, 32, 34, gl[6])
    px(img, 33, 34, gl[6])
    # Front lip highlight of bucket mouth (y: 36)
    hline(img, 28, 35, 36, bl[5])
    px(img, 36, 36, bl[3])
    hline(img, 28, 36, 37, bl[0])

    # Curved steel wire bail handle resting across right side of pail rim
    px(img, 26, 35, st[4])
    px(img, 38, 35, st[3])
    px(img, 39, 36, st[4])
    px(img, 39, 37, st[2])
    px(img, 38, 38, st[0])

    return img


def draw_snowshovel_plough():
    """fa-snowshovel-plough: 48x32 px.
    Two tall ash handles rise behind a broad V-shaped plough, snow along upper rim, dark iron shoe lining each red front blade.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    cd = PAL["cedar"]      # warm pale ash wood handles
    wd = PAL["wood"]       # dark wood outlines/accents
    kr = PAL["kuro"]       # dark iron shoe & brackets
    st = PAL["steel"]      # iron rivets & edge gleam
    cw = PAL["coolwhite"]  # snow rim
    wh = PAL["white"]      # crisp snow top highlight
    asph = PAL["asphalt"]  # ground contact shadow

    # V-plough geometry in strict 3/4 top-down view:
    # Apex projects toward viewer at center-bottom (x=23..24), outer wings sweep back & wide to x=3 (left) and x=44 (right).
    # Top edge of V-blade (snow-lined upper rim):
    #   Apex top at (23..24, y=16), sweeping back-left to (4, y=10) and back-right to (43, y=10)
    # Bottom edge of V-blade (dark iron shoe):
    #   Apex bottom at (23..24, y=29), sweeping back-left to (4, y=21) and back-right to (43, y=21)

    # 1. Soft opaque contact shadow beneath V-plough & behind frame
    for dx in range(0, 22):
        # Left wing shadow
        xl = 23 - dx
        yl = int(round(30 - dx * 0.38))
        hline(img, xl, xl + 1, yl, asph[1])
        px(img, xl, yl + 1, asph[2])
        # Right wing shadow
        xr = 24 + dx
        yr = int(round(30 - dx * 0.38))
        hline(img, xr - 1, xr, yr, asph[1])
        px(img, xr, yr + 1, asph[2])

    # 2. Rear A-frame wood/iron brace visible behind the V-blade cavity before handles rise (y: 9..16)
    rect(img, 14, 11, 33, 16, kr[1])
    hline(img, 14, 33, 11, kr[0])
    hline(img, 15, 32, 12, kr[3])  # top plane of rear iron crossbar

    # 3. Two Tall Ash Handles rising behind the V-plough (x_left ~ 15..18, x_right ~ 29..32, y: 1..15)
    # Ash wood crossbar / grip brace connecting handles or D-grips at top (3/4 top plane clearly visible on grips)
    def draw_ash_handle(xc, lean_dir):
        # Shaft from y=5 down to y=15, leaning very slightly outward toward top
        for yy in range(5, 16):
            shift = int(round((15 - yy) * 0.15 * lean_dir))
            cx = xc + shift
            px(img, cx - 2, yy, cd[0])   # dark wood outline left
            px(img, cx - 1, yy, cd[6])   # top-left bright ash highlight
            px(img, cx, yy, cd[4])       # ash midtone
            px(img, cx + 1, yy, cd[2])   # right shadow
            px(img, cx + 2, yy, cd[0])   # dark wood outline right

        # Top D-grip / T-handle pommel in 3/4 top-down (shows clear top oval plane y=1..3 + front face y=4..5)
        top_cx = xc + int(round(10 * 0.15 * lean_dir))
        # Outline
        rect(img, top_cx - 4, 1, top_cx + 4, 5, cd[0])
        px(img, top_cx - 4, 1, (0, 0, 0, 0))
        px(img, top_cx + 4, 1, (0, 0, 0, 0))
        # Top horizontal plane of ash handle grip (y=2..3)
        hline(img, top_cx - 3, top_cx + 3, 2, cd[6])
        hline(img, top_cx - 3, top_cx + 3, 3, cd[5])
        px(img, top_cx + 3, 3, cd[3])
        # Front edge thickness of grip (y=4)
        hline(img, top_cx - 3, top_cx + 3, 4, cd[3])
        px(img, top_cx - 3, 4, cd[4])
        # Iron ferrule collar at base where ash handle bolts into plough frame (y=13..15)
        rect(img, xc - 2, 13, xc + 2, 15, kr[0])
        px(img, xc - 1, 13, kr[5])
        px(img, xc, 13, kr[3])
        px(img, xc - 1, 14, kr[4])
        px(img, xc, 14, kr[2])

    draw_ash_handle(16, -1)
    draw_ash_handle(31, 1)

    # Connecting ash wood spreader strut between the two handles (y: 8..10, x: 18..29)
    hline(img, 18, 29, 8, cd[0])
    hline(img, 18, 29, 9, cd[5])   # top lit plane of strut
    hline(img, 18, 29, 10, cd[2])  # front shaded face of strut
    hline(img, 18, 29, 11, cd[0])

    # 4. Broad V-Shaped Plough Body (Red front blades + thick top bevel + dark iron bottom shoes)
    # Left Blade spans x = 3..23; Right Blade spans x = 24..44.
    # Left blade faces front-left (directly lit by top-left sun -> brighter red shades rd[3]..rd[5])
    # Right blade faces front-right (angled away from top-left light -> deeper red shades rd[1]..rd[3])

    for x in range(3, 24):
        # dx from center apex (23 -> 0, 3 -> 20)
        dx = 23 - x
        y_top = int(round(16 - dx * 0.32))     # 16 at apex up to 10 at outer wing
        y_bot = int(round(29 - dx * 0.38))     # 29 at apex up to 21 at outer wing
        y_shoe_top = y_bot - 3                 # 3-4px tall dark iron shoe along bottom edge

        # Outer left vertical wing border
        if x == 3:
            vline(img, x, y_top, y_shoe_top - 1, rd[0])
            vline(img, x, y_shoe_top, y_bot, kr[0])
            continue

        # Red front-left blade face (y_top+2 .. y_shoe_top-1)
        for y in range(y_top, y_shoe_top):
            if y == y_top:
                px(img, x, y, rd[0])
            else:
                # Curved mouldboard shading: slightly concave vertically, bright upper-middle highlight
                rel_y = (y - y_top) / max(1.0, (y_shoe_top - y_top))
                if rel_y < 0.30:
                    col = rd[3]  # subtle shadow right under overhanging snow lip
                elif rel_y < 0.68:
                    col = rd[5] if (x + y) % 7 != 0 else rd[4]  # bright lit left blade
                else:
                    col = rd[4]
                # Extra specular highlight near center-left nose
                if 17 <= x <= 22 and 0.35 <= rel_y <= 0.60:
                    col = rd[5]
                px(img, x, y, col)

        # Dark Iron Shoe lining bottom of left red blade (y_shoe_top .. y_bot)
        px(img, x, y_shoe_top, kr[0])          # crisp seam outline between red blade & iron shoe
        px(img, x, y_shoe_top + 1, kr[5])      # top bevel gleam on iron shoe
        px(img, x, y_shoe_top + 2, kr[3])      # iron face midtone
        if y_bot - y_shoe_top >= 3:
            for yy in range(y_shoe_top + 2, y_bot):
                px(img, x, yy, kr[2])
        px(img, x, y_bot, kr[0])               # dark iron bottom cutting edge outline
        # Periodic iron rivets along shoe
        if dx in (3, 8, 13, 18):
            px(img, x, y_shoe_top + 2, st[5])

    for x in range(24, 45):
        # dx from center apex (24 -> 0, 44 -> 20)
        dx = x - 24
        y_top = int(round(16 - dx * 0.32))
        y_bot = int(round(29 - dx * 0.38))
        y_shoe_top = y_bot - 3

        # Outer right vertical wing border
        if x == 44:
            vline(img, x, y_top, y_shoe_top - 1, rd[0])
            vline(img, x, y_shoe_top, y_bot, kr[0])
            continue

        # Red front-right blade face (shaded side in top-left light)
        for y in range(y_top, y_shoe_top):
            if y == y_top:
                px(img, x, y, rd[0])
            else:
                rel_y = (y - y_top) / max(1.0, (y_shoe_top - y_top))
                if rel_y < 0.28:
                    col = rd[1]  # shadow under snow rim
                elif rel_y < 0.70:
                    col = rd[3] if dx < 12 else rd[2]
                else:
                    col = rd[2] if dx < 8 else rd[1]
                px(img, x, y, col)

        # Dark Iron Shoe lining bottom of right red blade (shaded side: darker iron ramp)
        px(img, x, y_shoe_top, kr[0])
        px(img, x, y_shoe_top + 1, kr[3])
        px(img, x, y_shoe_top + 2, kr[1])
        if y_bot - y_shoe_top >= 3:
            for yy in range(y_shoe_top + 2, y_bot):
                px(img, x, yy, kr[1])
        px(img, x, y_bot, kr[0])
        # Periodic iron rivets along right shoe
        if dx in (3, 8, 13, 18):
            px(img, x, y_shoe_top + 2, kr[4])

    # Central V-Apex Heavy Iron Nose Guard / Ridge joining left and right blades (x: 23..24, y: 16..29)
    for y in range(17, 26):
        px(img, 23, y, rd[5])   # sharp bright crest on left side of V-ridge
        px(img, 24, y, rd[1])   # sharp core shadow turning onto right side of V-ridge
    # Reinforced iron nose cap at bottom tip of V-apex (x: 22..25, y: 25..30)
    rect(img, 22, 25, 25, 29, kr[0])
    vline(img, 23, 26, 28, kr[5])
    vline(img, 24, 26, 28, kr[2])
    px(img, 23, 30, kr[0])
    px(img, 24, 30, kr[0])

    # 5. Thick 3/4 Top Plane of V-Plough + Snow Piled Along the Upper Rim!
    # The upper rim of the V-plough has a broad visible top plane (3-4px deep in Y) covered in crusty snow
    for x in range(3, 45):
        if x <= 23:
            dx = 23 - x
            is_left = True
        else:
            dx = x - 24
            is_left = False
        y_front_rim = int(round(16 - dx * 0.32))
        # Snow bank thickness 3..4px showing clear 3/4 top surface of plough rim
        bump = 1 if (x in (8, 9, 14, 15, 22, 23, 24, 25, 33, 34, 39)) else 0
        y_back_rim = y_front_rim - 2 - bump

        # Back dark outline of snow crest (don't overwrite front of ash handles except where rim is in front!)
        # Note: handles enter BEHIND the V-blade cavity at x=15..17 (y_front_rim ~ 14) and x=30..32 (y_front_rim ~ 14).
        # The V-plough upper rim is IN FRONT OF the base of the handles at y >= 12!
        px(img, x, y_back_rim - 1, cw[0])
        px(img, x, y_back_rim, wh[6] if is_left else cw[5])
        for yy in range(y_back_rim + 1, y_front_rim):
            px(img, x, yy, wh[5] if is_left else cw[4])
        # Overhanging front snow lip edge
        px(img, x, y_front_rim, cw[3] if is_left else cw[2])
        px(img, x, y_front_rim + 1, cw[1])

    # Re-expose the two ash handles cleanly where they attach into the rear cavity behind the V-apex!
    # At x=15..17, rim front is y=13..14 -> handles are behind the wing? Wait:
    # In 3/4 top-down, the V-plough points DOWN-FORWARD (apex y=16, wings sweep BACK-UP to y=10).
    # The handles stand INSIDE the V-cavity behind the apex (around y=13..15, between the two wings!),
    # which means the handles are IN FRONT OF nothing except the rear space, and BEHIND the front apex (y=16),
    # while at x=15..17 the wing is at y=13! Wait: if apex is at (23.5, 16) and outer wing is at (4, 10),
    # then at x=16, the V-blade itself is at y = 16 - (23-16)*0.32 = 13.8!
    # So the V-cavity (behind the blade) at x=16 is at y < 13.8 (further back/up).
    # That means the snow-lined V-blade rim at y=12..14 naturally occludes the bottom foot of the handles!
    # Let's make the iron handle-mounting brackets visibly bolt onto the back/top of the V-blade just behind the snow rim (y=11..13),
    # so the connection reads with crystal mechanical clarity!
    # Left handle shaft clean down to y=11, iron bracket bolting to back of left blade at y=11..12:
    for yy in range(5, 11):
        shift = int(round((15 - yy) * (-0.15)))
        cx = 16 + shift
        px(img, cx - 2, yy, cd[0])
        px(img, cx - 1, yy, cd[6])
        px(img, cx, yy, cd[4])
        px(img, cx + 1, yy, cd[2])
        px(img, cx + 2, yy, cd[0])
    # Right handle shaft clean down to y=11:
    for yy in range(5, 11):
        shift = int(round((15 - yy) * 0.15))
        cx = 31 + shift
        px(img, cx - 2, yy, cd[0])
        px(img, cx - 1, yy, cd[6])
        px(img, cx, yy, cd[4])
        px(img, cx + 1, yy, cd[2])
        px(img, cx + 2, yy, cd[0])

    # Iron socket brackets attaching handles into rear V-trough behind snow rim
    rect(img, 14, 11, 18, 12, kr[0])
    px(img, 15, 11, kr[5])
    px(img, 16, 11, kr[3])
    rect(img, 29, 11, 33, 12, kr[0])
    px(img, 30, 11, kr[4])
    px(img, 31, 11, kr[2])

    # Central iron gusset plate visible inside V-crotch just behind apex snow crest (x: 21..26, y: 12..14)
    rect(img, 21, 12, 26, 13, kr[2])
    hline(img, 21, 26, 11, kr[0])
    px(img, 22, 12, kr[5])
    px(img, 25, 12, kr[4])

    # Clean left & right outer snow caps outlines
    px(img, 2, 9, cw[0])
    px(img, 2, 10, cw[0])
    px(img, 45, 9, cw[0])
    px(img, 45, 10, cw[0])

    return img


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ice-fishing-shanty-seat", (32, 32), draw_shanty_seat()),
        ("fa-sap-bucket-maple", (48, 48), draw_sap_bucket_maple()),
        ("fa-snowshovel-plough", (48, 32), draw_snowshovel_plough()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()