import os
import sys
from PIL import Image

PALETTE = {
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


VALID_RGBS = set()
for ramp in PALETTE.values():
    for h in ramp:
        rgba = hex_to_rgba(h)
        VALID_RGBS.add(rgba[:3])


def c(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])


def make_image_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} width {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def verify_and_save(img, out_path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y})")
    img.save(out_path, "PNG")


def build_barrel_cactus():
    cmap = {
        "0": c("foliage", 0),
        "1": c("foliage", 1),
        "2": c("foliage", 2),
        "3": c("foliage", 3),
        "4": c("foliage", 4),
        "5": c("foliage", 5),
        "6": c("foliage", 6),
        "y": c("yellow", 0),
        "a": c("yellow", 2),
        "b": c("yellow", 3),
        "c": c("yellow", 4),
        "d": c("yellow", 5),
        "s": c("cream", 0),
        "t": c("cream", 1),
        "u": c("cream", 2),
        "v": c("cream", 3),
        "w": c("cream", 4),
        "x": c("cream", 5),
    }
    grid = [
        "................",
        "....yyyyyyyy....",
        "...yddccbbaby...",
        "..ydc654432aby..",
        "..yc46251423ay..",
        ".0yb3ddccbbab10.",
        ".0542yyyyyyyy20.",
        "0563524142313120",
        "0652635231422120",
        "0563524142313120",
        "0452534131312010",
        ".04142312120100.",
        ".s031212010100s.",
        "swv0010100000tus",
        "sxwvvtttttttuuts",
        ".ssssssssssssss.",
    ]
    return make_image_from_grid(grid, cmap)


def build_boar_wallow():
    cmap = {
        "0": c("soil", 0),
        "1": c("soil", 1),
        "2": c("soil", 2),
        "3": c("soil", 3),
        "4": c("soil", 4),
        "5": c("soil", 5),
        "a": c("cedar", 1),
        "b": c("cedar", 2),
        "c": c("cedar", 3),
        "d": c("cedar", 4),
        "e": c("cedar", 5),
    }
    grid = [
        "................................",
        ".....00000000......00000000.....",
        "...00455544330000003344443300...",
        "..0455432211122332211111223440..",
        ".0454211bbccbb1111bbccbaa112340.",
        "045311bcdeeeddcbccddeeedcba11340",
        "05421bcdeeedddccccdddeeedcba1230",
        "05311bceeeddccccccccdddeecba1230",
        "0431abceedccccccccccccdddcba1230",
        "04321abccccccccccccccccccba11230",
        "034321aabbbbccccccccbbbbaa112320",
        ".03443221111aaaaaaaa11111223320.",
        "..0234443010134444301012333210..",
        "...01233301013454430101232210...",
        "....001122112233322111221100....",
        "......00000000000000000000......",
    ]
    return make_image_from_grid(grid, cmap)


def build_skunk_cabbage():
    cmap = {
        "0": c("maple", 0),
        "1": c("maple", 1),
        "2": c("maple", 2),
        "3": c("maple", 3),
        "4": c("maple", 4),
        "5": c("maple", 5),
        "y": c("yellow", 1),
        "a": c("yellow", 2),
        "b": c("yellow", 3),
        "c": c("yellow", 4),
        "d": c("yellow", 5),
        "f": c("foliage", 0),
        "g": c("foliage", 2),
        "h": c("foliage", 3),
        "i": c("foliage", 4),
        "j": c("foliage", 5),
        "k": c("foliage", 6),
        "s": c("soil", 0),
        "t": c("soil", 1),
        "u": c("soil", 2),
        "v": c("soil", 3),
        "w": c("soil", 4),
    }
    grid = [
        ".......00.......",
        "......0430......",
        ".....054320.....",
        "....05421220....",
        "...0541001320...",
        "...0430dc0220...",
        "..04310cb01310..",
        "..0421ydbay210..",
        "..0321ycba1210..",
        ".ff0210yy0110ff.",
        "fkkff011110ffjif",
        "fkjjiff00ffijhhf",
        "fijhhgffffghhggf",
        "sfhhggfuvfggfffs",
        "stffffuvwvffftts",
        ".sssstuuuuutsss.",
    ]
    return make_image_from_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-barrel-cactus": build_barrel_cactus(),
        "fa-boar-wallow": build_boar_wallow(),
        "fa-skunk-cabbage": build_skunk_cabbage(),
    }

    for sprite_id, img in sprites.items():
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        verify_and_save(img, out_path)


if __name__ == "__main__":
    main()