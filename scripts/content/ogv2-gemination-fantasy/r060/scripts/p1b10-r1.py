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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def draw_line_px(img, x0, y0, x1, y1, rgba):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pset(img, x, y, rgba)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def build_rainbow_ribbon_hamper():
    """32x32: A low violet wicker hamper holds a single broad rainbow ribbon
    that loops high over its open top and folds down to rest on the ground in front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # True violet wicker ramp assembled from palette shades
    V = [
        PAL["ink"][0],       # 0: #1a1226 outline / deepest crevice
        PAL["ink"][1],       # 1: #2b203f dark violet shadow
        PAL["ink"][2],       # 2: #3d2f52 mid-dark violet weave
        PAL["concrete"][1],  # 3: #544c68 mid violet weave
        PAL["white"][0],     # 4: #6e6a84 light violet weave
        PAL["white"][1],     # 5: #9490a4 lavender highlight
        PAL["white"][2],     # 6: #b4b0be bright lavender rim specular
    ]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["asphalt"][1]

    # Rainbow stripe ramps across 7px ribbon width (s=0..6)
    # s=0: dark red self-outline; s=1..5: R,O,Y,G,B; s=6: dark blue self-outline
    R_RAMPS = [
        PAL["red"],
        PAL["red"],
        PAL["orange"],
        PAL["yellow"],
        PAL["green"],
        PAL["blue"],
        PAL["blue"],
    ]

    def ribbon_col(s, shade_idx):
        if s == 0:
            return PAL["red"][0] if shade_idx <= 3 else PAL["red"][1]
        if s == 6:
            return PAL["blue"][0] if shade_idx <= 3 else PAL["blue"][1]
        idx = max(0, min(5, shade_idx))
        return R_RAMPS[s][idx]

    # 1. Soft opaque contact shadow under hamper & ground ribbon
    for y in range(24, 30):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.2
            ny = (y - 25.8) / 2.9
            d = nx * nx + ny * ny
            if d <= 1.0:
                pset(img, x, y, SH0 if d < 0.72 else SH1)

    for x in range(7, 25):
        wy = 1 if 10 <= x <= 14 else 0
        sy = 29 + wy
        pset(img, x, sy + 1, SH0 if 9 <= x <= 22 else SH1)
        if 8 <= x <= 23:
            pset(img, x, sy, SH0)

    # Helper to draw hamper front body and front half of rim (re-used for 3D overlap)
    def draw_hamper_body_and_rim(front_only=False):
        cx = 15.5
        # Side wicker handles
        if not front_only:
            for hy in range(15, 19):
                pset(img, 2, hy, V[0])
                pset(img, 3, hy, V[5] if hy <= 16 else V[3])
                pset(img, 28, hy, V[3] if hy <= 16 else V[1])
                pset(img, 29, hy, V[0])
            pset(img, 3, 14, V[0])
            pset(img, 3, 19, V[0])
            pset(img, 28, 14, V[0])
            pset(img, 28, 19, V[0])

        # Lower front wicker cylinder (y = 16..27)
        body_mask = set()
        for y in range(16, 28):
            t = (y - 16.0) / 8.5
            rx = 11.4 - 1.3 * min(1.0, max(0.0, t))
            for x in range(3, 29):
                dx = abs(x - cx)
                if dx <= rx:
                    y_bot = 24.3 + 2.7 * math.sqrt(max(0.0, 1.0 - (dx / 10.3) ** 2))
                    if y <= y_bot:
                        body_mask.add((x, y))

        for (x, y) in body_mask:
            is_edge = (
                (x - 1, y) not in body_mask
                or (x + 1, y) not in body_mask
                or (x, y + 1) not in body_mask
            )
            if is_edge:
                pset(img, x, y, V[0])
                continue

            # Wicker weave pattern: horizontal bands & alternating vertical/woven knots
            band = (y - 17) % 2
            knot = ((x + (y // 2) * 2) % 4) < 2
            rib = (x - 5) % 4 == 0

            # Top-left lighting across curved basket front
            if x < 10:
                base = 4 if knot else 3
                if band == 0 and knot:
                    base = 5
            elif x < 19:
                base = 3 if knot else 2
                if band == 0 and knot and x < 15:
                    base = 4
            else:
                base = 2 if knot else 1
                if x > 23:
                    base = 1

            # Under-rim shadow
            if y <= 19:
                base = max(1, base - 1)
            # Base braided foot trim
            if (x, y + 2) not in body_mask:
                base = 4 if x < 13 else (3 if x < 20 else 2)
            elif rib and band == 1:
                base = max(1, base - 1)

            pset(img, x, y, V[base])

        # Open 3/4 top plane: hollow dark interior + thick braided rim
        for y in range(11, 21):
            if front_only and y < 17:
                continue
            for x in range(3, 29):
                nx_o = (x - cx) / 12.1
                ny_o = (y - 15.8) / 4.2
                do = nx_o * nx_o + ny_o * ny_o

                nx_i = (x - cx) / 9.4
                ny_i = (y - 16.0) / 2.4
                di = nx_i * nx_i + ny_i * ny_i

                if di < 0.86 and not front_only:
                    # Hollow interior of hamper: left inner wall shaded, right-back catches top-left light
                    weave_row = y % 2 == 0
                    if x < 13:
                        col = V[0] if not weave_row else V[1]
                    elif x < 20:
                        col = V[1] if not weave_row else V[2]
                    else:
                        col = V[2] if not weave_row else V[3]
                    if ny_i < -0.55:
                        col = V[0]
                    pset(img, x, y, col)
                elif di < 1.0 and not front_only:
                    # Inner rim lip outline
                    pset(img, x, y, V[0] if y < 16 else V[1])
                elif 1.0 <= di and do <= 1.0:
                    # Braided wicker rim
                    is_outer = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        tx = ((x + ox) - cx) / 12.1
                        ty = ((y + oy) - 15.8) / 4.2
                        if tx * tx + ty * ty > 1.0:
                            is_outer = True
                            break
                    if is_outer:
                        # Under-rim border against front body uses V[1] on lit left, V[0] elsewhere
                        if y >= 18 and 6 <= x <= 14:
                            pset(img, x, y, V[1])
                        else:
                            pset(img, x, y, V[0])
                    else:
                        braid_groove = ((x + y) % 3) == 0
                        if y <= 14:
                            sh = 5 if x < 17 else 4
                            if x < 11 and not braid_groove:
                                sh = 6
                        elif y <= 17:
                            sh = 5 if x < 12 else (4 if x < 21 else 3)
                        else:
                            sh = 5 if x < 14 else (4 if x < 21 else 3)
                            if 8 <= x <= 14 and not braid_groove:
                                sh = 6
                        if braid_groove:
                            sh = max(2, sh - 2)
                        pset(img, x, y, V[sh])

    # Draw full hamper first (back rim + interior + front wall)
    draw_hamper_body_and_rim(front_only=False)

    # 2. Rising back leg of the broad rainbow ribbon emerging from inside the hamper (y = 7..18)
    for y in range(7, 19):
        x_left = 7 if y <= 14 else 8
        shade = 2 if y >= 15 else (3 if y >= 11 else 4)
        for s in range(7):
            pset(img, x_left + s, y, ribbon_col(s, shade))

    # Re-draw hamper front rim and front wall so the back leg clearly emerges FROM INSIDE the open top
    draw_hamper_body_and_rim(front_only=True)

    # 3. High loop arch curving over the open top (drawn from back theta=pi to front theta=0)
    steps = 180
    for i in range(steps + 1):
        theta = math.pi * (1.0 - i / steps)
        # Back-inner side of arch vs top crest vs front descending side
        if theta > 2.15:
            sh = 3
        elif theta > 1.75:
            sh = 4
        elif theta > 0.75:
            sh = 5  # Bright top-left lit crest of high loop
        else:
            sh = 4

        cy_off = 7.2 - 5.6 * math.sin(theta)
        cx_off = 5.0 * math.cos(theta)
        for s in range(7):
            px = int(round(12.0 + s + cx_off))
            py = int(round(cy_off))
            col = ribbon_col(s, sh)
            pset(img, px, py, col)
            # 2px vertical thickness across the flat crest so arch stays broad and solid
            if 0.35 < theta < 2.8:
                col_under = ribbon_col(s, max(2, sh - 1) if theta > 1.8 else sh)
                pset(img, px, py + 1, col_under)

    # Ensure top outer silhouette of arch crest has crisp self-colored dark edge pixels
    for x in range(9, 20):
        for y in range(1, 5):
            cur = pget(img, x, y)
            if cur[3] == 255 and pget(img, x, y - 1)[3] == 0:
                if x <= 12 and cur in PAL["red"]:
                    pset(img, x, y, PAL["red"][1])

    # 4. Cast shadow of descending front ribbon onto hamper front rim & wicker wall
    for y in range(17, 26):
        sx = 17 if 17 <= y <= 20 else 16
        cur = pget(img, sx, y)
        if cur[3] == 255:
            pset(img, sx, y, V[0] if y in (17, 20) else V[1])

    # 5. Front descending leg of ribbon (y = 7..23), bulging 1px forward over front rim (y = 17..20)
    for y in range(7, 24):
        x_left = 18 if 17 <= y <= 20 else 17
        if y <= 14:
            sh = 4
        elif y <= 18:
            sh = 5  # Catches light rolling over protruding front rim
        elif y <= 21:
            sh = 3
        else:
            sh = 2
        for s in range(7):
            pset(img, x_left + s, y, ribbon_col(s, sh))

    # Extend each vertical stripe down to its diagonal miter line (y = 23 + s)
    for s in range(7):
        vx = 17 + s
        for y in range(23, 23 + s + 1):
            sh = 2 if y < 23 + s - 1 else 3
            pset(img, vx, y, ribbon_col(s, sh))

    # 6. Ground fold resting in front of hamper (diagonal fold at x=17+s, running left to swallowtail tip)
    for s in range(7):
        x_end = 17 + s
        if s in (0, 6):
            x_tip = 7
        elif s in (1, 2, 4, 5):
            x_tip = 8
        else:
            x_tip = 9

        for x in range(x_tip, x_end + 1):
            wy = 1 if 10 <= x <= 14 else 0
            gy = 23 + s + wy

            # Shade flat top-facing ribbon fold on ground
            if x == x_tip:
                col = R_RAMPS[s][0]
            elif x >= x_end - 1:
                col = ribbon_col(s, 5 if s in (1, 2, 3) else 4)
            elif 11 <= x <= 14:
                col = ribbon_col(s, 5)
            else:
                col = ribbon_col(s, 4)

            pset(img, x, gy, col)
            # Fill 1px step transition at wave joints (x=10, x=14) so diagonal step has zero pinholes
            if x == 14:
                pset(img, 15, 23 + s + 1, ribbon_col(s, 3) if s < 6 else PAL["blue"][0])
            if x == 10:
                pset(img, 9, 23 + s + 1, ribbon_col(s, 3) if s < 6 else PAL["blue"][0])

    return img


def build_wishing_bean_pillow():
    """32x16: A split emerald velvet pod lies on its side, exposing three plump
    gold bean cushions above a thick cream seam along its lower lip."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    G = PAL["green"]    # 0..5 emerald velvet ramp
    Y = PAL["yellow"]   # 0..5 gold cushion ramp
    O = PAL["orange"]   # warm gold accent
    C = PAL["cream"]    # 0..6 thick cream seam ramp
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["asphalt"][1]

    # 1. Soft opaque contact shadow under the velvet pod
    for x in range(4, 28):
        pset(img, x, 14, SH0 if 7 <= x <= 24 else SH1)
    for x in range(8, 24):
        pset(img, x, 15, SH0 if 11 <= x <= 20 else SH1)

    # 2. Pod outer silhouette (lying on its side in 3/4 view, curled tips left & right)
    pod_mask = set()
    for x in range(1, 31):
        if x == 1:
            yt, yb = 5, 7
        elif x == 2:
            yt, yb = 4, 8
        elif x == 3:
            yt, yb = 3, 10
        elif x in (4, 5):
            yt, yb = 3, 11
        elif x in (6, 7):
            yt, yb = 2, 12
        elif x in (8, 9):
            yt, yb = 2, 13
        elif 10 <= x <= 21:
            yt, yb = 1, 14
        elif x in (22, 23):
            yt, yb = 2, 13
        elif x in (24, 25):
            yt, yb = 2, 12
        elif x in (26, 27):
            yt, yb = 3, 11
        elif x == 28:
            yt, yb = 4, 9
        elif x == 29:
            yt, yb = 4, 7
        else:  # x == 30 curled stem tip
            yt, yb = 3, 5

        for y in range(yt, yb + 1):
            pod_mask.add((x, y))

    # Render emerald velvet upper hood (3/4 top plane clearly visible) & lower front belly
    for (x, y) in pod_mask:
        is_border = (
            (x - 1, y) not in pod_mask
            or (x + 1, y) not in pod_mask
            or (x, y - 1) not in pod_mask
            or (x, y + 1) not in pod_mask
        )
        if is_border:
            pset(img, x, y, G[0])
            continue

        # Upper 3/4 top plane of velvet pod (y = 2..5) with soft velvet grazing sheen
        if y <= 5:
            if (x, y - 2) not in pod_mask:
                if 7 <= x <= 16:
                    col = G[5] if (x % 3 != 0) else G[4]
                elif x <= 22:
                    col = G[4]
                else:
                    col = G[3]
            elif y <= 3:
                col = G[3] if x <= 21 else G[2]
            else:
                col = G[4] if 6 <= x <= 19 else G[3]
            pset(img, x, y, col)
        elif y <= 10:
            # Deep emerald velvet interior cavity behind beans
            pset(img, x, y, G[0] if y <= 7 or x < 12 else G[1])
        else:
            # Lower emerald velvet pod front wall below the cream seam
            if x < 12:
                col = G[3] if y == 12 else G[2]
            elif x < 21:
                col = G[2] if y == 12 else G[1]
            else:
                col = G[1]
            pset(img, x, y, col)

    # Extra dark velvet interior fold under upper hood lip (y = 4..5, x = 5..26)
    for x in range(5, 27):
        gy = 4 if 8 <= x <= 23 else 5
        pset(img, x, gy, G[1] if 7 <= x <= 18 else G[0])
        pset(img, x, gy + 1, G[0])

    # 3. Three plump gold bean cushions nestled side-by-side inside the split pod
    beans = [
        (5, 11, 4, 10),   # Left plump gold bean cushion (7x7)
        (12, 19, 4, 10),  # Center plump gold bean cushion (8x7)
        (20, 26, 4, 10),  # Right plump gold bean cushion (7x7)
    ]

    for bx0, bx1, by0, by1 in beans:
        bw = bx1 - bx0 + 1
        bh = by1 - by0 + 1
        bcx = (bx0 + bx1) / 2.0
        bcy = (by0 + by1) / 2.0
        bean_pts = set()
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                nx = (x - bcx) / (bw * 0.54)
                ny = (y - bcy) / (bh * 0.55)
                if nx * nx + ny * ny <= 1.05:
                    bean_pts.add((x, y))

        for (x, y) in bean_pts:
            is_edge = (
                (x - 1, y) not in bean_pts
                or (x + 1, y) not in bean_pts
                or (x, y - 1) not in bean_pts
                or (x, y + 1) not in bean_pts
            )
            rel_x = (x - bx0) / max(1, bw - 1)
            rel_y = (y - by0) / max(1, bh - 1)

            if is_edge:
                if rel_y < 0.35 and rel_x < 0.65:
                    pset(img, x, y, Y[1])
                else:
                    pset(img, x, y, Y[0])
                continue

            # Plump 3/4 top-left lit gold cushion volume
            light = (1.0 - rel_x) * 0.52 + (1.0 - rel_y) * 0.58
            if light > 0.78:
                col = Y[5]
            elif light > 0.56:
                col = Y[4]
            elif light > 0.36:
                col = Y[3]
            elif light > 0.22:
                col = O[3] if rel_y > 0.6 else Y[2]
            else:
                col = Y[2]
            pset(img, x, y, col)

        # Subtle plush bean-hilum / pillow dimple near lower-center of each cushion
        dx_dimple = int(round(bcx))
        pset(img, dx_dimple, by0 + 4, Y[2])
        pset(img, dx_dimple - 1, by0 + 2, Y[5])

    # 4. Thick cream seam curving along the pod's lower lip right beneath the three beans
    for x in range(3, 29):
        if x == 3 or x == 28:
            sy_top, sy_bot = 8, 9
        elif x in (4, 5) or x in (26, 27):
            sy_top, sy_bot = 9, 10
        elif x in (6, 7, 8) or x in (23, 24, 25):
            sy_top, sy_bot = 10, 11
        else:  # x = 9..22: thick 2-3px corded cream welt across front lower lip
            sy_top, sy_bot = 10, 12

        twist = (x % 3) == 0

        for y in range(sy_top, sy_bot + 1):
            if y == sy_top:
                if x < 8:
                    col = C[4] if twist else C[5]
                elif x <= 19:
                    col = C[4] if twist else C[6]
                elif x <= 24:
                    col = C[3] if twist else C[5]
                else:
                    col = C[2] if twist else C[4]
            elif y == sy_bot and sy_bot - sy_top >= 2:
                col = C[1] if x > 18 or twist else C[2]
            else:
                if x <= 17:
                    col = C[3] if twist else C[5]
                elif x <= 23:
                    col = C[2] if twist else C[4]
                else:
                    col = C[1] if twist else C[3]
            pset(img, x, y, col)

        if x == 3:
            pset(img, 2, 8, C[0])
        if x == 28:
            pset(img, 28, 9, C[0])

    return img


def build_moonbeam_spinning_wheel():
    """32x48: A navy spinning wheel stands on a three-footed frame, with a solid
    silver crescent forming one side of the rim and a broad white skein resting
    across the front treadle."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    N = PAL["navy"]       # 0..5 navy frame & wheel wood
    S = PAL["steel"]      # 0..6 solid silver crescent & fittings
    W = PAL["coolwhite"]  # 0..5 white skein ramp
    W_HI = PAL["white"][6]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["asphalt"][1]

    # 1. Ground contact shadows under all 3 feet and front treadle
    def shadow_oval(cx, cy, rx, ry):
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    pset(img, x, y, SH0 if d < 0.6 else SH1)

    shadow_oval(15.5, 37.5, 3.2, 1.3)  # Rear-center foot shadow
    shadow_oval(4.5, 43.5, 3.2, 1.3)   # Front-left foot shadow
    shadow_oval(26.5, 43.5, 3.2, 1.3)  # Front-right foot shadow
    shadow_oval(15.5, 45.5, 5.8, 1.4)  # Front treadle shadow

    # 2. Three-footed navy frame legs (all 3 feet clearly visible in 3/4 view)
    # Foot 3: Rear-center leg (x = 14..17, y = 30..37)
    for y in range(30, 36):
        pset(img, 14, y, N[0])
        pset(img, 15, y, N[3] if y < 34 else N[2])
        pset(img, 16, y, N[1])
        pset(img, 17, y, N[0])
    # Turned rear foot pad (y = 35..37)
    for x in range(13, 19):
        pset(img, x, 35, N[0] if x in (13, 18) else (N[4] if x <= 15 else N[2]))
        pset(img, x, 36, N[0] if x in (13, 18) else (N[3] if x == 14 else N[1]))
    for x in range(14, 18):
        pset(img, x, 37, N[0])

    # Foot 1: Front-left angled leg (from x=6..9, y=31 to x=3..6, y=43)
    for y in range(31, 42):
        t = (y - 31.0) / 10.0
        lx = int(round(6.2 - 3.0 * t))
        pset(img, lx, y, N[0])
        pset(img, lx + 1, y, N[4] if y < 38 else N[3])
        pset(img, lx + 2, y, N[2])
        pset(img, lx + 3, y, N[0])
    # Turned front-left foot pad (x = 2..7, y = 41..43)
    for x in range(2, 7):
        pset(img, x, 41, N[0] if x in (2, 6) else (N[4] if x <= 4 else N[2]))
        pset(img, x, 42, N[0] if x in (2, 6) else (N[3] if x == 3 else N[1]))
    for x in range(3, 6):
        pset(img, x, 43, N[0])

    # Foot 2: Front-right angled leg (from x=22..25, y=31 to x=25..28, y=43)
    for y in range(31, 42):
        t = (y - 31.0) / 10.0
        rx = int(round(21.8 + 3.0 * t))
        pset(img, rx, y, N[0])
        pset(img, rx + 1, y, N[3])
        pset(img, rx + 2, y, N[1])
        pset(img, rx + 3, y, N[0])
    # Turned front-right foot pad (x = 25..29, y = 41..43)
    for x in range(25, 30):
        pset(img, x, 41, N[0] if x in (25, 29) else (N[3] if x <= 27 else N[2]))
        pset(img, x, 42, N[0] if x in (25, 29) else (N[2] if x == 26 else N[1]))
    for x in range(26, 29):
        pset(img, x, 43, N[0])

    # Lower stretcher hinge bar between front legs (y = 39..40)
    for x in range(6, 26):
        if x in (14, 15, 16, 17):
            continue
        pset(img, x, 39, N[3] if x < 16 else N[2])
        pset(img, x, 40, N[0])

    # Footman drive rod on right connecting wheel crank down to treadle
    draw_line_px(img, 19, 14, 21, 39, S[2])
    draw_line_px(img, 18, 14, 20, 39, S[4])

    # 3. 3/4 Top-Down Navy Frame Table / Stock (y = 24..31, x = 4..27)
    # Visible 5px-deep top plane (y = 24..28) + 3px front carved apron (y = 29..31)
    for y in range(24, 29):
        inset = max(0, 27 - y)
        x0 = 4 + (inset // 2)
        x1 = 27 - (inset // 2)
        for x in range(x0, x1 + 1):
            if y == 24 or x == x0 or x == x1:
                pset(img, x, y, N[0])
            elif y == 28:
                pset(img, x, y, N[5] if x < 15 else (N[4] if x < 22 else N[3]))
            else:
                if 13 <= x <= 18 and y in (25, 26):
                    pset(img, x, y, N[0] if y == 25 else N[1])
                elif y == 26 and x % 5 == 0:
                    pset(img, x, y, N[2])
                else:
                    pset(img, x, y, N[4] if x < 14 else (N[3] if x < 22 else N[2]))

    # Front vertical apron face of navy frame (y = 29..31)
    for x in range(4, 28):
        if x in (4, 27):
            pset(img, x, 29, N[0])
            pset(img, x, 30, N[0])
        else:
            pset(img, x, 29, N[2] if x < 17 else N[1])
            if 10 <= x <= 21:
                pset(img, x, 30, N[0])
            else:
                pset(img, x, 30, N[2] if x < 10 else N[1])
                pset(img, x, 31, N[0])
    pset(img, 7, 29, S[5])
    pset(img, 24, 29, S[4])

    # Small side distaff/bobbin post on right deck corner (x = 25..26, y = 20..26)
    for y in range(20, 27):
        pset(img, 25, y, N[3] if y < 25 else N[2])
        pset(img, 26, y, N[0])
    pset(img, 25, 19, S[5])
    pset(img, 24, 21, W[4])
    pset(img, 24, 22, W[2])

    # 4. Upright Wheel with Solid Silver Crescent Rim (extruded for 3/4 top-down depth)
    for y in range(13, 26):
        pset(img, 14, y, N[0])
        pset(img, 15, y, N[1])

    # 8 crisp navy spokes radiating from hub (15.5, 13.0)
    hub_x, hub_y = 15, 13
    spoke_targets = [
        (15, 3), (15, 22), (6, 13), (24, 13),
        (9, 6), (22, 6), (9, 20), (22, 20),
    ]
    for tx, ty in spoke_targets:
        draw_line_px(img, hub_x + 1, hub_y, tx + 1, ty, N[0])
        draw_line_px(img, hub_x, hub_y, tx, ty, N[3] if tx <= 16 else N[2])

    def in_crescent_2d(px, py, cy_c):
        if px > 17:
            return False
        nx_o = (px - 15.5) / 11.3
        ny_o = (py - cy_c) / 10.2
        if nx_o * nx_o + ny_o * ny_o > 1.0:
            return False
        nx_c = (px - 20.0) / 11.75
        ny_c = (py - cy_c) / 10.18
        if nx_c * nx_c + ny_c * ny_c <= 1.0:
            return False
        return True

    def in_navy_rim_2d(px, py, cy_c):
        if px < 14:
            return False
        nx_o = (px - 15.5) / 11.3
        ny_o = (py - cy_c) / 10.2
        ro = nx_o * nx_o + ny_o * ny_o
        if ro > 1.0:
            return False
        nx_i = (px - 15.5) / 8.5
        ny_i = (py - cy_c) / 7.5
        ri = nx_i * nx_i + ny_i * ny_i
        return ri >= 1.0

    cy_samples = [11.6, 12.1, 12.6, 13.2]

    navy_rim_all = set()
    navy_rim_front = set()
    silver_all = set()
    silver_front = set()

    for y in range(1, 26):
        for x in range(3, 29):
            if any(in_navy_rim_2d(x, y, c) for c in cy_samples):
                navy_rim_all.add((x, y))
            if in_navy_rim_2d(x, y, 13.2):
                navy_rim_front.add((x, y))

            if any(in_crescent_2d(x, y, c) for c in cy_samples):
                silver_all.add((x, y))
            if in_crescent_2d(x, y, 13.2):
                silver_front.add((x, y))

    # Render Navy Right Rim first
    for (x, y) in navy_rim_all:
        is_edge = (
            (x - 1, y) not in navy_rim_all
            or (x + 1, y) not in navy_rim_all
            or (x, y - 1) not in navy_rim_all
            or (x, y + 1) not in navy_rim_all
        )
        if is_edge:
            pset(img, x, y, N[0])
        elif (x, y) not in navy_rim_front:
            pset(img, x, y, N[5] if y < 12 else N[4])
        else:
            if y < 8:
                col = N[4]
            elif y < 17:
                col = N[3] if x < 25 else N[2]
            else:
                col = N[2] if y < 21 else N[1]
            pset(img, x, y, col)

    # Render Solid Silver Crescent forming the entire left side of the rim
    for (x, y) in silver_all:
        is_edge = (
            (x - 1, y) not in silver_all
            or (x + 1, y) not in silver_all
            or (x, y - 1) not in silver_all
            or (x, y + 1) not in silver_all
        )
        if is_edge:
            pset(img, x, y, S[0])
            continue

        if (x, y) not in silver_front:
            pset(img, x, y, W[5] if (y < 7 and x < 13) else S[6])
        else:
            light = (14.0 - x) * 0.45 + (14.0 - y) * 0.55
            if light > 8.5:
                col = W[5]
            elif light > 5.0:
                col = S[6]
            elif light > 1.5:
                col = S[5]
            elif light > -2.5:
                col = S[4]
            elif light > -6.0:
                col = S[3]
            else:
                col = S[2]
            pset(img, x, y, col)

    # Ensure sharp silver crescent horn tips gleam crisply at top and bottom junctions
    pset(img, 15, 2, S[6])
    pset(img, 16, 2, S[5])
    pset(img, 15, 23, S[4])
    pset(img, 16, 23, S[3])

    # Slim front axle fork & central turned hub (x = 14..17, y = 11..15)
    for y in range(15, 26):
        pset(img, 16, y, N[3] if y < 22 else N[2])
        pset(img, 17, y, N[0])

    for y in range(11, 16):
        for x in range(14, 18):
            if (x in (14, 17)) and (y in (11, 15)):
                continue
            if x == 14 or x == 17 or y == 11 or y == 15:
                pset(img, x, y, N[0])
            else:
                pset(img, x, y, N[3])
    pset(img, 15, 12, S[6])
    pset(img, 16, 12, S[5])
    pset(img, 15, 13, S[5])
    pset(img, 16, 13, S[3])

    # Delicate moonbeam thread running from wheel inner rim down to side bobbin
    draw_line_px(img, 20, 17, 24, 21, W[4])

    # 5. Front Navy Treadle projecting forward at bottom center (y = 39..46, x = 9..22)
    treadle_mask = set()
    for y in range(39, 46):
        t = (y - 39.0) / 6.0
        half_w = 6.2 - 1.7 * t
        for x in range(8, 24):
            if abs(x - 15.5) <= half_w:
                treadle_mask.add((x, y))

    for (x, y) in treadle_mask:
        is_edge = (
            (x - 1, y) not in treadle_mask
            or (x + 1, y) not in treadle_mask
            or (x, y - 1) not in treadle_mask
            or (x, y + 1) not in treadle_mask
        )
        if is_edge:
            pset(img, x, y, N[0])
        elif y >= 44:
            pset(img, x, y, N[3] if x < 16 else N[2])
        else:
            if x in (13, 15, 17) and y == 43:
                pset(img, x, y, N[1])
            else:
                pset(img, x, y, N[4] if x < 15 else N[2])
    for x in range(12, 20):
        pset(img, x, 46, N[0])

    # Cast 1px shadow from skein onto visible front nose of treadle
    for x in range(11, 21):
        if (x, 43) in treadle_mask:
            pset(img, x, 43, N[1] if 12 <= x <= 19 else N[0])

    # 6. Broad White Skein resting across the front treadle (x = 7..24, y = 37..43)
    skein_mask = set()
    for x in range(7, 25):
        if x in (7, 24):
            yt, yb = 39, 41
        elif x in (8, 9, 10, 11):
            yt, yb = 38, 42
        elif x in (12, 13):
            yt, yb = 38, 42
        elif x in (14, 15, 16, 17):
            yt, yb = 38, 42
        elif x in (18, 19):
            yt, yb = 38, 42
        else:  # x in 20..23 right loop end
            yt = 37 if x in (20, 21, 22) else 38
            yb = 41

        for y in range(yt, yb + 1):
            skein_mask.add((x, y))

    for (x, y) in skein_mask:
        is_edge = (
            (x - 1, y) not in skein_mask
            or (x + 1, y) not in skein_mask
            or (x, y - 1) not in skein_mask
            or (x, y + 1) not in skein_mask
        )
        if is_edge:
            pset(img, x, y, W[0])
            continue

        strand_groove = ((x + y * 2) % 4) == 0
        cinch_crease = (x == 15 and y >= 39) or (x == 16 and y <= 40)

        if (x, y - 2) not in skein_mask:
            if x <= 14 and not strand_groove and not cinch_crease:
                col = W_HI
            else:
                col = W[4] if (strand_groove or cinch_crease) else W[5]
        elif (x, y + 2) not in skein_mask:
            col = W[1] if (strand_groove or x > 18) else W[2]
        else:
            if cinch_crease:
                col = W[2]
            elif strand_groove:
                col = W[3]
            else:
                col = W[5] if x < 17 else W[4]

        pset(img, x, y, col)

    pset(img, 9, 40, W[2])
    pset(img, 10, 39, W_HI)
    pset(img, 21, 39, W[2])
    pset(img, 20, 38, W_HI)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rainbow-ribbon-hamper", (32, 32), build_rainbow_ribbon_hamper()),
        ("fa-wishing-bean-pillow", (32, 16), build_wishing_bean_pillow()),
        ("fa-moonbeam-spinning-wheel", (32, 48), build_moonbeam_spinning_wheel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()