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


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def paint_rows(img, y_start, rows, cmap):
    for dy, row_x, pattern in rows:
        y = y_start + dy
        for dx, ch in enumerate(pattern):
            if ch != ".":
                put(img, row_x + dx, y, cmap[ch])


def draw_griddle_stones():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    c = PAL["concrete"]
    k = PAL["kuro"]
    cr = PAL["cream"]
    ch = PAL["cha"]
    rd = PAL["red"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Recessed hearth bed filled with dark ash and glowing orange/red coals
    cx, cy, rx, ry = 15.5, 15.5, 11.5, 6.2
    for y in range(9, 23):
        for x in range(4, 28):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if (x + y) % 3 == 0:
                    put(img, x, y, asp[0])
                elif d2 > 0.78:
                    put(img, x, y, rd[0])
                else:
                    put(img, x, y, og[0])

    # Lumpy glowing ember clusters inside the stone ring (left, right, back & stone gaps)
    ember_map = {
        "a": asp[1],
        "0": rd[0],
        "1": rd[1],
        "2": rd[2],
        "3": rd[3],
        "o": og[2],
        "O": og[3],
        "B": og[4],
        "H": og[5],
        "Y": yl[4],
    }
    ember_rows = [
        (0, 8, "12oO21a12Oo321"),
        (1, 6, "12oOB212o3212oBO21"),
        (2, 6, "2oBHO3o21a12oOBBo21"),
        (3, 6, "oBHYB21.....12oBHBo"),
        (4, 5, "1oOBBo2.......2oOYBO1"),
        (5, 5, "2BYHBo1.......1oBHB32"),
        (6, 5, "1oOBO2a.......a2oOBo1"),
        (7, 5, "a2oYB31.......13BHBo2"),
        (8, 6, "12oBO21.....12OBo21"),
        (9, 7, "a12oO321a123Oo21a"),
        (10, 9, "12oO2a1a2Oo21"),
    ]
    paint_rows(img, 10, ember_rows, ember_map)

    # 2. Low ring of 10 squat grey hearth stones (3/4 top-down: lit top plane + shaded front face)
    stone_map = {
        "0": c[0],
        "1": c[1],
        "2": c[2],
        "3": c[3],
        "4": c[4],
        "5": c[5],
    }

    # Back-center stone
    paint_rows(img, 7, [
        (0, 13, "000000"),
        (1, 12, "0555430"),
        (2, 12, "0443320"),
        (3, 12, "0222110"),
    ], stone_map)

    # Back-left stone
    paint_rows(img, 8, [
        (0, 7, "00000"),
        (1, 5, "00554300"),
        (2, 5, "04433210"),
        (3, 6, "022110"),
    ], stone_map)

    # Back-right stone
    paint_rows(img, 8, [
        (0, 20, "00000"),
        (1, 19, "05443200"),
        (2, 19, "03322110"),
        (3, 20, "022110"),
    ], stone_map)

    # Upper-left stone
    paint_rows(img, 10, [
        (0, 3, "000"),
        (1, 2, "05540"),
        (2, 2, "054320"),
        (3, 2, "03220"),
        (4, 3, "000"),
    ], stone_map)

    # Upper-right stone
    paint_rows(img, 10, [
        (0, 26, "000"),
        (1, 25, "05440"),
        (2, 25, "043210"),
        (3, 26, "02110"),
        (4, 26, "000"),
    ], stone_map)

    # Lower-left stone
    paint_rows(img, 14, [
        (0, 2, "000"),
        (1, 1, "05540"),
        (2, 1, "05430"),
        (3, 1, "04320"),
        (4, 1, "03210"),
        (5, 1, "02210"),
        (6, 2, "000"),
    ], stone_map)

    # Lower-right stone
    paint_rows(img, 14, [
        (0, 27, "000"),
        (1, 26, "05430"),
        (2, 26, "04320"),
        (3, 26, "03210"),
        (4, 26, "02110"),
        (5, 26, "02110"),
        (6, 27, "000"),
    ], stone_map)

    # Front-left stone (clear top plane y=19..20 above front face y=21..23)
    paint_rows(img, 18, [
        (0, 5, "0000"),
        (1, 4, "055430"),
        (2, 3, "05544320"),
        (3, 3, "04333210"),
        (4, 3, "02221110"),
        (5, 4, "022110"),
        (6, 5, "0000"),
    ], stone_map)

    # Front-right stone (clear top plane y=19..20 above front face y=21..23)
    paint_rows(img, 18, [
        (0, 23, "000"),
        (1, 22, "054430"),
        (2, 20, "04433220"),
        (3, 20, "03322210"),
        (4, 20, "02211110"),
        (5, 21, "021110"),
        (6, 22, "0000"),
    ], stone_map)

    # Front-center stone supporting the front edge of the thin iron plate
    paint_rows(img, 20, [
        (0, 12, "04443320"),
        (1, 11, "044333210"),
        (2, 11, "022211110"),
        (3, 11, "02211110"),
        (4, 12, "0111110"),
        (5, 13, "00000"),
    ], stone_map)

    # Warm ember peeks in crevices between the front stones (asymmetric, not a strip)
    put(img, 11, 19, og[3])
    put(img, 11, 20, rd[2])
    put(img, 20, 19, rd[2])

    # 3. Thin flat iron plate laid across the stones (square foreshortened to 14x9, 1px front rim)
    iron_map = {
        "0": k[0],
        "1": k[1],
        "2": k[2],
        "3": k[3],
        "4": k[4],
        "5": k[5],
    }
    paint_rows(img, 11, [
        (0, 10, "000000000000"),
        (1, 9,  "0555544443320"),
        (2, 9,  "0544444333420"),
        (3, 9,  "0433333334320"),
        (4, 9,  "0433333343320"),
        (5, 9,  "0333333332220"),
        (6, 9,  "0311111222220"),
        (7, 9,  "0222222111110"),
        (8, 10, "000000000000"),
    ], iron_map)

    # 4. Single round flatbread on the iron plate (offset slightly left, blistered dough texture)
    bread_map = {
        "0": cr[0],
        "2": cr[2],
        "3": cr[3],
        "4": cr[4],
        "5": cr[5],
        "6": cr[6],
        "b": ch[4],
        "s": k[1],
    }
    paint_rows(img, 11, [
        (0, 12, "00000"),
        (1, 11, "0665540"),
        (2, 10, "066b55430"),
        (3, 10, "05554b430"),
        (4, 11, "0434420s"),
        (5, 12, "00000s"),
    ], bread_map)

    # 5. Soft opaque 1px contact shadow beneath the bottom/right base of the stone ring
    shadow_targets = []
    for y in range(20, 27):
        for x in range(1, 31):
            if img.getpixel((x, y))[3] == 0 and img.getpixel((x, y - 1))[3] == 255:
                col = ink[0] if 7 <= x <= 24 else pav[0]
                shadow_targets.append((x, y, col))
    for y in range(16, 23):
        for x in range(28, 32):
            if img.getpixel((x, y))[3] == 0 and img.getpixel((x - 1, y))[3] == 255:
                shadow_targets.append((x, y, pav[0]))
    for x, y, col in shadow_targets:
        put(img, x, y, col)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_griddle_stones()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-griddle-stones.png"))


if __name__ == "__main__":
    main()