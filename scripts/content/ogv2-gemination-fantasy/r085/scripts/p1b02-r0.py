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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def paint_rows(img, x0, y0, rows, cmap):
    if not rows:
        return
    expected_w = len(rows[0])
    for dy, row in enumerate(rows):
        if len(row) != expected_w:
            raise ValueError(f"Row {dy} width {len(row)} != {expected_w}")
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == " ":
                put(img, x0 + dx, y0 + dy, (0, 0, 0, 0))
            elif ch in cmap:
                put(img, x0 + dx, y0 + dy, cmap[ch])
            else:
                raise KeyError(f"Unmapped pixel key {ch!r}")


def stamp_drop_shadow(img, x0, y0, rows, dark_col, soft_col):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch not in (".", " "):
                put(img, x0 + dx + 1, y0 + dy + 1, soft_col)
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch not in (".", " "):
                put(img, x0 + dx, y0 + dy + 1, dark_col)


def draw_copper_leaf_print_roller():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    s0 = PAL["ink"][0]
    s1 = PAL["asphalt"][1]
    wood = PAL["wood"]
    steel = PAL["steel"]
    copper = PAL["aka"]
    leaf_ramp = PAL["foliage"]

    # Ground contact shadows under both oak feet and beneath the drum
    hline(img, 4, 10, 25, s0)
    hline(img, 3, 11, 26, s1)
    hline(img, 37, 43, 25, s0)
    hline(img, 36, 44, 26, s1)
    hline(img, 12, 35, 21, s0)
    hline(img, 13, 34, 22, s1)

    foot_map = {str(i): wood[i] for i in range(7)}
    foot_map.update({
        "s": steel[0],
        "m": steel[2],
        "h": steel[4],
        "k": steel[6],
    })

    left_foot = [
        ".000000.",
        "05555440",
        "06665540",
        "06650000",
        "051skkkh",
        "051shhhm",
        "041smmms",
        "06650000",
        "05544330",
        "06665540",
        "05545540",
        "06666540",
        "04433320",
        "04343320",
        "04315320",
        "03343220",
        "02222110",
        ".000000.",
    ]

    right_foot = [
        ".000000.",
        "05544430",
        "06555430",
        "00005540",
        "hkkks240",
        "mhhhs230",
        "smmms130",
        "00005430",
        "04433320",
        "05554430",
        "05443430",
        "06555430",
        "03332210",
        "03232210",
        "03214210",
        "02232110",
        "02111110",
        ".000000.",
    ]

    paint_rows(img, 3, 8, left_foot, foot_map)
    paint_rows(img, 37, 8, right_foot, foot_map)

    green_leaf = [
        "..0111113111110..",
        ".023322452222210.",
        "04554545634433210",
        ".055444563333210.",
        ".045454563443210.",
        "..0554456333210..",
        "...00445633200...",
        ".....0556320.....",
        "......00600......",
        "........0........",
    ]
    leaf_map = {str(i): leaf_ramp[i] for i in range(7)}
    stamp_drop_shadow(img, 15, 21, green_leaf, s0, s1)
    paint_rows(img, 15, 21, green_leaf, leaf_map)

    copper_drum = [
        "..0000000000000000000000..",
        ".045555555555544444444430.",
        "04666666666666655555555430",
        "05777777777677766666665540",
        "05767777777666666566655540",
        "04656666665655555455555430",
        "04545555545545444344444330",
        "03545555456544544344443320",
        "03434444545435433233333220",
        "03434443444343333233332210",
        "02323333343333222122222210",
        "02322222232222221122221110",
        "01212221121111111111111110",
        "01211111111111111111111110",
        "01322222222222221122211110",
        ".022221111111111111211110.",
        "..0000000000000000000000..",
    ]
    drum_map = {str(i): copper[i] for i in range(8)}
    paint_rows(img, 11, 4, copper_drum, drum_map)

    return img


def draw_honey_dipped_pinecones():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    s0 = PAL["ink"][0]
    s1 = PAL["asphalt"][1]
    stone = PAL["stone"]
    wood = PAL["wood"]
    honey = PAL["orange"]

    # Ground contact shadow underneath shallow square tray
    hline(img, 4, 27, 29, s0)
    hline(img, 3, 28, 30, s1)
    put(img, 2, 28, s1)
    put(img, 29, 28, s1)
    put(img, 3, 29, s1)
    put(img, 28, 29, s1)

    # Shallow square stoneware tray in strict 3/4 top-down perspective
    hline(img, 4, 27, 13, stone[0])
    put(img, 3, 14, stone[0])
    hline(img, 4, 19, 14, stone[5])
    hline(img, 20, 27, 14, stone[4])
    put(img, 28, 14, stone[0])

    for y in range(15, 19):
        put(img, 3, y, stone[0])
        put(img, 4, y, stone[6])
        put(img, 5, y, stone[2])
        fill_c = stone[2] if y == 15 else stone[3]
        hline(img, 6, 25, y, fill_c)
        put(img, 26, y, stone[4])
        put(img, 27, y, stone[4])
        put(img, 28, y, stone[0])

    for y in range(19, 24):
        put(img, 2, y, stone[0])
        put(img, 3, y, stone[6])
        put(img, 4, y, stone[2])
        hline(img, 5, 17, y, stone[4])
        hline(img, 18, 26, y, stone[5])
        put(img, 27, y, stone[5])
        put(img, 28, y, stone[4])
        put(img, 29, y, stone[0])

    # Pooled amber honey drips inside tray floor around pinecone bases
    draw.rectangle([5, 18, 13, 20], fill=honey[3])
    hline(img, 6, 12, 20, honey[2])
    draw.rectangle([18, 18, 26, 20], fill=honey[3])
    hline(img, 19, 25, 20, honey[2])
    draw.rectangle([9, 21, 22, 23], fill=honey[3])
    hline(img, 11, 20, 23, honey[2])
    put(img, 8, 22, honey[4])
    put(img, 23, 22, honey[4])

    # Front rim top plane and shallow front vertical tray face
    put(img, 2, 24, stone[0])
    put(img, 3, 24, stone[6])
    hline(img, 4, 26, 24, stone[2])
    hline(img, 27, 28, 24, stone[4])
    put(img, 29, 24, stone[0])

    put(img, 2, 25, stone[0])
    hline(img, 3, 20, 25, stone[6])
    hline(img, 21, 28, 25, stone[5])
    put(img, 29, 25, stone[0])

    put(img, 2, 26, stone[0])
    hline(img, 3, 6, 26, stone[4])
    hline(img, 7, 21, 26, stone[3])
    hline(img, 22, 28, 26, stone[2])
    put(img, 29, 26, stone[0])

    put(img, 2, 27, stone[0])
    hline(img, 3, 5, 27, stone[3])
    hline(img, 6, 20, 27, stone[2])
    hline(img, 21, 28, 27, stone[1])
    put(img, 29, 27, stone[0])

    hline(img, 3, 28, 28, stone[0])

    cone_map = {str(i): wood[i] for i in range(7)}
    cone_map.update({
        "a": honey[0],
        "b": honey[1],
        "c": honey[2],
        "d": honey[3],
        "e": honey[4],
        "f": honey[5],
    })

    left_cone = [
        "....aaa....",
        "...affea...",
        "..affeeda..",
        "..afeeeda..",
        ".aeffeedca.",
        ".aeffeedca.",
        "aaefeeddcaa",
        "aeedddccbaa",
        "aefa15aeeba",
        ".aa6541aeba",
        "06541651aa0",
        ".031653130.",
        "06525432420",
        ".031211320.",
        "05431652320",
        ".032143120.",
        "..0432210..",
        "...00000...",
    ]

    right_cone = [
        "....aaa....",
        "...affea...",
        "..affeeda..",
        "..afeeeda..",
        ".aeffeedca.",
        ".aeffddcca.",
        "aaefeddccaa",
        "aeedddcbbaa",
        "aefea51adca",
        ".aefa541aa.",
        "05aa6531420",
        ".031542130.",
        "06525431420",
        ".031211220.",
        "05431542310",
        ".032143110.",
        "..0432210..",
        "...00000...",
    ]

    front_cone = [
        "....aaaa....",
        "...affeea...",
        "..afffeeda..",
        "..afeeedda..",
        ".aeffeeddca.",
        "aaeffeeddcaa",
        "aaeeedddccba",
        "aefea1aefdca",
        ".aeea65aefba",
        "065aa541aeba",
        ".0426531aa0.",
        "065254265320",
        ".0313213210.",
        "054165315420",
        ".0323421310.",
        "054216524310",
        ".0321431210.",
        "..04322210..",
        "...000000...",
    ]

    paint_rows(img, 4, 2, left_cone, cone_map)
    paint_rows(img, 17, 2, right_cone, cone_map)
    paint_rows(img, 10, 5, front_cone, cone_map)

    return img


def draw_chamomile_salve_wheelbarrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    s0 = PAL["ink"][0]
    s1 = PAL["asphalt"][1]
    green = PAL["green"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    ceramic = PAL["coolwhite"]
    yellow = PAL["yellow"]

    # Ground contact shadow underneath the wooden wheel
    hline(img, 17, 30, 29, s0)
    hline(img, 16, 31, 30, s1)
    put(img, 15, 29, s1)
    put(img, 32, 29, s1)

    # Rear-right green fork strut connecting handle collar to wheel axle
    for dy, (x_l, c_mid) in enumerate([
        (32, green[2]),
        (31, green[2]),
        (30, green[2]),
        (30, green[1]),
        (29, green[1]),
        (29, green[1]),
        (29, green[1]),
    ]):
        y = 18 + dy
        put(img, x_l, y, green[0])
        put(img, x_l + 1, y, c_mid)
        put(img, x_l + 2, y, c_mid)
        put(img, x_l + 3, y, green[0])
    hline(img, 29, 32, 25, green[0])

    # Single 3/4 spoked wooden wheel centered below the ceramic bowl
    wheel_map = {str(i): wood[i] for i in range(7)}
    wheel_map.update({
        "s": steel[1],
        "m": steel[2],
        "h": steel[4],
        "k": steel[6],
    })
    wooden_wheel = [
        "...00000000...",
        ".006655554400.",
        ".065400000430.",
        "06540  54  030",
        "06530  53  020",
        "0543055kh43020",
        "0542043ms32020",
        "04320  43  010",
        "04320  42  010",
        ".032300000210.",
        ".003223322100.",
        "...00000000...",
    ]
    paint_rows(img, 17, 19, wooden_wheel, wheel_map)

    # Front-left green fork strut bolting onto wheel axle without blocking spoke holes
    front_strut = [
        (17, 13, 16, green[4]),
        (18, 14, 17, green[4]),
        (19, 14, 17, green[3]),
        (20, 15, 18, green[3]),
        (21, 16, 19, green[3]),
        (22, 17, 20, green[3]),
        (23, 18, 21, green[3]),
        (24, 19, 23, green[4]),
    ]
    for y, xl, xr, col in front_strut:
        put(img, xl, y, green[0])
        hline(img, xl + 1, xr - 1, y, col)
        put(img, xr, y, green[0])
    hline(img, 20, 23, 25, green[0])

    # Two short green handles flanking the white ceramic mixing bowl
    green_map = {str(i): green[i] for i in range(6)}
    left_handle = [
        "..000000...",
        ".055000000.",
        "0555444443.",
        "0445555554.",
        "02233333333",
        ".0001111112",
        "....0000000",
    ]
    right_handle = [
        "...000000..",
        ".000000440.",
        ".3444444440",
        ".3444444330",
        "22222222110",
        "2111111000.",
        "0000000....",
    ]
    paint_rows(img, 2, 10, left_handle, green_map)
    paint_rows(img, 35, 10, right_handle, green_map)

    # Green cradle brackets embracing lower sides of bowl
    hline(img, 14, 18, 19, green[3])
    hline(img, 14, 18, 20, green[0])
    hline(img, 29, 33, 19, green[2])
    hline(img, 29, 33, 20, green[0])

    # White ceramic mixing bowl in 3/4 view
    bowl_map = {str(i): ceramic[i] for i in range(6)}
    bowl_map["y"] = yellow[3]
    ceramic_bowl = [
        ".......00000000000000.......",
        "....00055555554444443000....",
        "..00554222yyyyyyyyyy234400..",
        ".05532yyyyyyyyyyyyyyyy23440.",
        "0553yyyyyyyyyyyyyyyyyyyy3430",
        "055yyyyyyyyyyyyyyyyyyyyyy430",
        ".0554yyyyyyyyyyyyyyyyyy3440.",
        "..0555544yyyyyyyyyy4444430..",
        "..035555555555444444443220..",
        "..034555544444444333332210..",
        "...0345554444444333332210...",
        "....03444444443333322210....",
        ".....023344433332222110.....",
        ".......02233322222110.......",
        ".........0000000000.........",
    ]
    paint_rows(img, 10, 6, ceramic_bowl, bowl_map)

    # Yellow chamomile salve swirled inside bowl and rising in a single curl above the rim
    salve_map = {str(i): yellow[i] for i in range(6)}
    salve_curl = [
        ".........0000.........",
        ".......005554000......",
        "......05554444340.....",
        ".....0554433200430....",
        ".....05544320..020....",
        "....055544330...0.....",
        "....0554443320........",
        ".....235544332132.....",
        "...2455443212355432...",
        ".24554432223455544321.",
        "3554322344455443322221",
        "..234455555444333221..",
        "......3455544433......",
    ]
    paint_rows(img, 13, 1, salve_curl, salve_map)

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-copper-leaf-print-roller", (48, 32), draw_copper_leaf_print_roller()),
        ("fa-honey-dipped-pinecones", (32, 32), draw_honey_dipped_pinecones()),
        ("fa-chamomile-salve-wheelbarrow", (48, 32), draw_chamomile_salve_wheelbarrow()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()