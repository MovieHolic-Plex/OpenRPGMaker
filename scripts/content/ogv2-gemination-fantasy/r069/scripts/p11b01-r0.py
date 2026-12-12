import math
import os
import random
import sys
from PIL import Image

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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_pea_pod_croquet_hoop():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    fol = PAL["foliage"]
    grn = PAL["green"]
    stl = PAL["steel"]
    cwh = PAL["coolwhite"]
    yel = PAL["yellow"]
    soi = PAL["soil"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under turf & croquet ball
    for y in range(24, 31):
        for x in range(2, 31):
            nx = (x - 16.0) / 13.8
            ny = (y - 27.3) / 3.1
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put(px, x, y, pav[0] if d2 > 0.72 else fol[0])

    # 2. 3/4 Top-down grassy turf mound (top grass plane + front earth/blade depth)
    def in_turf(x, y):
        if x < 2 or x > 29 or y < 19 or y > 29:
            return False
        top_wave = 0.7 * math.sin(x * 1.15) + 0.35 * math.cos(x * 2.1)
        cy = 24.3 + (0.25 if x > 16 else 0.0)
        nx = (x - 15.6) / 13.5
        ny = (y - (cy + top_wave * 0.35)) / 4.7
        return (nx * nx + ny * ny) <= 1.0

    turf_mask = {(x, y) for y in range(18, 31) for x in range(1, 31) if in_turf(x, y)}
    for (x, y) in turf_mask:
        is_border = any((x + dx, y + dy) not in turf_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            put(px, x, y, soi[0] if y >= 28 and (x % 3 == 0) else fol[0])
        else:
            if y >= 27:
                # Front 3/4 face of turf clod
                put(px, x, y, soi[2] if (y == 28 and x % 4 == 1) else (soi[1] if y == 28 else fol[1]))
            else:
                # Top grass plane lit from top-left
                shade_val = (x - 4) * 0.12 + (y - 20) * 0.42
                if shade_val < 1.3:
                    put(px, x, y, fol[4])
                elif shade_val < 2.5:
                    put(px, x, y, fol[3])
                elif shade_val < 3.6:
                    put(px, x, y, fol[2])
                else:
                    put(px, x, y, fol[1])

    # Contact shadow pockets on the grass for wire posts and golden ball
    for sx, sy in ((5, 23), (6, 23), (7, 23), (17, 25), (18, 25), (19, 25)):
        put(px, sx, sy, fol[0])
    for y in range(25, 29):
        for x in range(20, 29):
            if ((x - 24.8) / 4.4) ** 2 + ((y - 26.8) / 1.8) ** 2 <= 1.0:
                if (x, y) in turf_mask:
                    put(px, x, y, fol[0] if y >= 27 else fol[1])

    # Grass tuft texture blades across the 3/4 top turf surface
    tufts = [(4, 21), (9, 20), (11, 23), (14, 21), (10, 25), (15, 24), (13, 26)]
    for tx, ty in tufts:
        put(px, tx, ty, fol[5])
        put(px, tx, ty - 1, fol[6] if tx < 13 else fol[5])
        put(px, tx + 1, ty + 1, fol[2])

    # 3. Thin U-shaped croquet wire hoop stuck in the grass (slight 3/4 angle)
    # Left post (x=5..7, y=9..22)
    for y in range(9, 23):
        put(px, 5, y, stl[0])
        core = cwh[5] if y < 15 else (stl[6] if y < 20 else stl[4])
        put(px, 6, y, core)
        put(px, 7, y, stl[0])

    # Right post (x=17..19, y=9..24 - planted 2px lower for 3/4 perspective)
    for y in range(9, 25):
        put(px, 17, y, stl[0])
        core = stl[6] if y < 12 else (stl[5] if y < 19 else (stl[4] if y < 23 else stl[3]))
        put(px, 18, y, core)
        put(px, 19, y, stl[0])

    # Rounded top U-arch (x=5..19, y=3..8) showing top lit wire plane and shaded underside
    arch_map = {
        3: "   000000      ",
        4: "  0WWWWW60000  ",
        5: " 0W44444466550 ",
        6: "0W4000000444550",
        7: "0W0      000450",
        8: "0W0         060",
    }
    arch_colors = {
        "0": stl[0],
        "W": cwh[5],
        "6": stl[6],
        "5": stl[5],
        "4": stl[4],
    }
    for y, row in arch_map.items():
        for i, ch in enumerate(row):
            if ch != " ":
                put(px, 5 + i, y, arch_colors[ch])

    # Grass blades overlapping the planted bases of both wire legs
    for gx, gy, gc in (
        (4, 22, fol[4]), (5, 22, fol[3]), (5, 21, fol[5]), (7, 22, fol[4]), (8, 22, fol[5]),
        (16, 24, fol[4]), (17, 24, fol[3]), (17, 23, fol[5]), (19, 24, fol[3]), (20, 24, fol[4]),
    ):
        put(px, gx, gy, gc)

    # 4. Three small green pea pods decorating the wire hoop (leaving U-arch crisp & open)
    pod_colors = {
        "0": grn[0],
        "1": grn[1],
        "2": grn[2],
        "3": grn[3],
        "4": grn[4],
        "5": grn[5],
    }

    # Pod A: small curved pod hanging on outer-left of left wire post (x=1..5, y=9..15)
    put(px, 5, 9, grn[2])
    put(px, 6, 9, grn[4])
    put(px, 7, 9, grn[0])
    put(px, 3, 8, fol[0])
    put(px, 4, 8, fol[5])
    pod_a = {
        9:  "..00.",
        10: ".0450",
        11: "03420",
        12: "04520",
        13: "03310",
        14: ".0430",
        15: "..00.",
    }
    for y, row in pod_a.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 1 + i, y, pod_colors[ch])

    # Pod B: small curved pea pod draped on top-right shoulder of arch (x=13..19, y=2..6) + leaf
    leaf_b = [
        (19, 1, fol[0]), (20, 1, fol[0]),
        (18, 2, fol[0]), (19, 2, fol[5]), (20, 2, fol[6]), (21, 2, fol[0]),
        (19, 3, fol[4]), (20, 3, fol[0]),
    ]
    for lx, ly, lc in leaf_b:
        put(px, lx, ly, lc)
    pod_b = {
        2: ".0000..",
        3: "045340.",
        4: "0324530",
        5: ".002320",
        6: "...000.",
    }
    for y, row in pod_b.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 13 + i, y, pod_colors[ch])

    # Pod C: small curved pod tied to mid-right post (x=19..23, y=12..17)
    put(px, 17, 12, grn[0])
    put(px, 18, 12, grn[4])
    pod_c = {
        12: "000..",
        13: "2450.",
        14: "03230",
        15: ".0450",
        16: ".0210",
        17: "..00.",
    }
    for y, row in pod_c.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 19 + i, y, pod_colors[ch])

    # 5. Golden-yellow croquet ball resting on the grass beside the hoop (x=21..28, y=20..27)
    def in_ball(x, y):
        return (x - 24.5) ** 2 + (y - 23.5) ** 2 <= 14.5

    ball_mask = {(x, y) for y in range(19, 29) for x in range(20, 30) if in_ball(x, y)}
    for (x, y) in ball_mask:
        is_edge = any((x + dx, y + dy) not in ball_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(px, x, y, yel[0])
        else:
            dl = math.hypot(x - 23.1, y - 21.9)
            if dl < 1.35:
                put(px, x, y, yel[5])
            elif dl < 2.55:
                put(px, x, y, yel[4])
            elif dl < 3.65:
                put(px, x, y, yel[3])
            elif dl < 4.55:
                put(px, x, y, yel[2])
            else:
                put(px, x, y, yel[1])

    return img


def draw_daisy_pedal_wheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    stl = PAL["steel"]
    whi = PAL["white"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]
    wod = PAL["wood"]

    # 1. Grounded soft opaque contact shadow beneath the wheel
    for y in range(27, 31):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.4
            ny = (y - 28.7) / 1.9
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 <= 0.35:
                    put(px, x, y, asp[0])
                elif d2 <= 0.70:
                    put(px, x, y, pav[0])
                else:
                    put(px, x, y, pav[1])

    # 2. Big spoked wheel (cx=15, cy=20, radius=9, plus 1px 3/4 tread thickness on right)
    cx, cy = 15, 20

    # Spokes inside the open wheel interior (drawn cleanly across transparent air)
    spokes = [
        # South
        (15, 23, stl[4]), (15, 24, stl[4]), (15, 25, stl[2]),
        # West
        (12, 20, stl[5]), (11, 20, stl[5]), (10, 20, stl[3]),
        # East
        (18, 20, stl[5]), (19, 20, stl[4]), (20, 20, stl[2]),
        # NE
        (17, 18, stl[5]), (18, 17, stl[4]), (19, 16, stl[2]),
        # SW
        (13, 22, stl[5]), (12, 23, stl[4]), (11, 24, stl[2]),
        # NW
        (13, 18, stl[5]), (12, 17, stl[4]), (11, 16, stl[3]),
        # SE
        (17, 22, stl[4]), (18, 23, stl[3]), (19, 24, stl[2]),
    ]
    for sx, sy, sc in spokes:
        put(px, sx, sy, sc)

    # Rear crank & 3/4 pedal (upper-left of hub, inside open wheel window)
    put(px, 13, 19, stl[0])
    put(px, 13, 18, stl[4])
    put(px, 14, 18, stl[0])
    rear_pedal = {
        16: ".00.",
        17: "0550",
        18: "03R0",
        19: ".00.",
    }
    pedal_cols = {
        "0": wod[0],
        "2": wod[2],
        "3": wod[3],
        "4": wod[4],
        "5": wod[5],
        "6": wod[6],
        "R": yel[3],
        "Y": yel[4],
        "B": yel[5],
    }
    for y, row in rear_pedal.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 10 + i, y, pedal_cols[ch])

    # Wheel tire (with 3/4 tread thickness) and steel inner rim
    def in_wheel_outer(x, y):
        r2_front = (x - cx) ** 2 + (y - cy) ** 2
        r2_back = (x - (cx + 1)) ** 2 + (y - cy) ** 2
        return (r2_front <= 90) or (x >= cx + 1 and r2_back <= 90)

    wheel_outer_mask = {(x, y) for y in range(10, 31) for x in range(5, 27) if in_wheel_outer(x, y)}

    for (x, y) in wheel_outer_mask:
        r2 = (x - cx) ** 2 + (y - cy) ** 2
        if r2 <= 26:
            continue
        elif r2 <= 37:
            # Dark inner steel rim outline bordering open spoke spaces
            put(px, x, y, stl[0])
        elif r2 <= 52:
            # Polished inner metal wheel rim
            light = (x - cx) + (y - cy)
            if light < -5:
                put(px, x, y, stl[6])
            elif light < 0:
                put(px, x, y, stl[5])
            elif light < 5:
                put(px, x, y, stl[4])
            else:
                put(px, x, y, stl[2])
        else:
            # Tire rubber tread & dark outer outline
            is_outer_edge = any(
                (x + dx, y + dy) not in wheel_outer_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer_edge:
                put(px, x, y, asp[0])
            else:
                light = (x - cx) + (y - cy)
                if light < -7:
                    put(px, x, y, asp[5])
                elif light < -2:
                    put(px, x, y, asp[4])
                elif light < 4:
                    put(px, x, y, asp[3])
                elif light < 9:
                    put(px, x, y, asp[2])
                else:
                    put(px, x, y, asp[1])

    # 3. Thin vertical steel post & unicycle fork down to the hub
    # Hint of rear fork crown behind top of tire
    put(px, 17, 10, stl[0])
    put(px, 17, 11, stl[3])
    put(px, 18, 11, stl[0])
    for y in range(8, 19):
        put(px, 14, y, stl[0])
        put(px, 15, y, stl[6] if y < 13 else (stl[5] if y < 17 else stl[4]))
        put(px, 16, y, stl[0])

    # 4. Golden-yellow hub at center of wheel (x=13..17, y=18..22 rounded 5x5 disc)
    hub_map = {
        18: ".000.",
        19: "05420",
        20: "04320",
        21: "02210",
        22: ".000.",
    }
    yel_map = {str(i): yel[i] for i in range(6)}
    for y, row in hub_map.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 13 + i, y, yel_map[ch])

    # 5. Front crank arm & 3/4 pedal projecting forward/lower-right from hub
    put(px, 16, 21, stl[6])
    put(px, 17, 21, stl[0])
    put(px, 16, 22, stl[0])
    put(px, 17, 22, stl[5])
    front_pedal = {
        21: ".0000.",
        22: "065540",
        23: "03BY20",
        24: ".0000.",
    }
    for y, row in front_pedal.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 17 + i, y, pedal_cols[ch])

    # 6. Small green calyx sepal cup right under the flower seat
    calyx_pixels = [
        (10, 8, fol[0]), (11, 8, fol[4]), (12, 8, fol[3]), (13, 8, fol[2]),
        (11, 9, fol[0]), (12, 9, fol[0]), (13, 9, fol[0]),
        (17, 8, fol[2]), (18, 8, fol[3]), (19, 8, fol[2]), (20, 8, fol[0]),
        (17, 9, fol[0]), (18, 9, fol[0]), (19, 9, fol[0]),
    ]
    for gx, gy, gc in calyx_pixels:
        put(px, gx, gy, gc)

    # 7. Unicycle seat shaped like a white daisy flower in 3/4 top-down view (x=6..24, y=1..8)
    daisy_seat = {
        1: "...000.00000.000...",
        2: ".00665056654055400.",
        3: "0665542DFFECC544430",
        4: "056654DFFECCB454320",
        5: "0025542CCBBA2443200",
        6: ".05543234443233210.",
        7: ".00111022112011100.",
        8: "...000.00000.000...",
    }
    daisy_cols = {
        "0": whi[0],
        "1": whi[1],
        "2": whi[2],
        "3": whi[3],
        "4": whi[4],
        "5": whi[5],
        "6": whi[6],
        "A": yel[0],
        "B": yel[1],
        "C": yel[2],
        "D": yel[3],
        "E": yel[4],
        "F": yel[5],
    }
    for y, row in daisy_seat.items():
        for i, ch in enumerate(row):
            if ch != ".":
                put(px, 6 + i, y, daisy_cols[ch])

    return img


def main():
    random.seed(0)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-pea-pod-croquet-hoop": draw_pea_pod_croquet_hoop(),
        "fa-daisy-pedal-wheel": draw_daisy_pedal_wheel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()