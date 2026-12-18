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


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_folding_screen():
    """fa-court-linen-folding-screen (48x32):
    Three freestanding linen panels zigzag on short walnut feet,
    with a broad pleated fan projecting above the taller central panel.
    """
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    def y_bot_for_x(x):
        if x <= 15:
            return round(23 + 4.0 * (x - 3) / 12.0)
        elif x <= 31:
            return round(27 - 4.0 * (x - 15) / 16.0)
        else:
            return round(23 + 4.0 * (x - 31) / 12.0)

    # 1. Floor contact shadow following the zigzag footprint and walnut feet
    foot_centers = [(4, 23), (16, 27), (31, 23), (43, 27)]
    for x in range(2, 46):
        yb = y_bot_for_x(min(44, max(3, x)))
        put_px(img, x, yb + 2, asphalt[1])
        put_px(img, x, yb + 3, asphalt[0])
    for fx, fyb in foot_centers:
        for dx in range(-3, 4):
            for dy in range(1, 5):
                py = fyb + dy
                if py <= 30:
                    dist = (dx / 3.2) ** 2 + ((dy - 2.6) / 1.8) ** 2
                    if dist <= 0.65:
                        put_px(img, fx + dx, py, asphalt[0])
                    elif dist <= 1.0:
                        if img.getpixel((fx + dx, py))[3] == 0:
                            put_px(img, fx + dx, py, asphalt[1])

    # 2. Broad pleated fan projecting above the taller central panel (x=15..32)
    hx, hy = 23.5, 9.0
    fan_mask = set()
    fan_colors = {}
    for y in range(1, 14):
        for x in range(15, 33):
            dx = x - hx
            y_rail = hy + (x - hx) * (-4.0 / 16.0)
            dy_rel = y - y_rail
            if dy_rel > 0.35:
                continue
            ang = math.atan2(max(0.0, -dy_rel), dx)
            s = (ang / math.pi) * 9.0
            s_clamped = max(0.0, min(8.999, s))
            frac = s_clamped - math.floor(s_clamped)
            # Scalloped/pleated accordion outer rim radius
            ridge = 1.0 - 2.0 * abs(frac - 0.5)
            r_max = 0.90 + 0.11 * ridge
            r = math.hypot(dx / 8.1, dy_rel / 7.7)
            if r <= r_max:
                fan_mask.add((x, y))
                on_top_bevel = r >= r_max - 0.24
                left_lit_zone = ang >= 0.43 * math.pi
                if frac < 0.5:
                    if left_lit_zone:
                        col = cream[6] if on_top_bevel else cream[5]
                    else:
                        col = cream[5] if on_top_bevel else cream[4]
                else:
                    deep_crease = frac > 0.80
                    if left_lit_zone:
                        col = cream[2] if deep_crease else cream[3]
                    else:
                        col = cream[1] if deep_crease else cream[2]
                fan_colors[(x, y)] = col

    for (x, y), col in fan_colors.items():
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in fan_mask:
                y_rail_n = hy + (nx - hx) * (-4.0 / 16.0)
                if ny <= y_rail_n:
                    is_edge = True
                    break
        put_px(img, x, y, cream[0] if is_edge else col)

    # 3. Three zigzagging framed linen panels with 3/4 walnut top ledges
    for x in range(3, 45):
        yb = y_bot_for_x(x)
        in_center = 15 <= x <= 32
        panel_h = 14 if in_center else 11
        yt_front = yb - panel_h

        # 3/4 visible top plane of the walnut frame (3px depth cap: outline + 2px lit top)
        if not in_center or (x in (15, 32)):
            put_px(img, x, yt_front - 3, wood[0])
        else:
            if (x, yt_front - 3) not in fan_mask:
                put_px(img, x, yt_front - 3, wood[0])

        top_c1 = wood[6] if not in_center else wood[5]
        top_c2 = wood[5] if not in_center else wood[4]
        if not in_center or (x, yt_front - 2) not in fan_mask:
            put_px(img, x, yt_front - 2, top_c1)
        put_px(img, x, yt_front - 1, top_c2)

        # Front top walnut rail (2px)
        put_px(img, x, yt_front, wood[3] if not in_center else wood[2])
        put_px(img, x, yt_front + 1, wood[1])

        # Bottom walnut rail (2px + bottom outline)
        put_px(img, x, yb - 1, wood[4] if not in_center else wood[3])
        put_px(img, x, yb, wood[0])

        # Stretched court linen interior for each panel
        linen_top = yt_front + 2
        linen_bot = yb - 2
        if 6 <= x <= 14:
            # Panel 1 (left, angled toward top-left light -> brightest linen)
            for y in range(linen_top, linen_bot + 1):
                if y == linen_top:
                    c = cream[3]
                elif x == 6 or y == linen_top + 1:
                    c = cream[6]
                elif x in (7, 13) or y in (linen_top + 2, linen_bot - 1):
                    c = cream[4] if ((x + y) % 2 == 0) else cream[5]
                else:
                    c = cream[5] if ((x * 3 + y) % 5 != 0) else cream[4]
                put_px(img, x, y, c)
        elif 18 <= x <= 29:
            # Panel 2 (taller center, angled front-right -> rich mid-shaded linen)
            for y in range(linen_top, linen_bot + 1):
                if y == linen_top or x == 29:
                    c = cream[2]
                elif x in (19, 28) or y in (linen_top + 2, linen_bot - 1):
                    c = cream[2] if ((x + y) % 2 == 0) else cream[3]
                else:
                    if x < 24 and y < linen_top + 6:
                        c = cream[4] if ((x + y * 2) % 4 != 0) else cream[3]
                    else:
                        c = cream[3] if ((x * 2 + y) % 5 != 0) else cream[2]
                put_px(img, x, y, c)
        elif 33 <= x <= 41:
            # Panel 3 (right, facing front-left, with cast shadow on left from taller center)
            for y in range(linen_top, linen_bot + 1):
                in_cast_shadow = (x - 33) + (y - linen_top) * 0.6 < 2.6
                if y == linen_top or in_cast_shadow:
                    c = cream[2] if x == 33 else cream[3]
                elif x == 34 and y == linen_top + 1:
                    c = cream[5]
                elif x in (34, 40) or y in (linen_top + 2, linen_bot - 1):
                    c = cream[4] if ((x + y) % 2 == 0) else cream[5]
                else:
                    c = cream[5] if ((x + y * 3) % 4 != 0) else cream[4]
                put_px(img, x, y, c)

    # 4. Vertical walnut stiles & hinge posts
    post_specs = [
        # (x_cols, top_offset_is_center, shades)
        ((3, 4, 5), False, (wood[0], wood[5], wood[2])),
        ((15, 16, 17), True, (wood[2], wood[0], wood[4])),
        ((30, 31, 32), True, (wood[3], wood[0], wood[5])),
        ((42, 43, 44), False, (wood[4], wood[2], wood[0])),
    ]
    for cols, is_hinge, shades in post_specs:
        for idx, px in enumerate(cols):
            yb = y_bot_for_x(px)
            # At hinge posts, span up to the taller central panel top
            yt = yb - (14 if is_hinge else 11)
            put_px(img, px, yt - 3, wood[0])
            if px in (3, 44):
                for y in range(yt - 3, yb + 1):
                    put_px(img, px, y, wood[0])
            else:
                put_px(img, px, yt - 2, wood[6] if shades[idx] != wood[0] else wood[1])
                put_px(img, px, yt - 1, wood[5] if shades[idx] != wood[0] else wood[0])
                for y in range(yt, yb):
                    put_px(img, px, y, shades[idx])
                put_px(img, px, yb, wood[0])

    # Brass court hinge clasps at both interior folds
    for hx_hinge in (16, 31):
        yb = y_bot_for_x(hx_hinge)
        for hy_off in (yb - 10, yb - 3):
            put_px(img, hx_hinge - 1, hy_off, yellow[4])
            put_px(img, hx_hinge, hy_off, yellow[2])
            put_px(img, hx_hinge + 1, hy_off, yellow[5])

    # Carved walnut & brass fan mounting boss straddling central top plane
    put_px(img, 22, 9, wood[0])
    put_px(img, 23, 8, wood[0])
    put_px(img, 24, 8, wood[0])
    put_px(img, 25, 8, wood[0])
    put_px(img, 23, 9, yellow[5])
    put_px(img, 24, 9, yellow[3])
    put_px(img, 22, 10, wood[4])
    put_px(img, 23, 10, wood[5])
    put_px(img, 24, 10, wood[3])
    put_px(img, 25, 9, wood[2])

    # 5. Four short 3D walnut T-skid feet beneath the posts
    foot_posts = [3, 15, 30, 42]
    for fp in foot_posts:
        yb = y_bot_for_x(fp + 1)
        x0 = max(2, fp)
        # 4px wide T-foot skid projecting forward with lit 3/4 top plane
        for dx in range(4):
            px = x0 + dx
            if dx in (0, 3):
                put_px(img, px, yb + 1, wood[0])
                put_px(img, px, yb + 2, wood[0])
                put_px(img, px, yb + 3, wood[0])
            else:
                put_px(img, px, yb + 1, wood[6] if dx == 1 else wood[5])
                put_px(img, px, yb + 2, wood[3] if dx == 1 else wood[1])
                put_px(img, px, yb + 3, wood[0])

    return img


def draw_music_scroll_bench():
    """fa-court-music-scroll-bench (48x32):
    A backless blue velvet bench has three open round cubbies beneath the seat,
    each showing the cream spiral end of a rolled score.
    """
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    blue = PAL["blue"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow beneath bench and feet
    for x in range(2, 46):
        put_px(img, x, 29, asphalt[1])
        if 4 <= x <= 43:
            put_px(img, x, 30, asphalt[0] if (5 <= x <= 42) else asphalt[1])
    for x in range(5, 43):
        put_px(img, x, 28, asphalt[0])

    # 2. Wooden bench body (x=3..44, y=14..26) and four short legs (y=27..29)
    for y in range(14, 27):
        for x in range(3, 45):
            if x in (3, 44) or y == 26:
                c = wood[0]
            elif y == 14:
                # Cast shadow directly beneath overhanging blue velvet cushion
                c = wood[1] if x < 36 else wood[0]
            elif x in (4, 5):
                c = wood[5] if x == 4 else wood[4]
            elif x in (42, 43):
                c = wood[2] if x == 42 else wood[1]
            elif y == 25:
                c = wood[4] if x < 28 else wood[3]
            else:
                # Dividers & frame face
                if x < 18:
                    c = wood[4]
                elif x < 32:
                    c = wood[3]
                else:
                    c = wood[2]
            put_px(img, x, y, c)

    # Arched lower apron cutouts & short sturdy legs
    leg_spans = [(3, 7), (16, 18), (29, 31), (40, 44)]
    for lx0, lx1 in leg_spans:
        for y in range(26, 30):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y == 29:
                    c = wood[0]
                elif x == lx0 + 1:
                    c = wood[4] if lx0 < 30 else wood[3]
                else:
                    c = wood[2] if lx0 < 30 else wood[1]
                put_px(img, x, y, c)
        # Small gilded brass foot ferrule trim on outer feet
        if lx0 in (3, 40):
            put_px(img, lx0 + 1, 28, yellow[4])
            put_px(img, lx0 + 2, 28, yellow[3])
            if lx1 - lx0 >= 4:
                put_px(img, lx0 + 3, 28, yellow[2])

    # 3. Three open 10x10 round cubbies (x0 in [6, 19, 32], y0 = 15)
    # 8x8 continuous spiral mask: 'S' = spiral dark crease, 'P' = parchment layer
    base_spiral = [
        "..PPPP..",
        ".PSSSSP.",
        "PSPPPPSP",
        "PSPSPPSS",
        "PSPSSSPP",
        "PSPPPPPS",
        ".PSSSSS.",
        "..PPPP..",
    ]
    # Exact verified 1.75-turn continuous spiral without touching loops
    base_spiral = [
        "..PPPP..",
        ".PSSSSP.",
        "PSPPPPSP",
        "PSPSPPSP",
        "PSPSSSPP",
        "PSPPPPPS",
        ".PSSSSS.",
        "..PPPP..",
    ]

    def rotate_grid_90(grid):
        return ["".join(grid[7 - r][c] for r in range(8)) for c in range(8)]

    spiral_0 = base_spiral
    spiral_90 = rotate_grid_90(spiral_0)
    spiral_180 = rotate_grid_90(spiral_90)
    cubby_spirals = [(6, spiral_0), (19, spiral_90), (32, spiral_180)]

    for x0, sp_grid in cubby_spirals:
        y0 = 15
        # Carve 10x10 round cubby opening with 3D shadowed top/left bore & lit bottom/right lip
        for v in range(10):
            for u in range(10):
                dist = math.hypot(u - 4.5, v - 4.5)
                px, py = x0 + u, y0 + v
                if dist <= 4.15:
                    # Deep hollow cubby interior cavity
                    put_px(img, px, py, darkwood[0] if (u + v < 8) else wood[0])
                elif dist <= 5.05:
                    # Circular wooden bore bezel
                    if u + v < 8:
                        put_px(img, px, py, wood[0])
                    elif u + v < 10:
                        put_px(img, px, py, wood[2])
                    else:
                        put_px(img, px, py, wood[5] if u < 7 else wood[4])

        # Receding top barrel of the cylindrical rolled score inside the cubby (v=1)
        for u in range(3, 7):
            put_px(img, x0 + u, y0 + 1, cream[3] if u < 5 else cream[2])

        # 8x8 cream spiral end of the rolled music score resting at u=1..8, v=2..9
        for r in range(8):
            for c in range(8):
                cell = sp_grid[r][c]
                if cell == ".":
                    continue
                px, py = x0 + 1 + c, y0 + 2 + r
                if cell == "S":
                    # Dark spiral gap between coiled score sheets
                    is_core = 2 <= r <= 5 and 2 <= c <= 5
                    col = cream[0] if (is_core or (r + c < 6)) else cream[1]
                else:
                    # Cream parchment sheet shaded from top-left to bottom-right
                    diag = r + c
                    if diag <= 4:
                        col = cream[6]
                    elif diag <= 7:
                        col = cream[5]
                    elif diag <= 10:
                        col = cream[4]
                    else:
                        col = cream[3]
                put_px(img, px, py, col)

    # 4. Backless plush blue velvet seat in 3/4 top-down view (x=2..45, y=2..13)
    # Top plane: y=2..10 (9px tall), Front bolster face: y=11..13 (3px tall)
    tuft_xs = (11, 23, 36)
    for y in range(2, 14):
        if y == 2:
            x_min, x_max = 4, 43
        elif y in (3, 13):
            x_min, x_max = 3, 44
        else:
            x_min, x_max = 2, 45

        for x in range(x_min, x_max + 1):
            is_outline = (
                y == 2
                or y == 13
                or x == x_min
                or x == x_max
                or (y == 3 and x in (3, 44))
            )
            if is_outline:
                put_px(img, x, y, blue[0])
                continue

            if y <= 9:
                # 3/4 top plane of blue velvet seat with top-left velvet luster
                if y == 3 or x == 3:
                    col = blue[5] if x < 26 else blue[4]
                else:
                    bias = (x - 3) / 40.0 + (y - 3) * 0.04
                    if bias < 0.30:
                        col = blue[4]
                    elif bias < 0.72:
                        col = blue[3]
                    else:
                        col = blue[2]
                    # Subtle brushed velvet nap shimmer
                    if (x + y * 2) % 7 == 0 and bias < 0.55:
                        col = blue[5] if bias < 0.22 else blue[4]
                put_px(img, x, y, col)
            elif y == 10:
                # Plush front bolster roll highlight separating top plane from front face
                if x < 18:
                    col = blue[5] if (x not in tuft_xs) else blue[3]
                elif x < 34:
                    col = blue[4] if (x not in tuft_xs) else blue[2]
                else:
                    col = blue[3] if (x not in tuft_xs) else blue[2]
                put_px(img, x, y, col)
            elif y == 11:
                # Vertical front face upper row
                if x < 16:
                    col = blue[3] if ((x - 11) % 6 != 0) else blue[2]
                elif x < 34:
                    col = blue[2]
                else:
                    col = blue[1]
                put_px(img, x, y, col)
            elif y == 12:
                # Vertical front face lower shaded under-roll
                col = blue[2] if x < 10 else blue[1]
                put_px(img, x, y, col)

    # Diamond-tufted velvet buttons & radiate pillow folds on the seat top plane
    for tx in tuft_xs:
        ty = 6
        put_px(img, tx, ty, blue[1])
        put_px(img, tx - 1, ty - 1, blue[2])
        put_px(img, tx + 1, ty - 1, blue[2])
        put_px(img, tx - 1, ty + 1, blue[2])
        put_px(img, tx + 1, ty + 1, blue[5] if tx < 30 else blue[4])
        put_px(img, tx, ty + 1, blue[5] if tx < 25 else blue[4])
        put_px(img, tx - 2, ty, blue[4] if tx < 30 else blue[3])

    return img


def draw_royal_melon_dish_cover():
    """fa-royal-melon-dish-cover (32x32):
    A broad silver banquet dome sits on a low oval platter stand,
    with deep melon ribs running from a pear-shaped knob to its scalloped front rim.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]

    silver_ramp = [
        steel[1],      # 0: deep crease / core shadow
        steel[2],      # 1: dark silver shadow
        steel[3],      # 2: shaded silver
        steel[4],      # 3: mid silver
        coolwhite[2],  # 4: lit cool silver
        coolwhite[4],  # 5: bright polished silver
        coolwhite[5],  # 6: high sheen silver
        white[6],      # 7: pure specular highlight
    ]

    # 1. Soft opaque oval contact shadow under the platter stand
    for y in range(22, 31):
        for x in range(1, 31):
            d = ((x - 15.4) / 14.0) ** 2 + ((y - 26.2) / 4.3) ** 2
            if d <= 0.68:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[1])

    # 2. Low oval platter stand (pedestal foot ring + oval platter lip & molded top rim)
    foot_mask = set()
    for y in range(23, 30):
        for x in range(5, 26):
            if ((x - 15.0) / 9.6) ** 2 + ((y - 25.2) / 3.9) ** 2 <= 1.0:
                foot_mask.add((x, y))

    for x, y in foot_mask:
        is_edge = any(
            (nx, ny) not in foot_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, steel[0])
        else:
            tx = (x - 6.0) / 18.0
            if tx < 0.25:
                c = coolwhite[2]
            elif tx < 0.50:
                c = steel[4]
            elif tx < 0.78:
                c = steel[3]
            else:
                c = steel[2]
            put_px(img, x, y, c)

    top_platter = set()
    lip_platter = set()
    for y in range(15, 29):
        for x in range(1, 30):
            if ((x - 15.0) / 13.8) ** 2 + ((y - 21.8) / 5.5) ** 2 <= 1.0:
                top_platter.add((x, y))
            if ((x - 15.0) / 13.8) ** 2 + ((y - 22.8) / 5.5) ** 2 <= 1.0:
                lip_platter.add((x, y))

    full_platter = top_platter | lip_platter
    for x, y in full_platter:
        is_edge = any(
            (nx, ny) not in full_platter
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put_px(img, x, y, steel[0])
        elif (x, y) not in top_platter:
            # Front lower bevel thickness of the oval platter
            tx = (x - 2.0) / 26.0
            if tx < 0.30:
                c = coolwhite[3]
            elif tx < 0.62:
                c = steel[4]
            else:
                c = steel[2]
            put_px(img, x, y, c)
        else:
            rn = math.hypot((x - 15.0) / 13.8, (y - 21.8) / 5.5)
            tx = (x - 2.0) / 26.0
            if rn >= 0.77:
                # Broad molded silver platter rim
                if tx < 0.24:
                    c = white[6] if (y >= 21 and rn < 0.92) else coolwhite[5]
                elif tx < 0.48:
                    c = coolwhite[4] if y >= 24 else coolwhite[3]
                elif tx < 0.72:
                    c = coolwhite[2]
                else:
                    c = steel[4] if rn < 0.90 else steel[3]
            elif rn >= 0.68:
                # Recessed inner platter step groove
                c = steel[3] if tx < 0.45 else steel[2]
            else:
                # Polished platter inner well
                if tx < 0.35:
                    c = coolwhite[3]
                elif tx < 0.68:
                    c = coolwhite[2]
                else:
                    c = steel[4]
            put_px(img, x, y, c)

    # 3. 3D broad silver banquet melon dome (12 deep melon ribs + scalloped front rim)
    cx, cy_base = 15.0, 19.6
    r_base, h_dome = 10.3, 13.0
    sin_a, cos_a = 0.44, 0.90

    def melon_lobe(phi):
        return abs(math.cos(6.0 * (phi - math.pi / 2.0))) ** 0.75

    def dome_pos(theta, phi):
        g = melon_lobe(phi)
        st = math.sin(theta)
        ct = max(0.0, math.cos(theta))
        rad = r_base * st * (1.0 + 0.125 * (st ** 0.7) * g)
        x3 = rad * math.cos(phi)
        y3 = rad * math.sin(phi)
        # Lobe crests extend slightly lower at theta -> pi/2 to form scalloped front rim
        z3 = h_dome * (ct ** 0.80) - 0.95 * (st ** 4) * g
        return x3, y3, z3

    lx, ly, lz = -0.58, 0.26, 0.77
    l_norm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / l_norm, ly / l_norm, lz / l_norm

    zbuf = {}
    dome_shade = {}
    n_theta, n_phi = 150, 520
    eps = 0.012

    for it in range(1, n_theta + 1):
        theta = (it / n_theta) * (math.pi / 2.0)
        for ip in range(n_phi):
            phi = -math.pi + (ip / n_phi) * (2.0 * math.pi)
            x3, y3, z3 = dome_pos(theta, phi)
            sx = round(cx + x3)
            sy = round(cy_base + y3 * sin_a - z3 * cos_a)
            depth = y3 * cos_a + z3 * sin_a

            if (sx, sy) not in zbuf or depth > zbuf[(sx, sy)]:
                zbuf[(sx, sy)] = depth

                # Finite-difference 3D surface normal capturing both dome & melon ribs
                t_m = max(0.002, theta - eps)
                t_p = min(math.pi / 2.0, theta + eps)
                xa, ya, za = dome_pos(t_p, phi)
                xb, yb_p, zb = dome_pos(t_m, phi)
                ut = (xa - xb, ya - yb_p, za - zb)

                xc, yc, zc = dome_pos(theta, phi + eps)
                xd, yd, zd = dome_pos(theta, phi - eps)
                up = (xc - xd, yc - yd, zc - zd)

                nx = ut[1] * up[2] - ut[2] * up[1]
                ny = ut[2] * up[0] - ut[0] * up[2]
                nz = ut[0] * up[1] - ut[1] * up[0]
                nn = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
                nx, ny, nz = nx / nn, ny / nn, nz / nn
                if nx * x3 + ny * y3 + nz * max(0.2, z3) < 0:
                    nx, ny, nz = -nx, -ny, -nz

                ndotl = nx * lx + ny * ly + nz * lz
                g = melon_lobe(phi)

                # Metallic silver reflectance + platter horizon bounce light
                if ndotl >= 0.88:
                    idx = 7 if (g > 0.55 and theta < 1.05) else 6
                elif ndotl >= 0.72:
                    idx = 6
                elif ndotl >= 0.52:
                    idx = 5
                elif ndotl >= 0.30:
                    idx = 4
                elif ndotl >= 0.10:
                    idx = 3
                elif ndotl >= -0.14:
                    idx = 2
                else:
                    # Subtle silver bounce reflection near lower-right rim
                    idx = 3 if (theta > 1.22 and ndotl < -0.28) else 1

                # Deepen rib furrow ambient occlusion
                if theta > 0.16 and g < 0.24:
                    idx = max(0, idx - 2)
                dome_shade[(sx, sy)] = silver_ramp[idx]

    dome_mask = set(dome_shade.keys())

    # Scalloped contact shadow cast by the dome onto the platter well
    for x, y in dome_mask:
        for sx, sy in ((x, y + 1), (x + 1, y + 1)):
            if (sx, sy) not in dome_mask and (sx, sy) in top_platter:
                put_px(img, sx, sy, steel[1] if sx == x else steel[2])

    # Identify outer boundary pixels of the dome (including scalloped front rim)
    dome_outline = set()
    for x, y in dome_mask:
        if any(
            (nx, ny) not in dome_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        ):
            dome_outline.add((x, y))

    for (x, y), col in dome_shade.items():
        put_px(img, x, y, steel[0] if (x, y) in dome_outline else col)

    # Trace crisp continuous 1px meridian rib furrows from knob collar to scallop notches
    for k in range(12):
        phi_v = math.pi / 2.0 + (2 * k + 1) * (math.pi / 12.0)
        for it in range(18, 125):
            theta = (it / 125.0) * (math.pi / 2.0)
            x3, y3, z3 = dome_pos(theta, phi_v)
            sx = round(cx + x3)
            sy = round(cy_base + y3 * sin_a - z3 * cos_a)
            depth = y3 * cos_a + z3 * sin_a
            if (sx, sy) in dome_mask and (sx, sy) not in dome_outline:
                if depth >= zbuf[(sx, sy)] - 0.85:
                    lit_half = (sx < 15) or (sy < 13 and sx <= 18)
                    put_px(img, sx, sy, steel[2] if lit_half else steel[1])

    # 4. Pear-shaped silver knob & finial collar at the dome apex (x=12..18, y=1..8)
    s0, s1, s2, s3, s4 = steel[0], steel[1], steel[2], steel[3], steel[4]
    c3, c5, w6 = coolwhite[3], coolwhite[5], white[6]
    knob_rows = {
        1: [(15, s0)],
        2: [(14, s0), (15, c5), (16, s0)],
        3: [(13, s0), (14, c5), (15, c3), (16, s2), (17, s0)],
        4: [(12, s0), (13, c5), (14, w6), (15, c3), (16, s3), (17, s1), (18, s0)],
        5: [(12, s0), (13, c3), (14, c5), (15, s4), (16, s2), (17, s1), (18, s0)],
        6: [(13, s0), (14, s3), (15, s4), (16, s1), (17, s0)],
        7: [(13, s0), (14, c5), (15, c3), (16, s2), (17, s0)],
        8: [(14, s0), (15, s0), (16, s0)],
    }
    for py, entries in knob_rows.items():
        for px, col in entries:
            put_px(img, px, py, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-linen-folding-screen", (48, 32), draw_folding_screen()),
        ("fa-court-music-scroll-bench", (48, 32), draw_music_scroll_bench()),
        ("fa-royal-melon-dish-cover", (32, 32), draw_royal_melon_dish_cover()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()