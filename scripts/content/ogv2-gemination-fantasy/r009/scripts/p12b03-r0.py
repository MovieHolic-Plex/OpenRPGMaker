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


def get_color(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def validate_image(img):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_ptarmigan_snow_hollow():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    # Palette mappings:
    # Bird (warm white plumage): white ramp
    W0 = get_color("white", 0)  # darkest outline for bird
    W1 = get_color("white", 2)  # deeper plumage shadow
    W2 = get_color("white", 4)  # soft plumage shadow
    W3 = get_color("white", 5)  # mid plumage
    W4 = get_color("white", 6)  # bright sunlit highlight

    # Snow mound (cool white snow): coolwhite ramp
    CW0 = get_color("coolwhite", 0)  # snow outline / deep shadow
    CW1 = get_color("coolwhite", 1)  # shaded front face of snow mound
    CW2 = get_color("coolwhite", 2)  # mid snow front lip
    CW3 = get_color("coolwhite", 3)  # upper snow slope
    CW4 = get_color("coolwhite", 4)  # top plane snow
    CW5 = get_color("coolwhite", 5)  # bright top-left snow drift highlight

    # Blue hollow & tracks stamped into snow: blue & tile ramps
    B1 = get_color("blue", 1)  # deepest hollow crevice & stamped track center
    B2 = get_color("blue", 2)  # deep blue hollow shadow & track toes
    B3 = get_color("blue", 3)  # mid blue inner hollow wall
    B4 = get_color("blue", 4)  # lighter blue rim of hollow
    B5 = get_color("blue", 5)  # icy blue inner highlight

    # Contact shadow under mound: tile[0] / tile[1]
    SH0 = get_color("tile", 0)
    SH1 = get_color("tile", 1)

    # Bird eye and tiny beak: ink[0] and kuro[3]
    EYE = get_color("ink", 0)
    BEAK = get_color("kuro", 2)

    T = (0, 0, 0, 0)

    # 16x16 pixel grid layout:
    # Asymmetric plump white ptarmigan nestled inside a blue-shaded snow hollow,
    # facing left with small head (x=3..6, y=2..5), black eye at (4,3), tiny beak at (2,4),
    # plump round body (x=4..11, y=4..9), tail tilted up-right (x=11..13, y=4..6).
    # Surrounding low oval mound of wind-packed snow (x=1..14, y=4..14) with
    # blue hollow opening around the bird and 3 splayed bird tracks stamped on the front lip.
    grid = [
        # y=0: transparent top margin
        [T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T],
        # y=1: top of ptarmigan head outline (facing left, asymmetric)
        [T, T, T, W0, W0, W0, T, T, T, T, T, T, T, T, T, T],
        # y=2: head crown sunlit top-left + back of snow mound creeping in behind
        [T, T, W0, W4, W4, W3, W0, CW0, CW0, CW0, CW0, T, T, T, T, T],
        # y=3: head with single black eye dot (4,3), back sloping right, snow drift behind
        [T, T, W0, W4, EYE, W4, W3, W0, CW5, CW5, CW4, CW0, CW0, T, T, T],
        # y=4: tiny beak sticking out left at (2,4), plump breast & back, tail tip on right
        [T, CW0, BEAK, W4, W4, W4, W4, W4, W3, W3, W0, W4, W0, CW0, T, T],
        # y=5: snow mound left rim, blue hollow tucked behind neck, plump white wing/body, tail
        [CW0, CW5, B4, W0, W4, W4, W4, W4, W4, W3, W2, W3, W1, CW4, CW0, T],
        # y=6: snow mound top-left plane, blue hollow pocket, plump rounded belly & folded wing
        [CW0, CW5, CW4, B3, W3, W4, W4, W3, W3, W2, W1, W1, B3, CW3, CW0, T],
        # y=7: deep blue hollow opening visible around/under the plump bird body
        [CW0, CW4, B4, B2, W0, W2, W3, W2, W1, W1, W0, B1, B2, CW3, CW0, T],
        # y=8: front of blue snow hollow cradling the bird's lower belly
        [CW0, CW4, B3, B1, B2, W0, W0, W0, W0, B1, B1, B2, B4, CW2, CW0, T],
        # y=9: lower blue hollow lip curving open toward viewer
        [CW0, CW3, CW4, B3, B2, B1, B2, B2, B3, B3, B4, CW3, CW2, CW1, CW0, T],
        # y=10: front snow lip with 3 splayed ptarmigan tracks (left, center-low, right)
        [CW0, CW3, B2, CW3, B2, CW4, CW3, B4, CW3, CW3, B2, CW2, B2, CW1, CW0, T],
        # y=11: splayed toes & heels of tracks stamped into the sloped front snow face
        [CW0, CW2, B3, B1, CW3, CW2, B2, CW2, B2, CW2, CW2, B1, B3, CW1, CW0, T],
        # y=12: middle track base & shaded lower front wall of wind-packed snow mound
        [T, CW0, CW2, CW2, CW2, CW2, CW1, B1, CW1, CW1, CW1, CW1, CW1, CW0, T, T],
        # y=13: bottom edge of snow mound + soft dark contact shadow underneath
        [T, SH1, CW0, CW0, CW1, CW1, CW1, CW1, CW1, CW0, CW0, CW0, CW0, SH0, T, T],
        # y=14: ground contact shadow at bottom-right
        [T, T, T, SH1, CW0, CW0, CW0, CW0, CW0, SH0, SH0, SH1, T, T, T, T],
        # y=15: transparent bottom margin
        [T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T],
    ]

    for y in range(16):
        for x in range(16):
            px[x, y] = grid[y][x]

    return img


def main():
    if len(sys.argv) < 2:
        out_dir = "."
    else:
        out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_ptarmigan_snow_hollow()
    validate_image(sprite)
    sprite.save(os.path.join(out_dir, "fa-ptarmigan-snow-hollow.png"))


if __name__ == "__main__":
    main()