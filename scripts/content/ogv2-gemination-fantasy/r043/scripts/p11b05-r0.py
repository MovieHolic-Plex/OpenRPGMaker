import os
import sys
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def draw_rhubarb_pie_safe() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    darkwood = RAMPS["darkwood"]
    ink = RAMPS["ink"]
    pavement = RAMPS["pavement"]
    steel = RAMPS["steel"]
    pink = RAMPS["pink"]
    cream = RAMPS["cream"]
    foliage = RAMPS["foliage"]
    red = RAMPS["red"]

    # 1. Soft opaque ground contact shadow under the cupboard (shifted slightly right for top-left light)
    fill_rect(img, 4, 30, 27, 30, pavement[0])
    fill_rect(img, 5, 30, 8, 30, ink[0])
    fill_rect(img, 23, 30, 27, 30, ink[0])
    fill_rect(img, 3, 29, 29, 29, pavement[0])
    fill_rect(img, 4, 29, 28, 29, ink[0])
    fill_rect(img, 8, 28, 29, 28, pavement[0])
    fill_rect(img, 8, 28, 24, 28, ink[0])

    # 2. Cupboard overhanging flat wooden top (3/4 top-down plane: y=3..11, x=2..29)
    # Back chamfered outline
    fill_rect(img, 3, 3, 28, 3, wood[0])
    # Side outlines of top slab
    fill_rect(img, 2, 4, 2, 11, wood[0])
    fill_rect(img, 29, 4, 29, 11, wood[0])

    # Top plane planks (y=4..9, x=3..28) shaded from top-left to bottom-right
    for y in range(4, 10):
        for x in range(3, 29):
            if y == 4 and x < 17:
                col = cedar[5]
            elif x == 3 and y < 9:
                col = cedar[5]
            elif x + (y - 4) * 2 < 16:
                col = wood[6]
            elif x + (y - 4) * 2 < 26:
                col = wood[5]
            else:
                col = wood[4]
            set_px(img, x, y, col)

    # Horizontal plank seams and subtle wood grain on the flat top
    for x in range(4, 29):
        if x not in (8, 19):
            set_px(img, x, 6, wood[4] if x < 20 else wood[3])
        if x not in (6, 22):
            set_px(img, x, 8, wood[4] if x < 18 else wood[3])
    set_px(img, 7, 5, wood[5])
    set_px(img, 25, 5, wood[3])
    set_px(img, 5, 7, cedar[5])
    set_px(img, 26, 7, wood[3])
    set_px(img, 6, 9, wood[6])
    set_px(img, 25, 9, wood[3])

    # Top plane front bevel highlight (y=10) and front slab thickness lip (y=11)
    for x in range(3, 29):
        if x < 12:
            bevel = cedar[5]
            lip = wood[4]
        elif x < 22:
            bevel = wood[6]
            lip = wood[3]
        else:
            bevel = wood[5]
            lip = wood[2]
        set_px(img, x, 10, bevel)
        set_px(img, x, 11, lip)

    # 3. Cupboard front cabinet body & corner feet (y=12..29, x=3..28)
    # Outer vertical outlines
    fill_rect(img, 3, 12, 3, 29, wood[0])
    fill_rect(img, 28, 12, 28, 29, wood[0])

    # Overhang cast shadow directly beneath top slab (y=12)
    fill_rect(img, 4, 12, 27, 12, wood[1])

    # Left & right outer cabinet posts (x=4 and x=27)
    for y in range(13, 28):
        set_px(img, 4, y, wood[5] if y < 21 else wood[4])
        set_px(img, 27, y, wood[3] if y < 21 else wood[2])

    # Bottom cabinet apron rail (y=26..27) and legs (y=28..29)
    for x in range(5, 27):
        set_px(img, x, 26, wood[1])
        if x < 13:
            set_px(img, x, 27, wood[4])
        elif x < 21:
            set_px(img, x, 27, wood[3])
        else:
            set_px(img, x, 27, wood[2])

    # Underside outline of apron between legs
    fill_rect(img, 7, 28, 24, 28, wood[0])

    # Left leg (x=3..7, y=28..29)
    set_px(img, 4, 28, wood[4])
    set_px(img, 5, 28, wood[3])
    set_px(img, 6, 28, wood[2])
    set_px(img, 7, 28, wood[0])
    fill_rect(img, 3, 29, 7, 29, wood[0])

    # Right leg (x=24..28, y=28..29)
    set_px(img, 24, 28, wood[0])
    set_px(img, 25, 28, wood[3])
    set_px(img, 26, 28, wood[2])
    set_px(img, 27, 28, wood[1])
    fill_rect(img, 24, 29, 28, 29, wood[0])

    # 4. Recessed door seam & wooden screen-door frame (x=5..26, y=13..25)
    fill_rect(img, 5, 13, 5, 25, wood[1])
    fill_rect(img, 26, 13, 26, 25, wood[0])

    # Top door rail (y=13..14, x=6..25)
    for x in range(6, 26):
        set_px(img, x, 13, cedar[5] if x < 13 else (cedar[4] if x < 20 else wood[5]))
        set_px(img, x, 14, wood[4] if x < 19 else wood[3])
    set_px(img, 7, 14, wood[3])
    set_px(img, 24, 14, wood[2])

    # Bottom door rail (y=24..25, x=6..25)
    for x in range(6, 26):
        set_px(img, x, 24, wood[4] if x < 17 else wood[3])
        set_px(img, x, 25, wood[3] if x < 16 else wood[2])

    # Left & right door stiles (x=6..7 and x=24..25, y=15..23)
    for y in range(15, 24):
        set_px(img, 6, y, cedar[4] if y < 20 else wood[5])
        set_px(img, 7, y, wood[4] if y < 21 else wood[3])
        set_px(img, 24, y, wood[4] if y < 20 else wood[3])
        set_px(img, 25, y, wood[3] if y < 20 else wood[2])

    # Door hardware: two steel hinges on left, small steel latch knob on right
    for hy in (15, 21):
        set_px(img, 5, hy, steel[3])
        set_px(img, 6, hy, steel[4])
        set_px(img, 5, hy + 1, steel[0])
        set_px(img, 6, hy + 1, steel[1])

    set_px(img, 24, 19, steel[5])
    set_px(img, 25, 19, steel[3])
    set_px(img, 24, 20, steel[0])

    # 5. Mesh screen window (x=8..23, y=15..23) with pink rhubarb pie visible inside
    # 16x9 interior map before applying phase-locked wire mesh
    interior_rows = [
        "BBBBBBBBBBBBBBBB",  # y=15: top recessed interior shadow
        "DDDDDDDDDDDDDDDD",  # y=16: dark upper interior
        "DDDDcccCCcccDDDD",  # y=17: back pie crust rim
        "DDDCCHHPPppkDDDD",  # y=18: pink rhubarb filling + side crust
        "DDCHHPPPPppddkDD",  # y=19: wide rosy pink rhubarb pie center
        "DDCCPPppppddkkDD",  # y=20: front curve of pink filling + crust
        "DDtCCCcccckkkmdD",  # y=21: front fluted golden pie crust
        "SSwTTTttttmmmwSS",  # y=22: pie dish resting on wooden shelf top
        "EEEEeeeeeeeeEEEE",  # y=23: interior wooden shelf front edge
    ]

    for ry, row in enumerate(interior_rows):
        y = 15 + ry
        for rx, ch in enumerate(row):
            x = 8 + rx
            is_wire = ((x + y) % 2 == 0)

            if ch in ("B", "D", "S", "w", "E", "e"):
                if is_wire:
                    if y == 15 or x == 8:
                        col = steel[1]
                    elif (x, y) in ((9, 16), (10, 17)):
                        col = steel[4]
                    elif x + y <= 28:
                        col = steel[3]
                    elif x >= 21 and y >= 21:
                        col = steel[1]
                    else:
                        col = steel[2]
                else:
                    if ch == "B":
                        col = ink[0]
                    elif ch == "D":
                        col = ink[0] if y <= 17 else darkwood[1]
                    elif ch == "S":
                        col = wood[3] if x < 16 else wood[2]
                    elif ch == "w":
                        col = darkwood[0]
                    elif ch == "E":
                        col = wood[2] if x < 16 else wood[1]
                    else:  # 'e' shelf edge shaded under pie
                        col = wood[1]
            else:
                # Pie visible behind the mesh screen: holes show bright pie colors,
                # wire crossings step down along each material ramp to keep screen texture intact
                if not is_wire:
                    if ch == "H":
                        col = pink[5]
                    elif ch == "P":
                        col = pink[4]
                    elif ch == "p":
                        col = pink[3]
                    elif ch == "d":
                        col = pink[2]
                    elif ch == "C":
                        col = cream[5]
                    elif ch == "c":
                        col = cream[4]
                    elif ch == "k":
                        col = cream[3]
                    elif ch == "T":
                        col = steel[5]
                    elif ch == "t":
                        col = steel[4]
                    else:  # 'm'
                        col = steel[3]
                else:
                    if ch == "H":
                        col = pink[3]
                    elif ch == "P":
                        col = pink[2]
                    elif ch == "p":
                        col = pink[2]
                    elif ch == "d":
                        col = pink[1]
                    elif ch == "C":
                        col = cream[3]
                    elif ch == "c":
                        col = cream[2]
                    elif ch == "k":
                        col = cream[1]
                    elif ch == "T":
                        col = steel[3]
                    elif ch == "t":
                        col = steel[2]
                    else:  # 'm'
                        col = steel[1]

            set_px(img, x, y, col)

    # 6. Big rhubarb leaf with crimson stalk lying across the flat wooden top (x=5..25, y=2..12)
    leaf_rows = [
        "......oooo.ooo.......",  # y=2
        ".....o5654o554ooo....",  # y=3
        "....o565435644432oo..",  # y=4
        ".rrrr4546444634432os.",  # y=5
        "rPMMMv545343433221os.",  # y=6
        ".rRRro446653334321os.",  # y=7
        "..rro454346643232os..",  # y=8
        "....o344323463221os..",  # y=9
        ".....oo232o23321os...",  # y=10
        ".......oooso121os....",  # y=11
        "............ooo......",  # y=12
    ]

    leaf_map = {
        "r": red[0],
        "R": red[2],
        "M": red[3],
        "P": red[4],
        "v": pink[3],
        "o": foliage[0],
        "1": foliage[1],
        "2": foliage[2],
        "3": foliage[3],
        "4": foliage[4],
        "5": foliage[5],
        "6": foliage[6],
    }

    for ly, row in enumerate(leaf_rows):
        y = 2 + ly
        for lx, ch in enumerate(row):
            if ch == ".":
                continue
            x = 5 + lx
            if ch == "s":
                set_px(img, x, y, wood[2] if y <= 10 else wood[1])
            else:
                set_px(img, x, y, leaf_map[ch])

    return img


def validate_sprite(img: Image.Image) -> None:
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"Expected 32x32 RGBA image, got {img.size} {img.mode}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_rhubarb_pie_safe()
    validate_sprite(sprite)
    sprite.save(os.path.join(out_dir, "fa-rhubarb-pie-safe.png"), format="PNG")


if __name__ == "__main__":
    main()