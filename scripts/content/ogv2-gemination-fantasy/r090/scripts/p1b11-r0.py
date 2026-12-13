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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str):
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def render_sprite(width, height, rows, legend):
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} expected width {width}, got {len(row)}")
        x = 0
        while x < width:
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            if ch not in legend:
                raise ValueError(f"Unknown legend symbol {ch!r} at ({x}, {y})")
            color = legend[ch]
            x_end = x
            while x_end + 1 < width and row[x_end + 1] == ch:
                x_end += 1
            if x_end == x:
                draw.point((x, y), fill=color)
            else:
                draw.rectangle([x, y, x_end, y], fill=color)
            x = x_end + 1
    return img


def draw_quill_feather_screen():
    legend = {
        "d": RAMP["asphalt"][0],
        "s": RAMP["pavement"][0],
        "k": RAMP["kuro"][0],
        "u": RAMP["kuro"][1],
        "v": RAMP["kuro"][2],
        "w": RAMP["kuro"][3],
        "x": RAMP["kuro"][4],
        "y": RAMP["kuro"][5],
        "z": RAMP["kuro"][6],
        "i": RAMP["ink"][0],
        "j": RAMP["ink"][1],
        "n": RAMP["ink"][2],
        "B": RAMP["blue"][0],
        "1": RAMP["blue"][1],
        "2": RAMP["blue"][2],
        "3": RAMP["blue"][3],
        "4": RAMP["blue"][4],
        "5": RAMP["blue"][5],
        "C": RAMP["cream"][0],
        "a": RAMP["cream"][1],
        "b": RAMP["cream"][2],
        "c": RAMP["cream"][3],
        "e": RAMP["cream"][4],
        "f": RAMP["cream"][5],
        "h": RAMP["cream"][6],
        "G": RAMP["yellow"][0],
        "6": RAMP["yellow"][1],
        "7": RAMP["yellow"][2],
        "8": RAMP["yellow"][3],
        "9": RAMP["yellow"][4],
        "0": RAMP["yellow"][5],
    }
    rows = [
        "........" + "........" + "........" + "........" + "........" + "........",
        "........" + "........" + "....CCCC" + "CCCC...." + "........" + "........",
        "....BBBB" + "B......." + "..CChhhh" + "fffeCC.." + ".......G" + "GGGG....",
        "..BB5554" + "44BB...." + ".Chhhhhf" + "ffffeeC." + "....GG99" + "9887GG..",
        ".B555544" + "4433BB.." + "Chhhhhff" + "fffeeecC" + "..GG0099" + "988877G.",
        ".B554h44" + "443332BC" + "hhhhffhf" + "ffeeeccC" + "G009988h" + "888776G.",
        ".B5443h4" + "4333221C" + "fhhffehf" + "feeeccbC" + "900988f8" + "887766G.",
        ".B44332h" + "43322212" + "CCffeehc" + "eeeccbbC" + "99888f77" + "87766GG.",
        "..BB3323" + "h332211C" + "fhffeehc" + "eeccbbbC" + "8998f778" + "776666G.",
        ".B444322" + "3f33221C" + "ffeecehc" + "eccbbaC9" + "898f7877" + "76666GG.",
        ".B433223" + "23f3211C" + "feeecehc" + "ccbbaaCC" + "88f78776" + "77666G..",
        "..B43322" + "223f221C" + "eecccehc" + "ccbbbaaC" + "88e77767" + "66666G..",
        "..B33222" + "122e2112" + "Ceeccchb" + "cbbbaaaC" + "8e778766" + "666GG...",
        "...B3322" + "1123e11C" + "eeccbchb" + "bbbaaaaC" + "7e777667" + "7666G...",
        "...BB322" + "1112e211" + "Ceccbchb" + "bbbaaaCC" + "77e76666" + "666GG...",
        "....BB22" + "11122e11" + "CCcbbchb" + "bbaaaCC8" + "77e66666" + "66GG....",
        ".....BB2" + "21112fe1" + "BCcbbchb" + "baaaCCG7" + "ec766666" + "6GG.....",
        "......BB" + "21111fe1" + "B.CCbbhb" + "baaCC.G7" + "ec666666" + "GG......",
        "........" + "BB11CfeC" + "...CCbhb" + "aaCC...C" + "ecC666GG" + "........",
        "........" + "...kkCfe" + "CkkkkCfh" + "bCkkkkCe" + "cCkkk..." + "........",
        "........" + ".kxyxCfe" + "CxwwxCfh" + "bCwwwvCe" + "cCvvuk.." + "........",
        "........" + "kyzxiCfe" + "CnjiiCfh" + "bCiijnCe" + "cCiiwvuk" + "........",
        "........" + "kyxwijfe" + "njiijCfh" + "bCjiinec" + "jiiivvuk" + "........",
        "........" + "kxxwwiii" + "iijjjnfe" + "njiijiii" + "iiiwvvuk" + "........",
        "........" + "kwxyyxxx" + "yyyyxxxx" + "xxxwwwwv" + "vvvvvuuk" + "........",
        "........" + ".kuvxywv" + "vvwwwwvv" + "vvvvuuuu" + "uuuuukk." + "........",
        "........" + "kvwyzzxw" + "xwwwwvvv" + "vvvvuuuu" + "uuuuuuuk" + "........",
        "........" + "kuwxyxxw" + "wwwwvvvv" + "vvvuuuuu" + "uuuuuuuk" + "........",
        ".......k" + "wxxyxxww" + "wwwvvvvv" + "vvuuuuuu" + "uuuuuuuu" + "k.......",
        "......ss" + "kkkkkuvw" + "wwvvvvvv" + "vvuuuuuu" + "uuukkkkk" + "ss......",
        "........" + "ssdddkkk" + "kkkkkkkk" + "kkkkkkkk" + "kkkdddss" + "........",
        "........" + "....ssdd" + "dddddddd" + "dddddddd" + "ddss...." + "........",
    ]
    return render_sprite(48, 32, rows, legend)


def draw_crescent_salt_cellar():
    legend = {
        "d": RAMP["asphalt"][0],
        "s": RAMP["pavement"][0],
        "0": RAMP["steel"][0],
        "1": RAMP["steel"][1],
        "2": RAMP["steel"][2],
        "3": RAMP["steel"][3],
        "4": RAMP["steel"][4],
        "5": RAMP["steel"][5],
        "6": RAMP["steel"][6],
        "g": RAMP["yellow"][0],
        "a": RAMP["yellow"][1],
        "b": RAMP["yellow"][2],
        "c": RAMP["yellow"][3],
        "e": RAMP["yellow"][4],
        "f": RAMP["yellow"][5],
    }
    rows = [
        "................................",
        "..00........................00..",
        ".0650......................0520.",
        ".0654000................0004320.",
        ".06545430000gg0ggg0g00002343210.",
        ".0654223bfefcfebcfefbcab4543210.",
        "..0652cfebacfeabfefcbecaba5310..",
        "...05665ebcfebacfebcfeba54420...",
        "....0554666acfebcabaa5543210....",
        ".....0455446666555544332210.....",
        "......03455544433332221110......",
        ".......023443332222111110.......",
        "......05543000000000043220......",
        "......043320sdddddds032110......",
        "......000000ssddddss000000s.....",
        ".......sddds........sddds.......",
    ]
    return render_sprite(32, 16, rows, legend)


def draw_wishing_coin_purse_seat():
    legend = {
        "d": RAMP["asphalt"][0],
        "s": RAMP["pavement"][0],
        "g": RAMP["yellow"][0],
        "1": RAMP["yellow"][1],
        "2": RAMP["yellow"][2],
        "3": RAMP["yellow"][3],
        "4": RAMP["yellow"][4],
        "5": RAMP["yellow"][5],
        "p": RAMP["pink"][0],
        "r": RAMP["rooftile"][1],
        "q": RAMP["pink"][1],
        "m": RAMP["pink"][2],
        "l": RAMP["pink"][3],
        "h": RAMP["pink"][4],
    }
    rows = [
        "........" + "........" + "........" + "........",
        "........" + "...ggg.." + "..ggg..." + "........",
        "........" + "..g543g." + ".g542g.." + "........",
        "........" + "..g432g." + ".g432g.." + "........",
        "........" + "..g321g." + ".g211g.." + "........",
        "........" + "...g32g." + ".g21g..." + "........",
        "........" + ".ggg4443" + "3322ggg." + "........",
        ".......g" + "g4554443" + "3332211g" + "g.......",
        ".....gg4" + "54ggpppp" + "ppppgg22" + "1gg.....",
        "....g45g" + "pmllmrqm" + "lmrqmmqp" + "g21g....",
        "...g54gp" + "mllmrqml" + "mmqrqmmr" + "pg31g...",
        "...g43gp" + "mlmmrqmm" + "mmqrqmqr" + "pg21g...",
        "...g43gp" + "qmmqrqqm" + "mqqrqqrr" + "pg21g...",
        "..g443gp" + "rrpppppp" + "pppppprr" + "pg211g..",
        "..g543gp" + "mllhhlll" + "lmmmmqqr" + "pg321g..",
        "..g43gpm" + "llhhhlll" + "lllmmmmq" + "rpg21g..",
        "..ggggpm" + "llhpplhh" + "llmppmmq" + "rpgggg..",
        "..pqmllh" + "llp42pmh" + "hmp31pll" + "mmqqrp..",
        "..pmllhh" + "lllrrllh" + "hllrrlll" + "mmqqrp..",
        "..pqmllh" + "hhhhllll" + "hhllllmm" + "mmqrrp..",
        "..prrqmm" + "llllllll" + "llllmmmm" + "qqrrrp..",
        "..pqpprr" + "rqqqmmmm" + "mmqqqrrr" + "pprrrp..",
        "..pmmlmr" + "rqmppppp" + "pppppqqr" + "qqqrrp..",
        "..pmllmr" + "mllmrqmm" + "mmqrqmmq" + "rqqrrp..",
        "..pmllmr" + "mlmmrqmm" + "mmqrqqmq" + "rqrrrp..",
        "..pqmmqr" + "qmmqrqqm" + "mqqrqqqq" + "rrrrrp..",
        "...pqmmq" + "rqmqrqqq" + "qqqrqqrr" + "rrrrp...",
        "....pqqq" + "rqqqrqqr" + "rrrrrrrr" + "rrrp....",
        "....sspp" + "prrrrrrr" + "rrrrrrrp" + "ppss....",
        ".....sdd" + "dppppppp" + "pppppppd" + "dds.....",
        ".......s" + "sddddddd" + "ddddddds" + "s.......",
        "........" + "........" + "........" + "........",
    ]
    return render_sprite(32, 32, rows, legend)


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    _ = math.pi
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-quill-feather-screen", (48, 32), draw_quill_feather_screen()),
        ("fa-crescent-salt-cellar", (32, 16), draw_crescent_salt_cellar()),
        ("fa-wishing-coin-purse-seat", (32, 32), draw_wishing_coin_purse_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()