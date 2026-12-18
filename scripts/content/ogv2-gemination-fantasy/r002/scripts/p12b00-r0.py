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
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": [
        "#604034",
        "#7e5c44",
        "#8d6b4f",
        "#9c7a5a",
        "#a98866",
        "#b89a78",
    ],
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
C = {}
for ramp_name, shades in PALETTE.items():
    C[ramp_name] = [hex_to_rgba(s) for s in shades]
    for s in shades:
        ALLOWED_RGB.add(hex_to_rgba(s)[:3])


def validate_image(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{name}: Invalid alpha {a} at ({x}, {y}). Must be 0 or"
                    " 255."
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: Color {(r, g, b)} at ({x}, {y}) is not in the"
                    " locked palette."
                )


def draw_water_bag():
    """Draws 'fa-canvas-water-bag' (16x32 px) in strict 3/4 top-down view (45 deg).

    A squat, heavy ochre canvas water bag sitting directly on the ground (no
    frame).
    Features:
    - Rounded top surface (~38% of object height, y=10..17) with upper seam and
    wooden cork stopper.
    - Bulging front face (~62% of object height, y=18..29) with stitching, tied
    cinch, and a short brass tap.
    - Soft opaque contact shadow on the ground at y=28..31.
    """
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = img.load()

    # Palette shortcuts
    SH = C["asphalt"]  # Contact shadow on ground
    BG = C["straw"]  # Ochre canvas bag body
    ST = C["cha"]  # Heavy leather/canvas seam & stitching accents
    CK = C["cedar"]  # Cork stopper in top seam
    BR = C["yellow"]  # Brass tap on front belly
    WT = C["glass"]  # Tiny water droplet on brass spout tip

    # 1. Soft opaque contact shadow under the squat bag (y=28..31)
    shadow_rows = {
        28: (1, 14, SH[1]),
        29: (1, 14, SH[0]),
        30: (2, 13, SH[0]),
        31: (4, 11, SH[1]),
    }
    for y, (x0, x1, col) in shadow_rows.items():
        for x in range(x0, x1 + 1):
            px[x, y] = col
    px[1, 29] = SH[1]
    px[14, 29] = SH[1]
    px[2, 30] = SH[1]
    px[13, 30] = SH[1]

    # 2. Squat Canvas Bag Silhouette (y=11..29)
    # y=11..17: Clearly visible rounded top plane (7 px tall)
    # y=18..29: Bulging front belly sitting flat on ground (12 px tall)
    row_bounds = {
        11: (4, 11),
        12: (3, 12),
        13: (2, 13),
        14: (2, 13),
        15: (1, 14),
        16: (1, 14),
        17: (1, 14),
        18: (1, 14),
        19: (1, 14),
        20: (1, 14),
        21: (1, 14),
        22: (1, 14),
        23: (1, 14),
        24: (1, 14),
        25: (1, 14),
        26: (1, 14),
        27: (2, 13),
        28: (2, 13),
        29: (4, 11),
    }

    # Fill outer outline with darkest shade of straw ramp (BG[0])
    for y, (x0, x1) in row_bounds.items():
        for x in range(x0, x1 + 1):
            px[x, y] = BG[0]

    # 3. Top Plane (3/4 top-down view, y=12..17)
    # Lit strongly from top-left (BG[5], BG[4]), shading right/back to BG[3], BG[2]
    top_plane = {
        12: [
            (4, BG[3]),
            (5, BG[4]),
            (6, BG[4]),
            (7, BG[4]),
            (8, BG[4]),
            (9, BG[3]),
            (10, BG[3]),
            (11, BG[2]),
        ],
        13: [
            (3, BG[4]),
            (4, BG[5]),
            (5, BG[5]),
            (6, BG[4]),
            (7, BG[4]),
            (8, BG[4]),
            (9, BG[4]),
            (10, BG[3]),
            (11, BG[3]),
            (12, BG[2]),
        ],
        14: [
            (3, BG[4]),
            (4, BG[5]),
            (5, BG[5]),
            (6, BG[5]),
            (7, BG[4]),
            (8, BG[4]),
            (9, BG[4]),
            (10, BG[4]),
            (11, BG[3]),
            (12, BG[2]),
        ],
        15: [
            (2, BG[3]),
            (3, BG[4]),
            (4, BG[5]),
            (5, BG[5]),
            (6, BG[5]),
            (7, BG[4]),
            (8, BG[4]),
            (9, BG[4]),
            (10, BG[3]),
            (11, BG[3]),
            (12, BG[2]),
            (13, BG[2]),
        ],
        16: [
            (2, BG[3]),
            (3, BG[4]),
            (4, BG[5]),
            (5, BG[5]),
            (6, BG[4]),
            (7, BG[4]),
            (8, BG[4]),
            (9, BG[3]),
            (10, BG[3]),
            (11, BG[3]),
            (12, BG[2]),
            (13, BG[1]),
        ],
        17: [
            (2, BG[2]),
            (3, BG[3]),
            (4, BG[4]),
            (5, BG[4]),
            (6, BG[4]),
            (7, BG[3]),
            (8, BG[3]),
            (9, BG[3]),
            (10, BG[2]),
            (11, BG[2]),
            (12, BG[1]),
            (13, BG[1]),
        ],
    }
    for y, cols in top_plane.items():
        for x, col in cols:
            px[x, y] = col

    # Upper canvas seam running horizontally across the top plane (y=13..14)
    # Recessed seam line with warm leather/canvas stitch highlights
    px[3, 14] = ST[3]
    px[4, 13] = ST[4]
    px[5, 13] = ST[3]
    px[10, 13] = ST[3]
    px[11, 13] = ST[2]
    px[12, 14] = ST[2]

    # Fold crease lines radiating from the upper seam on the top surface
    px[4, 15] = BG[3]
    px[11, 15] = BG[2]

    # Front rim highlight where top plane rounds over into the front face (y=17..18)
    for x in (4, 5, 6, 7):
        px[x, 17] = BG[5]
    for x in (8, 9, 10):
        px[x, 17] = BG[4]
    px[3, 16] = BG[4]
    px[11, 16] = BG[3]

    # 4. Bulging Front Face (y=18..28)
    # Shows heavy water-filled volume: bright upper-left belly bulge, deep bottom-right shadow
    front_face = {
        18: [
            (2, BG[2]),
            (3, BG[3]),
            (4, BG[4]),
            (5, BG[4]),
            (6, BG[3]),
            (7, BG[3]),
            (8, BG[3]),
            (9, BG[2]),
            (10, BG[2]),
            (11, BG[2]),
            (12, BG[1]),
            (13, BG[1]),
        ],
        19: [
            (2, BG[2]),
            (3, BG[4]),
            (4, BG[4]),
            (5, BG[5]),
            (6, BG[4]),
            (7, BG[4]),
            (8, BG[3]),
            (9, BG[3]),
            (10, BG[3]),
            (11, BG[2]),
            (12, BG[2]),
            (13, BG[1]),
        ],
        20: [
            (2, BG[3]),
            (3, BG[4]),
            (4, BG[5]),
            (5, BG[5]),
            (6, BG[4]),
            (7, BG[4]),
            (8, BG[4]),
            (9, BG[3]),
            (10, BG[3]),
            (11, BG[2]),
            (12, BG[2]),
            (13, BG[1]),
        ],
        21: [
            (2, BG[3]),
            (3, BG[4]),
            (4, BG[5]),
            (5, BG[4]),
            (6, BG[4]),
            (7, BG[4]),
            (8, BG[3]),
            (9, BG[3]),
            (10, BG[3]),
            (11, BG[2]),
            (12, BG[2]),
            (13, BG[1]),
        ],
        22: [
            (2, BG[2]),
            (3, BG[3]),
            (4, BG[4]),
            (5, BG[4]),
            (6, BG[4]),
            (7, BG[3]),
            (8, BG[3]),
            (9, BG[3]),
            (10, BG[2]),
            (11, BG[2]),
            (12, BG[1]),
            (13, BG[1]),
        ],
        23: [
            (2, BG[2]),
            (3, BG[3]),
            (4, BG[4]),
            (5, BG[4]),
            (6, BG[3]),
            (7, BG[3]),
            (8, BG[3]),
            (9, BG[2]),
            (10, BG[2]),
            (11, BG[2]),
            (12, BG[1]),
            (13, BG[1]),
        ],
        24: [
            (2, BG[2]),
            (3, BG[3]),
            (4, BG[3]),
            (5, BG[3]),
            (6, BG[3]),
            (7, BG[3]),
            (8, BG[2]),
            (9, BG[2]),
            (10, BG[2]),
            (11, BG[1]),
            (12, BG[1]),
            (13, BG[1]),
        ],
        25: [
            (2, BG[1]),
            (3, BG[2]),
            (4, BG[3]),
            (5, BG[3]),
            (6, BG[2]),
            (7, BG[2]),
            (8, BG[2]),
            (9, BG[2]),
            (10, BG[1]),
            (11, BG[1]),
            (12, BG[1]),
            (13, BG[0]),
        ],
        26: [
            (2, BG[1]),
            (3, BG[2]),
            (4, BG[2]),
            (5, BG[2]),
            (6, BG[2]),
            (7, BG[2]),
            (8, BG[1]),
            (9, BG[1]),
            (10, BG[1]),
            (11, BG[1]),
            (12, BG[0]),
            (13, BG[0]),
        ],
        27: [
            (3, BG[1]),
            (4, BG[2]),
            (5, BG[2]),
            (6, BG[1]),
            (7, BG[1]),
            (8, BG[1]),
            (9, BG[1]),
            (10, BG[1]),
            (11, BG[1]),
            (12, BG[0]),
        ],
        28: [
            (3, BG[0]),
            (4, BG[1]),
            (5, BG[1]),
            (6, BG[1]),
            (7, BG[1]),
            (8, BG[1]),
            (9, BG[1]),
            (10, BG[1]),
            (11, BG[0]),
            (12, BG[0]),
        ],
    }
    for y, cols in front_face.items():
        for x, col in cols:
            px[x, y] = col

    # Side-seam heavy stitching texture along left (x=2..3) and right (x=12..13) curves
    for y in (19, 21, 23, 25):
        px[2, y] = ST[3]
        px[12, y] = ST[2]
    # Moisture dampening / heavy bottom belly crease
    px[4, 26] = ST[3]
    px[5, 27] = ST[3]
    px[10, 27] = ST[2]
    px[11, 26] = ST[1]

    # Small tied canvas corner ears on the upper left/right shoulders (x=1, x=14 at y=13..14)
    px[1, 13] = BG[0]
    px[1, 14] = ST[4]
    px[14, 13] = BG[0]
    px[14, 14] = ST[2]

    # 5. Cork Stopper in the Upper Seam (x=6..9, y=9..14)
    # Viewed from 45 degrees above: circular top of cork visible at y=10..11,
    # short cylinder side at y=12..13, nestled into reinforced canvas collar at y=13..14.
    # Reinforced canvas collar ring around cork base
    px[5, 13] = ST[2]
    px[5, 14] = ST[4]
    px[6, 14] = ST[5]
    px[7, 14] = ST[4]
    px[8, 14] = ST[3]
    px[9, 14] = ST[2]
    px[10, 14] = ST[1]
    px[10, 13] = ST[1]

    # Cork outline (darkest shade of cedar ramp CK[0])
    px[6, 9] = CK[0]
    px[7, 9] = CK[0]
    px[8, 9] = CK[0]
    px[9, 9] = CK[0]
    px[5, 10] = CK[0]
    px[10, 10] = CK[0]
    px[5, 11] = CK[0]
    px[10, 11] = CK[0]
    px[5, 12] = CK[0]
    px[10, 12] = CK[0]
    px[6, 13] = CK[0]
    px[9, 13] = CK[0]

    # Cork top face (y=10..11)
    px[6, 10] = CK[6]
    px[7, 10] = CK[6]
    px[8, 10] = CK[5]
    px[9, 10] = CK[4]
    px[6, 11] = CK[5]
    px[7, 11] = CK[4]
    px[8, 11] = CK[4]
    px[9, 11] = CK[3]

    # Cork front cylindrical body (y=12..13)
    px[6, 12] = CK[4]
    px[7, 12] = CK[3]
    px[8, 12] = CK[2]
    px[9, 12] = CK[1]
    px[7, 13] = CK[2]
    px[8, 13] = CK[1]

    # 6. Short Brass Tap on the Bulging Front Face (x=6..9, y=20..26)
    # Cast shadow under and to the right of the tap on the canvas belly
    px[10, 23] = BG[1]
    px[10, 24] = BG[1]
    px[10, 25] = BG[0]
    px[6, 26] = BG[1]
    px[9, 26] = BG[0]

    # Brass mounting flange & spigot body outline (BR[0])
    px[7, 20] = BR[0]
    px[8, 20] = BR[0]
    px[6, 21] = BR[0]
    px[9, 21] = BR[0]
    px[6, 22] = BR[0]
    px[9, 22] = BR[0]
    px[5, 23] = BR[0]
    px[10, 23] = BR[0]
    px[6, 24] = BR[0]
    px[9, 24] = BR[0]
    px[6, 25] = BR[0]
    px[9, 25] = BR[0]

    # T-valve handle at top of tap (y=21)
    px[7, 21] = BR[5]  # Bright specular highlight on brass handle
    px[8, 21] = BR[3]

    # Valve stem & collar plate (y=22)
    px[7, 22] = BR[3]
    px[8, 22] = BR[2]

    # Protruding horizontal barrel of brass tap (y=23..24)
    px[6, 23] = BR[3]
    px[7, 23] = BR[5]  # Specular glare on upper-left of barrel
    px[8, 23] = BR[4]
    px[9, 23] = BR[2]

    px[7, 24] = BR[4]
    px[8, 24] = BR[2]

    # Downward-curved spout nozzle (y=25..26)
    px[7, 25] = BR[3]
    px[8, 25] = BR[1]
    # Hanging water droplet at nozzle tip (y=26)
    px[7, 26] = WT[6]
    px[8, 26] = WT[4]

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-canvas-water-bag": draw_water_bag(),
    }

    for sprite_id, img in sprites.items():
        if img.size != (16, 32):
            raise ValueError(f"{sprite_id}: Expected 16x32, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()