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


def hex_to_rgba(hex_code: str) -> tuple[int, int, int, int]:
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for shades in PALETTE.values():
        for hex_code in shades:
            r, g, b, _ = hex_to_rgba(hex_code)
            valid.add((r, g, b))
    return valid


def render_pixel_grid(width: int, height: int, rows: list[str], legend: dict[str, str | None]) -> Image.Image:
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rgba_map: dict[str, tuple[int, int, int, int] | None] = {
        ch: (None if val is None else hex_to_rgba(val))
        for ch, val in legend.items()
    }
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} width mismatch: expected {width}, got {len(row)}")
        x = 0
        while x < width:
            ch = row[x]
            if ch not in rgba_map:
                raise KeyError(f"Unknown symbol '{ch}' at ({x}, {y})")
            color = rgba_map[ch]
            x_end = x
            while x_end + 1 < width and row[x_end + 1] == ch:
                x_end += 1
            if color is not None:
                if x_end > x:
                    draw.rectangle((x, y, x_end, y), fill=color)
                else:
                    draw.point((x, y), fill=color)
            x = x_end + 1
    return img


def draw_briar_rose_lamp() -> Image.Image:
    legend = {
        ".": None,
        "s": PALETTE["asphalt"][0],
        "z": PALETTE["pavement"][0],
        "g": PALETTE["foliage"][0],
        "1": PALETTE["foliage"][1],
        "2": PALETTE["foliage"][2],
        "3": PALETTE["foliage"][3],
        "4": PALETTE["foliage"][4],
        "5": PALETTE["foliage"][5],
        "6": PALETTE["foliage"][6],
        "m": PALETTE["moss"][4],
        "w": PALETTE["wood"][0],
        "t": PALETTE["brick"][2],
        "T": PALETTE["brick"][4],
        "p": PALETTE["pink"][0],
        "P": PALETTE["pink"][1],
        "r": PALETTE["pink"][2],
        "R": PALETTE["pink"][3],
        "k": PALETTE["pink"][4],
        "K": PALETTE["pink"][5],
        "u": PALETTE["aka"][6],
        "o": PALETTE["yellow"][0],
        "O": PALETTE["orange"][3],
        "y": PALETTE["yellow"][3],
        "Y": PALETTE["yellow"][4],
        "L": PALETTE["yellow"][5],
        "W": PALETTE["white"][6],
    }
    rows = [
        "................................",
        "..............gggggggg..........",
        "............gg55554432gg.w......",
        "...........g55443333221gTw......",
        "..........g5432gggg22211tg......",
        ".........gg432g....gg33211g.....",
        ".......gg54321gg.....g43211g....",
        ".....gpgg543422ggp....g43211g...",
        "....gpKkg43g22g21gp...wt4321g...",
        "...pKKkkRggKggRrgPp....g43211g..",
        "..pKKkkkRRkkkRRrrPPp...g54321Tw.",
        "..pKkkRRppkkkppRrrPp...g54321tg.",
        ".pKkkRRpKKkkkRRpRrrPp..g543211g.",
        ".pKkRRRpKkkkkRRpRrrPp..g543211g.",
        ".pKkRRpKkkkkpRRrPRrrPp.g543211g.",
        ".pkRRppKkkkupRrrpRrrPpwt543211g.",
        "..pppp.pKkuYLuRrp.ppp..g654321g.",
        "........ppYLWLYpp......g654321g.",
        ".........oYLWWLYo.....g654321tw.",
        ".........oOYYYYOo.....g654321g..",
        "..........ooOOoo.....g654321g...",
        ".......gggggggggggggg654321g....",
        ".....gg5566mYYm66443354321g.....",
        "...gg5556mYYLLYYm64434321g......",
        "..g554436myYYYYym632222111g.....",
        ".g54322236mmyymm63334433211g....",
        "..g44443334666644332223321g.....",
        "..zgg3333223333222211111ggz.....",
        "..zssggg2222221111111gggssz.....",
        "....zsssgggggggggggggsssz.......",
        "......zzssssssssssssszz.........",
        "................................",
    ]
    return render_pixel_grid(32, 32, rows, legend)


def draw_pumpkin_seed_sled() -> Image.Image:
    legend = {
        ".": None,
        "s": PALETTE["asphalt"][0],
        "z": PALETTE["pavement"][0],
        "c": PALETTE["cream"][0],
        "1": PALETTE["cream"][1],
        "2": PALETTE["cream"][2],
        "3": PALETTE["cream"][3],
        "4": PALETTE["cream"][4],
        "5": PALETTE["cream"][5],
        "6": PALETTE["cream"][6],
        "w": PALETTE["wood"][0],
        "d": PALETTE["wood"][2],
        "D": PALETTE["wood"][3],
        "b": PALETTE["wood"][4],
        "B": PALETTE["wood"][5],
        "C": PALETTE["cedar"][5],
        "v": PALETTE["ink"][0],
        "V": PALETTE["ink"][1],
        "p": PALETTE["ink"][2],
        "M": PALETTE["rooftile"][1],
        "q": PALETTE["white"][0],
        "Q": PALETTE["white"][1],
    }
    rows = [
        "................................",
        "...........ccccccccccccccc......",
        "........ccc666666665555544ccc...",
        "......cc6vQQqqpv2222333333443c..",
        ".....c66vQ55554qV4444444333443c.",
        ".ww.c665qM54443Mv5544444433343c.",
        ".wCBwc65MvpMMMMv44443333322343c.",
        ".wBdw.ccpv5555555544444333443cc.",
        "..wBdw..cvv22222222222111122cc..",
        "...wBdw...cc11111111111111cc....",
        "....wCBw....cccccccccccccc......",
        ".....wCBwwwwBDw........wBDw.ww..",
        "......wwBBBBbbwwwwwwwwwwbbBwBw..",
        "......zswddddddddddddddddddBwz..",
        ".....zssswwwwwwwwwwwwwwwwwwwssz.",
        ".......zzzssssssssssssssssszzz..",
    ]
    return render_pixel_grid(32, 16, rows, legend)


def draw_clover_card_stand() -> Image.Image:
    legend = {
        ".": None,
        "s": PALETTE["asphalt"][0],
        "z": PALETTE["pavement"][0],
        "g": PALETTE["foliage"][0],
        "1": PALETTE["foliage"][1],
        "2": PALETTE["foliage"][2],
        "3": PALETTE["foliage"][3],
        "4": PALETTE["foliage"][4],
        "5": PALETTE["foliage"][5],
        "6": PALETTE["foliage"][6],
        "w": PALETTE["wood"][0],
        "d": PALETTE["wood"][2],
        "D": PALETTE["wood"][3],
        "b": PALETTE["wood"][4],
        "B": PALETTE["wood"][5],
        "E": PALETTE["cedar"][5],
        "m": PALETTE["maple"][0],
        "M": PALETTE["maple"][3],
        "c": PALETTE["cream"][0],
        "p": PALETTE["cream"][1],
        "P": PALETTE["cream"][2],
        "q": PALETTE["cream"][3],
        "Q": PALETTE["cream"][4],
        "K": PALETTE["cream"][5],
        "W": PALETTE["cream"][6],
        "u": PALETTE["blue"][4],
        "U": PALETTE["blue"][5],
        "y": PALETTE["yellow"][4],
        "r": PALETTE["pink"][3],
        "f": PALETTE["green"][4],
    }
    rows = [
        "................................",
        "............gggggggg............",
        "..........gg66555544gg..........",
        ".........g655554444333g.........",
        "........g65554423444332g........",
        "........g55466423466332g........",
        "........g54644423444632g........",
        ".........g444432333332g.........",
        "...gggg...g4333223321g...gggg...",
        "..g6654ggccccc4223cccccgg4432g..",
        ".g655544cWWWWKccccKQQQQc333321g.",
        ".g65544mcWWKKKKQpKKQQQQcm33321g.",
        ".g55463mcWWUyuuKpKuuuyQcm36321g.",
        ".g54632mcWWUuruKpKuuffQcm33621g.",
        ".g52223mcWWfrrfKpKffffQcm22221g.",
        ".g54433mcWWffffKpKKKKQQcm33321g.",
        ".g44432mcWWKKKKKpKpPPpQcm33221g.",
        ".g44332mcWWpPPpKpKKKKQQcm32211g.",
        ".g33321mcWWKKKKKpKpPPQQcm22111g.",
        "..g3321mcKKKKQQpcQQQQQQcm2111g..",
        "...ggggmccccccqccqccccccmgggg...",
        "......gmMqqqqPPppPPqqqqMmg......",
        ".......g54gmmmmMMmmmmg32g.......",
        "........gggwwBBbbDDwwggg........",
        ".........wwEBBbwwbBBDww.........",
        ".......wwEEBBbdwwdbBBDdww.......",
        "......wEEBBbddw..wdbBBDDdw......",
        ".....zwEBBbddwzsszwddBDDdwz.....",
        "....zswdddddwzsssszwdddddwsz....",
        "....zsswwwwwwsssssswwwwwwssz....",
        ".....zzsssssssszzsssssssszz.....",
        "................................",
    ]
    return render_pixel_grid(32, 32, rows, legend)


def validate_sprite(
    sprite_id: str,
    img: Image.Image,
    expected_size: tuple[int, int],
    valid_rgbs: set[tuple[int, int, int]],
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main() -> None:
    random.seed(0)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    valid_rgbs = build_valid_rgb_set()

    sprites = [
        ("fa-fairy-briar-rose-lamp", (32, 32), draw_briar_rose_lamp()),
        ("fa-fairy-pumpkin-seed-sled", (32, 16), draw_pumpkin_seed_sled()),
        ("fa-fairy-clover-card-stand", (32, 32), draw_clover_card_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size, valid_rgbs)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(pathlib.Path(out_path), format="PNG")


if __name__ == "__main__":
    main()