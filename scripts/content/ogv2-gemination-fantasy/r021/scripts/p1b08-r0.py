import math
import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(col) for shades in PALETTE.values() for col in shades}


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel {idx}")


def draw_falcon_block():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cx = 15.5

    # 1. Soft stepped contact shadow (opaque dark ramp pixels)
    for y in range(21, 31):
        for x in range(2, 31):
            d = ((x - 16.2) / 13.4) ** 2 + ((y - 25.4) / 5.0) ** 2
            if d <= 1.0:
                put(img, x, y, c("ink", 1))
            if d <= 0.78:
                put(img, x, y, c("ink", 0))

    # 2. Turned oak block on a heavy flared foot
    def oak_radius(ht):
        if ht < 2.2:
            # Heavy flared base plinth rim
            return 12.5 - 0.18 * (ht / 2.2)
        elif ht < 5.6:
            # Sweeping concave flared foot shoulder
            t = (ht - 2.2) / 3.4
            return 7.1 + 5.22 * ((1.0 - t) ** 1.55)
        elif ht < 8.4:
            # Turned low block waist with central lathe bead
            bead = max(0.0, 1.0 - ((ht - 7.0) / 0.95) ** 2)
            return 6.9 + 1.05 * bead
        elif ht < 11.4:
            # Upper flared oak cup supporting turf disc
            t = (ht - 8.4) / 3.0
            return 7.1 + 3.8 * (t ** 0.85)
        else:
            return 10.9

    aspect = 0.40
    oak_buf = {}
    steps = 100
    for s in range(steps + 1):
        ht = 13.0 * s / steps
        cy_h = 24.4 - ht
        rx_h = oak_radius(ht)
        ry_h = rx_h * aspect
        dr = (oak_radius(min(13.0, ht + 0.25)) - oak_radius(max(0.0, ht - 0.25))) / 0.5
        y0 = max(0, int(math.floor(cy_h - ry_h)))
        y1 = min(h - 1, int(math.ceil(cy_h + ry_h)))
        for py in range(y0, y1 + 1):
            for px in range(0, w):
                dx = (px - cx) / rx_h
                dy = (py - cy_h) / ry_h
                if dx * dx + dy * dy <= 1.0:
                    # Prefer front-facing lower-y silhouette / higher layer appropriately
                    # In 3/4 view, higher ht overwrites lower ht except back half occluded by front
                    if dy >= -0.15 or (px, py) not in oak_buf or ht > oak_buf[(px, py)][0]:
                        oak_buf[(px, py)] = (ht, dx, dy, dr)

    oak_coords = set(oak_buf.keys())
    oak_pixels = {}
    for (px, py), (ht, dx, dy, dr) in oak_buf.items():
        is_outline = False
        for nx_p, ny_p in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx_p, ny_p) not in oak_coords:
                is_outline = True
                break
        if is_outline:
            oak_pixels[(px, py)] = 0
            continue

        # Top-left directional lighting + lathe slope normal
        light = 0.52 - 0.52 * dx
        if dr < -0.45:
            # Flared foot upward-facing shoulder catches top-left light
            light += 0.26 * min(1.0, -dr / 2.2) * max(0.1, dy + 0.4)
        elif dr > 0.45:
            # Underside of upper oak cup sits in shade
            light -= 0.24

        # Turned lathe creases and highlight ridges
        if 2.0 <= ht <= 2.45 and dy > 0.1:
            light += 0.16 if dx < 0.25 else -0.12
        if 5.3 <= ht <= 5.85:
            light -= 0.20
        if 6.85 <= ht <= 7.45 and dx < 0.2:
            light += 0.18
        if 8.1 <= ht <= 8.55:
            light -= 0.18

        # Subtle oak wood grain texture
        grain = ((px * 5 + int(ht * 2.0)) % 9 == 0) and (0.2 < abs(dx) < 0.85)
        if grain:
            light -= 0.11

        if light >= 0.84:
            shade = 6
        elif light >= 0.60:
            shade = 5
        elif light >= 0.36:
            shade = 4
        else:
            shade = 2
        oak_pixels[(px, py)] = shade

    for (px, py), shade in oak_pixels.items():
        put(img, px, py, c("wood", shade))

    # 3. Wide green turf disc capping the oak block
    turf_top_cy = 8.1
    turf_rx = 12.6
    turf_ry = 5.0
    turf_rim_drop = 2.4
    turf_coords = set()
    turf_top_coords = set()

    for py in range(2, 18):
        for px in range(2, 30):
            dx = (px - cx) / turf_rx
            if abs(dx) > 1.0:
                continue
            dy_top = (py - turf_top_cy) / turf_ry
            if dx * dx + dy_top * dy_top <= 1.0:
                turf_coords.add((px, py))
                turf_top_coords.add((px, py))
            else:
                # Front overhanging sod thickness + uneven grassy fringe
                y_edge_top = turf_top_cy + turf_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
                tuft = 0.55 if ((px * 7 + 3) % 4 == 0 and abs(dx) < 0.88) else 0.0
                if turf_top_cy <= py <= y_edge_top + turf_rim_drop + tuft:
                    turf_coords.add((px, py))

    # Cast overhang shadow from wide turf disc onto upper oak block
    for (px, py) in turf_coords:
        for sy in (py + 1, py + 2):
            if (px, sy) in oak_pixels and (px, sy) not in turf_coords:
                cur = oak_pixels[(px, sy)]
                if cur != 0:
                    darkened = 0 if sy == py + 1 and cur == 2 else 2
                    oak_pixels[(px, sy)] = darkened
                    put(img, px, sy, c("wood", darkened))

    rng = random.Random(101)
    tuft_highlights = set()
    tuft_shadows = set()
    for _ in range(28):
        tx = rng.randint(5, 26)
        ty = rng.randint(4, 12)
        if (tx, ty) in turf_top_coords:
            tuft_highlights.add((tx, ty))
            if (tx + 1, ty + 1) in turf_top_coords:
                tuft_shadows.add((tx + 1, ty + 1))

    for (px, py) in sorted(turf_coords):
        is_outline = False
        for nx_p, ny_p in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx_p, ny_p) not in turf_coords:
                is_outline = True
                break
        if is_outline:
            put(img, px, py, c("foliage", 0))
            continue

        dx = (px - cx) / turf_rx
        dy = (py - turf_top_cy) / turf_ry
        if (px, py) in turf_top_coords:
            # Top plane of turf disc
            val = 0.65 - 0.30 * dx - 0.22 * dy
            if (px, py) in tuft_highlights and val > 0.38:
                shade = 6
            elif (px, py) in tuft_shadows:
                shade = 2
            elif (px + py * 2) % 5 == 0 and val > 0.58:
                shade = 6
            elif val >= 0.62:
                shade = 5
            elif val >= 0.40:
                shade = 4
            else:
                shade = 2
            # Crisp front edge highlight of turf top plane
            if (px, py + 1) in turf_coords and (px, py + 1) not in turf_top_coords and dx < 0.35:
                shade = 5 if dx > -0.15 else 6
        else:
            # Vertical cropped sod edge
            if dx < -0.35:
                shade = 4
            elif dx < 0.20:
                shade = 4 if (px % 3 == 0) else 2
            else:
                shade = 2
        put(img, px, py, c("foliage", shade))

    # 4. Large brass tether ring resting against the near side
    rcx, rcy = 17.0, 23.2
    rx_out, ry_out = 5.35, 4.55
    rx_in, ry_in = 1.85, 1.55

    ring_pixels = {}
    for py in range(18, 29):
        for px in range(11, 24):
            r_out = math.hypot((px - rcx) / rx_out, (py - rcy) / ry_out)
            r_in = math.hypot((px - rcx) / rx_in, (py - rcy) / ry_in)
            if r_out <= 1.0 and r_in >= 1.0:
                dx = (px - rcx) / rx_out
                dy = (py - rcy) / ry_out
                if r_out > 0.82:
                    shade = 0
                elif r_in < 1.38:
                    # Inner ring bevel: dark outline with slight lower-right metallic catch
                    shade = 1 if (dx > 0.0 and dy > 0.0) else 0
                else:
                    ang_light = -0.65 * dx - 0.65 * dy
                    if ang_light > 0.42:
                        shade = 5
                    elif ang_light > 0.05:
                        shade = 4
                    elif ang_light > -0.32:
                        shade = 3
                    else:
                        shade = 1
                ring_pixels[(px, py)] = shade

    # Cast shadow of the brass ring onto the flared oak foot
    for (px, py) in ring_pixels:
        sp = (px + 1, py + 1)
        if sp not in ring_pixels and sp in oak_pixels:
            oak_s = 0 if oak_pixels[sp] <= 2 else 2
            put(img, sp[0], sp[1], c("wood", oak_s))

    # Paint ring pixels
    for (px, py), shade in ring_pixels.items():
        put(img, px, py, c("yellow", shade))

    # Brass eye-staple driven into the oak waist holding the top of the ring
    staple = [
        (16, 18, "wood", 0),
        (17, 18, "yellow", 0),
        (18, 18, "yellow", 0),
        (16, 19, "yellow", 0),
        (17, 19, "yellow", 5),
        (18, 19, "yellow", 3),
        (19, 19, "yellow", 0),
        (16, 20, "yellow", 0),
        (17, 20, "yellow", 4),
        (18, 20, "yellow", 1),
    ]
    for sx, sy, ramp, sh in staple:
        put(img, sx, sy, c(ramp, sh))

    return img


def draw_game_panniers():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    baskets = [
        (12.5, 3, 22),   # Left pannier
        (34.5, 25, 44),  # Right pannier
    ]

    # 1. Grounded contact shadow beneath both flat-seated panniers
    for cx_b, x0, x1 in baskets:
        for px in range(x0 - 1, x1 + 2):
            u = max(-1.0, min(1.0, (px - cx_b) / 10.6))
            yb = int(round(23.2 + 5.8 * math.sqrt(max(0.0, 1.0 - u * u))))
            for py in range(yb - 2, min(31, yb + 3)):
                if py == yb + 2 or px in (x0 - 1, x1 + 1):
                    if img.getpixel((px, py))[3] == 0:
                        put(img, px, py, c("ink", 1))
                else:
                    put(img, px, py, c("ink", 0))
    # Bridge ambient shadow between bases
    for px in (22, 23, 24, 25):
        for py in range(23, 28):
            sh = 0 if 24 <= py <= 26 else 1
            if sh == 0 or img.getpixel((px, py))[3] == 0:
                put(img, px, py, c("ink", sh))

    # 2. Two tall D-shaped willow panniers with open dark mouths
    for b_idx, (cx_b, x0, x1) in enumerate(baskets):
        hw = 9.8
        col_bounds = {}
        for px in range(x0, x1 + 1):
            u = (px - cx_b) / hw
            sq = math.sqrt(max(0.0, 1.0 - u * u))
            # Flat back along top (y=5), deep bowed D-belly in front (down to y=14)
            y_back = 5 + (1 if abs(u) > 0.86 else 0)
            y_front_rim = int(round(6.2 + 7.8 * sq))
            y_base = int(round(22.6 + 5.6 * sq))
            col_bounds[px] = (u, y_back, y_front_rim, y_base)

        for px in range(x0, x1 + 1):
            u, y_back, y_front_rim, y_base = col_bounds[px]
            is_side_edge = px in (x0, x1)
            is_inner_rim_side = px in (x0 + 1, x1 - 1)

            for py in range(y_back, y_base + 1):
                # Outer left/right/back/bottom silhouette outline in straw[0]
                if is_side_edge or py == y_back or py == y_base:
                    put(img, px, py, c("straw", 0))
                    continue

                # Top D-plane: braided willow rim + open dark mouth
                if py <= y_front_rim:
                    if py == y_front_rim:
                        # Crease line under front braided lip
                        put(img, px, py, c("straw", 0 if u > 0.1 else 1))
                    elif is_inner_rim_side or py == y_back + 1 or py in (y_front_rim - 1, y_front_rim - 2):
                        # Thick braided willow rim around D-perimeter
                        braid = (px + py) % 2 == 0
                        if py == y_back + 1:
                            sh = 5 if (u < 0.25 and braid) else (4 if u < 0.55 else 2)
                        elif u < -0.2:
                            sh = 5 if braid else 4
                        elif u < 0.35:
                            sh = 4 if braid else 2
                        else:
                            sh = 2 if braid else 1
                        put(img, px, py, c("straw", sh))
                    elif px in (x0 + 2, x1 - 2) or py == y_back + 2:
                        # Inner rim lip outline around dark cavity
                        put(img, px, py, c("straw", 0))
                    else:
                        # Open dark mouth interior
                        if u > -0.15 and py <= y_back + 4:
                            # Faint light catching inner rear wicker wall
                            sh = 2 if (py % 2 == 0 and u > 0.2) else 1
                        else:
                            sh = 0
                        put(img, px, py, c("darkwood", sh))
                    continue

                # Flat-seated braided willow base ring
                if py >= y_base - 2:
                    if py == y_base - 2:
                        put(img, px, py, c("straw", 1 if u < 0.2 else 0))
                    else:
                        braid = (px % 2 == 0)
                        if u < -0.25:
                            sh = 5 if braid else 4
                        elif u < 0.3:
                            sh = 4 if braid else 2
                        else:
                            sh = 2 if braid else 1
                        put(img, px, py, c("straw", sh))
                    continue

                # Tall curved woven willow front face
                if py == y_front_rim + 1:
                    # Rim overhang shadow
                    put(img, px, py, c("straw", 1 if u < 0.25 else 0))
                    continue

                # Curved horizontal willow weave courses wrapping D-front
                wy = py - int(round(0.62 * (y_front_rim - 6)))
                course = wy // 2
                is_course_top = (wy % 2 == 0)
                stake_offset = 2 if (course % 2 == 1) else 0
                is_stake_dip = ((px + stake_offset) % 4 == 0)

                # Base cylinder light from top-left
                if u < -0.35:
                    sh = 5 if (is_course_top and not is_stake_dip) else (2 if is_stake_dip else 4)
                elif u < 0.25:
                    sh = 4 if (is_course_top and not is_stake_dip) else (1 if is_stake_dip else 2)
                elif u < 0.68:
                    sh = 2 if (is_course_top and not is_stake_dip) else 1
                else:
                    sh = 1 if not is_stake_dip else 0
                put(img, px, py, c("straw", sh))

    # 3. Broad chestnut straps down their woven fronts (plus rear rim anchor tabs)
    for cx_s in (12, 34):
        # Rear rim harness anchor tab on flat back wall
        for px in range(cx_s - 2, cx_s + 3):
            for py in (4, 5, 6):
                if px in (cx_s - 2, cx_s + 2) or py in (4, 6):
                    put(img, px, py, c("floorwood", 0))
                else:
                    put(img, px, py, c("floorwood", 3 if px <= cx_s else 2))

        # Cast shadow to the right of the broad vertical front strap
        for py in range(13, 28):
            put(img, cx_s + 3, py, c("straw", 0 if py >= 26 else 1))

        # Broad 5px chestnut strap hooking over front rim and running down woven front
        for py in range(12, 29):
            for px in range(cx_s - 2, cx_s + 3):
                if py in (12, 28) or px in (cx_s - 2, cx_s + 2):
                    put(img, px, py, c("floorwood", 0))
                elif py == 13:
                    # Rounded top bend over the front basket rim
                    put(img, px, py, c("floorwood", 4 if px <= cx_s else 3))
                else:
                    if px == cx_s - 1:
                        sh = 4 if py < 24 else 3
                    elif px == cx_s:
                        sh = 0 if py in (24, 26) else 3
                    else:
                        sh = 2 if py < 23 else 1
                    put(img, px, py, c("floorwood", sh))

        # Brass buckle centered on each front chestnut strap (y = 18..21)
        for py in range(18, 22):
            for px in range(cx_s - 2, cx_s + 3):
                is_edge = py in (18, 21) or px in (cx_s - 2, cx_s + 2)
                if is_edge:
                    if (px == cx_s - 2 and py == 18) or (px == cx_s + 2 and py == 21):
                        put(img, px, py, c("yellow", 0))
                    elif py == 18 or px == cx_s - 2:
                        put(img, px, py, c("yellow", 5 if (px <= cx_s and py == 18) else 4))
                    elif py == 21 and px == cx_s + 1:
                        put(img, px, py, c("yellow", 1))
                    else:
                        put(img, px, py, c("yellow", 3))
                else:
                    # Inner buckle window with brass prong
                    if px == cx_s and py == 20:
                        put(img, px, py, c("yellow", 4))
                    else:
                        put(img, px, py, c("floorwood", 1))

    # 4. Connecting leather yoke bridging across the top of both panniers
    yoke_coords = set()
    for px in range(16, 32):
        dist = abs(px - 23.5)
        if dist <= 2.6:
            # Central arched bridge across gap
            yt, yb = 3, 13
        elif dist <= 5.0:
            # Inner shoulder saddle pads over basket inner rims
            yt, yb = 4, 10
        else:
            # Anchored yoke wings on inner back corners (keeps open mouths wide & clear)
            yt, yb = 4, 8
        for py in range(yt, yb + 1):
            yoke_coords.add((px, py))

    # Trim yoke corners for smooth saddlery silhouette
    for corner in ((16, 4), (16, 8), (31, 4), (31, 8), (21, 13), (26, 13)):
        yoke_coords.discard(corner)

    # Cast 1px yoke shadow onto willow rims beneath
    for (px, py) in yoke_coords:
        if (px, py + 1) not in yoke_coords and py + 1 < h:
            cur = img.getpixel((px, py + 1))
            if cur[3] == 255 and (cur[:3] != hex_to_rgb(PALETTE["darkwood"][0])):
                put(img, px, py + 1, c("straw", 0))

    for (px, py) in sorted(yoke_coords):
        is_outline = False
        for nx_p, ny_p in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx_p, ny_p) not in yoke_coords:
                is_outline = True
                break
        if is_outline:
            put(img, px, py, c("wood", 0))
            continue

        # Saddle-tree central slot / stitched contour
        if px in (23, 24) and 5 <= py <= 7:
            put(img, px, py, c("wood", 1 if py == 5 else 0))
            continue

        if py <= 5:
            sh = 5 if px < 25 else 4
        elif py <= 7:
            sh = 4 if px < 24 else 3
        elif py <= 9:
            sh = 3 if px < 24 else 1
        else:
            sh = 1
        put(img, px, py, c("wood", sh))

    # Brass saddle rivets fastening yoke wings onto both panniers
    for rx_p, ry_p in ((18, 6), (29, 6)):
        put(img, rx_p, ry_p, c("yellow", 5))
        put(img, rx_p + 1, ry_p, c("yellow", 3))
        put(img, rx_p, ry_p + 1, c("yellow", 0))

    return img


def draw_blanket_ladder():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Grounded contact shadow connecting A-frame rear feet and front feet
    for py in range(38, 47):
        for px in range(3, 29):
            # Left foot shadow diagonal (rear foot ~x=8,y=39 to front foot ~x=6,y=45)
            in_left = (3 <= px <= 10) and (38 <= py <= 46) and abs((px - 6) + 0.35 * (py - 44)) <= 2.6
            # Right foot shadow diagonal (rear foot ~x=23,y=39 to front foot ~x=25,y=45)
            in_right = (21 <= px <= 28) and (38 <= py <= 46) and abs((px - 25) - 0.35 * (py - 44)) <= 2.6
            # Soft ambient floor shadow under lower blanket
            in_mid = (8 <= px <= 24) and (42 <= py <= 44)
            if in_left or in_right:
                core = (4 <= px <= 9 or 22 <= px <= 27) and (39 <= py <= 45)
                put(img, px, py, c("ink", 0 if core else 1))
            elif in_mid:
                put(img, px, py, c("ink", 1))

    # 2. Rear freestanding A-frame support legs & side spreader bars (shaded darker pine)
    # Left rear leg (x = 7..9, y = 4..40) and Right rear leg (x = 22..24, y = 4..40)
    for rx0, rx1 in ((7, 9), (22, 24)):
        for py in range(4, 41):
            for px in range(rx0, rx1 + 1):
                if py in (4, 40) or px in (rx0, rx1):
                    put(img, px, py, c("cedar", 0))
                else:
                    put(img, px, py, c("cedar", 4 if py < 10 else 2))

    # Side A-frame spreader bars near base (y = 38..40)
    for py in range(38, 41):
        for px in list(range(6, 10)) + list(range(22, 26)):
            if py in (38, 40):
                put(img, px, py, c("cedar", 0))
            else:
                put(img, px, py, c("cedar", 2))

    # 3. Front rounded pine rails (rising well above top rung) & exposed top pine rung
    # Left rail: x = 4..8, Right rail: x = 23..27, y = 2..45
    for side, (x0, x1) in enumerate(((4, 8), (23, 27))):
        for py in range(2, 46):
            for px in range(x0, x1 + 1):
                # Rounded top dome cap (y=2) and rounded bottom foot (y=45)
                if py in (2, 45) and px in (x0, x1):
                    continue
                if py in (2, 45) or px in (x0, x1):
                    put(img, px, py, c("cedar", 0))
                    continue
                if py == 3 and px in (x0 + 1, x1 - 1):
                    # Rounded bullnose top plane bevel
                    put(img, px, py, c("cedar", 6 if px == x0 + 1 else 5))
                    continue

                # 3/4 top-down rounded rail shading (top dome y=3..5, front-sloped rail below)
                if py <= 5:
                    sh = 6 if px <= x0 + 2 else 5
                else:
                    if side == 0:
                        # Left rail lit strongly on left/front
                        sh = 6 if px == x0 + 1 else (5 if px == x0 + 2 else 4)
                    else:
                        # Right rail catches light on left inner edge, shaded on right
                        sh = 5 if px == x0 + 1 else (4 if px == x0 + 2 else 2)
                put(img, px, py, c("cedar", sh))

    # Top pine rung (y = 10..13, x = 8..23) clearly below the rounded rail tops (y = 2..9)
    for py in range(10, 14):
        for px in range(8, 24):
            if py in (10, 13):
                put(img, px, py, c("cedar", 0))
            elif px == 8:
                put(img, px, py, c("cedar", 2))
            elif px == 23:
                put(img, px, py, c("cedar", 0))
            elif py == 11:
                # Visible horizontal top plane of top rung
                put(img, px, py, c("cedar", 6 if px < 17 else 5))
            else:
                # Front face of top rung
                sh = 5 if px < 14 else (4 if px < 19 else 2)
                put(img, px, py, c("cedar", sh))
    # Rung cast shadow onto right inner pine rail
    put(img, 24, 12, c("cedar", 2))
    put(img, 24, 13, c("cedar", 2))

    # 4. Two thick folded blankets forming stepped bands of russet and cream across the front
    def draw_folded_blanket(y_top, y_fold, y_band_split, y_bot, has_upper_shadow):
        bx0, bx1 = 7, 24
        for py in range(y_top, y_bot + 1):
            is_russet_zone = (py < y_band_split)
            ramp = "aka" if is_russet_zone else "cream"

            for px in range(bx0, bx1 + 1):
                # Plush rounded wool corners
                if (py == y_top or py == y_bot) and px in (bx0, bx1):
                    continue
                # Material-matched outline
                if py in (y_top, y_bot) or px in (bx0, bx1):
                    put(img, px, py, c(ramp, 0))
                    continue
                if (py in (y_top + 1, y_bot - 1)) and px in (bx0 + 1, bx1 - 1):
                    if py == y_top + 1 and px == bx1 - 1:
                        put(img, px, py, c(ramp, 2))
                        continue

                # Horizontal lighting factor (top-left light)
                is_left = px <= 14
                is_mid = 15 <= px <= 19

                if py <= y_fold:
                    # 3/4 Top horizontal folded shelf plane of blanket (russet)
                    if has_upper_shadow and py == y_top + 1:
                        # Step shadow cast by upper blanket onto back of lower blanket's top shelf
                        sh = 2
                    elif py == y_fold:
                        # Plush rounded front fold crest catching bright light
                        sh = 5 if (is_left or is_mid) else 4
                    else:
                        weave = ((px + py) % 3 == 0)
                        if is_left:
                            sh = 5 if weave else 4
                        elif is_mid:
                            sh = 4 if not weave else 5
                        else:
                            sh = 3 if not weave else 4
                    put(img, px, py, c("aka", sh))
                elif py < y_band_split:
                    # Vertical front hanging russet band
                    knit = (px % 2 == 0)
                    if py == y_band_split - 1:
                        # Subtle woven transition border stitch
                        sh = 3 if (is_left and knit) else 2
                    elif is_left:
                        sh = 4 if (py == y_fold + 1 and knit) else 3
                    elif is_mid:
                        sh = 3 if knit else 2
                    else:
                        sh = 2
                    put(img, px, py, c("aka", sh))
                else:
                    # Stepped lower cream band with visible double-folded bottom thickness
                    knit = (px % 2 == 0)
                    if py == y_bot - 2:
                        # Folded double-layer wool crease line showing blanket thickness
                        sh = 2 if not (px in (bx0 + 1, bx0 + 2)) else 4
                    elif py == y_bot - 1:
                        # Lower tucked wool layer peeking beneath crease
                        sh = 5 if is_left else (4 if is_mid else 2)
                    else:
                        if is_left:
                            sh = 6 if (py == y_band_split and knit) else 5
                        elif is_mid:
                            sh = 5 if knit else 4
                        else:
                            sh = 2 if not knit else 4
                    put(img, px, py, c("cream", sh))

        # Blanket cast shadow on right pine rail
        for py in range(y_top + 2, y_bot + 1):
            put(img, 25, py, c("cedar", 2))

    # Upper thick folded blanket (y = 15..27): top plane y=15..20, russet front y=21..23, cream band y=24..27
    draw_folded_blanket(y_top=15, y_fold=20, y_band_split=24, y_bot=27, has_upper_shadow=False)

    # Lower thick folded blanket stepped forward below (y = 28..41): top step shelf y=28..33, russet y=34..36, cream y=37..41
    draw_folded_blanket(y_top=28, y_fold=33, y_band_split=37, y_bot=41, has_upper_shadow=True)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-falcon-block", (32, 32), draw_falcon_block()),
        ("fa-game-panniers", (48, 32), draw_game_panniers()),
        ("fa-blanket-ladder", (32, 48), draw_blanket_ladder()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()