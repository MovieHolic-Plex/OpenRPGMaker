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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_saddle_base_elixir_flask() -> Image.Image:
    """32x32 open teal glass flask with horseshoe belly, two flat heels, and broad central notch."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    T = PAL["teal"]
    G = PAL["glass"]
    SH = PAL["asphalt"]

    # Soft opaque contact shadows beneath the two flat heels (shifted slightly down-right)
    hline(img, 3, 12, 29, SH[1])
    hline(img, 4, 11, 29, SH[0])
    hline(img, 5, 10, 30, SH[1])
    put(img, 12, 28, SH[1])

    hline(img, 20, 29, 29, SH[1])
    hline(img, 21, 28, 29, SH[0])
    hline(img, 22, 27, 30, SH[1])
    put(img, 29, 28, SH[1])

    # 1. Open flared glass mouth in 3/4 top-down view (y=1..6)
    hline(img, 12, 19, 1, T[0])

    hline(img, 10, 11, 2, T[0])
    hline(img, 12, 15, 2, T[5])
    hline(img, 16, 18, 2, T[4])
    put(img, 19, 2, T[3])
    hline(img, 20, 21, 2, T[0])

    # Open bore interior (y=3..4): dark opening on left, top-left light hitting inner back-right throat wall
    put(img, 9, 3, T[0])
    put(img, 10, 3, T[5])
    put(img, 11, 3, T[4])
    hline(img, 12, 15, 3, T[0])
    hline(img, 16, 18, 3, T[1])
    put(img, 19, 3, T[2])
    put(img, 20, 3, T[3])
    put(img, 21, 3, T[2])
    put(img, 22, 3, T[0])

    put(img, 9, 4, T[0])
    put(img, 10, 4, T[4])
    put(img, 11, 4, T[3])
    hline(img, 12, 14, 4, T[0])
    hline(img, 15, 17, 4, T[1])
    hline(img, 18, 19, 4, T[2])
    put(img, 20, 4, T[3])
    put(img, 21, 4, T[2])
    put(img, 22, 4, T[0])

    # Front rim ridge catching top-left highlight (y=5..6)
    put(img, 10, 5, T[0])
    put(img, 11, 5, T[4])
    hline(img, 12, 14, 5, G[6])
    hline(img, 15, 17, 5, T[5])
    hline(img, 18, 19, 5, T[3])
    put(img, 20, 5, T[2])
    put(img, 21, 5, T[0])

    put(img, 11, 6, T[0])
    put(img, 12, 6, T[3])
    hline(img, 13, 15, 6, T[4])
    hline(img, 16, 18, 6, T[2])
    put(img, 19, 6, T[1])
    put(img, 20, 6, T[0])

    # 2. Short cylindrical glass neck (y=7..9)
    for y in (7, 8):
        put(img, 12, y, T[0])
        put(img, 13, y, T[4])
        put(img, 14, y, T[5])
        put(img, 15, y, T[3])
        put(img, 16, y, T[2])
        put(img, 17, y, T[2])
        put(img, 18, y, T[1])
        put(img, 19, y, T[0])

    put(img, 11, 9, T[0])
    put(img, 12, 9, T[4])
    put(img, 13, 9, T[5])
    hline(img, 14, 16, 9, T[4])
    hline(img, 17, 18, 9, T[2])
    put(img, 19, 9, T[1])
    put(img, 20, 9, T[0])

    # 3. Horseshoe-shaped belly upper arch & 3/4 top shoulder plane (y=10..16)
    upper_spans = {
        10: (9, 22),
        11: (7, 24),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
    }
    mask = set()
    for y, (x1, x2) in upper_spans.items():
        for x in range(x1, x2 + 1):
            mask.add((x, y))

    # Left lobe & right lobe descending around the broad central notch (y=17..25)
    # Right lobe includes a 2px receding inner wall (x=18..19) showing 3/4 depth inside the notch
    lobe_spans = {
        17: [(3, 13), (18, 28)],
        18: [(3, 13), (18, 28)],
        19: [(3, 12), (18, 28)],
        20: [(3, 11), (18, 28)],
        21: [(3, 11), (18, 28)],
        22: [(3, 11), (18, 28)],
        23: [(3, 11), (18, 28)],
        24: [(4, 11), (19, 27)],
        25: [(4, 11), (19, 27)],
    }
    # Bridge apex of the notch at y=17
    for x in range(14, 18):
        mask.add((x, 17))
    for y, segs in lobe_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                mask.add((x, y))

    # Two flat heels planted solidly on the floor (y=26..28)
    heel_spans = {
        26: [(3, 11), (19, 28)],
        27: [(3, 11), (19, 28)],
        28: [(3, 11), (20, 28)],
    }
    for y, segs in heel_spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                mask.add((x, y))

    # Fill volumetric teal glass shading across belly & lobes
    for x, y in sorted(mask):
        # Top-plane shoulder dome (y=10..15) faces up toward top-left light
        if y <= 15:
            if x <= 11:
                col = T[5] if (x + y <= 23) else T[4]
            elif x <= 17:
                col = T[4]
            elif x <= 22:
                col = T[3]
            elif x <= 25:
                col = T[2]
            else:
                col = T[1]
        else:
            # Front horseshoe face & two legs
            if x <= 13:
                # Left lobe
                if x in (4, 5):
                    col = T[4]
                elif x in (6, 7):
                    col = T[3]
                elif x in (8, 9):
                    col = T[2]
                else:
                    col = T[3]  # inner glass wall refraction
            else:
                # Right lobe (with 3D receding inner wall inside the arch at x=18..19)
                if x <= 19:
                    col = T[1]
                elif x == 20:
                    col = T[3]  # front-inner ridge of right leg
                elif x in (21, 22, 23):
                    col = T[2]
                elif x in (24, 25):
                    col = T[1]
                elif x == 26:
                    col = T[2]  # subtle glass rim bounce highlight
                else:
                    col = T[1]
        put(img, x, y, col)

    # Subtle 3/4 shoulder plane-break highlight & hollow interior refraction curves
    for x, y in [(6, 15), (7, 15), (8, 16), (9, 16), (10, 16), (11, 16), (12, 15), (13, 15), (14, 15), (15, 15), (16, 15), (17, 15), (18, 16), (19, 16), (20, 16), (21, 15), (22, 15)]:
        if (x, y) in mask:
            put(img, x, y, T[4] if x <= 16 else T[3])

    # Hollow interior dark depth core inside upper arch and both legs
    for x in range(8, 11):
        for y in range(18, 24):
            put(img, x, y, T[2])
    for x in range(13, 19):
        put(img, x, 13, T[3])
        put(img, x, 14, T[2] if x >= 16 else T[3])

    # Bright specular glass highlights on upper-left shoulder & left leg
    for x, y in [(7, 12), (8, 12), (6, 13), (7, 13), (5, 14), (6, 14), (5, 15)]:
        put(img, x, y, G[6])
    for y in range(17, 24):
        put(img, 5, y, T[5])
        put(img, 6, y, T[4])

    # Crisp flat heel flange shelves at y=26..27 so both flat heels read unmistakably
    hline(img, 4, 7, 26, T[5])
    hline(img, 8, 10, 26, T[4])
    hline(img, 4, 6, 27, T[4])
    hline(img, 7, 8, 27, T[3])
    hline(img, 9, 10, 27, T[2])

    put(img, 20, 26, T[1])
    hline(img, 21, 24, 26, T[4])
    hline(img, 25, 27, 26, T[3])
    hline(img, 21, 23, 27, T[3])
    hline(img, 24, 25, 27, T[2])
    hline(img, 26, 27, 27, T[1])

    # Watertight teal[0] perimeter outline around the belly, broad notch, and flat heels
    full_flask = set(mask)
    for y in range(1, 10):
        for x in range(32):
            if img.getpixel((x, y))[3] == 255:
                full_flask.add((x, y))

    for x, y in mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in full_flask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, T[0])

    # Internal vertical edge separating right leg's receding inner arch wall (x=19) from front face (x=20)
    for y in range(18, 27):
        put(img, 19, y, T[1])
        put(img, 20, y, T[3] if y < 26 else T[4])
    put(img, 19, 27, T[0])
    hline(img, 3, 11, 28, T[0])
    hline(img, 20, 28, 28, T[0])

    return img


def draw_petal_lipped_pouring_vat() -> Image.Image:
    """32x32 cream stoneware vat with 3 outward-folded pouring lips, blue liquid, and green-glazed belly."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CR = PAL["cream"]
    BL = PAL["blue"]
    GR = PAL["green"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the ceramic foot
    hline(img, 8, 24, 29, SH[1])
    hline(img, 10, 23, 29, SH[0])
    hline(img, 10, 22, 30, SH[1])
    hline(img, 12, 20, 30, SH[0])
    hline(img, 23, 24, 28, SH[1])

    # 2. Vat lower body: cream stoneware upper collar + bulbous green-glazed belly (y=11..29)
    belly_spans = {
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 26),
        24: (6, 25),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
        28: (9, 22),
        29: (11, 20),
    }

    # Organic dipped glaze line separating unglazed cream upper collar from green-glazed belly
    def glaze_start_y(x: int) -> int:
        if x in (8, 9, 22):
            return 17  # subtle glaze dip/drip variation
        if x in (4, 5, 26, 27):
            return 15
        return 16

    belly_mask = set()
    for y, (x1, x2) in belly_spans.items():
        for x in range(x1, x2 + 1):
            belly_mask.add((x, y))

    for x, y in belly_mask:
        gy = glaze_start_y(x)
        is_outer = any((x + dx, y + dy) not in belly_mask for dx, dy in ((-1, 0), (1, 0), (0, 1)))
        if y < gy:
            # Unglazed cream stoneware shoulder below rim
            if is_outer:
                col = CR[0]
            elif x <= 9:
                col = CR[5]
            elif x <= 15:
                col = CR[4]
            elif x <= 21:
                col = CR[3]
            else:
                col = CR[2]
        else:
            # Glossy green-glazed belly
            if is_outer:
                col = GR[0]
            else:
                # Top-left spherical ceramic lighting + right-edge bounce reflection
                dist_hl = math.hypot((x - 8.5) / 1.1, (y - 19.5) / 1.2)
                if dist_hl <= 2.1:
                    col = GR[5]
                elif dist_hl <= 5.2 and y <= 24:
                    col = GR[4]
                elif x <= 17 and y <= 25:
                    col = GR[3]
                elif x <= 22 and y <= 26:
                    col = GR[2]
                elif x == belly_spans[y][1] - 1 and 17 <= y <= 23:
                    col = GR[2]  # glossy ceramic rim bounce
                else:
                    col = GR[1]
                # Thick glaze bead highlight along upper glaze line
                if y == gy and not is_outer:
                    col = GR[4] if x <= 14 else (GR[3] if x <= 21 else GR[2])
        put(img, x, y, col)

    # 3. Top plane: trefoil cream stoneware rim with THREE broad outward-folded pouring lips
    # Lip 1: Upper-Left (~10 o'clock, x=1..10, y=3..10)
    # Lip 2: Upper-Right (~2 o'clock, x=21..30, y=3..10)
    # Lip 3: Front-Center (~6 o'clock, x=10..21, y=11..18) folding forward over the green belly
    top_mask = set()

    # Main elliptical basin rim (cx=15.5, cy=8.0, rx=10.0, ry=5.2)
    for y in range(2, 15):
        for x in range(4, 28):
            nx = (x - 15.5) / 10.0
            ny = (y - 8.0) / 5.2
            if nx * nx + ny * ny <= 1.0:
                top_mask.add((x, y))

    # Carve subtle inward pinches between the 3 petal lips so all 3 outward folds pop in silhouette
    for px, py in [(10, 3), (21, 3), (5, 10), (5, 11), (6, 11), (25, 11), (26, 10), (26, 11)]:
        top_mask.discard((px, py))

    # Add Lip 1: Broad Upper-Left Outward-Folded Pouring Lip (x=1..10, y=3..10)
    left_lip_rows = {
        3: (4, 9),
        4: (2, 10),
        5: (1, 10),
        6: (1, 10),
        7: (1, 10),
        8: (1, 9),
        9: (2, 8),
        10: (4, 7),
    }
    for y, (x1, x2) in left_lip_rows.items():
        for x in range(x1, x2 + 1):
            top_mask.add((x, y))

    # Add Lip 2: Broad Upper-Right Outward-Folded Pouring Lip (x=21..30, y=3..10)
    for y, (x1, x2) in left_lip_rows.items():
        rx1, rx2 = 31 - x2, 31 - x1
        for x in range(rx1, rx2 + 1):
            top_mask.add((x, y))

    # Add Lip 3: Broad Front-Center Outward-Folded Pouring Lip (x=10..21, y=11..18)
    front_lip_rows = {
        12: (10, 21),
        13: (10, 21),
        14: (10, 21),
        15: (10, 21),
        16: (10, 21),
        17: (11, 20),
        18: (13, 18),
    }
    for y, (x1, x2) in front_lip_rows.items():
        for x in range(x1, x2 + 1):
            top_mask.add((x, y))

    # Cast shadow onto green-glazed belly right under the overhanging front & side folded lips
    for x in range(11, 21):
        sy = 19 if 13 <= x <= 18 else 18
        if (x, sy) in belly_mask:
            put(img, x, sy, GR[0] if 13 <= x <= 18 else GR[1])

    # Shade cream stoneware rim & 3 outward-folded lips
    for x, y in top_mask:
        is_edge = any((x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, CR[0])
            continue

        # Back inner wall above liquid (y=4..5, x=10..21)
        if y in (4, 5) and 9 <= x <= 22:
            col = CR[2] if x <= 14 else (CR[3] if x <= 18 else CR[4])
        # Left folded pouring lip shading & concave spout trough
        elif x <= 9 and y <= 10:
            if y == 4:
                col = CR[6] if x <= 7 else CR[5]  # bright sunlit upper fold ridge
            elif 5 <= y <= 7 and 3 <= x <= 9:
                col = CR[3] if y == 5 else CR[4]  # concave pouring channel
            elif y >= 8:
                col = CR[5] if y == 8 else CR[3]  # rolled lower petal fold
            else:
                col = CR[4]
        # Right folded pouring lip shading & concave spout trough
        elif x >= 22 and y <= 10:
            if y == 4:
                col = CR[5] if x <= 26 else CR[4]
            elif 5 <= y <= 7 and 22 <= x <= 28:
                col = CR[4] if x <= 25 else CR[5]  # top-left light illuminates right inner scoop
            elif y >= 8:
                col = CR[4] if y == 8 else CR[2]
            else:
                col = CR[2]
        # Front-center outward-folded pouring lip (x=10..21, y=12..17)
        elif y >= 12 and 10 <= x <= 21:
            if x in (11, 12):
                col = CR[6] if y <= 15 else CR[5]  # sunlit left folded petal roll
            elif x in (19, 20):
                col = CR[3] if y <= 15 else CR[2]  # shaded right folded petal roll
            elif 13 <= x <= 18:
                if y <= 15:
                    # Sloping concave cream pouring trough below liquid lip
                    col = CR[4] if x <= 15 else CR[3]
                elif y == 16:
                    col = CR[5] if x <= 15 else CR[4]  # forward-curled spout tip highlight
                else:
                    col = CR[2]  # underside thickness of forward-folded lip
            else:
                col = CR[4]
        else:
            # Standard rim top plane
            col = CR[6] if (x <= 13 and y <= 4) else (CR[5] if x <= 16 else CR[4])
        put(img, x, y, col)

    # Add crisp 1px fold-crease accents showing the 3 lips folding outward from the rim
    for x, y, c in [
        (3, 8, CR[5]), (4, 8, CR[6]), (5, 8, CR[5]), (6, 9, CR[3]),
        (26, 8, CR[4]), (27, 8, CR[4]), (28, 8, CR[3]), (25, 9, CR[2]),
        (11, 13, CR[6]), (11, 14, CR[6]), (12, 15, CR[5]), (12, 16, CR[4]),
        (20, 13, CR[3]), (20, 14, CR[3]), (19, 15, CR[3]), (19, 16, CR[2]),
    ]:
        if (x, y) in top_mask:
            put(img, x, y, c)

    # 4. Exposed blue liquid filling the open basin and reaching into all 3 pouring lip channels
    liquid_rows = {
        5: (10, 21),
        6: (5, 26),
        7: (4, 27),
        8: (6, 25),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (12, 19),
        13: (13, 18),
        14: (14, 17),
    }
    liquid_mask = set()
    for y, (x1, x2) in liquid_rows.items():
        for x in range(x1, x2 + 1):
            liquid_mask.add((x, y))

    for x, y in liquid_mask:
        # Recessed shadow under back-left stoneware rim wall
        if y == 5 or (y == 6 and x <= 14) or (x <= 5 and y == 7):
            col = BL[1]
        elif (x, y - 1) not in liquid_mask or (x - 1, y) not in liquid_mask:
            col = BL[2]
        elif 10 <= x <= 21 and 8 <= y <= 13:
            col = BL[4] if (y >= 10 or 12 <= x <= 19) else BL[3]
        elif (5 <= x <= 8 or 23 <= x <= 26) and y == 7:
            col = BL[4]  # shallow liquid gleam entering side pouring channels
        else:
            col = BL[3]
        put(img, x, y, col)

    # Specular liquid surface ripples & meniscus highlights
    for x, y in [
        (11, 7), (12, 7), (13, 7), (14, 7),
        (17, 8), (18, 8), (19, 8),
        (6, 7), (24, 7),
        (14, 11), (15, 11), (16, 11), (17, 11),
        (15, 13), (16, 13),
    ]:
        if (x, y) in liquid_mask:
            put(img, x, y, BL[5])

    return img


def draw_safflower_dye_bale() -> Image.Image:
    """32x16 squat bundle of orange flower heads bulging from a split straw wrapper with central linen band."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    OR = PAL["orange"]
    ST = PAL["straw"]
    LN = PAL["white"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the floor (pinched inward at x=13..18 to match waist!)
    hline(img, 3, 12, 14, SH[0])
    hline(img, 4, 11, 15, SH[0])
    put(img, 3, 15, SH[1])
    put(img, 12, 15, SH[1])

    hline(img, 13, 18, 13, SH[0])
    hline(img, 13, 18, 14, SH[1])

    hline(img, 19, 29, 14, SH[0])
    hline(img, 20, 28, 15, SH[0])
    put(img, 19, 15, SH[1])
    put(img, 29, 15, SH[1])

    # 2. Bulging squat bundle of round orange flower heads (left lobe x=1..12, right lobe x=19..30)
    # Packed overlapping round blossom tufts create scalloped edges and distinct floret texture
    florets_left = [
        (5.0, 3.2, 2.3),
        (8.0, 3.0, 2.2),
        (3.0, 5.2, 2.3),
        (6.2, 5.8, 2.4),
        (9.8, 6.2, 2.4),
        (2.8, 8.4, 2.2),
        (5.8, 9.0, 2.4),
        (9.2, 8.8, 2.2),
        (4.5, 11.2, 2.1),
    ]
    florets_right = [(31.0 - fx, fy, r) for (fx, fy, r) in florets_left]
    all_florets = florets_left + florets_right

    orange_mask = set()
    floret_owner: dict[tuple[int, int], int] = {}

    for idx, (fx, fy, r) in enumerate(all_florets):
        x_min = max(1, int(math.floor(fx - r - 0.5)))
        x_max = min(30, int(math.ceil(fx + r + 0.5)))
        y_min = max(1, int(math.floor(fy - r - 0.5)))
        y_max = min(13, int(math.ceil(fy + r + 0.5)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if 13 <= x <= 18:
                    continue
                if math.hypot(x - fx, y - fy) <= r:
                    orange_mask.add((x, y))
                    floret_owner[(x, y)] = idx

    # Ensure core bundle behind the split straw wrapper is completely solid (no accidental holes)
    for y in range(3, 12):
        for x in range(4, 13):
            orange_mask.add((x, y))
            floret_owner.setdefault((x, y), 4)
        for x in range(19, 28):
            orange_mask.add((x, y))
            floret_owner.setdefault((x, y), len(florets_left) + 4)

    for x, y in orange_mask:
        is_edge = any((x + dx, y + dy) not in orange_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, OR[0])
            continue

        idx = floret_owner[(x, y)]
        fx, fy, r = all_florets[idx]
        dx, dy = x - fx, y - fy

        # Crevice shadow where one round flower head overlaps another
        diff_right = floret_owner.get((x + 1, y), idx) != idx
        diff_down = floret_owner.get((x, y + 1), idx) != idx
        if (diff_right and dx > 0.3) or (diff_down and dy > 0.3):
            col = OR[1] if y <= 9 else OR[0]
        else:
            # 3/4 top-down global bundle lighting combined with local round floret tuft highlight
            on_right_lobe = x >= 19
            if y <= 6:
                if dx <= -0.3 and dy <= -0.2:
                    col = OR[5] if not on_right_lobe else OR[4]
                elif dx <= 0.6 and dy <= 0.6:
                    col = OR[4] if not on_right_lobe else OR[3]
                else:
                    col = OR[3] if not on_right_lobe else OR[2]
            else:
                if dx <= -0.3 and dy <= -0.3:
                    col = OR[4] if not on_right_lobe else OR[3]
                elif dy <= 0.5:
                    col = OR[3] if not on_right_lobe else OR[2]
                else:
                    col = OR[2] if y <= 10 else OR[1]
        put(img, x, y, col)

    # Extra crisp flower-head highlights & dark floret centers so individual blossoms pop at 1x
    floret_accents = [
        (4, 3, OR[5]), (5, 3, OR[5]), (5, 4, OR[2]),
        (7, 2, OR[5]), (8, 3, OR[4]),
        (2, 5, OR[5]), (3, 5, OR[4]), (3, 6, OR[1]),
        (6, 5, OR[5]), (6, 6, OR[4]), (7, 6, OR[2]),
        (9, 6, OR[4]), (10, 6, OR[3]), (10, 7, OR[1]),
        (3, 8, OR[4]), (5, 8, OR[4]), (6, 9, OR[3]), (7, 9, OR[1]),
        (23, 2, OR[4]), (24, 3, OR[5]), (24, 4, OR[2]),
        (26, 3, OR[5]), (27, 4, OR[4]),
        (21, 6, OR[4]), (22, 6, OR[3]), (22, 7, OR[1]),
        (25, 5, OR[5]), (25, 6, OR[4]), (26, 6, OR[2]),
        (28, 5, OR[4]), (29, 6, OR[3]), (28, 7, OR[1]),
        (25, 8, OR[4]), (26, 9, OR[2]), (28, 8, OR[3]),
    ]
    for x, y, c in floret_accents:
        if (x, y) in orange_mask:
            put(img, x, y, c)

    # 3. Split straw wrapper hugging upper-back & lower-front flanks, tearing open in a wide V-split
    straw_mask = set()

    # Upper split straw flap (3/4 top plane of wrapper)
    upper_straw_left = {
        1: (6, 11),
        2: (5, 12),
        3: (4, 12),
        4: (7, 12),
        5: (10, 12),
        6: (11, 12),
    }
    # Lower split straw flap (front/bottom cradle of wrapper)
    lower_straw_left = {
        8: (11, 12),
        9: (10, 12),
        10: (8, 12),
        11: (6, 12),
        12: (4, 12),
        13: (6, 12),
        14: (7, 11),
    }

    for rows in (upper_straw_left, lower_straw_left):
        for y, (x1, x2) in rows.items():
            for x in range(x1, x2 + 1):
                straw_mask.add((x, y))
                straw_mask.add((31 - x, y))

    for x, y in straw_mask:
        is_right = x >= 19
        # Outline outer edges & jagged split tear seams with straw[0] (except where meeting linen band)
        touches_outside = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 13 <= nx <= 18 and 3 <= ny <= 12:
                continue  # tucked cleanly under central linen band
            if (nx, ny) not in straw_mask:
                touches_outside = True
                break

        if touches_outside:
            put(img, x, y, ST[0])
        else:
            if y <= 5:
                # Sunlit top straw flap with longitudinal stalk striations
                if y == 2:
                    col = ST[5] if not is_right else ST[4]
                elif (x + y) % 3 == 0:
                    col = ST[3] if not is_right else ST[2]
                else:
                    col = ST[4] if not is_right else ST[3]
            else:
                # Shaded lower-front straw cradle with stalk ribs
                if y in (9, 10):
                    col = ST[3] if not is_right else ST[2]
                elif y == 12 and (x % 2 == 0):
                    col = ST[1]
                elif y >= 13:
                    col = ST[1]
                else:
                    col = ST[2] if not is_right else ST[1]
            # Pinch-crease shadow right next to the tight central linen band
            if x in (12, 19):
                col = ST[2] if y <= 5 else ST[1]
            put(img, x, y, col)

    # Pinch shadow on exposed orange flowers right beside the central linen band (y=7)
    put(img, 12, 7, OR[1])
    put(img, 19, 7, OR[0])

    # 4. One broad pale linen band pinching the middle (x=13..18, y=3..12)
    hline(img, 13, 18, 3, LN[0])
    hline(img, 13, 18, 12, LN[0])
    for y in range(4, 12):
        put(img, 13, y, LN[0])
        put(img, 18, y, LN[0])

    # Top plane of broad linen band (y=4..6)
    hline(img, 14, 16, 4, LN[6])
    put(img, 17, 4, LN[5])
    hline(img, 14, 16, 5, LN[6])
    put(img, 17, 5, LN[5])
    hline(img, 14, 15, 6, LN[5])
    hline(img, 16, 17, 6, LN[4])

    # Front cloth overlap fold / hem ridge (y=7..8)
    hline(img, 14, 16, 7, LN[5])
    put(img, 17, 7, LN[4])
    hline(img, 14, 15, 8, LN[3])
    hline(img, 16, 17, 8, LN[2])

    # Shaded lower-front curve of linen band (y=9..11)
    hline(img, 14, 15, 9, LN[4])
    put(img, 16, 9, LN[3])
    put(img, 17, 9, LN[2])

    put(img, 14, 10, LN[3])
    hline(img, 15, 16, 10, LN[2])
    put(img, 17, 10, LN[1])

    hline(img, 14, 17, 11, LN[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saddle-base-elixir-flask", (32, 32), draw_saddle_base_elixir_flask()),
        ("fa-petal-lipped-pouring-vat", (32, 32), draw_petal_lipped_pouring_vat()),
        ("fa-safflower-dye-bale", (32, 16), draw_safflower_dye_bale()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        verify_sprite(sprite_img, expected_size, sprite_id)
        sprite_img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()