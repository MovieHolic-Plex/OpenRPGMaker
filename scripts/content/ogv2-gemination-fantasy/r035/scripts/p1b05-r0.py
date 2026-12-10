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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / max(0.01, rx)
            dy = (y - cy) / max(0.01, ry)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: Unauthorized RGB {(r, g, b)} at ({x}, {y})")


def draw_mushroom_cap(img, cx, cy, rx, ry, tilt=0.0):
    c = PAL["cream"]
    # Draw filled dome with top-left light source and organic cap curvature
    for y in range(int(cy - ry - 2), int(cy + ry + 2)):
        for x in range(int(cx - rx - 2), int(cx + rx + 2)):
            dx = (x - cx)
            dy = (y - cy) - tilt * (dx / max(1.0, rx))
            # Slightly flatter underside, domed upper half
            ry_eff = ry * 1.15 if dy < 0 else ry * 0.65
            dist2 = (dx / rx) ** 2 + (dy / ry_eff) ** 2
            if dist2 <= 1.0:
                # Check if outline pixel (8-neighbor test implicitly by normalized radius)
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - cx)
                    ndy = (y + oy - cy) - tilt * (ndx / max(1.0, rx))
                    nry = ry * 1.15 if ndy < 0 else ry * 0.65
                    if (ndx / rx) ** 2 + (ndy / nry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, c[0])
                else:
                    # Lighting vector from top-left (-0.6, -0.75)
                    nx = dx / rx
                    ny = dy / ry_eff
                    light = -0.55 * nx - 0.75 * ny
                    if dy > ry_eff * 0.35:
                        col = c[1]  # curled underside lip shadow
                    elif light > 0.48:
                        col = c[6]
                    elif light > 0.18:
                        col = c[5]
                    elif light > -0.15:
                        col = c[4]
                    elif light > -0.45:
                        col = c[3]
                    else:
                        col = c[2]
                    put_px(img, x, y, col)


def make_mushroom_mine_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    soil = PAL["soil"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 25, 29, 19.5, 2.2, ink[0])
    fill_ellipse(img, 25, 28.5, 16.5, 1.4, ink[1])

    # 2. Rear axle & hint of back wheels (3/4 depth)
    d.rectangle([13, 25, 36, 26], fill=kuro[0])

    # 3. Squat wooden mine cart body (3/4 view with sloping rim)
    # Left end goes higher (y=11..13), slopes down toward right end (y=14..16)
    # Back inner wall & dark earth/bedding visible inside rim
    back_rim_pts = [(7, 11), (22, 9), (41, 12), (38, 16), (10, 14)]
    d.polygon(back_rim_pts, fill=dwood[1], outline=wood[0])

    # Dark mine soil / substrate inside cart bed
    bed_pts = [(10, 12), (23, 10), (38, 13), (36, 16), (11, 15)]
    d.polygon(bed_pts, fill=soil[1])
    for sx, sy in [(14, 13), (18, 12), (26, 12), (31, 13), (34, 14)]:
        put_px(img, sx, sy, soil[2])

    # Thick mushroom stems rising out of the dark cart bed before front wall overlaps
    # Left big mushroom stem
    d.rectangle([13, 11, 18, 16], fill=cream[3], outline=cream[0])
    d.rectangle([14, 11, 15, 15], fill=cream[4])
    # Center-back mushroom stem
    d.rectangle([24, 9, 28, 14], fill=cream[2], outline=cream[0])
    d.rectangle([25, 9, 26, 13], fill=cream[4])
    # Right mushroom stem
    d.rectangle([32, 12, 36, 16], fill=cream[3], outline=cream[0])
    d.rectangle([33, 12, 34, 15], fill=cream[4])

    # 4. Three broad cream mushroom caps rising above the sloping rim
    # Back-middle cap first (partially behind left & right caps)
    draw_mushroom_cap(img, 26.0, 7.2, 8.2, 4.8, tilt=-0.4)
    # Subtle gill / spot texture on middle cap
    for px, py, sh in [(23, 5, 6), (24, 5, 6), (28, 7, 3), (30, 8, 2), (25, 9, 2)]:
        put_px(img, px, py, cream[sh])

    # Right broad cap (sloping right side of cart)
    draw_mushroom_cap(img, 35.5, 10.5, 8.0, 4.6, tilt=0.8)
    for px, py, sh in [(33, 8, 6), (34, 8, 6), (38, 10, 3), (40, 11, 2), (35, 12, 2)]:
        put_px(img, px, py, cream[sh])

    # Largest broad cap on left-front, overhanging the cart rim and iron wheels below!
    draw_mushroom_cap(img, 14.5, 8.8, 11.8, 6.2, tilt=-0.6)
    # Gills hint under front overhanging lip of giant cap
    for gx in range(6, 23, 2):
        put_px(img, gx, 12, cream[1])
        if 8 <= gx <= 20:
            put_px(img, gx, 13, cream[0])
    # Specular cream highlights & organic speckles on big cap
    for px, py in [(9, 5), (10, 5), (11, 5), (8, 6), (9, 6), (12, 6), (15, 6)]:
        put_px(img, px, py, cream[6])
    for px, py in [(18, 7), (19, 8), (13, 9), (21, 9)]:
        put_px(img, px, py, cream[3])

    # 5. Squat wooden cart front & left side faces (overlapping lower stems, under overhanging cap)
    # Left angled end panel (x=6..11) showing 3/4 box volume
    left_face = [(5, 13), (10, 15), (11, 24), (7, 22)]
    d.polygon(left_face, fill=wood[3], outline=wood[0])
    # Planks on left face
    d.line([(6, 16), (10, 18)], fill=wood[1])
    d.line([(6, 19), (10, 21)], fill=wood[1])
    d.line([(6, 14), (9, 15)], fill=wood[5])

    # Main front wall with sloping top rim: high on left (y=15), sloping down to right (y=17)
    front_face = [(10, 15), (41, 17), (39, 25), (11, 24)]
    d.polygon(front_face, fill=wood[4], outline=wood[0])

    # Horizontal plank seams and wood grain shading on front wall
    for x in range(11, 40):
        # Sloping y offset
        t = (x - 10) / 31.0
        y_top = int(round(15 + 2.0 * t))
        # Cast shadow directly beneath the overhanging large mushroom cap (x=10..24)
        in_cap_shadow = x <= 24
        put_px(img, x, y_top, wood[0])
        put_px(img, x, y_top + 1, wood[2] if in_cap_shadow else wood[6])
        for dy in range(2, 9):
            yy = y_top + dy
            if yy >= 24 and x < 26:
                continue
            if yy >= 25:
                continue
            if dy in (4, 7):
                col = wood[1]  # plank groove
            elif dy == 5:
                col = wood[3] if (in_cap_shadow or x > 33) else wood[5]
            else:
                if in_cap_shadow and dy <= 3:
                    col = wood[2]
                elif x > 34:
                    col = wood[3]
                else:
                    col = wood[4]
            put_px(img, x, yy, col)

    # Bottom wooden chassis beam
    d.line([(11, 24), (39, 25)], fill=wood[0])
    d.line([(12, 23), (38, 24)], fill=wood[2])

    # Sloping top wooden rim lip (thick 2px 3/4 rim edge where visible past caps)
    for x in range(23, 42):
        y_rim = int(round(15 + 2.0 * ((x - 10) / 31.0)))
        put_px(img, x, y_rim - 1, wood[5] if x < 37 else wood[4])
        put_px(img, x, y_rim - 2, wood[0])

    # Vertical black-iron corner straps & rivets reinforcing the squat mine cart
    for bx, y0, y1 in [(10, 15, 24), (25, 16, 24), (39, 17, 25)]:
        for yy in range(y0, y1 + 1):
            put_px(img, bx, yy, kuro[0])
            put_px(img, bx + 1, yy, kuro[2] if yy % 3 != 0 else kuro[4])

    # Heavy iron bumper / coupler on right nose
    d.rectangle([40, 20, 43, 23], fill=kuro[2], outline=kuro[0])
    put_px(img, 41, 21, kuro[4])

    # 6. Pair of black iron wheels at front (largest left cap overhangs x=3..26, right over wheel at x=14!)
    def draw_iron_wheel(cx, cy):
        r_out = 4.3
        for y in range(cy - 5, cy + 6):
            for x in range(cx - 5, cx + 6):
                dist = math.hypot(x - cx, y - cy)
                if dist <= r_out:
                    if dist > r_out - 1.05:
                        put_px(img, x, y, kuro[0])  # dark iron outline
                    elif dist > r_out - 1.95:
                        # flanged iron rim highlight top-left, dark bottom-right
                        if (x - cx) + (y - cy) < -1:
                            put_px(img, x, y, kuro[4])
                        elif (x - cx) + (y - cy) <= 1:
                            put_px(img, x, y, kuro[2])
                        else:
                            put_px(img, x, y, kuro[1])
                    elif dist <= 1.35:
                        # central axle hub
                        put_px(img, x, y, kuro[5] if (x <= cx and y <= cy) else kuro[2])
                    else:
                        # recessed dark wheel web / spokes
                        if x == cx or y == cy:
                            put_px(img, x, y, kuro[3])
                        else:
                            put_px(img, x, y, kuro[0])

    # Left wheel at x=15 (directly under overhanging giant mushroom cap x=3..26)
    # Right wheel at x=33
    draw_iron_wheel(15, 26)
    draw_iron_wheel(33, 26)

    return img


def make_cave_lily_bulb():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    soil = PAL["soil"]
    ink = PAL["ink"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    pink = PAL["pink"]
    kawara = PAL["kawara"]

    # 1. Dark earth mound at base (y=10..15, x=1..14) in 3/4 perspective
    earth_rows = {
        10: (3, 12),
        11: (2, 13),
        12: (1, 14),
        13: (1, 14),
        14: (2, 13),
        15: (4, 11),
    }
    for y, (x0, x1) in earth_rows.items():
        for x in range(x0, x1 + 1):
            is_border = (x == x0 or x == x1 or y == 15 or (y == 10 and (x <= 4 or x >= 11)))
            if is_border:
                col = soil[0]
            elif y == 14:
                col = ink[0] if x > 9 else soil[0]
            else:
                # Pebble / clod texture lit from top-left
                if x < 6 and y <= 12:
                    col = soil[3] if (x + y) % 2 == 0 else soil[2]
                elif x < 10 and y <= 13:
                    col = soil[2] if (x * y) % 3 != 0 else soil[1]
                else:
                    col = soil[1]
            put_px(img, x, y, col)

    # Extra soil clods / pebbles around protruding bulb base
    put_px(img, 3, 11, soil[4])
    put_px(img, 12, 12, soil[2])
    put_px(img, 5, 13, soil[3])
    put_px(img, 9, 13, soil[2])

    # 2. Fist-shaped ivory bulb (y=5..12, x=3..12) with overlapping scales
    bulb_rows = {
        5: (5, 10),
        6: (4, 11),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (4, 11),
        12: (5, 10),
    }
    for y, (x0, x1) in bulb_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 12 and 5 <= x <= 10):
                put_px(img, x, y, cream[0])
            elif y == 5 and (x == 5 or x == 10):
                put_px(img, x, y, cream[0])
            else:
                # Base volume shading (top-left bright ivory, bottom-right warm dark cream)
                if x <= 6 and y <= 8:
                    col = cream[6]
                elif x <= 8 and y <= 9:
                    col = cream[5]
                elif x <= 9 and y <= 10:
                    col = cream[4]
                elif x <= 10:
                    col = cream[3]
                else:
                    col = cream[2]
                put_px(img, x, y, col)

    # Overlapping scale seams (curved diagonal/V ridges giving fist-like layered cloves)
    # Left overlapping scale crease
    for px, py, c in [
        (6, 6, cream[2]),
        (6, 7, cream[2]),
        (5, 8, cream[2]),
        (5, 9, cream[1]),
        (6, 10, cream[1]),
        (4, 7, cream[6]),
        (5, 7, cream[6]),
        (4, 8, cream[5]),
    ]:
        put_px(img, px, py, c)

    # Center-front overlapping scale petal
    for px, py, c in [
        (9, 6, cream[2]),
        (9, 7, cream[1]),
        (8, 8, cream[2]),
        (8, 9, cream[1]),
        (7, 10, cream[1]),
        (8, 11, cream[1]),
        (7, 7, cream[6]),
        (7, 8, cream[5]),
        (7, 9, cream[4]),
    ]:
        put_px(img, px, py, c)

    # Right scale shadow & highlight ridge
    for px, py, c in [
        (10, 8, cream[4]),
        (10, 9, cream[3]),
        (11, 9, cream[1]),
        (11, 10, cream[1]),
        (10, 11, cream[1]),
    ]:
        put_px(img, px, py, c)

    # Dark soil crevice tucked right around bulb emergence
    for px, py in [(4, 12), (5, 12), (6, 13), (7, 13), (8, 13), (9, 13), (10, 12), (11, 12)]:
        put_px(img, px, py, soil[0])
    put_px(img, 4, 11, cream[0])
    put_px(img, 11, 11, cream[0])

    # 3. Tapering scales collar & one stout violet shoot at the tip (y=1..5)
    # Violet ramp crafted from ink + pink + kawara/white violet tones in palette:
    # Outline: ink[0] (#1a1226) / pink[0] (#3c1c38)
    # Dark violet: ink[2] (#3d2f52) & pink[1] (#6a3050)
    # Mid violet: pink[2] (#984c6a) & white[0] (#6e6a84)
    # Bright violet highlight: white[1] (#9490a4) & pink[3] (#c47088)
    shoot_pixels = [
        # Tip y=1
        (7, 1, ink[0]), (8, 1, ink[0]),
        # y=2
        (6, 2, ink[0]), (7, 2, pink[3]), (8, 2, pink[2]), (9, 2, ink[0]),
        # y=3
        (6, 3, ink[0]), (7, 3, pink[3]), (8, 3, pink[2]), (9, 3, ink[2]), (10, 3, ink[0]),
        # y=4 (stout base emerging from tapering bulb neck)
        (5, 4, ink[0]), (6, 4, pink[3]), (7, 4, pink[2]), (8, 4, pink[1]), (9, 4, ink[2]), (10, 4, ink[0]),
        # y=5 (tucked inside tapering ivory scale tips)
        (6, 5, cream[5]), (7, 5, pink[2]), (8, 5, pink[1]), (9, 5, cream[3]),
        (6, 6, cream[6]), (7, 6, cream[1]), (8, 6, cream[1]),
    ]
    for px, py, col in shoot_pixels:
        put_px(img, px, py, col)

    return img


def make_split_shield_sled():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    ink = PAL["ink"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    red = PAL["red"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # Orientation: Wide end on LEFT (x=4..16), tapering long kite body to pointed nose on RIGHT (x=42),
    # tow loop at pointed nose (x=42..46). Viewed in 3/4 top-down so both pale wooden runners
    # (back runner at top edge, front runner along bottom edge) and top face + front thickness read clearly.

    # 1. Contact shadow beneath sled runners & nose
    for y in range(12, 15):
        for x in range(4, 45):
            if y == 14 and (x < 7 or x > 41):
                continue
            put_px(img, x, y, ink[0] if y == 13 else ink[1])

    # 2. Far/Back pale wooden runner (peeking at top in 3/4 perspective, y=1..3, upturned tip on right x=39..43)
    for x in range(3, 41):
        put_px(img, x, 1, cedar[0])
        put_px(img, x, 2, cedar[5] if x < 34 else cedar[4])
        put_px(img, x, 3, cedar[2])
    put_px(img, 2, 2, cedar[0])
    # Upturned ski-runner tip on back runner near pointed nose
    for px, py, c in [
        (40, 1, cedar[5]), (41, 1, cedar[6]), (42, 0, cedar[0]),
        (40, 0, cedar[0]), (41, 0, cedar[0]), (42, 1, cedar[4]), (43, 1, cedar[0]),
    ]:
        put_px(img, px, py, c)

    # Rear cross-brace block under wide left tail
    d.rectangle([5, 3, 8, 12], fill=cedar[3], outline=cedar[0])
    d.rectangle([28, 4, 30, 12], fill=cedar[3], outline=cedar[0])

    # 3. Front pale wooden runner (clearly visible beneath shield front edge, y=11..13, curling up at right x=39..44)
    for x in range(2, 41):
        put_px(img, x, 11, cedar[0])
        put_px(img, x, 12, cedar[6] if x < 30 else cedar[5])
        put_px(img, x, 13, cedar[3])
        put_px(img, x, 14, cedar[0])
    put_px(img, 1, 12, cedar[0])
    put_px(img, 1, 13, cedar[0])
    # Upturned front pale runner tip at right nose
    front_tip = [
        (40, 11, cedar[6]), (41, 10, cedar[6]), (42, 9, cedar[5]),
        (41, 11, cedar[4]), (42, 10, cedar[4]), (43, 9, cedar[3]),
        (40, 10, cedar[0]), (41, 9, cedar[0]), (42, 8, cedar[0]),
        (41, 12, cedar[0]), (42, 11, cedar[0]), (43, 10, cedar[0]), (44, 9, cedar[0]),
    ]
    for px, py, c in front_tip:
        put_px(img, px, py, c)

    # 4. Long Red Kite Shield lying face-up in 3/4 view (x=4..42, y=2..11)
    # Wide rounded/squared shoulder on left (x=4..12, y=2..10), tapering smoothly to pointed nose at (42, 7)
    def shield_bounds(x):
        if x < 4 or x > 42:
            return None
        if x <= 8:
            # Rounded wide kite tail end
            t = (8 - x) / 4.0
            y_top = 2.0 + 1.4 * (t * t)
            y_bot = 10.0 - 1.2 * (t * t)
        else:
            # Smooth kite taper from x=8 (y=2..10) to pointed nose x=42 (y=6.8..7.2)
            t = (x - 8) / 34.0
            p = t ** 1.15
            y_top = 2.0 + 4.6 * p
            y_bot = 10.0 - 2.8 * p
        return int(round(y_top)), int(round(y_bot))

    # Draw thick front rim / depth face of shield (1-2px below bottom edge) first
    for x in range(4, 42):
        b = shield_bounds(x)
        if not b:
            continue
        yt, yb = b
        # 3/4 thickness along front-bottom edge
        put_px(img, x, yb + 1, red[0])
        if x < 36:
            put_px(img, x, yb, red[1])

    # Fill face-up top plane of red kite shield
    for x in range(4, 43):
        b = shield_bounds(x)
        if not b:
            continue
        yt, yb = b
        for y in range(yt, yb + 1):
            # Check outline
            b_prev = shield_bounds(x - 1)
            b_next = shield_bounds(x + 1)
            is_out = (
                y == yt
                or y == yb
                or b_prev is None
                or y < b_prev[0]
                or y > b_prev[1]
                or b_next is None
                or y < b_next[0]
                or y > b_next[1]
            )
            if is_out:
                # Rim trim: dark steel/red edge with bright metallic rim highlights on top-left
                if y == yt and 6 <= x <= 34:
                    put_px(img, x, y, red[0])
                else:
                    put_px(img, x, y, red[0])
            else:
                # Top plane shading: slight camber ridge down center-line y_mid, lit from top-left
                ymid = 0.5 * (yt + yb)
                if y < ymid - 0.5:
                    col = red[4] if x < 26 else red[3]
                    if y == yt + 1 and 7 <= x <= 24:
                        col = red[5]  # crisp top-left lacquer highlight
                elif abs(y - ymid) <= 0.6:
                    # Center spine ridge / split seam line down kite shield
                    col = red[1] if x > 18 else red[2]
                else:
                    col = red[2] if x < 30 else red[1]
                put_px(img, x, y, col)

    # Distinct longitudinal split / seam & iron bindings along the kite shield spine (fitting "split-shield-sled")
    for x in range(18, 40):
        b = shield_bounds(x)
        ymid = int(round(0.5 * (b[0] + b[1])))
        put_px(img, x, ymid, wood[0] if x % 5 != 0 else steel[4])
        if x < 34:
            put_px(img, x, ymid + 1, red[4])

    # Small steel rivets along outer kite perimeter
    for rx in [7, 13, 20, 27, 34]:
        b = shield_bounds(rx)
        if b and b[1] - b[0] >= 3:
            put_px(img, rx, b[0] + 1, steel[5])
            put_px(img, rx, b[1] - 1, steel[3])

    # 5. Raised Iron Boss near its wide end (centered around x=12, y=6)
    # Cast shadow of raised dome to bottom-right on red shield face
    for px, py in [(14, 8), (15, 7), (15, 6), (13, 8), (12, 9), (13, 9)]:
        put_px(img, px, py, red[0])

    # Flanged base ring of iron boss (rx=3.8, ry=2.6)
    boss_cx, boss_cy = 11.5, 5.8
    for y in range(2, 10):
        for x in range(7, 17):
            dx = (x - boss_cx) / 3.6
            dy = (y - boss_cy) / 2.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.68:
                    put_px(img, x, y, steel[0])
                elif d2 > 0.36:
                    # Domed steel slope
                    if dx + dy < -0.35:
                        put_px(img, x, y, steel[5])
                    elif dx + dy < 0.25:
                        put_px(img, x, y, steel[4])
                    else:
                        put_px(img, x, y, steel[2])
                else:
                    # Raised apex of boss (shifted slightly up-left for 3/4 height)
                    put_px(img, x, y, steel[6] if (x <= 11 and y <= 5) else steel[4])

    # Extra height peak on raised boss
    put_px(img, 10, 4, steel[6])
    put_px(img, 11, 4, steel[6])
    put_px(img, 11, 5, steel[5])
    put_px(img, 12, 6, steel[3])

    # 6. Iron Tow Loop at its pointed nose (x=41..46, y=5..9)
    # Nose bracket clasping shield tip at x=41..42
    put_px(img, 41, 6, steel[0])
    put_px(img, 41, 7, steel[4])
    put_px(img, 41, 8, steel[0])
    put_px(img, 42, 7, steel[5])

    # Open iron tow ring extending right from pointed nose (clear hole at (44, 7))
    tow_loop_px = [
        (43, 5, steel[0]), (44, 5, steel[0]), (45, 5, steel[0]),
        (42, 6, steel[0]), (43, 6, steel[5]), (44, 6, steel[6]), (45, 6, steel[4]), (46, 6, steel[0]),
        (43, 7, steel[3]),                                       (45, 7, steel[3]), (46, 7, steel[2]), (47, 7, steel[0]),
        (42, 8, steel[0]), (43, 8, steel[2]), (44, 8, steel[2]), (45, 8, steel[1]), (46, 8, steel[0]),
        (43, 9, steel[0]), (44, 9, steel[0]), (45, 9, steel[0]),
    ]
    for px, py, c in tow_loop_px:
        put_px(img, px, py, c)
    # Ensure center of loop is transparent hole so ring reads unmistakably at 1x
    img.putpixel((44, 7), (0, 0, 0, 0))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-mushroom-mine-cart": (make_mushroom_mine_cart(), (48, 32)),
        "fa-cave-lily-bulb": (make_cave_lily_bulb(), (16, 16)),
        "fa-split-shield-sled": (make_split_shield_sled(), (48, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()