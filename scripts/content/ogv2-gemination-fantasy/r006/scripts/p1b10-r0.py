import os
import sys
from PIL import Image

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
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": [
        "#604034",
        "#7e5c44",
        "#8d6b4f",
        "#9c7a5a",
        "#a98866",
        "#b89a78",
    ],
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
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def make_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def verify_sprite(img, name, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: color {(r,g,b)} at ({x},{y}) not in palette"
                )


def build_slag_cakes():
    cmap = {
        "S": P["ink"][0],
        "0": P["kuro"][0],
        "1": P["kuro"][1],
        "2": P["kuro"][2],
        "3": P["kuro"][3],
        "4": P["kuro"][4],
        "5": P["kuro"][5],
        "r": P["orange"][0],
        "R": P["orange"][1],
        "o": P["orange"][2],
        "O": P["orange"][3],
        "y": P["orange"][4],
    }
    # 32x16: Three overlapping charcoal-gray slag cakes (back-right, middle-left, front-center)
    # Blistered tops and jagged front break exposing rusty orange pores.
    grid = [
        "................00000000........",
        "..............003443443200......",
        ".....0000000.03454214343210.....",
        "...0034434320342134433221110....",
        "..034542144320333222211121110...",
        ".0342144313321000000002112110...",
        ".0344333234210344343210011100...",
        ".02332222221034541454321000SS...",
        ".0121121111034431432143210S.....",
        ".0112112111023333321022110......",
        "..01111111101210R0120R1210......",
        "...0011111001rRoOy01rOo110......",
        "....SS0000SS01RoOr1rRoO110......",
        "............00rRrr01RoOr00......",
        ".............S0000S00000SS......",
        "..............SSSS.SSSSS........",
    ]
    return make_from_grid(grid, cmap)


def build_stepped_swage_block():
    cmap = {
        "S": P["ink"][0],
        "0": P["steel"][0],
        "1": P["steel"][1],
        "2": P["steel"][2],
        "3": P["steel"][3],
        "4": P["steel"][4],
        "5": P["steel"][5],
        "6": P["steel"][6],
    }
    # 16x16: Squat square iron block, large square hole through silver top,
    # progressively deeper semicircular bites (left shallow, mid medium, right deep) along near edge.
    grid = [
        "................",
        "..000000000000..",
        ".05666666666540.",
        ".06500000455540.",
        ".06401112455440.",
        ".06401002454430.",
        ".06544444454430.",
        ".05500440004000.",
        ".04312031210110.",
        ".03222220110120.",
        ".03223222220110.",
        ".02122121211000.",
        ".02111211121110.",
        ".01111111111110.",
        "..000000000000S.",
        "...SSSSSSSSSSS..",
    ]
    return make_from_grid(grid, cmap)


def build_foundry_flasks():
    cmap = {
        "S": P["ink"][0],
        "0": P["red"][0],
        "1": P["red"][1],
        "2": P["red"][2],
        "3": P["red"][3],
        "4": P["red"][4],
        "y": P["yellow"][0],
        "Y": P["yellow"][1],
        "o": P["yellow"][2],
        "O": P["yellow"][3],
        "L": P["yellow"][4],
        "k": P["steel"][0],
        "m": P["steel"][1],
        "M": P["steel"][3],
        "w": P["steel"][5],
    }
    # 32x16: Two shallow red iron molding boxes side by side.
    # Left box: gear-shaped impression in ocher sand + side handles.
    # Right box: ocher sand with pouring sprue + thick metallic latch on front face.
    grid = [
        "................................",
        "..000000000000....000000000000..",
        ".04444444444320..04444444444320.",
        ".04yOOOOyOOOO20..04yOOOOOOOOO20.",
        ".04O4yy4OOyyO20..04OOOLOOOOOO20.",
        ".04OyyyyOyyYO20..04OOOOOyyOOO20.",
        "004O4yy4OOLLO200004OOOOyYYyOO200",
        "024OOyyOOOOOO210024OOOOOyyOOO210",
        "01333333333322000133333kkkk32200",
        ".02222222222110..02222kMwwmk110.",
        ".02322222223110..02322kMmkMk110.",
        ".01211111112100..01211kMwwmk100.",
        ".01122222221100..011222kkkk1100.",
        "..000000000000S...000000000000S.",
        "...SSSSSSSSSSS.....SSSSSSSSSSS..",
        "................................",
    ]
    return make_from_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-slag-cakes", (32, 16), build_slag_cakes()),
        ("fa-stepped-swage-block", (16, 16), build_stepped_swage_block()),
        ("fa-foundry-flasks", (32, 16), build_foundry_flasks()),
    ]

    for name, expected_size, img in sprites:
        verify_sprite(img, name, expected_size)
        img.save(os.path.join(out_dir, f"{name}.png"), "PNG")


if __name__ == "__main__":
    main()