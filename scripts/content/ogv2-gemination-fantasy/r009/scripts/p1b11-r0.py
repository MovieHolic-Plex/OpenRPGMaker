import os
import sys
from pathlib import Path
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


ALLOWED_RG = set()
for ramp in PALETTE.values():
    for c in ramp:
        ALLOWED_RG.add(hex_to_rgba(c)[:3])


def render_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        assert len(row) == w, f"Row {y} width mismatch: {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = hex_to_rgba(cmap[ch])
    return img


def validate_image(img, expected_size):
    assert (
        img.size == expected_size
    ), f"Size mismatch: {img.size} != {expected_size}"
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if (r, g, b) not in ALLOWED_RG:
                raise ValueError(
                    f"Color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def build_salvage_drag_grapple():
    # 32x16 3/4 top-down heavy four-clawed salvage grapple lying on its side:
    # Thick rope eye & iron collar at near end (left), short iron shank, 4 blunt iron hooks curling back
    cmap = {
        "a": PALETTE["asphalt"][0],  # shadow darkest
        "b": PALETTE["asphalt"][1],  # shadow mid
        "0": PALETTE["steel"][0],  # iron outline
        "1": PALETTE["steel"][1],  # iron darkest
        "2": PALETTE["steel"][2],  # iron dark
        "3": PALETTE["steel"][3],  # iron mid
        "4": PALETTE["steel"][4],  # iron light
        "5": PALETTE["steel"][5],  # iron specular highlight
        "r": PALETTE["straw"][0],  # rope outline
        "s": PALETTE["straw"][1],  # rope dark
        "t": PALETTE["straw"][2],  # rope mid
        "u": PALETTE["straw"][3],  # rope light
        "v": PALETTE["straw"][4],  # rope highlight
        "w": PALETTE["wood"][2],  # rust/tarnish accent on iron collar
        "x": PALETTE["wood"][4],  # rust/whipping mid
    }
    grid = [
        "..................00000.........",
        "................004554300.......",
        "...............04532112430......",
        "...............0320...03430.....",
        "......000000....00..00024430....",
        "....0045432100.....0454324430...",
        "..rrtuvut034430000034310134430..",
        ".rtuvtsr04554344444554200244320.",
        ".ruvtr.r03432133333443211344320.",
        ".rtutr0454310022222343222343210.",
        ".rsutr033210aa0000013432343210..",
        "..rrs021100aaaaaaa01244443210...",
        "....a0000aaaaaaaa03432332100....",
        "...............aa023210000aa....",
        "................aa0000baaaaa....",
        "..................aaaaaaaa......",
    ]
    return render_grid(grid, cmap)


def build_sea_turtle_shell():
    # 32x16 3/4 top-down empty olive sea-turtle shell dome-up in pale sand,
    # three large amber plates along its ridge, dark hollow under near rim
    cmap = {
        "p": PALETTE["cream"][1],  # sand shadow border
        "q": PALETTE["cream"][2],  # sand dark
        "r": PALETTE["cream"][3],  # sand mid
        "s": PALETTE["cream"][4],  # sand light
        "t": PALETTE["cream"][5],  # sand highlight
        "0": PALETTE["moss"][0],  # olive shell outline
        "1": PALETTE["moss"][1],  # olive dark
        "2": PALETTE["moss"][2],  # olive mid
        "3": PALETTE["moss"][3],  # olive light
        "4": PALETTE["moss"][4],  # olive bright highlight
        "a": PALETTE["rooftile"][2],  # amber scute dark edge
        "b": PALETTE["rooftile"][4],  # amber scute mid
        "c": PALETTE["rooftile"][5],  # amber scute light
        "d": PALETTE["rooftile"][6],  # amber scute top highlight
        "k": PALETTE["ink"][0],  # deep hollow under rim
        "m": PALETTE["ink"][1],  # hollow inner shadow
        "n": PALETTE["cream"][3],  # pale bone marginal rim highlight
    }
    grid = [
        "................................",
        "..........000000000000..........",
        ".......000344333333221000.......",
        ".....003432bcdb2bcdb2bcb100.....",
        "....034321bcdcb1bcdcb1bcba10....",
        "...0342132abca21abca21aba1210...",
        "..0332134321123321123211123210..",
        "..0221332110012210012210012210..",
        ".032112100023211232112320012110.",
        ".021011023432101332101321001100.",
        ".010n00123210000110000121000n00.",
        "..0n0kmm000kkkkkkkkkkkk000mmk0q.",
        ".pq0n0kkkkkkkkkkkkkkkkkkkkkk0qrp",
        "prsq0nn00kkkkkkkkkkkkkkkk00nn0sr",
        ".rstsqq00000000000000000000qqtsr",
        "..rrstttssssrrrrrrrrrrrssssttsr.",
    ]
    return render_grid(grid, cmap)


def build_boarded_captains_trunk_tray():
    # 16x16 3/4 top-down oversized black tricorn on squat oak hat block:
    # three gold-edged points enclosing a red crown above the block's exposed front foot
    cmap = {
        "s": PALETTE["asphalt"][0],  # contact shadow
        "0": PALETTE["kuro"][0],  # black tricorn outline
        "1": PALETTE["kuro"][1],  # black tricorn dark
        "2": PALETTE["kuro"][2],  # black tricorn mid
        "3": PALETTE["kuro"][3],  # black tricorn light
        "4": PALETTE["kuro"][4],  # black tricorn highlight
        "g": PALETTE["yellow"][1],  # gold trim dark shadow
        "h": PALETTE["yellow"][2],  # gold trim mid
        "y": PALETTE["yellow"][3],  # gold trim bright
        "z": PALETTE["yellow"][4],  # gold trim specular highlight
        "r": PALETTE["red"][1],  # red crown shadow
        "R": PALETTE["red"][2],  # red crown mid
        "M": PALETTE["red"][3],  # red crown light
        "H": PALETTE["red"][4],  # red crown highlight
        "w": PALETTE["wood"][0],  # oak block outline
        "d": PALETTE["wood"][2],  # oak block dark
        "m": PALETTE["wood"][3],  # oak block mid
        "l": PALETTE["wood"][4],  # oak block light
        "b": PALETTE["wood"][5],  # oak block highlight
    }
    grid = [
        ".....000000.....",
        "...00zzyyhh00...",
        "..0zy332211hg0..",
        ".0z32rRMMRr11g0.",
        "0z32rMHMMRr121y0",
        "0z31rRMMRRr121y0",
        "0y210rrrrr0121h0",
        "0zh2100000122hg0",
        ".0zy33222211hg0.",
        "..00zzyyyyhh00..",
        "....00zzzz00....",
        "....wdbllmmdw...",
        "...wdblmmmlmdw..",
        "...swdmmllmdws..",
        "...sswwwwwwwss..",
        ".....sssssss....",
    ]
    return render_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-salvage-drag-grapple", (32, 16), build_salvage_drag_grapple()),
        ("fa-sea-turtle-shell", (32, 16), build_sea_turtle_shell()),
        (
            "fa-boarded-captains-trunk-tray",
            (16, 16),
            build_boarded_captains_trunk_tray(),
        ),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        img.save(out_dir / f"{sprite_id}.png", "PNG")


if __name__ == "__main__":
    main()