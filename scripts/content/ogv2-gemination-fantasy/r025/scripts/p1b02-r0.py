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


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def draw_ellipse_filled(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.01, rx)
            dy = (y - cy) / max(0.01, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def draw_pigment_mound(img, x0, y0, x1, y1, ramp, peak_offset_y=0):
    """Draw a heaped powder mound overflowing slightly above its well bounds."""
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0 + peak_offset_y
    rx = (x1 - x0) / 2.0 + 0.8
    ry = (y1 - y0) / 2.0 + 0.8
    rng = random.Random(int(cx * 31 + cy * 17))

    for y in range(int(y0 - 2), int(y1 + 1)):
        for x in range(int(x0), int(x1 + 1)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Mound shape: slightly taller toward center-top
            dist2 = dx * dx + (dy * 1.15 if dy < 0 else dy * 0.95) ** 2
            if dist2 <= 1.05:
                # Height factor 0..1
                h = max(0.0, 1.0 - math.sqrt(max(0.0, dist2)))
                # Top-left directional light
                light = (-dx * 0.42 - dy * 0.48) * 0.5 + h * 0.72
                # Granular powder texture
                grain = (rng.random() - 0.5) * 0.22
                val = light + grain

                n = len(ramp)
                # Map val roughly into [1 .. n-1], keeping index 0 for border/crevice
                idx = int(round(1 + max(0.0, min(1.0, (val + 0.15) / 1.05)) * (n - 2)))
                idx = max(1, min(n - 1, idx))

                # Edge outline / deep shadow against right/bottom wall or top silhouette
                if dist2 > 0.84 and (dy < -0.25 or dx > 0.45 or dy > 0.55):
                    idx = 0 if dy < -0.35 else max(1, idx - 2)
                put(img, x, y, ramp[idx])


def build_pigment_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    S = PAL["asphalt"]
    STL = PAL["steel"]

    # Contact shadow under squat wooden box
    fill_rect(img, 3, 29, 28, 30, S[1])
    fill_rect(img, 2, 28, 29, 29, S[0])
    put(img, 2, 30, S[1])
    put(img, 29, 30, S[1])

    # Outer wooden box dimensions: x=2..29, top plane y=3..18, front face y=19..28
    # Outer wood outline
    fill_rect(img, 2, 3, 29, 28, W[0])

    # Top plane outer rim wood fill (thick wooden planks: 2px rim all around)
    # Top rim bar (y=4..5)
    fill_rect(img, 3, 4, 28, 5, W[5])
    fill_rect(img, 3, 4, 27, 4, W[6])  # top-left highlight edge
    # Left rim bar (x=3..4, y=4..17)
    fill_rect(img, 3, 5, 4, 17, W[5])
    for y in range(5, 17):
        put(img, 3, y, W[6])
    # Right rim bar (x=27..28, y=4..17) - shaded slightly darker
    fill_rect(img, 27, 5, 28, 17, W[4])
    for y in range(5, 18):
        put(img, 28, y, W[3])
    # Front top rim bar (y=17..18)
    fill_rect(img, 3, 17, 28, 18, W[5])
    fill_rect(img, 4, 17, 26, 17, W[6])
    fill_rect(img, 3, 18, 28, 18, W[4])

    # Interior dark cavity before dividers & powder (x=5..26, y=6..16)
    fill_rect(img, 5, 6, 26, 16, W[0])
    # Inner back wall visible strip inside wells (1-2px depth under top rim)
    fill_rect(img, 5, 6, 26, 7, W[2])

    # Thick central wooden cross dividers:
    # Vertical divider: x=15..16, y=5..17
    # Horizontal divider: y=11..12, x=5..26
    # First draw wells' powder so front mounds can sit cleanly inside and slightly heap up!

    # Well coordinates:
    # Top-Left (Ochre): x=5..14, y=6..10
    # Top-Right (Brick Red): x=17..26, y=6..10
    # Bottom-Left (Chalk White): x=5..14, y=13..16
    # Bottom-Right (Leaf Green): x=17..26, y=13..16

    # Back walls inside each well
    fill_rect(img, 5, 6, 14, 7, W[1])
    fill_rect(img, 17, 6, 26, 7, W[1])

    # Draw back two mounds first (Ochre & Brick Red)
    ochre_ramp = [PAL["yellow"][0], PAL["orange"][2], PAL["yellow"][2], PAL["yellow"][3], PAL["yellow"][4], PAL["yellow"][5]]
    brick_ramp = [PAL["brick"][0], PAL["brick"][2], PAL["brick"][3], PAL["brick"][4], PAL["brick"][5], PAL["brick"][6]]
    chalk_ramp = [PAL["white"][0], PAL["white"][2], PAL["white"][3], PAL["white"][4], PAL["white"][5], PAL["white"][6]]
    green_ramp = [PAL["foliage"][0], PAL["foliage"][2], PAL["foliage"][3], PAL["foliage"][4], PAL["foliage"][5], PAL["foliage"][6]]

    draw_pigment_mound(img, 5, 6, 14, 10, ochre_ramp, peak_offset_y=-0.3)
    draw_pigment_mound(img, 17, 6, 26, 10, brick_ramp, peak_offset_y=-0.3)

    # Extra peak pixels on back mounds rising 1px over back rim for lush heaped feel
    for x, c in [(8, ochre_ramp[5]), (9, ochre_ramp[5]), (10, ochre_ramp[4]), (11, ochre_ramp[3])]:
        put(img, x, 5, c)
        put(img, x, 4, ochre_ramp[0])
    for x, c in [(20, brick_ramp[5]), (21, brick_ramp[5]), (22, brick_ramp[4]), (23, brick_ramp[3])]:
        put(img, x, 5, c)
        put(img, x, 4, brick_ramp[0])

    # Draw thick horizontal divider (y=11..12) + inner vertical wall shadow below it
    fill_rect(img, 5, 10, 14, 10, W[0])  # dark seam behind divider
    fill_rect(img, 17, 10, 26, 10, W[0])
    fill_rect(img, 4, 11, 27, 11, W[6])  # lit top edge of thick horizontal divider
    fill_rect(img, 4, 12, 27, 12, W[4])  # shaded lower edge of divider
    fill_rect(img, 5, 13, 26, 13, W[1])  # inner shadow cast into bottom wells

    # Draw vertical divider (x=15..16, y=4..17)
    fill_rect(img, 14, 6, 14, 10, W[1])  # seam shadow left of divider
    fill_rect(img, 15, 5, 15, 17, W[6])  # lit left edge of thick vertical divider
    fill_rect(img, 16, 5, 16, 17, W[4])  # shaded right edge of vertical divider
    put(img, 15, 11, W[6])
    put(img, 16, 11, W[5])
    put(img, 15, 12, W[5])
    put(img, 16, 12, W[4])
    # Dark inner shadow on right wells just right of vertical divider
    for y in [6, 7, 8, 9, 13, 14, 15]:
        put(img, 17, y, W[0])

    # Now draw bottom two mounds (Chalk White & Leaf Green) heaping slightly over divider & front rim
    draw_pigment_mound(img, 5, 13, 14, 16, chalk_ramp, peak_offset_y=-0.4)
    draw_pigment_mound(img, 17, 13, 26, 16, green_ramp, peak_offset_y=-0.4)

    # Extra heaped crest pixels overlapping 1px onto horizontal divider for 3D volume
    for x, c in [(8, chalk_ramp[5]), (9, chalk_ramp[5]), (10, chalk_ramp[4]), (11, chalk_ramp[3])]:
        put(img, x, 12, c)
    for x, c in [(20, green_ramp[5]), (21, green_ramp[5]), (22, green_ramp[4]), (23, green_ramp[3])]:
        put(img, x, 12, c)

    # Re-establish crisp front rim top outline below bottom wells (y=17..18)
    fill_rect(img, 5, 17, 14, 17, W[5])
    fill_rect(img, 17, 17, 26, 17, W[5])
    # Spill/dust specks on front rim for lived-in RPG character
    put(img, 9, 17, chalk_ramp[4])
    put(img, 10, 17, chalk_ramp[3])
    put(img, 21, 17, green_ramp[4])
    put(img, 7, 4, ochre_ramp[3])

    # Front elevation of squat wooden box: y=19..27, x=3..28
    # Horizontal plank seam at y=23
    fill_rect(img, 2, 19, 29, 19, W[1])  # overhang shadow under top rim lip
    for y in range(20, 28):
        for x in range(3, 29):
            # Left-to-right lighting gradient across front wood face
            if x < 10:
                base = W[4]
            elif x < 22:
                base = W[3]
            else:
                base = W[2]
            put(img, x, y, base)

    # Wood grain highlights & plank division
    fill_rect(img, 3, 20, 20, 20, W[5])
    fill_rect(img, 21, 20, 27, 20, W[4])
    fill_rect(img, 3, 23, 28, 23, W[1])  # horizontal plank groove
    fill_rect(img, 3, 24, 18, 24, W[4])  # lower plank top highlight
    fill_rect(img, 19, 24, 26, 24, W[3])
    # Subtle grain streaks
    for gx, gy, gc in [(7, 21, W[3]), (8, 21, W[3]), (13, 22, W[4]), (14, 22, W[4]),
                       (18, 25, W[2]), (19, 25, W[2]), (9, 26, W[4]), (24, 26, W[1])]:
        put(img, gx, gy, gc)

    # Dark iron corner brackets on front corners (left x=3..5, right x=26..28) and center joint mark
    for bx in [3, 4]:
        for by in [20, 21, 26, 27]:
            put(img, bx, by, STL[1] if bx == 4 else STL[2])
    put(img, 3, 20, STL[4])  # rivet glint top-left
    put(img, 3, 26, STL[3])

    for bx in [27, 28]:
        for by in [20, 21, 26, 27]:
            put(img, bx, by, STL[0] if bx == 28 else STL[1])
    put(img, 27, 20, STL[2])
    put(img, 27, 26, STL[2])

    # Dovetail / central divider tenon visible on front face (x=15..16, y=21..25)
    fill_rect(img, 15, 21, 16, 22, W[2])
    put(img, 15, 21, W[3])
    fill_rect(img, 15, 25, 16, 26, W[2])

    # Clean outer wooden outline on corners (rounded 1px notch at extreme corners for organic carpentry)
    put(img, 2, 3, (0, 0, 0, 0))
    put(img, 29, 3, (0, 0, 0, 0))
    put(img, 3, 3, W[0])
    put(img, 28, 3, W[0])
    put(img, 2, 4, W[0])
    put(img, 29, 4, W[0])

    return img


def build_split_lemon():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    Y = PAL["yellow"]
    C = PAL["cream"]
    W = PAL["white"]
    G = PAL["moss"]
    S = PAL["asphalt"]

    # Contact shadow across ground under both halves (y=13..15)
    for x in range(2, 30):
        put(img, x, 14, S[0])
    for x in range(4, 28):
        put(img, x, 15, S[1])
    fill_rect(img, 14, 13, 17, 14, S[0])

    # ---------------------------------------------------------
    # LEFT HALF (x=1..15, y=2..14): Giant lemon half showing pointed yellow rind!
    # Placed angled/dome-up and back-to-back against right half, tapering to a classic lemon nipple/point on far left (x=1..2, y=8..9)
    # 3/4 view: rounded yellow dome top + shaded lower front belly + cut flat back edge resting at x=14..15
    # ---------------------------------------------------------
    cx_l, cy_l = 9.5, 8.2
    for y in range(2, 15):
        for x in range(1, 16):
            # Tapered lemon dome math: left side pulls out to a pointed tip around (1.5, 8.5)
            dx = (x - cx_l) / 7.2
            dy = (y - cy_l) / 5.6
            # Pinch vertical radius near the left tip (x < 5) to create distinct pointed lemon umbo
            if x <= 4:
                tip_t = (5 - x) / 4.0
                ry_scale = max(0.28, 1.0 - 0.58 * tip_t)
                dy_adj = (y - 8.5) / (5.6 * ry_scale)
                dist = math.sqrt(dx * dx * 0.78 + dy_adj * dy_adj)
            elif x >= 13:
                # Flat-ish cut plane facing back-right (resting back-to-back)
                dy_adj = (y - 8.3) / 5.3
                dist = max(abs((x - 9.0) / 6.3), abs(dy_adj) * 0.96)
            else:
                dist = math.sqrt(dx * dx + dy * dy)

            if dist <= 1.0:
                # Outline check
                is_edge = (dist > 0.83) or (x == 1) or (x == 15 and abs(y - 8) <= 5)
                if is_edge:
                    # Top-left outline slightly warmer dark yellow, bottom-right deepest yellow[0]
                    put(img, x, y, Y[0] if (y > 9 or x >= 14) else Y[1])
                else:
                    # 3/4 top-down dome lighting from top-left
                    lx = (x - 7.5) / 6.5
                    ly = (y - 5.5) / 5.0
                    d_light = math.sqrt(lx * lx * 0.7 + ly * ly)
                    # Dimpled citrus peel texture (checkerboard micro-pores in midtones)
                    pore = ((x + y * 2) % 3 == 0) and (y > 5)
                    if d_light < 0.36:
                        col = Y[5]
                    elif d_light < 0.65:
                        col = Y[3] if pore else Y[4]
                    elif y < 10:
                        col = Y[2] if pore else Y[3]
                    elif y < 12:
                        col = Y[2]
                    else:
                        col = Y[1]
                    put(img, x, y, col)

    # Crisp pointed lemon nipple highlight on far-left tip (x=1..3, y=7..10)
    put(img, 1, 8, Y[1])
    put(img, 1, 9, Y[0])
    put(img, 2, 7, Y[1])
    put(img, 2, 8, Y[4])  # bright yellow tip ridge
    put(img, 2, 9, Y[3])
    put(img, 2, 10, Y[0])
    put(img, 3, 7, Y[4])
    put(img, 3, 8, Y[5])
    # Tiny green calyx stem dot right at tip apex
    put(img, 1, 8, G[1])
    put(img, 2, 8, Y[4])

    # Specular sheen along top plane of left lemon rind
    for sx, sy in [(6, 4), (7, 4), (8, 4), (9, 4), (10, 4), (7, 5), (8, 5)]:
        put(img, sx, sy, Y[5])
    put(img, 7, 4, W[6])  # tiny waxy rind gloss dot

    # Hint of pale pith rim right along x=14 where the cut side faces away/down
    for py in range(4, 12):
        put(img, 14, py, C[3] if py < 9 else C[1])
        put(img, 15, py, Y[0])

    # ---------------------------------------------------------
    # RIGHT HALF (x=16..30, y=1..14): Giant lemon half resting back-to-back against left half,
    # tilted in 3/4 top-down view so its broad open cut face (top plane, y=2..11) shows a pale star
    # of juicy wedges, above a thick curved yellow rind front face (y=10..13)!
    # ---------------------------------------------------------
    cx_r, cy_top = 23.0, 6.8
    rx_r, ry_top = 7.2, 4.9

    # First draw the lower front yellow rind bowl/cup underneath the cut top plane (y=6..14, x=16..30)
    for y in range(6, 15):
        for x in range(16, 31):
            dx = (x - cx_r) / rx_r
            # Bottom curve of bowl sits down to y=13.6
            dy_bot = (y - 7.8) / 6.0
            d_bowl = math.sqrt(dx * dx + dy_bot * dy_bot)
            if d_bowl <= 1.02:
                if d_bowl > 0.86 or y >= 13:
                    put(img, x, y, Y[0])
                else:
                    # Shaded front yellow rind wall (lit on left x=17..22, shaded right x=24..29)
                    if x < 21:
                        col = Y[4] if y < 11 else Y[3]
                    elif x < 26:
                        col = Y[3] if y < 11 else Y[2]
                    else:
                        col = Y[2] if y < 11 else Y[1]
                    # Dimple texture on front rind
                    if (x + y) % 3 == 0 and col == Y[3]:
                        col = Y[2]
                    put(img, x, y, col)

    # Small right-hand pointed rind tip protruding on far right (x=30, y=8..10) to mirror giant lemon form
    put(img, 30, 7, Y[0])
    put(img, 30, 8, Y[3])
    put(img, 30, 9, Y[2])
    put(img, 30, 10, Y[0])
    put(img, 31, 8, Y[0])

    # Now draw the wide 3/4 top-plane cut citrus face (ellipse centered at (23.0, 6.4), rx=6.8, ry=4.5)
    for y in range(1, 12):
        for x in range(16, 31):
            dx = (x - 23.0) / 6.8
            dy = (y - 6.3) / 4.6
            r = math.sqrt(dx * dx + dy * dy)
            if r <= 1.04:
                if r > 0.90:
                    # Outer yellow peel lip around cut face
                    put(img, x, y, Y[1] if y < 6 else Y[4])
                elif r > 0.74:
                    # Pale white/cream pith ring surrounding the juicy wedges
                    put(img, x, y, C[6] if (x + y < 29) else C[5])
                else:
                    # Juicy yellow-amber wedge interior base!
                    # Slight radial/directional shading inside juicy pulp
                    juice_col = Y[4] if (dx + dy < 0.1) else Y[3]
                    if (x * 3 + y) % 4 == 0:
                        juice_col = Y[5]  # glistening juice vesicle sparkle
                    put(img, x, y, juice_col)

    # Top outline of right half's back rim (y=1..3) so material outline is crisp
    for x in range(19, 28):
        if img.getpixel((x, 2))[3] > 0 and img.getpixel((x, 1))[3] == 0:
            put(img, x, 1, Y[1])
    for x in [17, 18, 28, 29]:
        if img.getpixel((x, 3))[3] > 0 and img.getpixel((x, 2))[3] == 0:
            put(img, x, 2, Y[1] if x < 23 else Y[0])

    # Crisp pale 6-rayed STAR of pith membranes dividing the cut top plane into 6 distinct juicy wedges!
    # Center pith hub at (23, 6)
    put(img, 23, 6, W[6])
    put(img, 22, 6, C[6])
    put(img, 24, 6, C[6])

    # 6 star spokes radiating out to the pith ring (creating unmistakable pale star of wedges at 1x):
    star_spokes = [
        # Horizontal left & right spokes
        [(21, 6), (20, 6), (19, 6), (18, 6)],
        [(25, 6), (26, 6), (27, 6), (28, 6)],
        # Upper-left & upper-right diagonal spokes
        [(22, 5), (21, 4), (20, 3)],
        [(24, 5), (25, 4), (26, 3)],
        # Lower-left & lower-right diagonal spokes
        [(22, 7), (21, 8), (20, 9)],
        [(24, 7), (25, 8), (26, 9)],
    ]
    for spoke in star_spokes:
        for sx, sy in spoke:
            put(img, sx, sy, C[6])

    # Reinforce dark golden-amber juicy wedge pockets between the pale star rays so the star pops at 1x!
    wedge_cores = [
        # Top wedge
        (23, 3, Y[3]), (22, 4, Y[4]), (23, 4, Y[5]), (24, 4, Y[3]), (23, 5, Y[4]),
        # Upper-left wedge
        (19, 4, Y[4]), (20, 5, Y[5]), (21, 5, Y[3]), (19, 5, Y[3]),
        # Upper-right wedge
        (27, 4, Y[3]), (26, 5, Y[4]), (25, 5, Y[2]), (27, 5, Y[3]),
        # Lower-left wedge
        (19, 7, Y[4]), (20, 7, Y[5]), (21, 7, Y[3]), (19, 8, Y[3]),
        # Lower-right wedge
        (25, 7, Y[3]), (26, 7, Y[4]), (27, 7, Y[2]), (27, 8, Y[2]),
        # Bottom wedge
        (23, 7, Y[4]), (22, 8, Y[4]), (23, 8, Y[5]), (24, 8, Y[3]), (23, 9, Y[3]),
    ]
    for wx, wy, wc in wedge_cores:
        put(img, wx, wy, wc)

    # Back-to-back contact crease at x=15..16 where the two giant halves lean firmly together
    for cy in range(5, 13):
        put(img, 15, cy, Y[0])
        if 5 <= cy <= 11:
            put(img, 16, cy, Y[1] if cy < 8 else Y[0])

    return img


def build_spiral_carboy():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    B = PAL["blue"]       # 6 cobalt shades: #101a40 .. #a0c0e0
    N = PAL["navy"]       # deep indigo-cobalt accents
    G = PAL["glass"]      # icy specular highlights (#c4e0e4) & deep glass (#0e1630)
    W = PAL["white"]
    S = PAL["asphalt"]
    CED = PAL["cedar"]    # optional warm cork/collar or keep stopper cobalt/stone? Prompt: "A cobalt floor bottle twists upward in three thick glass ribs from a broad flat foot to a squat square stopper." -> Squat square glass/stone stopper! Let's make a sculpted squat square ground-glass / pale-cobalt stopper so it reads clearly and harmonizes!

    # Ground contact shadow under broad flat foot (y=43..46, x=4..27)
    draw_ellipse_filled(img, 15.5, 43.8, 12.2, 2.8, S[1])
    draw_ellipse_filled(img, 15.5, 43.2, 11.4, 2.3, S[0])

    # ---------------------------------------------------------
    # 1. BROAD FLAT FOOT (y=38..44, x=5..26)
    # 3/4 view circular heavy glass disk base at the bottom of the floor bottle
    # ---------------------------------------------------------
    # Vertical edge thickness of flat foot (y=40..44)
    for y in range(38, 45):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            # Top ellipse of foot at cy=40.0, ry=2.6; bottom ellipse at cy=42.0, ry=2.6
            dy_top = (y - 39.8) / 2.7
            dy_bot = (y - 42.0) / 2.7
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0 and (y >= 40)
            in_side = (abs(dx) <= 1.0) and (39.8 <= y <= 42.0)

            if in_top or in_bot or in_side:
                # Check outer boundary for dark cobalt outline B[0]
                on_border = False
                if abs(dx) > 0.90:
                    on_border = True
                if not in_top and y < 40:
                    on_border = True
                if y >= 42 and (dx * dx + dy_bot * dy_bot) > 0.80:
                    on_border = True
                if y < 39 and (dx * dx + dy_top * dy_top) > 0.78:
                    on_border = True

                if on_border:
                    put(img, x, y, B[0])
                elif in_top:
                    # Top plane of broad flat foot: bright glossy cobalt ring catching top-left light
                    if dx < -0.35:
                        put(img, x, y, B[5])
                    elif dx < 0.25:
                        put(img, x, y, B[4])
                    else:
                        put(img, x, y, B[2])
                else:
                    # Thick vertical rim of flat glass foot
                    if dx < -0.55:
                        put(img, x, y, B[3])
                    elif dx < -0.15:
                        put(img, x, y, B[4])  # refractive front-left caustic glint
                    elif dx < 0.35:
                        put(img, x, y, B[2])
                    else:
                        put(img, x, y, B[1])

    # Crisp bright glass rim highlight along front-left lip of the broad flat foot
    for fx, fy in [(8, 41), (9, 41), (10, 42), (11, 42), (12, 42), (13, 42)]:
        put(img, fx, fy, G[6])

    # ---------------------------------------------------------
    # 2. SPIRAL RIBBED COBALT BODY (y=13..40)
    # Three thick helical glass ribs twisting upward from the broad flat foot to the neck!
    # In any horizontal slice, 3 thick lobes/ribs wrap around the bottle (3-fold helical symmetry: m=3),
    # creating scalloped wavy silhouettes on left & right AND dramatic diagonal rib crests + deep cobalt valleys!
    # ---------------------------------------------------------
    for y in range(13, 41):
        # Normalized height t=0 at base join (y=40), t=1 at shoulder top (y=13)
        t = (40.0 - y) / 27.0
        # Classic heavy carboy profile:
        # Pinch slightly above flat foot (t=0..0.12: r=6.8 -> 7.8),
        # swell into full heavy belly (t=0.15..0.68: r up to 9.6),
        # round smoothly across 3/4 top shoulder plane (t=0.70..1.0: r=9.4 -> 4.5)
        if t < 0.12:
            base_r = 6.8 + (t / 0.12) * 1.4
        elif t < 0.62:
            swell = math.sin(((t - 0.12) / 0.50) * math.pi * 0.65)
            base_r = 8.2 + 1.5 * swell
        else:
            sh_t = (t - 0.62) / 0.38
            base_r = 9.5 * (1.0 - 0.54 * (sh_t ** 1.45))

        # Helical twist angle: twists upward counter-clockwise so front ribs sweep diagonally bottom-left to top-right!
        twist = t * 2.55  # radians of twist from foot to neck

        # Modulate left & right silhouette slightly with the 3-rib helix so the ribs visibly bulge at the edges
        left_bulge = 0.75 * math.cos(3.0 * (-math.pi * 0.5) - twist)
        right_bulge = 0.75 * math.cos(3.0 * (math.pi * 0.5) - twist)
        x_left = 15.5 - (base_r + left_bulge)
        x_right = 15.5 + (base_r + right_bulge)

        ix0 = int(math.ceil(x_left))
        ix1 = int(math.floor(x_right))

        for x in range(ix0, ix1 + 1):
            # Normalized horizontal coordinate u in [-1, 1] across bottle width
            half_w = max(1.0, (x_right - x_left) / 2.0)
            cx_row = (x_left + x_right) / 2.0
            u = max(-1.0, min(1.0, (x - cx_row) / half_w))

            # Cylindrical azimuth angle phi in [-pi/2, pi/2] across front hemisphere
            phi = math.asin(u)

            # Outline pixels at extreme left/right silhouette
            if x == ix0 or x == ix1:
                put(img, x, y, B[0])
                continue

            # 3 thick helical ribs around circumference -> 3 * phi - twist
            # Across front hemisphere (-pi/2..pi/2), 3*phi spans 3*pi (1.5 full periods -> 2 to 3 thick ribs visible at once,
            # twisting upward in 3 thick continuous glass cords!)
            rib_phase = 3.0 * phi - twist
            rib_h = math.cos(rib_phase)          # +1 on thick rib crest, -1 in deep groove between ribs
            rib_slope = -math.sin(rib_phase)     # surface normal tilt left/right from rib curvature

            # Combine cylinder normal + helical rib normal + 3/4 shoulder upward normal for top-left lighting!
            nx = u * 0.65 + rib_slope * 0.52
            # Shoulder tilts upward toward viewer in upper 38% of body (3/4 top plane of carboy shoulder!)
            ny = -0.58 if t > 0.64 else (-0.25 + (0.64 - t) * 0.45)
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, u * u))) * (0.75 + 0.25 * max(0.0, rib_h))

            # Light vector from top-left-front: (-0.55, -0.55, 0.63)
            ndotl = (-0.55 * nx) + (-0.55 * ny) + (0.63 * nz)

            # Deep groove valley crease between the three thick glass ribs
            if rib_h < -0.68:
                col = B[0] if u > 0.15 else B[1]
            elif rib_h < -0.25:
                # Shaded flank of rib
                col = B[1] if u > 0.0 else B[2]
            else:
                # Thick rounded glass rib body!
                # Add translucent internal glass refraction (bright cobalt glow on rib crests, extra bright on top-left shoulder)
                lum = ndotl + 0.22 * rib_h + (0.16 if t > 0.68 else 0.0)
                if lum > 0.96 and u < 0.25:
                    col = G[6]  # sharp icy glass specular streak along rib crest!
                elif lum > 0.76:
                    col = B[5]
                elif lum > 0.54:
                    col = B[4]
                elif lum > 0.30:
                    col = B[3]
                elif lum > 0.08:
                    col = B[2]
                else:
                    col = B[1]

            # Fresnel rim reflection on right glass edge (1px inset from dark outline) so thick glass reads cylindrical
            if x == ix1 - 1 and rib_h > -0.3 and 18 <= y <= 36:
                col = B[3]
            # Crisp dark bottom junction crease where twisted ribs seat onto the broad flat foot
            if y == 40 and abs(x - 15.5) < 8.5:
                col = B[0] if rib_h < -0.2 else B[1]

            put(img, x, y, col)

    # Enhance 3/4 perspective on upper shoulder top-plane ellipse (y=12..16):
    # Add an explicit elliptical shoulder collar/ring view at y=11..14 so the top plane of the bottle body is unmistakably 3/4!
    draw_ellipse_filled(img, 15.5, 13.0, 5.5, 2.2, B[2])
    draw_ellipse_filled(img, 15.5, 12.8, 4.7, 1.7, B[4])
    # Outline back/sides of collar ring
    for x in range(10, 22):
        for y in range(10, 16):
            dx = (x - 15.5) / 5.6
            dy = (y - 12.6) / 2.3
            d = dx * dx + dy * dy
            if 0.76 <= d <= 1.08:
                if y <= 13:
                    put(img, x, y, B[0])
                elif y == 14:
                    put(img, x, y, B[5] if x < 16 else B[3])
                elif y == 15:
                    put(img, x, y, B[1])

    # Short thick glass neck rising from collar (x=11..20, y=8..12)
    fill_rect(img, 11, 8, 20, 12, B[2])
    for y in range(8, 13):
        put(img, 11, y, B[0])
        put(img, 20, y, B[0])
        put(img, 12, y, B[4])
        put(img, 13, y, B[5])
        put(img, 14, y, B[4])
        put(img, 15, y, B[3])
        put(img, 16, y, B[2])
        put(img, 17, y, B[1])
        put(img, 18, y, B[1])
        put(img, 19, y, B[2])  # right glass rim bounce

    # Heavy flared square-ish lip/flange around bottle mouth (x=9..22, y=7..10) in 3/4 view
    fill_rect(img, 9, 7, 22, 10, B[0])
    fill_rect(img, 10, 7, 21, 8, B[4])   # top flat plane of glass mouth flange
    fill_rect(img, 10, 7, 15, 7, B[5])   # top-left lit flange plane
    put(img, 11, 8, G[6])
    put(img, 12, 8, G[6])
    fill_rect(img, 10, 9, 15, 9, B[3])   # front vertical face of mouth flange (left)
    fill_rect(img, 16, 9, 21, 9, B[1])   # front vertical face of mouth flange (right)

    # ---------------------------------------------------------
    # 3. SQUAT SQUARE STOPPER (y=2..8, x=10..21)
    # A chunky, unmistakable squat square stopper seated into the neck in strict 3/4 top-down perspective:
    # Distinct rectangular/square top plane (y=2..5, x=10..21) + squat front square block face (y=5..7)
    # Rendered in pale frosted sea-glass / cool stone-glass (`glass` & `coolwhite` or frosted cobalt `glass` ramp)
    # so the stopper's square geometry contrasts crisply against the deep cobalt neck while staying true glass!
    # ---------------------------------------------------------
    GL = PAL["glass"]
    # Outer dark glass outline of squat square stopper (x=10..21, y=2..8)
    fill_rect(img, 10, 2, 21, 7, GL[0])
    # Slight tapered plug base entering mouth at y=8 (x=12..19)
    fill_rect(img, 11, 7, 20, 8, GL[0])
    fill_rect(img, 12, 7, 15, 7, GL[3])
    fill_rect(img, 16, 7, 19, 7, GL[1])

    # Top plane of squat square stopper (3/4 perspective rectangle: x=11..20, y=3..4)
    fill_rect(img, 11, 3, 20, 4, GL[5])
    fill_rect(img, 11, 3, 17, 3, GL[6])  # bright top-left highlight edge on square top plane
    put(img, 11, 4, GL[6])
    put(img, 12, 4, GL[6])
    # Subtle beveled square center dimple/facet on top of stopper
    fill_rect(img, 14, 3, 17, 4, GL[4])
    put(img, 14, 3, GL[5])

    # Front vertical face of squat square stopper (x=11..20, y=5..6)
    fill_rect(img, 11, 5, 15, 6, GL[4])  # lit left half of square front face
    fill_rect(img, 16, 5, 20, 6, GL[2])  # shaded right half of square front face
    put(img, 11, 5, GL[6])               # crisp front-left corner specular glint
    put(img, 12, 5, GL[5])
    put(img, 20, 5, GL[1])
    put(img, 20, 6, GL[1])

    # Knock out 4 extreme corners by 1px only if needed? Keep crisp 90-degree square corners on top/sides so it reads unmistakably SQUARE!
    # Just step back top corners by 1px in y to convey slight 3/4 foreshortening of a square block:
    put(img, 10, 2, (0, 0, 0, 0))
    put(img, 21, 2, (0, 0, 0, 0))
    put(img, 11, 2, GL[0])
    put(img, 20, 2, GL[0])
    put(img, 10, 3, GL[0])
    put(img, 21, 3, GL[0])

    return img


def verify_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-layered-pigment-bin", (32, 32), build_pigment_bin()),
        ("fa-split-lemon", (32, 16), build_split_lemon()),
        ("fa-spiral-glass-carboy", (32, 48), build_spiral_carboy()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()