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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def draw_bathysphere_seat() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    co = PAL["concrete"]
    cp = PAL["orange"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    bl = PAL["blue"]
    st = PAL["steel"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Opaque ground contact shadow
    draw.line([(4, 31), (27, 31)], fill=asp[0])
    px[3, 31] = pav[0]
    px[28, 31] = pav[0]
    px[2, 30] = pav[0]
    px[29, 30] = pav[0]

    # 2. Stone base plinth slab (y=27..30, x=2..29)
    draw.rectangle([2, 27, 29, 30], fill=co[2], outline=co[0])
    for x in range(3, 29):
        # 3/4 top edge of stone base slab
        if x < 11:
            px[x, 27] = co[4]
        elif x <= 20:
            px[x, 27] = co[1]  # deep shadow under copper sphere belly
        else:
            px[x, 27] = co[3]
        # Front masonry face of stone base
        if x < 11:
            px[x, 28] = co[3]
            px[x, 29] = co[2]
        elif x <= 20:
            px[x, 28] = co[2] if x < 16 else co[1]
            px[x, 29] = co[1]
        else:
            px[x, 28] = co[2]
            px[x, 29] = co[1]
    # Masonry block joint lines on base
    px[9, 28] = co[1]
    px[9, 29] = co[0]
    px[16, 28] = co[0]
    px[16, 29] = co[0]
    px[22, 28] = co[0]
    px[22, 29] = co[0]

    # 3. Round copper diving sphere (cx=15.5, cy=14.0, R=12.6)
    scx, scy, sr = 15.5, 14.0, 12.6

    def in_lug(x: int, y: int) -> bool:
        return (y == 1 and 14 <= x <= 17) or (y == 2 and 13 <= x <= 18)

    def in_sphere(x: int, y: int) -> bool:
        if x < 0 or x >= w or y < 0 or y >= h:
            return False
        return (x - scx) ** 2 + (y - scy) ** 2 <= sr ** 2

    for y in range(2, 28):
        for x in range(2, 30):
            if not in_sphere(x, y):
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not in_sphere(nx, ny) and not in_lug(nx, ny):
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = cp[0]
            else:
                nx = (x - scx) / sr
                ny = (y - scy) / sr
                nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                lit = -0.52 * nx - 0.62 * ny + 0.58 * nz
                if lit > 0.88:
                    px[x, y] = cp[5]
                elif lit > 0.68:
                    px[x, y] = cp[4]
                elif lit > 0.42:
                    px[x, y] = cp[3]
                elif lit > 0.14:
                    px[x, y] = cp[2]
                elif lit > -0.12:
                    px[x, y] = cp[1]
                else:
                    px[x, y] = fw[1]

    # Top copper lifting flange / crown cap (single centered feature)
    for x in range(14, 18):
        px[x, 1] = cp[0] if x in (14, 17) else (yl[4] if x == 15 else yl[2])
    for x in range(13, 19):
        if x in (13, 18):
            px[x, 2] = cp[0]
        elif x <= 15:
            px[x, 2] = cp[4]
        elif x == 16:
            px[x, 2] = cp[3]
        else:
            px[x, 2] = cp[2]

    # 3/4 top-dome curved copper seam & hull plate seams
    for x in range(8, 24):
        sy = int(round(3.7 + 2.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 8.5) ** 2))))
        if in_sphere(x, sy) and px[x, sy] != cp[0]:
            px[x, sy] = cp[2] if x < 16 else cp[1]
            if in_sphere(x, sy + 1) and px[x, sy + 1] != cp[0] and x < 15:
                px[x, sy + 1] = cp[4]
    # Small dome rivets
    for rx, ry, rc in ((10, 4, cp[5]), (13, 5, cp[5]), (18, 5, cp[3]), (21, 4, cp[3])):
        if in_sphere(rx, ry):
            px[rx, ry] = rc
    # Side horizontal hull seams
    for x in (4, 5):
        px[x, 14] = cp[1]
        px[x, 15] = cp[4]
    for x in (26, 27):
        px[x, 14] = fw[1]
        px[x, 15] = cp[2]

    # Contact shadow under sphere belly on stone base center
    for x in range(12, 20):
        px[x, 27] = co[0]

    # 4. Two carved stone chocks cradling the lower sides of the copper sphere
    left_chock_spans = {
        21: (3, 5),
        22: (2, 6),
        23: (2, 7),
        24: (2, 8),
        25: (2, 10),
        26: (2, 11),
    }
    for y, (x0, x1) in left_chock_spans.items():
        # Left chock
        for x in range(x0, x1 + 1):
            if y == 21 or x == x0 or x == x1:
                px[x, y] = co[0]
            elif y <= 23:
                # 3/4 top plane of left stone chock
                px[x, y] = co[5] if (y == 22 and x <= 4) else co[4]
            elif y == 24 and x >= 6:
                px[x, y] = co[4]
            else:
                # Front stone face of left chock
                px[x, y] = co[3] if x <= 6 else co[2]
        # Right chock (mirrored across 31 - x, shaded darker from top-left light)
        rx0, rx1 = 31 - x1, 31 - x0
        for x in range(rx0, rx1 + 1):
            if y == 21 or x == rx0 or x == rx1:
                px[x, y] = co[0]
            elif y <= 23:
                # 3/4 top plane of right stone chock
                px[x, y] = co[4] if x <= rx0 + 2 else co[3]
            elif y == 24 and x <= 25:
                px[x, y] = co[3]
            else:
                # Shaded front/right face of right chock
                px[x, y] = co[2] if x <= 25 else co[1]

    # Stone chock base seam & subtle masonry texture
    for x in range(3, 11):
        px[x, 27] = co[1]
    for x in range(21, 29):
        px[x, 27] = co[1]
    px[11, 27] = co[0]
    px[20, 27] = co[0]
    px[5, 25] = co[2]
    px[6, 25] = co[1]
    px[25, 25] = co[1]
    px[26, 25] = co[0]

    # 5. Wide circular cutaway opening, dark concave interior & plain blue padded seat
    ocx, ocy = 15.5, 15.8
    rx_out, ry_out = 9.8, 8.8
    rx_in, ry_in = 6.6, 5.6

    def in_outer_rim(x: int, y: int) -> bool:
        return ((x - ocx) / rx_out) ** 2 + ((y - ocy) / ry_out) ** 2 <= 1.0

    def in_opening(x: int, y: int) -> bool:
        return ((x - ocx) / rx_in) ** 2 + ((y - ocy) / ry_in) ** 2 < 1.0

    # Concave dark steel interior behind seat
    for y in range(9, 23):
        for x in range(8, 24):
            if not in_opening(x, y):
                continue
            if y <= 12:
                px[x, y] = st[0]
            elif x >= 21:
                px[x, y] = st[0]
            elif x in (10, 15, 19):
                px[x, y] = st[2]  # inner structural ribs
            else:
                px[x, y] = st[1]

    # Plain blue padded seat inside cutaway (upright backrest + projecting 3/4 seat cushion)
    for y in range(12, 22):
        for x in range(10, 22):
            if not in_opening(x, y):
                continue
            # Upright blue backrest pad (x=11..20, y=12..16)
            if 12 <= y <= 16:
                if x < 11 or x > 20:
                    continue
                if y == 12 and x in (11, 20):
                    continue
                if y == 12 or x in (11, 20) or (y == 13 and x in (12, 19) and False):
                    px[x, y] = bl[0]
                else:
                    if x <= 14 and y <= 14:
                        px[x, y] = bl[4]
                    elif x == 15 and y in (14, 15):
                        px[x, y] = bl[1]  # vertical upholstery seam
                    elif x <= 15:
                        px[x, y] = bl[3]
                    elif x <= 17:
                        px[x, y] = bl[2]
                    else:
                        px[x, y] = bl[1]
            # Tuck crease between backrest and seat bottom (y=17)
            elif y == 17:
                if 11 <= x <= 20:
                    px[x, y] = bl[0] if x in (11, 20) else bl[1]
            # Horizontal 3/4 top sitting surface of blue cushion (y=18..19, x=10..21)
            elif y in (18, 19):
                if x in (10, 21):
                    px[x, y] = bl[0]
                elif y == 18 and 12 <= x <= 15:
                    px[x, y] = bl[5]
                elif x <= 16:
                    px[x, y] = bl[4]
                elif x <= 18:
                    px[x, y] = bl[3]
                else:
                    px[x, y] = bl[2]
            # Front cushion thickness / bolster edge (y=20..21)
            elif y == 20:
                if x in (10, 21):
                    px[x, y] = bl[0]
                elif x <= 15:
                    px[x, y] = bl[2]
                else:
                    px[x, y] = bl[1]
            elif y == 21:
                if x in (10, 21):
                    px[x, y] = bl[0]
                elif x <= 15:
                    px[x, y] = bl[1]
                else:
                    px[x, y] = bl[0]

    # 6. Thick brass flange rim with bolts around its perimeter
    rim_interior = set()
    for y in range(6, 26):
        for x in range(5, 27):
            if not in_outer_rim(x, y) or in_opening(x, y):
                continue
            is_rim_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not in_outer_rim(nx, ny) or in_opening(nx, ny):
                    is_rim_border = True
                    break
            if is_rim_border:
                px[x, y] = yl[0]
            else:
                rim_interior.add((x, y))
                dx = x - ocx
                dy = y - ocy
                lit = (-0.65 * dx - 0.75 * dy) / 9.5
                if lit > 0.42:
                    px[x, y] = yl[4]
                elif lit > 0.05:
                    px[x, y] = yl[3]
                elif lit > -0.35:
                    px[x, y] = yl[2]
                else:
                    px[x, y] = yl[1]

    # 10 evenly spaced brass bolts around the rim
    bolts = [
        (13, 9), (18, 9),
        (8, 12), (23, 12),
        (7, 17), (24, 17),
        (10, 21), (21, 21),
        (14, 23), (17, 23),
    ]
    for bx, by in bolts:
        if (bx, by) in rim_interior:
            px[bx, by] = yl[5] if (bx < 16 and by <= 17) or by == 9 else yl[4]
            if (bx, by + 1) in rim_interior:
                px[bx, by + 1] = yl[1]

    return img


def draw_sunken_helm_silt_bank() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    yl = PAL["yellow"]
    fw = PAL["floorwood"]
    ib = PAL["ibushi"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    cmap = {
        ".": (0, 0, 0, 0),
        # Bronze helmet & side wings
        "H": fw[0],
        "W": yl[0],
        "1": yl[1],
        "f": fw[2],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
        "5": yl[5],
        # Dark visor / interior opening
        "E": ink[0],
        # Grey mud mound / silt bank (3/4 top surface + front slope)
        "M": ib[0],
        "e": ib[1],
        "d": ib[2],
        "c": ib[3],
        "b": ib[4],
        "a": ib[5],
        # Contact shadow
        "S": asp[0],
    }

    rows = [
        ".....WW.........................",
        "....W54W......HHHHH.............",
        "....W543W...HH44432HH...........",
        "...WW1432W.H455443321H..........",
        "...W54313W.H454433321fH.........",
        "...WW32132WH343333221fH..WW.....",
        "....W432243H444422211fH.W43W....",
        ".....WW2132HEEE4433321HW321W....",
        "....MMMWW11HEEE43EEE32H221WMM...",
        "..MMabbcMWWH43232EEE21H11WMbcMM.",
        ".MabbbcccMeH321EEE3221HMMabbcccM",
        "MabbccccdcMH21fEEE221fHMabbccdcM",
        "MccddccbaabccMabbbcc1fMbbbccdddM",
        "MddddcccbbbbccbbbbccbcccccdddddM",
        ".MeddddddcddddddddddddddddddddeM",
        "..MSSSSSSSSSSSSSSSSSSSSSSSSSSSM.",
    ]

    if len(rows) != h:
        raise ValueError(f"Expected {h} rows, got {len(rows)}")

    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}")
        for x, ch in enumerate(row):
            px[x, y] = cmap[ch]

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lost-copper-bathysphere-seat", (32, 32), draw_bathysphere_seat()),
        ("fa-sunken-helm-silt-bank", (32, 16), draw_sunken_helm_silt_bank()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()