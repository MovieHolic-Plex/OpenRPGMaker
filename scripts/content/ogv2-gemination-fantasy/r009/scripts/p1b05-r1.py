import os
import pathlib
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
for ramp_colors in PALETTE.values():
    for c in ramp_colors:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def render_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != expected {w}")
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = hex_to_rgba(cmap[ch])
    return img


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: Color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def build_thimble_planter():
    # 16x16: Oversized copper thimble open-end up on flattened tip,
    # two fat lime cotyledons above rim, rows of deep dimples across front.
    cmap = {
        "s": PALETTE["asphalt"][0],  # shadow
        "f": PALETTE["foliage"][0],  # foliage outline
        "g": PALETTE["foliage"][2],  # foliage dark
        "h": PALETTE["foliage"][4],  # foliage mid
        "l": PALETTE["foliage"][5],  # foliage bright lime
        "L": PALETTE["foliage"][6],  # foliage highlight
        "d": PALETTE["soil"][0],  # soil dark
        "e": PALETTE["soil"][1],  # soil mid
        "E": PALETTE["soil"][2],  # soil light
        "c": PALETTE["orange"][0],  # copper outline / deep dimple pit
        "o": PALETTE["orange"][1],  # copper dark shade
        "O": PALETTE["orange"][2],  # copper mid-dark
        "p": PALETTE["orange"][3],  # copper mid-bright
        "P": PALETTE["orange"][4],  # copper highlight
        "Q": PALETTE["orange"][5],  # copper specular
    }
    grid = [
        "...fff....fff...",
        "..fLLlf..flLLf..",
        "..fLllf..fllhf..",
        "...fhlffffghf...",
        "...cQPpfgOPoc...",
        "..cQdeEhlEedOc..",
        "..cPQppPPppOOc..",
        "..cPpOcOpOcOOc..",
        "..cPPpOpppOOoc..",
        "...cOcOpOcOoc...",
        "...cPpOppOOoc...",
        "...cOcOpOcOoc...",
        "....cPpOpOoc....",
        "....cOPppOoc....",
        "...ssccccccss...",
        "....ssssssss....",
    ]
    return render_grid(grid, cmap)


def build_spool_picnic_table():
    # 32x32: Giant wooden thread spool on end as round table,
    # leaf platter on broad top, thick raspberry yarn wound around waist.
    cmap = {
        "s": PALETTE["asphalt"][0],  # contact shadow dark
        "S": PALETTE["asphalt"][1],  # contact shadow outer
        "w": PALETTE["wood"][0],  # wood outline / dark hole
        "1": PALETTE["wood"][1],  # wood darkest shade
        "2": PALETTE["wood"][2],  # wood dark
        "3": PALETTE["wood"][3],  # wood mid-dark
        "4": PALETTE["wood"][4],  # wood mid
        "5": PALETTE["wood"][5],  # wood light
        "6": PALETTE["wood"][6],  # wood highlight
        "f": PALETTE["foliage"][0],  # leaf platter outline
        "g": PALETTE["foliage"][2],  # leaf dark vein/shade
        "h": PALETTE["foliage"][3],  # leaf mid-dark
        "l": PALETTE["foliage"][4],  # leaf mid-bright
        "L": PALETTE["foliage"][5],  # leaf highlight
        "M": PALETTE["foliage"][6],  # leaf specular
        "r": PALETTE["pink"][0],  # raspberry yarn outline / groove
        "a": PALETTE["pink"][1],  # raspberry dark shade
        "b": PALETTE["pink"][2],  # raspberry mid
        "c": PALETTE["pink"][3],  # raspberry light
        "d": PALETTE["pink"][4],  # raspberry highlight
        "k": PALETTE["red"][2],  # berry garnish on platter
        "K": PALETTE["red"][4],  # berry garnish highlight
    }
    grid = [
        "................................",
        ".........ffffffffffffff.........",
        "......fff66655555554444fff......",
        "....ff66655ffffffffff44433ff....",
        "...f6655fffLLMlllllhghff44332f..",
        "..f665ffLLMllllllllghhff43322f..",
        ".f655ffLMllggggggggllhhff43221f.",
        ".f65ffLMllgllkKllkKglhhhf43221f.",
        ".f55ffMlllgllkkllkkglhhhf43211f.",
        ".f54ffllggggggggggggghhhff3211f.",
        "..f44ffllhhl11wwww11ghhff3221f..",
        "..w344ffhhh1wwwwwwwwghff33211w..",
        "..w2344fffff11wwww11fff332211w..",
        "...w233444455544444433332211w...",
        "....ww22333444444443332221ww....",
        "......www222333333322211www.....",
        "......rbbwwwwwwwwwwwwwwwaar.....",
        ".....rdccbbbbbbbbbbaaaaaaar.....",
        ".....rrrrrrrrrrrrrrrrrrrrrr.....",
        ".....rddcbbbbbbbbbbaaaaaaar.....",
        ".....rccbbbbbbbbbaaaaaaaaar.....",
        ".....rrrrrrrrrrrrrrrrrrrrrr.....",
        ".....rddcbbbbbbbbbbaaaaaaar.....",
        "....wrrccbbbbbbbbaaaaaaaarrw....",
        "...w543rrrrrrrrrrrrrrrrrr221w...",
        "..w65544333322222222111111221w..",
        "..w55444444444333333322222111w..",
        "..w34445555444444333332222111w..",
        "..Sw223344444444333322221111wS..",
        "..SSww12223333333322221111wwSS..",
        "...SSSwwww111222221111wwwwSSS...",
        "......SSSSwwwwwwwwwwwwSSSS......",
    ]
    return render_grid(grid, cmap)


def build_walnut_wheelbarrow():
    # 32x16: Deeply furrowed walnut half open on a twig chassis,
    # one broad button wheel beneath its nose and two handles resting on grass behind it.
    cmap = {
        "s": PALETTE["asphalt"][0],  # contact shadow
        "g": PALETTE["foliage"][1],  # grass dark tuft
        "G": PALETTE["foliage"][3],  # grass mid tuft
        "l": PALETTE["foliage"][4],  # grass light blade
        "d": PALETTE["darkwood"][0],  # twig chassis outline
        "t": PALETTE["darkwood"][2],  # twig dark
        "T": PALETTE["darkwood"][4],  # twig mid
        "u": PALETTE["darkwood"][5],  # twig highlight
        "w": PALETTE["wood"][0],  # walnut shell outline / deep furrow
        "1": PALETTE["wood"][1],  # walnut darkest furrow
        "2": PALETTE["wood"][2],  # walnut dark shell
        "3": PALETTE["wood"][3],  # walnut mid-dark shell
        "4": PALETTE["wood"][4],  # walnut mid shell
        "5": PALETTE["wood"][5],  # walnut light ridge
        "6": PALETTE["wood"][6],  # walnut highlight rim
        "c": PALETTE["cedar"][3],  # walnut inner septum dark
        "C": PALETTE["cedar"][5],  # walnut inner rim light
        "E": PALETTE["cedar"][6],  # walnut inner rim highlight
        "b": PALETTE["cream"][0],  # button outline
        "m": PALETTE["cream"][1],  # button dark
        "n": PALETTE["cream"][3],  # button mid
        "p": PALETTE["cream"][5],  # button light
        "P": PALETTE["cream"][6],  # button specular
    }
    grid = [
        "................................",
        ".........wwwwwwwwwwwwww.........",
        ".......ww66655555555444ww.......",
        "......w66ECc22112211cCE54w......",
        ".....w65EC21cCCCCCCc12CE43w.....",
        "....w65EC21cCccccccCc12CE43w....",
        "....w5544455554444444433322w....",
        ".dddw4525414531342134213212w....",
        "dTTuw3414525414321431232121wdd..",
        ".dddw2342342342321321221211wTTd.",
        "....dw22312312312121211211wbbnTd",
        "..ddTuww1221221221111111wwbPPpnb",
        ".dTTud..wwwwwwwwwwwwwwww..bPnmpb",
        "gGdddl....dTTud..dTuTdd...bpnmb.",
        "ggGGll...gGdTud.ssddssdd..sbbbs.",
        ".gggg....ggGll..ssssssss...sss..",
    ]
    return render_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-thimble-planter": (build_thimble_planter(), (16, 16)),
        "fa-spool-picnic-table": (build_spool_picnic_table(), (32, 32)),
        "fa-walnut-wheelbarrow": (build_walnut_wheelbarrow(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(
                f"{sprite_id}: size {img.size} != expected {expected_size}"
            )
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()