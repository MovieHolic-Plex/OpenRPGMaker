import sys
import os
from PIL import Image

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

ALLOWED_RGB = {hex_to_rgba(c)[:3] for ramp in PALETTE.values() for c in ramp}

def make_grid_image(grid, legend):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        row = grid[y]
        if len(row) != w:
            raise ValueError(f"Row {y} width mismatch: {len(row)} != {w}")
        for x in range(w):
            ch = row[x]
            if ch != ".":
                px[x, y] = hex_to_rgba(legend[ch])
    return img

def validate_image(img):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")

def build_paper_offcuts():
    # 16x16 sprite: Cream paper crescents, one long curled strip in a loose heap,
    # and a vermilion cover-board offcut peeking out at the front.
    legend = {
        "s": PALETTE["pavement"][0],  # contact shadow
        "z": PALETTE["pavement"][1],  # softer shadow
        "0": PALETTE["cream"][0],     # paper outline
        "1": PALETTE["cream"][1],     # paper deep shadow / interior curl
        "2": PALETTE["cream"][2],     # paper mid shadow
        "3": PALETTE["cream"][3],     # paper midtone
        "4": PALETTE["cream"][4],     # paper lit face
        "5": PALETTE["cream"][5],     # paper bright highlight
        "6": PALETTE["cream"][6],     # paper specular crest
        "r": PALETTE["red"][0],       # vermilion outline
        "R": PALETTE["red"][1],       # vermilion dark front face
        "v": PALETTE["red"][2],       # vermilion shaded top
        "V": PALETTE["red"][3],       # vermilion mid top
        "w": PALETTE["red"][4],       # vermilion lit top
        "W": PALETTE["red"][5],       # vermilion highlight corner
    }
    grid = [
        "................",
        "......00000.....",
        "....005665400...",
        "...05643223450..",
        "..054200014530..",
        "..043045501320..",
        ".00320566500000.",
        ".054304543045540",
        "0565400320466540",
        "0454320003543210",
        "0233210r0430010s",
        ".00210rWr020130s",
        "..s00rWVvrr0320s",
        "...srWVvRRr010ss",
        "...srVvRRr000ss.",
        "....srrrrrssss..",
    ]
    return make_grid_image(grid, legend)

def build_map_roller():
    # 32x16 sprite: Two horizontal ebony rollers stretching a small parchment map
    # between them, with blue river bends on top and an ivory crank on the near roller.
    legend = {
        "s": PALETTE["pavement"][0],  # contact shadow
        "z": PALETTE["pavement"][1],  # outer contact shadow
        # Ebony rollers (kuro ramp)
        "k": PALETTE["kuro"][0],      # ebony outline
        "K": PALETTE["kuro"][1],      # ebony deep front/bottom shade
        "d": PALETTE["kuro"][2],      # ebony mid-dark
        "D": PALETTE["kuro"][3],      # ebony top plane base
        "e": PALETTE["kuro"][4],      # ebony top highlight
        "E": PALETTE["kuro"][5],      # ebony specular reflection
        # Brass end-caps / fittings (yellow ramp)
        "y": PALETTE["yellow"][0],    # brass outline
        "Y": PALETTE["yellow"][1],    # brass dark shadow
        "g": PALETTE["yellow"][2],    # brass mid
        "G": PALETTE["yellow"][3],    # brass lit
        "h": PALETTE["yellow"][4],    # brass specular
        # Parchment map (cream + straw + cha detail)
        "p": PALETTE["cream"][0],     # parchment outline
        "P": PALETTE["cream"][1],     # parchment crease shadow
        "c": PALETTE["cream"][2],     # parchment shaded edge
        "C": PALETTE["cream"][3],     # parchment midtone
        "m": PALETTE["cream"][4],     # parchment lit surface
        "M": PALETTE["cream"][5],     # parchment bright highlight
        "W": PALETTE["cream"][6],     # parchment brightest crest
        "t": PALETTE["straw"][2],     # terrain contour mark
        "T": PALETTE["straw"][3],     # terrain light mark
        # Blue river bends (blue ramp)
        "b": PALETTE["blue"][1],      # river deep edge
        "B": PALETTE["blue"][2],      # river main channel
        "u": PALETTE["blue"][3],      # river mid blue
        "U": PALETTE["blue"][4],      # river highlight
        "l": PALETTE["blue"][5],      # river glint
        # Ivory crank on near roller (kinari/white ramp)
        "i": PALETTE["kinari"][0],    # ivory outline
        "I": PALETTE["kinari"][1],    # ivory shadow
        "v": PALETTE["kinari"][2],    # ivory mid
        "V": PALETTE["kinari"][4],    # ivory lit
        "w": PALETTE["kinari"][5],    # ivory bright highlight
    }
    grid = [
        "................................",
        "...yykkkkkkkkkkkkkkkkkkkkkkyy...",
        "..yghkeeeeeeeeeeeeDDDDDDDDdkgy..",
        "..yGgkEDDDDDDDDDDDDDdddddddkYy..",
        "..yyykpppppppppppppppppppppkky..",
        "...spPMMMMMMMWMMMMMMCCCCCCCcps..",
        "...spMWMMbuUmmmmTmmmCbuBCCCcps..",
        "...spMMtBuluummTTmmCbuUbmCCcps..",
        "...spMmtBuBmmmmmubBBuUbmCCCcps..",
        "...spCmmtBbuuuuUluubmmCCCCCcps..",
        "..yyykpppppppppppppppppppppkky..",
        "..yghkEEEEEEEEeeeeDDDDDDDDdkgyi.",
        ".iyGgkEDDDDDDDDDDDdddddddddkYyi.",
        ".iyYYkddddKKKKKKKKKKKKKKKKKkYviw",
        "..syykkkkkkkkkkkkkkkkkkkkkkkyiiw",
        "...ssssssssssssssssssssssssss.ii",
    ]
    return make_grid_image(grid, legend)

def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-paper-offcuts": (build_paper_offcuts(), (16, 16)),
        "fa-map-roller": (build_map_roller(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id} size {img.size} != {expected_size}")
        validate_image(img)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")

if __name__ == "__main__":
    main()