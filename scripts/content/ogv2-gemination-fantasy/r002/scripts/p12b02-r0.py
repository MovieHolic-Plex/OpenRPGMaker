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
for ramp_colors in PALETTE.values():
    for hex_c in ramp_colors:
        rgba = hex_to_rgba(hex_c)
        ALLOWED_RGB.add(rgba[:3])


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def verify_and_save(img, out_path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color {(r, g, b)} at ({x}, {y}) not in palette"
                )
    img.save(out_path, "PNG")


def draw_washboard_sprite():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x, y, col):
        if 0 <= x < 16 and 0 <= y < 32:
            px[x, y] = col

    # 1. Soft opaque contact shadow at the bottom of the washtub (rows 28-31)
    for x in range(4, 13):
        put(x, 31, c("asphalt", 1))
    for x in range(2, 15):
        put(x, 30, c("asphalt", 0))
    put(2, 30, c("asphalt", 1))
    put(14, 30, c("asphalt", 1))
    for x in range(1, 15):
        put(x, 29, c("asphalt", 0))
    put(1, 28, c("asphalt", 1))
    put(14, 28, c("asphalt", 1))

    # 2. Wooden Washtub seen from 3/4 top-down view
    # Wide oval opening at top (rows 11 to 21: 11 rows total, with 7+ rows of interior water)
    # Front curved stave body (rows 21 to 29)

    tub_spans = {
        11: (4, 11),
        12: (2, 13),
        13: (1, 14),
        14: (0, 15),
        15: (0, 15),
        16: (0, 15),
        17: (0, 15),
        18: (0, 15),
        19: (0, 15),
        20: (0, 15),
        21: (0, 15),
        22: (0, 15),
        23: (0, 15),
        24: (0, 15),
        25: (1, 14),
        26: (1, 14),
        27: (1, 14),
        28: (2, 13),
        29: (4, 11),
    }

    # Stave shading pattern from left (lit) to right (shaded) with vertical plank seams
    stave_shades = [2, 4, 5, 2, 5, 4, 2, 4, 4, 1, 3, 3, 1, 2, 1, 0]

    for y, (x0, x1) in tub_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 11 or y == 29:
                put(x, y, c("wood", 0))
            elif (y == 12 and x in (2, 3, 12, 13)) or (
                y == 13 and x in (1, 14)
            ):
                put(x, y, c("wood", 0))
            elif (y == 28 and x in (2, 3, 12, 13)) or (
                y == 25 and x in (0, 15)
            ):
                put(x, y, c("wood", 0))
            else:
                sh = stave_shades[x]
                if y >= 27:
                    sh = max(1, sh - 1)
                put(x, y, c("wood", sh))

    # Inner wooden back wall above water level (row 12-13)
    for x in range(4, 12):
        put(x, 12, c("wood", 2 if x < 8 else 3))
    for x in range(2, 14):
        put(x, 13, c("wood", 1 if x < 8 else 2))

    # Oval water pool inside the tub (7 rows: y = 13..19, deep blue/glass water + white suds)
    water_spans = {
        13: (4, 11),
        14: (2, 13),
        15: (1, 14),
        16: (1, 14),
        17: (1, 14),
        18: (2, 13),
        19: (4, 11),
    }
    for y, (wx0, wx1) in water_spans.items():
        for x in range(wx0, wx1 + 1):
            # Water depth shading: darker near back/edges, lighter reflection toward center-front
            if y == 13 or x == wx0 or x == wx1:
                put(x, y, c("glass", 2))
            elif y in (14, 15):
                put(x, y, c("glass", 3 if x < 10 else 2))
            elif y in (16, 17):
                put(x, y, c("glass", 4 if x < 11 else 3))
            else:
                put(x, y, c("glass", 5 if x < 10 else 4))

    # Soap suds floating on the water surface & specular ripples
    suds = [
        (3, 15, c("white", 5)),
        (4, 15, c("white", 6)),
        (2, 16, c("white", 4)),
        (3, 16, c("white", 5)),
        (11, 16, c("glass", 6)),
        (12, 16, c("white", 5)),
        (13, 16, c("white", 4)),
        (3, 17, c("glass", 6)),
        (4, 17, c("glass", 5)),
        (11, 17, c("white", 6)),
        (12, 17, c("white", 5)),
        (5, 18, c("white", 5)),
        (6, 18, c("white", 6)),
        (7, 18, c("glass", 6)),
        (9, 18, c("glass", 6)),
        (10, 18, c("white", 4)),
    ]
    for sx, sy, scol in suds:
        put(sx, sy, scol)

    # Front top oval rim of the wooden washtub (curving across rows 18..21)
    # Drawn over the front edge of the water to establish clear 3/4 oval geometry
    for y in range(14, 19):
        put(0, y, c("wood", 0))
        put(15, y, c("wood", 0))
    # Left & right curving rim highlights
    put(1, 18, c("wood", 5))
    put(1, 19, c("wood", 4))
    put(2, 19, c("wood", 6))
    put(3, 19, c("wood", 5))
    put(14, 18, c("wood", 3))
    put(14, 19, c("wood", 2))
    put(13, 19, c("wood", 4))
    put(12, 19, c("wood", 3))

    # Front lip top face (row 20) and inner dark edge (row 19/20)
    for x in range(4, 12):
        put(x, 19, c("wood", 1))  # dark inner rim outline against water
        put(x, 20, c("wood", 6 if x < 9 else 5))  # bright top plane of front rim
        put(x, 21, c("wood", 1))  # bottom edge of rim lip
    put(2, 20, c("wood", 2))
    put(3, 20, c("wood", 2))
    put(12, 20, c("wood", 1))
    put(13, 20, c("wood", 1))

    # Two iron hoops wrapped around the front wooden staves
    # Upper hoop (rows 22-23) & lower hoop (rows 26-27)
    hoop_y1 = [
        21,
        21,
        22,
        22,
        22,
        22,
        22,
        22,
        22,
        22,
        22,
        22,
        22,
        22,
        21,
        21,
    ]
    for x in range(0, 16):
        hy = hoop_y1[x]
        if x == 0 or x == 15:
            put(x, hy, c("steel", 0))
        else:
            sh = (
                5
                if x in (3, 4)
                else (4 if x < 8 else (3 if x < 12 else 2))
            )
            put(x, hy, c("steel", sh))
            put(x, hy + 1, c("steel", 1))

    hoop_y2 = [
        25,
        25,
        26,
        26,
        26,
        26,
        26,
        26,
        26,
        26,
        26,
        26,
        26,
        26,
        25,
        25,
    ]
    for x in range(1, 15):
        hy = hoop_y2[x]
        if x == 1 or x == 14:
            put(x, hy, c("steel", 0))
        else:
            sh = (
                4
                if x in (3, 4)
                else (3 if x < 8 else (2 if x < 12 else 1))
            )
            put(x, hy, c("steel", sh))
            if hy + 1 <= 28:
                put(x, hy + 1, c("steel", 0))

    # Iron side carry handles on the tub (rows 15-17 at x=0 and x=15)
    put(0, 15, c("steel", 0))
    put(0, 16, c("steel", 3))
    put(0, 17, c("steel", 1))
    put(15, 15, c("steel", 0))
    put(15, 16, c("steel", 2))
    put(15, 17, c("steel", 0))

    # 3. Backward-Tilted Ribbed Washboard leaning diagonally inside the tub
    # Because it leans backward from bottom-front (x=4..12, y=17) to top-back (x=2..10, y=3),
    # each row shifts slightly left as y decreases, and its top wooden rail shows a wide top plane.

    def board_x_range(y):
        if y <= 6:
            return (2, 10)
        elif y <= 11:
            return (3, 11)
        else:
            return (4, 12)

    # Top thick cedar rail of the washboard (rows 2 to 6)
    # Row 2: back top outline
    for x in range(2, 11):
        put(x, 2, c("cedar", 0))
    # Rows 3-4: wide 3/4 top plane of the thick top rail (lit from top-left)
    for x in range(2, 11):
        if x in (2, 10):
            put(x, 3, c("cedar", 0))
            put(x, 4, c("cedar", 0))
        else:
            put(x, 3, c("cedar", 6 if x < 7 else 5))
            put(x, 4, c("cedar", 5 if x < 7 else 4))
    # Row 5: front bevel/face of the top rail
    for x in range(2, 11):
        if x in (2, 10):
            put(x, 5, c("cedar", 0))
        else:
            put(x, 5, c("cedar", 3 if x < 7 else 2))
    # Row 6: dark under-shadow beneath the thick top rail
    for x in range(2, 11):
        put(x, 6, c("cedar", 0 if x in (2, 10) else 1))

    # Slanted wooden side rails and corrugated tin face (rows 7 to 17)
    for y in range(7, 18):
        bx0, bx1 = board_x_range(y)
        # Left wooden frame stile (2px wide: outline + lit top-facing slope)
        put(bx0, y, c("cedar", 0))
        put(bx0 + 1, y, c("cedar", 5 if y < 15 else 4))
        # Right wooden frame stile (2px wide: shaded slope + dark outline)
        put(bx1 - 1, y, c("cedar", 3 if y < 15 else 2))
        put(bx1, y, c("cedar", 0))

        # Corrugated ribbed tin board between stiles (bx0+2 .. bx1-2)
        for x in range(bx0 + 2, bx1 - 1):
            if y == 17:
                # Submerged bottom edge under soapy water
                put(x, y, c("glass", 4 if x % 2 == 0 else 5))
            elif y == 16:
                # Waterline splash across lower tin ribs
                put(x, y, c("white", 5) if x in (6, 7, 10) else c("glass", 5))
            else:
                # Alternating bright horizontal tin ridges and dark troughs
                if y % 2 == 1:
                    # Ridge crest catching top-left light
                    sh = (
                        6
                        if x == bx0 + 2
                        else (5 if x < bx1 - 2 else 4)
                    )
                    put(x, y, c("steel", sh))
                else:
                    # Corrugated trough
                    sh = 2 if x < bx1 - 2 else 1
                    put(x, y, c("steel", sh))

    # 4. Yellow Soap Cake on the washboard's thick top rail AND a second yellow soap cake on the tub rim
    # Soap cake #1: perched on the thick top rail of the washboard (rows 1..4, x=5..8)
    for x in range(5, 9):
        put(x, 1, c("yellow", 0))
    put(4, 2, c("yellow", 0))
    put(5, 2, c("yellow", 5))
    put(6, 2, c("yellow", 5))
    put(7, 2, c("yellow", 4))
    put(8, 2, c("yellow", 0))

    put(4, 3, c("yellow", 0))
    put(5, 3, c("yellow", 4))
    put(6, 3, c("yellow", 3))
    put(7, 3, c("yellow", 2))
    put(8, 3, c("yellow", 0))
    for x in range(5, 8):
        put(x, 4, c("yellow", 1))

    # Soap cake #2: resting on the front-left wooden rim of the washtub (rows 18..21, x=1..4)
    put(1, 18, c("yellow", 0))
    put(2, 18, c("yellow", 0))
    put(3, 18, c("yellow", 0))
    put(0, 19, c("yellow", 0))
    put(1, 19, c("yellow", 5))
    put(2, 19, c("yellow", 4))
    put(3, 19, c("yellow", 3))
    put(4, 19, c("yellow", 0))
    put(0, 20, c("yellow", 0))
    put(1, 20, c("yellow", 3))
    put(2, 20, c("yellow", 2))
    put(3, 20, c("yellow", 1))
    put(4, 20, c("yellow", 0))
    put(1, 21, c("yellow", 0))
    put(2, 21, c("yellow", 0))
    put(3, 21, c("yellow", 0))

    # 5. Blue Stocking draped diagonally across the corrugated tin face into the water (rows 8..15)
    stocking_pixels = [
        # Cuff near upper-left of tin face
        (5, 8, c("blue", 0)),
        (6, 8, c("blue", 0)),
        (7, 8, c("blue", 0)),
        (4, 9, c("blue", 0)),
        (5, 9, c("blue", 5)),
        (6, 9, c("blue", 4)),
        (7, 9, c("blue", 1)),
        # Leg draping down-right across the ribs
        (5, 10, c("blue", 0)),
        (6, 10, c("blue", 4)),
        (7, 10, c("blue", 3)),
        (8, 10, c("blue", 0)),
        (5, 11, c("blue", 0)),
        (6, 11, c("blue", 3)),
        (7, 11, c("blue", 4)),
        (8, 11, c("blue", 2)),
        (9, 11, c("blue", 0)),
        # Heel bend & foot angling left/down toward the water
        (6, 12, c("blue", 0)),
        (7, 12, c("blue", 4)),
        (8, 12, c("blue", 3)),
        (9, 12, c("blue", 1)),
        (10, 12, c("blue", 0)),
        (6, 13, c("blue", 0)),
        (7, 13, c("blue", 3)),
        (8, 13, c("blue", 2)),
        (9, 13, c("blue", 1)),
        (10, 13, c("blue", 0)),
        # Toe dipping into the soapy water with a small white suds accent
        (7, 14, c("blue", 0)),
        (8, 14, c("blue", 2)),
        (9, 14, c("blue", 1)),
        (10, 14, c("blue", 0)),
        (8, 15, c("white", 6)),
        (9, 15, c("blue", 0)),
    ]
    for sx, sy, scol in stocking_pixels:
        put(sx, sy, scol)

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_washboard_sprite()
    out_path = os.path.join(out_dir, "fa-camp-washboard.png")
    verify_and_save(sprite, out_path)


if __name__ == "__main__":
    main()