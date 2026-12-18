import os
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


def build_valid_rgbs() -> set[tuple[int, int, int]]:
    valid: set[tuple[int, int, int]] = set()
    for ramp in PALETTE.values():
        for hex_color in ramp:
            r, g, b, _ = hex_to_rgba(hex_color)
            valid.add((r, g, b))
    return valid


def draw_from_grid(
    size: tuple[int, int],
    rows: list[str],
    legend: dict[str, tuple[int, int, int, int]],
) -> Image.Image:
    w, h = size
    if len(rows) != h:
        raise ValueError(f"Row count mismatch: expected {h}, got {len(rows)}")
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Column count mismatch at row {y}: expected {w}, got {len(row)}")
        x = 0
        while x < w:
            ch = row[x]
            x_end = x
            while x_end + 1 < w and row[x_end + 1] == ch:
                x_end += 1
            if ch != ".":
                if ch not in legend:
                    raise KeyError(f"Unmapped pixel symbol '{ch}' at ({x}, {y})")
                color = legend[ch]
                if x == x_end:
                    draw.point((x, y), fill=color)
                else:
                    draw.rectangle([x, y, x_end, y], fill=color)
            x = x_end + 1
    return img


def make_cloche() -> Image.Image:
    legend = {
        "B": hex_to_rgba(PALETTE["blue"][0]),
        "b": hex_to_rgba(PALETTE["blue"][1]),
        "n": hex_to_rgba(PALETTE["blue"][2]),
        "u": hex_to_rgba(PALETTE["blue"][3]),
        "U": hex_to_rgba(PALETTE["blue"][4]),
        "K": hex_to_rgba(PALETTE["blue"][5]),
        "G": hex_to_rgba(PALETTE["glass"][0]),
        "g": hex_to_rgba(PALETTE["glass"][1]),
        "c": hex_to_rgba(PALETTE["glass"][2]),
        "C": hex_to_rgba(PALETTE["glass"][3]),
        "a": hex_to_rgba(PALETTE["glass"][4]),
        "A": hex_to_rgba(PALETTE["glass"][5]),
        "W": hex_to_rgba(PALETTE["glass"][6]),
        "f": hex_to_rgba(PALETTE["foliage"][0]),
        "l": hex_to_rgba(PALETTE["foliage"][2]),
        "e": hex_to_rgba(PALETTE["foliage"][3]),
        "E": hex_to_rgba(PALETTE["foliage"][4]),
        "L": hex_to_rgba(PALETTE["foliage"][5]),
        "Y": hex_to_rgba(PALETTE["foliage"][6]),
        "S": hex_to_rgba(PALETTE["soil"][0]),
        "s": hex_to_rgba(PALETTE["soil"][1]),
        "d": hex_to_rgba(PALETTE["soil"][2]),
        "D": hex_to_rgba(PALETTE["soil"][3]),
        "X": hex_to_rgba(PALETTE["ink"][0]),
    }
    rows = [
        "......BBBB......",
        ".....BKUunB.....",
        "....GGBnbBGG....",
        "...GAWaCCccgG...",
        "..GAWWaCCccgCG..",
        "..GWACccgccgCG..",
        "..GWfYLccLYfcG..",
        "..GALYYEfEYecG..",
        "..GadsEElEsscG..",
        ".SGAdsdselssCGS.",
        "SGWWAdsslsdaCgGS",
        "SGWWWAWaaCCccgGS",
        "SdGAWWAAaaCCGGsS",
        "SDdsGGGGGGGGssSS",
        ".SDddsdssdsdssS.",
        "..XSSSXSSSSSSX..",
    ]
    return draw_from_grid((16, 16), rows, legend)


def make_seed_tray() -> Image.Image:
    legend = {
        "C": hex_to_rgba(PALETTE["cedar"][0]),
        "c": hex_to_rgba(PALETTE["cedar"][1]),
        "w": hex_to_rgba(PALETTE["cedar"][2]),
        "W": hex_to_rgba(PALETTE["cedar"][3]),
        "m": hex_to_rgba(PALETTE["cedar"][4]),
        "M": hex_to_rgba(PALETTE["cedar"][5]),
        "R": hex_to_rgba(PALETTE["aka"][0]),
        "r": hex_to_rgba(PALETTE["aka"][1]),
        "a": hex_to_rgba(PALETTE["aka"][2]),
        "A": hex_to_rgba(PALETTE["aka"][3]),
        "k": hex_to_rgba(PALETTE["aka"][4]),
        "K": hex_to_rgba(PALETTE["aka"][5]),
        "P": hex_to_rgba(PALETTE["aka"][6]),
        "S": hex_to_rgba(PALETTE["soil"][0]),
        "s": hex_to_rgba(PALETTE["soil"][1]),
        "d": hex_to_rgba(PALETTE["soil"][2]),
        "D": hex_to_rgba(PALETTE["soil"][3]),
        "F": hex_to_rgba(PALETTE["foliage"][0]),
        "f": hex_to_rgba(PALETTE["foliage"][2]),
        "e": hex_to_rgba(PALETTE["foliage"][3]),
        "E": hex_to_rgba(PALETTE["foliage"][4]),
        "L": hex_to_rgba(PALETTE["foliage"][5]),
        "Y": hex_to_rgba(PALETTE["foliage"][6]),
        "X": hex_to_rgba(PALETTE["ink"][0]),
        "x": hex_to_rgba(PALETTE["ink"][1]),
    }
    rows = [
        "................................",
        "....FF..FF...FF..FF...FF..FF....",
        "..CFYLFFYLFCFYLFFYLFCFYLFFYLFC..",
        "..CMdELfeLsWDdELfeLsWdELfeLswC..",
        ".CMSDdsdssSwSDdsdssSwSDdsdssSwC.",
        ".CMmFYLfLYmMWFYLfLYWmwFYLfLYwwC.",
        ".CmDYLEeLFdWDYLEeLFdWDYLEeLFdcC.",
        ".CWSdssfsSScSdssfsSScSdssfsSScC.",
        ".RPPPPKKKKKkRSdsdsSRKKKKkkkAAaR.",
        ".RMWKKkkkkkkkRSssSRkkkkAAAAAwcR.",
        ".RcwkkkAAkkkkaRRRRakkkAAAAaaMwR.",
        ".RkkkkAAAAkkAkPPKKaAAaaaaAAacwR.",
        ".RMWAAaaaaAAAAkkkkAaaaaaarrrMwR.",
        ".RcwaaaaarraaaaaaaaaaarrrrrrcwR.",
        ".RRRRRRRRRRRRRRRRRRRRRRRRRRRRRR.",
        "..xXXXXXXXXXXXXXXXXXXXXXXXXXXx..",
    ]
    return draw_from_grid((32, 16), rows, legend)


def make_compost_bin() -> Image.Image:
    legend = {
        "I": hex_to_rgba(PALETTE["ibushi"][0]),
        "i": hex_to_rgba(PALETTE["ibushi"][1]),
        "g": hex_to_rgba(PALETTE["ibushi"][2]),
        "G": hex_to_rgba(PALETTE["ibushi"][3]),
        "s": hex_to_rgba(PALETTE["ibushi"][4]),
        "S": hex_to_rgba(PALETTE["ibushi"][5]),
        "W": hex_to_rgba(PALETTE["ibushi"][6]),
        "m": hex_to_rgba(PALETTE["moss"][1]),
        "M": hex_to_rgba(PALETTE["moss"][2]),
        "L": hex_to_rgba(PALETTE["cha"][0]),
        "l": hex_to_rgba(PALETTE["cha"][1]),
        "b": hex_to_rgba(PALETTE["cha"][2]),
        "B": hex_to_rgba(PALETTE["cha"][3]),
        "c": hex_to_rgba(PALETTE["cha"][4]),
        "C": hex_to_rgba(PALETTE["cha"][5]),
        "H": hex_to_rgba(PALETTE["cha"][6]),
        "w": hex_to_rgba(PALETTE["wood"][3]),
        "o": hex_to_rgba(PALETTE["wood"][5]),
        "D": hex_to_rgba(PALETTE["darkwood"][0]),
        "d": hex_to_rgba(PALETTE["darkwood"][1]),
        "k": hex_to_rgba(PALETTE["darkwood"][2]),
        "K": hex_to_rgba(PALETTE["darkwood"][3]),
        "e": hex_to_rgba(PALETTE["soil"][1]),
        "E": hex_to_rgba(PALETTE["soil"][2]),
        "t": hex_to_rgba(PALETTE["soil"][3]),
        "X": hex_to_rgba(PALETTE["ink"][0]),
        "x": hex_to_rgba(PALETTE["ink"][1]),
    }
    rows = [
        "................................",
        ".............LLLLLL.............",
        "...........LLHCHcBbLL...........",
        ".........LLHCoCbBwbblLL.........",
        ".....IIIILLCoHbHCcBbwLLIIII.....",
        "....IWSsILLHcCbCoBwbblLIgSgI....",
        "....ISsILLHCoHbCcBbwblLLIsgI....",
        "...IWSILLCHoCbHcBwbblwbLLISgI...",
        "...ISsILHCoHbCcoBwbblBbbLIsgI...",
        "...IWSILCoHcBbCoBbwlBbwblISgI...",
        "..IWSILbCHoCbHcBbwblwbbllbISgI..",
        "..IWSiLLbcCoBbHcBbwlbbllLLiSgI..",
        "..IWSiWWSSLCcLSSSSLCbLsssSiGgI..",
        "..IWsiiSSssLLssGGssLLssGGiiGgI..",
        "..IWsiSSssGGGGssGsGGGGggGiiGgI..",
        "..IWGigggGGiiGGGggggGgggiiiGgI..",
        "..IWGiDddkdkbddddkdddkdddDiGgI..",
        "..IWGiWSSSsssSSiSSsssSSsGsiGgI..",
        "..IWsiiSssGGGssGGGGssGGGsiiGgI..",
        "..IWGiGsGGGGgGGiiGGGGggggGiGgI..",
        "..IWgiggggGGGggggiiGGGgggiiggI..",
        "..IWgiDddkddeddddkdddkdddDiggI..",
        "..IWGiSSssGGssSSssGGiGGssGiGgI..",
        "..IWgiiMsGGGggGGGGggGGGgmiiggI..",
        "..IsgimmggGIIIIIIIIIIgggmiiggI..",
        "..IsgiDddkIDKetEEKkkdDdddDiggI..",
        "..ISgiSSsGIDKEtEEeKkdDISsGiggI..",
        "..IGgiiGggIDtEEeKKkddDIggiiggI..",
        "..IIIIIIIDKEtEeKKkkkddDIIIIIII..",
        "...xXXXXDkEeKKkkkkdddddDXXXXx...",
        "........xXDDdkkkkdddDDXx........",
        "..........xXXXXXXXXXXx..........",
    ]
    return draw_from_grid((32, 32), rows, legend)


def verify_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    valid_rgbs: set[tuple[int, int, int]],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(
                    f"{sprite_id}: RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(1632)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = build_valid_rgbs()

    sprites = [
        ("fa-garden-cloche", (16, 16), make_cloche()),
        ("fa-garden-seed-tray", (32, 16), make_seed_tray()),
        ("fa-garden-compost-bin", (32, 32), make_compost_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, valid_rgbs, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()