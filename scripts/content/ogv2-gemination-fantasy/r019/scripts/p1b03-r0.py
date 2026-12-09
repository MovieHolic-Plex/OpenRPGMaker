import sys
import os
import math
import random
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


def set_px(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def validate_image(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x},{y})")


def draw_seedpod_skiff():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    fol = RAMP["foliage"]
    cr = RAMP["cream"]
    wd = RAMP["wood"]
    shd = RAMP["asphalt"][1]
    shd_soft = RAMP["asphalt"][2]

    # Contact shadow along ground
    for x in range(5, 43):
        set_px(img, x, 14, shd)
    for x in range(8, 40):
        set_px(img, x, 15, shd_soft)
    set_px(img, 4, 13, shd_soft)
    set_px(img, 43, 13, shd_soft)

    # Hull cross-section profile per x (back rim, front rim, bottom keel)
    for x in range(1, 47):
        dx = abs(x - 23.5) / 22.5  # 0 at center, 1 at tips
        if dx > 0.88:
            # Pointed curled tips
            tip_t = (dx - 0.88) / 0.12
            if x < 24:
                if x == 1:
                    ys = [2, 3]
                elif x == 2:
                    ys = [1, 2, 3, 4, 5]
                else:
                    ys = [2, 3, 4, 5, 6, 7]
            else:
                if x == 46:
                    ys = [2, 3]
                elif x == 45:
                    ys = [1, 2, 3, 4, 5]
                else:
                    ys = [2, 3, 4, 5, 6, 7]
            for y in ys:
                if y == min(ys) or y == max(ys) or x in (1, 46):
                    set_px(img, x, y, fol[0])
                elif y == min(ys) + 1:
                    set_px(img, x, y, fol[5] if x < 24 else fol[4])
                else:
                    set_px(img, x, y, fol[3] if x < 24 else fol[2])
            continue

        # Main pod body: 3/4 view top plane (open interior) + curved front hull
        back_y = int(round(4.0 - 1.5 * (dx ** 2)))
        front_rim_y = int(round(8.2 - 2.2 * (dx ** 2)))
        keel_y = int(round(13.6 - 4.8 * (dx ** 2.2)))

        # Back rim (top edge of far wall)
        set_px(img, x, back_y, fol[0])
        if front_rim_y - back_y >= 2:
            set_px(img, x, back_y + 1, fol[5] if x < 34 else fol[4])

        # Open interior top plane (cream fibrous lining)
        for y in range(back_y + 2, front_rim_y):
            if y == back_y + 2:
                # Top-left light falls inside the far wall's lower half / shadow under back lip
                c = cr[3] if x < 32 else cr[2]
            else:
                c = cr[5] if x < 30 else cr[4]
            set_px(img, x, y, c)

        # Near/front lip (bright green highlight catching top-left light)
        set_px(img, x, front_rim_y, fol[6] if x < 28 else (fol[5] if x < 38 else fol[4]))

        # Front hull outer face (volume & pod ribbing)
        for y in range(front_rim_y + 1, keel_y + 1):
            if y == keel_y:
                set_px(img, x, y, fol[0])
            elif y == keel_y - 1:
                set_px(img, x, y, fol[1] if x > 18 else fol[2])
            elif y == front_rim_y + 1:
                set_px(img, x, y, fol[4] if x < 30 else fol[3])
            else:
                # Subtle longitudinal pod seam ridge
                if y == front_rim_y + 2 and 8 <= x <= 39:
                    set_px(img, x, y, fol[3] if x < 26 else fol[2])
                else:
                    set_px(img, x, y, fol[2] if x < 30 else fol[1])

    # Three distinct cream seed hollows along the open top plane (left, middle-left, right; twig sits center)
    # Place hollows at x=12, x=20, x=34? Wait: "three cream seed hollows along the top, and a single twig thwart across the middle"
    # Let's place 3 clear seed hollows at x=13, x=24 (partially under thwart or flanking?), actually x=12, x=24, x=35 with thwart at x=23..25 or hollows at 12, 20, 34!
    # Wait: if hollows are at x=12, x=24, x=36 and twig thwart crosses at x=28 or x=23? "across the middle" = x=23..25!
    # If twig thwart is across the middle (x=23..25), three hollows at x=13, x=23 (visible around thwart) or x=12, x=19, x=33?
    # Even better: make the pod have 3 recessed oval seed hollows at x=13, x=24, x=35, and the twig thwart bridges across the middle from back rim (x=23, y=3) to front rim (x=25, y=8), slightly diagonal in 3/4 view so the middle hollow peaks cleanly beside it, OR hollows at x=12 (left), x=20 (mid-left), x=34 (right) — wait: 3 hollows symmetric: 12, 24, 36, with thwart at x=21..22 or thwart right over middle (x=24) leaving hollows clearly visible at x=13, x=20? No, 3 hollows at x=13, x=24, x=35 where x=13 (width 6: 10..15), x=24 (width 6: 21..26), x=35 (width 6: 32..37), and twig thwart is 2px wide at x=23..24 bridging y=3..9! Wait—if thwart covers 23..24, hollow 21..26 might get split. Instead, make hollows at x=11..16, x=27..32, x=35..39? No, what if the 3 hollows are at x=10..15, x=18..22, x=31..36 and thwart is at x=24..26! Let's check: that gives 3 completely unobstructed oval cream seed hollows AND a centered twig thwart across the middle!
    hollows = [(12, 6, 3), (20, 6, 2), (34, 6, 3)]
    for cx, cy, rx in hollows:
        for hx in range(cx - rx, cx + rx + 1):
            for hy in range(cy - 1, cy + 2):
                dist = ((hx - cx) / (rx + 0.4)) ** 2 + ((hy - cy) / 1.5) ** 2
                if dist <= 1.0:
                    if hy == cy - 1:
                        # Top/left inner wall of hollow is in shadow
                        set_px(img, hx, hy, cr[1] if hx <= cx else cr[2])
                    elif hy == cy:
                        set_px(img, hx, hy, cr[2] if hx < cx else cr[3])
                    else:
                        # Bottom lip of hollow catches light
                        set_px(img, hx, hy, cr[6] if hx >= cx else cr[5])
        # Rim ring highlight around hollow
        for hx in range(cx - rx, cx + rx + 1):
            set_px(img, hx, cy - 2, cr[4])

    # Single twig thwart across the middle (x=25..27, angled 1px for 3/4 perspective, knotted bark)
    # Spans from back rim y=3 down to front rim y=8
    for ty in range(3, 9):
        tx = 25 if ty < 6 else 26
        set_px(img, tx - 1, ty, wd[0])
        set_px(img, tx, ty, wd[5] if ty in (4, 5) else wd[4])
        set_px(img, tx + 1, ty, wd[3] if ty < 6 else wd[2])
        set_px(img, tx + 2, ty, wd[0])
    # Twig end caps resting over the rims
    set_px(img, 25, 2, wd[0])
    set_px(img, 26, 2, wd[0])
    set_px(img, 25, 3, wd[6])
    set_px(img, 26, 8, wd[5])
    set_px(img, 27, 8, wd[2])
    set_px(img, 26, 9, wd[0])
    set_px(img, 27, 9, wd[0])
    # Tiny twig stub/knot on side
    set_px(img, 28, 5, wd[4])
    set_px(img, 28, 6, wd[0])
    set_px(img, 29, 5, wd[0])

    # Clean up curl tips highlight pixels so they sparkle at 1x
    set_px(img, 2, 1, fol[0])
    set_px(img, 3, 1, fol[0])
    set_px(img, 2, 2, fol[6])
    set_px(img, 3, 2, fol[5])
    set_px(img, 45, 1, fol[0])
    set_px(img, 44, 1, fol[0])
    set_px(img, 44, 2, fol[5])
    set_px(img, 45, 2, fol[3])

    return img


def draw_thimble_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = RAMP["steel"]
    cw = RAMP["coolwhite"]
    so = RAMP["soil"]
    pk = RAMP["pink"]
    fl = RAMP["foliage"]
    shd = RAMP["asphalt"][1]
    shd2 = RAMP["asphalt"][2]

    # Contact shadow under tapered base (cx=16, cy=28, rx=9, ry=2.5)
    for y in range(26, 31):
        for x in range(5, 28):
            d = ((x - 16.5) / 10.0) ** 2 + ((y - 28.2) / 2.4) ** 2
            if d <= 1.0:
                set_px(img, x, y, shd if d < 0.72 else shd2)

    # Oversized silver thimble standing open-end upward
    # Top rim ellipse centered at (16, 13), rx=10.5, ry=3.8 (gives ~8px visible top plane!)
    # Base ellipse centered at (16, 27), rx=7.5, ry=2.4 (tapered front)
    cx = 15.5
    top_cy = 13.0
    base_cy = 26.5

    # Draw tapered body front face from y=13 to y=29
    for y in range(13, 30):
        t = max(0.0, min(1.0, (y - top_cy) / (base_cy - top_cy)))
        rx = 10.5 * (1.0 - t) + 7.6 * t
        ry_curve = 3.5 * (1.0 - t) + 2.5 * t
        for x in range(3, 29):
            dx = (x - cx) / rx
            if abs(dx) <= 1.0:
                # Bottom curve cutoff
                bot_limit = base_cy + 2.4 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 7.8) ** 2))
                if y > bot_limit + 0.5:
                    continue
                # Cylinder shading from top-left light (bright highlight at dx ~ -0.45)
                if abs(dx) > 0.90 or y >= bot_limit - 0.5:
                    col = st[0]
                elif dx < -0.68:
                    col = st[3]
                elif dx < -0.25:
                    col = cw[5] if dx > -0.52 else st[6]
                elif dx < 0.18:
                    col = st[5]
                elif dx < 0.55:
                    col = st[4]
                elif dx < 0.80:
                    col = st[2]
                else:
                    col = st[1]
                set_px(img, x, y, col)

    # Molded base bead / foot ring at bottom of thimble
    for x in range(8, 24):
        dx = (x - cx) / 7.8
        if abs(dx) <= 1.0:
            by = int(round(base_cy + 2.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            set_px(img, x, by, st[0])
            if abs(dx) < 0.88:
                c_ring = cw[5] if -0.55 < dx < -0.15 else (st[5] if dx < 0.25 else st[2])
                set_px(img, x, by - 1, c_ring)

    # Three broad rows of dimples catching light on its tapered front
    # Row y offsets follow the front ellipse curve!
    row_configs = [
        (17.2, 9.2, [-6, -3, 0, 3, 6]),
        (20.4, 8.5, [-5, -2, 1, 4, 7]),
        (23.6, 7.9, [-5, -2, 1, 4]),
    ]
    for base_y, row_rx, offsets in row_configs:
        for ox in offsets:
            dcx = int(round(cx + ox))
            ndx = (dcx - cx) / row_rx
            if abs(ndx) > 0.78:
                continue
            dcy = int(round(base_y + 1.8 * math.sqrt(max(0.0, 1.0 - ndx * ndx))))
            # 2x2 recessed dimple: dark top-left inner shadow, bright bottom-right specular catch-light
            shadow_c = st[1] if ndx > 0.1 else st[2]
            mid_c = st[3] if ndx > 0.2 else st[4]
            catch_c = cw[5] if ndx < 0.35 else st[6]
            set_px(img, dcx, dcy, shadow_c)
            set_px(img, dcx + 1, dcy, mid_c)
            set_px(img, dcx, dcy + 1, mid_c)
            set_px(img, dcx + 1, dcy + 1, catch_c)

    # Rolled top silver rim (thick collar around open end) & dark soil top plane
    for y in range(9, 18):
        for x in range(4, 28):
            outer_d = ((x - cx) / 10.8) ** 2 + ((y - top_cy) / 4.0) ** 2
            inner_d = ((x - cx) / 8.8) ** 2 + ((y - (top_cy + 0.2)) / 2.8) ** 2
            if outer_d <= 1.0:
                if outer_d > 0.80:
                    # Outer rim outline / highlight lip
                    if y < top_cy and x < cx + 3:
                        set_px(img, x, y, st[0] if outer_d > 0.90 else cw[5])
                    else:
                        set_px(img, x, y, st[0])
                elif inner_d > 1.0:
                    # Rolled metallic lip thickness
                    if y <= top_cy:
                        c = cw[5] if x < cx else st[5]
                    else:
                        c = cw[5] if x < cx + 2 else st[4]
                    set_px(img, x, y, c)
                else:
                    # Dark soil filling the open top!
                    # Mound slightly higher near center (15.5, 13)
                    sd = ((x - cx) / 7.5) ** 2 + ((y - 12.8) / 2.2) ** 2
                    if y < 11.5:
                        sc = so[0]  # back rim cast shadow on soil
                    elif sd < 0.45:
                        sc = so[3] if (x + y) % 2 == 0 else so[2]
                    elif (x * 3 + y * 5) % 7 == 0:
                        sc = so[4]  # tiny soil crumb highlight
                    else:
                        sc = so[1] if x > cx + 2 else so[2]
                    set_px(img, x, y, sc)

    # Reinforce front silver rim underline so lip reads crisp above dimples
    for x in range(6, 26):
        dx = (x - cx) / 10.5
        if abs(dx) <= 0.92:
            ry_front = int(round(top_cy + 3.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            set_px(img, x, ry_front, st[1] if dx > 0 else st[2])
            set_px(img, x, ry_front - 1, cw[5] if dx < 0.2 else st[5])

    # Broad curving tulip leaves emerging from soil at base of stem
    # Left arching leaf
    left_leaf = [
        (14, 13, fl[1]), (13, 13, fl[2]), (12, 12, fl[4]), (11, 12, fl[5]),
        (10, 11, fl[5]), (9, 11, fl[6]), (8, 11, fl[4]),
        (13, 12, fl[5]), (12, 11, fl[6]), (11, 11, fl[0]), (10, 10, fl[0]),
        (9, 10, fl[0]), (8, 10, fl[0]), (7, 11, fl[0]),
        (8, 12, fl[0]), (9, 12, fl[2]), (10, 12, fl[3]), (11, 13, fl[0]), (12, 13, fl[0])
    ]
    for lx, ly, lc in left_leaf:
        set_px(img, lx, ly, lc)

    # Right cupping leaf
    right_leaf = [
        (17, 13, fl[1]), (18, 13, fl[2]), (19, 12, fl[3]), (20, 12, fl[4]),
        (21, 11, fl[4]), (22, 10, fl[5]), (22, 11, fl[3]),
        (18, 12, fl[4]), (19, 11, fl[5]), (20, 11, fl[5]), (21, 10, fl[0]),
        (22, 9, fl[0]), (23, 10, fl[0]), (23, 11, fl[0]),
        (21, 12, fl[0]), (20, 13, fl[0]), (19, 13, fl[1])
    ]
    for lx, ly, lc in right_leaf:
        set_px(img, lx, ly, lc)

    # Stout tulip stem rising from soil center (x=15..16, y=8..13)
    for sy in range(8, 14):
        set_px(img, 14, sy, fl[0])
        set_px(img, 15, sy, fl[5] if sy < 11 else fl[4])
        set_px(img, 16, sy, fl[3] if sy < 12 else fl[2])
        set_px(img, 17, sy, fl[0])
    # Calyx base under tulip cup
    set_px(img, 15, 8, fl[4])
    set_px(img, 16, 8, fl[2])

    # One plump pink tulip blossom (y=1..8, x=11..20) in 3/4 view showing top petal opening!
    # Cup silhouette
    tulip_rows = {
        1: (13, 18),
        2: (12, 19),
        3: (11, 20),
        4: (11, 20),
        5: (11, 20),
        6: (12, 19),
        7: (13, 18),
        8: (14, 17),
    }
    for ty, (x0, x1) in tulip_rows.items():
        for tx in range(x0, x1 + 1):
            if tx == x0 or tx == x1 or (ty == 8 and tx in (14, 17)):
                set_px(img, tx, ty, pk[0])
            elif ty == 1:
                # Three tulip petal tips along top crown
                if tx in (13, 15, 16, 18):
                    set_px(img, tx, ty, pk[0])
                else:
                    set_px(img, tx, ty, pk[4])
            elif ty == 2:
                # Top opening of tulip cup (3/4 perspective into blossom!)
                if tx in (14, 17):
                    set_px(img, tx, ty, pk[5])
                elif tx in (15, 16):
                    set_px(img, tx, ty, RAMP["yellow"][4])  # peek of golden stamen inside cup
                else:
                    set_px(img, tx, ty, pk[4])
            elif ty == 3:
                # Front petal rim overlap
                if tx in (12, 13):
                    set_px(img, tx, ty, pk[5])
                elif tx in (14, 15, 16):
                    set_px(img, tx, ty, pk[4])
                elif tx == 17:
                    set_px(img, tx, ty, pk[2])
                else:
                    set_px(img, tx, ty, pk[3])
            else:
                # Rounded plump overlapping front petals
                if tx <= 13:
                    set_px(img, tx, ty, pk[5] if ty <= 5 else pk[4])
                elif tx <= 16:
                    # Center front petal with soft crease
                    if tx == 14 and ty in (4, 5, 6):
                        set_px(img, tx, ty, pk[2])
                    else:
                        set_px(img, tx, ty, pk[4] if ty <= 5 else pk[3])
                elif tx <= 18:
                    if tx == 17 and ty in (4, 5):
                        set_px(img, tx, ty, pk[2])
                    else:
                        set_px(img, tx, ty, pk[3] if ty <= 5 else pk[2])
                else:
                    set_px(img, tx, ty, pk[1])

    # Crisp petal tip notches at y=1..2
    set_px(img, 12, 1, (0, 0, 0, 0))
    set_px(img, 19, 1, (0, 0, 0, 0))
    set_px(img, 13, 1, pk[0])
    set_px(img, 14, 1, pk[0])
    set_px(img, 15, 1, pk[0])
    set_px(img, 16, 1, pk[0])
    set_px(img, 17, 1, pk[0])
    set_px(img, 18, 1, pk[0])
    set_px(img, 14, 2, pk[5])
    set_px(img, 13, 2, pk[5])
    set_px(img, 18, 2, pk[3])

    return img


def draw_dandelion_puff():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fl = RAMP["foliage"]
    ms = RAMP["moss"]
    cr = RAMP["cream"]
    wh = RAMP["white"]
    wd = RAMP["wood"]
    st_shd = RAMP["asphalt"][1]
    st_shd2 = RAMP["asphalt"][2]

    # 1. Ground contact shadow under low rosette of leaves (y=38..46, x=3..29)
    for y in range(38, 47):
        for x in range(2, 30):
            d = ((x - 16.0) / 13.5) ** 2 + ((y - 42.5) / 4.2) ** 2
            if d <= 1.0:
                set_px(img, x, y, st_shd if d < 0.72 else st_shd2)

    # 2. Low rosette of jagged dandelion leaves ("lion's tooth" lobes radiating in 3/4 view)
    def draw_jagged_leaf(angle_deg, length, width_scale, shade_shift):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        # Sample dense grid around rosette center (16, 40)
        for y in range(32, 47):
            for x in range(1, 31):
                # Transform into leaf local coords (foreshortened vertically by 0.55 for 3/4 top-down plane)
                dx = x - 16.0
                dy = (y - 40.5) / 0.55
                u = dx * ca + dy * sa  # distance along midrib
                v = -dx * sa + dy * ca  # perpendicular distance
                if 1.0 <= u <= length:
                    # Sawtooth / runcinate jagged dandelion margin
                    t = u / length
                    saw = 0.65 + 0.42 * abs(((t * 3.2) % 1.0) - 0.5) * 2.0
                    # Sharp backward-pointing teeth notches
                    tooth_phase = (t * 3.0) % 1.0
                    if 0.18 < tooth_phase < 0.36 and t < 0.85:
                        saw *= 0.52
                    half_w = width_scale * math.sin(math.pi * (t ** 0.75)) * saw
                    if abs(v) <= half_w + 0.85:
                        if abs(v) > half_w - 0.25 or u > length - 0.9:
                            set_px(img, x, y, fl[0])
                        elif abs(v) < 0.65 and t < 0.82:
                            # Pale midrib vein
                            set_px(img, x, y, ms[5] if shade_shift >= 0 else ms[4])
                        else:
                            # Lit upper-left leaf blade vs shaded lower-right blade
                            idx = 4 + shade_shift + (-1 if v > 0.3 else 1 if v < -0.3 else 0)
                            idx = max(1, min(6, idx))
                            set_px(img, x, y, fl[idx])

    # Back leaves first, then side leaves, then overlapping front leaves
    back_leaves = [
        (-135, 12.5, 3.6, 0),
        (-95, 10.5, 3.2, -1),
        (-45, 12.0, 3.5, -1),
        (172, 13.5, 3.8, 1),
        (8, 13.5, 3.8, -1),
    ]
    front_leaves = [
        (142, 13.5, 4.0, 1),
        (102, 11.5, 3.6, 0),
        (52, 12.5, 3.8, -1),
    ]
    for params in back_leaves:
        draw_jagged_leaf(*params)
    for params in front_leaves:
        draw_jagged_leaf(*params)

    # Rosette crown center shadow
    for y in range(39, 42):
        for x in range(14, 19):
            set_px(img, x, y, fl[1] if y == 41 else fl[2])

    # 3. Stout bowed stem rising from rosette (16, 40) bowing left to x=11.5 at mid-height, up to receptacle (15, 22)
    # Note: Hollow dandelion scape often has warm brownish-olive/mossy-green tint
    for y in range(21, 42):
        t = (y - 21) / 20.0  # 0 at top (y=21), 1 at base (y=41)
        # Smooth bow to the left
        stem_cx = 15.5 * (1 - t) + 16.0 * t - 4.2 * math.sin(math.pi * t)
        x0 = int(round(stem_cx - 2.0))
        x1 = int(round(stem_cx + 2.0))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                set_px(img, x, y, ms[0])
            elif x == x0 + 1:
                set_px(img, x, y, ms[5] if y > 24 else ms[3])
            elif x == x0 + 2:
                set_px(img, x, y, ms[4] if y > 24 else ms[2])
            else:
                set_px(img, x, y, ms[2] if y > 23 else ms[1])

    # Green calyx / reflexed bracts hugging the base of the puff at (15, 22..24)
    bracts = [
        (13, 23, fl[4]), (14, 23, fl[5]), (15, 23, fl[4]), (16, 23, fl[3]), (17, 23, fl[2]),
        (12, 24, fl[0]), (13, 24, fl[3]), (14, 24, fl[0]), (16, 24, fl[0]), (17, 24, fl[1]), (18, 24, fl[0]),
        (12, 23, fl[0]), (18, 23, fl[0])
    ]
    for bx, by, bc in bracts:
        set_px(img, bx, by, bc)

    # 4. Round ivory puff (center=(16, 13), radius=11.2) with ONE WEDGE MISSING from the right side!
    # Missing wedge exposes the inner pincushion receptacle & radiating pappus stalks inside the sphere!
    pcx, pcy = 15.5, 13.0
    pr = 11.4

    random.seed(42)
    for y in range(1, 26):
        for x in range(3, 29):
            dx = x - pcx
            dy = y - pcy
            dist = math.hypot(dx, dy)
            if dist > pr:
                continue

            # Angle in degrees: 0 is right (+x), -90 is top, +90 is bottom
            ang = math.degrees(math.atan2(dy, dx))

            # Missing wedge on the right side (-28 deg to +32 deg) cut deep toward the core (dist > 3.2)
            in_wedge = (-28.0 <= ang <= 32.0) and (dx > 2.0)
            if in_wedge:
                continue

            # Scalloped fluffy outer contour so it reads like airy seed tufts, not a billiard ball
            fluff_bump = 0.45 * math.sin(ang * 0.31) + 0.3 * math.cos(ang * 0.53)
            eff_r = pr - 0.4 + fluff_bump
            if dist > eff_r:
                continue

            # Check if this pixel lies on the cut wedge wall (interior cross-section of the puff!)
            near_upper_cut = (-38.0 <= ang < -28.0) and (dx > 2.2) and (dist < eff_r - 1.0)
            near_lower_cut = (32.0 < ang <= 44.0) and (dx > 2.2) and (dist < eff_r - 1.0)

            if dist > eff_r - 1.05:
                # Outer outline of ivory puff (using cream[0] / white[0], darker on bottom-right)
                set_px(img, x, y, cr[0] if (dx + dy > 2) else cr[1])
            elif near_upper_cut:
                # Upper interior wall of missing wedge (shaded cutaway showing radial stalks)
                if int(round(dist)) % 2 == 0:
                    set_px(img, x, y, cr[3])
                else:
                    set_px(img, x, y, cr[2])
            elif near_lower_cut:
                # Lower interior floor of missing wedge (catches top-left light on exposed fluff plane!)
                if int(round(dist)) % 2 == 0:
                    set_px(img, x, y, cr[5])
                else:
                    set_px(img, x, y, cr[4])
            else:
                # 3/4 top-left spherical volume shading for ivory puff + airy tufted texture
                # Light source direction: (-0.6, -0.7)
                nx = dx / pr
                ny = dy / pr
                nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                light = -0.52 * nx - 0.62 * ny + 0.58 * nz

                # Tufted pappus umbrella texture pattern
                tuft = ((x * 7 + y * 11) % 5 == 0) or ((x + y) % 3 == 0 and light > 0.45)

                if light > 0.74:
                    c = wh[6] if tuft else cr[6]
                elif light > 0.50:
                    c = cr[6] if tuft else cr[5]
                elif light > 0.22:
                    c = cr[5] if tuft else cr[4]
                elif light > -0.05:
                    c = cr[4] if tuft else cr[3]
                else:
                    c = cr[2] if light > -0.28 else cr[1]
                set_px(img, x, y, c)

    # Outline the cut wedge edges cleanly with dark cream ramp shade so the missing slice is unmistakable at 1x
    for r_step in range(3, 12):
        # Upper wedge cut line (-28 deg)
        ux = int(round(pcx + r_step * math.cos(math.radians(-28))))
        uy = int(round(pcy + r_step * math.sin(math.radians(-28))))
        if math.hypot(ux - pcx, uy - pcy) <= pr - 0.5:
            set_px(img, ux, uy, cr[1] if r_step < 9 else cr[0])
        # Lower wedge cut line (+32 deg)
        lx = int(round(pcx + r_step * math.cos(math.radians(32))))
        ly = int(round(pcy + r_step * math.sin(math.radians(32))))
        if math.hypot(lx - pcx, ly - pcy) <= pr - 0.5:
            set_px(img, lx, ly, cr[1] if r_step < 8 else cr[0])

    # Exposed golden-tan receptacle core ("pincushion" seed head center) visible inside the missing wedge!
    core_pixels = [
        (15, 12, wd[2]), (16, 12, wd[4]), (17, 12, wd[5]),
        (15, 13, wd[3]), (16, 13, RAMP["straw"][4]), (17, 13, RAMP["straw"][5]), (18, 13, wd[3]),
        (15, 14, wd[1]), (16, 14, wd[3]), (17, 14, wd[4]),
    ]
    for cx_p, cy_p, cc in core_pixels:
        set_px(img, cx_p, cy_p, cc)

    # Delicate individual seed stalks (achene + pappus spokes) radiating around the cutaway & puff interior
    spokes = [
        # Radiating spokes visible along the wedge walls
        [(18, 11, cr[3]), (19, 10, cr[5]), (20, 10, cr[6])],
        [(18, 15, cr[3]), (19, 15, cr[5]), (20, 16, cr[6])],
        # Subtle starry pappus umbrellas dotting the lit top-plane of the puff
        [(12, 7, wh[6]), (11, 7, cr[4]), (12, 8, cr[4])],
        [(16, 6, wh[6]), (16, 7, cr[4])],
        [(9, 11, wh[6]), (10, 11, cr[4])],
        [(13, 11, wh[6]), (13, 12, cr[4])],
        [(10, 15, cr[6]), (11, 15, cr[3])],
        [(14, 17, cr[5]), (14, 16, cr[3])],
    ]
    for grp in spokes:
        for sx, sy, sc in grp:
            set_px(img, sx, sy, sc)

    # Tiny floating detached seed parachute drifting just outside the missing wedge (x=27..29, y=12..14)
    # Keeps within 32x48 canvas and reinforces the missing wedge story!
    set_px(img, 26, 14, wd[3])      # tiny brown seed achene
    set_px(img, 27, 13, cr[3])      # fine stalk
    set_px(img, 28, 12, cr[6])      # white pappus tuft center
    set_px(img, 28, 11, cr[5])
    set_px(img, 29, 12, cr[5])
    set_px(img, 27, 12, cr[1])
    set_px(img, 28, 13, cr[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fairy-seedpod-skiff": (draw_seedpod_skiff(), (48, 16)),
        "fa-fairy-thimble-planter": (draw_thimble_planter(), (32, 32)),
        "fa-fairy-dandelion-puff": (draw_dandelion_puff(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()