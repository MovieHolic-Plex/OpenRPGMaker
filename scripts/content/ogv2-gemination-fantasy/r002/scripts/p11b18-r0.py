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
        ALLOWED_RGB.add(hex_to_rgba(c)[:3])


def draw_ritual_whisk():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    N = RAMP["navy"]  # Folded indigo silk (0..5)
    G = RAMP["green"]  # Jade handle (0..5)
    Y = RAMP["yellow"]  # Gold ferrule collar (0..5)
    W = RAMP["white"]  # Horsehair tail (0..6)
    INK = RAMP["ink"]  # Soft contact shadow under silk (0..2)

    # 1. Soft contact shadow around bottom/right edges of the folded indigo silk
    for x in range(2, 15):
        px[x, 15] = INK[0]
    for y in range(3, 15):
        px[15, y] = INK[0]
    px[1, 14] = INK[0]
    px[14, 2] = INK[0]

    # 2. Folded indigo silk pad (3/4 top-down perspective)
    # Top plane: y = 1..10, x = 1..14
    # Near folded front faces: y = 11..14, x = 1..14 (2 layers of folded silk depth)
    for y in range(1, 15):
        for x in range(1, 15):
            # Outline of the silk cushion
            if y == 1 or y == 14 or x == 1 or x == 14:
                px[x, y] = N[0]
            elif y == 2:
                # Top-left highlight along upper edge of silk
                px[x, y] = N[5] if x < 10 else N[4]
            elif y < 10:
                # Main top surface of folded silk with subtle diagonal fold crease
                if x == 2:
                    px[x, y] = N[4]
                elif x + y == 11:
                    px[x, y] = N[2]  # subtle inner fold crease
                elif x + y == 12:
                    px[x, y] = N[4]  # highlight ridge next to crease
                elif x > 11 or y > 8:
                    px[x, y] = N[2]
                else:
                    px[x, y] = N[3]
            elif y == 10:
                # Front lip ridge of top silk layer (bright catch-light)
                px[x, y] = N[4] if x < 11 else N[3]
            elif y == 11:
                # Upper fold front face (shaded)
                px[x, y] = N[2] if x < 10 else N[1]
            elif y == 12:
                # Deep crease between upper and lower silk folds
                px[x, y] = N[0] if x > 5 else N[1]
            elif y == 13:
                # Lower fold front face
                px[x, y] = N[2] if x < 8 else N[1]

    # Trim corners of silk slightly for a natural folded cloth silhouette
    px[1, 1] = (0, 0, 0, 0)
    px[14, 1] = (0, 0, 0, 0)
    px[1, 14] = (0, 0, 0, 0)
    px[14, 14] = INK[0]
    px[2, 1] = N[0]
    px[1, 2] = N[0]
    px[13, 1] = N[0]
    px[14, 2] = N[0]
    px[1, 13] = N[0]
    px[2, 14] = N[0]

    # 3. Contact shadow cast by the whisk onto the indigo silk
    shadow_coords = [
        (2, 5),
        (3, 6),
        (4, 7),
        (5, 8),
        (6, 9),
        (7, 10),
        (6, 11),
        (7, 12),
    ]
    for sx, sy in shadow_coords:
        px[sx, sy] = N[0]

    # 4. Long Jade Handle at the back-left (diagonal from (2,2) down to (7,7))
    # Clearly separated green jade cylinder with top-left specularity and dark green outline
    jade_pixels = {
        # Pommel cap at top-left
        (2, 2): G[0],
        (3, 2): G[0],
        (4, 2): G[0],
        (2, 3): G[0],
        (3, 3): G[5],
        (4, 3): G[3],
        (5, 3): G[0],
        # Shaft body extending down-right
        (2, 4): G[0],
        (3, 4): G[3],
        (4, 4): G[5],
        (5, 4): G[3],
        (6, 4): G[0],
        (3, 5): G[0],
        (4, 5): G[2],
        (5, 5): G[4],
        (6, 5): G[2],
        (7, 5): G[0],
        (4, 6): G[0],
        (5, 6): G[1],
        (6, 6): G[4],
        (7, 6): G[2],
        (5, 7): G[0],
        (6, 7): G[1],
    }
    for (jx, jy), col in jade_pixels.items():
        px[jx, jy] = col

    # 5. Gold Ferrule / Ritual Collar separating jade handle and horsehair fan
    ferrule_pixels = {
        (8, 5): Y[0],
        (7, 6): Y[5],
        (8, 6): Y[3],
        (9, 6): Y[0],
        (6, 7): Y[4],
        (7, 7): Y[3],
        (8, 7): Y[1],
        (6, 8): Y[0],
        (7, 8): Y[0],
    }
    for (fx, fy), col in ferrule_pixels.items():
        px[fx, fy] = col

    # 6. White Horsehair Fan spilling diagonally across the silk and over the near fold
    # Wide fan spanning from (7,6)..(14,15) with distinct hair strands and 3/4 thickness
    hair_pixels = {
        # Root emerging from ferrule
        (9, 6): W[0],
        (10, 6): W[0],
        (8, 7): W[5],
        (9, 7): W[6],
        (10, 7): W[4],
        (11, 7): W[2],
        (12, 7): W[0],
        # Upper-mid fan widening out
        (7, 8): W[3],
        (8, 8): W[6],
        (9, 8): W[5],
        (10, 8): W[6],
        (11, 8): W[4],
        (12, 8): W[3],
        (13, 8): W[0],
        # Mid fan body with silky strand grooves
        (7, 9): W[0],
        (8, 9): W[4],
        (9, 9): W[6],
        (10, 9): W[3],
        (11, 9): W[6],
        (12, 9): W[5],
        (13, 9): W[2],
        (14, 9): W[0],
        # Crossing the front fold ridge (y=10)
        (7, 10): W[0],
        (8, 10): W[5],
        (9, 10): W[4],
        (10, 10): W[6],
        (11, 10): W[3],
        (12, 10): W[6],
        (13, 10): W[4],
        (14, 10): W[1],
        # Spilling down over the near fold (y=11..14)
        (7, 11): W[0],
        (8, 11): W[3],
        (9, 11): W[6],
        (10, 11): W[5],
        (11, 11): W[6],
        (12, 11): W[2],
        (13, 11): W[5],
        (14, 11): W[2],
        (15, 11): W[0],
        (8, 12): W[0],
        (9, 12): W[4],
        (10, 12): W[6],
        (11, 12): W[3],
        (12, 12): W[5],
        (13, 12): W[4],
        (14, 12): W[1],
        (15, 12): W[0],
        (8, 13): W[0],
        (9, 13): W[2],
        (10, 13): W[5],
        (11, 13): W[4],
        (12, 13): W[2],
        (13, 13): W[5],
        (14, 13): W[3],
        (15, 13): W[0],
        # Feathered horsehair tips draping past the bottom-right fold edge
        (9, 14): W[0],
        (10, 14): W[3],
        (11, 14): W[1],
        (12, 14): W[4],
        (13, 14): W[2],
        (14, 14): W[0],
        (10, 15): W[0],
        (12, 15): W[0],
        (13, 15): W[0],
    }
    for (hx, hy), col in hair_pixels.items():
        px[hx, hy] = col

    return img


def verify_image(img, name):
    w, h = img.size
    if (w, h) != (16, 16):
        raise ValueError(f"{name}: expected 16x16, got {w}x{h}")
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{name}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-ritual-whisk": draw_ritual_whisk(),
    }

    for sprite_id, img in sprites.items():
        verify_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()