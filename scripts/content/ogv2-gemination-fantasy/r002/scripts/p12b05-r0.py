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
R = {}
for k, cols in PALETTE.items():
    R[k] = [hex_to_rgba(c) for c in cols]
    for c in R[k]:
        ALLOWED_RGB.add(c[:3])


def draw_fa_map_roller():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, col):
        if 0 <= x < 32 and 0 <= y < 16:
            px[x, y] = col

    def rect(x1, y1, x2, y2, col):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                put(x, y, col)

    # 1. Soft contact shadow on ground under table & legs (y=13..15)
    rect(2, 14, 29, 15, R["asphalt"][0])
    rect(4, 13, 27, 13, R["asphalt"][1])
    put(1, 14, R["asphalt"][1])
    put(30, 14, R["asphalt"][1])
    put(2, 15, R["asphalt"][1])
    put(29, 15, R["asphalt"][1])

    # 2. Low wooden lectern / map table in strict 3/4 top-down view
    # Table top surface (y=1..8, x=2..29) and front elevation (y=9..14)

    # Back top edge of wooden table frame (y=1)
    for x in range(3, 29):
        put(x, 1, R["wood"][0])
    for x in range(4, 28):
        put(x, 2, R["wood"][6] if x < 16 else R["wood"][5])

    # Wooden desk surface under/around rollers and map (y=2..7, x=2..29)
    for y in range(2, 8):
        put(2, y, R["wood"][0])
        put(29, y, R["wood"][0])
        for x in range(3, 29):
            if y == 2:
                put(x, y, R["wood"][6] if x < 20 else R["wood"][5])
            elif y == 7:
                put(x, y, R["wood"][3])
            else:
                put(x, y, R["wood"][4])

    # Front lip of table top plane (y=8) - bright highlight separates top plane from front face
    put(2, 8, R["wood"][0])
    put(29, 8, R["wood"][0])
    for x in range(3, 29):
        put(x, 8, R["wood"][6] if x < 22 else R["wood"][5])

    # Table front apron & recessed drawers/panels (y=9..11, x=2..29)
    for y in range(9, 12):
        put(2, y, R["wood"][0])
        put(29, y, R["wood"][0])
        for x in range(3, 29):
            if y == 9:
                put(x, y, R["wood"][3] if x < 20 else R["wood"][2])
            elif y == 10:
                # Two recessed front apron panels with brass/ivory pulls
                if 6 <= x <= 14 or 17 <= x <= 25:
                    put(x, y, R["wood"][1])
                else:
                    put(x, y, R["wood"][2])
            elif y == 11:
                put(x, y, R["wood"][0])

    # Small brass/wood accents on front apron panels (y=10)
    put(10, 10, R["yellow"][3])
    put(21, 10, R["yellow"][2])

    # Table legs & lower stretcher shelf (y=12..14)
    # Left front sturdy leg (x=2..5, y=11..14)
    for y in range(11, 15):
        put(2, y, R["wood"][0])
        put(3, y, R["wood"][4] if y < 14 else R["wood"][0])
        put(4, y, R["wood"][2] if y < 14 else R["wood"][0])
        put(5, y, R["wood"][0])

    # Right front sturdy leg (x=26..29, y=11..14)
    for y in range(11, 15):
        put(26, y, R["wood"][0])
        put(27, y, R["wood"][3] if y < 14 else R["wood"][0])
        put(28, y, R["wood"][1] if y < 14 else R["wood"][0])
        put(29, y, R["wood"][0])

    # Lower wooden crossbar/stretcher between legs (x=6..25, y=12..13)
    for x in range(6, 26):
        put(x, 12, R["wood"][2] if x < 16 else R["wood"][1])
        put(x, 13, R["wood"][0])

    # 3. Foreshortened parchment map lying flat on the table top plane (x=7..24, y=2..7)
    # Top/back edge of map (y=2) and bottom/front edge (y=7)
    for x in range(7, 25):
        put(x, 2, R["cream"][1])  # back parchment outline against wood
        put(x, 7, R["cream"][0])  # front parchment edge shadow on wood

    # Map surface rows (y=3..6, x=7..24) with top-left lighting & subtle fold shading
    for y in range(3, 7):
        for x in range(7, 25):
            if y == 3:
                col = R["cream"][6] if x < 18 else R["cream"][5]
            elif y == 4:
                col = R["cream"][5] if x < 20 else R["cream"][4]
            elif y == 5:
                col = R["cream"][5] if x < 15 else R["cream"][4]
            else:  # y == 6
                col = R["cream"][4] if x < 16 else R["cream"][3]
            # Roll shadow right next to the left and right ebony rollers
            if x == 7:
                col = R["cream"][2]
            elif x == 8 and y >= 5:
                col = R["cream"][3]
            elif x == 24:
                col = R["cream"][2]
            put(x, y, col)

    # Map cartography details: green woodland blobs, red landmark dot, compass/lines
    put(10, 3, R["moss"][3])
    put(11, 3, R["moss"][4])
    put(10, 4, R["moss"][2])
    put(20, 5, R["moss"][3])
    put(21, 5, R["moss"][2])
    put(15, 3, R["red"][3])  # red wax/ink town marker
    put(22, 3, R["cream"][2])  # faint grid/text mark
    put(9, 6, R["cream"][2])

    # Blue river bends winding clearly across the foreshortened parchment surface
    # S-curve bend from top-left (x=8, y=3) down to (x=12, y=6), up to (x=17, y=3), down to (x=23, y=5)
    river_main = [
        (8, 4),
        (9, 4),
        (10, 5),
        (11, 6),
        (12, 6),
        (13, 5),
        (14, 4),
        (15, 4),
        (16, 3),
        (17, 3),
        (18, 4),
        (19, 5),
        (20, 6),
        (21, 6),
        (22, 5),
        (23, 5),
    ]
    river_highlight = [
        (9, 3),
        (11, 5),
        (13, 4),
        (16, 4),
        (18, 3),
        (20, 5),
        (22, 4),
    ]
    for rx, ry in river_highlight:
        put(rx, ry, R["blue"][5])
    for i, (rx, ry) in enumerate(river_main):
        if ry == 3:
            put(rx, ry, R["blue"][3])
        elif i % 3 == 0:
            put(rx, ry, R["blue"][2])
        else:
            put(rx, ry, R["blue"][3])
    # Deeper river bend bank accents
    put(12, 6, R["blue"][1])
    put(17, 3, R["blue"][2])
    put(21, 6, R["blue"][1])

    # 4. Two Ebony Rollers at Left (x=4..6) and Right (x=25..27) edges of the map
    # Designed as 3D cylinders lying along the y-axis with foreshortened elliptical ends at the front (y=7..8)

    # Left Ebony Roller (x=4..6, y=1..8)
    # Back curved cap (y=1)
    put(4, 1, R["kuro"][0])
    put(5, 1, R["kuro"][2])
    put(6, 1, R["kuro"][0])
    # Cylinder barrel (y=2..6): left highlight, bright ridge, right core shadow
    for y in range(2, 7):
        put(3, y, R["kuro"][0])  # outer dark outline
        put(4, y, R["kuro"][5] if y < 5 else R["kuro"][4])  # top-left highlight
        put(5, y, R["kuro"][3] if y < 5 else R["kuro"][2])  # mid ebony tone
        put(6, y, R["kuro"][1])  # right side shadow against map
    # Front elliptical cylinder end face (x=4..6, y=7..8) showing 3/4 perspective
    put(3, 7, R["kuro"][0])
    put(4, 7, R["kuro"][3])
    put(5, 7, R["kuro"][4])  # illuminated ellipse face
    put(6, 7, R["kuro"][1])
    put(4, 8, R["kuro"][0])
    put(5, 8, R["kuro"][1])
    put(6, 8, R["kuro"][0])

    # Right Ebony Roller (x=25..27, y=1..8)
    # Back curved cap (y=1)
    put(25, 1, R["kuro"][0])
    put(26, 1, R["kuro"][2])
    put(27, 1, R["kuro"][0])
    # Cylinder barrel (y=2..6)
    for y in range(2, 7):
        put(25, y, R["kuro"][4] if y < 5 else R["kuro"][3])  # lit left side
        put(26, y, R["kuro"][2])  # mid-dark ebony body
        put(27, y, R["kuro"][1])  # shaded right side
        put(28, y, R["kuro"][0])  # outer dark outline
    # Front elliptical cylinder end face (x=25..27, y=7..8)
    put(25, 7, R["kuro"][2])
    put(26, 7, R["kuro"][3])  # elliptical end face
    put(27, 7, R["kuro"][1])
    put(28, 7, R["kuro"][0])
    put(25, 8, R["kuro"][0])
    put(26, 8, R["kuro"][1])
    put(27, 8, R["kuro"][0])

    # 5. Ivory Crank on the near end of the right roller (protruding forward-right at x=26..30, y=7..11)
    # Uses cream/white ivory ramp with dark outline (cream[0]) so it pops clearly against dark wood & ebony
    # Crank axle hub emerging from the center of the right roller's elliptical front face (x=26, y=7..9)
    put(26, 7, R["cream"][5])  # center pin inside roller ellipse
    put(26, 8, R["cream"][6])  # axle protruding forward
    put(25, 8, R["cream"][0])  # left outline of axle
    put(27, 8, R["cream"][3])

    # Horizontal arm bends right from (26, 9) to (29, 9)
    put(25, 9, R["cream"][0])
    put(26, 9, R["cream"][5])
    put(27, 9, R["cream"][6])
    put(28, 9, R["cream"][6])
    put(29, 9, R["cream"][4])
    put(30, 9, R["cream"][0])
    put(26, 10, R["cream"][0])
    put(27, 10, R["cream"][0])

    # Forward/downward ivory grip knob at (x=28..29, y=10..11)
    put(28, 8, R["cream"][0])
    put(29, 8, R["cream"][0])
    put(28, 10, R["cream"][5])
    put(29, 10, R["cream"][6])  # bright ivory handle highlight
    put(30, 10, R["cream"][0])
    put(27, 11, R["cream"][0])
    put(28, 11, R["cream"][3])
    put(29, 11, R["cream"][4])
    put(30, 11, R["cream"][0])
    put(28, 12, R["cream"][0])
    put(29, 12, R["cream"][0])

    # Also add a small ivory cap/pin on the left roller's near elliptical face for balance
    put(5, 7, R["cream"][5])

    return img


def verify_and_save(img, out_path):
    w, h = img.size
    assert (w, h) == (32, 16), f"Expected 32x16, got {w}x{h}"
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color {(r, g, b)} at ({x},{y}) not in palette"
                )
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    img = draw_fa_map_roller()
    verify_and_save(img, os.path.join(out_dir, "fa-map-roller.png"))


if __name__ == "__main__":
    main()