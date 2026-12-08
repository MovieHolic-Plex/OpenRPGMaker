import os
import sys
from pathlib import Path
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

def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def apply_grid(img, rows, cmap):
    w, h = img.size
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    px = img.load()
    for y, row in enumerate(rows):
        assert len(row) == w, f"Row {y} expected width {w}, got {len(row)}"
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = cmap[ch]

def validate_sprite(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r,g,b)} at ({x},{y})")

def draw_acorn_cradle():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cmap = {
        "S": PAL["ink"][0],
        # Knobbly cap (darkwood)
        "D": PAL["darkwood"][0],
        "d": PAL["darkwood"][1],
        "m": PAL["darkwood"][2],
        "k": PAL["darkwood"][3],
        "l": PAL["darkwood"][4],
        "h": PAL["darkwood"][5],
        # Acorn body exterior (cedar)
        "C": PAL["cedar"][0],
        "c": PAL["cedar"][1],
        "n": PAL["cedar"][2],
        "o": PAL["cedar"][3],
        "p": PAL["cedar"][4],
        "q": PAL["cedar"][5],
        # Hollow interior / mattress (cream)
        "I": PAL["cream"][1],
        "i": PAL["cream"][3],
        "j": PAL["cream"][5],
        "w": PAL["cream"][6],
        # Folded pink petal blanket
        "P": PAL["pink"][0],
        "r": PAL["pink"][1],
        "s": PAL["pink"][2],
        "t": PAL["pink"][3],
        "u": PAL["pink"][4],
        "v": PAL["pink"][5],
        # Curved twig rockers (wood)
        "W": PAL["wood"][0],
        "x": PAL["wood"][2],
        "y": PAL["wood"][4],
        "z": PAL["wood"][6],
    }
    rows = [
        "................",
        "....DD.DD.......",
        "..DDlhklmD......",
        ".DdlhklkdCCCCCC.",
        "DDmlkmdDCqqppooC",
        "DdlhmdDCpIIijjwo",
        ".DmkdDCqIijPttuo",
        ".DmdmDCqiwPtuvsC",
        "..DDdDCpPtuuvsPC",
        "...DDdCCPtuvsrPn",
        "....DDCCPrssrPnc",
        "...WzyCxCPrPPnCC",
        "..WzyxWCCCcccCW.",
        "...WWWWWSSSSWWWW",
        "....SSSSSSSSSS..",
        "................",
    ]
    apply_grid(img, rows, cmap)
    return img

def draw_snail_shell_horn():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cmap = {
        "S": PAL["ink"][0],
        "s": PAL["ink"][1],
        # Rose snail shell horn (pink)
        "P": PAL["pink"][0],
        "p": PAL["pink"][1],
        "q": PAL["pink"][2],
        "r": PAL["pink"][3],
        "t": PAL["pink"][4],
        "u": PAL["pink"][5],
        # Inner horn throat depths (maple)
        "M": PAL["maple"][0],
        "m": PAL["maple"][1],
        "n": PAL["maple"][2],
        "o": PAL["maple"][4],
        # Brass neck, tonearm & chunky crank (yellow)
        "Y": PAL["yellow"][0],
        "y": PAL["yellow"][1],
        "a": PAL["yellow"][2],
        "b": PAL["yellow"][3],
        "c": PAL["yellow"][4],
        "d": PAL["yellow"][5],
        # Square walnut base (wood)
        "W": PAL["wood"][0],
        "w": PAL["wood"][1],
        "e": PAL["wood"][2],
        "f": PAL["wood"][3],
        "g": PAL["wood"][4],
        "h": PAL["wood"][5],
        "i": PAL["wood"][6],
        # Dark record on top (kuro) + red center label
        "K": PAL["kuro"][0],
        "k": PAL["kuro"][1],
        "l": PAL["kuro"][2],
        "v": PAL["kuro"][4],
        "R": PAL["red"][3],
    }
    rows = [
        "...........PPPPPPPP.............",
        ".........PPuttrrrrqpPP..........",
        "........PutrqqppMMppqrPP........",
        ".......PurqppP..PmmnnopP........",
        "......PurqpPtuP.PmmnnorqP.......",
        ".....PurqpPtutqPmmnnoorrqP......",
        "....PPtqpPturtqPmnooorrtuqP.....",
        "...PtuupPturPrpPmnoortuuutP.....",
        "..PtuutpPurPqppPmnoortuuttP.....",
        "..PtuttpPrqPqpPPmnoortuutqP.....",
        "..PtrrtpPqqpqpP.PmnoorttqpP.....",
        "..PrrqqpPppqqP...PPpqrrqpP......",
        "...PqqppPPppP......PPPPPP.......",
        "....PppppPPP.....YYdcY..........",
        ".....PPPPP......YdcbaY..........",
        "........YYbaY..YcbayY...........",
        ".....WWWWWWbaYYbayYWWWWWWW......",
        "....WhiiiihKlvklkKgggggggfW.....",
        "...WhiihhhKlvklklkKggggggffW....",
        "..WhihhhhKlvklRRklkKbcbaYfffW...",
        ".WhihhhhhKlkllRRllkKYybaYffffW..",
        ".WiiiiiiihKllkllklKggYbaYggggW..",
        ".WghhhhhhhfKKKKKKKKggYbaYffffW..",
        ".WggggggggffffffffffeeYYSeeeeW..",
        ".WgfggggggffffffffffffeeeeeeeW..",
        ".WgeffffffffeeYYbaYeeeeeeeeewW..",
        ".WgeffffffffeeYdcbaYeeeeeeeewW..",
        ".WgeeeeeeeeeeeYYbaYYSwwwwwwwwW..",
        ".WgeeeeeeeeeeeeYSbaYwwwwwwwwwW..",
        ".WwweeeeeeeeeeewwwYdcbaYwwwwwW..",
        "..SWWWWWWWWWWWWWWWWYYYYYWWWWWS..",
        "...SSSSSSSSSSSSSSSSSSSSSSSSSS...",
    ]
    apply_grid(img, rows, cmap)
    return img

def draw_petal_slipper_bath():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cmap = {
        "S": PAL["ink"][0],
        # Giant emerald slipper (green)
        "G": PAL["green"][0],
        "g": PAL["green"][1],
        "h": PAL["green"][2],
        "i": PAL["green"][3],
        "j": PAL["green"][4],
        "k": PAL["green"][5],
        # Gold trim & heel detail (yellow)
        "Y": PAL["yellow"][0],
        "y": PAL["yellow"][2],
        "z": PAL["yellow"][4],
        # Blue bathwater (blue + glass foam highlight)
        "B": PAL["blue"][0],
        "b": PAL["blue"][2],
        "c": PAL["blue"][3],
        "d": PAL["blue"][4],
        "e": PAL["blue"][5],
        "w": PAL["glass"][6],
        # Broad pink petal folded over near lip (pink)
        "P": PAL["pink"][0],
        "p": PAL["pink"][1],
        "q": PAL["pink"][2],
        "r": PAL["pink"][3],
        "t": PAL["pink"][4],
        "u": PAL["pink"][5],
    }
    rows = [
        "..GGGG..........................",
        ".GkjjiG.........................",
        "GkjjihG...GGGGGGGGGGGGGGGGGG....",
        "GkjGGhG..GkkjjjjjjjjjjjjjjiiGG..",
        "GkjG.GG.GkjiBBBBBBBBBBBBBBiiigG.",
        "GkjiG..GkjiBdddeewweedddccBiiigG",
        "GkjjiGGGkjiBdewwddccdddewcBiiigG",
        ".GkjjjjjkjiBddccPPPPPPddcbBiiigG",
        ".GijjjjjjjiiBBBBPtuuutPBBBiiiigG",
        "..GijjjjjiiiijjkPtuuurPjjiiiigG.",
        "..GhiiiiiiiiiiPPtuuurrPiiihhhgG.",
        "...GhiiiiiiiihPtuurrqqPihhhhgG..",
        "....GhhhhhhhggPuurrqqpPhhhgggG..",
        ".....GGgggggggPrrqqppPGgYzyYG...",
        ".....SSSSSSSSSSPPPPPPPSSYYYYSS..",
        ".......SSSSSSSSSSSSSSSSSSSSS....",
    ]
    apply_grid(img, rows, cmap)
    return img

def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-acorn-cradle": (draw_acorn_cradle(), (16, 16)),
        "fa-snail-shell-horn": (draw_snail_shell_horn(), (32, 32)),
        "fa-petal-slipper-bath": (draw_petal_slipper_bath(), (32, 16)),
    }

    for name, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{name}: Expected size {expected_size}, got {img.size}")
        validate_sprite(img, name)
        img.save(out_dir / f"{name}.png", format="PNG")

if __name__ == "__main__":
    main()