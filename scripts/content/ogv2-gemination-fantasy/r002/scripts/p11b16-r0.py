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


VALID_RGB = set()
for ramp in PALETTE.values():
    for c in ramp:
        VALID_RGB.add(hex_to_rgba(c)[:3])


def draw_fortune_stick_pot():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    # Materials
    K = [hex_to_rgba(c) for c in PALETTE["kuro"]]  # Black lacquer pot
    Y = [hex_to_rgba(c) for c in PALETTE["yellow"]]  # Ochre bamboo lots & gold trim
    R = [hex_to_rgba(c) for c in PALETTE["red"]]  # Red-dipped ends & red lacquer interior
    P = [hex_to_rgba(c) for c in PALETTE["pavement"]]  # Soft contact shadow

    # Row-by-row pixel grid (16x16)
    # 1. Fanned bamboo sticks (y=0..7) fanning out left, center-left, center, center-right, right
    # 2. Elliptical mouth of the pot seen in 3/4 view (y=4..8)
    # 3. Black lacquer cylindrical body with top-left specular sheen and bottom-right shading (y=7..14)
    # 4. Opaque contact shadow at base (y=14..15)

    grid = {
        # y = 0: Topmost red-dipped stick tips (center fan)
        (5, 0): R[0],
        (6, 0): R[4],
        (8, 0): R[3],
        (9, 0): R[0],
        (11, 0): R[0],
        # y = 1: Outer fanned red tips + upper red/ochre stick shafts
        (2, 1): R[0],
        (3, 1): R[4],
        (5, 1): R[3],
        (6, 1): Y[5],
        (8, 1): R[2],
        (9, 1): Y[4],
        (11, 1): R[3],
        (12, 1): R[0],
        (13, 1): R[2],
        (14, 1): R[0],
        # y = 2: Fanned bamboo shafts descending toward pot mouth
        (2, 2): R[2],
        (3, 2): Y[4],
        (4, 2): R[0],
        (5, 2): Y[4],
        (6, 2): Y[3],
        (7, 2): R[3],
        (8, 2): Y[4],
        (9, 2): Y[2],
        (10, 2): R[2],
        (11, 2): Y[4],
        (12, 2): R[2],
        (13, 2): Y[3],
        (14, 2): Y[0],
        # y = 3: Dense bundle converging into the open mouth
        (2, 3): Y[0],
        (3, 3): Y[3],
        (4, 3): R[3],
        (5, 3): Y[5],
        (6, 3): Y[2],
        (7, 3): Y[4],
        (8, 3): Y[3],
        (9, 3): Y[1],
        (10, 3): Y[3],
        (11, 3): Y[2],
        (12, 3): Y[3],
        (13, 3): Y[1],
        # y = 4: Back lip of the round pot mouth ellipse + sticks passing in front
        (3, 4): K[2],
        (4, 4): Y[4],
        (5, 4): Y[3],
        (6, 4): Y[1],
        (7, 4): Y[4],
        (8, 4): Y[2],
        (9, 4): Y[3],
        (10, 4): Y[1],
        (11, 4): Y[2],
        (12, 4): K[1],
        # y = 5: Left/right edges of elliptical mouth + dark red lacquer interior & stick bases
        (2, 5): K[2],
        (3, 5): K[4],
        (4, 5): R[1],
        (5, 5): Y[4],
        (6, 5): Y[2],
        (7, 5): Y[3],
        (8, 5): Y[1],
        (9, 5): Y[3],
        (10, 5): Y[2],
        (11, 5): R[0],
        (12, 5): K[2],
        (13, 5): K[0],
        # y = 6: Lower cavity of the elliptical mouth + lower stick stems
        (2, 6): K[1],
        (3, 6): K[5],
        (4, 6): R[1],
        (5, 6): Y[3],
        (6, 6): Y[1],
        (7, 6): R[0],
        (8, 6): Y[3],
        (9, 6): Y[1],
        (10, 6): R[0],
        (11, 6): R[1],
        (12, 6): K[3],
        (13, 6): K[0],
        # y = 7: Front lip of the elliptical mouth (highlighted on top-left, shaded on right)
        (2, 7): K[0],
        (3, 7): K[3],
        (4, 7): K[5],
        (5, 7): K[6],
        (6, 7): K[5],
        (7, 7): K[4],
        (8, 7): K[4],
        (9, 7): K[3],
        (10, 7): K[3],
        (11, 7): K[2],
        (12, 7): K[1],
        (13, 7): K[0],
        # y = 8: Upper lacquer neck just below the front rim
        (2, 8): K[0],
        (3, 8): K[3],
        (4, 8): K[4],
        (5, 8): K[2],
        (6, 8): K[2],
        (7, 8): K[2],
        (8, 8): K[1],
        (9, 8): K[1],
        (10, 8): K[1],
        (11, 8): K[1],
        (12, 8): K[0],
        (13, 8): K[0],
        # y = 9: Cylindrical lacquer body with vertical specular highlight on left (x=4..5)
        (2, 9): K[0],
        (3, 9): K[2],
        (4, 9): K[5],
        (5, 9): K[3],
        (6, 9): K[2],
        (7, 9): K[2],
        (8, 9): K[2],
        (9, 9): K[1],
        (10, 9): K[1],
        (11, 9): K[1],
        (12, 9): K[0],
        (13, 9): K[0],
        # y = 10: Cylindrical lacquer body (subtle warm gold-lacquer accent band/mark at center-left)
        (2, 10): K[0],
        (3, 10): K[2],
        (4, 10): K[5],
        (5, 10): K[3],
        (6, 10): R[2],
        (7, 10): Y[3],
        (8, 10): R[1],
        (9, 10): K[1],
        (10, 10): K[1],
        (11, 10): K[1],
        (12, 10): K[0],
        (13, 10): K[0],
        # y = 11: Mid-lower lacquer body with glossy specular highlight
        (2, 11): K[0],
        (3, 11): K[2],
        (4, 11): K[4],
        (5, 11): K[3],
        (6, 11): R[1],
        (7, 11): R[2],
        (8, 11): R[0],
        (9, 11): K[1],
        (10, 11): K[1],
        (11, 11): K[1],
        (12, 11): K[0],
        (13, 11): K[0],
        # y = 12: Lower lacquer body shading toward base
        (2, 12): K[0],
        (3, 12): K[2],
        (4, 12): K[4],
        (5, 12): K[3],
        (6, 12): K[2],
        (7, 12): K[2],
        (8, 12): K[1],
        (9, 12): K[1],
        (10, 12): K[1],
        (11, 12): K[0],
        (12, 12): K[0],
        (13, 12): K[0],
        # y = 13: Rounded bottom taper of the cylinder
        (3, 13): K[0],
        (4, 13): K[2],
        (5, 13): K[3],
        (6, 13): K[2],
        (7, 13): K[1],
        (8, 13): K[1],
        (9, 13): K[1],
        (10, 13): K[0],
        (11, 13): K[0],
        (12, 13): K[0],
        (13, 13): P[0],
        # y = 14: Bottom outline of the pot + contact shadow spreading right/below
        (3, 14): P[1],
        (4, 14): K[0],
        (5, 14): K[0],
        (6, 14): K[0],
        (7, 14): K[0],
        (8, 14): K[0],
        (9, 14): K[0],
        (10, 14): K[0],
        (11, 14): K[0],
        (12, 14): P[0],
        (13, 14): P[1],
        # y = 15: Soft opaque contact shadow under the base
        (4, 15): P[1],
        (5, 15): P[0],
        (6, 15): P[0],
        (7, 15): P[0],
        (8, 15): P[0],
        (9, 15): P[0],
        (10, 15): P[0],
        (11, 15): P[0],
        (12, 15): P[1],
    }

    for (x, y), color in grid.items():
        px[x, y] = color

    return img


def validate_sprite(img, name):
    if img.size != (16, 16):
        raise ValueError(f"{name}: size must be 16x16, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x},{y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fortune-stick-pot": draw_fortune_stick_pot(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()