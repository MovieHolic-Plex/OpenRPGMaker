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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def hline(img, x0, x1, y, col):
    rect(img, x0, y, x1, y, col)


def vline(img, x, y0, y1, col):
    rect(img, x, y0, x, y1, col)


def ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_sprite(img, expected_size=(32, 48)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Out-of-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-hockey-stick-rack (32x48)
# Three ash hockey sticks lean in a low red rack with their broad bent blades
# silhouetted above it and a black puck on the front foot.
# ---------------------------------------------------------------------------
def draw_ash_blade(img, cols_spec, tape_cols, tape_x_set):
    """Draw a broad bent hockey stick blade from column vertical spans (x -> (y0, y1))."""
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    xs = sorted(cols_spec.keys())
    # Pass 1: silhouette outline in darkest material shade
    for x in xs:
        y0, y1 = cols_spec[x]
        outline_col = tape_cols[0] if x in tape_x_set else cedar[0]
        for y in range(y0, y1 + 1):
            put(img, x, y, outline_col)

    # Pass 2: interior fill with 3/4 top bevel highlight and tape wrap
    for x in xs:
        if (x - 1) not in cols_spec or (x + 1) not in cols_spec:
            continue
        y0, y1 = cols_spec[x]
        in_tape = x in tape_x_set
        for y in range(y0 + 1, y1):
            # Ensure neighbors also cover y so outer boundary remains 1px outline
            if not (cols_spec[x - 1][0] <= y <= cols_spec[x - 1][1]):
                continue
            if not (cols_spec[x + 1][0] <= y <= cols_spec[x + 1][1]):
                continue
            rel = y - y0
            if in_tape:
                if rel == 1:
                    put(img, x, y, tape_cols[3])
                elif rel == 2:
                    put(img, x, y, tape_cols[2])
                else:
                    put(img, x, y, tape_cols[1])
            else:
                if rel == 1:
                    put(img, x, y, cream[5] if (x % 3 != 0) else cedar[6])
                elif rel == 2:
                    put(img, x, y, cedar[5])
                elif rel == 3:
                    put(img, x, y, cedar[4])
                else:
                    put(img, x, y, cedar[3])


def draw_ash_shaft(img, x_top, y_top, x_bot, y_bot, grip_y):
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        x0 = int(round(x_top + (x_bot - x_top) * t))
        if grip_y[0] <= y <= grip_y[1]:
            put(img, x0, y, kuro[0])
            put(img, x0 + 1, y, kuro[4] if y == grip_y[0] else kuro[3])
            put(img, x0 + 2, y, kuro[2])
            put(img, x0 + 3, y, kuro[0])
        else:
            put(img, x0, y, cedar[0])
            hi = cream[5] if (y % 5 == 0) else cedar[6]
            mid = cedar[5] if (y % 4 != 0) else cedar[4]
            put(img, x0 + 1, y, hi)
            put(img, x0 + 2, y, mid)
            put(img, x0 + 3, y, cedar[0])


def make_hockey_stick_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    red = PAL["red"]
    maple = PAL["maple"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    coolwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft stepped ground contact shadow (opaque dark ramp shades)
    ellipse_fill(img, 15.5, 43.0, 12.5, 2.6, asphalt[1])
    ellipse_fill(img, 7.0, 43.8, 5.2, 2.2, asphalt[1])
    ellipse_fill(img, 24.0, 43.8, 5.0, 2.2, asphalt[1])
    ellipse_fill(img, 15.5, 42.8, 11.0, 1.8, asphalt[0])
    rect(img, 4, 43, 11, 45, asphalt[0])
    rect(img, 21, 43, 27, 45, asphalt[0])

    # 2. Low red rack: back retaining rail & deep bottom tray trough (3/4 view)
    # Back upper rail (y=23..27, x=6..25)
    rect(img, 6, 23, 25, 27, red[0])
    hline(img, 7, 24, 24, red[4])  # 3/4 top plane of back rail
    hline(img, 7, 20, 24, red[5])  # top-left highlight
    hline(img, 7, 24, 25, red[2])  # inner back face
    hline(img, 7, 24, 26, red[1])  # shaded interior

    # Recessed floor tray bed where stick butts rest (y=33..39, x=7..24)
    rect(img, 7, 33, 24, 39, red[0])
    hline(img, 8, 23, 34, red[3])  # back lip top edge
    rect(img, 8, 35, 23, 38, maple[1])  # deep shaded trough interior
    hline(img, 8, 23, 36, red[1])

    # Inner back struts connecting back rail to bottom tray
    rect(img, 7, 26, 8, 35, red[1])
    vline(img, 6, 24, 35, red[0])
    rect(img, 23, 26, 24, 35, red[1])
    vline(img, 25, 24, 35, red[0])

    # 3. Three ash hockey sticks leaning in the rack, blades silhouetted above
    # Stick B (Center-tallest, broad bent blade curving up-right at y=2..10)
    draw_ash_shaft(img, 14, 9, 14, 37, (17, 19))
    center_blade = {
        14: (6, 10),
        15: (5, 10),
        16: (4, 9),
        17: (4, 9),
        18: (3, 8),
        19: (3, 8),
        20: (3, 8),
        21: (2, 7),
        22: (2, 7),
        23: (3, 6),
    }
    draw_ash_blade(img, center_blade, [kuro[0], kuro[2], kuro[3], kuro[4]], {18, 19, 20})
    # Smooth heel blend into shaft
    put(img, 15, 9, cedar[5])
    put(img, 16, 9, cedar[4])

    # Stick A (Left stick, broad bent blade curving up-left at y=5..13)
    draw_ash_shaft(img, 8, 12, 9, 38, (19, 21))
    left_blade = {
        1: (6, 9),
        2: (5, 10),
        3: (5, 10),
        4: (6, 11),
        5: (6, 11),
        6: (6, 11),
        7: (7, 12),
        8: (8, 12),
        9: (9, 13),
        10: (10, 13),
    }
    draw_ash_blade(
        img,
        left_blade,
        [coolwhite[0], coolwhite[2], coolwhite[4], coolwhite[5]],
        {3, 4, 5},
    )
    put(img, 9, 12, cedar[5])
    put(img, 10, 12, cedar[4])

    # Stick C (Right stick, broad bent blade curving out-right at y=8..16)
    draw_ash_shaft(img, 20, 14, 19, 38, (20, 22))
    right_blade = {
        21: (12, 16),
        22: (11, 16),
        23: (10, 15),
        24: (10, 15),
        25: (9, 14),
        26: (9, 14),
        27: (9, 14),
        28: (8, 13),
        29: (8, 13),
        30: (9, 12),
    }
    draw_ash_blade(img, right_blade, [kuro[0], kuro[1], kuro[3], kuro[4]], {25, 26, 27})
    put(img, 21, 15, cedar[5])
    put(img, 22, 15, cedar[4])

    # 4. Low red rack: 3/4 side posts, front notched crossbar, front curb, and sled feet
    # Front notched retaining crossbar across stick shafts (y=27..32, x=6..25)
    rect(img, 6, 27, 25, 32, red[0])
    # 3/4 visible top surface of front bar (y=28..29) with subtle notch dips
    hline(img, 7, 24, 28, red[5])
    hline(img, 18, 24, 28, red[4])
    hline(img, 7, 24, 29, red[4])
    for nx in (9, 10, 15, 16, 20, 21):
        put(img, nx, 28, red[3])
    # Front vertical face of retaining bar (y=30..31)
    hline(img, 7, 24, 30, red[3])
    hline(img, 7, 24, 31, red[2])
    hline(img, 19, 24, 31, red[1])

    # Front tray curb (y=37..41, x=9..22)
    rect(img, 9, 37, 22, 41, red[0])
    hline(img, 10, 21, 38, red[4])  # 3/4 top bevel of front tray wall
    hline(img, 10, 16, 38, red[5])
    hline(img, 10, 21, 39, red[3])  # front face
    hline(img, 10, 21, 40, red[2])

    # Left upright post (x=4..8, y=24..37)
    rect(img, 4, 24, 8, 37, red[0])
    rect(img, 5, 25, 7, 26, red[5])  # clear 3/4 post top cap
    put(img, 7, 26, red[4])
    rect(img, 5, 27, 6, 36, red[3])  # lit front-left face
    vline(img, 5, 27, 35, red[4])
    vline(img, 7, 27, 36, red[2])  # right bevel

    # Right upright post (x=23..27, y=24..37)
    rect(img, 23, 24, 27, 37, red[0])
    rect(img, 24, 25, 26, 26, red[4])  # clear 3/4 post top cap
    put(img, 24, 25, red[5])
    rect(img, 24, 27, 25, 36, red[3])
    vline(img, 26, 27, 36, red[1])  # shaded right edge

    # Steel corner bolts on rack front
    put(img, 6, 30, steel[5])
    put(img, 7, 30, steel[2])
    put(img, 24, 30, steel[5])
    put(img, 25, 30, steel[2])

    # Left extended front sled foot (x=3..11, y=36..44) - large 3/4 top plane for puck
    rect(img, 3, 36, 11, 44, red[0])
    rect(img, 4, 37, 10, 40, red[4])  # broad 3/4 top surface of front foot
    hline(img, 4, 9, 37, red[5])
    vline(img, 4, 37, 40, red[5])
    rect(img, 4, 41, 10, 43, red[2])  # vertical front thickness of foot
    hline(img, 4, 8, 41, red[3])
    vline(img, 10, 41, 43, red[1])

    # Right extended front sled foot (x=21..28, y=36..44)
    rect(img, 21, 36, 28, 44, red[0])
    rect(img, 22, 37, 27, 40, red[4])  # broad 3/4 top surface
    hline(img, 22, 25, 37, red[5])
    rect(img, 22, 41, 27, 43, red[2])  # vertical front face
    hline(img, 22, 25, 41, red[3])
    rect(img, 26, 41, 27, 43, red[1])

    # 5. Black hockey puck resting on the left front foot (x=4..11, y=37..43)
    # Cast shadow of puck onto red foot top/front
    put(img, 11, 40, red[1])
    put(img, 10, 41, red[1])
    # Puck outline (3/4 short cylinder)
    rect(img, 5, 37, 9, 42, kuro[0])
    rect(img, 4, 38, 10, 41, kuro[0])
    # Puck top oval plane (y=38..39)
    hline(img, 5, 9, 38, kuro[4])
    put(img, 5, 38, kuro[5])  # specular rubber rim highlight top-left
    put(img, 6, 38, kuro[5])
    hline(img, 5, 9, 39, kuro[3])
    put(img, 5, 39, kuro[4])
    # Puck front cylindrical wall (y=40..41)
    hline(img, 5, 9, 40, kuro[2])
    put(img, 5, 40, kuro[3])
    put(img, 9, 40, kuro[1])
    hline(img, 5, 9, 41, kuro[1])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-ice-cello (32x48)
# A translucent blue cello rests in a dark wooden floor cradle, with a narrow
# waist, heavy lower bout and pale bridge across its front.
# ---------------------------------------------------------------------------
def make_ice_cello():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    glass = PAL["glass"]
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft stepped contact shadow under cradle
    ellipse_fill(img, 15.5, 43.2, 12.2, 2.8, asphalt[1])
    ellipse_fill(img, 15.5, 43.0, 10.5, 2.0, asphalt[0])
    rect(img, 4, 43, 10, 45, asphalt[0])
    rect(img, 21, 43, 27, 45, asphalt[0])

    # 2. Dark wooden floor cradle - back yoke & rear sled base (behind cello)
    rect(img, 7, 29, 24, 34, darkwood[0])
    hline(img, 8, 23, 30, wood[4])  # 3/4 top plane of back cradle bar
    hline(img, 8, 16, 30, wood[5])
    rect(img, 8, 31, 23, 33, darkwood[2])  # inner back cradle recess

    # Rear portions of left and right wooden base runners
    rect(img, 4, 34, 9, 39, darkwood[0])
    rect(img, 5, 35, 8, 38, darkwood[4])
    rect(img, 22, 34, 27, 39, darkwood[0])
    rect(img, 23, 35, 26, 38, darkwood[3])

    # 3. Translucent blue cello
    # Body half-widths by row y (centered on x=15.5 -> x0 = 15-hw, x1 = 16+hw)
    # Upper bout (14..21), narrow C-bout waist (22..26), heavy lower bout (27..40)
    body_hw = {
        13: 3,
        14: 5,
        15: 6,
        16: 6,
        17: 6,
        18: 6,
        19: 6,
        20: 5,
        21: 6,  # sharp upper C-bout corners
        22: 4,
        23: 3,  # narrow waist
        24: 3,
        25: 3,
        26: 4,
        27: 7,  # sharp lower C-bout flare
        28: 8,
        29: 9,  # heavy lower bout (20px wide + 3/4 side rib)
        30: 9,
        31: 9,
        32: 9,
        33: 9,
        34: 9,
        35: 9,
        36: 8,
        37: 8,
        38: 7,
        39: 5,
        40: 3,
    }

    # 3/4 side-rib thickness on the right side (1-2px extruded right rib wall)
    for y, hw in body_hw.items():
        xr = 16 + hw
        if 15 <= y <= 21 or 28 <= y <= 39:
            put(img, xr + 1, y, glass[1])
            put(img, xr + 2, y, glass[0])
        elif y in (14, 22, 27, 40):
            put(img, xr + 1, y, glass[0])

    # Outline & translucent blue ice fill of cello body
    for y, hw in sorted(body_hw.items()):
        x0 = 15 - hw
        x1 = 16 + hw
        for x in range(x0, x1 + 1):
            is_top_bot = (y == 13) or (y == 40)
            is_left_edge = (x == x0) or ((y - 1 in body_hw) and x < 15 - body_hw[y - 1])
            is_right_edge = (x == x1) or ((y - 1 in body_hw) and x > 16 + body_hw[y - 1])
            is_bot_curve = (y + 1 in body_hw) and (x < 15 - body_hw[y + 1] or x > 16 + body_hw[y + 1])

            if is_top_bot or is_left_edge or is_right_edge or is_bot_curve:
                put(img, x, y, glass[0])
                continue

            # 3/4 top-facing arched shoulders & lower bout upper shelves
            if y in (14, 15):
                col = glass[6] if x <= 16 else glass[5]
            elif y in (27, 28) and (x <= 11 or x >= 20):
                col = glass[6] if x <= 11 else glass[5]
            else:
                # Translucent ice gradient + diagonal refraction bands
                diag = (x - 8) + (y - 14) * 0.55
                if diag < 6.5:
                    col = glass[5]
                elif diag < 11.5:
                    col = blue[4] if ((x + y) % 3 == 0) else glass[4]
                elif diag < 16.5:
                    col = glass[3] if ((x - y) % 4 != 0) else blue[3]
                else:
                    col = glass[2] if x < x1 - 1 else blue[1]

                # Faint internal refracted cradle bar & soundpost seen through ice
                if y in (30, 31) and 9 <= x <= 22:
                    col = blue[2] if x <= 15 else glass[2]
                if x == 13 and 17 <= y <= 35:
                    col = glass[5]  # translucent internal bass-bar gleam

            put(img, x, y, col)

    # Crisp diagonal ice specular reflections on upper-left & heavy lower-left bout
    for dx, dy in [(10, 16), (11, 16), (10, 17), (11, 18), (8, 29), (9, 29), (8, 30), (9, 31), (8, 32), (10, 33), (11, 34)]:
        put(img, dx, dy, glass[6])
    put(img, 10, 15, coolwhite[5])
    put(img, 8, 28, coolwhite[5])
    put(img, 9, 30, coolwhite[5])

    # Classic cello f-holes flanking the waist/lower bout (y=24..30)
    # Left f-hole
    for fy, fx in [(24, 12), (25, 11), (26, 11), (27, 11), (28, 11), (29, 11), (30, 10)]:
        put(img, fx, fy, glass[0])
    put(img, 10, 27, glass[1])
    put(img, 12, 27, glass[5])  # icy inner edge catchlight
    # Right f-hole
    for fy, fx in [(24, 19), (25, 20), (26, 20), (27, 20), (28, 20), (29, 20), (30, 21)]:
        put(img, fx, fy, glass[0])
    put(img, 21, 27, glass[1])
    put(img, 19, 27, glass[5])

    # Scroll, tuning pegs, neck, and fingerboard (y=1..23)
    # Carved icy scroll (y=1..4, x=14..17)
    rect(img, 14, 1, 17, 4, glass[0])
    put(img, 15, 1, glass[0])
    put(img, 14, 2, glass[6])
    put(img, 15, 2, coolwhite[5])
    put(img, 16, 2, glass[5])
    put(img, 15, 3, glass[4])
    put(img, 16, 3, glass[3])

    # Pegbox (y=4..8, x=14..17) + 4 tuning pegs sticking out left and right
    rect(img, 14, 4, 17, 8, glass[0])
    rect(img, 15, 4, 16, 8, glass[2])
    vline(img, 15, 4, 7, glass[5])
    for py in (5, 7):
        # Left pegs
        put(img, 11, py, glass[0])
        put(img, 12, py, coolwhite[4])
        put(img, 13, py, glass[4])
        # Right pegs
        put(img, 18, py, glass[3])
        put(img, 19, py, glass[5])
        put(img, 20, py, glass[0])

    # Neck & dense sapphire-ice fingerboard (y=9..23, x=14..17)
    rect(img, 14, 9, 17, 23, glass[0])
    for y in range(9, 23):
        put(img, 14, y, glass[1] if y >= 14 else glass[0])
        put(img, 15, y, blue[3] if y < 15 else blue[2])
        put(img, 16, y, blue[1])
        put(img, 17, y, glass[0])
    hline(img, 14, 17, 23, glass[0])

    # Translucent tailpiece below bridge (y=32..38, x=14..17)
    for y in range(32, 39):
        if y <= 36:
            put(img, 14, y, glass[1])
            put(img, 15, y, blue[2])
            put(img, 16, y, glass[2])
            put(img, 17, y, glass[0])
        else:
            put(img, 15, y, glass[1])
            put(img, 16, y, glass[0])

    # Strings running from pegbox over bridge to tailpiece (drawn before bridge crest)
    for y in range(9, 33):
        if y % 2 == 0:
            put(img, 15, y, coolwhite[4])
            put(img, 16, y, glass[6])
        else:
            put(img, 15, y, glass[6])
            put(img, 16, y, coolwhite[3])

    # Pale bridge across the cello's front (x=12..19, y=26..29)
    # Refraction shadow directly beneath bridge feet
    hline(img, 12, 19, 30, blue[1])
    put(img, 15, 29, blue[2])
    put(img, 16, 29, blue[2])
    # Bridge dark coolwhite/glass outline anchors
    vline(img, 11, 26, 29, coolwhite[0])
    vline(img, 20, 26, 29, coolwhite[0])
    hline(img, 12, 19, 25, coolwhite[0])
    # Bridge 3/4 top arch & bright pale face
    hline(img, 12, 19, 26, white[6])
    put(img, 18, 26, coolwhite[5])
    put(img, 19, 26, coolwhite[5])
    hline(img, 12, 19, 27, coolwhite[5])
    put(img, 12, 27, white[6])
    put(img, 13, 27, white[6])
    # Carved front arch and bridge feet (y=28..29)
    hline(img, 12, 19, 28, coolwhite[3])
    put(img, 14, 28, coolwhite[2])
    put(img, 17, 28, coolwhite[2])
    # Left foot & right foot at y=29 with arched cutout between them
    put(img, 12, 29, coolwhite[3])
    put(img, 13, 29, coolwhite[2])
    put(img, 14, 29, coolwhite[0])
    put(img, 17, 29, coolwhite[0])
    put(img, 18, 29, coolwhite[2])
    put(img, 19, 29, coolwhite[1])

    # 4. Dark wooden floor cradle - 3/4 side arms, front sled feet & front rail
    # Left wooden cradle arm wrapping heavy lower bout (x=3..8, y=31..39)
    rect(img, 3, 31, 7, 39, darkwood[0])
    rect(img, 4, 32, 6, 33, wood[5])  # 3/4 top plane of left cradle post
    put(img, 6, 33, wood[4])
    rect(img, 4, 34, 6, 38, darkwood[4])  # front face
    vline(img, 4, 34, 38, darkwood[5])
    vline(img, 6, 34, 38, darkwood[3])

    # Right wooden cradle arm wrapping heavy lower bout (x=24..28, y=31..39)
    rect(img, 24, 31, 28, 39, darkwood[0])
    rect(img, 25, 32, 27, 33, wood[4])  # 3/4 top plane of right cradle post
    put(img, 25, 32, wood[5])
    rect(img, 25, 34, 27, 38, darkwood[3])
    vline(img, 27, 34, 38, darkwood[2])

    # Front wooden cross-cradle rail under cello bottom (x=9..22, y=39..43)
    rect(img, 9, 39, 22, 43, darkwood[0])
    hline(img, 10, 21, 40, wood[4])  # visible 3/4 top shelf of front rail
    hline(img, 10, 15, 40, wood[5])
    hline(img, 10, 21, 41, darkwood[3])  # front vertical face
    hline(img, 10, 21, 42, darkwood[2])

    # Left forward-projecting cradle foot (x=4..10, y=38..44)
    rect(img, 4, 38, 10, 44, darkwood[0])
    rect(img, 5, 39, 9, 40, wood[5])  # 3/4 top plane of left foot
    hline(img, 5, 9, 40, wood[4])
    rect(img, 5, 41, 9, 43, darkwood[3])  # front vertical face
    vline(img, 5, 41, 43, darkwood[4])
    vline(img, 9, 41, 43, darkwood[2])

    # Right forward-projecting cradle foot (x=21..27, y=38..44)
    rect(img, 21, 38, 27, 44, darkwood[0])
    rect(img, 22, 39, 26, 40, wood[4])  # 3/4 top plane of right foot
    put(img, 22, 39, wood[5])
    rect(img, 22, 41, 26, 43, darkwood[2])  # front vertical face
    vline(img, 22, 41, 43, darkwood[3])
    vline(img, 26, 41, 43, darkwood[1])

    # Steel cello endpin resting in floor cup at bottom center (x=15..16, y=40..45)
    rect(img, 14, 40, 17, 41, steel[1])
    put(img, 15, 40, steel[6])
    put(img, 16, 40, steel[4])
    for ey in range(41, 45):
        put(img, 14, ey, steel[0])
        put(img, 15, ey, steel[6] if ey == 41 else steel[5])
        put(img, 16, ey, steel[3])
        put(img, 17, ey, steel[0])
    hline(img, 14, 17, 45, darkwood[0])
    put(img, 15, 45, darkwood[4])
    put(img, 16, 45, darkwood[2])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-frosted-rowan (32x48)
# A small bare rowan forks into three dark arms, each carrying a heavy bunch
# of scarlet berries under a separate white snow cap.
# ---------------------------------------------------------------------------
def draw_berry_sphere(img, cx, cy, shaded_top=False):
    """Draw one plump 4x4 scarlet berry with dark outline and top-left pip."""
    maple = PAL["maple"]
    red = PAL["red"]
    # 4x4 rounded berry mask (corners clipped to 2x4 + 4x2 cross -> 12 px)
    coords = [
               (1, 0), (2, 0),
        (0, 1), (1, 1), (2, 1), (3, 1),
        (0, 2), (1, 2), (2, 2), (3, 2),
               (1, 3), (2, 3),
    ]
    for dx, dy in coords:
        px, py = cx + dx - 1, cy + dy - 1
        if dy == 0 or dy == 3 or dx == 0 or dx == 3:
            put(img, px, py, maple[0])
    # Interior 2x2 berry body + subtle bevel
    if shaded_top:
        put(img, cx, cy, red[3])
        put(img, cx + 1, cy, red[2])
        put(img, cx, cy + 1, red[2])
        put(img, cx + 1, cy + 1, red[1])
        put(img, cx, cy - 1, maple[0])
    else:
        put(img, cx, cy, red[5])      # bright scarlet specular pip
        put(img, cx + 1, cy, red[4])
        put(img, cx, cy + 1, red[3])
        put(img, cx + 1, cy + 1, red[2])
        # Soften upper-left inner rim so packed berries feel round & lush
        put(img, cx - 1, cy, red[2])
        put(img, cx, cy - 1, red[2])


def draw_berry_bunch(img, centers):
    """Draw a heavy drooping bunch of scarlet berries from back/top to front/bottom."""
    maple = PAL["maple"]
    red = PAL["red"]
    # Backing mass so there are no unintended holes inside the heavy bunch
    min_x = min(c[0] for c in centers)
    max_x = max(c[0] for c in centers) + 1
    min_y = min(c[1] for c in centers)
    max_y = max(c[1] for c in centers) + 1
    ellipse_fill(
        img,
        (min_x + max_x) / 2.0,
        (min_y + max_y) / 2.0,
        (max_x - min_x) / 2.0 + 0.8,
        (max_y - min_y) / 2.0 + 0.6,
        maple[0],
    )
    ellipse_fill(
        img,
        (min_x + max_x) / 2.0,
        (min_y + max_y) / 2.0,
        (max_x - min_x) / 2.0 - 0.2,
        (max_y - min_y) / 2.0 - 0.3,
        red[1],
    )
    for cx, cy, shaded in centers:
        draw_berry_sphere(img, cx, cy, shaded_top=shaded)


def draw_snow_cap(img, cols_spec):
    """Draw a separate pillowy 3/4 white snow cap from column spans x -> (y0, y1)."""
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    xs = sorted(cols_spec.keys())
    x_min, x_max = xs[0], xs[-1]
    width = max(1, x_max - x_min)

    # Pass 1: full outline in coolwhite[0]
    for x in xs:
        y0, y1 = cols_spec[x]
        for y in range(y0, y1 + 1):
            put(img, x, y, cw[0])

    # Pass 2: 3/4 broad lit top plane (upper ~60% of cap) + shaded front snow overhang
    for x in xs:
        if (x - 1) not in cols_spec or (x + 1) not in cols_spec:
            continue
        y0, y1 = cols_spec[x]
        h = max(1, y1 - y0)
        horiz = (x - x_min) / width
        for y in range(y0 + 1, y1):
            if not (cols_spec[x - 1][0] <= y <= cols_spec[x - 1][1]):
                continue
            if not (cols_spec[x + 1][0] <= y <= cols_spec[x + 1][1]):
                continue
            v = (y - y0) / h
            if v <= 0.42:
                # Broad 3/4 top snow dome lit from top-left
                col = wh[6] if horiz < 0.58 else wh[5]
            elif v <= 0.68:
                col = wh[5] if horiz < 0.45 else cw[5]
            elif y < y1 - 1:
                col = cw[4] if horiz < 0.5 else cw[3]
            else:
                # Rounded bottom snow lip overhanging berries
                col = cw[3] if horiz < 0.38 else cw[2]
            put(img, x, y, col)


def make_frosted_rowan():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    red = PAL["red"]
    maple = PAL["maple"]
    asphalt = PAL["asphalt"]

    # 1. Soft stepped ground contact shadow
    ellipse_fill(img, 15.5, 43.3, 9.5, 2.5, asphalt[1])
    ellipse_fill(img, 15.5, 43.0, 7.8, 1.8, asphalt[0])

    # 2. Spreading root flare & main gnarled dark rowan trunk (y=27..44)
    # Left & right spreading roots with 3/4 top bark planes
    root_rows = {
        38: (12, 19),
        39: (11, 20),
        40: (9, 22),
        41: (8, 23),
        42: (7, 24),
        43: (8, 23),
        44: (10, 14),
    }
    for y, (x0, x1) in root_rows.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 44 or (y == 43 and (x <= 9 or x >= 21)):
                put(img, x, y, darkwood[0])
            elif x < 14:
                put(img, x, y, wood[4] if y <= 41 else darkwood[4])
            elif x <= 17:
                put(img, x, y, darkwood[3])
            else:
                put(img, x, y, darkwood[2] if y <= 41 else darkwood[1])
    # Right foreground root toe
    rect(img, 18, 43, 22, 44, darkwood[0])
    hline(img, 19, 21, 43, darkwood[2])

    # Small snow patches sitting on top plane of roots + a fallen scarlet berry
    hline(img, 8, 11, 41, cw[0])
    hline(img, 8, 10, 40, wh[5])
    put(img, 11, 40, cw[3])
    hline(img, 20, 23, 42, cw[0])
    hline(img, 20, 22, 41, cw[5])
    # Stray fallen berry at base
    put(img, 11, 43, maple[0])
    put(img, 12, 43, red[4])
    put(img, 12, 44, maple[0])

    # Main vertical trunk (y=28..38, x=13..18)
    for y in range(28, 39):
        x0 = 13 if y < 35 else 12
        x1 = 18
        put(img, x0, y, darkwood[0])
        put(img, x0 + 1, y, wood[4] if (y % 3 != 0) else darkwood[5])
        put(img, x0 + 2, y, darkwood[4])
        put(img, x0 + 3, y, darkwood[3])
        if x0 + 4 < x1:
            put(img, x0 + 4, y, darkwood[2])
        put(img, x1, y, darkwood[0])

    # 3. Three dark forked arms radiating from the main fork at y=28..30
    # Arm 1: Center-upper dark arm rising cleanly from (15, 28) up to (15, 14)
    for y in range(14, 29):
        cx = 14 if (18 <= y <= 23) else 15
        put(img, cx - 1, y, darkwood[0])
        put(img, cx, y, wood[4] if y % 2 == 0 else darkwood[5])
        put(img, cx + 1, y, darkwood[3])
        put(img, cx + 2, y, darkwood[0])
    # Bare side twig spurs on center arm
    put(img, 12, 20, darkwood[0])
    put(img, 13, 21, darkwood[4])
    put(img, 18, 18, darkwood[0])
    put(img, 17, 19, darkwood[3])

    # Arm 2: Left dark arm sweeping from (13, 30) out-left to (6, 24)
    left_arm_pts = [
        (13, 29), (12, 29), (11, 28), (10, 28), (9, 27), (8, 26), (7, 25), (6, 24)
    ]
    for ax, ay in left_arm_pts:
        put(img, ax, ay - 1, darkwood[0])
        put(img, ax, ay, wood[4])
        put(img, ax, ay + 1, darkwood[3])
        put(img, ax, ay + 2, darkwood[0])
    put(img, 5, 24, darkwood[0])
    # Bare dark rowan twigs peeking out from left arm
    for tx, ty in [(1, 22), (2, 22), (3, 27), (4, 27), (5, 26)]:
        put(img, tx, ty, darkwood[0])
    put(img, 2, 23, darkwood[2])

    # Arm 3: Right dark arm sweeping from (18, 30) out-right to (25, 25)
    right_arm_pts = [
        (18, 29), (19, 29), (20, 28), (21, 28), (22, 27), (23, 27), (24, 26), (25, 25)
    ]
    for ax, ay in right_arm_pts:
        put(img, ax, ay - 1, darkwood[0])
        put(img, ax, ay, darkwood[5])
        put(img, ax, ay + 1, darkwood[2])
        put(img, ax, ay + 2, darkwood[0])
    put(img, 26, 25, darkwood[0])
    # Bare dark rowan twigs peeking out from right arm
    for tx, ty in [(30, 23), (29, 23), (28, 28), (27, 28), (26, 27)]:
        put(img, tx, ty, darkwood[0])
    put(img, 29, 24, darkwood[2])

    # Small tuft of frost/snow caught right in the 3-way branch crotch (y=27..28)
    put(img, 13, 27, cw[3])
    put(img, 14, 28, wh[5])
    put(img, 17, 28, cw[4])

    # 4. Three heavy bunches of scarlet berries (one carried by each arm)
    # Top-center heavy scarlet berry bunch (x=10..21, y=8..16)
    top_berries = [
        (11, 9, True), (14, 9, True), (17, 9, True), (19, 10, True),
        (10, 11, False), (13, 11, False), (16, 11, False), (19, 12, False),
        (12, 13, False), (15, 13, False), (17, 13, False),
        (14, 15, False), (16, 14, False),
    ]
    draw_berry_bunch(img, top_berries)

    # Left arm heavy scarlet berry bunch (x=2..12, y=18..26)
    left_berries = [
        (3, 19, True), (6, 19, True), (9, 19, True),
        (2, 21, False), (5, 21, False), (8, 21, False), (10, 21, False),
        (4, 23, False), (7, 23, False), (9, 23, False),
        (5, 25, False), (7, 24, False),
    ]
    draw_berry_bunch(img, left_berries)

    # Right arm heavy scarlet berry bunch (x=19..29, y=19..27)
    right_berries = [
        (21, 20, True), (24, 20, True), (27, 20, True),
        (20, 22, False), (23, 22, False), (26, 22, False), (28, 22, False),
        (21, 24, False), (24, 24, False), (27, 24, False),
        (23, 26, False), (25, 25, False),
    ]
    draw_berry_bunch(img, right_berries)

    # 5. Three separate white snow caps (completely separated, thick 3/4 top planes)
    # Top-center snow cap (x=9..22, y=2..9)
    top_cap = {
        9: (5, 8),
        10: (4, 9),
        11: (3, 9),
        12: (3, 9),
        13: (2, 8),
        14: (2, 9),
        15: (2, 9),
        16: (2, 9),
        17: (2, 8),
        18: (3, 9),
        19: (3, 9),
        20: (3, 9),
        21: (4, 9),
        22: (5, 8),
    }
    draw_snow_cap(img, top_cap)

    # Left snow cap (x=1..12, y=13..19) - 4px below top cap, 7px left of right cap
    left_cap = {
        1: (16, 19),
        2: (15, 19),
        3: (14, 19),
        4: (13, 19),
        5: (13, 18),
        6: (13, 19),
        7: (13, 19),
        8: (13, 19),
        9: (14, 18),
        10: (14, 19),
        11: (15, 19),
        12: (16, 18),
    }
    draw_snow_cap(img, left_cap)

    # Right snow cap (x=19..30, y=14..20) - 5px below top cap, 7px right of left cap
    right_cap = {
        19: (17, 19),
        20: (16, 20),
        21: (15, 20),
        22: (15, 19),
        23: (14, 20),
        24: (14, 20),
        25: (14, 20),
        26: (14, 19),
        27: (14, 20),
        28: (15, 20),
        29: (16, 20),
        30: (17, 19),
    }
    draw_snow_cap(img, right_cap)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hockey-stick-rack": make_hockey_stick_rack(),
        "fa-ice-cello": make_ice_cello(),
        "fa-frosted-rowan": make_frosted_rowan(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 48))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()