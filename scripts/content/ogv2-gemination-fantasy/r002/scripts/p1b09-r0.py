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
R = {}
for k, v in PALETTE.items():
    R[k] = [hex_to_rgba(c) for c in v]
    for c in R[k]:
        ALLOWED_RGB.add(c[:3])


def draw_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = cmap[ch]
    return img


def make_page_weight_snake():
    cmap = {
        "S": R["ink"][0],  # contact shadow
        "s": R["ink"][1],  # soft shadow
        "w": R["wood"][0],  # cover outline
        "W": R["wood"][1],  # cover dark
        "v": R["wood"][3],  # cover mid
        "V": R["wood"][4],  # cover light
        "c": R["cream"][0],  # page outline / gutter darkest
        "C": R["cream"][1],  # page edge / deep shadow
        "d": R["cream"][2],  # page thickness front face
        "D": R["cream"][3],  # page shadow / text mark
        "p": R["cream"][4],  # page mid-tone
        "P": R["cream"][5],  # page main ivory
        "Q": R["cream"][6],  # page top-left highlight
        "b": R["yellow"][0],  # brass outline
        "B": R["yellow"][1],  # brass shadow
        "y": R["yellow"][2],  # brass mid-dark
        "Y": R["yellow"][3],  # brass mid-bright
        "g": R["yellow"][4],  # brass highlight
        "G": R["yellow"][5],  # brass specular
        "r": R["red"][2],  # snake eye / tongue accent
    }
    grid = [
        "................",
        "..cccccc.cccccc.",
        ".cQQQQQPcPQQQPpc",
        ".wQPPPbbbpPPPPpw",
        ".wQPPbGYrBPPPPpw",
        ".wQPPPbbbybPPPpw",
        ".wQPPPPpbGYbPPpw",
        ".wQPDPPPpbGYbPpw",
        ".wQPPPPPPpbGYbpw",
        ".wppPPPPcbGYbpcw",
        ".wcDppppbGYbpCcw",
        ".wccddddbYBddCcw",
        ".wVVvvvvbBvvWWww",
        ".swwwwwwbGbwSss.",
        "..sSSSSSbbbsS...",
        "................",
    ]
    return draw_from_grid(grid, cmap)


def make_parchment_scraper():
    cmap = {
        "S": R["ink"][0],  # contact shadow darkest
        "s": R["ink"][1],  # contact shadow soft
        "d": R["darkwood"][0],  # dark board outline
        "D": R["darkwood"][1],  # dark board shadow / front right
        "w": R["darkwood"][2],  # dark board front face
        "W": R["darkwood"][3],  # dark board top right
        "v": R["darkwood"][4],  # dark board top mid
        "V": R["darkwood"][5],  # dark board top-left highlight
        "k": R["kinari"][0],  # hide outline / lacing hole
        "K": R["kinari"][1],  # hide deep shadow / front edge
        "h": R["kinari"][2],  # hide lower shading
        "H": R["kinari"][3],  # hide mid-tone
        "p": R["kinari"][4],  # hide pale main surface
        "P": R["kinari"][5],  # hide bright top-left
        "l": R["wood"][1],  # leather lace dark
        "L": R["wood"][4],  # leather lace mid
        "t": R["wood"][6],  # leather lace highlight
        "u": R["floorwood"][0],  # handle wood outline
        "U": R["floorwood"][2],  # handle wood dark
        "f": R["floorwood"][4],  # handle wood mid
        "F": R["floorwood"][5],  # handle wood highlight
        "m": R["steel"][0],  # steel blade outline
        "M": R["steel"][2],  # steel blade dark
        "a": R["steel"][4],  # steel blade mid
        "A": R["steel"][5],  # steel blade light
        "E": R["steel"][6],  # steel bevel edge highlight
    }
    grid = [
        "................................",
        "..dddddddddddddddddddddddddddd..",
        ".dVVVVVVvvvvuuuuuuvvvvvvWWWWWWd.",
        ".dVvkLkkkkkuFFffUUukkkkkkLkvWWd.",
        ".dVkPPPPPPPuuuuuuuuppppppppkWWd.",
        ".dVlPPPPPPPmmmmmmmmpppppppplWWd.",
        ".dVkPPPPPPmAaaaaaMMmpppppppkWWd.",
        ".dVvPPPPPPmEAaaaaMMmpppppppvWWd.",
        ".dVkPPPPPPpmEEaaMMmHpppppppkWWd.",
        ".dVlPPPPPpppmEEEMmHHppppppplWWd.",
        ".dVkPPPPPppppmEEmHHHpppppppkWWd.",
        ".dVvHHHHHhhhhmmmmhhhhhhhhhhvWWd.",
        ".dVklkkklkkklkkklkkklkkklkkkWWd.",
        ".ddwLwwwtwwwLwwwtwwwLwwwtwwwDDd.",
        ".sddlwddlwddlwddlwddlwddlwdddds.",
        "..sSSSSSSSSSSSSSSSSSSSSSSSSSSs..",
    ]
    return draw_from_grid(grid, cmap)


def verify_sprite(img, expected_size, name):
    if img.size != expected_size:
        raise ValueError(
            f"{name}: size {img.size} != expected {expected_size}"
        )
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: color {(r,g,b)} not in palette at ({x},{y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-page-weight-snake", (16, 16), make_page_weight_snake()),
        ("fa-parchment-scraper", (32, 16), make_parchment_scraper()),
    ]

    for sid, sz, img in sprites:
        verify_sprite(img, sz, sid)
        img.save(os.path.join(out_dir, f"{sid}.png"))


if __name__ == "__main__":
    main()