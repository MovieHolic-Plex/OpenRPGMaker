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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{name}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_hound_step_basket():
    """Draw 32x32 round low woven willow dog basket with front U-step dip and flat folded red plaid blanket."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    maple = PAL["maple"]
    asphalt = PAL["asphalt"]
    straw = PAL["straw"]

    # Column-wise geometric curves for 3/4 oval tapered willow basket (x = 2..29)
    y_back_top = {}
    y_outer_bot = {}
    y_front_rim = {}

    for x in range(2, 30):
        u = (x - 15.5) / 13.5
        s = math.sqrt(max(0.0, 1.0 - u * u))
        # Back rim arch (slightly higher back curve, y=3 at center, y=13 at sides)
        y_back_top[x] = int(round(13.0 - 9.8 * s))
        # Flared bottom contour (y=15 at outer sides x=2,29 down to y=27 at front center)
        y_outer_bot[x] = int(round(15.0 + 12.2 * (max(0.0, 1.0 - u * u) ** 0.62)))
        # Uncut front rim ellipse
        y_uncut = int(round(13.0 + 7.2 * s))
        y_front_rim[x] = y_uncut

    # Carve smooth flat-bottomed U-shaped step dip into the front rim (x = 9..22)
    step_profile = {
        9: 19,
        10: 21,
        11: 22,
        12: 23,
        13: 23,
        14: 23,
        15: 23,
        16: 23,
        17: 23,
        18: 23,
        19: 23,
        20: 22,
        21: 21,
        22: 19,
    }
    for x, yr in step_profile.items():
        y_front_rim[x] = yr

    # 1. Soft opaque contact shadow on ground shifted slightly bottom-right
    for x in range(4, 28):
        yb = y_outer_bot[x]
        put(img, x, yb + 1, asphalt[0])
        if 6 <= x <= 26:
            put(img, x + 1, yb + 1, asphalt[0])
        if 7 <= x <= 25:
            put(img, x + 1, yb + 2, asphalt[1])

    # 2. Back wall & concave interior woven willow wall
    for x in range(2, 30):
        yt = y_back_top[x]
        yb = y_outer_bot[x]
        nx = (x - 15.5) / 13.5  # -1 left, +1 right

        # Top outer silhouette outline
        put(img, x, yt, cha[0])

        # Rolled/braided back willow rim (2px thick)
        braid = (x + yt) % 3
        if nx < -0.25:
            rim_top = cha[7] if braid != 0 else cha[6]
            rim_low = cha[5] if braid != 1 else cha[6]
        elif nx < 0.35:
            rim_top = cha[6] if braid != 0 else cha[5]
            rim_low = cha[4] if braid != 1 else cha[5]
        else:
            rim_top = cha[5] if braid != 0 else cha[4]
            rim_low = cha[3] if braid != 1 else cha[4]

        if yt + 1 <= yb:
            put(img, x, yt + 1, rim_top)
        if yt + 2 <= yb:
            put(img, x, yt + 2, rim_low)

        # Concave inner wall (top-left light puts inner-left wall in shadow, inner-right wall lit)
        for y in range(yt + 3, yb):
            if y == yt + 3:
                # Overhang crease under rolled back rim
                put(img, x, y, cha[1] if nx < 0.2 else cha[2])
                continue
            # Horizontal woven willow pattern: 2px over, 1px under stake, staggered per row
            phase = (x + (y % 2) * 2) % 3
            weave_mod = 1 if phase == 0 else (0 if phase == 1 else -1)
            # Vertical stake shadow every 4px
            if x % 4 == 0 and phase == 2:
                weave_mod = -1
            # Concave interior lighting
            if nx < -0.35:
                base = 2
            elif nx < 0.15:
                base = 3
            else:
                base = 4
            shade = max(1, min(6, base + weave_mod))
            put(img, x, y, cha[shade])

    # 3. Flat folded plain red plaid wool blanket recessed inside basket floor
    # Inner floor ellipse centered at (15.5, 16.8), rx=11.0, ry=6.3
    for x in range(5, 27):
        dx = (x - 15.5) / 11.0
        if abs(dx) >= 1.0:
            continue
        half_h = 6.3 * math.sqrt(1.0 - dx * dx)
        by_top = int(round(16.8 - half_h))
        by_bot = int(round(16.8 + half_h))
        # Clamp within basket walls
        by_top = max(by_top, y_back_top[x] + 4)
        by_bot = min(by_bot, y_outer_bot[x] - 1)

        for y in range(by_top, by_bot + 1):
            # Asymmetric flat folded top flap covering x >= 9 and above angled crease
            y_fold = 16 + (x - 9) // 6
            on_upper_fold = (x >= 9) and (y <= y_fold)

            # Offset plaid grid across fold so the two flat layers read unmistakably as folded cloth
            px = x if on_upper_fold else (x + 2)
            py = y if on_upper_fold else (y + 1)

            # Base rust-red wool tone with top-left to bottom-right planar shading
            lit_zone = (x + y) < 31
            base_idx = 4 if lit_zone else 3

            # Tartan plaid pattern: 2px deep crimson bands + 1px warm tan overcheck lines
            xm = px % 6
            ym = py % 5
            dark_v = xm in (2, 3)
            dark_h = ym == 2
            tan_v = xm == 0
            tan_h = ym == 0

            if tan_v or tan_h:
                if dark_v or dark_h:
                    col = cha[4]
                elif tan_v and tan_h:
                    col = straw[4]
                else:
                    col = cha[5] if lit_zone else straw[2]
            else:
                idx = base_idx
                if dark_v and dark_h:
                    idx = 1
                elif dark_v or dark_h:
                    idx = 2
                col = maple[idx]

            # Highlight along folded cloth edges
            if on_upper_fold and (x == 9 or y == y_fold):
                if not (dark_v or dark_h):
                    col = maple[5] if x < 18 else maple[4]

            # Crisp 1px fold drop-shadow immediately outside the upper folded layer
            if (not on_upper_fold) and (
                (x == 8 and 11 <= y <= y_fold)
                or (x >= 9 and y == y_fold + 1)
            ):
                col = maple[1] if not (dark_v and dark_h) else maple[0]

            # Cast shadow from inner basket wall onto top & left rim of flat blanket
            if y == by_top or (x <= 6 and y <= by_top + 2):
                col = maple[1] if (dark_v or dark_h) else maple[2]
            elif y == by_top + 1 and x < 16:
                if col == maple[4]:
                    col = maple[3]
                elif col == cha[5]:
                    col = cha[4]

            # Front edge thickness of folded blanket visible inside the U-step cutout
            if 11 <= x <= 20 and y == y_front_rim[x] - 1:
                col = maple[1] if (dark_v or dark_h or x >= 17) else maple[2]

            put(img, x, y, col)

    # 4. Front woven willow wall, U-shaped step sill, and continuous rolled rim
    for x in range(2, 30):
        yf = y_front_rim[x]
        yb = y_outer_bot[x]
        nx = (x - 15.5) / 13.5

        for y in range(yf, yb + 1):
            if y == yb:
                put(img, x, y, cha[0])
                continue

            # Outer left/right silhouette edges
            if x in (2, 29):
                put(img, x, y, cha[0])
                continue

            # Upper edge of front rim where front wall overlaps interior blanket
            if y == yf:
                if 5 <= x <= 26:
                    put(img, x, y, cha[0])
                else:
                    put(img, x, y, cha[5] if nx < 0 else cha[3])
                continue

            # Rolled willow front rim / U-step threshold sill
            is_step_sill = 11 <= x <= 20
            if y == yf + 1 or (not is_step_sill and y == yf + 2 and yb - yf >= 5):
                braid = (x + y) % 3
                if nx < -0.35:
                    c = cha[7] if (y == yf + 1 and braid == 0) else cha[6]
                elif nx < 0.25:
                    c = cha[6] if (y == yf + 1 and braid != 2) else cha[5]
                else:
                    c = cha[5] if (y == yf + 1 and braid == 0) else cha[4]
                if y == yf + 2:
                    # Lower underside of rolled front rim
                    c = cha[4] if nx < 0.1 else cha[3]
                put(img, x, y, c)
                continue

            # Outer front & side woven willow basket wall
            phase = (x + (y % 2) * 2) % 3
            weave_mod = 1 if phase == 0 else (0 if phase == 1 else -1)
            if x % 4 == 1 and phase == 2:
                weave_mod = -1

            if nx < -0.4:
                base = 5
            elif nx < 0.15:
                base = 4
            elif nx < 0.55:
                base = 3
            else:
                base = 2

            # Cylindrical turn-under shading right above bottom outline
            if y == yb - 1:
                base = max(1, base - 1)

            shade = max(1, min(6, base + weave_mod))
            put(img, x, y, cha[shade])

    # Close vertical step connections along outer bottom & U-step slopes so outlines never gap
    for x in range(2, 29):
        yb1, yb2 = y_outer_bot[x], y_outer_bot[x + 1]
        if yb2 > yb1 + 1:
            for y in range(yb1 + 1, yb2):
                put(img, x + 1, y, cha[0])
        elif yb1 > yb2 + 1:
            for y in range(yb2 + 1, yb1):
                put(img, x, y, cha[0])

        yf1, yf2 = y_front_rim[x], y_front_rim[x + 1]
        if 8 <= x <= 22:
            if yf2 > yf1 + 1:
                for y in range(yf1 + 1, yf2):
                    put(img, x, y, cha[0])
            elif yf1 > yf2 + 1:
                for y in range(yf2 + 1, yf1):
                    put(img, x + 1, y, cha[0])

    return img


def render_single_canoe_seat(x0, y0, skew_dir, tier):
    """
    Build pixel dict {(x, y): (rgba, mat)} for one 23x8 wooden canoe seat:
    - dx 0..3: left short curved/slotted mounting end jutting out sideways
    - dx 4..18: pale rectangular wooden frame (15px wide x 8px high)
    - dx 7..15, fy 2..4: broad tan woven cane panel (9x3) enclosed in frame
    - dx 19..22: right short curved/slotted mounting end jutting out sideways
    tier: 0 (bottom, shaded), 1 (middle), 2 (top, brightest)
    """
    cha = PAL["cha"]
    cream = PAL["cream"]
    straw = PAL["straw"]

    if tier == 2:
        wood_spec = cream[6]
        wood_hi = cream[5]
        wood_mid = cha[7]
        wood_low = cha[6]
        front_lit = cha[5]
        front_dark = cha[4]
        cane_shades = [straw[0], straw[1], straw[2], straw[4], straw[5]]
    elif tier == 1:
        wood_spec = cream[5]
        wood_hi = cha[7]
        wood_mid = cha[6]
        wood_low = cha[5]
        front_lit = cha[4]
        front_dark = cha[3]
        cane_shades = [straw[0], straw[1], straw[2], straw[3], straw[4]]
    else:
        wood_spec = cha[7]
        wood_hi = cha[6]
        wood_mid = cha[5]
        wood_low = cha[4]
        front_lit = cha[3]
        front_dark = cha[2]
        cane_shades = [straw[0], straw[1], straw[1], straw[2], straw[3]]

    pixels = {}

    for dx in range(23):
        if skew_dir == 1:
            dy_shift = 0 if dx <= 11 else 1
        elif skew_dir == -1:
            dy_shift = 1 if dx < 11 else 0
        else:
            dy_shift = 0

        px = x0 + dx

        # Left curved mounting end (dx = 0..3)
        if dx <= 3:
            if dx == 0:
                for fy in range(2, 6):
                    pixels[(px, y0 + dy_shift + fy)] = (cha[0], "outline")
            else:
                pixels[(px, y0 + dy_shift + 1)] = (cha[0], "outline")
                pixels[(px, y0 + dy_shift + 2)] = (wood_hi if dx <= 2 else wood_mid, "wood")
                if dx == 1:
                    pixels[(px, y0 + dy_shift + 3)] = (wood_mid, "wood")
                else:
                    # Slotted rail notch inside mounting end
                    pixels[(px, y0 + dy_shift + 3)] = (cha[1], "outline")
                pixels[(px, y0 + dy_shift + 4)] = (wood_spec if dx == 1 else wood_hi, "wood")
                pixels[(px, y0 + dy_shift + 5)] = (front_lit, "wood")
                pixels[(px, y0 + dy_shift + 6)] = (cha[0], "outline")

        # Right curved mounting end (dx = 19..22)
        elif dx >= 19:
            if dx == 22:
                for fy in range(2, 6):
                    pixels[(px, y0 + dy_shift + fy)] = (cha[0], "outline")
            else:
                pixels[(px, y0 + dy_shift + 1)] = (cha[0], "outline")
                pixels[(px, y0 + dy_shift + 2)] = (wood_mid if dx < 21 else wood_low, "wood")
                if dx == 21:
                    pixels[(px, y0 + dy_shift + 3)] = (wood_low, "wood")
                else:
                    pixels[(px, y0 + dy_shift + 3)] = (cha[1], "outline")
                pixels[(px, y0 + dy_shift + 4)] = (wood_mid, "wood")
                pixels[(px, y0 + dy_shift + 5)] = (front_dark, "wood")
                pixels[(px, y0 + dy_shift + 6)] = (cha[0], "outline")

        # Rectangular pale wood frame + woven tan cane center (dx = 4..18)
        else:
            pixels[(px, y0 + dy_shift + 0)] = (cha[0], "outline")
            pixels[(px, y0 + dy_shift + 7)] = (cha[0], "outline")

            if dx in (4, 18):
                # Frame outer stiles where mounting rails emerge sideways
                is_left = dx == 4
                pixels[(px, y0 + dy_shift + 1)] = (cha[0], "outline")
                pixels[(px, y0 + dy_shift + 2)] = (wood_mid if is_left else wood_low, "wood")
                pixels[(px, y0 + dy_shift + 3)] = (front_lit if is_left else front_dark, "wood")
                pixels[(px, y0 + dy_shift + 4)] = (wood_hi if is_left else wood_mid, "wood")
                pixels[(px, y0 + dy_shift + 5)] = (front_lit if is_left else front_dark, "wood")
                pixels[(px, y0 + dy_shift + 6)] = (cha[0], "outline")
            else:
                # Back wooden frame rail (fy = 1)
                if dx == 5:
                    back_c = wood_spec
                elif dx <= 12:
                    back_c = wood_hi
                else:
                    back_c = wood_mid
                # Subtle mortise join lines at dx = 6 and dx = 16
                if dx in (6, 16):
                    back_c = wood_low
                pixels[(px, y0 + dy_shift + 1)] = (back_c, "wood")

                # Middle band (fy = 2..4): side wooden stiles (dx=5..6, 16..17) + cane panel (dx=7..15)
                for fy in (2, 3, 4):
                    if dx in (5, 6):
                        c = wood_hi if dx == 5 else wood_mid
                        pixels[(px, y0 + dy_shift + fy)] = (c, "wood")
                    elif dx in (16, 17):
                        c = wood_mid if dx == 16 else wood_low
                        pixels[(px, y0 + dy_shift + fy)] = (c, "wood")
                    else:
                        # Woven tan cane center panel (dx = 7..15, fy = 2..4)
                        checker = (dx + fy) % 2
                        if fy == 2 and dx == 7:
                            cc = cane_shades[0]
                        elif fy == 2 or dx == 7:
                            # Recessed inner frame shadow on cane edge
                            cc = cane_shades[1] if checker == 0 else cane_shades[2]
                        else:
                            cc = cane_shades[4] if checker == 0 else cane_shades[2]
                            if dx >= 13 and checker == 0:
                                cc = cane_shades[3]
                        pixels[(px, y0 + dy_shift + fy)] = (cc, "cane")

                # Front wooden frame rail top plane (fy = 5)
                if dx <= 11:
                    front_top_c = wood_spec if dx in (5, 7, 8) else wood_hi
                elif dx <= 15:
                    front_top_c = wood_mid
                else:
                    front_top_c = wood_low
                if dx in (6, 16):
                    front_top_c = wood_low if dx == 6 else front_lit
                pixels[(px, y0 + dy_shift + 5)] = (front_top_c, "wood")

                # Front wooden frame vertical 3/4 face (fy = 6)
                f_edge = front_lit if dx <= 12 else front_dark
                pixels[(px, y0 + dy_shift + 6)] = (f_edge, "wood")

    return pixels


def composite_seat_with_shadow(img, mat_map, seat_pixels):
    """Cast 1px drop shadow onto already-drawn seats below, then blit seat_pixels."""
    cha = PAL["cha"]
    straw = PAL["straw"]

    seat_coords = set(seat_pixels.keys())
    w, h = img.size
    for (x, y), prev_mat in list(mat_map.items()):
        if (x, y) in seat_coords:
            continue
        if (x, y - 1) in seat_coords or (x - 1, y - 1) in seat_coords:
            if prev_mat == "wood":
                put(img, x, y, cha[1])
            elif prev_mat == "cane":
                put(img, x, y, straw[0])

    for (x, y), (col, mat) in seat_pixels.items():
        if 0 <= x < w and 0 <= y < h:
            put(img, x, y, col)
            mat_map[(x, y)] = mat


def draw_stacked_canoe_seats():
    """Draw 32x16 three removable wooden canoe seats with woven tan cane panels stacked askew."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]

    seat1 = render_single_canoe_seat(x0=1, y0=6, skew_dir=-1, tier=0)
    seat2 = render_single_canoe_seat(x0=8, y0=3, skew_dir=1, tier=1)
    seat3 = render_single_canoe_seat(x0=2, y0=0, skew_dir=0, tier=2)

    # Soft ground contact shadow directly beneath bottom seat (opaque dark ramp shades)
    for (x, y) in seat1.keys():
        if (x, y + 1) not in seat1:
            put(img, x, y + 1, asphalt[0])
            if 5 <= x <= 21 and (x + 1, y + 2) not in seat1:
                put(img, x + 1, y + 2, asphalt[1])

    mat_map = {}
    composite_seat_with_shadow(img, mat_map, seat1)
    composite_seat_with_shadow(img, mat_map, seat2)
    composite_seat_with_shadow(img, mat_map, seat3)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-hound-step-basket", (32, 32), draw_hound_step_basket()),
        ("fa-lodge-stacked-canoe-seats", (32, 16), draw_stacked_canoe_seats()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()