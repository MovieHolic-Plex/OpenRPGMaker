import math
import os
import pathlib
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )


def draw_cog_back_chair() -> Image.Image:
    """fa-dwarven-cog-back-chair (32x32):
    Half gear oak back with 5 square teeth, dark red seat cushion, two broad iron front legs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    W = RAMP["wood"]
    C = RAMP["cedar"]
    M = RAMP["maple"]
    R = RAMP["red"]
    S = RAMP["steel"]
    P = RAMP["pavement"]
    INK = RAMP["ink"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 5, 26, 28, P[1])
    hline(img, 4, 27, 29, P[1])
    hline(img, 3, 12, 30, P[1])
    hline(img, 19, 28, 30, P[1])
    hline(img, 7, 24, 27, P[0])
    hline(img, 8, 23, 28, P[0])
    hline(img, 4, 11, 29, P[0])
    hline(img, 20, 27, 29, P[0])
    hline(img, 4, 10, 30, INK[0])
    hline(img, 21, 27, 30, INK[0])
    hline(img, 11, 20, 26, INK[0])

    # Rear leg hints peeking beneath side frames
    fill_rect(img, 9, 25, 11, 26, W[0])
    px(img, 10, 25, W[1])
    fill_rect(img, 20, 25, 22, 26, W[0])
    px(img, 21, 25, W[1])

    # 2. Half-gear oak backrest (curved rim + 5 distinct square teeth in 3/4 top-down)
    # Semicircular arch mask centered at (15.5, 15.0)
    cx, cy = 15.5, 15.0

    # Draw 3/4 back-top plane of the curved rim (shifted up by 2px) + front rim face
    for y in range(4, 17):
        for x in range(5, 27):
            # Front arch distance
            dist_front = math.hypot(x - cx, y - cy)
            # Back-top extruded arch distance (shifted up 2px)
            dist_top = math.hypot(x - cx, (y + 2.0) - cy)

            in_front = (y <= 15) and (4.3 <= dist_front <= 8.6)
            in_top = (y + 2 <= 15) and (4.5 <= dist_top <= 8.6)

            if in_front or in_top:
                # Determine outline vs top bevel vs front face
                # Check 4-neighbors outside combined shape
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    df_n = math.hypot(nx - cx, ny - cy)
                    dt_n = math.hypot(nx - cx, (ny + 2.0) - cy)
                    inf_n = (ny <= 15) and (4.3 <= df_n <= 8.6)
                    int_n = (ny + 2 <= 15) and (4.5 <= dt_n <= 8.6)
                    if not (inf_n or int_n) and ny <= 15:
                        edge = True
                        break
                if edge:
                    px(img, x, y, W[0])
                elif not in_front and in_top:
                    # 3/4 top thickness plane of the gear arch
                    px(img, x, y, W[6] if x < 14 else (W[5] if x < 20 else W[4]))
                else:
                    # Front face of the gear arch
                    if x < 12:
                        col = W[4]
                    elif x < 19:
                        col = W[3]
                    else:
                        col = W[2]
                    if (x + y) % 5 == 0 and x < 20:
                        col = W[5] if x < 13 else W[4]
                    px(img, x, y, col)

    # Helper to draw a chunky square gear tooth with 3/4 top plane and front face
    def draw_tooth(x0: int, y0: int, x1: int, y1: int, side: str) -> None:
        fill_rect(img, x0, y0, x1, y1, W[0])
        if side == "left":
            top_c, hi_c, mid_c, sh_c = W[5], W[6], W[4], W[3]
        elif side == "up_left":
            top_c, hi_c, mid_c, sh_c = W[6], C[5], W[4], W[3]
        elif side == "center":
            top_c, hi_c, mid_c, sh_c = W[5], W[6], W[4], W[3]
        elif side == "up_right":
            top_c, hi_c, mid_c, sh_c = W[5], W[5], W[3], W[2]
        else:
            top_c, hi_c, mid_c, sh_c = W[4], W[5], W[2], W[1]

        # Top 3/4 bevel plane (2 rows inside top outline)
        fill_rect(img, x0 + 1, y0 + 1, x1 - 1, y0 + 2, top_c)
        px(img, x0 + 1, y0 + 1, hi_c)
        # Front face of tooth
        if y0 + 3 <= y1 - 1:
            fill_rect(img, x0 + 1, y0 + 3, x1 - 1, y1 - 1, mid_c)
            hline(img, x0 + 1, x1 - 1, y0 + 3, top_c)
            vline(img, x1 - 1, y0 + 2, y1 - 1, sh_c)

    # Five distinct square teeth with guaranteed transparent gullets between them:
    # 1. Far-left square tooth (y=10..14, row y=9 kept transparent!)
    draw_tooth(2, 10, 6, 14, "left")
    fill_rect(img, 6, 11, 7, 13, W[4])
    hline(img, 3, 6, 11, W[5])

    # 2. Upper-left square tooth (x=6..10, y=3..8)
    draw_tooth(6, 3, 10, 8, "up_left")
    fill_rect(img, 7, 7, 9, 8, W[4])

    # 3. Top-center square tooth (x=13..18, y=1..6)
    draw_tooth(13, 1, 18, 6, "center")
    fill_rect(img, 14, 6, 17, 7, W[3])
    hline(img, 14, 17, 4, W[5])

    # 4. Upper-right square tooth (x=21..25, y=3..8)
    draw_tooth(21, 3, 25, 8, "up_right")
    fill_rect(img, 22, 7, 24, 8, W[3])

    # 5. Far-right square tooth (x=25..29, y=10..14, row y=9 kept transparent!)
    draw_tooth(25, 10, 29, 14, "right")
    fill_rect(img, 24, 11, 25, 13, W[2])
    hline(img, 25, 28, 11, W[4])

    # Inner gear carved recess & iron cog hub above cushion
    fill_rect(img, 10, 11, 21, 15, W[1])
    hline(img, 11, 20, 10, W[0])
    # Carved inner rim bevel highlight
    hline(img, 11, 20, 9, W[2])
    # Steel central gear hub
    fill_rect(img, 12, 10, 19, 14, S[0])
    fill_rect(img, 13, 11, 18, 14, S[2])
    hline(img, 13, 17, 11, S[4])
    px(img, 14, 12, S[6])
    px(img, 17, 12, S[5])

    # 3. Dark red seat cushion (3/4 top surface y=14..19 + front roll y=20..21)
    fill_rect(img, 7, 13, 24, 22, M[0])
    # Plump top plane of cushion (y=14..19)
    fill_rect(img, 8, 14, 23, 19, M[3])
    hline(img, 8, 23, 14, M[2])  # slight backrest contact shade
    fill_rect(img, 9, 15, 17, 18, M[4])
    fill_rect(img, 9, 15, 13, 16, M[5])  # top-left cushion highlight
    vline(img, 22, 15, 19, M[2])
    vline(img, 23, 15, 19, M[1])
    # Tufted dwarven upholstery dimples
    px(img, 12, 17, M[1])
    px(img, 13, 17, M[5])
    px(img, 19, 17, M[1])
    px(img, 20, 17, R[3])
    # Front vertical cushion edge/welt (y=20..21)
    hline(img, 8, 19, 19, M[4])
    hline(img, 8, 17, 20, M[2])
    hline(img, 18, 23, 20, M[1])
    hline(img, 8, 23, 21, M[1])
    hline(img, 17, 23, 21, M[0])

    # 4. Squat oak side armrests & front seat apron
    # Left squat oak armrest (3/4 top plane y=14..18, front face y=19..22)
    fill_rect(img, 4, 13, 8, 22, W[0])
    fill_rect(img, 5, 14, 7, 18, W[5])
    vline(img, 5, 14, 17, W[6])
    px(img, 5, 14, C[5])
    hline(img, 5, 7, 18, W[6])
    fill_rect(img, 5, 19, 7, 21, W[3])
    vline(img, 5, 19, 21, W[4])

    # Right squat oak armrest (3/4 top plane y=14..18, front face y=19..22)
    fill_rect(img, 23, 13, 27, 22, W[0])
    fill_rect(img, 24, 14, 26, 18, W[4])
    vline(img, 26, 14, 18, W[3])
    hline(img, 24, 26, 18, W[5])
    fill_rect(img, 24, 19, 26, 21, W[2])
    vline(img, 26, 19, 21, W[1])

    # Heavy oak front apron rail beneath cushion
    fill_rect(img, 5, 22, 26, 24, W[0])
    hline(img, 11, 20, 22, W[3])
    hline(img, 11, 16, 23, W[2])
    hline(img, 17, 20, 23, W[1])
    # Subtle wood grain flecks
    for _ in range(3):
        gx = rng.randint(12, 19)
        px(img, gx, 23, W[3] if gx < 16 else W[2])

    # 5. Two broad iron front legs (forged dwarven steel brackets & flared feet)
    # Left broad iron leg (x=4..11, y=21..29)
    fill_rect(img, 5, 21, 10, 27, S[0])
    fill_rect(img, 4, 27, 11, 29, S[0])
    # Inner steel shading
    fill_rect(img, 6, 22, 9, 27, S[3])
    vline(img, 6, 22, 27, S[5])
    vline(img, 7, 22, 26, S[4])
    vline(img, 9, 22, 27, S[2])
    # Flared iron foot top bevel & front
    hline(img, 5, 10, 27, S[4])
    px(img, 5, 27, S[6])
    px(img, 6, 27, S[5])
    hline(img, 5, 8, 28, S[3])
    hline(img, 9, 10, 28, S[1])
    # Forged rivet on upper leg bracket
    px(img, 8, 23, S[6])
    px(img, 8, 24, S[1])

    # Right broad iron leg (x=20..27, y=21..29)
    fill_rect(img, 21, 21, 26, 27, S[0])
    fill_rect(img, 20, 27, 27, 29, S[0])
    fill_rect(img, 22, 22, 25, 27, S[2])
    vline(img, 22, 22, 27, S[4])
    vline(img, 23, 22, 26, S[3])
    vline(img, 25, 22, 27, S[1])
    # Flared iron foot top bevel & front
    hline(img, 21, 26, 27, S[3])
    px(img, 21, 27, S[5])
    px(img, 22, 27, S[4])
    hline(img, 21, 23, 28, S[2])
    hline(img, 24, 26, 28, S[1])
    # Forged rivet
    px(img, 23, 23, S[5])
    px(img, 23, 24, S[1])

    return img


def draw_anvil_dining_table() -> Image.Image:
    """fa-dwarven-anvil-dining-table (48x32):
    Thick octagonal oak tabletop on two steel anvil pedestals with tapered horns
    projecting in opposite directions beneath the ends.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(202)

    W = RAMP["wood"]
    C = RAMP["cedar"]
    FW = RAMP["floorwood"]
    S = RAMP["steel"]
    P = RAMP["pavement"]
    INK = RAMP["ink"]

    # 1. Opaque floor contact shadow beneath the two anvil pedestals
    hline(img, 7, 21, 28, P[1])
    hline(img, 26, 40, 28, P[1])
    hline(img, 6, 22, 29, P[1])
    hline(img, 25, 41, 29, P[1])
    hline(img, 7, 21, 30, P[1])
    hline(img, 26, 40, 30, P[1])
    hline(img, 18, 29, 27, P[1])
    hline(img, 8, 20, 29, P[0])
    hline(img, 27, 39, 29, P[0])
    hline(img, 8, 12, 30, INK[0])
    hline(img, 16, 20, 30, INK[0])
    hline(img, 27, 31, 30, INK[0])
    hline(img, 35, 39, 30, INK[0])

    # 2. Central forged iron stretcher tie-beam deep under tabletop
    fill_rect(img, 19, 20, 28, 23, S[0])
    hline(img, 20, 27, 21, S[2])
    hline(img, 20, 27, 22, S[1])
    px(img, 22, 21, S[3])
    px(img, 25, 21, S[3])

    # 3. Left Steel Anvil Pedestal (centered ~x=14, tapered horn projecting LEFT x=1..9)
    # Tapered horn projecting left beneath left octagonal chamfer
    # x=8..9 root (y=16..22), x=6..7 (y=17..22), x=4..5 (y=18..21), x=2..3 (y=18..21), x=1 tip (y=19..20)
    fill_rect(img, 8, 16, 10, 22, S[0])
    fill_rect(img, 6, 17, 7, 22, S[0])
    fill_rect(img, 3, 18, 5, 21, S[0])
    fill_rect(img, 1, 19, 2, 20, S[0])
    # Horn lighting: bright top-plane ridge (top-left light!) + steel cylindrical roll
    px(img, 2, 19, S[5])
    hline(img, 3, 5, 19, S[6])
    hline(img, 3, 5, 20, S[2])
    hline(img, 6, 8, 18, S[6])
    hline(img, 6, 8, 19, S[4])
    hline(img, 6, 8, 20, S[3])
    hline(img, 6, 8, 21, S[1])
    px(img, 9, 18, S[5])
    px(img, 9, 19, S[4])
    px(img, 9, 20, S[2])
    px(img, 9, 21, S[1])

    # Left anvil body, waist & flared two-toed base (x=8..20, y=17..29)
    fill_rect(img, 10, 17, 19, 21, S[0])  # upper anvil block
    fill_rect(img, 11, 21, 18, 24, S[0])  # anvil waist
    fill_rect(img, 9, 25, 19, 26, S[0])   # sloped foot flare
    fill_rect(img, 8, 26, 20, 29, S[0])   # heavy anvil feet
    # Shade upper block (under-table cast shadow at y=18)
    hline(img, 11, 18, 18, S[1])
    hline(img, 10, 17, 19, S[4])
    px(img, 18, 19, S[2])
    hline(img, 10, 15, 20, S[4])
    hline(img, 16, 19, 20, S[2])
    # Shade waist
    for wy in range(21, 25):
        px(img, 12, wy, S[5] if wy > 21 else S[4])
        px(img, 13, wy, S[4])
        px(img, 14, wy, S[3])
        px(img, 15, wy, S[3])
        px(img, 16, wy, S[2])
        px(img, 17, wy, S[1])
    # Shade flared anvil base (3/4 top bevels at y=25..26!)
    hline(img, 10, 13, 25, S[5])
    px(img, 10, 25, S[6])
    hline(img, 14, 18, 25, S[3])
    hline(img, 9, 12, 26, S[6])
    hline(img, 13, 16, 26, S[4])
    hline(img, 17, 19, 26, S[3])
    hline(img, 9, 12, 27, S[4])
    hline(img, 13, 15, 27, S[2])
    hline(img, 16, 19, 27, S[3])
    hline(img, 9, 11, 28, S[3])
    hline(img, 17, 19, 28, S[2])
    # Arched recess between the two anvil toes
    fill_rect(img, 13, 28, 15, 29, INK[0])
    hline(img, 13, 15, 27, S[0])

    # 4. Right Steel Anvil Pedestal (centered ~x=33, tapered horn projecting RIGHT x=38..46)
    # Tapered horn projecting right beneath right octagonal chamfer
    fill_rect(img, 37, 16, 39, 22, S[0])
    fill_rect(img, 40, 17, 41, 22, S[0])
    fill_rect(img, 42, 18, 44, 21, S[0])
    fill_rect(img, 45, 19, 46, 20, S[0])
    # Horn lighting (overhead top ridge still bright steel, far right slightly cooler)
    px(img, 45, 19, S[4])
    hline(img, 42, 44, 19, S[5])
    hline(img, 42, 44, 20, S[1])
    hline(img, 39, 41, 18, S[5])
    hline(img, 39, 41, 19, S[3])
    hline(img, 39, 41, 20, S[2])
    hline(img, 39, 41, 21, S[1])
    px(img, 38, 18, S[4])
    px(img, 38, 19, S[3])
    px(img, 38, 20, S[2])
    px(img, 38, 21, S[1])

    # Right anvil body, waist & flared two-toed base (x=27..39, y=17..29)
    fill_rect(img, 28, 17, 37, 21, S[0])
    fill_rect(img, 29, 21, 36, 24, S[0])
    fill_rect(img, 28, 25, 38, 26, S[0])
    fill_rect(img, 27, 26, 39, 29, S[0])
    # Shade upper block
    hline(img, 29, 36, 18, S[1])
    hline(img, 28, 33, 19, S[3])
    hline(img, 34, 37, 19, S[2])
    hline(img, 28, 32, 20, S[3])
    hline(img, 33, 37, 20, S[2])
    # Shade waist
    for wy in range(21, 25):
        px(img, 30, wy, S[4] if wy > 21 else S[3])
        px(img, 31, wy, S[3])
        px(img, 32, wy, S[3])
        px(img, 33, wy, S[2])
        px(img, 34, wy, S[2])
        px(img, 35, wy, S[1])
    # Shade flared anvil base
    hline(img, 29, 32, 25, S[5])
    hline(img, 33, 37, 25, S[3])
    hline(img, 28, 31, 26, S[5])
    hline(img, 32, 35, 26, S[3])
    hline(img, 36, 38, 26, S[2])
    hline(img, 28, 30, 27, S[3])
    hline(img, 31, 34, 27, S[2])
    hline(img, 35, 38, 27, S[1])
    hline(img, 28, 30, 28, S[2])
    hline(img, 36, 38, 28, S[1])
    fill_rect(img, 32, 28, 34, 29, INK[0])
    hline(img, 32, 34, 27, S[0])

    # 5. Thick Octagonal Oak Tabletop (top plane y=2..13, 4px thick front facets y=10..17)
    # Exact octagon horizontal spans per row for the top surface y=2..13:
    top_spans = {
        2: (12, 35),
        3: (10, 37),
        4: (8, 39),
        5: (6, 41),
        6: (4, 43),
        7: (4, 43),
        8: (4, 43),
        9: (4, 43),
        10: (6, 41),
        11: (8, 39),
        12: (10, 37),
        13: (12, 35),
    }

    # First draw the 4px extruded thickness below the front edges (dy = 1..4)
    for ty in range(9, 14):
        xl, xr = top_spans[ty]
        for x in range(xl, xr + 1):
            for dy in range(1, 5):
                fy = ty + dy
                if dy == 4:
                    px(img, x, fy, W[0])
                elif x in (4, 43):
                    px(img, x, fy, W[0])
                elif x < 12:
                    # Front-left angled facet (lit warmly from top-left)
                    px(img, x, fy, W[5] if dy == 1 else (W[4] if dy == 2 else W[3]))
                elif x <= 35:
                    # Front-center flat facet
                    if x == 12:
                        px(img, x, fy, W[5] if dy < 3 else W[4])
                    elif x == 35:
                        px(img, x, fy, W[2])
                    else:
                        px(img, x, fy, W[4] if dy == 1 else (W[3] if dy == 2 else W[2]))
                else:
                    # Front-right angled facet (shaded away from top-left light)
                    px(img, x, fy, W[2] if dy <= 2 else W[1])

    # Re-enforce crisp outer side outlines of the thickness facets
    for x in (4, 5):
        px(img, x, 13, W[0])
    for x in (6, 7):
        px(img, x, 14, W[0])
    for x in (8, 9):
        px(img, x, 15, W[0])
    for x in (10, 11):
        px(img, x, 16, W[0])
    hline(img, 12, 35, 17, W[0])
    for x in (36, 37):
        px(img, x, 16, W[0])
    for x in (38, 39):
        px(img, x, 15, W[0])
    for x in (40, 41):
        px(img, x, 14, W[0])
    for x in (42, 43):
        px(img, x, 13, W[0])

    # Vertical plank end-grain seams & iron rivets along the thick slab front
    for sx in (18, 24, 30):
        vline(img, sx, 14, 16, W[2] if sx < 30 else W[1])
    for rx in (14, 33):
        px(img, rx, 15, S[5] if rx < 24 else S[4])

    # Now draw the clearly visible 3/4 top octagonal oak surface (y=2..13)
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            # Back/side outline check
            if y == 2 or x == xl or x == xr:
                if y >= 10 and (xl < x < xr):
                    pass
                elif y == 2 or x == 4 or x == 43 or (y <= 5 and (x <= xl + 1 or x >= xr - 1)):
                    px(img, x, y, W[0])
                    continue

            # Front lip highlight along front three top edges of the octagon
            is_front_lip = (
                (y == 13 and 12 <= x <= 35)
                or (y == 12 and (x in (10, 11) or x in (36, 37)))
                or (y == 11 and (x in (8, 9) or x in (38, 39)))
                or (y == 10 and (x in (6, 7) or x in (40, 41)))
                or (y == 9 and (x == 5 or x == 42))
            )
            if is_front_lip:
                if x < 12:
                    px(img, x, y, C[5])
                elif x <= 35:
                    px(img, x, y, W[6] if x < 28 else W[5])
                else:
                    px(img, x, y, W[4])
                continue

            # Top-left inner bevel highlight
            if y == 3 and 12 <= x <= 34:
                px(img, x, y, W[6] if x < 26 else W[5])
                continue
            if y <= 6 and x in (xl + 2, xl + 3):
                px(img, x, y, C[5] if y < 6 else W[6])
                continue

            # Oak plank fill with top-left to bottom-right subtle falloff
            base = W[5] if (x + y * 2 < 46) else W[4]
            if x > 36 and y > 7:
                base = W[3]
            px(img, x, y, base)

    # Plank seams & subtle grain across top plane
    hline(img, 9, 38, 5, W[3])
    hline(img, 6, 41, 8, W[3])
    hline(img, 9, 38, 11, W[3])
    # Plank highlight edges right below seams
    hline(img, 8, 28, 6, W[6])
    hline(img, 6, 25, 9, W[6])
    # Wood grain streaks and recessed iron anvil mounting bolts on tabletop
    for gx, gy, gc in (
        (14, 4, C[4]), (15, 4, C[4]), (22, 7, W[4]), (23, 7, W[4]),
        (29, 6, W[5]), (17, 10, W[6]), (31, 10, W[3]), (32, 10, W[3]),
        (20, 4, FW[4]), (26, 9, FW[3]),
    ):
        px(img, gx, gy, gc)

    # Recessed steel bolt pairs over left and right anvil pedestals
    for bx in (13, 16):
        px(img, bx, 7, S[2])
        px(img, bx + 1, 7, S[5])
    for bx in (31, 34):
        px(img, bx, 7, S[1])
        px(img, bx + 1, 7, S[4])

    # Ensure crisp wood[0] outline on back-chamfer steps
    for y in range(3, 6):
        xl, xr = top_spans[y]
        px(img, xl, y, W[0])
        px(img, xl + 1, y, W[0])
        px(img, xr, y, W[0])
        px(img, xr - 1, y, W[0])

    # Touch rng deterministically for subtle organic grain pixel
    _ = rng.randint(0, 1)

    return img


def draw_sample_cabinet() -> Image.Image:
    """fa-dwarven-sample-cabinet (32x48):
    Slate-blue cupboard with a three-peaked top, broad open middle shelf
    holding two copper tankards, above a pair of square lower drawers.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(303)

    T = RAMP["tile"]       # slate-blue ramp (7 shades: #1e2440 .. #b8c8d0)
    OR = RAMP["orange"]    # warm burnished copper ramp (#4a2028 .. #f6cc7c)
    BR = RAMP["brick"]     # deep copper darks/accents
    P = RAMP["pavement"]
    INK = RAMP["ink"]

    # 1. Soft opaque contact shadow under cabinet feet (y=45..46)
    hline(img, 3, 28, 45, P[1])
    hline(img, 2, 10, 46, P[1])
    hline(img, 21, 29, 46, P[1])
    hline(img, 9, 22, 44, P[0])
    hline(img, 9, 22, 45, INK[0])
    hline(img, 3, 9, 46, P[0])
    hline(img, 22, 28, 46, P[0])
    hline(img, 4, 8, 46, INK[0])
    hline(img, 23, 27, 46, INK[0])

    # 2. Main lower & middle slate-blue cabinet body (x=3..28, y=17..45)
    fill_rect(img, 3, 17, 28, 43, T[0])

    # Bracket feet at bottom corners (y=44..45)
    fill_rect(img, 3, 43, 8, 45, T[0])
    fill_rect(img, 4, 43, 7, 44, T[3])
    px(img, 4, 43, T[4])
    px(img, 7, 44, T[2])

    fill_rect(img, 23, 43, 28, 45, T[0])
    fill_rect(img, 24, 43, 27, 44, T[2])
    px(img, 24, 43, T[3])
    px(img, 27, 44, T[1])

    # Vertical outer stiles (pillars) x=3..5 and x=26..28
    vline(img, 4, 18, 42, T[4])
    vline(img, 5, 18, 42, T[3])
    vline(img, 26, 18, 42, T[3])
    vline(img, 27, 18, 42, T[2])

    # 3. Three-Peaked Top in strict 3/4 perspective (x=2..29, y=1..18)
    # Three back-to-front pitched gables:
    # Left peak at x=6 (y_back=3), valley x=10 (y_back=7),
    # Taller center peak at x=15..16 (y_back=1), valley x=21 (y_back=7),
    # Right peak at x=25 (y_back=3).
    y_back = {}
    for x in range(2, 11):
        y_back[x] = 3 + abs(x - 6)
    for x in range(11, 16):
        y_back[x] = 1 + (15 - x)
    for x in range(16, 21):
        y_back[x] = 1 + (x - 16)
    y_back[10] = 7
    y_back[21] = 7
    for x in range(22, 30):
        y_back[x] = 3 + abs(x - 25)

    roof_depth = 10  # 3/4 top plane depth (y_back .. y_back + 10 -> ~32% of sprite height!)

    for x in range(2, 30):
        yb = y_back[x]
        yf = yb + roof_depth  # front cornice gable peak line (y=11..17)

        # Draw 3/4 top pitched roof surface from yb to yf
        for y in range(yb, yf + 1):
            if x in (2, 29) or y == yb:
                px(img, x, y, T[0])
                continue

            # Determine roof slope shading (top-left light!)
            if x < 6:
                col = T[5] if (y - yb) % 4 != 2 else T[4]
                if y == yb + 1:
                    col = T[6]
            elif x == 6:
                col = T[6]  # left ridge crest highlight
            elif x < 10:
                col = T[3] if x < 9 else T[2]
            elif x == 10:
                col = T[1]  # left valley crease
            elif x < 15:
                col = T[5] if (y - yb) % 4 != 2 else T[4]
                if y == yb + 1 or x == 14:
                    col = T[6]
            elif x in (15, 16):
                col = T[6] if x == 15 else T[5]  # center ridge crest
            elif x < 21:
                col = T[3] if x < 19 else T[2]
            elif x == 21:
                col = T[1]  # right valley crease
            elif x < 25:
                col = T[4] if (y - yb) % 4 != 2 else T[3]
                if x == 24:
                    col = T[5]
            elif x == 25:
                col = T[5]  # right ridge crest
            else:
                col = T[2] if x < 28 else T[1]

            px(img, x, y, col)

        # Draw sculpted front triple-peaked cornice face below yf down to y=18
        for y in range(yf, 19):
            if x in (2, 29) or y == 18:
                px(img, x, y, T[0])
            elif y == yf:
                # Bright front gable trim molding
                if x <= 6 or (11 <= x <= 16) or (22 <= x <= 25):
                    px(img, x, y, T[6] if x < 17 else T[5])
                else:
                    px(img, x, y, T[4] if x < 22 else T[3])
            elif y == yf + 1:
                px(img, x, y, T[0])  # crisp recessed molding line under gable eaves
            else:
                # Vertical front pediment face of each peak
                if x < 10:
                    px(img, x, y, T[4] if x <= 6 else T[3])
                elif x == 10 or x == 21:
                    px(img, x, y, T[2])
                elif x < 21:
                    px(img, x, y, T[4] if x <= 15 else T[3])
                else:
                    px(img, x, y, T[3] if x <= 25 else T[2])

    # Small carved dwarven keystone accents inside the 3 front gable peaks
    px(img, 15, 14, T[5])
    px(img, 16, 14, T[5])
    px(img, 15, 15, OR[3])
    px(img, 16, 15, OR[2])
    px(img, 6, 16, T[5])
    px(img, 25, 16, T[4])

    # 4. Broad Open Middle Shelf (x=6..25, y=19..30)
    # Recessed back wall (y=19..25)
    fill_rect(img, 6, 19, 25, 25, T[1])
    hline(img, 6, 25, 19, T[0])  # cornice overhang shadow
    hline(img, 6, 14, 20, T[0])
    vline(img, 6, 19, 26, T[0])  # left pillar cast shadow inside shelf
    vline(img, 7, 20, 25, T[0])
    # Subtle vertical tongue-and-groove slate backboards
    for bx in (11, 16, 21):
        vline(img, bx, 20, 25, T[0])
    # Right inner side wall visible in 3/4 perspective
    vline(img, 24, 20, 25, T[2])
    vline(img, 25, 20, 26, T[2])

    # Visible 3/4 horizontal interior shelf floor (y=26..29)
    hline(img, 6, 25, 25, T[0])  # back corner crease
    fill_rect(img, 6, 26, 25, 29, T[3])
    hline(img, 7, 23, 28, T[4])
    hline(img, 6, 25, 29, T[4])
    vline(img, 6, 26, 28, T[2])

    # Shelf front rail (y=30..31)
    hline(img, 4, 21, 30, T[5])
    hline(img, 22, 27, 30, T[4])
    hline(img, 4, 27, 31, T[0])

    # 5. Two Copper Tankards standing on the open middle shelf
    def draw_copper_tankard(bx: int, handle_side: str) -> None:
        # Contact shadow on shelf floor
        hline(img, bx, bx + 5, 29, T[1])
        if handle_side == "left":
            px(img, bx - 1, 29, T[2])
        else:
            px(img, bx + 6, 29, T[1])

        # Mug cylindrical body (6px wide: bx..bx+5, y=20..28)
        fill_rect(img, bx, 21, bx + 5, 28, OR[0])
        hline(img, bx + 1, bx + 4, 20, OR[0])

        # 3/4 elliptical top opening (dark hollow + bright front copper lip)
        hline(img, bx + 1, bx + 4, 21, BR[0])
        px(img, bx + 1, 21, OR[1])
        hline(img, bx + 1, bx + 4, 22, OR[4])
        px(img, bx + 1, 22, OR[5])

        # Vertical cylindrical copper shading (bx+1 .. bx+4)
        for ty in range(23, 28):
            px(img, bx + 1, ty, OR[4])
            px(img, bx + 2, ty, OR[3])
            px(img, bx + 3, ty, OR[2])
            px(img, bx + 4, ty, OR[1])

        # Raised dwarven copper bands at y=23 and y=26
        px(img, bx + 1, 23, OR[5])
        px(img, bx + 2, 23, OR[4])
        px(img, bx + 3, 23, OR[3])
        px(img, bx + 1, 26, OR[5])
        px(img, bx + 2, 26, OR[4])
        px(img, bx + 3, 26, OR[3])

        # C-shaped copper handle with visible open loop pixel
        if handle_side == "left":
            px(img, bx - 1, 22, OR[0])
            px(img, bx - 1, 23, OR[4])
            vline(img, bx - 2, 23, 26, OR[0])
            vline(img, bx - 1, 24, 25, T[1])  # open handle hole!
            px(img, bx - 2, 24, OR[4])
            px(img, bx - 2, 25, OR[3])
            px(img, bx - 1, 26, OR[2])
            px(img, bx - 1, 27, OR[0])
        else:
            px(img, bx + 6, 22, OR[0])
            px(img, bx + 6, 23, OR[3])
            vline(img, bx + 7, 23, 26, OR[0])
            vline(img, bx + 6, 24, 25, T[1])  # open handle hole!
            px(img, bx + 7, 24, OR[3])
            px(img, bx + 7, 25, OR[2])
            px(img, bx + 6, 26, OR[1])
            px(img, bx + 6, 27, OR[0])

    # Left tankard at x=8..13 (handle on left x=6..7), Right tankard at x=18..23 (handle on right x=24..25)
    draw_copper_tankard(8, "left")
    draw_copper_tankard(18, "right")

    # 6. Pair of Square Lower Drawers (two symmetrical 10x10 square drawers at y=33..42)
    # Center vertical frame divider x=15..16, horizontal top rail y=32, bottom molding y=43
    hline(img, 4, 27, 32, T[3])
    px(img, 4, 32, T[4])
    vline(img, 15, 32, 42, T[3])
    vline(img, 16, 32, 42, T[2])
    hline(img, 4, 20, 43, T[4])
    hline(img, 21, 27, 43, T[3])

    def draw_square_drawer(dx: int, dy: int, is_left: bool) -> None:
        # 10x10 square drawer: dark seam outline + 8x8 beveled slate front + copper pull
        fill_rect(img, dx, dy, dx + 9, dy + 9, T[0])
        base_c = T[3] if is_left else T[2]
        hi_c = T[5] if is_left else T[4]
        mid_hi = T[4] if is_left else T[3]
        sh_c = T[1]

        fill_rect(img, dx + 1, dy + 1, dx + 8, dy + 8, base_c)
        # Top and left lit bevels
        hline(img, dx + 1, dx + 8, dy + 1, hi_c)
        vline(img, dx + 1, dy + 1, dy + 8, hi_c)
        # Bottom and right shaded bevels
        hline(img, dx + 1, dx + 8, dy + 8, sh_c)
        vline(img, dx + 8, dy + 2, dy + 8, sh_c)
        # Subtle top-left corner highlight & texture
        px(img, dx + 2, dy + 2, mid_hi)
        px(img, dx + 3, dy + 2, mid_hi)

        # Centered copper square escutcheon & ring pull (2x2 + drop shadow)
        px(img, dx + 4, dy + 4, OR[5] if is_left else OR[4])
        px(img, dx + 5, dy + 4, OR[3])
        px(img, dx + 4, dy + 5, OR[3])
        px(img, dx + 5, dy + 5, OR[1])
        hline(img, dx + 4, dx + 5, dy + 6, T[1] if is_left else T[0])

    # Left square drawer (x=5..14, y=33..42) and Right square drawer (x=17..26, y=33..42)
    draw_square_drawer(5, 33, True)
    draw_square_drawer(17, 33, False)

    # Deterministic subtle slate grain flecks on outer pillars
    for _ in range(3):
        ry = rng.randint(20, 40)
        px(img, 4, ry, T[5])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-cog-back-chair", (32, 32), draw_cog_back_chair()),
        ("fa-dwarven-anvil-dining-table", (48, 32), draw_anvil_dining_table()),
        ("fa-dwarven-sample-cabinet", (32, 48), draw_sample_cabinet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()