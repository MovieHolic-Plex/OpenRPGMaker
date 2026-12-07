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
for ramp in PALETTE.values():
    for c in ramp:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def validate_and_save(img, path):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    img.save(path, "PNG")


def draw_pottery_nest():
    # Wide shallow bowl seen from above:
    # - 10-row large oval mouth (y=1..10) showing turquoise glazed inside
    # - Concentric nested terracotta rims + turquoise centers inside the mouth
    # - Only a thin curved terracotta/glaze front band below the oval mouth (y=11..13)
    # - Contact shadow at y=14
    B = [hex_to_rgba(c) for c in PALETTE["brick"]]
    T = [hex_to_rgba(c) for c in PALETTE["teal"]]
    S = hex_to_rgba(PALETTE["pavement"][0])
    _ = (0, 0, 0, 0)

    B0, B1, B2, B3, B4, B5, B6 = B[0], B[1], B[2], B[3], B[4], B[5], B[6]
    T0, T1, T2, T3, T4, T5 = T[0], T[1], T[2], T[3], T[4], T[5]

    grid = [
        # y=0: transparent top margin
        [_, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _],
        # y=1: top arch of outer bowl mouth (top-left lit terracotta lip)
        [_, _, _, _, B0, B5, B6, B6, B5, B5, B4, B0, _, _, _, _],
        # y=2: outer bowl rim widens, turquoise interior visible inside
        [_, _, B0, B5, B6, T1, T1, T2, T2, T3, T2, B4, B3, B0, _, _],
        # y=3: second nested bowl top terracotta rim inside outer turquoise glaze
        [_, B0, B6, T1, T2, B1, B5, B6, B5, B4, B1, T3, T3, B3, B0, _],
        # y=4: second bowl turquoise glaze + third nested bowl top terracotta rim
        [_, B0, B5, T2, B5, T1, T2, B5, B4, T2, T3, B4, T4, B3, B0, _],
        # y=5: innermost bowl turquoise center (with specular highlight T5)
        [_, B0, B5, T2, B5, T2, B5, T4, T5, B3, T3, B3, T4, B2, B0, _],
        # y=6: innermost bowl bottom terracotta rim inside second bowl's turquoise pool
        [_, B0, B4, T3, B4, T2, B2, B4, B3, B1, T4, B3, T3, B2, B0, _],
        # y=7: second bowl bottom terracotta rim + turquoise glaze
        [_, B0, B4, T3, T3, B2, B4, B4, B3, B2, B1, T3, T2, B2, B0, _],
        # y=8: lower turquoise pool of the main wide bowl
        [_, B0, B3, B4, T3, T4, T4, T4, T3, T3, T2, T2, B3, B1, B0, _],
        # y=9: front inner lip of the main wide bowl mouth
        [_, _, B0, B4, B5, B5, T4, T3, T3, T2, B4, B3, B2, B0, _, _],
        # y=10: front rim edge closing the 10-row oval mouth
        [_, _, B0, B2, B4, B5, B5, B4, B4, B3, B3, B2, B1, B0, _, _],
        # y=11: thin front band row 1 - decorative turquoise glaze stripe on belly
        [_, _, _, B0, T1, T3, T4, T4, T3, T2, T1, T0, B0, _, _, _],
        # y=12: thin front band row 2 - terracotta lower belly curve
        [_, _, _, _, B0, B3, B4, B4, B3, B2, B1, B0, _, _, _, _],
        # y=13: terracotta foot ring + contact shadow start
        [_, _, _, _, S, B0, B0, B1, B1, B0, B0, S, _, _, _, _],
        # y=14: soft opaque contact shadow
        [_, _, _, _, _, S, S, S, S, S, S, _, _, _, _, _],
        # y=15: transparent bottom margin
        [_, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _],
    ]

    img = Image.new("RGBA", (16, 16))
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = grid[y][x]
    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_pottery_nest()
    validate_and_save(sprite, os.path.join(out_dir, "fa-pottery-nest.png"))


if __name__ == "__main__":
    main()