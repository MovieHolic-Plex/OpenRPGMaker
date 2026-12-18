import sys
import os
from pathlib import Path
from PIL import Image

PALETTE = {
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


VALID_RGABS = set()
C = {}
for ramp, shades in PALETTE.items():
    C[ramp] = [hex_to_rgba(s) for s in shades]
    for rgba in C[ramp]:
        VALID_RGABS.add(rgba[:3])


def render_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = cmap[ch]
    return img


def verify_sprite(img, expected_w, expected_h):
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Invalid size {img.size}, expected {(expected_w, expected_h)}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGABS:
                raise ValueError(f"Color {(r,g,b)} at ({x},{y}) not in locked palette")


def make_sea_bag():
    cmap = {
        "S": C["ink"][0],
        "0": C["kuro"][0],
        "1": C["kuro"][1],
        "2": C["kuro"][2],
        "3": C["kuro"][3],
        "4": C["kuro"][4],
        "5": C["kuro"][5],
        "r": C["straw"][0],
        "R": C["straw"][1],
        "p": C["straw"][2],
        "P": C["straw"][3],
        "h": C["straw"][4],
        "H": C["straw"][5],
        "c": C["cream"][0],
        "C": C["cream"][1],
        "m": C["cream"][2],
        "M": C["cream"][3],
        "i": C["cream"][4],
        "I": C["cream"][5],
        "W": C["cream"][6],
    }
    grid = [
        "....00....00....",
        "...0430000320...",
        "..045430034310..",
        "..034010010320..",
        "...0320000210...",
        "...0210110110...",
        "...rRppPPppRr...",
        "..rPphHPPppRrr..",
        "...rRpPrrPpRr...",
        "..02320rp01210..",
        ".034432rr232210.",
        ".04543322332210.",
        "034543cCCc232110",
        "03443cIWWMc32210",
        "0343cIWWWWMc2210",
        "0343cIWIIWMc2110",
        "0233cI00I00c2210",
        "0233cI00I00c2110",
        "0233cIIW0IMc2110",
        "02333cIIMMc32110",
        "02343cI0I0c22110",
        "023433cccc221110",
        "0234433222221110",
        "0123433222211110",
        "0123332221211110",
        "0122322211111100",
        ".01222211111110.",
        ".01122111111100.",
        "..01111111110S..",
        "..S001111100SS..",
        "...SSSSSSSSSS...",
        "....SSSSSSSS....",
    ]
    return render_grid(grid, cmap)


def make_pearl_oyster():
    cmap = {
        "d": C["straw"][0],
        "s": C["straw"][1],
        "m": C["straw"][2],
        "l": C["straw"][3],
        "b": C["straw"][4],
        "y": C["straw"][5],
        "v": C["ink"][0],
        "V": C["ink"][1],
        "u": C["ink"][2],
        "p": C["pavement"][1],
        "P": C["pavement"][2],
        "q": C["pavement"][3],
        "Q": C["pavement"][4],
        "k": C["pink"][0],
        "K": C["pink"][1],
        "n": C["pink"][2],
        "N": C["pink"][3],
        "e": C["pink"][4],
        "E": C["pink"][5],
        "c": C["cream"][0],
        "C": C["cream"][1],
        "a": C["cream"][2],
        "A": C["cream"][3],
        "i": C["cream"][4],
        "I": C["cream"][5],
        "W": C["cream"][6],
        "0": C["ibushi"][0],
        "1": C["ibushi"][1],
        "2": C["ibushi"][2],
        "3": C["ibushi"][3],
        "4": C["ibushi"][4],
        "5": C["ibushi"][5],
        "6": C["ibushi"][6],
    }
    grid = [
        "...........vvv....vvv...........",
        ".......vvvvqQpvvvvpPuvvvv.......",
        ".....vvqQQpvqPuvvvuPpvpPuvv.....",
        "....vqQQPpvqpPuvvvuPpvupPpuv....",
        "...vqQQPpvqppPuvvvuPpvvupPpuv...",
        "..vvqQPpvqppPuvvvvuPppvvupPpvv..",
        ".vqQpPpvqppPuvkKKkvupPpvvupPpu..",
        ".vqQPpvqppPukKNNnNKkvpPpvvupPuv.",
        "vvqQPpvqpPukNeeeNneNKvuPpvvupPvv",
        "vqQPpvqpPukNeEEEeeeNnKvuPpvvupPv",
        "vqQPpvqpukNeEEcCCCceNnKvuPpvvupv",
        "vqPpvqpukNeEEcIWWWAcenNKvuPpvvuv",
        "vvPpvqpukNeEcIWWWWWAcenKvuPpvvvv",
        ".vPpvqpukNeEcWWWIWWAcenKvuPpvvv.",
        ".vvpvqpukNeEcWIIIIIAcenKvuPpvv..",
        "..vvvqpukNeEcIIAAAACcenKvuPvv...",
        "..000vvukNeEecCAAACceenKvv000...",
        ".045400ukNneeecccccceenKv03210..",
        "04665430kKNnneeeeeeeenKK0343210.",
        "0565432100kKNNnnnnnnKKk023432110",
        "045432104500kKKKKKKKk00342123210",
        "03432104665400000000034542012210",
        ".032104565432104540123443201120.",
        ".d0110345432104665401233210110d.",
        "dsd00023432110455430112221000dsd",
        "dssd001232211034432011121100dssd",
        "dsmldd01221100233210011110ddsssd",
        ".dsmlbd00110dd02210dd0000ddsmlsd",
        "..dsmlybdddddd01110dddddddsmmlsd",
        "...dssmllbbbbb00000bbbbbbmmlssd.",
        ".....ddssmmmmmmmmmmmmmmmmssddd..",
        "........ddddddddddddddddddd.....",
    ]
    return render_grid(grid, cmap)


def make_peg_leg_stool():
    cmap = {
        "S": C["ink"][0],
        "0": C["kuro"][0],
        "1": C["kuro"][1],
        "2": C["kuro"][2],
        "3": C["kuro"][3],
        "4": C["kuro"][4],
        "r": C["red"][0],
        "R": C["red"][1],
        "m": C["red"][2],
        "M": C["red"][3],
        "l": C["red"][4],
        "L": C["red"][5],
        "w": C["wood"][0],
        "W": C["wood"][1],
        "p": C["wood"][2],
        "P": C["wood"][3],
        "q": C["wood"][4],
        "Q": C["wood"][5],
        "b": C["yellow"][0],
        "B": C["yellow"][1],
        "g": C["yellow"][2],
        "G": C["yellow"][3],
        "y": C["yellow"][4],
        "Y": C["yellow"][5],
    }
    grid = [
        "....rrrrrrrr....",
        "..rrllLLLLmmrr..",
        ".rllLLMMMMMMmmr.",
        ".rlLMMMMMMMMRmr.",
        ".0rmMMMMMMMRRr0.",
        ".030rrRRRRrr010.",
        "..033200002110..",
        "..w0332211110w..",
        ".wQp00222100pPw.",
        ".wQPw.0210.wPPw.",
        "wQPw..wqpW..wPPw",
        "wQPw..wQPw..wPPw",
        "wPw...bYYB...wPw",
        "SSS...bGgb...SSS",
        "......bGGb......",
        ".....SSSSSS.....",
    ]
    return render_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-black-sail-sea-bag", make_sea_bag(), 16, 32),
        ("fa-beached-pearl-oyster", make_pearl_oyster(), 32, 32),
        ("fa-pirate-peg-leg-stool", make_peg_leg_stool(), 16, 16),
    ]

    for sprite_id, img, w, h in sprites:
        verify_sprite(img, w, h)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


if __name__ == "__main__":
    main()