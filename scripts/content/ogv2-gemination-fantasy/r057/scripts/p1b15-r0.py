import math
import os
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            pset(img, x, y, color)


def put_row_runs(
    img: Image.Image,
    y: int,
    x_start: int,
    indices: list[int],
    ramp: list[tuple[int, int, int, int]],
) -> None:
    for i, idx in enumerate(indices):
        if idx >= 0:
            pset(img, x_start + i, y, ramp[idx])


def draw_pearl_diver_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    stone = PAL["stone"]
    cream = PAL["cream"]
    bronze = PAL["wood"]

    # 1. Soft opaque contact shadow under the square stone base
    hline(img, 4, 27, 43, ink[1])
    hline(img, 3, 28, 44, ink[1])
    hline(img, 5, 27, 44, ink[0])
    hline(img, 4, 28, 45, ink[1])
    hline(img, 6, 26, 45, ink[0])
    hline(img, 7, 25, 46, ink[1])

    # 2. Square stone pedestal in strict 3/4 top-down view (top plane y=32..38, front face y=39..44)
    hline(img, 6, 25, 32, stone[0])
    for y in range(33, 39):
        pset(img, 5, y, stone[0])
        pset(img, 26, y, stone[0])

    # Top plane surface & inner dais pad
    hline(img, 6, 18, 33, stone[5])
    hline(img, 19, 25, 33, stone[4])
    for y in range(34, 38):
        pset(img, 6, y, stone[5])
        pset(img, 25, y, stone[2])
        for x in range(7, 25):
            if x <= 14 and y <= 35:
                pset(img, x, y, stone[5] if x <= 10 else stone[4])
            elif x <= 17:
                pset(img, x, y, stone[4])
            else:
                pset(img, x, y, stone[3])

    # Cast shadow of the kneeling bronze statue across the stone top plane
    hline(img, 11, 24, 35, stone[2])
    hline(img, 13, 24, 35, stone[1])
    hline(img, 10, 24, 36, stone[1])
    hline(img, 11, 15, 37, stone[2])
    hline(img, 19, 24, 37, stone[2])

    # Top-front cornice lip highlight
    hline(img, 6, 17, 38, stone[6])
    hline(img, 18, 23, 38, stone[4])
    hline(img, 24, 25, 38, stone[3])

    # Front vertical face of square pedestal
    for y in range(39, 44):
        pset(img, 5, y, stone[0])
        pset(img, 26, y, stone[0])
    hline(img, 6, 25, 39, stone[1])

    for y in range(40, 43):
        # Left & right corner pillars
        pset(img, 6, y, stone[4])
        pset(img, 7, y, stone[3])
        pset(img, 24, y, stone[2])
        pset(img, 25, y, stone[1])
        # Recessed carved front tablet
        pset(img, 8, y, stone[1])
        for x in range(9, 23):
            if y == 40:
                pset(img, x, y, stone[2] if x < 18 else stone[1])
            else:
                pset(img, x, y, stone[3] if x < 16 else stone[2])
        pset(img, 23, y, stone[3] if y > 40 else stone[2])

    # Small carved relief accents on front tablet
    pset(img, 11, 41, stone[4])
    pset(img, 15, 41, stone[4])
    pset(img, 16, 41, stone[4])
    pset(img, 20, 41, stone[1])

    # Base bottom molding & outline
    hline(img, 6, 16, 43, stone[4])
    hline(img, 17, 23, 43, stone[2])
    hline(img, 24, 25, 43, stone[1])
    hline(img, 5, 26, 44, stone[0])

    # 3. Large ivory pearl (10x10 sphere at x=5..14, y=2..11) held above viewer's-left shoulder
    pearl_spans = {
        2: (8, 11),
        3: (7, 12),
        4: (6, 13),
        5: (5, 14),
        6: (5, 14),
        7: (5, 14),
        8: (5, 14),
        9: (6, 13),
        10: (7, 12),
        11: (8, 11),
    }
    pearl_set = {
        (x, y)
        for y, (x1, x2) in pearl_spans.items()
        for x in range(x1, x2 + 1)
    }
    for x, y in pearl_set:
        is_border = any(
            (nx, ny) not in pearl_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, cream[0])
        else:
            d = math.hypot(x - 7.7, y - 4.7)
            if d <= 1.35:
                pset(img, x, y, cream[6])
            elif d <= 2.7:
                pset(img, x, y, cream[5])
            elif d <= 4.3:
                pset(img, x, y, cream[4])
            elif d <= 5.7:
                pset(img, x, y, cream[3])
            elif d <= 6.8:
                pset(img, x, y, cream[2])
            else:
                pset(img, x, y, cream[1])
    # Nacre reflected-light sheen on lower-right interior
    pset(img, 11, 9, cream[3])
    pset(img, 12, 8, cream[3])

    # 4. Dark bronze diver statue kneeling on the base, lifting pearl with raised left elbow
    # Note: x=0..10, y=21..31 remains completely transparent daylight beneath the raised elbow,
    # plus an open transparent crook gap at x=7..9, y=16..17.
    statue_rows = {
        10: (16, [0, 0, 0, 0, 0]),
        11: (7, [0, -1, -1, -1, -1, 0, -1, -1, 0, 5, 6, 5, 4, 3, 0]),
        12: (7, [0, 5, 5, 4, 3, 0, -1, -1, 0, 6, 5, 5, 4, 2, 0]),
        13: (6, [0, 5, 4, 3, 0, -1, -1, -1, -1, 0, 2, 4, 2, 3, 1, 0]),
        14: (5, [0, 5, 4, 3, 0, -1, -1, -1, -1, -1, 0, 4, 5, 4, 3, 2, 0]),
        15: (4, [0, 6, 4, 3, 0, -1, -1, -1, -1, -1, -1, 0, 3, 3, 3, 2, 1, 0]),
        16: (3, [0, 5, 4, 3, 0, -1, -1, -1, -1, -1, -1, -1, -1, 0, 4, 3, 2, 0]),
        17: (3, [0, 5, 4, 2, -1, -1, -1, 0, 0, 0, 0, 0, 4, 5, 4, 3, 2, 2, 0, 0]),
        18: (3, [0, 5, 4, 4, 0, 0, 0, 5, 6, 5, 4, 5, 5, 4, 3, 4, 4, 3, 2, 0, 0]),
        19: (3, [0, 3, 4, 4, 4, 4, 3, 3, 4, 5, 4, 6, 5, 4, 2, 4, 4, 3, 1, 4, 2, 0]),
        20: (4, [0, 0, 0, 0, 0, 0, 0, 0, 5, 5, 4, 4, 3, 2, 4, 3, 2, 1, 4, 3, 1, 0]),
        21: (11, [0, 4, 3, 3, 2, 2, 1, 3, 2, 1, 0, 0, 4, 3, 1, 0]),
        22: (12, [0, 4, 4, 3, 3, 2, 3, 2, 1, 0, -1, 0, 4, 2, 0]),
        23: (12, [0, 4, 4, 3, 3, 2, 3, 2, 1, 0, -1, 0, 4, 2, 0]),
        24: (12, [0, 4, 3, 3, 2, 1, 2, 2, 1, 0, 0, 4, 3, 1, 0]),
        25: (12, [0, 4, 3, 3, 2, 2, 2, 1, 0, 0, 4, 3, 1, 0]),
        26: (12, [0, 3, 3, 2, 2, 1, 2, 1, 0, 4, 3, 2, 0]),
        27: (11, [0, 5, 5, 4, 4, 4, 3, 3, 2, 4, 3, 2, 0]),
        28: (11, [0, 4, 4, 3, 4, 4, 3, 2, 3, 2, 1, 0]),
        29: (10, [0, 5, 5, 4, 3, 2, 4, 3, 1, 4, 3, 2, 0]),
        30: (10, [0, 5, 6, 4, 3, 1, 4, 3, 1, 4, 4, 3, 1, 0]),
        31: (9, [0, 4, 5, 5, 4, 2, 1, 3, 2, 0, 4, 4, 3, 2, 0]),
        32: (9, [0, 5, 6, 5, 3, 2, 0, 3, 2, 0, 4, 5, 3, 2, 0]),
        33: (8, [0, 3, 5, 6, 4, 3, 1, 0, 0, 0, 0, 3, 4, 3, 1, 0]),
        34: (8, [0, 2, 4, 4, 3, 2, 0, -1, -1, -1, 0, 3, 3, 2, 1, 0]),
        35: (9, [0, 2, 3, 2, 0, -1, -1, -1, -1, -1, 0, 2, 2, 1, 0]),
        36: (10, [0, 0, 0, -1, -1, -1, -1, -1, -1, -1, 0, 0, 0]),
    }
    for y, (x_start, runs) in statue_rows.items():
        put_row_runs(img, y, x_start, runs, bronze)

    return img


def draw_wheat_sheaf_bell() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    gold = PAL["yellow"]
    bronze = PAL["cha"]

    # 1. Soft opaque contact shadow under the flared stalk ends
    for y in range(26, 31):
        for x in range(4, 29):
            d = ((x - 16.2) / 12.2) ** 2 + ((y - 27.8) / 2.6) ** 2
            if d <= 0.65:
                pset(img, x, y, ink[0])
            elif d <= 1.0:
                pset(img, x, y, ink[1])

    # 2. Carved golden wheat sheaf: lower flared stalk ends (y=21..29) & pinched waist (y=18..21)
    stalk_mask = set()
    for y in range(20, 30):
        t = (y - 20) / 8.0
        half_w = 6.5 + 5.7 * min(1.0, t * 1.18)
        cx = 15.5
        x_min = int(math.ceil(cx - half_w))
        x_max = int(math.floor(cx + half_w))
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / max(1.0, half_w)
            # 3/4 curved bottom skirt with individual scalloped stalk tips
            arc_y = 26.2 + 2.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
            scallop = 0.55 * abs(math.cos((x - cx) * 1.05))
            if y <= int(round(arc_y + scallop - 0.25)):
                stalk_mask.add((x, y))

    for x, y in stalk_mask:
        is_border = any(
            (nx, ny) not in stalk_mask and ny >= 20
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, gold[0])
        else:
            # Radiating carved stalk fan from pinched waist center (15.5, 19.0)
            dx = x - 15.5
            dy = max(1.0, y - 18.5)
            angle_slot = (dx / (0.55 + 0.13 * dy))
            frac = angle_slot - math.floor(angle_slot)
            if frac < 0.22:
                # Groove between bundled wheat stalks
                pset(img, x, y, gold[1] if x < 17 else gold[0])
            else:
                # Lit side of individual stalk + overall top-left cylinder shading
                base_tone = 4 if x < 11 else (3 if x < 18 else 2)
                if frac < 0.58:
                    tone = min(5, base_tone + 1)
                elif frac > 0.82:
                    tone = max(1, base_tone - 1)
                else:
                    tone = base_tone
                if y >= 27:
                    tone = max(1, tone - 1)
                pset(img, x, y, gold[tone])

    # Upper golden wheat sheaf cradle & grain heads flaring above the pinched waist (y=6..18)
    upper_mask = set()
    for y in range(7, 19):
        if y == 7:
            spans = [(4, 6), (25, 27)]
        elif y == 8:
            spans = [(3, 7), (24, 28)]
        elif y in (9, 10, 11, 12):
            spans = [(3, 8), (23, 28)]
        elif y == 13:
            spans = [(3, 9), (22, 28)]
        elif y == 14:
            spans = [(4, 27)]
        elif y == 15:
            spans = [(5, 26)]
        elif y == 16:
            spans = [(6, 25)]
        elif y == 17:
            spans = [(7, 24)]
        else:
            spans = [(8, 23)]
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                upper_mask.add((x, y))

    for x, y in upper_mask:
        is_border = any(
            (nx, ny) not in upper_mask and (nx, ny) not in stalk_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, gold[0])
        else:
            # Plump diagonal carved wheat grain beads
            side_dir = 1 if x < 16 else -1
            gx = (x + side_dir * y) % 3
            gy = y % 2
            if gx == 0 and gy == 0:
                tone = 1 if x > 18 else 2
            elif gx == 1:
                tone = 5 if x < 13 else (4 if x < 21 else 3)
            else:
                tone = 4 if x < 14 else (3 if x < 21 else 2)
            pset(img, x, y, gold[tone])

    # Crisp wheat awn tips at top-left and top-right of sheaf
    pset(img, 4, 6, gold[0])
    pset(img, 5, 6, gold[0])
    pset(img, 5, 7, gold[5])
    pset(img, 26, 6, gold[0])
    pset(img, 27, 6, gold[0])
    pset(img, 26, 7, gold[3])

    # 3. Broad bronze bell resting mouth-up inside the wheat cradle (y=2..16, x=5..26)
    bell_mask = set()
    for y in range(2, 17):
        if y <= 7:
            # Top oval rim half
            ry = 4.6
            dy = (y - 6.5) / ry
            if abs(dy) <= 1.0:
                hw = 10.6 * math.sqrt(max(0.0, 1.0 - dy * dy))
                for x in range(int(math.ceil(15.5 - hw)), int(math.floor(15.5 + hw)) + 1):
                    bell_mask.add((x, y))
        else:
            # Lower upturned bell bowl curving down into the sheaf cradle
            t = (y - 7.0) / 9.2
            hw = 10.5 - 4.3 * (t ** 1.45)
            # Front cradle overlap dips slightly in middle so bronze bowl shows clearly
            cradle_cut = 16.3 - 1.4 * ((abs(x_probe := 0) * 0))
            for x in range(int(math.ceil(15.5 - hw)), int(math.floor(15.5 + hw)) + 1):
                nx = abs(x - 15.5) / 10.5
                max_y = 16.4 - 2.3 * (nx ** 1.6)
                if y <= max_y:
                    bell_mask.add((x, y))

    for x, y in bell_mask:
        is_border = any(
            (nx, ny) not in bell_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, bronze[0])
        else:
            # Shade exterior bronze bowl with horizontal decorative rib at y=13
            nx = (x - 15.5) / 10.0
            if nx < -0.5:
                tone = 5
            elif nx < -0.15:
                tone = 6
            elif nx < 0.22:
                tone = 4
            elif nx < 0.55:
                tone = 3
            elif nx < 0.8:
                tone = 2
            else:
                tone = 1

            if y == 13:
                tone = min(7, tone + 1)
            elif y == 14:
                tone = max(1, tone - 1)
            elif y >= 15:
                tone = max(1, tone - 1)
            pset(img, x, y, bronze[tone])

    # Upturned thick bronze mouth rim & dark oval opening (y=2..11, x=5..26)
    rim_outer = set()
    cavity = set()
    for y in range(2, 12):
        for x in range(5, 27):
            d_out = ((x - 15.5) / 10.6) ** 2 + ((y - 6.5) / 4.5) ** 2
            d_in = ((x - 15.5) / 8.3) ** 2 + ((y - 6.4) / 2.9) ** 2
            if d_out <= 1.0:
                rim_outer.add((x, y))
            if d_in <= 1.0:
                cavity.add((x, y))

    for x, y in rim_outer - cavity:
        is_outer_edge = any(
            (nx, ny) not in rim_outer and (nx, ny) not in bell_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        is_inner_edge = any(
            (nx, ny) in cavity
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer_edge:
            pset(img, x, y, bronze[0])
        elif is_inner_edge and y <= 5:
            pset(img, x, y, bronze[0])
        else:
            # Top-left & front-left polished bronze rim highlights
            if x <= 13 and y <= 6:
                pset(img, x, y, bronze[7] if (x in (8, 9, 10) and y in (3, 4)) else bronze[6])
            elif y >= 8 and x <= 17:
                pset(img, x, y, bronze[6] if x <= 13 else bronze[5])
            elif x <= 19:
                pset(img, x, y, bronze[5])
            elif x <= 23:
                pset(img, x, y, bronze[4])
            else:
                pset(img, x, y, bronze[3])

    # Dark oval interior opening of the mouth-up bell
    for x, y in cavity:
        is_lip = any(
            (nx, ny) not in cavity
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_lip and y >= 9:
            pset(img, x, y, bronze[0])
        elif x >= 21 and y >= 6:
            pset(img, x, y, bronze[2])
        elif x >= 19 and y >= 5:
            pset(img, x, y, bronze[1])
        elif x <= 10 or y <= 5:
            pset(img, x, y, ink[0])
        else:
            pset(img, x, y, ink[0] if (x + y) % 2 == 0 else bronze[0])

    # Subtle bronze clapper ball deep inside the dark bell cavity
    pset(img, 15, 7, bronze[5])
    pset(img, 16, 7, bronze[3])
    pset(img, 15, 8, bronze[2])
    pset(img, 16, 8, bronze[1])

    # Overlapping front golden wheat kernel tips embracing the lower bell edge
    for kx, ky, kt in (
        (8, 14, 5), (9, 15, 4),
        (12, 16, 5), (13, 16, 4),
        (18, 16, 4), (19, 16, 3),
        (22, 15, 3), (23, 14, 3),
    ):
        pset(img, kx, ky, gold[kt])
        pset(img, kx, ky - 1, gold[0])

    # 4. Carved braided golden binding band at the pinched waist (x=9..22, curving y=18..21)
    for x in range(9, 23):
        curve = 1 if 12 <= x <= 19 else 0
        y_top = 18 + curve
        y_mid1 = 19 + curve
        y_mid2 = 20 + curve
        y_bot = 21 + curve
        if x in (9, 22):
            vline(img, x, y_top, y_bot, gold[0])
        else:
            pset(img, x, y_top, gold[0])
            pset(img, x, y_bot, gold[0])
            twist = (x % 3 == 0)
            if x < 14:
                c1 = gold[5] if not twist else gold[3]
                c2 = gold[4] if not twist else gold[2]
            elif x < 19:
                c1 = gold[4] if not twist else gold[2]
                c2 = gold[3] if not twist else gold[1]
            else:
                c1 = gold[3] if not twist else gold[1]
                c2 = gold[2] if not twist else gold[1]
            pset(img, x, y_mid1, c1)
            pset(img, x, y_mid2, c2)

    return img


def draw_robe_hamper() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wicker = PAL["kuro"]
    saffron = PAL["orange"]

    # 1. Grounded contact shadow beneath the oval hamper and leaning lid
    for y in range(25, 30):
        for x in range(4, 31):
            d_hamper = ((x - 13.0) / 10.2) ** 2 + ((y - 27.0) / 2.4) ** 2
            d_lid = ((x - 26.8) / 3.6) ** 2 + ((y - 27.6) / 1.8) ** 2
            d = min(d_hamper, d_lid)
            if d <= 0.65:
                pset(img, x, y, ink[0])
            elif d <= 1.0:
                pset(img, x, y, ink[1])

    # 2. Oval black wicker hamper body (x=2..23, y=9..27)
    body_mask = set()
    for y in range(9, 28):
        if y <= 22:
            hw = 10.0 - 0.35 * ((y - 14) / 8.0) ** 2
            for x in range(int(math.ceil(12.5 - hw)), int(math.floor(12.5 + hw)) + 1):
                body_mask.add((x, y))
        else:
            dy = (y - 22.0) / 5.2
            if dy <= 1.0:
                hw = 9.7 * math.sqrt(max(0.0, 1.0 - dy * dy))
                for x in range(int(math.ceil(12.5 - hw)), int(math.floor(12.5 + hw)) + 1):
                    body_mask.add((x, y))

    for x, y in body_mask:
        is_border = any(
            (nx, ny) not in body_mask and ny >= 9
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, wicker[0])
        else:
            # Staggered horizontal & vertical woven black wicker texture
            row_band = y // 2
            is_seam_y = (y % 2 == 1)
            cell_x = (x + (row_band % 2) * 2) % 4
            is_seam_x = (cell_x == 0)

            # Base cylinder lighting from top-left (darker on right behind leaning lid)
            if x <= 7:
                lit = 4
            elif x <= 13:
                lit = 3
            elif x <= 18:
                lit = 2
            else:
                lit = 1

            # Braided bottom base trim ring
            dy_bot = ((x - 12.5) / 9.5) ** 2 + ((y - 22.0) / 5.0) ** 2
            if dy_bot >= 0.72 and y >= 24:
                tone = max(1, lit if (x + y) % 2 == 0 else lit - 1)
            elif is_seam_x:
                tone = max(1, lit - 2) if x <= 17 else 0
            elif is_seam_y:
                tone = max(1, lit - 1)
            else:
                tone = min(5, lit + (1 if (cell_x == 2 and x <= 9 and y <= 20) else 0))
            pset(img, x, y, wicker[tone])

    # 3. Top oval braided wicker rim (x=2..23, y=4..14) & interior opening
    rim_mask = set()
    open_mask = set()
    for y in range(4, 15):
        for x in range(2, 24):
            d_out = ((x - 12.5) / 10.7) ** 2 + ((y - 9.0) / 5.1) ** 2
            d_in = ((x - 12.5) / 8.5) ** 2 + ((y - 9.0) / 3.4) ** 2
            if d_out <= 1.0:
                rim_mask.add((x, y))
            if d_in <= 1.0:
                open_mask.add((x, y))

    for x, y in rim_mask - open_mask:
        is_outer = any(
            (nx, ny) not in rim_mask and (nx, ny) not in body_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        is_inner = any(
            (nx, ny) in open_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        # Bottom edge of front lip above cylinder wall
        is_front_under = (y >= 12 and ((x, y + 1) not in rim_mask))
        if is_outer or is_inner or is_front_under:
            pset(img, x, y, wicker[0])
        else:
            braid = (x + y) % 3
            if x <= 11 and y <= 7:
                tone = 5 if braid != 0 else 3
            elif x <= 14 and y >= 11:
                tone = 5 if braid == 1 else (4 if braid == 2 else 3)
            elif x <= 18:
                tone = 4 if braid == 1 else 3
            else:
                tone = 3 if braid == 1 else 2
            pset(img, x, y, wicker[tone])

    # Dark inner hamper recess before placing folded robe
    for x, y in open_mask:
        pset(img, x, y, wicker[0] if y <= 7 else wicker[1])

    # 4. Folded saffron robe nestled inside the oval hamper top (x=5..20, y=5..12)
    robe_top = set()
    for y in range(5, 13):
        for x in range(5, 21):
            # Plump folded bundle rising slightly above back-inner rim
            d_cloth = ((x - 12.5) / 8.0) ** 2 + ((y - 8.8) / 3.5) ** 2
            if d_cloth <= 1.0:
                robe_top.add((x, y))

    for x, y in robe_top:
        is_border = any(
            (nx, ny) not in robe_top
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, saffron[0])
        else:
            # Stacked horizontal/diagonal cloth fold layers
            fold_line1 = (y == 7 + (1 if x >= 13 else 0))
            fold_line2 = (y == 9 + (1 if x >= 15 else 0))
            if fold_line1 or fold_line2:
                pset(img, x, y, saffron[1] if x >= 13 else saffron[2])
            elif x <= 11 and y <= 8:
                pset(img, x, y, saffron[5] if (x <= 9 and y == 6) else saffron[4])
            elif x <= 14:
                pset(img, x, y, saffron[4])
            elif x <= 17:
                pset(img, x, y, saffron[3])
            else:
                pset(img, x, y, saffron[2])

    # 5. Drop shadow on black wicker body from the spilling square sleeve & leaning lid
    vline(img, 17, 14, 24, wicker[0])
    hline(img, 8, 17, 24, wicker[0])
    for y in range(11, 25):
        if (20, y) in body_mask:
            pset(img, 20, y, wicker[1])
        if (21, y) in body_mask:
            pset(img, 21, y, wicker[0])

    # 6. One wide square saffron sleeve spilling over the front rim (x=7..16, y=10..23)
    # Over-the-rim gather (y=10..13) flowing into crisp square-cornered sleeve panel (y=13..23)
    for y in range(10, 24):
        x1 = 8 if y <= 11 else 7
        x2 = 15 if y <= 11 else 16
        for x in range(x1, x2 + 1):
            if y == 10:
                if x in (8, 15):
                    pset(img, x, y, saffron[1])
                else:
                    pset(img, x, y, saffron[4] if x <= 12 else saffron[3])
            elif x in (x1, x2) or y == 23:
                pset(img, x, y, saffron[0])
            elif y in (11, 12):
                # Bright fabric crest spilling over the front wicker rim
                if x <= 11:
                    pset(img, x, y, saffron[5])
                elif x <= 13:
                    pset(img, x, y, saffron[4])
                else:
                    pset(img, x, y, saffron[3])
            elif y == 13:
                pset(img, x, y, saffron[4] if x <= 12 else saffron[3])
            else:
                # Hanging wide square sleeve face (y=14..22, x=8..15)
                if x == 15 and 15 <= y <= 20:
                    # Vertical dark open cuff slit on the side of the square monk sleeve
                    pset(img, x, y, saffron[1] if y in (15, 20) else saffron[0])
                elif x == 14 and 15 <= y <= 21:
                    # Lit folded outer cuff edge next to the sleeve opening
                    pset(img, x, y, saffron[4] if y <= 18 else saffron[3])
                elif y == 21:
                    # Stitched horizontal bottom hem seam
                    pset(img, x, y, saffron[2] if x >= 11 else saffron[3])
                elif y == 22:
                    pset(img, x, y, saffron[4] if x <= 11 else saffron[3])
                elif x == 11 and y <= 19:
                    # Soft vertical drapery fold crease down center of sleeve
                    pset(img, x, y, saffron[2])
                elif x <= 9:
                    pset(img, x, y, saffron[5] if y <= 15 else saffron[4])
                elif x == 10:
                    pset(img, x, y, saffron[4] if y <= 18 else saffron[3])
                else:
                    pset(img, x, y, saffron[3])

    # 7. Oval black wicker lid leaning against the hamper's right side (x=21..30, y=8..28)
    lid_mask = set()
    for y in range(8, 29):
        t = (y - 18.0) / 10.2
        if abs(t) <= 1.0:
            cx = 25.2 + 0.21 * (y - 18.0)
            hw = 3.5 * math.sqrt(max(0.0, 1.0 - t * t))
            for x in range(int(math.ceil(cx - hw)), int(math.floor(cx + hw)) + 1):
                lid_mask.add((x, y))

    for x, y in lid_mask:
        is_border = any(
            (nx, ny) not in lid_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            pset(img, x, y, wicker[0])
        else:
            cx = 25.2 + 0.21 * (y - 18.0)
            # Left rim edge thickness of leaning lid vs woven outer lid face
            if x <= cx - 1.1:
                tone = 5 if y <= 15 else (4 if y <= 22 else 3)
                if (x + y) % 3 == 0:
                    tone = max(2, tone - 1)
                pset(img, x, y, wicker[tone])
            else:
                weave = (x + y) % 2
                if y <= 15:
                    tone = 4 if weave == 0 else 2
                elif y <= 22:
                    tone = 3 if weave == 0 else 2
                else:
                    tone = 2 if weave == 0 else 1
                pset(img, x, y, wicker[tone])

    # Small protruding wicker loop handle on the center of the leaning lid
    pset(img, 28, 16, wicker[0])
    pset(img, 29, 16, wicker[0])
    pset(img, 28, 17, wicker[5])
    pset(img, 29, 17, wicker[4])
    pset(img, 30, 17, wicker[0])
    pset(img, 28, 18, wicker[2])
    pset(img, 29, 18, wicker[3])
    pset(img, 30, 18, wicker[0])
    pset(img, 28, 19, wicker[0])
    pset(img, 29, 19, wicker[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-pearl-diver-statue", (32, 48), draw_pearl_diver_statue()),
        ("fa-temple-wheat-sheaf-bell", (32, 32), draw_wheat_sheaf_bell()),
        ("fa-temple-robe-hamper", (32, 32), draw_robe_hamper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()