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


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


VALID_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def bresenham(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# SPRITE 1: fa-walnut-cobblers-chair (32x32)
# ---------------------------------------------------------------------------
def draw_walnut_cobblers_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under the three feet and front rail/slipper
    fill_ellipse(img, 5.0, 21.0, 3.0, 1.4, C("pavement", 0))
    fill_ellipse(img, 26.2, 20.2, 3.0, 1.4, C("pavement", 0))
    fill_ellipse(img, 13.5, 23.0, 9.0, 2.6, C("pavement", 0))
    fill_ellipse(img, 9.8, 25.0, 3.6, 1.6, C("pavement", 0))
    fill_ellipse(img, 19.5, 28.5, 6.2, 1.9, C("pavement", 0))

    fill_ellipse(img, 4.8, 21.0, 1.8, 0.9, C("ink", 0))
    fill_ellipse(img, 26.2, 20.2, 1.8, 0.9, C("ink", 0))
    fill_ellipse(img, 9.8, 25.0, 2.2, 1.0, C("ink", 0))
    fill_ellipse(img, 19.8, 28.6, 4.2, 1.1, C("ink", 0))

    # Helper to draw a short turned wooden foot
    def draw_short_foot(x_left, y_top, w, h, right_shaded=False):
        for dy in range(h):
            y = y_top + dy
            is_bottom = dy == h - 1
            for dx in range(w):
                x = x_left + dx
                if is_bottom and (dx == 0 or dx == w - 1):
                    continue
                if is_bottom or dx == 0 or dx == w - 1 or dy == 0:
                    put(img, x, y, C("wood", 0))
                else:
                    if dy == 1:
                        put(img, x, y, C("wood", 2))
                    elif dy == 3:
                        # Subtle lathe groove
                        put(img, x, y, C("wood", 3 if dx == 1 and not right_shaded else 2))
                    else:
                        if right_shaded:
                            shades = [4, 3, 1]
                        else:
                            shades = [6 if dy == 2 else 5, 4, 2]
                        idx = min(dx - 1, len(shades) - 1)
                        put(img, x, y, C("wood", shades[idx]))

    # 2. Three short wooden feet (all three unobstructed in 3/4 view)
    draw_short_foot(3, 15, 4, 7, right_shaded=False)   # Back-left foot (x=3..6, y=15..21)
    draw_short_foot(25, 14, 4, 7, right_shaded=True)   # Right foot (x=25..28, y=14..20)
    draw_short_foot(8, 19, 5, 7, right_shaded=False)   # Front-left foot (x=8..12, y=19..25)

    # 3. Walnut half seat: pointed left apex (x=2), broad rounded right base (x=28)
    top_y0 = {}
    top_y1 = {}
    bot_y1 = {}
    for x in range(2, 29):
        u = (x - 2) / 26.0
        if u <= 0.0:
            f = 0.0
        elif u >= 1.0:
            f = 0.22
        else:
            f = min(1.0, ((u ** 0.85) * ((1.0 - u) ** 0.42)) / 0.448)

        half_top = 0.4 + 4.8 * f
        cy_top = 6.4
        # Slight rear backrest rise on the walnut shell rim
        y0 = int(round(cy_top - half_top - (0.5 if 11 <= x <= 24 else 0.0)))
        y1 = int(round(cy_top + half_top * 0.95))
        if x == 2:
            y0, y1 = 6, 7
        elif x == 28:
            y0, y1 = 5, 8
        belly = int(round(7.6 * (f ** 0.85)))
        yb = max(y1 + 1, y1 + belly)
        if x == 2:
            yb = 8
        elif x == 28:
            yb = 10
        top_y0[x] = y0
        top_y1[x] = y1
        bot_y1[x] = yb

    # 3a. Outer wrinkled walnut shell belly (front face)
    for x in range(2, 29):
        y_start = top_y1[x]
        y_end = bot_y1[x]
        u = (x - 2) / 26.0
        for y in range(y_start, y_end + 1):
            is_edge = (
                x == 2
                or x == 28
                or y == y_end
                or y > bot_y1.get(x - 1, -1)
                or y > bot_y1.get(x + 1, -1)
            )
            if is_edge:
                put(img, x, y, C("wood", 0))
            else:
                v = (y - y_start) / max(1.0, float(y_end - y_start))
                light = (1.0 - u) * 0.65 + (1.0 - v) * 0.45
                if light > 0.80:
                    col = C("cha", 6)
                elif light > 0.64:
                    col = C("cha", 5)
                elif light > 0.48:
                    col = C("cha", 4)
                elif light > 0.34:
                    col = C("cha", 3)
                elif light > 0.20:
                    col = C("wood", 2)
                else:
                    col = C("wood", 1)
                put(img, x, y, col)

    # Walnut shell brain-like ridges & dimple pits on front face
    walnut_pits = [
        (6, 11), (7, 12), (9, 13), (10, 15), (11, 13), (13, 15),
        (14, 17), (16, 14), (18, 15), (20, 14), (22, 14), (24, 13), (25, 11),
    ]
    for px_x, px_y in walnut_pits:
        if top_y1.get(px_x, 99) < px_y < bot_y1.get(px_x, -1):
            is_lit = px_x < 17
            put(img, px_x, px_y, C("wood", 2 if is_lit else 1))
            if top_y1.get(px_x, 99) < px_y - 1:
                put(img, px_x, px_y - 1, C("cha", 6 if px_x < 13 else 5 if is_lit else 3))

    # 3b. Open upward walnut top plane (35-40% height, pale cut shell rim + septum + hollows)
    for x in range(2, 29):
        y0 = top_y0[x]
        y1 = top_y1[x]
        for y in range(y0, y1 + 1):
            on_outer = (
                x == 2
                or x == 28
                or y == y0
                or y == y1
                or y < top_y0.get(x - 1, 99)
                or y < top_y0.get(x + 1, 99)
                or y > top_y1.get(x - 1, -1)
                or y > top_y1.get(x + 1, -1)
            )
            if on_outer:
                # Dark outline on outer top/sides, deep wood border along front rim crest
                if y == y1 and 4 <= x <= 26:
                    put(img, x, y, C("wood", 2 if x < 19 else 1))
                else:
                    put(img, x, y, C("wood", 0))
            else:
                dist_top = y - y0
                dist_bot = y1 - y
                is_rim = (
                    dist_top == 1
                    or dist_bot == 1
                    or x <= 4
                    or x >= 26
                    or (dist_bot == 2 and 9 <= x <= 22)
                )
                if is_rim:
                    if dist_bot <= 2 and x < 20:
                        put(img, x, y, C("cream", 5 if dist_bot == 1 else 4))
                    elif x < 16:
                        put(img, x, y, C("cedar", 6))
                    elif x < 23:
                        put(img, x, y, C("cedar", 5))
                    else:
                        put(img, x, y, C("cedar", 4))
                else:
                    # Concave cobbler's seat chambers inside the walnut shell
                    chamber_cy = 4.3 if y < 6 else 8.3
                    if y < 6:
                        # Upper scooped chamber (top-left inner wall shaded, lower-right lit)
                        shade = 1 if (y <= y0 + 2 and x < 18) else (2 if x < 14 else 3)
                        put(img, x, y, C("wood", shade))
                    else:
                        # Lower scooped chamber
                        shade = 2 if (y == 7 and x < 17) else (4 if x > 15 and y >= 8 else 3)
                        put(img, x, y, C("wood", shade))

    # Central longitudinal walnut septum & heart-pith saddle divider on the seat plane
    hline(img, 5, 25, 6, C("cedar", 4))
    hline(img, 7, 19, 6, C("cedar", 5))
    # Central woody heart pith (x=14..18, y=5..8)
    for dx in range(-2, 3):
        for dy in range(-1, 2):
            hx, hy = 16 + dx, 6 + dy
            if abs(dx) + abs(dy) <= 2:
                put(img, hx, hy, C("cream", 4 if dy <= 0 and dx <= 0 else 3))
    put(img, 16, 6, C("wood", 2))
    put(img, 27, 6, C("wood", 1))  # Basal stem scar notch on right end

    # 4. Projecting wooden front rail jutting forward-right from front apron
    for s in range(6):
        rx = 12 + s
        ry = 17 + s
        # Dark outline around beam
        put(img, rx - 1, ry, C("wood", 0))
        put(img, rx - 1, ry + 1, C("wood", 0))
        put(img, rx, ry + 2, C("wood", 0))
        put(img, rx + 3, ry, C("wood", 0))
        # Top lit face of projecting rail
        put(img, rx, ry, C("cedar", 6))
        put(img, rx + 1, ry, C("cedar", 5))
        put(img, rx + 2, ry, C("cedar", 4))
        # Left vertical side face of rail
        put(img, rx, ry + 1, C("cedar", 3))
        put(img, rx + 1, ry + 1, C("cedar", 2))

    # 5. Wide pink slipper clamped toe-up at the end of the projecting front rail
    # Slipper spans x=15..24 (10px wide), y=15..28 (14px tall), toe pointing straight UP
    slipper_rows = {
        15: [(17, 22, ("pink", 0))],
        16: [
            (16, 16, ("pink", 0)),
            (17, 19, ("pink", 4)),
            (20, 21, ("pink", 3)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 0)),
        ],
        17: [
            (15, 15, ("pink", 0)),
            (16, 16, ("pink", 4)),
            (17, 18, ("pink", 5)),
            (19, 20, ("pink", 4)),
            (21, 22, ("pink", 3)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        18: [
            (15, 15, ("pink", 0)),
            (16, 17, ("pink", 4)),
            (18, 18, ("pink", 5)),
            (19, 21, ("pink", 3)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        19: [
            (15, 15, ("pink", 0)),
            (16, 17, ("pink", 4)),
            (18, 21, ("pink", 3)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        # Plush vamp collar arch above the foot opening
        20: [
            (15, 15, ("pink", 0)),
            (16, 16, ("pink", 3)),
            (17, 21, ("pink", 4)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        # Slipper foot opening (dark inner shadow + warm cushioned insole)
        21: [
            (15, 15, ("cedar", 3)),
            (16, 16, ("pink", 0)),
            (17, 17, ("pink", 4)),
            (18, 20, ("pink", 0)),
            (21, 21, ("pink", 1)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        22: [
            (15, 15, ("cedar", 4)),
            (16, 16, ("pink", 0)),
            (17, 17, ("pink", 3)),
            (18, 18, ("pink", 1)),
            (19, 20, ("cream", 4)),
            (21, 21, ("cream", 3)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        23: [
            (15, 15, ("cedar", 3)),
            (16, 16, ("pink", 0)),
            (17, 17, ("pink", 3)),
            (18, 18, ("pink", 1)),
            (19, 20, ("cream", 4)),
            (21, 21, ("cream", 2)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        24: [
            (15, 15, ("cedar", 2)),
            (16, 16, ("pink", 0)),
            (17, 17, ("pink", 2)),
            (18, 21, ("pink", 1)),
            (22, 22, ("pink", 2)),
            (23, 23, ("pink", 1)),
            (24, 24, ("pink", 0)),
        ],
        # Cobbler's steel clamp gripping the lower slipper onto the front rail tip
        25: [
            (13, 13, ("steel", 6)),
            (14, 14, ("steel", 4)),
            (15, 15, ("steel", 0)),
            (16, 17, ("steel", 5)),
            (18, 18, ("steel", 6)),
            (19, 21, ("steel", 4)),
            (22, 23, ("steel", 2)),
            (24, 24, ("steel", 0)),
        ],
        26: [
            (13, 13, ("steel", 3)),
            (14, 14, ("steel", 0)),
            (15, 15, ("steel", 0)),
            (16, 19, ("steel", 2)),
            (20, 23, ("steel", 1)),
            (24, 24, ("steel", 0)),
        ],
        # Slipper heel & leather sole rim below the clamp
        27: [
            (16, 16, ("cedar", 3)),
            (17, 18, ("pink", 3)),
            (19, 21, ("pink", 2)),
            (22, 22, ("pink", 1)),
            (23, 23, ("pink", 0)),
        ],
        28: [
            (17, 17, ("cedar", 2)),
            (18, 22, ("pink", 0)),
        ],
    }
    for y, spans in slipper_rows.items():
        for x1, x2, (ramp, idx) in spans:
            hline(img, x1, x2, y, C(ramp, idx))

    # Cute tiny stitched bow accent on the wide pink slipper vamp
    put(img, 19, 18, C("pink", 5))
    put(img, 20, 19, C("pink", 2))
    put(img, 21, 18, C("pink", 5))

    return img


# ---------------------------------------------------------------------------
# SPRITE 2: fa-leaf-cradle-balance (48x32)
# ---------------------------------------------------------------------------
def draw_leaf_cradle_balance():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under the split chestnut base and low floating pans
    fill_ellipse(img, 8.8, 27.3, 6.2, 1.6, C("pavement", 0))
    fill_ellipse(img, 8.8, 27.3, 3.2, 0.8, C("ink", 0))

    fill_ellipse(img, 23.5, 27.2, 6.8, 2.2, C("pavement", 0))
    fill_ellipse(img, 23.5, 27.2, 4.8, 1.3, C("ink", 0))

    fill_ellipse(img, 38.2, 28.0, 6.2, 1.6, C("pavement", 0))
    fill_ellipse(img, 38.2, 28.0, 3.2, 0.8, C("ink", 0))

    # 2. Split chestnut base (x=17..30, y=11..27)
    # Plump glossy chestnut split vertically at the top into a splayed V-saddle
    chestnut_spans = {
        11: [(19, 21), (26, 28)],
        12: [(18, 22), (25, 29)],
        13: [(18, 22), (25, 29)],
        14: [(17, 30)],
        15: [(17, 30)],
        16: [(17, 30)],
        17: [(17, 30)],
        18: [(17, 30)],
        19: [(17, 30)],
        20: [(17, 30)],
        21: [(17, 30)],
        22: [(17, 30)],
        23: [(17, 30)],
        24: [(18, 29)],
        25: [(18, 29)],
        26: [(19, 28)],
        27: [(21, 26)],
    }

    active = set()
    for y, spans in chestnut_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                active.add((x, y))

    for x, y in sorted(active):
        is_outline = (
            (x - 1, y) not in active
            or (x + 1, y) not in active
            or (x, y - 1) not in active
            or (x, y + 1) not in active
        )
        # Inner V-cleft top plane exposes creamy chestnut flesh (y=11..16)
        in_left_flesh = 19 <= x <= 22 and 12 <= y <= 16
        in_right_flesh = 25 <= x <= 28 and 12 <= y <= 16

        if is_outline:
            if (x in (22, 25)) and 12 <= y <= 13:
                put(img, x, y, C("cedar", 2))
            else:
                put(img, x, y, C("darkwood", 0))
        elif y <= 16 and x in (23, 24):
            # Central vertical split crack seam
            put(img, x, y, C("darkwood", 1 if y >= 15 else 0))
        elif in_left_flesh:
            put(img, x, y, C("cream", 4 if x <= 20 else 3))
        elif in_right_flesh:
            # Right inner cleft faces top-left light directly
            put(img, x, y, C("cream", 6 if y <= 14 else 5))
        elif y >= 24 and 19 <= x <= 28:
            # Pale rough chestnut basal hilum scar at bottom front
            speck = (x + y) % 3
            if x < 24:
                put(img, x, y, C("cedar", 4 if speck != 0 else 3))
            else:
                put(img, x, y, C("cedar", 2 if speck == 0 else 3))
        else:
            # Glossy mahogany-brown chestnut shell with subtle meridian ribs
            nx = (x - 23.5) / 6.5
            ny = (y - 19.5) / 7.5
            rib = 0.07 if (x % 2 == 0) else -0.04
            light = -0.62 * nx - 0.35 * ny + rib
            if light > 0.42:
                col = C("cha", 6)
            elif light > 0.22:
                col = C("cha", 5)
            elif light > 0.04:
                col = C("cha", 4)
            elif light > -0.16:
                col = C("cha", 3)
            elif light > -0.34:
                col = C("cha", 2)
            else:
                col = C("darkwood", 1)
            put(img, x, y, col)

    # Chestnut split crack continuation & bright specular highlight on left dome
    vline(img, 23, 16, 19, C("darkwood", 1))
    put(img, 24, 17, C("cha", 2))
    put(img, 19, 17, C("cha", 7))
    put(img, 19, 18, C("cha", 7))
    put(img, 20, 17, C("cha", 6))

    # 3. Helper to draw a cupped magnolia leaf pan (concave green inside, bronze-green outside)
    def draw_cupped_magnolia_leaf(x_start, x_end, y_base, outer_on_left=True):
        w = x_end - x_start
        leaf_top = {}
        leaf_lip = {}
        leaf_bot = {}

        for x in range(x_start, x_end + 1):
            # u=0 at pointed outer leaf apex, u=1 at inner petiole end
            u = (x - x_start) / float(w) if outer_on_left else (x_end - x) / float(w)
            s = math.sin(math.pi * (u ** 0.78))
            prow_lift = (1.0 - u) * 1.4  # Upturned leaf prow at outer tip

            yc_rim = y_base - prow_lift
            half_open = 2.6 * s
            belly_h = 4.6 * (s ** 0.85)

            yt = int(round(yc_rim - half_open))
            yl = int(round(yc_rim + half_open * 0.72))
            yb = int(round(yl + belly_h))
            if s < 0.12:
                yt = int(round(yc_rim))
                yl = yt
                yb = yt + 1

            leaf_top[x] = yt
            leaf_lip[x] = max(yt, yl)
            leaf_bot[x] = max(leaf_lip[x] + 1, yb)

        # Fill pixel regions of the cupped leaf
        for x in range(x_start, x_end + 1):
            yt = leaf_top[x]
            yl = leaf_lip[x]
            yb = leaf_bot[x]
            nx = (x - (x_start + x_end) * 0.5) / (w * 0.5)  # -1 left, +1 right

            for y in range(yt, yb + 1):
                on_border = (
                    x == x_start
                    or x == x_end
                    or y == yt
                    or y == yb
                    or y < leaf_top.get(x - 1, 99)
                    or y < leaf_top.get(x + 1, 99)
                    or y > leaf_bot.get(x - 1, -1)
                    or y > leaf_bot.get(x + 1, -1)
                )
                if on_border:
                    put(img, x, y, C("foliage", 0))
                elif y < yl:
                    # Concave cupped interior (top plane ~45% of leaf pan height)
                    # Light from top-left shadows inner-left wall and lights inner-right wall
                    if nx < -0.35:
                        col = C("foliage", 1 if y == yt + 1 else 2)
                    elif nx < 0.10:
                        col = C("foliage", 3)
                    elif nx < 0.55:
                        col = C("foliage", 4)
                    else:
                        col = C("foliage", 5)
                    put(img, x, y, col)
                elif y == yl:
                    # Crisp curled front rim separating top interior from front belly
                    put(img, x, y, C("foliage", 6 if nx < 0.2 else 5 if nx < 0.65 else 4))
                else:
                    # Convex outer belly with magnolia's warm olive-bronze underside tint
                    v = (y - yl) / max(1.0, float(yb - yl))
                    light = -0.55 * nx + 0.45 * (1.0 - v)
                    if light > 0.42:
                        col = C("moss", 4)
                    elif light > 0.16:
                        col = C("moss", 3)
                    elif light > -0.10:
                        col = C("moss", 2)
                    elif light > -0.32:
                        col = C("foliage", 2)
                    else:
                        col = C("foliage", 1)
                    put(img, x, y, col)

        # Magnolia pale midrib vein curving along the concave trough + short woody petiole
        for x in range(x_start + 2, x_end - 1):
            ym = (leaf_top[x] + leaf_lip[x]) // 2 + 1
            if leaf_top[x] < ym < leaf_lip[x]:
                put(img, x, ym, C("moss", 5 if x % 3 != 0 else 4))
                # Delicate lateral vein branches
                if (x - x_start) in (5, 9, 12) and ym - 1 > leaf_top[x]:
                    put(img, x, ym - 1, C("foliage", 5))

        # Short woody petiole stub on the inner side of each leaf
        px_stem = x_end if outer_on_left else x_start
        py_stem = leaf_top[px_stem]
        put(img, px_stem, py_stem, C("wood", 3))
        put(img, px_stem + (1 if outer_on_left else -1), py_stem, C("wood", 1))

        return leaf_top, leaf_lip

    # Draw left leaf pan (x=1..16) and slightly lower right leaf pan (x=31..46)
    left_top, _ = draw_cupped_magnolia_leaf(1, 16, 17, outer_on_left=True)
    right_top, _ = draw_cupped_magnolia_leaf(31, 46, 18, outer_on_left=False)

    # 4. Fibrous twig-vine cradle hangers connecting beam ends to leaf pans
    # Back & outer cradle cords
    bresenham(img, 8, 9, 3, left_top[3], C("straw", 1))
    bresenham(img, 9, 9, 15, left_top[15], C("straw", 2))
    put(img, 5, 12, C("straw", 3))
    put(img, 13, 12, C("straw", 3))

    bresenham(img, 38, 10, 32, right_top[32], C("straw", 1))
    bresenham(img, 39, 10, 44, right_top[44], C("straw", 2))
    put(img, 34, 13, C("straw", 3))
    put(img, 42, 13, C("straw", 3))

    # 5. Bent twig beam resting crosswise in the split chestnut saddle (x=7..40)
    # Smooth piecewise curve with |dy| <= 1 per column, dipping into center fulcrum (x=23..24, y=12)
    twig_y = {
        7: 9, 8: 8, 9: 8, 10: 7, 11: 7, 12: 6, 13: 6, 14: 6, 15: 6, 16: 7,
        17: 7, 18: 8, 19: 9, 20: 10, 21: 11, 22: 11, 23: 12, 24: 12, 25: 11,
        26: 11, 27: 10, 28: 9, 29: 8, 30: 8, 31: 7, 32: 7, 33: 7, 34: 7,
        35: 8, 36: 8, 37: 9, 38: 9, 39: 10, 40: 10,
    }

    for x, yc in twig_y.items():
        # 4px tall cross-section: top outline, lit top plane, mid bark front, bottom outline
        put(img, x, yc - 1, C("wood", 0))
        if x < 24:
            top_bark = C("cedar", 6 if 11 <= x <= 17 else 5)
            mid_bark = C("wood", 5 if (x % 4 != 0) else 3)
        else:
            top_bark = C("cedar", 5 if 30 <= x <= 35 else 4)
            mid_bark = C("wood", 4 if (x % 4 != 0) else 2)
        put(img, x, yc, top_bark)
        put(img, x, yc + 1, mid_bark)
        put(img, x, yc + 2, C("wood", 0))

    # Cap left and right twig tips with dark wood outline & forked knot detail
    vline(img, 6, 8, 10, C("wood", 0))
    vline(img, 41, 9, 11, C("wood", 0))
    put(img, 7, 10, C("cedar", 4))
    put(img, 40, 11, C("wood", 3))

    # Gnarled twig offshoot buds on left and right arches
    put(img, 14, 4, C("wood", 0))
    put(img, 15, 4, C("wood", 0))
    put(img, 14, 5, C("cedar", 5))
    put(img, 15, 5, C("wood", 0))

    put(img, 32, 5, C("wood", 0))
    put(img, 33, 5, C("wood", 0))
    put(img, 32, 6, C("cedar", 4))
    put(img, 33, 6, C("wood", 0))

    # Re-overlap 2px of the front split-chestnut cleft cheeks in front of the twig edge
    # so the crosswise beam visibly sits nested inside the V-split
    put(img, 21, 13, C("cream", 4))
    put(img, 22, 13, C("cedar", 3))
    put(img, 25, 13, C("cedar", 3))
    put(img, 26, 13, C("cream", 6))

    return img


# ---------------------------------------------------------------------------
# SPRITE 3: fa-blackberry-ottoman (32x16)
# ---------------------------------------------------------------------------
def draw_blackberry_ottoman():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the ground (y=13..15)
    hline(img, 6, 25, 13, C("pavement", 0))
    hline(img, 5, 26, 14, C("pavement", 0))
    hline(img, 7, 24, 14, C("ink", 0))
    hline(img, 6, 25, 15, C("pavement", 0))
    hline(img, 7, 11, 15, C("ink", 0))
    hline(img, 20, 24, 15, C("ink", 0))

    # 2. Two pale wooden feet visible at the front (left: x=7..11, right: x=20..24, y=11..14)
    def draw_pale_foot(x0, right_foot=False):
        # y=11: shaded upper collar junction
        put(img, x0, 11, C("cedar", 0))
        hline(img, x0 + 1, x0 + 3, 11, C("cedar", 3 if right_foot else 4))
        put(img, x0 + 4, 11, C("cedar", 0))
        # y=12: bright pale beech/birch wood highlight
        put(img, x0, 12, C("cedar", 0))
        if not right_foot:
            put(img, x0 + 1, 12, C("cream", 6))
            put(img, x0 + 2, 12, C("cream", 5))
            put(img, x0 + 3, 12, C("cedar", 5))
        else:
            put(img, x0 + 1, 12, C("cream", 5))
            put(img, x0 + 2, 12, C("cream", 4))
            put(img, x0 + 3, 12, C("cedar", 4))
        put(img, x0 + 4, 12, C("cedar", 0))
        # y=13: lower rounded wood curve
        put(img, x0, 13, C("cedar", 0))
        if not right_foot:
            put(img, x0 + 1, 13, C("cream", 5))
            put(img, x0 + 2, 13, C("cream", 4))
            put(img, x0 + 3, 13, C("cedar", 3))
        else:
            put(img, x0 + 1, 13, C("cream", 4))
            put(img, x0 + 2, 13, C("cedar", 5))
            put(img, x0 + 3, 13, C("cedar", 2))
        put(img, x0 + 4, 13, C("cedar", 0))
        # y=14: dark wood bottom bun outline
        hline(img, x0 + 1, x0 + 3, 14, C("cedar", 0))

    draw_pale_foot(7, right_foot=False)
    draw_pale_foot(20, right_foot=True)

    # 3. Scalloped green leaf collar flaring around the base of the berry lobes (x=2..29, y=8..12)
    collar_rows = {
        8: [
            (3, 5, ("foliage", 0)),
            (26, 28, ("foliage", 0)),
        ],
        9: [
            (2, 2, ("foliage", 0)),
            (3, 4, ("foliage", 6)),
            (5, 6, ("foliage", 5)),
            (7, 14, ("foliage", 4)),
            (15, 16, ("foliage", 3)),
            (17, 24, ("foliage", 3)),
            (25, 26, ("foliage", 4)),
            (27, 28, ("foliage", 5)),
            (29, 29, ("foliage", 0)),
        ],
        10: [
            (2, 2, ("foliage", 0)),
            (3, 5, ("foliage", 4)),
            (6, 7, ("foliage", 5)),
            (8, 10, ("foliage", 5)),
            (11, 12, ("foliage", 4)),
            (13, 15, ("foliage", 5)),
            (16, 18, ("foliage", 3)),
            (19, 20, ("foliage", 3)),
            (21, 23, ("foliage", 4)),
            (24, 26, ("foliage", 3)),
            (27, 28, ("foliage", 2)),
            (29, 29, ("foliage", 0)),
        ],
        11: [
            (3, 6, ("foliage", 0)),
            (7, 11, ("foliage", 0)),
            (12, 12, ("foliage", 0)),
            (13, 15, ("foliage", 4)),
            (16, 17, ("foliage", 2)),
            (18, 19, ("foliage", 0)),
            (20, 24, ("foliage", 0)),
            (25, 28, ("foliage", 0)),
        ],
        # Central serrated leaf point dipping neatly between the two wooden feet
        12: [
            (13, 14, ("foliage", 0)),
            (15, 15, ("foliage", 3)),
            (16, 17, ("foliage", 0)),
        ],
    }
    for y, spans in collar_rows.items():
        for x1, x2, (ramp, idx) in spans:
            hline(img, x1, x2, y, C(ramp, idx))
    # Extra crisp leaf vein highlight on left & center collar sepals
    put(img, 9, 10, C("foliage", 6))
    put(img, 14, 10, C("foliage", 6))
    put(img, 15, 13, C("foliage", 0))

    # 4. Six plump purple blackberry lobes arranged in 3/4 top-down rosette
    # Ordered back-to-front: 2 back lobes, 2 flanking side lobes, 2 plump foreground lobes
    lobes = [
        # (cx, cy, rx, ry, spec_x, spec_y, global_bias)
        (12.0, 2.9, 3.6, 2.3, 11, 2, 0.08),   # Lobe 1: Back-Left (top plane)
        (19.0, 2.9, 3.6, 2.3, 18, 2, -0.06),  # Lobe 2: Back-Right (top plane)
        (6.3, 5.4, 3.5, 3.5, 5, 4, 0.12),     # Lobe 3: Far-Left flank
        (24.7, 5.4, 3.5, 3.5, 24, 4, -0.18),  # Lobe 4: Far-Right flank
        (11.8, 6.2, 4.1, 3.1, 10, 5, 0.06),   # Lobe 5: Front-Left cushion
        (19.2, 6.2, 4.1, 3.1, 18, 5, -0.10),  # Lobe 6: Front-Right cushion
    ]

    for cx, cy, rx, ry, sx, sy, bias in lobes:
        inside = set()
        for y in range(0, 12):
            for x in range(1, 31):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    inside.add((x, y))

        for x, y in inside:
            is_border = (
                (x - 1, y) not in inside
                or (x + 1, y) not in inside
                or (x, y - 1) not in inside
                or (x, y + 1) not in inside
            )
            if is_border:
                put(img, x, y, C("ink", 0))
            else:
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                light = -0.58 * nx - 0.74 * ny + bias
                if light > 0.48:
                    col = C("white", 0)      # Soft violet-lavender upper dome
                elif light > 0.22:
                    col = C("pink", 1)       # Lit juicy berry purple-plum
                elif light > -0.05:
                    col = C("rooftile", 1)   # Rich blackberry purple core
                elif light > -0.32:
                    col = C("ink", 2)        # Royal purple lower-mid
                else:
                    col = C("ink", 1)        # Deep violet shadow
                put(img, x, y, col)

        # Glossy drupelet specular pip on each of the 6 lobes
        if bias >= -0.12:
            put(img, sx, sy, C("white", 3))
            put(img, sx + 1, sy, C("white", 1))
        else:
            put(img, sx, sy, C("white", 1))
            put(img, sx + 1, sy, C("white", 0))

    # Deep tufted berry center dimple where the lobes meet on the top plane
    put(img, 15, 4, C("ink", 0))
    put(img, 16, 4, C("ink", 0))
    put(img, 15, 3, C("ink", 1))
    put(img, 16, 3, C("ink", 1))

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-walnut-cobblers-chair", (32, 32), draw_walnut_cobblers_chair),
        ("fa-leaf-cradle-balance", (48, 32), draw_leaf_cradle_balance),
        ("fa-blackberry-ottoman", (32, 16), draw_blackberry_ottoman),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()