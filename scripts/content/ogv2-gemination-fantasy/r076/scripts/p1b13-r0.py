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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def pal(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


VALID_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def render_grid(width, height, rows, cmap):
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"Row {y} has length {len(row)}, expected {width}")
        for x, ch in enumerate(row):
            if ch != ".":
                draw.point((x, y), fill=cmap[ch])
    return img


def build_bent_spruce_cone():
    cmap = {
        "o": pal("cha", 0),        # darkest cone scale outline (#24142a)
        "d": pal("floorwood", 0),  # deep mahogany scale crevice (#3c1e24)
        "r": pal("floorwood", 1),  # dark roasted copper underside (#5c3020)
        "c": pal("floorwood", 2),  # rich copper-brown mid-shadow (#804818)
        "C": pal("floorwood", 3),  # warm medium copper scale body (#a4662c)
        "L": pal("floorwood", 4),  # bright copper-tan top plane (#c48a48)
        "H": pal("floorwood", 5),  # golden-copper top-left edge (#dcb070)
        "P": pal("cha", 7),        # crisp top-left specular glint (#e8c890)
        "k": pal("wood", 0),       # dark woody base stem outline (#1e1420)
        "w": pal("wood", 2),       # woody stem underside (#4a2e2c)
        "W": pal("wood", 4),       # lit woody stem top (#7e5536)
        "s": pal("soil", 0),       # soft earth contact shadow (#2a1a24)
        "S": pal("ink", 0),        # deepest contact shadow (#1a1226)
    }
    rows = [
        "................................",
        ".........ooooooooo..............",
        ".....ooooLHHdoLHHdoooo..........",
        "...ooLHHdcLHPLHcLHHLHdoooo......",
        "..oLHHPLHddcCLLddcCLLdcCLHoo....",
        ".kWodCCLdcCLddcCLddcCLdcCLLHo...",
        "kWWdcCLHdcCLHdcCLHdcCLHdrCCLHo..",
        "kwodrcCddrcCddrcCddrcCLdrcCLCHo.",
        ".ooodddrcCddrcCddrcCdrcooodcCLo.",
        "...orcCLdrcCLdrcCLdroooSssodCLo.",
        "...odrccodrccodrcoooSsss..odCco.",
        "....ooooSooooSoooSsss...ooLCro..",
        "....SssssSssssSssss....oLHCro...",
        ".....sss..sss..........ooooo....",
        "........................Sssss...",
        "................................",
    ]
    return render_grid(32, 16, rows, cmap)


def build_wild_rhubarb_seedhead():
    cmap = {
        "r": pal("brick", 0),     # darkest rust-plum seedhead outline (#2e1830)
        "1": pal("brick", 1),     # deep seed whorl crevice (#4a2236)
        "2": pal("brick", 2),     # dark rusty-brown seed shadow (#6b2c2b)
        "3": pal("brick", 3),     # mid-dark rusty-red seed body (#893437)
        "4": pal("brick", 4),     # rich rusty-red seed cluster (#a8503e)
        "5": pal("brick", 5),     # lit warm terracotta-rust top-left (#c47452)
        "6": pal("brick", 6),     # bright seed cluster highlight (#dc9c74)
        "R": pal("rooftile", 4),  # warm amber-rust seed accent (#c67832)
        "o": pal("foliage", 0),   # darkest foliage outline (#0e2024)
        "d": pal("foliage", 1),   # deep green rosette throat shadow (#163428)
        "g": pal("foliage", 2),   # shaded leaf blade & vein trough (#204c2c)
        "m": pal("foliage", 3),   # mid green leaf blade & midrib (#2f6a36)
        "l": pal("foliage", 4),   # lit green leaf top plane (#4b8c3c)
        "L": pal("foliage", 5),   # bright green upper-left blade (#73b83e)
        "H": pal("foliage", 6),   # crisp lime crown highlight (#a4d468)
        "k": pal("yellow", 0),    # darkest ochre-brown margin outline (#4a3020)
        "c": pal("yellow", 1),    # shaded ochre curl underside (#7a5420)
        "C": pal("yellow", 2),    # mid warm ochre curled edge (#aa8024)
        "Y": pal("yellow", 3),    # bright golden-ochre curled rim (#d4ac38)
        "E": pal("yellow", 4),    # top-left highlight on ochre curl (#ecd060)
        "t": pal("straw", 1),     # olive-ochre central stalk base (#5f5230)
        "s": pal("soil", 0),      # soft earth contact shadow (#2a1a24)
        "S": pal("ink", 0),       # core contact shadow (#1a1226)
    }
    rows = [
        "................................",
        "...............rr...............",
        "..............r65r..............",
        "..............r54r..............",
        ".............r6542r.............",
        "......rr.....r5R31r.....rr......",
        ".....r64r...r654421r...r53r.....",
        ".....r653r..r543311r..r643r.....",
        "....r6542r..r65R432r..r5432r....",
        ".....r531r..r543211r..r4321r....",
        "....r65R42r.r654432r.r65431r....",
        ".....r5431r.r5R4321r.r54321r....",
        ".....r6542r.r654321r.r5R431r....",
        "......r5421r.r54311r.r4321r.....",
        "......r6432r.r64321r.r5431r.....",
        "...kkkr54321rr53211rr4321rkkk...",
        "..kEYCkr4321rr43211rr321rkYCCk..",
        "..kYLlmdr3211rr321rr211rdmlLCk..",
        "..kCmmlgdr211rrt21rr11rdglmmCk..",
        "..kkCYYCkooddrtt2ttrddookCYYkk..",
        ".kEYYLLLLlmgddgt2tgddgmllLLLYCk.",
        "kEYLLlmmmmlgddgdddgddglmmmmllLYk",
        "kYLmmggggllLmkEYYCkmLllggggmmLCk",
        ".kYCCkEYYLLlmkYLLCkmlLLLYCkCCck.",
        "..kkkkEYLLmmgkLHlCkgmmLLYCkkkk..",
        "..ssskEYLmgllkYmlCkllgmLYCksss..",
        "....kEYLmglLCkYmmCkCLlgmLYck....",
        "....kYCCYYCckkYCCckkcCYYCCck....",
        ".....kkkkkkkSSkkkkSSkkkkkkk.....",
        ".....SSssssssSSSSSSssssssSS.....",
        ".......ssssssssssssssssss.......",
        "................................",
    ]
    return render_grid(32, 32, rows, cmap)


def build_twin_acorn_oakling():
    cmap = {
        "o": pal("foliage", 0),   # darkest leaf outline (#0e2024)
        "d": pal("foliage", 1),   # deep front leaf lip shadow (#163428)
        "g": pal("foliage", 2),   # shaded green front thickness (#204c2c)
        "m": pal("foliage", 3),   # mid green oak leaf midrib (#2f6a36)
        "l": pal("foliage", 4),   # upper-mid green leaf body (#4b8c3c)
        "L": pal("foliage", 5),   # lime-green leaf top plane (#73b83e)
        "H": pal("foliage", 6),   # bright lime-green top-left lobe (#a4d468)
        "k": pal("darkwood", 0),  # darkest brown base/stem outline (#140c14)
        "b": pal("darkwood", 2),  # deep dark brown base front shadow (#331e22)
        "B": pal("darkwood", 3),  # dark brown base mid-dark (#462a28)
        "w": pal("darkwood", 4),  # dark brown upper plane (#5c3a30)
        "W": pal("darkwood", 5),  # warm brown top-left plane (#744e3c)
        "P": pal("wood", 5),      # crisp top-left brown highlight (#9b6f44)
        "s": pal("ink", 0),       # soft opaque contact shadow (#1a1226)
    }
    rows = [
        "................",
        "..ooo......ooo..",
        ".oHHLo....oHLLo.",
        "oHHHHLo..oHHLLLo",
        ".oLHHLLooLHHLLo.",
        "oHHmmLLooLLmmllo",
        "oHLlmgoPWogmllgo",
        ".odggmkPWkmggdo.",
        "..ooo.kWwk.ooo..",
        "...kkkwWbwkkk...",
        "..kPWwBkwPWwBk..",
        "..kwBBbkkwBBbk..",
        "...kbbbkkbbbk...",
        "..sskkkkkkkkss..",
        "...ssssssssss...",
        "................",
    ]
    return render_grid(16, 16, rows, cmap)


def verify_sprite(sprite_id, img, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bent-spruce-cone", (32, 16), build_bent_spruce_cone()),
        ("fa-wild-rhubarb-seedhead", (32, 32), build_wild_rhubarb_seedhead()),
        ("fa-twin-acorn-oakling", (16, 16), build_twin_acorn_oakling()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()