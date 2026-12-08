import sys
import os
import math
import random
import pathlib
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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put_px(img, x, y, col)


def apply_material_outline(img, mask_set, outline_col):
    w, h = img.size
    for (x, y) in mask_set:
        is_edge = False
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h) or (nx, ny) not in mask_set:
                is_edge = True
                break
        if is_edge:
            img.putpixel((x, y), outline_col)


def validate_image(img, name):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Sprite {name} has invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Sprite {name} has invalid RGB {(r,g,b)} at ({x},{y})")


def draw_cloud_conch():
    """
    fa-cloud-conch: 32x32 px.
    White marble conch statue curls sideways on an integral square plinth
    with a deep lavender hollow inside its broad flared lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["white"]
    P = PAL["pavement"]
    N = PAL["navy"]
    INK = PAL["ink"]

    # 1. Contact shadow beneath plinth (opaque dark pixels)
    fill_ellipse(img, 16.0, 28.5, 13.5, 2.5, INK[0])
    fill_rect(img, 4, 28, 28, 30, INK[0])
    fill_rect(img, 5, 29, 27, 30, INK[1])

    # 2. Integral square marble plinth (3/4 top-down: visible top plane + front face)
    # Plinth spans x: 4..27, y: 19..28
    # Top plane of plinth: y 19..23 (4-5px visible depth)
    plinth_pixels = set()
    for y in range(19, 29):
        for x in range(4, 28):
            # Chamfer corners slightly for carved stone plinth look
            if (x in (4, 27)) and (y in (19, 28)):
                continue
            plinth_pixels.add((x, y))
            if y <= 23:
                # Top plane lit from top-left
                if y == 19:
                    c = W[0]
                elif y == 20 and x < 24:
                    c = W[5]
                elif x + y < 38:
                    c = W[4]
                else:
                    c = W[3]
            elif y == 24:
                # Bevel lip edge between top plane and front face
                c = W[6] if x < 18 else W[4]
            else:
                # Front vertical face of plinth with carved recessed panel
                if y == 28:
                    c = W[0]
                elif 7 <= x <= 24 and 25 <= y <= 27:
                    # Carved relief panel on front face
                    if y == 25:
                        c = W[1]
                    elif x < 16:
                        c = W[3]
                    else:
                        c = W[2]
                else:
                    c = W[3] if x < 14 else (W[2] if x < 23 else W[1])
            put_px(img, x, y, c)

    # Plinth outline
    for x in range(5, 27):
        put_px(img, x, 19, W[0])
        put_px(img, x, 28, W[0])
    for y in range(20, 28):
        put_px(img, 4, y, W[0])
        put_px(img, 27, y, W[0])
    put_px(img, 5, 20, W[0])
    put_px(img, 26, 20, W[0])
    put_px(img, 5, 27, W[0])
    put_px(img, 26, 27, W[0])

    # Cast shadow of conch sitting on plinth top plane
    for x in range(7, 25):
        put_px(img, x, 22, P[3])
    for x in range(8, 24):
        put_px(img, x, 21, P[4])

    # 3. Sideways curling white marble conch body
    # Left side (x 3..13): tapering spiral spire pointing left with cloud-like whorls
    # Right side (x 12..29): broad flared cloud-lip opening facing front-right (3/4 view)
    conch_pixels = set()

    # Build main shell lobes (whorls stepping left to right, growing larger)
    whorls = [
        # (cx, cy, rx, ry) from apex on left to broad body on right
        (5.0, 14.5, 2.2, 2.2),   # Spire apex tip
        (7.5, 14.0, 3.4, 3.6),   # Whorl 1
        (11.0, 13.2, 4.8, 5.4),  # Whorl 2
        (15.5, 12.5, 6.4, 7.5),  # Main body chamber
        (21.2, 12.8, 7.6, 9.2),  # Broad flared lip exterior
    ]

    for idx, (cx, cy, rx, ry) in enumerate(whorls):
        for y in range(2, 23):
            for x in range(2, 30):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    conch_pixels.add((x, y))

    # Cloud-scroll decorative curls along top crest and right lip flare
    cloud_knobs = [
        (14.0, 5.5, 2.6, 2.2),
        (18.5, 4.5, 3.2, 2.5),
        (23.5, 5.2, 3.5, 2.8),
        (27.0, 9.5, 2.5, 3.2),
        (26.2, 16.5, 2.8, 3.2),
        (10.0, 8.2, 2.2, 2.0),
    ]
    for (cx, cy, rx, ry) in cloud_knobs:
        for y in range(1, 23):
            for x in range(2, 31):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    conch_pixels.add((x, y))

    # Integral marble pedestal support pillar fusing conch belly to plinth top
    for y in range(18, 22):
        for x in range(9, 23):
            conch_pixels.add((x, y))

    # Shade the white marble conch exterior (top-left light source, 3/4 top plane clearly lit)
    for (x, y) in conch_pixels:
        # Normal-like lighting estimate centered around upper-left of shell mass
        nx = (x - 15.0) / 13.0
        ny = (y - 11.5) / 9.5
        light = -0.55 * nx - 0.75 * ny
        if light > 0.48:
            col = W[6]
        elif light > 0.22:
            col = W[5]
        elif light > -0.05:
            col = W[4]
        elif light > -0.32:
            col = W[3]
        elif light > -0.58:
            col = W[2]
        else:
            col = W[1]
        put_px(img, x, y, col)

    # Outer silhouette outline of marble conch using W[0] (#6e6a84)
    apply_material_outline(img, conch_pixels, W[0])

    # Add spiral whorl sutures & cloud-scroll ridges across the shell left->center
    # Whorl suture 1 (near apex)
    for y in range(12, 17):
        put_px(img, 6, y, W[1] if y < 15 else W[0])
        put_px(img, 7, y - 1, W[5])
    # Whorl suture 2
    for y in range(10, 18):
        sx = 9 + (1 if y > 14 else 0)
        put_px(img, sx, y, W[1] if y < 15 else W[0])
        put_px(img, sx + 1, y, W[5] if y < 14 else W[3])
    # Whorl suture 3 (deep rib before main chamber)
    for y in range(7, 20):
        sx = 13 + (1 if y > 15 else 0) + (1 if y < 9 else 0)
        put_px(img, sx, y, W[1] if y < 16 else W[0])
        if y < 15:
            put_px(img, sx + 1, y, W[6] if y < 11 else W[5])

    # Cloud-like swirl highlights on the top plane of the shell (y 4..10)
    top_highlights = [
        (14, 5), (15, 5), (18, 4), (19, 4), (20, 4),
        (22, 5), (23, 5), (24, 5), (16, 7), (17, 7),
        (18, 6), (11, 9), (12, 8), (8, 11), (9, 11),
    ]
    for hx, hy in top_highlights:
        if (hx, hy) in conch_pixels:
            put_px(img, hx, hy, W[6])

    # Marble veining subtle accents
    veins = [(15, 9, W[3]), (16, 10, W[3]), (12, 14, W[2]), (11, 15, W[2]), (16, 17, W[1])]
    for vx, vy, vc in veins:
        if (vx, vy) in conch_pixels:
            put_px(img, vx, vy, vc)

    # 4. Broad flared lip rim & deep lavender hollow interior (right/front-right aperture)
    # Aperture ellipse tilted slightly in 3/4 view: x 17..27, y 7..20
    hollow_pixels = set()
    for y in range(7, 21):
        for x in range(17, 28):
            dx = (x - 22.3) / 4.3
            dy = (y - 13.6) / 6.0
            # Scalloped cloud-wave right lip contour
            wave = 0.12 * math.sin((y - 7) * 0.9)
            if dx * dx + dy * dy <= 1.0 + wave:
                hollow_pixels.add((x, y))

    # Thick rolled marble lip border around the hollow
    for (x, y) in list(hollow_pixels):
        # Left inner lip curls over the opening brightly
        pass

    for (x, y) in hollow_pixels:
        # Depth increases inward toward left-center of aperture (x ~ 19..21, y ~ 13..15)
        depth_d = math.hypot((x - 19.8) / 3.2, (y - 13.8) / 4.5)
        if depth_d < 0.45:
            # Deepest inner throat spiral shadow (rich dark violet-lavender)
            col = INK[2]  # #3d2f52
        elif depth_d < 0.75:
            col = N[3]    # #3a468c (cool deep lavender-blue)
        elif depth_d < 1.05:
            col = N[4]    # #5a68a8 (mid lavender)
        else:
            col = N[5]    # #8690c4 (soft light lavender near flared inner lip)
        put_px(img, x, y, col)

    # Inner spiral columella fold inside the lavender hollow
    columella = [(19, 12, N[5]), (19, 13, W[2]), (19, 14, N[5]), (20, 15, N[4]), (18, 13, INK[1]), (18, 14, INK[1])]
    for cx, cy, cc in columella:
        put_px(img, cx, cy, cc)

    # Crisp rolled marble lip around the lavender opening
    for y in range(7, 21):
        for x in range(16, 29):
            if (x, y) not in hollow_pixels:
                # Check adjacency to hollow
                adj = any((x + dx, y + dy) in hollow_pixels for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
                if adj and (x, y) in conch_pixels:
                    if x <= 21 and y <= 16:
                        # Upper-left overhanging rolled lip catches bright light
                        put_px(img, x, y, W[6] if y < 13 else W[5])
                        if (x - 1, y) in conch_pixels and (x - 1, y) not in hollow_pixels:
                            put_px(img, x - 1, y, W[5])
                    elif x >= 25:
                        # Outer right scalloped flare edge
                        put_px(img, x, y, W[4] if y < 14 else W[2])
                    else:
                        put_px(img, x, y, W[3])

    # Re-enforce clean outer boundary on right scalloped lip so no lavender leaks without rim
    for y in range(6, 22):
        for x in range(25, 30):
            if (x, y) in hollow_pixels and (x + 1, y) not in hollow_pixels and (x + 1, y) not in conch_pixels:
                put_px(img, x, y, W[0])
            if (x, y) in conch_pixels and (x + 1, y) not in conch_pixels:
                put_px(img, x, y, W[0])

    # Base junction groove where conch meets plinth top
    for x in range(9, 23):
        put_px(img, x, 21, W[0] if x > 15 else W[1])

    return img


def draw_wax_seal_press():
    """
    fa-wax-seal-press: 32x48 px.
    A violet cast-iron press curves over a thick disk of red wax
    with a brass star die beneath its raised head and a broad lever tipped forward.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    INK = PAL["ink"]        # dark violet cast iron [#1a1226, #2b203f, #3d2f52]
    CON = PAL["concrete"]   # violet-slate cast iron mid/highlights [#3a3452, #544c68, #706a80, #908a94, ...]
    PAV = PAL["pavement"]   # [#2a2640, #403a56, #5a546c, #767084, ...]
    RED = PAL["red"]        # red wax [#3a1030, #641a30, #8e2a30, #b84434, #d86a44, #ee9a6a]
    YEL = PAL["yellow"]     # brass star die [#4a3020, #7a5420, #aa8024, #d4ac38, #ecd060, #f8eca0]

    # Violet cast-iron ramp combining ink -> pavement -> concrete (all palette-locked)
    IRON = [
        INK[0],  # 0: #1a1226 darkest outline
        INK[1],  # 1: #2b203f deep shadow
        INK[2],  # 2: #3d2f52 dark violet body
        CON[1],  # 3: #544c68 mid violet-iron
        CON[2],  # 4: #706a80 lit violet-iron
        CON[3],  # 5: #908a94 specular edge highlight
    ]

    # 1. Soft opaque contact shadow on ground (y 38..46)
    fill_ellipse(img, 16.0, 41.5, 13.5, 5.0, INK[0])
    fill_ellipse(img, 16.5, 42.0, 12.0, 4.0, PAV[0])

    # 2. Cast-iron circular/horseshoe base plate (3/4 top-down: y 31..45, x 3..28)
    # Top plane of base: ellipse centered at (15.5, 36.5), rx=12.0, ry=5.5
    # Front vertical thickness of base: 4px tall (y + 1..4 below ellipse front rim)
    base_pixels = set()
    for y in range(30, 46):
        for x in range(3, 29):
            # Check if in top ellipse or extruded 4px vertical skirt
            in_top = ((x - 15.5) / 12.0) ** 2 + ((y - 36.5) / 5.2) ** 2 <= 1.0
            in_skirt = False
            for sy in range(1, 5):
                if ((x - 15.5) / 12.0) ** 2 + (((y - sy) - 36.5) / 5.2) ** 2 <= 1.0 and y > 36:
                    in_skirt = True
                    break
            if in_top or in_skirt:
                base_pixels.add((x, y))

    for (x, y) in base_pixels:
        in_top = ((x - 15.5) / 12.0) ** 2 + ((y - 36.5) / 5.2) ** 2 <= 1.0
        if in_top:
            # Top plane of cast-iron press bed
            if x + y < 48:
                col = IRON[4]
            elif x + y < 53:
                col = IRON[3]
            else:
                col = IRON[2]
            # Rim bevel highlight along front-left curve
            rim_d = ((x - 15.5) / 11.2) ** 2 + ((y - 36.5) / 4.6) ** 2
            if rim_d > 0.88 and y >= 36 and x < 19:
                col = IRON[4]
        else:
            # Thick front face of cast-iron base
            if x < 10:
                col = IRON[3]
            elif x < 18:
                col = IRON[2]
            else:
                col = IRON[1]
        put_px(img, x, y, col)

    apply_material_outline(img, base_pixels, IRON[0])

    # Recessed circular anvil seat on the base top plane under the wax
    fill_ellipse(img, 15.5, 36.8, 8.8, 3.8, IRON[1])
    fill_ellipse(img, 15.5, 37.0, 8.2, 3.4, IRON[2])

    # 3. Thick disk of red sealing wax sitting on the press bed (3/4 top-down)
    # Center (15.5, 36.5), with organic undulating molten-wax lobes and 3px thick front edge
    wax_pixels = set()
    wax_top = set()
    for y in range(32, 43):
        for x in range(7, 25):
            ang = math.atan2((y - 36.2) / 3.2, (x - 15.5) / 7.2)
            wobble = 1.0 + 0.08 * math.sin(ang * 5.0 + 0.7) + 0.05 * math.cos(ang * 3.0)
            d_top = math.hypot((x - 15.5) / (7.2 * wobble), (y - 35.8) / (3.1 * wobble))
            if d_top <= 1.0:
                wax_top.add((x, y))
                wax_pixels.add((x, y))
            else:
                # Extrude 3px downward for thick molten disk front face
                for dy in (1, 2, 3):
                    ang2 = math.atan2((y - dy - 36.2) / 3.2, (x - 15.5) / 7.2)
                    wob2 = 1.0 + 0.08 * math.sin(ang2 * 5.0 + 0.7) + 0.05 * math.cos(ang2 * 3.0)
                    d_s = math.hypot((x - 15.5) / (7.2 * wob2), (y - dy - 35.8) / (3.1 * wob2))
                    if d_s <= 1.0 and y >= 36:
                        wax_pixels.add((x, y))
                        break

    for (x, y) in wax_pixels:
        if (x, y) in wax_top:
            # Glossy wax top plane with subtle central cushion and cast shadow under brass die
            dist_c = math.hypot((x - 15.5) / 5.5, (y - 35.8) / 2.3)
            if dist_c < 0.52:
                # Directly beneath raised brass die: slightly shaded soft depression
                col = RED[2] if x > 15 else RED[3]
            elif x < 14 and y < 36:
                # Bright top-left glossy wax rim
                col = RED[5] if (x in (10, 11, 12) and y == 34) else RED[4]
            elif x < 19 and y < 38:
                col = RED[3]
            else:
                col = RED[2]
        else:
            # Thick vertical edge of red wax disk
            if x < 12:
                col = RED[3]
            elif x < 18:
                col = RED[2]
            else:
                col = RED[1]
        put_px(img, x, y, col)

    apply_material_outline(img, wax_pixels, RED[0])
    # Add glossy specular highlight beads on thick wax rim
    put_px(img, 10, 35, RED[5])
    put_px(img, 11, 35, RED[5])
    put_px(img, 12, 37, RED[4])
    put_px(img, 13, 38, RED[4])

    # 4. C-shaped curved violet cast-iron press frame arching from rear/left of base over the wax
    # Rises at back-left/back-center (x 5..14, y 12..34) and curves forward/right to head at (15.5, 16..24)
    arch_pixels = set()
    # Spine curve parameterized from base rear-left up and arching over center
    for t_i in range(0, 101):
        t = t_i / 100.0
        # Quadratic/cubic curve from (9.5, 33.5) -> (6.0, 18.0) -> (11.0, 9.5) -> (15.5, 13.5)
        if t < 0.55:
            u = t / 0.55
            cx = (1 - u) ** 2 * 9.5 + 2 * (1 - u) * u * 5.2 + u ** 2 * 9.5
            cy = (1 - u) ** 2 * 33.0 + 2 * (1 - u) * u * 21.0 + u ** 2 * 11.5
            rx, ry = 3.3, 3.0
        else:
            u = (t - 0.55) / 0.45
            cx = (1 - u) ** 2 * 9.5 + 2 * (1 - u) * u * 13.0 + u ** 2 * 15.8
            cy = (1 - u) ** 2 * 11.5 + 2 * (1 - u) * u * 9.2 + u ** 2 * 14.5
            rx, ry = 3.5, 3.2
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    arch_pixels.add((x, y))

    # Shade cast-iron curved arch (3/4 view with thick top flange & webbed iron rib)
    for (x, y) in arch_pixels:
        # Top-left exterior of curve gets bright iron highlight
        if y <= 11 or (x <= 7 and y <= 24):
            col = IRON[4] if (x + y < 23) else IRON[3]
        elif x <= 9 and y <= 30:
            col = IRON[3]
        elif y >= 30:
            col = IRON[2] if x < 10 else IRON[1]
        else:
            col = IRON[2] if x < 13 else IRON[1]
        put_px(img, x, y, col)

    apply_material_outline(img, arch_pixels, IRON[0])
    # Specular flange highlight along upper-left crest of iron arch
    for ax, ay in [(8, 10), (9, 9), (10, 9), (11, 9), (7, 12), (6, 15), (6, 16), (6, 17), (6, 18)]:
        if (ax, ay) in arch_pixels:
            put_px(img, ax, ay, IRON[5] if ay <= 12 else IRON[4])

    # 5. Brass star die beneath the raised head (hovering at y 25..31, above wax at y 33..39)
    # Cylindrical brass die mount + 5-pointed/8-pointed embossed star plate visible in 3/4 view
    brass_pixels = set()
    # Steel/iron plunger shaft connecting head (y 23) to brass die (y 26)
    shaft_pixels = set()
    for y in range(23, 27):
        for x in range(14, 18):
            shaft_pixels.add((x, y))
    for (x, y) in shaft_pixels:
        c = PAL["steel"][5] if x == 15 else (PAL["steel"][3] if x == 16 else PAL["steel"][1])
        put_px(img, x, y, c)
    for y in range(23, 27):
        put_px(img, 14, y, PAL["steel"][0])
        put_px(img, 17, y, PAL["steel"][0])

    # Brass star die block: thick star-shaped brass stamp plate (x 10..21, y 26..32)
    # Star points radiating in 3/4 foreshortened horizontal plane + 2px vertical brass thickness
    def in_star_2d(px_x, px_y, scx=15.5, scy=28.5):
        dx = (px_x - scx) / 5.6
        dy = (px_y - scy) / 3.0
        r = math.hypot(dx, dy)
        if r > 1.08:
            return False
        ang = math.atan2(dy, dx)
        # 5-pointed bold star profile
        star_r = 0.62 + 0.38 * math.cos(5.0 * ang - math.pi / 2.0)
        return r <= star_r

    star_top = set()
    for y in range(25, 33):
        for x in range(9, 23):
            if in_star_2d(x, y, 15.5, 28.0):
                star_top.add((x, y))
                brass_pixels.add((x, y))
            elif in_star_2d(x, y - 1, 15.5, 28.0) or in_star_2d(x, y - 2, 15.5, 28.0):
                brass_pixels.add((x, y))

    for (x, y) in brass_pixels:
        if (x, y) in star_top:
            if x + y < 42:
                col = YEL[5]
            elif x + y < 45:
                col = YEL[4]
            else:
                col = YEL[3]
        else:
            # Lower engraved star face & brass bevel gleaming beneath head
            if x < 14:
                col = YEL[4]
            elif x < 18:
                col = YEL[3]
            else:
                col = YEL[2]
        put_px(img, x, y, col)

    apply_material_outline(img, brass_pixels, YEL[0])
    # Crisp bright brass star gleam inside the die so star shape reads unmistakably at 1x
    star_gleam = [
        (15, 26, YEL[5]), (16, 26, YEL[5]),  # top star point
        (12, 28, YEL[5]), (13, 28, YEL[4]),  # left star point
        (18, 28, YEL[4]), (19, 28, YEL[3]),  # right star point
        (13, 30, YEL[4]), (14, 29, YEL[5]),  # front-left star ray
        (17, 30, YEL[3]), (16, 29, YEL[4]),  # front-right star ray
        (15, 28, YEL[5]), (16, 28, YEL[4]),  # star center boss
    ]
    for gx, gy, gc in star_gleam:
        put_px(img, gx, gy, gc)

    # 6. Raised cast-iron press head housing (cylindrical boss centered at x 15.5, y 12..23)
    head_pixels = set()
    head_top = set()
    for y in range(11, 24):
        for x in range(11, 21):
            in_htop = ((x - 15.5) / 4.5) ** 2 + ((y - 13.5) / 2.2) ** 2 <= 1.0
            in_hcyl = (11.2 <= x <= 19.8) and (13.5 <= y <= 21.5)
            in_hbot = ((x - 15.5) / 4.5) ** 2 + ((y - 21.5) / 2.0) ** 2 <= 1.0
            if in_htop or in_hcyl or in_hbot:
                head_pixels.add((x, y))
                if in_htop:
                    head_top.add((x, y))

    for (x, y) in head_pixels:
        if (x, y) in head_top:
            col = IRON[4] if x < 17 else IRON[3]
        else:
            # Cylindrical vertical shading left-lit to right-shaded
            if x <= 13:
                col = IRON[4]
            elif x <= 15:
                col = IRON[3]
            elif x <= 17:
                col = IRON[2]
            else:
                col = IRON[1]
            # Decorative cast collar ring near bottom of head
            if y == 20 and 12 <= x <= 19:
                col = IRON[4] if x <= 15 else IRON[3]
        put_px(img, x, y, col)

    apply_material_outline(img, head_pixels, IRON[0])

    # Brass pivot pin / bolt on side of press head
    put_px(img, 18, 15, YEL[4])
    put_px(img, 18, 16, YEL[2])

    # 7. Broad lever tipped forward (extending from top pivot at (15.5, 11) forward-right/downward
    # in 3/4 perspective to a wide paddle handle at (20..28, 3..18))
    # Tipped forward toward viewer-right: starts at hinge (15, 11), rises slightly & sweeps forward-down to (23, 17)
    lever_pixels = set()
    lever_top_plane = set()
    # Lever hinge yoke at top of head (x 13..18, y 7..13) -> broad flared paddle (x 18..28, y 9..19)
    for t_i in range(0, 81):
        t = t_i / 80.0
        # Sweeps from pivot (15.5, 10.5) up-back slightly at (16.5, 6.5) then tips boldly forward-right to (24.0, 14.8)
        cx = (1 - t) ** 2 * 15.2 + 2 * (1 - t) * t * 18.5 + t ** 2 * 24.2
        cy = (1 - t) ** 2 * 11.0 + 2 * (1 - t) * t * 5.2 + t ** 2 * 14.5
        # Broadens into a wide cast-iron paddle grip toward the forward tip (t > 0.45)
        rx = 2.4 + 2.8 * (t ** 1.4)
        ry = 1.8 + 1.9 * (t ** 1.4)
        for y in range(int(cy - ry - 1), int(cy + ry + 3)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    lever_pixels.add((x, y))
                    lever_top_plane.add((x, y))
                elif ((x - cx) / rx) ** 2 + (((y - 2) - cy) / ry) ** 2 <= 1.0 and y > cy:
                    # 2px front thickness of broad cast-iron lever paddle
                    lever_pixels.add((x, y))

    for (x, y) in lever_pixels:
        if (x, y) in lever_top_plane:
            # Broad top plane of forward-tipped lever strongly lit from top-left
            if x + y < 30:
                col = IRON[5]
            elif x + y < 36:
                col = IRON[4]
            else:
                col = IRON[3]
        else:
            # Front/side thickness of broad lever
            col = IRON[2] if x < 23 else IRON[1]
        put_px(img, x, y, col)

    apply_material_outline(img, lever_pixels, IRON[0])

    # Embossed central rib / recessed grip oval on the broad forward lever paddle
    for y in range(11, 16):
        for x in range(21, 27):
            if ((x - 23.8) / 2.4) ** 2 + ((y - 13.3) / 1.6) ** 2 <= 1.0:
                if (x, y) in lever_pixels:
                    put_px(img, x, y, IRON[3] if x + y < 37 else IRON[2])
    # Specular edge highlight along the forward-left rim of the broad lever
    for lx, ly in [(16, 7), (17, 7), (18, 7), (19, 8), (20, 9), (21, 10), (21, 15), (22, 16), (23, 16)]:
        if (lx, ly) in lever_pixels:
            put_px(img, lx, ly, IRON[5] if ly < 11 else IRON[4])

    return img


def draw_pocket_moon():
    """
    fa-pocket-moon: 16x16 px.
    A nearly spherical chalk-white moonstone sits on a flattened base
    with two broad blue crater hollows on its upper face.
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    W = PAL["white"]
    CW = PAL["coolwhite"]
    BL = PAL["blue"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under flattened base (y 13..15, x 3..12)
    for x in range(4, 12):
        put_px(img, x, 14, INK[0])
    for x in range(3, 13):
        put_px(img, x, 13, INK[1])
    put_px(img, 5, 15, INK[0])
    put_px(img, 6, 15, INK[0])
    put_px(img, 7, 15, INK[0])
    put_px(img, 8, 15, INK[0])
    put_px(img, 9, 15, INK[0])
    put_px(img, 10, 15, INK[0])

    # 2. Nearly spherical chalk-white moonstone (x 1..14, y 1..13) with a flattened resting base at y=13
    moon_pixels = set()
    cx, cy = 7.5, 7.6
    rx, ry = 6.3, 6.2
    for y in range(1, 14):
        for x in range(1, 15):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            # Slightly widen lower belly near y=12..13 before flat cutoff at y=13 for settled weight
            if y == 13:
                if 4 <= x <= 11:
                    moon_pixels.add((x, y))
            elif y == 12:
                if 2 <= x <= 13:
                    moon_pixels.add((x, y))
            elif d2 <= 1.0:
                moon_pixels.add((x, y))

    # Shade spherical chalk-white volume (top-left light at (-0.5, -0.65), 3/4 top face clearly visible)
    for (x, y) in moon_pixels:
        nx = (x - 5.2) / 7.5
        ny = (y - 4.8) / 7.5
        dist_light = math.hypot(nx, ny)
        if dist_light < 0.28:
            col = W[6]      # #fcfaf4 pure chalk highlight
        elif dist_light < 0.56:
            col = W[5]      # #f2eeea bright chalk top plane
        elif dist_light < 0.84:
            col = W[4]      # #e4e0e2 upper-mid chalk
        elif dist_light < 1.12:
            col = CW[3]     # #c4cad6 cool lunar mid-shadow
        elif dist_light < 1.38:
            col = CW[2]     # #a4acbe lower-right crescent shadow
        else:
            col = CW[1]     # #8088a0 deep underside shadow
        put_px(img, x, y, col)

    # Material outline using darkest coolwhite/white ramp shade CW[0] (#5c6480)
    apply_material_outline(img, moon_pixels, CW[0])

    # Reinforce flattened base silhouette along y=13 & subtle bevel at y=12
    for x in range(4, 12):
        put_px(img, x, 13, CW[0])
    for x in range(4, 12):
        if x <= 6:
            put_px(img, x, 12, CW[3])
        elif x <= 9:
            put_px(img, x, 12, CW[2])
        else:
            put_px(img, x, 12, CW[1])

    # 3. Two broad blue crater hollows on its upper face (3/4 top-down perspective)
    # Crater 1 (larger upper-left/center-left broad hollow): x 4..7, y 4..6 (4x3 px)
    # Inside a concave crater lit from top-left:
    # - Top-left inner wall is in shadow (deep blue BL[2]/BL[3])
    # - Bottom-right inner floor/wall catches light (bright blue BL[4]/BL[5])
    # - Surrounding lower-right chalk rim catches bright white specular highlight (W[6])
    crater1 = [
        # (x, y, color)
        (5, 4, BL[2]), (6, 4, BL[2]),
        (4, 5, BL[2]), (5, 5, BL[3]), (6, 5, BL[4]), (7, 5, BL[4]),
        (5, 6, BL[4]), (6, 6, BL[5]),
    ]
    for x, y, c in crater1:
        put_px(img, x, y, c)

    # Chalk crater rim highlights around Crater 1
    put_px(img, 4, 4, W[4])
    put_px(img, 5, 3, W[5])
    put_px(img, 6, 3, W[5])
    put_px(img, 3, 5, W[6])
    put_px(img, 4, 6, W[6])
    put_px(img, 5, 7, W[6])
    put_px(img, 6, 7, W[6])
    put_px(img, 7, 6, W[5])

    # Crater 2 (broad upper-right hollow on upper face): x 9..12, y 5..8
    crater2 = [
        (10, 5, BL[1]), (11, 5, BL[2]),
        (9, 6, BL[2]),  (10, 6, BL[3]), (11, 6, BL[4]), (12, 6, BL[3]),
        (10, 7, BL[4]), (11, 7, BL[5]),
    ]
    for x, y, c in crater2:
        put_px(img, x, y, c)

    # Chalk crater rim highlights around Crater 2
    put_px(img, 9, 5, W[4])
    put_px(img, 10, 4, W[4])
    put_px(img, 10, 8, W[5])
    put_px(img, 11, 8, W[5])
    put_px(img, 12, 7, W[4])

    # Subtle chalk texture stipple on front face
    put_px(img, 7, 9, W[4])
    put_px(img, 8, 10, CW[3])
    put_px(img, 5, 9, W[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cloud-conch": (draw_cloud_conch(), (32, 32)),
        "fa-wax-seal-press": (draw_wax_seal_press(), (32, 48)),
        "fa-pocket-moon": (draw_pocket_moon(), (16, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id} must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id} size mismatch: expected {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()