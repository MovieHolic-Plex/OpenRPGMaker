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
for k, v in PALETTE.items():
    RAMP[k] = [hex_to_rgba(c) for c in v]
    for c in v:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def draw_alembic():
    # Symbol mapping:
    # '.' = transparent
    # 's', 'S' = contact shadow (asphalt[0], asphalt[1])
    # '0'..'5' = orange[0..5] (copper boiler, helm, condenser pipe, fire)
    # 'y', 'Y' = yellow[4], yellow[5] (bright fire core & specular highlights)
    # 'r', 'R' = red[2], red[3] (fire embers / hot glow)
    # 'i', 'I', 'm', 'M' = steel[0], steel[1], steel[2], steel[4] (iron tripod stand & brackets)
    # 'w', 'W', 'l' = wood[0], wood[2], wood[4] (small firewood logs)
    # 'g', 'G', 'b', 'B', 'c', 'C' = glass[0], glass[2], glass[3], glass[4], glass[5], glass[6] (receiving flask)
    # 't', 'T', 'a', 'A' = teal[1], teal[2], teal[4], teal[5] (distilled elixir inside flask + dripping droplet)

    C = {
        ".": (0, 0, 0, 0),
        "s": RAMP["asphalt"][0],
        "S": RAMP["asphalt"][1],
        "0": RAMP["orange"][0],
        "1": RAMP["orange"][1],
        "2": RAMP["orange"][2],
        "3": RAMP["orange"][3],
        "4": RAMP["orange"][4],
        "5": RAMP["orange"][5],
        "y": RAMP["yellow"][4],
        "Y": RAMP["yellow"][5],
        "r": RAMP["red"][2],
        "R": RAMP["red"][3],
        "i": RAMP["steel"][0],
        "I": RAMP["steel"][1],
        "m": RAMP["steel"][2],
        "M": RAMP["steel"][4],
        "w": RAMP["wood"][0],
        "W": RAMP["wood"][2],
        "l": RAMP["wood"][4],
        "g": RAMP["glass"][0],
        "G": RAMP["glass"][2],
        "b": RAMP["glass"][3],
        "B": RAMP["glass"][4],
        "c": RAMP["glass"][5],
        "C": RAMP["glass"][6],
        "t": RAMP["teal"][1],
        "T": RAMP["teal"][2],
        "a": RAMP["teal"][4],
        "A": RAMP["teal"][5],
    }

    # 32x32 pixel grid
    # Strict 3/4 top-down design:
    # - Rows 2..6: Copper alembic helm cap with top ellipse and rounded dome, plus arch of copper pipe
    # - Rows 7..9: Narrowed neck ring collar sitting deep inside the boiler shoulder
    # - Rows 8..13: Foreshortened top shoulder plane of the copper boiler (6 rows deep!) surrounding the neck,
    #               strongly lit with orange[4..5] on the upper-left and bounded at rows 12-13 by a distinct
    #               dark front rim edge (orange[0]/orange[1]) + bright specular lip that separates the top plane
    #               from the vertical front boiler wall.
    # - Rows 14..21: Vertical front face of the copper boiler with vertical cylindrical shading,
    #                riveted band, and warm underglow from the fire below.
    # - Rows 22..29: Iron tripod stand legs, small crackling fire with yellow/orange flames over crossed logs.
    # - Right side (cols 18..30): Curved copper cooling tube dripping a bright teal droplet into a 3/4 top-down
    #                              glass receiving flask with an elliptical mouth rim and glowing teal distillate.
    grid = [
        "................................",  # 0
        "................................",  # 1
        "......000000....................",  # 2  Top of alembic helm dome
        "....004554320000................",  # 3  Helm top plane + pipe takeoff
        "...045Y54332123300..............",  # 4  Helm dome + upper pipe arch
        "...04433221100134300............",  # 5  Helm lower wall + pipe curving right
        "....02211100..0013430...........",  # 6  Helm base + pipe descending
        "....01343210....012330..........",  # 7  Collar rim top + pipe
        "..003400002200...002330.........",  # 8  Boiler top shoulder back edge (behind neck)
        ".04540232103320....01330........",  # 9  Shoulder surrounds neck base
        "045Y540000443210....01330.......",  # 10 Broad foreshortened top shoulder plane
        "0455544444333210.....01320......",  # 11 Broad foreshortened top shoulder plane
        "0345554443322110......01320.....",  # 12 Front highlight lip of top shoulder plane
        "0110000000001100.......0120.....",  # 13 DISTINCT FRONT RIM / EDGE LINE separating top from front wall
        "0344333222111100.......0120.....",  # 14 Boiler front wall begins below rim
        "0344333222111000........010.....",  # 15 Boiler front wall (cylindrical shading)
        "0234433222111000........000.....",  # 16 Boiler front wall + pipe nozzle tip
        "0122211111000000........0a0.....",  # 17 Riveted seam band on front wall + dripping droplet
        "0243332221111000......gg0A0gg...",  # 18 Lower front wall + glass flask top elliptical rim
        "0234333222110000.....gCcBGBcCg..",  # 19 Lower front wall + glass flask open mouth ellipse
        ".02344332211000.......gGGGGGGg..",  # 20 Lower boiler rounding + flask neck collar
        ".0i1233322100i0......gBcbBBbBgg.",  # 21 Boiler bottom + iron ring brackets + flask shoulder top plane
        "..iI00111000Ii......gBCcbbbbBGg.",  # 22 Iron tripod ring + flask foreshortened shoulder
        "..iMi.0rR0.iMi.....gBggggggggBGg",  # 23 Tripod legs + fire top + flask shoulder front rim edge
        ".iMii03yY40iiMi....gBcCaaAaaTGBg",  # 24 Tripod legs + flame core + liquid meniscus top ellipse
        ".iMi03yYYy30iMi....gBcATTTTTtGBg",  # 25 Tripod legs + roaring flame + liquid volume
        ".iMi024yy420iMi....gBcaTTTTttGBg",  # 26 Tripod legs + flame base + liquid volume
        ".iMiwW0330lWiMi.....gBcaTTTttGg.",  # 27 Tripod legs + burning firewood logs + flask lower belly
        ".iMswlWrrWlwsMiss....gGGGGGGGg..",  # 28 Tripod feet + crossed logs & embers + flask base rim
        "..sswwllllwwssssssss..ggggggg...",  # 29 Firewood base + contact shadow under boiler & flask
        "...ssssssssssssssssssssssssss...",  # 30 Unified soft contact shadow
        "................................",  # 31
    ]

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    for y in range(32):
        row = grid[y]
        for x in range(32):
            ch = row[x]
            px[x, y] = C[ch]

    return img


def verify_sprite(img, sprite_id):
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: Expected 32x32, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: Invalid alpha {a} at ({x},{y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: Color {(r, g, b)} at ({x},{y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-alembic": draw_alembic(),
    }

    for sid, img in sprites.items():
        verify_sprite(img, sid)
        out_path = os.path.join(out_dir, f"{sid}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()