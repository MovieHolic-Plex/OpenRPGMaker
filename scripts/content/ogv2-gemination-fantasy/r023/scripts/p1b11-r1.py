import math
import os
import pathlib
import random
import sys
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def stamp_rows(draw, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                draw.point((x0 + dx, y0 + dy), fill=cmap[ch])


def paint_lantern_husk(draw, xc, y_top):
    o = PAL["orange"]
    f = PAL["foliage"]
    cmap = {
        "0": o[0],
        "1": o[1],
        "2": o[2],
        "3": o[3],
        "4": o[4],
        "5": o[5],
        "a": f[0],
        "b": f[2],
        "c": f[3],
        "d": f[4],
        "e": f[5],
    }
    # 9x12 inflated husk: top 4 rows show 3/4 broad shoulder top plane + sunken calyx star;
    # lower 8 rows show ribbed papery facets tapering smoothly to a 1px point.
    husk_rows = [
        "..0ada0..",
        ".05ecb30.",
        "0554b4320",
        "054534310",
        "044534210",
        ".0443310.",
        ".0432310.",
        "..04310..",
        "..03210..",
        "...030...",
        "...020...",
        "....0....",
    ]
    stamp_rows(draw, xc - 4, y_top, husk_rows, cmap)


def make_lantern_plant():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f = PAL["foliage"]
    s = PAL["soil"]

    # 1. Soft opaque contact shadow & rooted soil mound on 3/4 ground plane
    draw.rectangle([6, 28, 25, 29], fill=s[1])
    draw.rectangle([5, 29, 26, 29], fill=s[1])
    draw.rectangle([8, 30, 23, 30], fill=s[1])
    draw.rectangle([8, 28, 23, 29], fill=s[0])
    draw.rectangle([10, 30, 19, 30], fill=s[0])

    # Small soil mound around base of forked stem
    soil_cmap = {"0": s[0], "1": s[1], "2": s[2], "3": s[3]}
    soil_rows = [
        ".13321.",
        "0232210",
        ".01110.",
    ]
    stamp_rows(draw, 9, 27, soil_rows, soil_cmap)

    # 2. Back leaves showing broad 3/4 top planes
    leaf_cmap = {
        "F": f[0],
        "1": f[1],
        "2": f[2],
        "3": f[3],
        "4": f[4],
        "5": f[5],
        "6": f[6],
    }

    # Upper-left 3/4 leaf
    leaf_ul = [
        "..FFFF...",
        ".F6655F..",
        "F653344F.",
        ".F443234F",
        "..FF422F.",
        "....FFF..",
    ]
    stamp_rows(draw, 1, 3, leaf_ul, leaf_cmap)

    # Top-center crown 3/4 leaf
    leaf_tc = [
        "..FFFF..",
        ".F6654F.",
        "F653442F",
        "F544332F",
        ".FF332F.",
        "...FFF..",
    ]
    stamp_rows(draw, 10, 1, leaf_tc, leaf_cmap)

    # Upper-right arching 3/4 leaf
    leaf_ur = [
        "..FFFF...",
        ".F5544FF.",
        "F5433432F",
        ".F332221F",
        "..FF221F.",
        "....FFF..",
    ]
    stamp_rows(draw, 22, 3, leaf_ur, leaf_cmap)

    # Small basal left leaf (clear of left husk tip at (5, 25))
    leaf_bl = [
        ".FF..",
        "F543F",
        "F421F",
        ".FFF.",
    ]
    stamp_rows(draw, 7, 25, leaf_bl, leaf_cmap)

    # 3. Forked green stem bending under the three husks (two-pass 4-connected outline + shaded core)
    stem_core = []

    # Main lower trunk rising from root (11..12, 28) to fork at (11, 11)
    stem_core.extend([(11, 28, f[3]), (12, 28, f[1])])
    for y in range(15, 28):
        stem_core.append((11, y, f[4]))
        stem_core.append((12, y, f[2]))
    for y in range(11, 15):
        stem_core.append((11, y, f[4]))

    # Left fork branch arching up-left and bending down into Left Husk (xc=5, y_top=14)
    left_branch = [
        (11, 11, f[5]),
        (10, 11, f[4]),
        (10, 10, f[5]),
        (9, 10, f[4]),
        (9, 9, f[5]),
        (8, 9, f[5]),
        (7, 9, f[5]),
        (6, 9, f[5]),
        (6, 10, f[4]),
        (5, 10, f[5]),
        (5, 11, f[4]),
        (5, 12, f[4]),
        (5, 13, f[4]),
        (5, 14, f[4]),
    ]
    stem_core.extend(left_branch)

    # Right fork branch arching up-right, dropping pedicel to Middle Husk (xc=17, y_top=9)
    # and bending over into Right Husk (xc=26, y_top=13)
    right_branch = [
        (11, 10, f[5]),
        (12, 10, f[4]),
        (12, 9, f[5]),
        (13, 9, f[4]),
        (13, 8, f[5]),
        (14, 8, f[4]),
        (14, 7, f[5]),
        (15, 7, f[4]),
        (15, 6, f[5]),
        (16, 6, f[4]),
        (17, 6, f[4]),
        # Pedicel dropping to Middle Husk
        (17, 7, f[4]),
        (17, 8, f[3]),
        (17, 9, f[4]),
        # Continuation arching over to Right Husk
        (17, 5, f[5]),
        (18, 5, f[5]),
        (19, 5, f[5]),
        (20, 5, f[5]),
        (21, 5, f[4]),
        (21, 6, f[3]),
        (22, 6, f[4]),
        (23, 6, f[4]),
        (23, 7, f[2]),
        (24, 7, f[4]),
        (24, 8, f[2]),
        (25, 8, f[4]),
        (25, 9, f[3]),
        (25, 10, f[2]),
        (26, 10, f[4]),
        (26, 11, f[4]),
        (26, 12, f[3]),
        (26, 13, f[4]),
    ]
    stem_core.extend(right_branch)

    # Pass 1: dark foliage[0] outline around stem core
    for x, y, _ in stem_core:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < 32 and 0 <= ny < 32:
                draw.point((nx, ny), fill=f[0])

    # Pass 2: lit & shaded stem core
    for x, y, col in stem_core:
        draw.point((x, y), fill=col)

    # 4. Lower-middle-right 3/4 leaf below Middle Husk (leaving y=21 clear below tip at (17, 20))
    leaf_mr = [
        ".FFFFF...",
        "F55443FF.",
        "F4332332F",
        "F3322211F",
        ".FF2211F.",
        "...FFFF..",
    ]
    stamp_rows(draw, 12, 22, leaf_mr, leaf_cmap)
    # Connect stem neatly into leaf petiole
    draw.point((12, 24), fill=f[3])

    # 5. Three inflated orange lantern husks tapering from broad 3/4 shoulders to sharp points
    paint_lantern_husk(draw, 5, 14)
    paint_lantern_husk(draw, 17, 9)
    paint_lantern_husk(draw, 26, 13)

    return img


def make_bottle_gourd():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    y = PAL["yellow"]
    w = PAL["wood"]
    s = PAL["soil"]

    cmap = {
        "O": y[0],
        "1": y[1],
        "2": y[2],
        "3": y[3],
        "4": y[4],
        "5": y[5],
        "W": w[0],
        "w": w[3],
        "S": s[0],
        "s": s[1],
        "e": s[2],
        "d": s[3],
        "l": s[4],
    }

    # Diagonal ripe ochre bottle gourd on 3/4 soil bed:
    # Small round neck bulb (top-left), true two-sided pinched waist (center),
    # much larger rounded base (bottom-right), top-left lit 3/4 dome planes.
    rows = [
        "................",
        "..W.............",
        ".WwW............",
        ".WOOO...........",
        ".O554O...OOOO...",
        ".O5433OOO4554O..",
        ".O332233455543O.",
        ".O221OO2345443O.",
        ".sOOOSSO344432O.",
        ".sdeSSeO234331O.",
        "..sldeSO233321O.",
        "...sedeSO2211Os.",
        "....sedSSOOOOSs.",
        ".....sedSSSSSSs.",
        ".......ssSSSss..",
        "................",
    ]
    stamp_rows(draw, 0, 0, rows, cmap)
    return img


def make_elephant_garlic():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    c = PAL["cream"]
    k = PAL["kinari"]
    r = PAL["rooftile"]
    p = PAL["pink"]
    s = PAL["soil"]

    cmap = {
        "C": c[0],
        "1": c[1],
        "2": c[2],
        "3": c[3],
        "4": c[4],
        "5": c[5],
        "6": c[6],
        "k": k[1],
        "P": r[0],
        "p": r[1],
        "m": p[1],
        "u": p[2],
        "v": p[3],
        "S": s[0],
        "s": s[1],
    }

    # Root-down plump ivory elephant garlic bulb in 3/4 top-down view:
    # Back clove shoulders & gathering crown visible around a short twisted purple neck,
    # three heavy scalloped front cloves with radial creases and soft contact shadow.
    rows = [
        "................",
        ".......PPP......",
        "......PvupP.....",
        ".....PvpumP.....",
        "...CCPvupmPCC...",
        "..C564kpmk442C..",
        ".C565k5664k432C.",
        ".C564256531432C.",
        ".C453245431331C.",
        ".C343144321321C.",
        ".C332134321221C.",
        "..C22C3322C21C..",
        "..sCCSC21CSCCs..",
        "...sSSSCCSSSs...",
        ".....sSSSSs.....",
        "................",
    ]
    stamp_rows(draw, 0, 0, rows, cmap)
    return img


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-lantern-plant", (32, 32), make_lantern_plant()),
        ("fa-garden-bottle-gourd", (16, 16), make_bottle_gourd()),
        ("fa-garden-elephant-garlic", (16, 16), make_elephant_garlic()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()