import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def render_grid(width: int, height: int, rows: list[str], legend: dict[str, str]) -> Image.Image:
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rgba_map = {ch: hex_to_rgba(hx) for ch, hx in legend.items()}
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} width {len(row)} != expected {width}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in rgba_map:
                raise ValueError(f"Unknown legend symbol '{ch}' at ({x}, {y})")
            draw.point((x, y), fill=rgba_map[ch])
    return img


def draw_thawed_snowdrop_bulb() -> Image.Image:
    legend = {
        "s": PALETTE["ink"][0],
        "q": PALETTE["tile"][1],
        "Q": PALETTE["tile"][3],
        "W": PALETTE["tile"][6],
        "u": PALETTE["soil"][0],
        "d": PALETTE["soil"][1],
        "e": PALETTE["soil"][2],
        "f": PALETTE["soil"][3],
        "t": PALETTE["soil"][4],
        "b": PALETTE["wood"][0],
        "1": PALETTE["wood"][1],
        "2": PALETTE["wood"][2],
        "3": PALETTE["wood"][3],
        "4": PALETTE["wood"][4],
        "5": PALETTE["wood"][5],
        "6": PALETTE["cedar"][5],
        "7": PALETTE["cedar"][6],
        "k": PALETTE["foliage"][0],
        "g": PALETTE["foliage"][1],
        "j": PALETTE["foliage"][2],
        "m": PALETTE["foliage"][3],
        "n": PALETTE["foliage"][4],
        "p": PALETTE["foliage"][5],
        "P": PALETTE["foliage"][6],
        "y": PALETTE["yellow"][0],
        "G": PALETTE["yellow"][3],
        "Y": PALETTE["yellow"][4],
        "H": PALETTE["yellow"][5],
        "o": PALETTE["orange"][0],
        "r": PALETTE["orange"][1],
        "R": PALETTE["orange"][2],
        "a": PALETTE["orange"][3],
        "A": PALETTE["orange"][4],
    }
    rows = [
        "................................",
        ".......kk.......................",
        "......kPPk.............kk.......",
        "......kPPpk...........kppk......",
        "......kPPmk.yyy..yyy.kppnjk.....",
        "......kPpmkyHHYyyYGYykpmnjk.....",
        "......kPpmkyHHHYyYGGykpmnjk.....",
        "......kpmnyHyoYYYYoyGyknmjk.....",
        "......kpyHHoHHYaaYGYoGGymjk.....",
        "......kpyHHoHYRrrRAGoYGymjk.....",
        "......kpyHGoHYrHYrAGoYGymjk.....",
        "......kpmyGoGYRrrRAGoGynmjk.....",
        ".......kpmyoGYYaaYYGoynmjk......",
        ".......kpmyHooYYYYooGynmjk......",
        "........kpyHHYypmyYGGymjk.......",
        "........kpmyyykpmkyyynmjk.......",
        ".........bkpmnkpmkpnmkb.........",
        ".........b65kmnkpkmnk3b.........",
        "........b66532333323432b........",
        ".......b6776535543443221b.......",
        "......b667655355443433221b......",
        "....ufb655543544434332211bdu....",
        "...utfb555443444333322211bedu...",
        "..ufeedb5444344333322211bdeefu..",
        "..ueqQWqb44333332222111bdfetdu..",
        "..udqqqedubb33222211bbudqqdduu..",
        "...udefeeddubbbbbbbbuddeefedu...",
        "....uddeeeffeeddddddeeeddddu....",
        "......uudddddduuuuuudddduu......",
        ".......suuuuuusssssuuuuus.......",
        "..........ssssssssssss..........",
        "................................",
    ]
    return render_grid(32, 32, rows, legend)


def draw_wild_rhubarb_free_gingko() -> Image.Image:
    legend = {
        "s": PALETTE["ink"][0],
        "u": PALETTE["soil"][0],
        "d": PALETTE["soil"][1],
        "e": PALETTE["soil"][2],
        "f": PALETTE["soil"][3],
        "t": PALETTE["soil"][4],
        "T": PALETTE["soil"][5],
        "w": PALETTE["wood"][0],
        "W": PALETTE["wood"][2],
        "m": PALETTE["wood"][4],
        "M": PALETTE["wood"][5],
        "y": PALETTE["yellow"][0],
        "o": PALETTE["orange"][0],
        "a": PALETTE["orange"][3],
        "g": PALETTE["yellow"][2],
        "G": PALETTE["yellow"][3],
        "Y": PALETTE["yellow"][4],
        "H": PALETTE["yellow"][5],
    }
    rows = [
        "................",
        ".....yyyy.yyyy..",
        "....yHHHYyYGGYo.",
        "...yHHHHYYYGGGYo",
        "...yHHYgYYYgGGao",
        "....yYGYgYYgGao.",
        ".....yYGYgYGao..",
        "......oyGGGoo...",
        "..yyyy.owMWo....",
        ".yHHHYy.wMW.....",
        "yHHHHHYywMW.....",
        "yHHYgYYYMMW.....",
        "yYGGYgYYwMW.....",
        ".yGGGYYowMW.....",
        "..yooyo.wMW.....",
        "......yyYHYyy...",
        "....yyYHHHHYYyy.",
        "...yHHHHYgYgGGYo",
        "...yHHHYgyoyGGGo",
        "...yHHHYo..yGGao",
        "...yYGGYo..yGGao",
        "....yGGYo..yGao.",
        ".....oooo..ooo..",
        "......wMW.......",
        "......wMW.......",
        "...uutwMWfuu....",
        "..utTTtfffeuu...",
        "..utfeeeedddu...",
        "..ueedddddduu...",
        "...uuuuuuuuu....",
        "...sssssssss....",
        "................",
    ]
    return render_grid(16, 32, rows, legend)


def draw_fallen_cocoa_pod() -> Image.Image:
    legend = {
        "s": PALETTE["ink"][0],
        "S": PALETTE["wood"][0],
        "w": PALETTE["wood"][0],
        "W": PALETTE["wood"][2],
        "m": PALETTE["wood"][4],
        "M": PALETTE["wood"][6],
        "o": PALETTE["orange"][0],
        "y": PALETTE["yellow"][0],
        "r": PALETTE["orange"][1],
        "R": PALETTE["rooftile"][3],
        "a": PALETTE["orange"][2],
        "g": PALETTE["orange"][3],
        "G": PALETTE["yellow"][3],
        "Y": PALETTE["yellow"][4],
        "H": PALETTE["yellow"][5],
    }
    rows = [
        "................",
        "....yyyyyy......",
        "...yYHHHHYyy....",
        "..yYHHYYYYGGy...",
        "..yYRrrrrRRRGo..",
        ".wwyYHHHHYYYGRo.",
        "wMMwYGGGGYYYGRo.",
        "wmWwrRRRRrrrRRRo",
        ".wwogYYYYGGGGRo.",
        "..oogGGGGggaRo..",
        "...orrrrrrrRo...",
        "...oaggggggao...",
        "....oooooooo....",
        "....SSssssSS....",
        ".....ssssss.....",
        "................",
    ]
    return render_grid(16, 16, rows, legend)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-thawed-snowdrop-bulb", (32, 32), draw_thawed_snowdrop_bulb()),
        ("fa-wild-rhubarb-free-gingko", (16, 32), draw_wild_rhubarb_free_gingko()),
        ("fa-fallen-cocoa-pod", (16, 16), draw_fallen_cocoa_pod()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()