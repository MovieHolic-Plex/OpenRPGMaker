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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img, x, y, color):
    if color is None:
        return
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def draw_row_map(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, token in enumerate(row):
            if token in cmap and cmap[token] is not None:
                pset(img, x0 + dx, y0 + dy, cmap[token])


def draw_swimming_flipper(img, x0, y0):
    b = PAL["blue"]
    n = PAL["navy"]
    cmap = {
        ".": None,
        "0": b[0],
        "1": b[1],
        "2": b[2],
        "3": b[3],
        "4": b[4],
        "5": b[5],
        "n": n[0],
        "m": n[1],
    }
    # 20x6 horizontal flipper: open heel strap loop on left, raised 3D foot pocket,
    # narrow ankle waist, and flaring ribbed swimming fin blade with V-notched tip on right.
    rows = [
        "...0000....00000000.",
        ".004nm50000554444550",
        "03.nn25445433232320.",
        "0203244333324343420.",
        ".0022210000034333340",
        "...0000.....0000000.",
    ]
    draw_row_map(img, x0, y0, rows, cmap)


def make_flipper_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque ground contact shadows
    hline(img, 12, 43, 23, sh1)
    hline(img, 5, 8, 28, sh1)
    hline(img, 6, 45, 29, sh1)
    hline(img, 8, 43, 29, sh0)
    hline(img, 9, 42, 30, sh1)
    hline(img, 13, 38, 30, sh0)

    # 2. Far runner visible beneath the elevated sled bed (leaving y=24 air gap)
    hline(img, 11, 43, 22, w[2])
    hline(img, 11, 43, 23, st[0])
    # Far stanchions offset +3px right in 3/4 depth
    for fx in (17, 30, 42):
        pset(img, fx, 22, w[1])
        pset(img, fx + 1, 22, w[0])

    # 3. Far runner front scroll curl (top-left)
    far_curl = [
        "..000..",
        ".0c540.",
        "0c4030.",
        "0c0s20.",
        "05300..",
        "04320..",
        ".04322.",
        "..0032.",
        "....00.",
    ]
    curl_map = {
        ".": None,
        "0": w[0],
        "1": w[1],
        "2": w[2],
        "3": w[3],
        "4": w[4],
        "5": w[5],
        "6": w[6],
        "c": cd[5],
        "d": cd[6],
        "s": st[3],
    }
    draw_row_map(img, 6, 3, far_curl, curl_map)

    # Diagonal front wooden pull-bar linking far runner curl (7,8) to near runner curl (4,14)
    pull_bar = [
        "..0c0",
        ".0c30",
        ".040.",
        "0c30.",
        "040..",
    ]
    draw_row_map(img, 4, 9, pull_bar, curl_map)

    # 4. Slatted oak cargo bed in 3/4 top-down view (x=11..45, y=5..21)
    hline(img, 12, 44, 5, w[0])

    slat_specs = [
        (6, 7),
        (9, 10),
        (12, 14),
        (16, 18),
    ]
    batten_xs = [(14, 16), (27, 29), (40, 42)]

    for y_top, y_bot in slat_specs:
        vline(img, 11, y_top, y_bot, w[0])
        vline(img, 45, y_top, y_bot, w[0])
        for y in range(y_top, y_bot + 1):
            for x in range(12, 45):
                if y == y_top:
                    col = cd[5] if x < 24 else (w[6] if x < 37 else w[5])
                elif y == 18:
                    col = cd[5] if x < 26 else (w[6] if x < 38 else w[5])
                else:
                    col = w[5] if x < 25 else (w[4] if x < 38 else w[3])
                pset(img, x, y, col)

    # Wood grain texture & steel bolt heads on exposed slat ends
    grain_pts = [
        (13, 7, w[4]), (17, 6, w[5]), (37, 7, w[3]), (42, 6, w[4]),
        (14, 10, w[3]), (40, 10, w[3]), (43, 9, w[4]),
        (13, 13, w[4]), (17, 14, w[3]), (39, 13, w[3]), (43, 14, w[2]),
        (14, 17, w[4]), (18, 17, w[4]), (39, 17, w[3]), (43, 17, w[3]),
    ]
    for gx, gy, gcol in grain_pts:
        pset(img, gx, gy, gcol)

    for bx in (15, 41):
        for by in (7, 10, 13, 17):
            pset(img, bx, by, st[3])
            pset(img, bx - 1, by, w[3])
    pset(img, 28, 17, st[3])

    # 1px slat gaps showing cross-battens underneath
    for gy in (8, 11, 15):
        pset(img, 12, gy, w[0])
        pset(img, 44, gy, w[0])
        hline(img, 13, 43, gy, w[0])
        for bx1, bx2 in batten_xs:
            hline(img, bx1, bx2, gy, w[1])

    # Front vertical face of sled bed (y=19..21)
    vline(img, 11, 19, 20, w[0])
    vline(img, 45, 19, 20, w[0])
    for x in range(12, 45):
        pset(img, x, 19, w[3] if x < 31 else w[2])
        pset(img, x, 20, w[2] if x < 28 else w[1])
    for bx1, bx2 in batten_xs:
        hline(img, bx1, bx2, 19, w[4])
        hline(img, bx1, bx2, 20, w[3])
        pset(img, bx1 - 1, 19, w[1])
        pset(img, bx2 + 1, 19, w[1])
        pset(img, (bx1 + bx2) // 2, 20, st[2])
    hline(img, 12, 44, 21, w[0])

    # 5. Near runner straight beam (x=10..42, y=25..29) & tail kick-up
    hline(img, 10, 42, 25, w[0])
    for x in range(10, 43):
        pset(img, x, 26, cd[5] if x < 25 else w[5])
        pset(img, x, 27, w[4] if x < 27 else w[3])
        pset(img, x, 28, st[3] if x < 25 else st[2])
        pset(img, x, 29, st[0])

    # Rear runner tail kick-up (x=43..45)
    tail_rows = [
        ".00",
        "053",
        "530",
        "3t0",
        "u0.",
        "k..",
    ]
    tail_map = {
        ".": None,
        "0": w[0],
        "3": w[3],
        "5": w[5],
        "t": st[1],
        "u": st[2],
        "k": st[0],
    }
    draw_row_map(img, 43, 23, tail_rows, tail_map)

    # Three sturdy near stanchions with steel brackets connecting bed (y=21) to runner (y=26)
    for sx in (13, 26, 39):
        for sy in range(22, 26):
            pset(img, sx, sy, w[0])
            pset(img, sx + 1, sy, w[4] if sy < 24 else w[3])
            pset(img, sx + 2, sy, w[2])
            pset(img, sx + 3, sy, w[0])
        pset(img, sx + 1, 22, st[3])
        pset(img, sx + 2, 22, st[1])
        pset(img, sx + 1, 25, st[3])
        pset(img, sx + 2, 25, st[1])

    # Near runner large front scroll curl (x=2..9, y=13..28) + iron gooseneck brace
    near_curl = [
        "..0000....",
        ".0dd50....",
        "0d530430..",
        "0d3..0v20.",
        "0c3...000.",
        "0c04..kkk.",
        "0544.kqqba",
        ".0c0kqkk..",
        ".0c550....",
        "..0530....",
        "...03a0...",
        "....c4b0..",
        "....0c4b00",
        ".....04bbk",
        "......kbbk",
        ".......kkk",
    ]
    near_map = {
        ".": None,
        "0": w[0],
        "2": w[2],
        "3": w[3],
        "4": w[4],
        "5": w[5],
        "c": cd[5],
        "d": cd[6],
        "k": st[0],
        "a": st[2],
        "b": st[3],
        "q": st[4],
        "v": st[4],
    }
    draw_row_map(img, 2, 13, near_curl, near_map)

    # Seamless join between front curl and horizontal runner at x=8..10
    pset(img, 9, 24, w[0])
    pset(img, 8, 25, cd[5])
    pset(img, 9, 25, cd[5])
    pset(img, 8, 26, w[4])
    pset(img, 9, 26, w[4])
    pset(img, 8, 27, st[3])
    pset(img, 9, 27, st[3])
    pset(img, 8, 28, st[0])
    pset(img, 9, 28, st[0])

    # 6. Pair of blue swimming flippers lying flat side-by-side on top of the sled bed
    # Contact shadows cast onto the oak slats directly below each flipper
    hline(img, 18, 34, 10, w[2])
    hline(img, 19, 34, 11, w[0])
    hline(img, 21, 37, 17, w[2])
    hline(img, 22, 37, 18, w[3])

    draw_swimming_flipper(img, 16, 5)
    draw_swimming_flipper(img, 19, 12)

    return img


def make_wave_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cd = PAL["cedar"]
    cr = PAL["cream"]
    bl = PAL["blue"]
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque ground contact shadows under both rockers
    hline(img, 11, 25, 23, sh1)
    hline(img, 13, 23, 24, sh0)
    hline(img, 6, 25, 29, sh1)
    hline(img, 9, 22, 29, sh0)
    hline(img, 7, 23, 30, sh1)
    hline(img, 9, 21, 30, sh0)

    cmap = {
        ".": None,
        "0": cd[0],
        "1": cd[1],
        "2": cd[2],
        "3": cd[3],
        "4": cd[4],
        "5": cd[5],
        "6": cd[6],
        "p": cr[5],
        "q": cr[6],
        "B": bl[0],
        "d": bl[1],
        "m": bl[2],
        "b": bl[3],
        "l": bl[4],
        "h": bl[5],
    }

    # 2. Far wave-shaped wooden rocker (x=8..29, y=16..23)
    far_rocker = [
        "..................000.",
        "..................pq50",
        ".................00430",
        "00...............0p40.",
        "040.............0032..",
        ".03200000p0000004420..",
        "..00233333222333220...",
        "....0000000000000.....",
    ]
    draw_row_map(img, 8, 16, far_rocker, cmap)
    pset(img, 17, 20, cd[0])
    pset(img, 18, 20, cd[0])

    # 3. Far legs descending onto the far rocker
    for y in range(16, 21):
        pset(img, 21, y, cd[0])
        pset(img, 22, y, cd[3])
        pset(img, 23, y, cd[2])
        pset(img, 24, y, cd[0])
    pset(img, 22, 21, cd[3])
    pset(img, 23, 21, cd[2])

    for y in range(19, 22):
        pset(img, 11, y, cd[0])
        pset(img, 12, y, cd[2])
        pset(img, 13, y, cd[1])
        pset(img, 14, y, cd[0])

    # 4. Slatted whitewashed-wood backrest with wave-crested top rail & open slat gaps
    backrest = [
        ".......0000..",
        "....000qp50..",
        ".000qp65430..",
        "0qp500p0040..",
        "0p0.0p0.040..",
        "0p0.060.040..",
        "05p005p00340.",
        ".0p0.0p0.040.",
        ".0p0.060.040.",
        ".0p0.050.0340",
        ".0p000p4430..",
        ".0p454430....",
        "..0p430......",
        "..0p40.......",
        "...0540......",
        "...0540......",
        "...0540......",
    ]
    draw_row_map(img, 2, 2, backrest, cmap)

    # 5. Wooden seat frame / apron in 3/4 view
    hline(img, 6, 19, 19, cd[4])
    hline(img, 6, 13, 19, cd[5])
    pset(img, 5, 19, cd[0])
    pset(img, 20, 19, cd[0])
    hline(img, 6, 19, 20, cd[0])

    apron_right = [
        ".....20",
        "....20.",
        "..320..",
        ".320...",
        "430....",
    ]
    draw_row_map(img, 19, 14, apron_right, cmap)

    # 6. Plump deep blue seat cushion in 3/4 top-down view (x=7..24, y=11..18)
    cushion = [
        "......BBBBBBBBBB..",
        "....BBhhhhhhhllBB.",
        "...BhhhhhlllllllmB",
        ".BBhhllhlllhllmmB",
        "BBhllllmlllmllbdds",
        "BbbbbbmmmmmmmmmdB.",
        "BmmmmmmddddddBB...",
        "BBBBBBBBBBBB......",
    ]
    cushion_map = dict(cmap)
    cushion_map["s"] = bl[0]
    draw_row_map(img, 7, 11, cushion, cushion_map)

    # 7. Front cross-stretcher & near wooden chair legs (leaving open space under seat)
    pset(img, 20, 21, cd[0])
    pset(img, 21, 21, cd[3])
    pset(img, 21, 22, cd[0])
    pset(img, 22, 20, cd[3])

    # Near-back leg (angled slightly back onto near wave rocker)
    for y in (20, 21, 22):
        pset(img, 6, y, cd[0])
        pset(img, 7, y, cd[5])
        pset(img, 8, y, cd[3])
        pset(img, 9, y, cd[0])
    for y in (23, 24, 25):
        pset(img, 5, y, cd[0])
        pset(img, 6, y, cd[5])
        pset(img, 7, y, cd[3])
        pset(img, 8, y, cd[0])

    # Near-front leg (angled slightly forward onto near wave rocker)
    for y in (20, 21, 22):
        pset(img, 17, y, cd[0])
        pset(img, 18, y, cd[5])
        pset(img, 19, y, cd[3])
        pset(img, 20, y, cd[0])
    for y in (23, 24, 25):
        pset(img, 18, y, cd[0])
        pset(img, 19, y, cd[5])
        pset(img, 20, y, cd[3])
        pset(img, 21, y, cd[0])

    # 8. Near wave-shaped wooden rocker with sculpted wave crests & curling front wave scroll
    near_rocker = [
        ".....................000..",
        ".00..................qqp0.",
        "0qp0.................00540",
        "050...................p543",
        ".0455.................0432",
        ".0245400qp00qp000544p4200.",
        "..00235444544344333200....",
        "....0003333322222000......",
        ".......0000000000.........",
    ]
    draw_row_map(img, 2, 21, near_rocker, cmap)
    pset(img, 27, 23, cd[0])
    pset(img, 27, 24, cd[0])
    pset(img, 26, 25, cd[0])
    pset(img, 10, 25, cd[0])
    pset(img, 11, 25, cd[0])
    pset(img, 14, 25, cd[0])
    pset(img, 15, 25, cd[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-flipper-sled", (48, 32), make_flipper_sled()),
        ("fa-harbor-wave-rocker", (32, 32), make_wave_rocker()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()