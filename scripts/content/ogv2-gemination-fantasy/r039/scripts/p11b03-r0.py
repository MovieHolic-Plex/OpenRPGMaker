import math
import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def stamp_grid(img, ox, oy, rows, legend):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in legend and legend[ch] is not None:
                px(img, ox + dx, oy + dy, legend[ch])


def draw_button_wheel(img, wx, wy):
    """Draw a 10x11 3/4-perspective round red button wheel with visible top tread and 4 holes."""
    legend = {
        ".": None,
        "O": PAL["red"][0],
        "S": PAL["red"][1],
        "D": PAL["red"][2],
        "d": PAL["red"][2],
        "T": PAL["red"][3],
        "M": PAL["red"][3],
        "R": PAL["red"][4],
        "H": PAL["red"][5],
        "X": PAL["ink"][0],
    }
    rows = [
        "...OOOO...",
        "..OTTTDO..",
        ".OTHHHDSO.",
        "OTHddddDSO",
        "OHdXMMXDSO",
        "OHdMMMMDSO",
        "OHDMMMRDSO",
        "ORDXMMXDSO",
        ".ORRRRRSO.",
        "..ODDDSO..",
        "...OOOO...",
    ]
    stamp_grid(img, wx, wy, rows, legend)


def build_birch_button_scooter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft multi-shade opaque ground contact shadow
    hline(img, 2, 29, 29, PAL["pavement"][1])
    hline(img, 3, 10, 30, PAL["pavement"][1])
    hline(img, 21, 28, 30, PAL["pavement"][1])
    hline(img, 3, 9, 29, PAL["asphalt"][1])
    hline(img, 14, 19, 29, PAL["asphalt"][1])
    hline(img, 22, 28, 29, PAL["asphalt"][1])
    hline(img, 4, 7, 29, PAL["asphalt"][0])
    hline(img, 16, 17, 29, PAL["asphalt"][0])
    hline(img, 24, 27, 29, PAL["asphalt"][0])
    hline(img, 11, 20, 28, PAL["pavement"][1])

    # 2. Twig kickstand angled forward-right under the deck
    px(img, 14, 26, PAL["wood"][0])
    px(img, 15, 26, PAL["wood"][4])
    px(img, 16, 26, PAL["wood"][0])

    px(img, 15, 27, PAL["wood"][0])
    px(img, 16, 27, PAL["wood"][3])
    px(img, 17, 27, PAL["wood"][0])

    px(img, 15, 28, PAL["wood"][0])
    px(img, 16, 28, PAL["wood"][2])
    px(img, 17, 28, PAL["wood"][3])
    px(img, 18, 28, PAL["wood"][0])

    px(img, 16, 29, PAL["wood"][0])
    px(img, 17, 29, PAL["wood"][0])

    # 3. Long flat birch-bark wood deck (visible 3px top plane + 2px front thickness)
    # Top outline of flat deck
    hline(img, 10, 20, 20, PAL["kinari"][0])
    # Top plane of birch deck (3 rows: y=21..23)
    hline(img, 10, 20, 21, PAL["white"][6])
    hline(img, 10, 20, 22, PAL["kinari"][4])
    hline(img, 10, 20, 23, PAL["kinari"][3])
    # Characteristic horizontal birch bark lenticel dashes on deck top plane
    px(img, 13, 21, PAL["wood"][2])
    px(img, 14, 21, PAL["kinari"][0])
    px(img, 17, 22, PAL["kinari"][0])
    px(img, 18, 22, PAL["wood"][2])
    px(img, 12, 23, PAL["kinari"][1])
    # Front vertical thickness edge of birch deck (y=24) + dark bottom outline (y=25)
    hline(img, 10, 20, 24, PAL["cedar"][3])
    px(img, 12, 24, PAL["wood"][2])
    px(img, 16, 24, PAL["cedar"][2])
    px(img, 19, 24, PAL["cedar"][2])
    hline(img, 10, 20, 25, PAL["wood"][0])

    # Curved birch rear fender/step hugging upper-right of rear wheel
    hline(img, 6, 8, 17, PAL["kinari"][0])
    px(img, 5, 18, PAL["kinari"][0])
    px(img, 6, 18, PAL["white"][6])
    px(img, 7, 18, PAL["white"][5])
    px(img, 8, 18, PAL["kinari"][3])
    px(img, 9, 18, PAL["kinari"][0])

    px(img, 8, 19, PAL["white"][5])
    px(img, 9, 19, PAL["kinari"][3])
    px(img, 10, 19, PAL["kinari"][0])

    px(img, 9, 20, PAL["white"][5])
    px(img, 10, 20, PAL["kinari"][3])
    px(img, 11, 20, PAL["kinari"][4])

    # Sturdy front birch gooseneck rising from deck end to steering column
    neck_rows = [
        "..OKO",
        ".OWNO",
        "OWNCO",
        "OWCBO",
        "OWBO.",
    ]
    neck_legend = {
        ".": None,
        "O": PAL["kinari"][0],
        "B": PAL["wood"][0],
        "W": PAL["white"][5],
        "N": PAL["kinari"][3],
        "C": PAL["cedar"][3],
        "K": PAL["kinari"][2],
    }
    stamp_grid(img, 19, 16, neck_rows, neck_legend)

    # 4. Upright forked birch handlebar pole & 3/4-perspective crossbar above front wheel
    # Upright birch pole (x=23..26, y=6..15)
    for y in range(6, 16):
        px(img, 23, y, PAL["kinari"][0])
        px(img, 24, y, PAL["white"][6] if y < 11 else PAL["white"][5])
        px(img, 25, y, PAL["kinari"][3] if y < 12 else PAL["kinari"][2])
        px(img, 26, y, PAL["wood"][0])
    # Birch lenticel markings on pole
    px(img, 25, 8, PAL["wood"][2])
    px(img, 24, 11, PAL["kinari"][1])
    px(img, 25, 13, PAL["wood"][2])

    # Fork crown straddling top of front wheel (x=21..28, y=15..18)
    fork_rows = [
        ".OWKKKB.",
        "OWKBBKDB",
        "OWB...DB",
    ]
    fork_legend = {
        ".": None,
        "O": PAL["kinari"][0],
        "W": PAL["white"][5],
        "K": PAL["kinari"][3],
        "D": PAL["wood"][2],
        "B": PAL["wood"][0],
    }
    stamp_grid(img, 21, 15, fork_rows, fork_legend)

    # 3/4-perspective handlebar crossbar at top (x=17..30, y=1..7)
    bar_rows = [
        ".BBB..........",
        "BGGDBOO.......",
        "BMMMBWWLLOO...",
        ".BBBKKCCWWBBO.",
        "....BBOWKKGGMB",
        "......OWKBDMMB",
        "..........BBB.",
    ]
    bar_legend = {
        ".": None,
        "B": PAL["wood"][0],
        "O": PAL["kinari"][0],
        "G": PAL["cedar"][4],
        "M": PAL["wood"][3],
        "D": PAL["wood"][2],
        "W": PAL["white"][6],
        "K": PAL["kinari"][3],
        "L": PAL["wood"][1],
        "C": PAL["cedar"][3],
    }
    stamp_grid(img, 17, 1, bar_rows, bar_legend)
    # 3/4 end-cap highlight on near right handlebar grip
    px(img, 29, 6, PAL["cedar"][2])

    # 5. Two large round red 4-hole button wheels
    draw_button_wheel(img, 1, 18)
    draw_button_wheel(img, 21, 18)

    # Front fork left tine overlaps upper-left outer shoulder of front wheel (clear of all 4 holes)
    px(img, 21, 18, PAL["kinari"][0])
    px(img, 22, 18, PAL["white"][5])
    px(img, 23, 18, PAL["wood"][0])
    px(img, 22, 19, PAL["wood"][0])

    return img


def build_rosehip_kettle_stove():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque elliptical ground contact shadow under stove & 3 legs
    shadow_spans = {
        27: (8, 24),
        28: (6, 26),
        29: (7, 25),
        30: (11, 21),
    }
    for y, (x1, x2) in shadow_spans.items():
        hline(img, x1, x2, y, PAL["pavement"][1])
    hline(img, 8, 24, 28, PAL["asphalt"][1])
    hline(img, 9, 23, 29, PAL["asphalt"][1])
    hline(img, 13, 19, 30, PAL["asphalt"][1])
    hline(img, 6, 8, 28, PAL["asphalt"][0])
    hline(img, 24, 26, 28, PAL["asphalt"][0])
    hline(img, 14, 17, 30, PAL["asphalt"][0])

    # 2. Cast-iron chimney pipe at the back-right with slight elbow collar & 3/4 open top
    flue_rows = [
        "..OOOO.",
        ".OXXXO.",
        ".OHMSO.",
        ".OLMSO.",
        ".OLMSO.",
        ".OLMSO.",
        "OHLMMDO",
        "OLMSO..",
        "OLMSO..",
        "OLMSO..",
        "OLMSO..",
        "OLMSO..",
        "OLMSO..",
    ]
    flue_legend = {
        ".": None,
        "O": PAL["steel"][0],
        "S": PAL["steel"][1],
        "D": PAL["steel"][2],
        "M": PAL["steel"][3],
        "L": PAL["steel"][4],
        "H": PAL["steel"][5],
        "X": PAL["ink"][0],
    }
    stamp_grid(img, 20, 1, flue_rows, flue_legend)

    # 3. Plump round red iron stove body (x=7..25, y=13..26)
    body_spans = {
        13: (9, 23),
        14: (8, 24),
        15: (8, 24),
        16: (8, 24),
        17: (7, 25),
        18: (7, 25),
        19: (7, 25),
        20: (7, 25),
        21: (7, 25),
        22: (7, 25),
        23: (8, 24),
        24: (9, 23),
        25: (10, 22),
        26: (12, 20),
    }
    for y, (x1, x2) in body_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                x == x1
                or x == x2
                or y == 13
                or y == 26
                or (y - 1 in body_spans and (x < body_spans[y - 1][0] or x > body_spans[y - 1][1]))
                or (y + 1 in body_spans and (x < body_spans[y + 1][0] or x > body_spans[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, PAL["red"][0])
            else:
                d = math.hypot(x - 10.8, (y - 18.0) * 1.15)
                if d < 2.2:
                    col = PAL["red"][5]
                elif d < 5.2:
                    col = PAL["red"][4]
                elif d < 8.8:
                    col = PAL["red"][3]
                elif d < 11.8:
                    col = PAL["red"][2]
                else:
                    col = PAL["red"][1]
                px(img, x, y, col)

    # Cast shadow right under overhanging hob rim & subtle cast-iron waist seam
    hline(img, 9, 23, 16, PAL["red"][1])
    hline(img, 9, 13, 16, PAL["red"][2])
    hline(img, 8, 11, 20, PAL["red"][4])
    hline(img, 8, 11, 21, PAL["red"][2])
    hline(img, 21, 24, 20, PAL["red"][2])
    hline(img, 21, 24, 21, PAL["red"][1])

    # 4. 3/4-perspective top stove hob plate (leaf-green enameled cast-iron rim + dark iron burner)
    hob_rows = [
        "...OOOOOOOOOOO...",
        ".OOHHHLLLLMMMDOO.",
        "OOHLLBBBBBBBMMDSO",
        "OOLMBBBBBBBBBMDSO",
        ".OOMMDDSSSSSDDSO.",
        "...OOOOOOOOOOO...",
    ]
    hob_legend = {
        ".": None,
        "O": PAL["midori"][0],
        "S": PAL["midori"][1],
        "D": PAL["midori"][2],
        "M": PAL["midori"][3],
        "L": PAL["midori"][4],
        "H": PAL["midori"][5],
        "B": PAL["steel"][1],
    }
    stamp_grid(img, 8, 11, hob_rows, hob_legend)

    # 5. Closed cast-iron stove door on front (solid closed iron panel, left hinges, right brass latch)
    door_rows = [
        "..OOOOOOO.",
        "OPOLLLLLO.",
        ".OOMMMMDS.",
        ".OOMMMBYZO",
        "OPOMHLBDS.",
        ".OODDDDDS.",
        "..OOOOOOO.",
    ]
    door_legend = {
        ".": None,
        "O": PAL["steel"][0],
        "S": PAL["steel"][0],
        "D": PAL["steel"][1],
        "M": PAL["steel"][2],
        "L": PAL["steel"][3],
        "H": PAL["steel"][4],
        "P": PAL["steel"][4],
        "B": PAL["yellow"][2],
        "Y": PAL["yellow"][5],
        "Z": PAL["yellow"][0],
    }
    stamp_grid(img, 11, 18, door_rows, door_legend)
    px(img, 19, 22, PAL["yellow"][4])
    px(img, 20, 22, PAL["yellow"][0])

    # 6. Three short cast-iron stove legs (left, front-center, right)
    # Left short leg
    left_leg = [
        ".OOO",
        ".OMO",
        "OHMO",
        "OHDO",
        "OHDO",
        "OOO.",
    ]
    leg_legend = {
        ".": None,
        "O": PAL["steel"][0],
        "D": PAL["steel"][1],
        "M": PAL["steel"][2],
        "H": PAL["steel"][4],
    }
    stamp_grid(img, 6, 23, left_leg, leg_legend)

    # Right short leg
    right_leg = [
        "OOO.",
        "OMO.",
        "OMDO",
        "OMDO",
        "OMDO",
        ".OOO",
    ]
    stamp_grid(img, 23, 23, right_leg, leg_legend)

    # Front-center short leg (steps 2px lower in 3/4 perspective)
    center_leg = [
        ".OO.",
        "OHMO",
        "OHMO",
        "OHDO",
        "OHDO",
        "OOOO",
    ]
    stamp_grid(img, 14, 25, center_leg, leg_legend)

    # 7. Polished metal kettle sitting on top with arched handle, brass lid knob, and curved left spout
    kettle_rows = [
        ".........OOOOOO....",
        "........OHLLMMDO...",
        "........OMO..ODO...",
        "........OMO..ODO...",
        "........OMO..ODO...",
        ".OOO....OMOYYODO...",
        "OXHSO...OOHLLDDO...",
        ".OOHMO.OHWWHLLMMO..",
        "..OHSMOOMDDDDDDDO..",
        "...OHSMWWWHHLLLMMO.",
        "...OHMdSWWHHHLLMMO.",
        "....OMdOHHHHLLLMMO.",
        ".....OO.OLLLLMMDDO.",
        "........OOOOOOOO...",
    ]
    kettle_legend = {
        ".": None,
        "O": PAL["steel"][0],
        "D": PAL["steel"][2],
        "d": PAL["steel"][2],
        "M": PAL["steel"][3],
        "L": PAL["steel"][4],
        "S": PAL["steel"][5],
        "H": PAL["steel"][6],
        "W": PAL["coolwhite"][5],
        "X": PAL["ink"][0],
        "Y": PAL["yellow"][4],
    }
    stamp_grid(img, 3, 1, kettle_rows, kettle_legend)
    # Crisp shading on brass lid knob
    px(img, 13, 5, PAL["yellow"][0])
    px(img, 14, 5, PAL["yellow"][0])
    px(img, 13, 6, PAL["yellow"][5])
    px(img, 14, 6, PAL["yellow"][3])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-birch-button-scooter": build_birch_button_scooter(),
        "fa-rosehip-kettle-stove": build_rosehip_kettle_stove(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()