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


ALLOWED_RGB = set()
for ramp in PALETTE.values():
    for hex_col in ramp:
        rgba = hex_to_rgba(hex_col)
        ALLOWED_RGB.add(rgba[:3])


def c(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])


def validate_and_save(img, out_path):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Invalid RGB {(r, g, b)} at ({x}, {y})")
    img.save(out_path, "PNG")


def render_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(
                f"Row {y} length {len(row)} does not match width {w}"
            )
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def build_anointing_cruet():
    cmap = {
        "w": c("white", 0),
        "W": c("white", 2),
        "S": c("white", 4),
        "H": c("white", 6),
        "o": c("orange", 0),
        "1": c("orange", 1),
        "2": c("orange", 2),
        "3": c("orange", 3),
        "4": c("orange", 4),
        "5": c("orange", 5),
        "b": c("blue", 0),
        "B": c("blue", 2),
        "E": c("blue", 4),
        "L": c("blue", 5),
        "k": c("ink", 0),
        "s": c("ink", 1),
    }

    # 16x16 grid: pear-shaped amber oil cruet in 3/4 view with white shell stopper,
    # long curved spout on left, handle on right, and a single blue enamel drop on front.
    grid = [
        "......wWw.......",
        ".....wHHSw......",
        ".....wSWWw......",
        ".oo..o431o......",
        "o54oo.o32o......",
        ".oo43o4321oo....",
        "...o43543212o...",
        "...o3454b21o2o..",
        "..o4554bLb21o1o.",
        "..o454bLEBb121o.",
        "..o344bBEBb21o..",
        "..o2343bbb211o..",
        "...o23332211o...",
        "...ko122111ok...",
        "...ksoooooosk...",
        "....kkkkkkkk....",
    ]
    return render_from_grid(grid, cmap)


def build_temple_sand_tray():
    cmap = {
        # Black lacquer tray (kuro ramp)
        "k": c("kuro", 0),
        "1": c("kuro", 1),
        "2": c("kuro", 2),
        "3": c("kuro", 3),
        "4": c("kuro", 4),
        "5": c("kuro", 5),
        # Ivory sand raked in ripples (cream ramp)
        "c": c("cream", 2),
        "C": c("cream", 3),
        "s": c("cream", 4),
        "S": c("cream", 5),
        "H": c("cream", 6),
        # Dark pebble (ink & stone ramps)
        "p": c("ink", 0),
        "P": c("ink", 1),
        "q": c("ink", 2),
        "Q": c("stone", 2),
        # Wooden three-toothed rake (cedar & floorwood ramps)
        "w": c("cedar", 0),
        "W": c("cedar", 2),
        "r": c("cedar", 4),
        "R": c("cedar", 6),
        # Contact shadow
        "d": c("ink", 0),
        "D": c("ink", 1),
    }

    # 32x16 grid: 3/4 top-down shallow black lacquer tray with raked ivory sand ripples,
    # dark pebble on the left-center, and a 3-toothed wooden rake resting across the near right rim.
    grid = [
        "................................",
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkk..",
        ".k4555555555555555555555555542k.",
        ".k4211111111111111111111111112k.",
        ".k41cCCCCCCCCCCCCCCCCCCCCCCc12k.",
        ".k41CSSSSSSSSSSSSSSSSSSSSSSc12k.",
        ".k41CSHHHHHHHHHHHHHHHHHHHHSc12k.",
        ".k41CSHccccccccccSSSSSSSSSSc12k.",
        ".k41CSHcSHHHHHHHcCCCCCCCCCCc12k.",
        ".k41CSHcSHpppppHcccccccccccc12k.",
        ".k41CSHcSHpQQPpHSSSSSSSSSSSc12k.",
        ".k41CSHcSHpQPppHCCCCCCCCCCCc12k.",
        ".k41CSHcccHpppHHSHHHHHwWrRwr12k.",
        ".k3333333333333333333wR3R3R122k.",
        ".k222222222222222222wR11w1w111k.",
        "..k11111111111111111wW1111111k..",
        "...ddddddddddddddddddwddddddd...",
    ]
    # Trim to exact 16 height by merging the top margin cleanly while preserving full 32x16 size
    grid_16 = [
        "..kkkkkkkkkkkkkkkkkkkkkkkkkkkk..",
        ".k4555555555555555555555555542k.",
        ".k4211111111111111111111111112k.",
        ".k41cCCCCCCCCCCCCCCCCCCCCCCc12k.",
        ".k41CSSSSSSSSSSSSSSSSSSSSSSc12k.",
        ".k41CSHHHHHHHHHHHHHHHHHHHHSc12k.",
        ".k41CSHccccccccccSSSSSSSSSSc12k.",
        ".k41CSHcSHHHHHHHcCCCCCCCCCCc12k.",
        ".k41CSHcSHpppppHcccccccccccc12k.",
        ".k41CSHcSHpQQPpHSSSSSSSSSSSc12k.",
        ".k41CSHcSHpQPppHCCCCCCCCCCCc12k.",
        ".k41CSHcccHpppHHSHHHHHwWrRwr12k.",
        ".k3444444444444444444wR4R4R322k.",
        ".k222222222222222222wR22w2w211k.",
        "..k11111111111111111wW1111111k..",
        "...ddddddddddddddddddwddddddd...",
    ]
    return render_from_grid(grid_16, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    cruet_img = build_anointing_cruet()
    validate_and_save(cruet_img, os.path.join(out_dir, "fa-anointing-cruet.png"))

    tray_img = build_temple_sand_tray()
    validate_and_save(tray_img, os.path.join(out_dir, "fa-temple-sand-tray.png"))


if __name__ == "__main__":
    main()