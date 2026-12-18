import os
import sys
from PIL import Image

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
RAMP = {}
for ramp_name, shades in PALETTE.items():
    RAMP[ramp_name] = [hex_to_rgba(s) for s in shades]
    for s in shades:
        rgba = hex_to_rgba(s)
        ALLOWED_RGB.add(rgba[:3])


def validate_image(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"Sprite {name} has non-binary alpha {a} at ({x},{y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Sprite {name} has disallowed RGB {(r,g,b)} at ({x},{y})"
                )


def draw_from_grid(grid, cmap):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}")
        for x, ch in enumerate(row):
            if ch == ".":
                px[x, y] = (0, 0, 0, 0)
            else:
                px[x, y] = cmap[ch]
    return img


def make_cooling_jar():
    cmap = {
        # Pale clay inner jar (cream ramp)
        "c": RAMP["cream"][0],
        "C": RAMP["cream"][1],
        "d": RAMP["cream"][2],
        "D": RAMP["cream"][3],
        "e": RAMP["cream"][4],
        "E": RAMP["cream"][5],
        "F": RAMP["cream"][6],
        # Terracotta outer pot (brick ramp)
        "k": RAMP["brick"][0],
        "K": RAMP["brick"][1],
        "m": RAMP["brick"][2],
        "M": RAMP["brick"][3],
        "n": RAMP["brick"][4],
        "N": RAMP["brick"][5],
        "P": RAMP["brick"][6],
        # Wet sand between rims (straw ramp)
        "s": RAMP["straw"][0],
        "S": RAMP["straw"][1],
        "t": RAMP["straw"][2],
        "T": RAMP["straw"][3],
        "w": RAMP["straw"][4],
        # Trailing blue cooling cloth (blue ramp)
        "b": RAMP["blue"][0],
        "B": RAMP["blue"][1],
        "u": RAMP["blue"][2],
        "U": RAMP["blue"][3],
        "v": RAMP["blue"][4],
        "V": RAMP["blue"][5],
        # Opaque contact shadow (ink/pavement darks)
        "x": RAMP["ink"][0],
        "X": RAMP["pavement"][0],
    }

    # 16x32 strict 3/4 top-down pixel grid:
    # - Rows 1..8: Inner pale clay jar mouth (3/4 ellipse opening) & visible shoulder
    # - Rows 6..14: Outer terracotta pot wide rim enclosing wet sand ring around inner jar
    # - Rows 8..22: Blue wet cloth draped over the front-right rim & trailing down porous belly
    # - Rows 14..28: Porous terracotta pot body with top-left light, damp dark patches, and rim collar
    # - Rows 29..30: Soft contact shadow on ground
    grid = [
        "................",  # 0
        ".....cccccc.....",  # 1  Inner jar back lip outline
        "...ccFFEEddcc...",  # 2  Inner jar top rim highlight (top-left lit)
        "...cEccdDddcDc..",  # 3  Inner jar dark hollow mouth interior
        "...cEddCCCddDc..",  # 4  Inner jar mouth depth
        "...ccFEEEEEecc..",  # 5  Inner jar front lip
        "..kkcFEeeedDckk.",  # 6  Outer pot back rim appears behind inner jar neck
        ".kNnkFEEEEedcnKk",  # 7  Outer rim left highlight + inner jar neck
        "kPnsTccccccbBVbk",  # 8  Wet sand ring (s,T) + blue cloth draped over rim
        "kNstTTwTTtSbVvBk",  # 9  Wet sand filling gap between rims + cloth fold
        "kNnsTTTTtSsbVuBk",  # 10 Wet sand bed + blue cloth crossing outer rim
        ".kPPnnnnnbBbUuBk",  # 11 Outer pot front thickness & lip highlight
        ".kkNNNNnnbVvUuBk",  # 12 Outer pot upper collar + trailing blue cloth
        "..kkkkkkkkUuUBk.",  # 13 Collar undercut shadow + cloth
        ".kNnPPPnnBUuubk.",  # 14 Swelling terracotta belly + cloth highlight
        "kNPnNMMnbVvUubMk",  # 15 Porous belly + cloth shifting left-center
        "kNnNNnNnbVuUubMk",  # 16 Belly + porous speckle (M)
        "kNPnNMNnbUuBubKk",  # 17 Belly + damp shade along cloth edge
        "kNnNNnNnbvUubMKk",  # 18 Cloth narrowing as it hangs down
        "kNPnNnNnbUubmMKk",  # 19 Porous terracotta texture + damp halo (m)
        "kNnNMNNnbuBbmMKk",  # 20 Lower belly + cloth fold
        "kNnnNnNnbuBbmMKk",  # 21 Lower belly + cloth tip
        "kNnnNMNnbbBmmMKk",  # 22 Cloth tapered dark wet tip (bB)
        "kNnnNnNMmmmMmMKk",  # 23 Moisture-darkened porous clay below cloth
        ".kNnnNnmMmmMmKk.",  # 24 Tapering lower pot body
        ".kNnnnNmmMmMmKk.",  # 25 Tapering lower pot body
        "..kNnnNmmmmMKk..",  # 26 Pot base curve
        "..kkNnnmmmMKkk..",  # 27 Pot base foot
        "...kkNNmmMMkk...",  # 28 Pot base bottom rim
        "..XxxkkkkkkxxX..",  # 29 Opaque contact shadow + base edge
        "...XXxxxxxxxX...",  # 30 Contact shadow under base
        "................",  # 31
    ]
    return draw_from_grid(grid, cmap)


def make_date_mold():
    cmap = {
        # Shallow palmwood mold (cedar ramp: warm fibrous palm wood)
        "w": RAMP["cedar"][0],
        "W": RAMP["cedar"][1],
        "p": RAMP["cedar"][2],
        "P": RAMP["cedar"][3],
        "q": RAMP["cedar"][4],
        "Q": RAMP["cedar"][5],
        "R": RAMP["cedar"][6],
        # Glossy pressed date brick (cha & aka ramps for rich dark date paste + specular gloss)
        "d": RAMP["cha"][0],
        "D": RAMP["cha"][1],
        "m": RAMP["cha"][2],
        "M": RAMP["cha"][3],
        "n": RAMP["cha"][4],
        "N": RAMP["cha"][5],
        "g": RAMP["aka"][6],
        "G": RAMP["aka"][7],
        # Opaque contact shadow
        "x": RAMP["ink"][0],
        "X": RAMP["pavement"][0],
    }

    # 16x16 strict 3/4 top-down pixel grid:
    # - Palmwood shallow frame (top rim visible around date block, thicker front wall)
    # - Glossy brick of pressed dates inside, with front-left corner lifted up by 1-2px
    # - Lifted corner exposes dark hollow gap & parallel grooves inside the near mold edge
    grid = [
        "................",  # 0
        "..wwwwwwwwwwww..",  # 1  Back outer edge of palmwood mold
        ".wRRRRQQQQQQQpw.",  # 2  Top-lit back wooden rim of mold
        ".wRddddddddddqw.",  # 3  Inner crease behind date brick
        ".wQdGgNnnnnMdpw.",  # 4  Glossy top of pressed date brick (Gg specular highlight)
        ".wQdgnNMMnMMdpw.",  # 5  Date brick top plane texture
        ".wQdNnnnnMMMdpw.",  # 6  Date brick top plane
        ".wQdGGGnnnnMdpw.",  # 7  Lifted front-left corner ridge highlight (GGG)
        ".wQdNMMddddmdpw.",  # 8  Left corner lifted early; right side continues down
        ".wQddddWpWpddddw",  # 9  Exposed parallel grooves (W,p alternating) in cavity under lifted corner
        ".wQRQQpWpWpQQpWw",  # 10 Near inner edge with parallel ribbed grooves along the lip
        ".wwRqpQpQpQpqpWw",  # 11 Near palmwood rim top face showing carved groove notches
        ".wQqPqpQpQpPppWw",  # 12 Palmwood mold front face with vertical flute/groove shading
        ".wWpPpppppppWWw.",  # 13 Lower palmwood front wall shaded toward bottom-right
        "..xwwwwwwwwwwxX.",  # 14 Mold bottom outline + contact shadow
        "...XXxxxxxxxxX..",  # 15 Soft opaque contact shadow
    ]
    return draw_from_grid(grid, cmap)


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-cooling-jar": (make_cooling_jar(), (16, 32)),
        "fa-desert-date-mold": (make_date_mold(), (16, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(
                f"Sprite {sprite_id} size {img.size} != {expected_size}"
            )
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()