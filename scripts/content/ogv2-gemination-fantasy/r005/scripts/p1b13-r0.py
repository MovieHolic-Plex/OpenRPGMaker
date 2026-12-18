import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

PALETTE_RAW = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, c):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def rect(img, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, c)


def validate_and_save(img, out_dir, name, expected_size):
    if img.size != expected_size:
        raise ValueError(
            f"{name} size mismatch: {img.size} != {expected_size}"
        )
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name} non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name} invalid RGB {(r,g,b)} at ({x},{y})"
                )
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, f"{name}.png"))


def draw_barrelhead_dartboard():
    """32x32 px: Round straw dartboard on two short splayed feet,
    alternating red and charcoal wedges from a broad cream bullseye, 3/4 view."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = P["straw"]
    red = P["red"]
    kuro = P["kuro"]
    cream = P["cream"]
    wood = P["wood"]
    steel = P["steel"]
    shadow = P["asphalt"][0]

    # Contact shadow under feet and lower rim
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 11.0
            dy = (y - 28.5) / 2.2
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, shadow)

    # Back/top thickness of round straw board (3/4 top-down top bevel/cylinder depth)
    # Front face center is around (15.5, 16.0), radius rx=12.5, ry=11.5
    # Back cylinder shifted up-left by (0, -3) to show thick straw barrelhead top edge
    cx, cy_front = 15.5, 16.2
    rx, ry = 12.2, 11.2

    # Draw thick top/side cylinder body (y offset from -3 to 0)
    for dy_off in [-3, -2, -1]:
        cy = cy_front + dy_off
        for y in range(1, 30):
            for x in range(1, 31):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    # Top rim outline & straw bundle texture
                    if d2 >= 0.84 or y <= 3:
                        put(img, x, y, straw[0])
                    else:
                        # Shade top edge bright on top-left, darker on right
                        if x < 12:
                            c = straw[5] if (x + y) % 3 != 0 else straw[4]
                        elif x < 20:
                            c = straw[4] if (x + y) % 2 == 0 else straw[3]
                        else:
                            c = straw[2] if (x + y) % 2 == 0 else straw[1]
                        put(img, x, y, c)

    # Bound iron/wood hoop texture lines along top thickness edge
    for x in range(8, 24):
        for y in range(2, 6):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) != straw[0]:
                if x in (10, 15, 20):
                    put(img, x, y, wood[1])

    # Splayed wooden feet at bottom-left and bottom-right
    # Left foot: splayed outward to bottom-left (x: 5..11, y: 24..30)
    left_foot = [
        (6, 29), (7, 29), (8, 29), (9, 29),
        (6, 28), (7, 28), (8, 28), (9, 28), (10, 28),
        (7, 27), (8, 27), (9, 27), (10, 27), (11, 27),
        (8, 26), (9, 26), (10, 26), (11, 26),
        (9, 25), (10, 25), (11, 25)
    ]
    for (fx, fy) in left_foot:
        if fx in (6, 11) or fy == 29 or (fx == 7 and fy == 27):
            put(img, fx, fy, wood[0])
        elif fx <= 8:
            put(img, fx, fy, wood[5])
        elif fx == 9:
            put(img, fx, fy, wood[4])
        else:
            put(img, fx, fy, wood[2])

    # Right foot: splayed outward to bottom-right (x: 20..26, y: 24..30)
    right_foot = [
        (22, 29), (23, 29), (24, 29), (25, 29),
        (21, 28), (22, 28), (23, 28), (24, 28), (25, 28),
        (20, 27), (21, 27), (22, 27), (23, 27), (24, 27),
        (20, 26), (21, 26), (22, 26), (23, 26),
        (20, 25), (21, 25), (22, 25)
    ]
    for (fx, fy) in right_foot:
        if fx in (20, 25) or fy == 29 or (fx == 24 and fy == 27):
            put(img, fx, fy, wood[0])
        elif fx <= 22:
            put(img, fx, fy, wood[4])
        elif fx == 23:
            put(img, fx, fy, wood[3])
        else:
            put(img, fx, fy, wood[1])

    # Front face of the dartboard (centered at cx=15.5, cy_front=16.5)
    for y in range(4, 29):
        for x in range(2, 30):
            nx = (x - cx) / rx
            ny = (y - cy_front) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                d = math.sqrt(d2)
                # Lighting factor from top-left (-0.7, -0.7)
                light = (-nx * 0.65 - ny * 0.75)

                if d >= 0.90:
                    # Outer dark outline of front straw rim (bottom/right thicker dark)
                    if ny > 0.2 or nx > 0.3:
                        put(img, x, y, straw[0])
                    else:
                        put(img, x, y, straw[1])
                elif d >= 0.74:
                    # Braided straw outer ring border
                    grain = ((x * 3 + y * 5) % 4 == 0)
                    if light > 0.25:
                        c = straw[5] if not grain else straw[4]
                    elif light > -0.15:
                        c = straw[4] if not grain else straw[3]
                    else:
                        c = straw[2] if not grain else straw[1]
                    put(img, x, y, c)
                elif d >= 0.68:
                    # Thin wire / divider ring around wedge field
                    put(img, x, y, straw[1] if light > 0 else straw[0])
                elif d >= 0.31:
                    # Alternating red and charcoal (kuro) wedges (8 wedges = 45 deg each)
                    angle = math.atan2(ny, nx)
                    wedge_idx = int(math.floor((angle + math.pi) / (math.pi / 4.0))) % 8
                    # Double ring accent near outer edge of wedges
                    is_inner_ring = (0.48 <= d <= 0.54)
                    if wedge_idx % 2 == 0:
                        # Red wedge
                        if light > 0.2:
                            c = red[4] if not is_inner_ring else red[5]
                        elif light > -0.2:
                            c = red[3] if not is_inner_ring else red[4]
                        else:
                            c = red[2] if not is_inner_ring else red[1]
                    else:
                        # Charcoal wedge (kuro ramp)
                        if light > 0.2:
                            c = kuro[3] if not is_inner_ring else kuro[4]
                        elif light > -0.2:
                            c = kuro[2] if not is_inner_ring else kuro[3]
                        else:
                            c = kuro[1] if not is_inner_ring else kuro[0]
                    put(img, x, y, c)
                elif d >= 0.25:
                    # Bullseye outer border ring (dark cream / crimson ring)
                    put(img, x, y, cream[1] if light < 0 else cream[2])
                else:
                    # Broad cream bullseye
                    if d <= 0.10:
                        # Center tiny red dot inside broad cream bullseye
                        put(img, x, y, red[3] if light > 0 else red[1])
                    else:
                        if light > 0.15:
                            put(img, x, y, cream[6])
                        elif light > -0.2:
                            put(img, x, y, cream[5])
                        else:
                            put(img, x, y, cream[4])

    # Re-enforce clean outer silhouette outline with straw[0] on the board cylinder
    for y in range(1, 28):
        for x in range(2, 30):
            if img.getpixel((x, y))[3] == 255 and y < 25:
                # Check 4-neighbors for transparency
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < 32 and 0 <= ny < 32) or img.getpixel((nx, ny))[3] == 0:
                        put(img, x, y, straw[0])
                        break

    # Add a small steel/feathered dart stuck near top-right of bullseye for extra readability
    put(img, 17, 15, steel[1])
    put(img, 18, 14, steel[5])
    put(img, 19, 13, cream[6])
    put(img, 20, 12, cream[5])

    return img


def draw_bootjack_stool():
    """16x16 px: Squat russet stool on three outward-kicked legs,
    deep U-shaped heel notch cut through the front of its thick saddle seat."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    # Russet wood/leather ramps: brick / aka / floorwood / darkwood
    russet = P["aka"]
    wood = P["wood"]
    shadow = P["asphalt"][0]

    # Contact shadow under 3 legs (y=13..15)
    for x in range(2, 14):
        put(img, x, 14, shadow)
    for x in range(3, 13):
        put(img, x, 13, shadow)

    # Three outward-kicked legs:
    # 1. Back-center/top-left leg peeking under seat (x=6..8, y=9..12)
    for y, x in [(10, 7), (11, 7), (12, 6), (12, 7)]:
        put(img, x, y, wood[0] if x == 6 or y == 12 else wood[2])

    # 2. Front-left outward-kicked leg (slants down-left from (4,9) to (1,14))
    left_leg = [
        (3, 9, wood[0]), (4, 9, wood[4]), (5, 9, wood[0]),
        (2, 10, wood[0]), (3, 10, wood[5]), (4, 10, wood[3]), (5, 10, wood[0]),
        (2, 11, wood[0]), (3, 11, wood[4]), (4, 11, wood[2]), (5, 11, wood[0]),
        (1, 12, wood[0]), (2, 12, wood[4]), (3, 12, wood[2]), (4, 12, wood[0]),
        (1, 13, wood[0]), (2, 13, wood[3]), (3, 13, wood[0]),
        (1, 14, wood[0]), (2, 14, wood[0]),
    ]
    for x, y, c in left_leg:
        put(img, x, y, c)

    # 3. Front-right outward-kicked leg (slants down-right from (11,9) to (14,14))
    right_leg = [
        (10, 9, wood[0]), (11, 9, wood[3]), (12, 9, wood[0]),
        (10, 10, wood[0]), (11, 10, wood[4]), (12, 10, wood[2]), (13, 10, wood[0]),
        (10, 11, wood[0]), (11, 11, wood[3]), (12, 11, wood[1]), (13, 11, wood[0]),
        (11, 12, wood[0]), (12, 12, wood[3]), (13, 12, wood[1]), (14, 12, wood[0]),
        (12, 13, wood[0]), (13, 13, wood[2]), (14, 13, wood[0]),
        (13, 14, wood[0]), (14, 14, wood[0]),
    ]
    for x, y, c in right_leg:
        put(img, x, y, c)

    # Thick saddle seat in 3/4 top-down view (y=1..10, x=1..14)
    # Deep U-shaped heel notch cut right through the front-center of the seat (x=6..9, y=4..10)
    # Top plane of seat: y=1..6, Front thick face of seat: y=7..9 (split into left & right prongs around notch)

    # Back top outline of saddle seat (y=1)
    for x in range(3, 13):
        put(img, x, 1, russet[0])

    # Row y=2: curved saddle back rim (lit from top-left)
    put(img, 2, 2, russet[0])
    for x in range(3, 7):
        put(img, x, 2, russet[6])
    for x in range(7, 11):
        put(img, x, 2, russet[5])
    put(img, 11, 2, russet[4])
    put(img, 12, 2, russet[3])
    put(img, 13, 2, russet[0])

    # Row y=3: broad top plane above the U-notch apex
    put(img, 1, 3, russet[0])
    put(img, 2, 3, russet[6])
    put(img, 3, 3, russet[6])
    put(img, 4, 3, russet[5])
    put(img, 5, 3, russet[5])
    # Top inner rim of the U-notch starts curving at y=3..4
    put(img, 6, 3, russet[4])
    put(img, 7, 3, russet[3])
    put(img, 8, 3, russet[3])
    put(img, 9, 3, russet[4])
    put(img, 10, 3, russet[4])
    put(img, 11, 3, russet[4])
    put(img, 12, 3, russet[3])
    put(img, 13, 3, russet[2])
    put(img, 14, 3, russet[0])

    # Row y=4: apex of deep U-notch (inner wall showing vertical thickness at y=4,5)
    put(img, 1, 4, russet[0])
    put(img, 2, 4, russet[6])
    put(img, 3, 4, russet[5])
    put(img, 4, 4, russet[5])
    put(img, 5, 4, russet[2])  # left edge of U-notch
    put(img, 6, 4, russet[0])  # inner back wall outline of U-notch
    put(img, 7, 4, russet[0])
    put(img, 8, 4, russet[0])
    put(img, 9, 4, russet[0])
    put(img, 10, 4, russet[3])  # right edge of U-notch
    put(img, 11, 4, russet[4])
    put(img, 12, 4, russet[3])
    put(img, 13, 4, russet[2])
    put(img, 14, 4, russet[0])

    # Row y=5: inner back wall thickness of U-notch (x=7,8) + left & right seat lobes
    put(img, 1, 5, russet[0])
    put(img, 2, 5, russet[5])
    put(img, 3, 5, russet[5])
    put(img, 4, 5, russet[4])
    put(img, 5, 5, russet[0])  # left inner wall outline
    put(img, 6, 5, russet[1])  # inner wall thickness
    put(img, 7, 5, russet[1])  # inner back wall bottom
    put(img, 8, 5, russet[1])
    put(img, 9, 5, russet[2])  # right inner wall lit face
    put(img, 10, 5, russet[0])
    put(img, 11, 5, russet[4])
    put(img, 12, 5, russet[3])
    put(img, 13, 5, russet[2])
    put(img, 14, 5, russet[0])

    # Row y=6: front bevel of left and right prongs separated by open U-notch (x=6..9 is open gap)
    put(img, 1, 6, russet[0])
    put(img, 2, 6, russet[6])  # front bevel highlight left prong
    put(img, 3, 6, russet[6])
    put(img, 4, 6, russet[5])
    put(img, 5, 6, russet[0])  # notch left wall
    # x=6, 7, 8 are open U-notch (show dark inner thickness or transparent)
    put(img, 6, 6, russet[0])
    # x=7, 8 open through to floor/back leg
    put(img, 9, 6, russet[3])  # inner face of right prong (facing top-left light!)
    put(img, 10, 6, russet[5])  # front bevel highlight right prong
    put(img, 11, 6, russet[5])
    put(img, 12, 6, russet[4])
    put(img, 13, 6, russet[2])
    put(img, 14, 6, russet[0])

    # Row y=7: thick front vertical face of left prong (x=1..5) and right prong (x=9..14)
    put(img, 1, 7, russet[0])
    put(img, 2, 7, russet[4])
    put(img, 3, 7, russet[3])
    put(img, 4, 7, russet[3])
    put(img, 5, 7, russet[1])
    put(img, 6, 7, russet[0])
    # x=7, 8 open U-notch gap!
    put(img, 9, 7, russet[0])
    put(img, 10, 7, russet[3])
    put(img, 11, 7, russet[3])
    put(img, 12, 7, russet[2])
    put(img, 13, 7, russet[1])
    put(img, 14, 7, russet[0])

    # Row y=8: lower thick front face of left & right prongs around U-notch
    put(img, 1, 8, russet[0])
    put(img, 2, 8, russet[2])
    put(img, 3, 8, russet[2])
    put(img, 4, 8, russet[1])
    put(img, 5, 8, russet[0])
    # x=6, 7, 8, 9 open U-notch gap!
    put(img, 10, 8, russet[0])
    put(img, 11, 8, russet[2])
    put(img, 12, 8, russet[1])
    put(img, 13, 8, russet[1])
    put(img, 14, 8, russet[0])

    # Row y=9: bottom outline of the two front prongs
    for x in range(2, 5):
        put(img, x, 9, russet[0])
    for x in range(11, 14):
        put(img, x, 9, russet[0])

    return img


def draw_accordion_case():
    """32x16 px: Partly extended concertina resting in a shallow open case,
    red pleated bellows stretched between chunky ebony ends above the tan leather front lip."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    # Ramps:
    # Tan leather case: cedar / floorwood (warm tan leather)
    tan = P["cedar"]
    # Case dark interior lining: ink / darkwood
    lining = P["darkwood"]
    # Chunky ebony ends: kuro / asphalt
    ebony = P["kuro"]
    # Red pleated bellows: red + cream/gold trim
    red = P["red"]
    steel = P["steel"]
    brass = P["yellow"]
    shadow = P["asphalt"][0]

    # 1. Contact shadow beneath the shallow open case (y=14..15, x=1..30)
    for x in range(2, 30):
        put(img, x, 15, shadow)
    for x in range(1, 31):
        put(img, x, 14, shadow)

    # 2. Shallow open tan leather case tray (x=1..30, y=4..14)
    # Back/top rim of open tray (y=4..6)
    for x in range(2, 30):
        put(img, x, 4, tan[0])
    for x in range(1, 31):
        if x in (1, 30):
            put(img, x, 5, tan[0])
        else:
            put(img, x, 5, tan[5] if x < 16 else tan[4])

    # Interior dark velvet/wood bed of the shallow case (y=6..9, x=2..29)
    for y in range(6, 10):
        put(img, 1, y, tan[0])
        put(img, 2, y, tan[5] if y < 8 else tan[4])  # left leather wall top
        for x in range(3, 29):
            put(img, x, y, lining[1] if y == 6 else lining[0])
        put(img, 29, y, tan[3])  # right leather wall top
        put(img, 30, y, tan[0])

    # 3. Concertina resting inside the case (x=4..27, y=1..11)
    # Stretched between left chunky ebony end (x=4..9) and right chunky ebony end (x=22..27)
    # Red pleated bellows in the middle (x=10..21, y=2..10)

    # --- Left Chunky Ebony End (x=4..9, y=1..10) ---
    # Hexagonal/octagonal chunky concertina end box in 3/4 view:
    # Top plane: y=1..4, Front/side faces: y=5..10
    for x in range(5, 9):
        put(img, x, 1, ebony[0])
    # y=2..4: top plane of left ebony end
    for y in range(2, 5):
        put(img, 4, y, ebony[0])
        for x in range(5, 9):
            if y == 2:
                put(img, x, y, ebony[4] if x < 8 else ebony[3])
            elif y == 3:
                put(img, x, y, ebony[3] if x < 8 else ebony[2])
            else:
                put(img, x, y, ebony[5] if x < 8 else ebony[4])  # front edge highlight of top plane
        put(img, 9, y, ebony[0])

    # y=5..10: front face of left chunky ebony end + hand strap & silver buttons
    for y in range(5, 11):
        put(img, 4, y, ebony[0])
        for x in range(5, 9):
            if y == 10:
                put(img, x, y, ebony[0])
            else:
                # Shading on front ebony face
                c = ebony[2] if x < 7 else ebony[1]
                put(img, x, y, c)
        put(img, 9, y, ebony[0])
    # Silver/pearl buttons & leather strap on left ebony end
    put(img, 5, 6, steel[5])
    put(img, 5, 8, steel[4])
    put(img, 7, 6, steel[6])
    put(img, 7, 8, steel[5])
    # Fretwork highlight on right inner edge of left block
    for y in range(3, 9):
        put(img, 8, y, ebony[3] if y < 6 else ebony[2])

    # --- Red Pleated Bellows (x=10..21, y=2..10) ---
    # 4 distinct accordion pleats (each 3px wide: ridge highlight, lit slope, shadowed valley)
    # Pleat columns: x=10..21 (12 columns -> 4 pleats of 3px each: [10,11,12], [13,14,15], [16,17,18], [19,20,21])
    for x in range(10, 22):
        pleat_phase = (x - 10) % 3  # 0: left lit slope, 1: bright top ridge/fold, 2: dark right valley
        # Top zigzag contour: ridges sit at y=2, valleys dip to y=3
        y_top = 2 if pleat_phase == 1 else 3
        put(img, x, y_top - 1, red[0])  # dark red outline along zigzag top

        for y in range(y_top, 11):
            if y == 10:
                put(img, x, y, red[0])
                continue
            # Top plane of bellows (y = y_top .. y_top+2) vs Front pleated face (y = y_top+3 .. 9)
            is_top_plane = (y <= y_top + 2)
            if pleat_phase == 1:
                # Peak ridge of pleat (often reinforced with cream/gold corner guards or bright red)
                if y == y_top:
                    c = red[5]
                elif is_top_plane:
                    c = red[5]
                elif y == y_top + 3:
                    c = P["cream"][5]  # cream/metal pleat corner reinforcement along front bevel
                else:
                    c = red[4] if y < 8 else red[3]
            elif pleat_phase == 0:
                # Lit left face of pleat
                if is_top_plane:
                    c = red[4]
                else:
                    c = red[3] if y < 8 else red[2]
            else:
                # Deep shadow right face / valley of pleat
                if is_top_plane:
                    c = red[2]
                else:
                    c = red[1] if y < 8 else red[0]
            put(img, x, y, c)

    # --- Right Chunky Ebony End (x=22..27, y=1..10) ---
    # Partly extended and slightly angled/shifted right
    for x in range(23, 27):
        put(img, x, 1, ebony[0])
    # y=2..4: top plane of right ebony end
    for y in range(2, 5):
        put(img, 22, y, ebony[0])
        for x in range(23, 27):
            if y == 2:
                put(img, x, y, ebony[4] if x < 26 else ebony[3])
            elif y == 3:
                put(img, x, y, ebony[3] if x < 26 else ebony[2])
            else:
                put(img, x, y, ebony[5] if x < 26 else ebony[4])
        put(img, 27, y, ebony[0])

    # y=5..10: front face of right chunky ebony end
    for y in range(5, 11):
        put(img, 22, y, ebony[0])
        for x in range(23, 27):
            if y == 10:
                put(img, x, y, ebony[0])
            else:
                c = ebony[2] if x < 25 else ebony[1]
                put(img, x, y, c)
        put(img, 27, y, ebony[0])

    # Silver keys/buttons & ebony handle strap on right end
    put(img, 24, 6, steel[6])
    put(img, 25, 7, steel[5])
    put(img, 24, 8, steel[4])
    put(img, 26, 6, tan[3])  # leather hand-loop on far right
    put(img, 26, 7, tan[2])

    # 4. Tan leather front lip of the shallow open case (y=9..13, x=1..30)
    # Runs across the bottom front below the concertina, overlapping y=9..10 at the front lip edge
    # Row y=9: top bevel edge of the tan leather front lip
    put(img, 1, 9, tan[0])
    put(img, 2, 9, tan[6])
    put(img, 3, 9, tan[6])
    for x in range(4, 28):
        # Dark seam/outline separating concertina from the top of the front leather lip
        put(img, x, 9, tan[0])
    put(img, 28, 9, tan[4])
    put(img, 29, 9, tan[3])
    put(img, 30, 9, tan[0])

    # Row y=10: bright top rim of the tan leather front lip
    put(img, 1, 10, tan[0])
    for x in range(2, 30):
        if x < 12:
            put(img, x, 10, tan[6])
        elif x < 24:
            put(img, x, 10, tan[5])
        else:
            put(img, x, 10, tan[4])
    put(img, 30, 10, tan[0])

    # Row y=11: upper front vertical face of tan leather lip + brass clasps
    put(img, 1, 11, tan[0])
    for x in range(2, 30):
        if x in (8, 9, 22, 23):
            # Brass latch clasps on the front leather lip
            put(img, x, 11, brass[5] if x in (8, 22) else brass[3])
        elif x in (15, 16):
            # Small leather handle strap mount in center
            put(img, x, 11, tan[2])
        else:
            put(img, x, 11, tan[4] if x < 18 else tan[3])
    put(img, 30, 11, tan[0])

    # Row y=12: lower shaded front face of tan leather lip + stitched leather detail
    put(img, 1, 12, tan[0])
    for x in range(2, 30):
        if x in (8, 9, 22, 23):
            put(img, x, 12, brass[3] if x in (8, 22) else brass[1])
        elif x in (14, 15, 16, 17):
            # Front leather carrying handle grip
            put(img, x, 12, tan[1] if x in (14, 17) else tan[3])
        else:
            put(img, x, 12, tan[2] if x < 20 else tan[1])
    put(img, 30, 12, tan[0])

    # Row y=13: bottom outline of tan leather case front lip
    for x in range(1, 31):
        if x in (1, 30):
            put(img, x, 13, (0, 0, 0, 0))
        else:
            put(img, x, 13, tan[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]

    sprites = [
        ("fa-barrelhead-dartboard", draw_barrelhead_dartboard(), (32, 32)),
        ("fa-bootjack-stool", draw_bootjack_stool(), (16, 16)),
        ("fa-accordion-case", draw_accordion_case(), (32, 16)),
    ]

    for name, img, size in sprites:
        validate_and_save(img, out_dir, name, size)


if __name__ == "__main__":
    main()