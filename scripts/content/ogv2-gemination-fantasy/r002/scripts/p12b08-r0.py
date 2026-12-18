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


VALID_RGABS = set()
RAMP = {}
for k, v in PALETTE.items():
    RAMP[k] = [hex_to_rgba(c) for c in v]
    for c in RAMP[k]:
        VALID_RGABS.add(c[:3])


def draw_slipper(px, ox, oy, main_ramp, flip_x=False):
    """Draws a clearly pointed slipper hanging sideways off a wooden peg.

    At (ox, oy), spanning 13w x 9h pixels. If flip_x is False: Heel is on the
    left, Ankle opening is top-left (around dx=3..5), Vamp slopes down to the
    right, and a curled pointed Toe is on the right (dx=11..12), tilted slightly
    toward the viewer (showing inner dark cavity and upper top plane). A dark
    leather sole runs underneath from heel to toe.
    """
    m = RAMP[main_ramp]
    w = RAMP["wood"]  # for leather sole & peg knob
    c = RAMP["cream"]  # for inner lining & gold/cream trim

    # Template string rows (13 wide x 9 high)
    # Legend:
    # '.' : transparent
    # 'P' : wooden peg tip protruding inside/above opening
    # 'p' : wooden peg highlight
    # '0' : main_ramp[0] (dark outline)
    # '1' : main_ramp[1] (deep shadow)
    # '2' : main_ramp[2] (mid-dark body)
    # '3' : main_ramp[3] (base main color)
    # '4' : main_ramp[4] (lit top plane of vamp/toe)
    # '5' : main_ramp[5] (bright toe/vamp specular highlight)
    # 'I' : main_ramp[0] / dark interior cavity of shoe opening
    # 'i' : cream[1] (inner leather lining visible in opening)
    # 't' : cream[4] (decorative trim along collar)
    # 'S' : wood[0] (sole dark outline)
    # 's' : wood[2] (sole leather midtone)
    # 'h' : wood[1] (heel block shadow)

    grid = [
        "..0000.......",  # y=0: back heel cap & top collar rim
        ".0tIIi0....00",  # y=1: collar trim, dark ankle opening around peg, curled toe tip!
        "03tIIIi0..050",  # y=2: heel counter, ankle opening cavity, upturned pointed toe
        "043tttt300450",  # y=3: heel side, gold collar trim, vamp sloping up to pointed toe
        "0433344444320",  # y=4: full side profile of slipper & lit 3/4 top plane of vamp
        "023333333210.",  # y=5: lower body shading towards sole
        "0122222211S..",  # y=6: bottom edge above sole, toe sweep upwards
        "ShsSSSSSSS...",  # y=7: distinct leather sole + raised heel block on left
        ".SS..........",  # y=8: heel base contact
    ]

    color_map = {
        "0": m[0],
        "1": m[1],
        "2": m[2],
        "3": m[3],
        "4": m[4],
        "5": m[5],
        "I": RAMP["ink"][0],
        "i": c[1],
        "t": c[4],
        "S": w[0],
        "s": w[3],
        "h": w[1],
    }

    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            rx = (12 - dx) if flip_x else dx
            x, y = ox + rx, oy + dy
            if 0 <= x < 32 and 0 <= y < 32:
                # Adjust lighting slightly when flipped so top-left light stays consistent
                col = color_map[ch]
                if flip_x:
                    if ch == "4" and dx > 8:
                        col = m[3]
                    elif ch == "5":
                        col = m[4]
                px[x, y] = col


def make_cobbler_shoe_tree():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    dw = RAMP["darkwood"]
    wd = RAMP["wood"]
    sh = RAMP["pavement"]
    cr = RAMP["cream"]

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = col

    # 1. SOFT CONTACT SHADOW UNDER WEIGHTED WALNUT FOOT (y=26..30, x=7..25)
    for y in range(26, 31):
        for x in range(7, 26):
            dx = (x - 16.0) / 9.0
            dy = (y - 28.0) / 2.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(x, y, sh[0] if d < 0.65 else sh[1])

    # 2. WEIGHTED WALNUT FOOT WITH ELLIPTICAL TOP (3/4 top-down view)
    # Front vertical skirt / weighted base side (y=24..28, x=9..22)
    for y in range(24, 29):
        for x in range(9, 23):
            dx = (x - 15.5) / 7.0
            dy = (y - 25.5) / 3.0
            if dx * dx + dy * dy <= 1.0:
                if (
                    y == 28
                    or x == 9
                    or x == 22
                    or (dx * dx + ((y + 1 - 25.5) / 3.0) ** 2 > 1.0)
                ):
                    put(x, y, dw[0])
                elif x < 13:
                    put(x, y, dw[3])
                elif x < 16:
                    put(x, y, dw[2])
                elif x < 19:
                    put(x, y, dw[1])
                else:
                    put(x, y, dw[0])

    # Elliptical top plane of the walnut foot (y=21..26, x=9..22) - clearly visible 3/4 top plane
    for y in range(21, 27):
        for x in range(9, 23):
            dx = (x - 15.5) / 7.0
            dy = (y - 23.5) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Edge outline of top ellipse
                if d > 0.74:
                    if y <= 23:
                        put(x, y, dw[0])
                    else:
                        put(x, y, dw[1])  # front lip crease
                else:
                    # Top-left highlight grading to bottom-right shadow
                    if x < 14 and y <= 23:
                        put(x, y, dw[5])
                    elif x < 17 and y <= 24:
                        put(x, y, dw[4])
                    elif x < 19:
                        put(x, y, dw[3])
                    else:
                        put(x, y, dw[2])

    # Small turned collar ring where central pillar meets elliptical walnut foot (x=14..17, y=22..23)
    put(14, 22, dw[1])
    put(15, 22, dw[4])
    put(16, 22, dw[3])
    put(17, 22, dw[0])
    put(14, 23, dw[0])
    put(15, 23, dw[2])
    put(16, 23, dw[1])
    put(17, 23, dw[0])

    # 3. CENTRAL WALNUT PILLAR & THREE SHORT FANNING PEGS
    # Central vertical post from y=7 down to y=21 (x=14..17)
    for y in range(7, 22):
        put(14, y, dw[0])
        put(15, y, dw[4] if y % 4 != 0 else dw[5])  # wood grain highlight
        put(16, y, dw[2])
        put(17, y, dw[0])

    # Decorative turned finial at top of central post (y=5..6)
    put(15, 5, dw[0])
    put(16, 5, dw[0])
    put(14, 6, dw[0])
    put(15, 6, dw[5])
    put(16, 6, dw[3])
    put(17, 6, dw[0])

    # Three short pegs fanning out from the walnut stand:
    # Peg 1 (Top-Center/Left): fans up-left from y=8 to (x=11..13, y=4..6)
    for px_x, px_y, col in [
        (13, 8, wd[0]),
        (13, 7, wd[4]),
        (12, 7, wd[0]),
        (12, 6, wd[5]),
        (11, 6, wd[0]),
    ]:
        put(px_x, px_y, col)

    # Peg 2 (Middle-Right): fans out to the right from y=14..15 to (x=18..22, y=12..14)
    for px_x, px_y, col in [
        (18, 15, wd[0]),
        (18, 14, wd[4]),
        (19, 14, wd[5]),
        (19, 13, wd[0]),
        (20, 14, wd[0]),
        (20, 13, wd[5]),
        (21, 13, wd[4]),
        (21, 12, wd[0]),
    ]:
        put(px_x, px_y, col)

    # Peg 3 (Lower-Left): fans out to the left from y=17..18 to (x=9..13, y=15..17)
    for px_x, px_y, col in [
        (13, 18, wd[0]),
        (13, 17, wd[4]),
        (12, 17, wd[5]),
        (12, 16, wd[0]),
        (11, 17, wd[0]),
        (11, 16, wd[5]),
        (10, 16, wd[4]),
        (10, 15, wd[0]),
    ]:
        put(px_x, px_y, col)

    # 4. THREE POINTED SLIPPERS HANGING SIDEWAYS OFF THE PEGS
    # Each slipper is 13x9 px with unmistakable heel, sole, ankle opening around the peg,
    # sloping vamp, and upturned pointed toe tilted toward the viewer.

    # Slipper 1: SAFFRON (yellow ramp) near top-left/center (ox=7, oy=2), pointed toe to right
    draw_slipper(px, 7, 2, "yellow", flip_x=False)
    # Re-draw wooden peg knob sticking straight out of the ankle opening so it visually hangs off the peg
    put(10, 3, wd[0])
    put(11, 3, wd[5])
    put(11, 4, wd[3])
    put(12, 4, wd[1])

    # Slipper 2: BLUE (blue ramp) on middle-right peg (ox=18, oy=10), pointed toe to right
    draw_slipper(px, 18, 10, "blue", flip_x=False)
    # Wooden peg tip protruding inside blue slipper's ankle opening
    put(21, 11, wd[0])
    put(22, 11, wd[5])
    put(22, 12, wd[3])
    put(23, 12, wd[1])

    # Slipper 3: RED (red ramp) on lower-left peg (ox=1, oy=13), flipped so pointed toe points left/viewer
    draw_slipper(px, 1, 13, "red", flip_x=True)
    # Wooden peg tip protruding inside red slipper's ankle opening
    put(10, 14, wd[0])
    put(9, 14, wd[5])
    put(9, 15, wd[3])
    put(8, 15, wd[1])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.size != expected_size:
        raise ValueError(
            f"{sprite_id}: size {img.size} != expected {expected_size}"
        )
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x},{y})"
                )
            if a == 255 and (r, g, b) not in VALID_RGABS:
                raise ValueError(
                    f"{sprite_id}: color {(r,g,b)} at ({x},{y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cobbler-shoe-tree", make_cobbler_shoe_tree(), (32, 32)),
    ]

    for sprite_id, img, size in sprites:
        verify_sprite(img, sprite_id, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()