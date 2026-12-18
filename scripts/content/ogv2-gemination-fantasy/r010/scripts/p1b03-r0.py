import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


PALETTE: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_RAW.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c)
    for shades in PALETTE_RAW.values()
    for c in shades
}


def render_grid(
    width: int,
    height: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> Image.Image:
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} length {len(row)} != {width}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in cmap:
                raise ValueError(f"Unmapped pixel key {ch!r} at ({x}, {y})")
            draw.point((x, y), fill=cmap[ch])
    return img


def draw_lacquer_seed_pod() -> Image.Image:
    cmap = {
        "s": PALETTE["asphalt"][0],
        "z": PALETTE["asphalt"][1],
        "B": PALETTE["brick"][0],
        "1": PALETTE["brick"][1],
        "2": PALETTE["brick"][2],
        "3": PALETTE["brick"][3],
        "4": PALETTE["brick"][4],
        "5": PALETTE["brick"][5],
        "6": PALETTE["brick"][6],
        "c": PALETTE["cream"][0],
        "d": PALETTE["cream"][1],
        "e": PALETTE["cream"][2],
        "f": PALETTE["cream"][3],
        "g": PALETTE["cream"][4],
        "h": PALETTE["cream"][5],
        "i": PALETTE["cream"][6],
        "K": PALETTE["kuro"][0],
        "k": PALETTE["kuro"][1],
        "m": PALETTE["kuro"][2],
        "n": PALETTE["kuro"][4],
        "w": PALETTE["kuro"][7],
    }
    rows = [
        "................................",
        ".........BBBBBBBBBBBBBB.........",
        "......BBB56665554444332BB...BB..",
        "..BB.BB456655444333322234BBB54B.",
        ".B56B4554332211111111223345542B.",
        ".B4344321dddeefghhhgfeedd12332B.",
        "..B221degKKghhiiiihhgKKgedBBBB..",
        "...BBBdfKwnKdhiKKghgKwnKfeB.....",
        "....BefgKmkKdhKwnKghKmkKdfB.....",
        "....B45egKKddgKmkKdghKKdfeBBBB..",
        "....B5654effgghKKddfgfee455432B.",
        "....B3456665544445554444332212B.",
        ".....B234554433233443322211BBB..",
        "......BB1223332221222111BBBszz..",
        ".......zBBBBBBBBBBBBBBBBsssz....",
        "........zzzsssssssssssszzz......",
    ]
    return render_grid(32, 16, rows, cmap)


def draw_pellet_tumbler() -> Image.Image:
    cmap = {
        "s": PALETTE["asphalt"][0],
        "z": PALETTE["asphalt"][1],
        "K": PALETTE["kuro"][0],
        "k": PALETTE["kuro"][1],
        "m": PALETTE["kuro"][2],
        "n": PALETTE["kuro"][3],
        "p": PALETTE["kuro"][4],
        "C": PALETTE["orange"][0],
        "1": PALETTE["orange"][1],
        "2": PALETTE["orange"][2],
        "3": PALETTE["orange"][3],
        "4": PALETTE["orange"][4],
        "5": PALETTE["orange"][5],
        "R": PALETTE["red"][0],
        "r": PALETTE["red"][1],
        "a": PALETTE["red"][2],
        "b": PALETTE["red"][3],
        "d": PALETTE["red"][4],
        "e": PALETTE["red"][5],
        "S": PALETTE["steel"][0],
        "u": PALETTE["steel"][1],
        "v": PALETTE["steel"][2],
        "w": PALETTE["steel"][3],
        "x": PALETTE["steel"][4],
        "y": PALETTE["steel"][5],
        "q": PALETTE["steel"][6],
    }
    rows = [
        "................................",
        "................................",
        "..........CCCCCCCC..............",
        "........CC45555443CC............",
        ".......C454CCCCCC332C...........",
        "......C45C1RedRed1C32C..........",
        ".....C45C1RbaRbaRedC22C.........",
        ".....C4CRedRedRrbaRrC2C.........",
        "....C45CRbaRbaRedRedC21CSSSSS...",
        "....C45CrRedRedbaRbaC21SyqqxxS..",
        "....C454CRbaRbaRedRC321SyxSSwS..",
        "....C4554CrRedRrbaC3211SxS.SwS..",
        "....C4544C45544332C3211SxS.SwS..",
        "..KKC45543CCCCCCCC3221SSxySwSSS.",
        "..KpC45544333333322211ySxyxSqqS.",
        "..KnC11544333333222111wSxvwSxwS.",
        "..KmC45111443333221111uSwvSvSSS.",
        "..KkC44541111111114211SSwS.SvS..",
        "...KnC3454534334322211CSwS.SvS..",
        "...KmC3443333322222111CSvSSSuS..",
        "...KnmC23333222211211CkSwvvuuS..",
        "...KnmKC223222211111CKmSvuuuuS..",
        "...KnmK.CC22221111CC.KmKSSSSS...",
        "...KnmK...CC1111CC...KmkK.......",
        "...KnmK...KCCCCCCK...KmkK.......",
        "..KpnmKKKKKmmmmmmKKKKKnmkK......",
        "..KpnmmnnnnnmmmmmmkknmmkkK......",
        "..KmmkkKKKKKKKKKKKKKKmmkkKzz....",
        ".zKKKKKKssssssssssssKKKKKKsz....",
        ".zsssssszzzzzzzzzzzzssssssz.....",
        "...zzzz..............zzzz.......",
        "................................",
    ]
    return render_grid(32, 32, rows, cmap)


def draw_mushroom_paper_mold() -> Image.Image:
    cmap = {
        "s": PALETTE["asphalt"][0],
        "z": PALETTE["asphalt"][1],
        "W": PALETTE["cedar"][0],
        "1": PALETTE["cedar"][1],
        "2": PALETTE["cedar"][2],
        "3": PALETTE["cedar"][3],
        "4": PALETTE["cedar"][4],
        "5": PALETTE["cedar"][5],
        "6": PALETTE["cedar"][6],
        "C": PALETTE["cream"][0],
        "d": PALETTE["cream"][1],
        "e": PALETTE["cream"][2],
        "f": PALETTE["cream"][3],
        "g": PALETTE["cream"][4],
        "h": PALETTE["cream"][5],
        "i": PALETTE["cream"][6],
        "K": PALETTE["kuro"][0],
        "k": PALETTE["kuro"][1],
        "m": PALETTE["kuro"][3],
        "n": PALETTE["kuro"][4],
    }
    rows = [
        ".................CCC............",
        "..WWWWWWWWWWWWWWChifCWWWWWWWWW..",
        ".W4666665555555ChiiifC55554443W.",
        ".W65hiihghhihgedhiiifCKnkmkm43W.",
        ".W65ihghiihghedghiifCKnknkmk43W.",
        ".W54hihhghigedghifCKknknkmkm43W.",
        ".W54hghihghedhifCKnknkmkmkmk32W.",
        ".W54fggfggfeifCKknknkmkmkmkm32W.",
        ".W4665555555445555544444444432W.",
        ".W2344443444443443334333233321W.",
        ".W3233323333233322322221222212W.",
        ".W221WWWWWWWWWWWWWWWWWWWWWW211W.",
        ".W432W.W21W..........W21W.W321W.",
        ".W432WzWWWW..........WWWWzW321W.",
        ".WWWWWsssszzzzzzzzzzzzssssWWWWW.",
        ".zssssz..................zssssz.",
    ]
    return render_grid(32, 16, rows, cmap)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lacquer-seed-pod", (32, 16), draw_lacquer_seed_pod()),
        ("fa-pellet-tumbler", (32, 32), draw_pellet_tumbler()),
        ("fa-mushroom-paper-mold", (32, 16), draw_mushroom_paper_mold()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()