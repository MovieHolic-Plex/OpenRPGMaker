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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = set()
RAMP = {}
for name, colors in PALETTE.items():
    RAMP[name] = [hex_to_rgba(c) for c in colors]
    for c in colors:
        rgba = hex_to_rgba(c)
        ALLOWED_RGB.add(rgba[:3])


def draw_ore_splitter_wedges():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    c = RAMP["concrete"]  # 0..6 (gray granite ramp)
    t = RAMP["tile"]  # 0..6 (bright cold steel ramp for high contrast)
    w = RAMP["coolwhite"]  # 0..5 (bright steel glare on mushroom heads)
    p = RAMP["pavement"]  # 0..6 (contact shadow / crack depth)

    # Row-by-row explicit 16x16 pixel map.
    # Granite top plane spans 6 rows (y=3..8), front face spans 6 rows (y=9..14).
    # Three bright steel wedges stand in a straight horizontal split line across y=6,
    # protruding up to y=1..5 with 3px-wide flattened mushroom heads and 1-2px shanks.
    T = None
    grid = [
        # y=0: transparent top margin
        [T, T, T, T, T, T, T, T, T, T, T, T, T, T, T, T],
        # y=1: top outline of the 3 mushroomed wedge heads (x=2..4, 6..8, 10..12)
        [
            T,
            T,
            t[0],
            t[0],
            t[0],
            T,
            t[0],
            t[0],
            t[0],
            T,
            t[0],
            t[0],
            t[0],
            T,
            T,
            T,
        ],
        # y=2: flattened bright mushroom tops (3px wide each, strong top-left highlight)
        [
            T,
            t[0],
            w[5],
            t[6],
            t[4],
            t[0],
            w[5],
            t[6],
            t[4],
            t[0],
            w[5],
            t[6],
            t[4],
            t[0],
            T,
            T,
        ],
        # y=3: beveled mushroom lower lip sitting above the granite block back edge
        [
            T,
            c[0],
            t[5],
            t[4],
            t[2],
            c[0],
            t[5],
            t[4],
            t[2],
            c[0],
            t[5],
            t[4],
            t[2],
            c[0],
            T,
            T,
        ],
        # y=4: granite top plane row 1 (lit top-left) + steel wedge shanks narrowing to 2px
        [
            c[0],
            c[5],
            t[0],
            t[6],
            t[3],
            t[0],
            t[0],
            t[6],
            t[3],
            t[0],
            t[0],
            t[6],
            t[3],
            c[3],
            c[0],
            T,
        ],
        # y=5: granite top plane row 2 + wedge shanks entering the split
        [
            c[0],
            c[5],
            c[4],
            t[5],
            t[2],
            c[4],
            c[3],
            t[5],
            t[2],
            c[4],
            c[3],
            t[5],
            t[2],
            c[3],
            c[0],
            T,
        ],
        # y=6: granite top plane row 3 — the straight horizontal split across the top with wedge tips Bite-in
        [
            c[0],
            c[0],
            p[0],
            t[4],
            p[0],
            p[0],
            c[0],
            t[4],
            p[0],
            p[0],
            c[0],
            t[4],
            p[0],
            c[0],
            c[0],
            T,
        ],
        # y=7: granite top plane row 4 (front half of top surface, bright chipped lip below crack)
        [
            c[0],
            c[5],
            c[5],
            c[6],
            c[4],
            c[4],
            c[5],
            c[6],
            c[4],
            c[4],
            c[4],
            c[5],
            c[4],
            c[3],
            c[0],
            T,
        ],
        # y=8: granite top plane row 5 (front bevel highlight before vertical drop, crack at x=7)
        [
            c[0],
            c[6],
            c[6],
            c[5],
            c[5],
            c[5],
            c[6],
            p[0],
            c[4],
            c[5],
            c[5],
            c[4],
            c[4],
            c[3],
            c[0],
            T,
        ],
        # y=9: granite front face row 1 (upper front face with dark split crack descending from center wedge)
        [
            c[0],
            c[4],
            c[3],
            c[3],
            c[4],
            c[3],
            c[4],
            p[0],
            c[2],
            c[3],
            c[2],
            c[3],
            c[2],
            c[1],
            c[0],
            p[0],
        ],
        # y=10: granite front face row 2 (granular speckle + crack stepping cleanly down)
        [
            c[0],
            c[3],
            c[4],
            c[2],
            c[3],
            c[3],
            c[4],
            p[0],
            c[1],
            c[2],
            c[3],
            c[2],
            c[1],
            c[1],
            c[0],
            p[0],
        ],
        # y=11: granite front face row 3 (crack shifts 1px right as a natural fracture line)
        [
            c[0],
            c[3],
            c[2],
            c[3],
            c[2],
            c[2],
            c[3],
            c[1],
            p[0],
            c[3],
            c[2],
            c[1],
            c[2],
            c[1],
            c[0],
            p[0],
        ],
        # y=12: granite front face row 4 (darker lower shading + fracture continuing)
        [
            c[0],
            c[2],
            c[2],
            c[1],
            c[2],
            c[2],
            c[1],
            c[3],
            p[0],
            c[1],
            c[2],
            c[1],
            c[1],
            c[1],
            c[0],
            p[0],
        ],
        # y=13: granite front face row 5 (deep base shadow + crack reaching bottom edge)
        [
            T,
            c[0],
            c[1],
            c[2],
            c[1],
            c[1],
            c[2],
            c[1],
            p[0],
            c[1],
            c[1],
            c[1],
            c[1],
            c[0],
            p[0],
            T,
        ],
        # y=14: granite bottom outline + contact shadow on right
        [
            T,
            T,
            c[0],
            c[0],
            c[0],
            c[0],
            c[0],
            p[0],
            p[0],
            c[0],
            c[0],
            c[0],
            c[0],
            p[0],
            T,
            T,
        ],
        # y=15: soft opaque ground contact shadow under the granite block
        [
            T,
            T,
            T,
            p[0],
            p[0],
            p[0],
            p[0],
            p[0],
            p[0],
            p[0],
            p[0],
            p[0],
            p[0],
            T,
            T,
            T,
        ],
    ]

    for y in range(16):
        for x in range(16):
            val = grid[y][x]
            if val is not None:
                px[x, y] = val

    return img


def validate_image(img, name):
    if img.size != (16, 16):
        raise ValueError(f"{name}: size must be (16, 16), got {img.size}")
    px = img.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{name}: invalid alpha {a} at ({x}, {y}); must be 0 or 255"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: color {(r, g, b)} at ({x}, {y}) is not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError(
            "Output directory must be provided as sys.argv[1]"
        )
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-ore-splitter-wedges": draw_ore_splitter_wedges(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()