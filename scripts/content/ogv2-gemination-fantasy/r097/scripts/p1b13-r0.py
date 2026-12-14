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


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgba(hx)[:3]
    for shades in PALETTE.values()
    for hx in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def render_grid(width: int, height: int, rows: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} width {len(row)} != {width}")
        x = 0
        while x < width:
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            if ch not in legend:
                raise KeyError(f"Unmapped pixel symbol '{ch}' at ({x}, {y})")
            color = legend[ch]
            x_end = x
            while x_end + 1 < width and row[x_end + 1] == ch:
                x_end += 1
            if x_end == x:
                img.putpixel((x, y), color)
            else:
                draw.rectangle([x, y, x_end, y], fill=color)
            x = x_end + 1
    return img


def draw_bowing_bison() -> Image.Image:
    legend = {
        "s": c("ink", 0),
        "z": c("ink", 1),
        "0": c("kuro", 0),
        "1": c("kuro", 1),
        "2": c("kuro", 2),
        "3": c("kuro", 3),
        "4": c("kuro", 4),
        "5": c("kuro", 5),
        "6": c("kuro", 6),
        "P": c("stone", 0),
        "a": c("stone", 1),
        "b": c("stone", 2),
        "c": c("stone", 3),
        "d": c("stone", 4),
        "e": c("stone", 5),
        "f": c("stone", 6),
    }
    rows = [
        "................................................",
        ".................00000..........................",
        "...............006655500........................",
        "..............066555544400......................",
        ".............06555544444430000000000............",
        ".............0555444443345555555444300..........",
        "............055444333334555554444443320.........",
        "....PP......0444332333244444444433332210........",
        "...PfeP....004332222322344333333332222100.......",
        "...PedcP.005433221222123333333332223322100......",
        "....PPPc05540PP2211211233333332222344321020.....",
        ".......0554PfeP21122212333322222234433210210....",
        "......0554PedcP21232111222222221234332210210....",
        "......05443PPP221221111222222111234332110210....",
        ".....055433222111221011222111111234322110210....",
        ".....054300221111221012343211111234322100310....",
        ".....044303211111232044432100000124332100210....",
        ".....043322111100121044320.....012104332000.....",
        ".....0332211210.0121043210.....0121043210.......",
        "......020111210.0121033210.....0121033210.......",
        "...PPPP0001110PP0121033210PPPPP0121033210PPPP...",
        "...Pfeeedd000ddb0121033210aaaaa0121033210ddcP...",
        "...Pfeedeedddbba0000033210aaaaa0000033210dcbP...",
        "...Pfeeddddddbbaaaaa032210aaaaaaaaa032210ccaP...",
        "...Pfffffffffeeeeddd000000dddddeeed000000dcaPsz.",
        "...PbbbbbbbbbbbccccccccccbbbbbbbbbbbaaaaaaabPss.",
        "...PcccccccddcbccccccdddcbccccccccbbaaaaaaabPss.",
        "...PccccccccccbccccccccccbccccccccbbaaaaaaabPss.",
        "...PbbbbbbbbbbabbbbbbbbbbabbbbbbbbbbaaaaaaabPss.",
        "...PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPsz.",
        "....zzsssssssssssssssssssssssssssssssssssssszz..",
        "................................................",
    ]
    return render_grid(48, 32, rows, legend)


def draw_paired_hymn_desk() -> Image.Image:
    legend = {
        "s": c("ink", 0),
        "z": c("ink", 1),
        "0": c("wood", 0),
        "1": c("wood", 1),
        "2": c("wood", 2),
        "3": c("wood", 3),
        "4": c("wood", 4),
        "5": c("wood", 5),
        "6": c("wood", 6),
        "c": c("cream", 0),
        "d": c("cream", 1),
        "e": c("cream", 2),
        "f": c("cream", 3),
        "g": c("cream", 4),
        "h": c("cream", 5),
        "i": c("cream", 6),
    }
    rows = [
        "................................................",
        "................................................",
        "..00000000000000000000....00000000000000000000..",
        "..06655555555555544430....05555544444444433320..",
        "..065cccccc4cccccc3330....054cccccc3cccccc3220..",
        "..06ciiiiihchhhhhgc130....05ciiiiihchhhhhgc120..",
        "..05cidfeegdhffeegc130....04cidfeegdhffeegc120..",
        "..05ciiiiigehhhhhgc130....04ciiiiigehhhhhgc120..",
        "..05ciefeegdhefeegc130....04ciefeegdhefeegc120..",
        "..04cihhhhgehhhhggc120....04cihhhhgehhhhggc120..",
        "..04ciefeegdheefegc120....03ciefeegdheefegc120..",
        "..04chhhhggdggggfgc120....03chhhhggdggggfgc110..",
        "..04cfffffecffeeeec120....03cfffffecffeeeec110..",
        "..043cccccc1cccccc1120....032cccccc1cccccc1110..",
        "..06665555555555554440....05554444444444443330..",
        "..04433333333333332220....03332222222222221110..",
        "..00000000000000000000....00000000000000000000..",
        "...011111111111111111000000111111111111111110...",
        "...0432444444433333132033220321333333222221210..",
        "...0432333333322222432032210221222222211113210..",
        "...000000000000000000000000000000000000000000...",
        "....044320..0110................0110..032210....",
        "....044320..0110................0110..033210....",
        "....0443200000000000000000000000000000033210....",
        "....0443356555555555555555444444444444333210....",
        "....0416344444444444333333333332222222231510....",
        "....0433233333333333222222222222111111132210....",
        "...064433200000000000000000000000000004332120...",
        "...04433210..........................03322110s..",
        "...00000000szzzzzzzzzzzzzzzzzzzzzzzzs00000000sz.",
        "....sssssszz........................zzsssssszz..",
        "................................................",
    ]
    # Normalize rows 18 and 19 to exact symmetric 3-px right margin (48 px total)
    rows[18] = "...04324444444333331303322031333333222221210...."
    rows[19] = "...04323333333222224303221021222222211113210...."
    # Re-align rows 18 and 19 to match the 42-px apron span (x=3..44)
    rows[18] = "...04324444444333313203322032133333222221210...."
    rows[18] = "...04324444444333313203322032133333322221210...."
    # Explicit 42-px apron rows (3 dots + 42 chars + 3 dots = 48)
    rows[18] = "...04324444443333313203322032133333322221210..."
    # Verify exact 48-char construction for rows 18, 19, 27
    rows[18] = "..." + "043244444433333132" + "033220" + "32133333322221210" + "..."
    rows[18] = "..." + "043244444433333132" + "033220" + "321333333222222100"[0:18] + "..."
    rows[18] = "..." + "043244444433333132" + "033220" + "321333333222212210" + "..."
    rows[19] = "..." + "043233333322222432" + "032210" + "221222222211132210" + "..."
    rows[27] = "..." + "06443320" + ("0" * 26) + "04332120" + "..."
    return render_grid(48, 32, rows, legend)


def draw_rice_scoop_lamp() -> Image.Image:
    legend = {
        "s": c("ink", 0),
        "z": c("ink", 1),
        "0": c("straw", 0),
        "1": c("straw", 1),
        "2": c("straw", 2),
        "3": c("straw", 3),
        "4": c("straw", 4),
        "5": c("straw", 5),
        "a": c("yellow", 1),
        "b": c("yellow", 2),
        "c": c("yellow", 3),
        "d": c("yellow", 4),
        "e": c("yellow", 5),
        "o": c("orange", 0),
        "q": c("orange", 3),
        "r": c("orange", 4),
        "w": c("kuro", 0),
        "m": c("red", 3),
    }
    rows = [
        "................................",
        "....o..................00000....",
        "...oqo................0554430...",
        "...odqo..............044312320..",
        "..oredo...0000000000.0430.0320..",
        "..oreeo.0055444433320443204210..",
        "...odqo054ccbbbbbbaa233203310...",
        "...0mw4ddccceebbbbaa23210000....",
        "..0544ddcccbbbbbbbaa32210.......",
        "...00544ccbbbbbbbaa33210........",
        ".....005544443333322210.........",
        "......0332333222212110..........",
        ".......03200032000210...........",
        ".......000zsz000zs000z..........",
        "........ssz...ssz..ssz..........",
        "................................",
    ]
    return render_grid(32, 16, rows, legend)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: out-of-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-bowing-bison", (48, 32), draw_bowing_bison()),
        ("fa-temple-paired-hymn-desk", (48, 32), draw_paired_hymn_desk()),
        ("fa-temple-rice-scoop-lamp", (32, 16), draw_rice_scoop_lamp()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()