import os
import pathlib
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


PAL = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_RAW.items()
}
VALID_RGBS = set()
for colors in PAL.values():
    for r, g, b, _ in colors:
        VALID_RGBS.add((r, g, b))


def grid_to_image(grid, cmap):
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


def verify_and_save(img, out_path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y})")
    img.save(out_path, "PNG")


def make_cleat():
    # fa-harbor-cleat: 32x16 px
    # Two blunt black iron horns sweep outward across the top of a mooring cleat,
    # leaving daylight beneath both tips above a rust-red baseplate with two broad front bolts.
    cmap = {
        "0": PAL["kuro"][0],  # #14121f darkest iron outline
        "1": PAL["kuro"][1],  # #201e30 dark iron
        "2": PAL["kuro"][2],  # #2f2e42 mid-dark iron
        "3": PAL["kuro"][3],  # #414257 mid iron
        "4": PAL["kuro"][4],  # #575a6c light iron top plane
        "5": PAL["kuro"][5],  # #727685 highlight iron rim
        "r": PAL["brick"][0],  # #2e1830 rust base outline
        "a": PAL["brick"][1],  # #4a2236 rust dark shade
        "b": PAL["brick"][2],  # #6b2c2b rust mid-dark
        "c": PAL["brick"][3],  # #893437 rust mid
        "d": PAL["brick"][4],  # #a8503e rust top light
        "e": PAL["brick"][5],  # #c47452 rust highlight
        "s": PAL["steel"][1],  # #30303f bolt dark
        "t": PAL["steel"][3],  # #646874 bolt mid
        "u": PAL["steel"][5],  # #a8aeb0 bolt highlight
        "w": PAL["pavement"][0],  # #2a2640 contact shadow
    }
    grid = [
        "................................",
        "...00000000000000000000000000...",
        "..0455555444445554444444444320..",
        ".045554444333445443334444433210.",
        ".034433222233344332211223322110.",
        ".022211000012233211000011111100.",
        "..00000....01232210.....000000..",
        "...........01232110.............",
        ".........rr01122100rrrr.........",
        ".......rrdd00111100ddddrr.......",
        "......rdeeedd0000dddcddccr......",
        ".....rdeuuuuccbbccuuuucbbbr.....",
        ".....rcbuttsbbbbbbsttsbaaarr....",
        ".....rbbssssbaaaaassssaaaaar....",
        "......rrrrrrrrrrrrrrrrrrrrr.....",
        ".......wwwwwwwwwwwwwwwwwww......",
    ]
    return grid_to_image(grid, cmap)


def make_oyster_cull():
    # fa-harbor-oyster-cull: 32x16 px
    # Chalky oyster shells form a low uneven heap with two open lavender cups on top
    # and overlapping scalloped lips along the front.
    cmap = {
        "0": PAL["stone"][0],  # #2b203f darkest outline
        "1": PAL["stone"][1],  # #4a3a52 dark shell crease
        "2": PAL["stone"][2],  # #6d6363 mid-dark shell
        "3": PAL["stone"][4],  # #aa9a94 warm chalky mid
        "4": PAL["stone"][5],  # #c4b8ac chalky light
        "5": PAL["stone"][6],  # #dcd4c4 chalky highlight
        "6": PAL["cream"][6],  # #faf3dc bright chalk rim
        "p": PAL["white"][0],  # #6e6a84 dark lavender cup shadow
        "q": PAL["white"][1],  # #9490a4 mid lavender cup interior
        "l": PAL["white"][2],  # #b4b0be light lavender cup interior
        "m": PAL["white"][3],  # #d0ccd4 pale lavender sheen
        "w": PAL["white"][5],  # #f2eeea inner pearl lip
        "s": PAL["pavement"][0],  # #2a2640 contact shadow
    }
    grid = [
        "................................",
        "..........00000....0000.........",
        ".......000455430000454300.......",
        ".....00456wwww43114wwww5400.....",
        "....0455wmlqqqp4104wmlqqw430....",
        "...04543wllqqpp3113wmlqqpw320...",
        "..0453210wwwwpp21120wwwwp32110..",
        ".045431045543003442004543013430.",
        ".034320466543104554204654203420.",
        ".021103543211035654203432101210.",
        ".045402210454023321045421044320.",
        ".056530004665301100465420355420.",
        ".034321034432103430233210233210.",
        "..0111022111102343101110111110..",
        "...00000000000011100000000000...",
        "....ssssssssssssssssssssssss....",
    ]
    return grid_to_image(grid, cmap)


def make_sponge_bale():
    # fa-harbor-sponge-bale: 32x32 px
    # Honey-yellow sea sponges bulge into a squat bale with crossed brown straps
    # biting into the top and large dark pores across the lumpy front.
    cmap = {
        "0": PAL["yellow"][0],  # #4a3020 sponge outline & deep pores
        "1": PAL["yellow"][1],  # #7a5420 dark honey sponge & pore rim
        "2": PAL["yellow"][2],  # #aa8024 mid-dark honey sponge
        "3": PAL["yellow"][3],  # #d4ac38 mid-bright honey sponge
        "4": PAL["yellow"][4],  # #ecd060 light yellow sponge top
        "5": PAL["yellow"][5],  # #f8eca0 bright top highlight
        "b": PAL["wood"][0],  # #1e1420 strap outline
        "c": PAL["wood"][1],  # #33202a strap dark shadow
        "d": PAL["wood"][3],  # #633f2e strap mid brown
        "e": PAL["wood"][5],  # #9b6f44 strap light brown
        "f": PAL["wood"][6],  # #b88c5c strap highlight
        "s": PAL["pavement"][0],  # #2a2640 contact shadow
    }
    grid = [
        "................................",
        ".......000000......000000.......",
        ".....0045554300000034544300.....",
        "....045554432bddddb234554320....",
        "...0455401432beffeb2340144320...",
        "..04554313433bddddb33413443310..",
        "..044433223432b34b234322333210..",
        ".034432110b343beeb343b011233210.",
        ".03321bbbbb444bddb444bbbbb12210.",
        "03443bdddddb3beffeb3bdddddb33210",
        "04554befffebbbddddbbbefffeb43210",
        "04543bddddbbbbddddbbbbddddb33210",
        ".03321bbbb344beffeb443bbbb12210.",
        ".022110344554bddddb455430111210.",
        "03443204554432beeb23444320233210",
        "04543213443001bddb10033321234310",
        "04432112332012beeb21023321123210",
        "03321011222112bddb21122210012110",
        "03432023332233beeb32223321023210",
        "04433134433001bddb10023332123310",
        "03432123320011beeb20012321123210",
        "02321012221012bddb21112211012100",
        "03321123332122beeb22223321122100",
        "03432133321012bddb21012321123210",
        "03321120011122beeb21110011012110",
        "02211010012221bddb12210010012100",
        ".0221011112211beeb1121111001110.",
        ".0111112221101bddb1011211011100.",
        "..011101111001bccb100111001100..",
        "...00000000000bbbb00000000000...",
        "....ssssssssssssssssssssssss....",
        "......ssssssssssssssssssss......",
    ]
    return grid_to_image(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-cleat": (make_cleat(), (32, 16)),
        "fa-harbor-oyster-cull": (make_oyster_cull(), (32, 16)),
        "fa-harbor-sponge-bale": (make_sponge_bale(), (32, 32)),
    }

    for sp_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(
                f"Sprite {sp_id} size {img.size} != {expected_size}"
            )
        verify_and_save(img, os.path.join(out_dir, f"{sp_id}.png"))


if __name__ == "__main__":
    main()