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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def build_valid_rgb_set():
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            valid.add((rgba[0], rgba[1], rgba[2]))
    return valid


VALID_RGB = build_valid_rgb_set()


def render_grid(width, height, rows, legend):
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} length {len(row)} != expected width {width}")
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch not in legend:
                raise KeyError(f"Unknown symbol '{ch}' at ({x}, {y})")
            draw.point((x, y), fill=legend[ch])
    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size {img.size} != ({expected_w}, {expected_h})")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def draw_rock_cradled_pineapple():
    legend = {
        "s": hex_to_rgba(PALETTE["ink"][0]),
        # Pale stones
        "r": hex_to_rgba(PALETTE["stone"][0]),
        "A": hex_to_rgba(PALETTE["stone"][1]),
        "B": hex_to_rgba(PALETTE["stone"][2]),
        "C": hex_to_rgba(PALETTE["stone"][3]),
        "D": hex_to_rgba(PALETTE["stone"][4]),
        "E": hex_to_rgba(PALETTE["stone"][5]),
        "F": hex_to_rgba(PALETTE["stone"][6]),
        # Sword-shaped wild pineapple leaves
        "g": hex_to_rgba(PALETTE["foliage"][0]),
        "1": hex_to_rgba(PALETTE["foliage"][1]),
        "2": hex_to_rgba(PALETTE["foliage"][2]),
        "3": hex_to_rgba(PALETTE["foliage"][3]),
        "4": hex_to_rgba(PALETTE["foliage"][4]),
        "5": hex_to_rgba(PALETTE["foliage"][5]),
        "6": hex_to_rgba(PALETTE["foliage"][6]),
        # Spiky crown
        "c": hex_to_rgba(PALETTE["green"][0]),
        "k": hex_to_rgba(PALETTE["green"][1]),
        "m": hex_to_rgba(PALETTE["green"][2]),
        "n": hex_to_rgba(PALETTE["green"][3]),
        "q": hex_to_rgba(PALETTE["green"][4]),
        "t": hex_to_rgba(PALETTE["green"][5]),
        # Gold pineapple fruit
        "y": hex_to_rgba(PALETTE["yellow"][0]),
        "x": hex_to_rgba(PALETTE["yellow"][3]),
        "Y": hex_to_rgba(PALETTE["yellow"][4]),
        "Z": hex_to_rgba(PALETTE["yellow"][5]),
        "u": hex_to_rgba(PALETTE["orange"][1]),
        "v": hex_to_rgba(PALETTE["orange"][2]),
        "w": hex_to_rgba(PALETTE["orange"][3]),
    }
    rows = [
        "...............cc...............",
        "..........cc..ctqc..cc..........",
        ".........ctqc.ctnqccqnc.........",
        "........ccqqnccqnmkqnmcc........",
        "....gg...ctqqnkktqmkqnnc...gg...",
        "...g65ggcctqnkmtqqnmkqnmccgg4g..",
        "....g654gctqnkqnmkknmmnncc43g...",
        ".....g543gcqqnmmcqnmkmncg432g...",
        ".ggg..g432ccqnmcycqnmcmc32g.ggg.",
        "g654ggg321ycqcyZYccqmy1232gg543g",
        ".gg654321gyZZYcwZYxwcyg1223443g.",
        "..rrrrrg1gyZYYwZZYwxvyg122gggg..",
        ".rFFFEErrgyZZYwYZYwxvyg1grrrrrr.",
        "rFFEEEDDDrywZwYYwYYwvyg1rFFEEDDr",
        "rFEEDDDDCryYYwZZYwYxvygrFFEEEDDr",
        "rEEDDg654gyYwYZYwYxvuyg54grFEDDr",
        "rDDCg65432ywYZZYwYxvuy345grEDDCr",
        "rCCBBgggg1yYYwYwYYwvuygggrDDCCBr",
        "rCBBAACgggyYwxYYwxwvuygggrCCBBAr",
        "rBBAABg654ywxwxwxwvuuy453grCBBAr",
        ".rBAAg6543gywwxwwvuuyg3454grBBAr",
        ".rAAg654321gyyvvvvyyg123453grBAr",
        ".srrg65421g543g654g432123453grAr",
        ".ssg6542gg653gg654gg542gg3453grr",
        "..g653ggg653gsg653gsg542ggg452gs",
        ".g64ggssg64gssg653gssg53gssgg43g",
        "g5ggss.g63gs..g64gs...g42g...ggg",
        "ggs....g5gs...g63gs....g3g...ss.",
        ".s.....ggs....g5gs......ggs.....",
        ".......ss......gs.......ss......",
        "...............ss...............",
        "................................",
    ]
    return render_grid(32, 32, rows, legend)


def draw_grounded_wisteria_spray():
    legend = {
        "s": hex_to_rgba(PALETTE["ink"][0]),
        # Fallen brown wisteria wood fork
        "w": hex_to_rgba(PALETTE["wood"][0]),
        "1": hex_to_rgba(PALETTE["wood"][1]),
        "2": hex_to_rgba(PALETTE["wood"][2]),
        "3": hex_to_rgba(PALETTE["wood"][3]),
        "4": hex_to_rgba(PALETTE["wood"][4]),
        "5": hex_to_rgba(PALETTE["wood"][5]),
        # Broad green leaf
        "g": hex_to_rgba(PALETTE["foliage"][0]),
        "E": hex_to_rgba(PALETTE["foliage"][1]),
        "F": hex_to_rgba(PALETTE["foliage"][2]),
        "G": hex_to_rgba(PALETTE["foliage"][3]),
        "H": hex_to_rgba(PALETTE["foliage"][4]),
        "J": hex_to_rgba(PALETTE["foliage"][5]),
        "K": hex_to_rgba(PALETTE["foliage"][6]),
        # Tapering lavender flower clusters
        "p": hex_to_rgba(PALETTE["ink"][1]),
        "u": hex_to_rgba(PALETTE["concrete"][1]),
        "v": hex_to_rgba(PALETTE["navy"][4]),
        "L": hex_to_rgba(PALETTE["navy"][5]),
        "M": hex_to_rgba(PALETTE["white"][2]),
        "N": hex_to_rgba(PALETTE["white"][3]),
        "W": hex_to_rgba(PALETTE["white"][5]),
    }
    rows = [
        "..................wwwwwwww......",
        "...wwwwww.......ww55444432ww....",
        ".ww554443wwwwwww445433221112w...",
        "w554433345544433332211wwwwwww...",
        "w4322112344332234432ww....sss...",
        ".wwwwsswpppppww2344332wwww......",
        "...ggggpWNMLvppw1233443321w.....",
        "..gKJJHpNMLvupggpppw1223321w....",
        ".gKJJGHpMLvNMupGgppWNMLppwwws...",
        ".gJJKKHpLvNMLvpEGgpWNMLvNMpp....",
        ".gJGHGFppMLvLvpEFGgpNMLvNMLvpp..",
        "..gHGFEEpNLvupEEFGgppLvMLvLMvpp.",
        "...gGFFFEpLvupFFGgsppvLvLMvLMvpp",
        "....gggggpLupggggs...ppppvLvLupp",
        ".....sssssppsssss........pppppps",
        "..........ss...............ssss.",
    ]
    return render_grid(32, 16, rows, legend)


def draw_giant_split_peach():
    legend = {
        "s": hex_to_rgba(PALETTE["ink"][0]),
        # Orange peach skin & cut flesh
        "o": hex_to_rgba(PALETTE["orange"][0]),
        "1": hex_to_rgba(PALETTE["orange"][1]),
        "2": hex_to_rgba(PALETTE["orange"][2]),
        "3": hex_to_rgba(PALETTE["orange"][3]),
        "4": hex_to_rgba(PALETTE["orange"][4]),
        "5": hex_to_rgba(PALETTE["orange"][5]),
        "Y": hex_to_rgba(PALETTE["yellow"][5]),
        # Blush & flat bruised base
        "r": hex_to_rgba(PALETTE["red"][0]),
        "b": hex_to_rgba(PALETTE["red"][1]),
        "B": hex_to_rgba(PALETTE["red"][2]),
        "R": hex_to_rgba(PALETTE["red"][3]),
        "P": hex_to_rgba(PALETTE["red"][4]),
        # Ridged brown peach stone
        "w": hex_to_rgba(PALETTE["wood"][0]),
        "d": hex_to_rgba(PALETTE["wood"][2]),
        "m": hex_to_rgba(PALETTE["wood"][4]),
        "l": hex_to_rgba(PALETTE["wood"][5]),
        # Stem leaf accent
        "g": hex_to_rgba(PALETTE["foliage"][0]),
        "G": hex_to_rgba(PALETTE["foliage"][3]),
        "L": hex_to_rgba(PALETTE["foliage"][5]),
    }
    rows = [
        "....gg..........",
        "...gLGgoooo.....",
        "..oo5544433oo...",
        ".o55554434432o..",
        ".o55443Y5w3432o.",
        "o54443Y5wlm5331o",
        "o4433Y5lwmld5P2o",
        "o433PY5wmlwd3P1o",
        "o33PRYbwmwd2RP1o",
        "o3PRR2bwmdbbRB1o",
        "o2PRBB2bwbBBRB1r",
        ".r2RBBBBbBBB11r.",
        ".rbBBBBbbbbbb1r.",
        "..rrrrrrrrrrrrs.",
        "...sssssssssss..",
        "................",
    ]
    return render_grid(16, 16, rows, legend)


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rock-cradled-pineapple", 32, 32, draw_rock_cradled_pineapple()),
        ("fa-grounded-wisteria-spray", 32, 16, draw_grounded_wisteria_spray()),
        ("fa-giant-split-peach", 16, 16, draw_giant_split_peach()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()