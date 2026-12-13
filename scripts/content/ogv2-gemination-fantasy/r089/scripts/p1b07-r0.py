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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def render_grid(width: int, height: int, rows: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} expected width {width}, got {len(row)}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Unknown symbol {ch!r} at ({x}, {y})")
            draw.point((x, y), fill=legend[ch])
    return img


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_acorn_skipping_top() -> Image.Image:
    legend = {
        "S": PAL["ink"][0],
        "s": PAL["pavement"][0],
        "g": PAL["foliage"][0],
        "h": PAL["foliage"][2],
        "G": PAL["foliage"][4],
        "L": PAL["foliage"][5],
        "w": PAL["wood"][0],
        "1": PAL["wood"][2],
        "2": PAL["wood"][3],
        "3": PAL["wood"][4],
        "4": PAL["wood"][5],
        "5": PAL["wood"][6],
        "o": PAL["orange"][0],
        "A": PAL["orange"][1],
        "B": PAL["orange"][2],
        "C": PAL["orange"][3],
        "D": PAL["orange"][4],
        "E": PAL["orange"][5],
    }
    rows = [
        "................",
        "......wwww......",
        "....ww4543w.....",
        ".gggw535253w....",
        ".gLGw424532wo...",
        "..ghw535243wDo..",
        "...gw34253wEDDo.",
        "...w453242wEEDo.",
        "...w32432wEDDCo.",
        "...w43241wDCCBo.",
        "...w2321wCCBBABo",
        "...ww121wBBAAAo.",
        "...swwwwwoooooS.",
        "..ssSSSSsSSSSss.",
        "....ssss..ssss..",
        "................",
    ]
    return render_grid(16, 16, rows, legend)


def draw_blueberry_jam_pump() -> Image.Image:
    legend = {
        "S": PAL["ink"][0],
        "s": PAL["pavement"][0],
        "f": PAL["foliage"][0],
        "0": PAL["foliage"][1],
        "1": PAL["foliage"][2],
        "2": PAL["foliage"][3],
        "3": PAL["foliage"][4],
        "4": PAL["foliage"][5],
        "5": PAL["foliage"][6],
        "g": PAL["green"][0],
        "c": PAL["green"][1],
        "C": PAL["green"][2],
        "E": PAL["green"][3],
        "G": PAL["green"][4],
        "H": PAL["green"][5],
        "y": PAL["yellow"][0],
        "u": PAL["yellow"][1],
        "U": PAL["yellow"][2],
        "Y": PAL["yellow"][3],
        "Z": PAL["yellow"][4],
        "W": PAL["yellow"][5],
        "b": PAL["blue"][0],
        "n": PAL["blue"][1],
        "N": PAL["blue"][2],
        "B": PAL["blue"][3],
        "M": PAL["blue"][4],
        "K": PAL["blue"][5],
        "Q": PAL["coolwhite"][4],
    }
    rows = [
        "................................",
        "...........ffffffffff...........",
        ".........ff5554444333ff.........",
        "........f55444444433332f........",
        "........f33444433332221f........",
        ".........f222222221111f.........",
        "..........ffffffffffff..........",
        "..........gg..yZUy..gg..........",
        ".........gHGg.yZYy.gEGg.........",
        "........bgHGGgyZYygEEcgb........",
        ".......bggGGGyWZYUyEEcggb.......",
        "......bgHGGGGyWZZUyEEEccgb......",
        "......bMMggGGyWZYygEEEgNnb......",
        ".....bMKQgGgMyWWZybBgEgNNnb.....",
        ".....bMKQMgMMyWZybBBBgBNnnb.....",
        ".....bMMKKnMMyZYybBBBnBNnnb.....",
        ".....bMMMMMBByZUybBBBNNnnnb.....",
        ".....bMMMBBBByyyybBBNNNnnnb.....",
        ".....bMMBBBBBBnnnBBBNNNnnnb.....",
        ".....bMBBBBBBBBBBBBNNNNnnnb.....",
        "...ff4bMBBBBBBBBBBNNNNnnnb2f....",
        "..f543bBBBBBBBBNNNNNNnnnnb2f....",
        "..f5440bBBBBBBNNNNNnnnnnb022f...",
        ".ff35400bBBBBNNNNnnnnnnb00232f..",
        ".f34454000bBBNNnnnnnnb00023322f.",
        "..ff34443000bbbbbbbb00022321ff..",
        "...Sf234433200000002232211fS....",
        "....sSff112221111122111ffSs.....",
        ".....sSSfffffffffffffffSSs......",
        ".......ssSSSSSSSSSSSSSss........",
        "..........sssssssssss...........",
        "................................",
    ]
    return render_grid(32, 32, rows, legend)


def draw_fan_petal_sled() -> Image.Image:
    legend = {
        "S": PAL["ink"][0],
        "s": PAL["pavement"][0],
        "v": PAL["ink"][0],
        "d": PAL["ink"][1],
        "i": PAL["ink"][2],
        "p": PAL["rooftile"][1],
        "m": PAL["pink"][1],
        "V": PAL["navy"][2],
        "I": PAL["navy"][3],
        "L": PAL["navy"][4],
        "K": PAL["navy"][5],
        "R": PAL["white"][3],
        "Y": PAL["yellow"][3],
        "Z": PAL["yellow"][4],
        "W": PAL["yellow"][5],
        "w": PAL["wood"][0],
        "1": PAL["wood"][1],
        "2": PAL["wood"][3],
        "3": PAL["wood"][4],
        "4": PAL["wood"][5],
        "5": PAL["wood"][6],
    }
    rows = [
        "................................",
        "........vvvvvvv.................",
        "......vvRKKKKLLvv...............",
        ".....vKLLLLLIIIIVv..............",
        "..vvvvvvLLLLIIIIIVv.............",
        ".vRKKKKKLvLLIIIIIVv.............",
        ".vKLLLLLLIvLLIIIIVVv............",
        ".vKLLLLIIIVvLIIpIVVv............",
        ".vKLLLIIpIIvIIppIVv.............",
        ".vLLLLIpIIIVvIppVVv.............",
        "..vLLLIIppIIvppVVvvvvv..........",
        "..vVLLIIpppIvppvKKLLLLvv........",
        "...vVLIIIpppvmpLLLLIIIIVv.......",
        "....vVVIIpppvmmZLLLLIIIVvv......",
        ".....vvVIIvKLpmWZYmpLLLIIv.wwww.",
        "......vKKLLppmZYZmppLLIIVvw4432w",
        ".....vKLLLLIIpmYYmpLLIIVVvw3ww2w",
        ".....vKLLLLIIIpppdLLLIIIVvww.w2w",
        ".....vLLLLIIIIIIVdLLIIVVvv...w2w",
        "......vLLLIIIIIIVVvVVVVvwwwww2w.",
        "......vVVVVIIIIVVVvvddvw5543w2w.",
        ".....wwvddiiiiidddvvvv.w4ww.w3w.",
        ".....w2wvvvvvvvvvvw4wwww34w.w3w.",
        "...ww.w22w4w222222w4w22www..w3w.",
        "...w5wwwww3wwwwwwww3wwws...w3w..",
        "....w44www3wsSSSSsw3wSs...w43w..",
        ".....w444333wwwwww333wwwww43w...",
        "......w44544444444444444332w....",
        "......swwwwwwwwwwwwwwwwwwwwS....",
        "......ssSSSSSSSSSSSSSSSSSSss....",
        ".........ssssssssssssssss.......",
        "................................",
    ]
    return render_grid(32, 32, rows, legend)


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-acorn-cap-skipping-top", (16, 16), draw_acorn_skipping_top()),
        ("fa-fairy-blueberry-jam-pump", (32, 32), draw_blueberry_jam_pump()),
        ("fa-fairy-fan-petal-sled", (32, 32), draw_fan_petal_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()