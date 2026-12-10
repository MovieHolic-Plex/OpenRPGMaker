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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


VALID_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for ramp in PALETTE.values()
    for h in ramp
}


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_temple_robe_roll():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    R = [hex_to_rgba(c) for c in PALETTE["red"]]
    Y = [hex_to_rgba(c) for c in PALETTE["yellow"]]
    W = [hex_to_rgba(c) for c in PALETTE["wood"]]
    S = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    tokens = {
        "..": None,
        "R0": R[0], "R1": R[1], "R2": R[2], "R3": R[3], "R4": R[4], "R5": R[5],
        "Y0": Y[0], "Y1": Y[1], "Y2": Y[2], "Y3": Y[3], "Y4": Y[4], "Y5": Y[5],
        "W0": W[0], "W1": W[1], "W2": W[2], "W3": W[3], "W4": W[4], "W5": W[5], "W6": W[6],
        "S0": S[0], "S1": S[1],
    }

    # 32x16 grid: Tightly rolled crimson ceremonial sash resting on a low temple stand
    # with upturned scroll wings, spiral fabric roll end-cap on left, woven gold bands,
    # and a gold-embroidered ceremonial sash flap hanging down the front with 4 gold tassels.
    grid = [
        # 0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16  17  18  19  20  21  22  23  24  25  26  27  28  29  30  31
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=0
        ".. .. .. .. .. .. R0 R0 R0 R0 R0 Y0 R0 R0 Y0 R0 R0 R0 R0 R0 Y0 R0 R0 R0 Y0 R0 .. .. .. .. .. ..",  # y=1
        ".. .. .. .. .. R0 R4 R5 R4 R2 R4 Y4 R3 R0 Y4 R4 R4 Y4 R4 R3 Y3 R0 R2 R3 Y3 R3 R0 .. .. .. .. ..",  # y=2
        ".. .. .. .. .. R0 R5 Y5 Y4 R1 R5 Y5 R4 R0 Y5 R5 Y5 Y4 Y5 R4 Y4 R0 R3 R4 Y4 R3 R0 .. .. .. .. ..",  # y=3
        ".. .. .. .. .. R0 R4 R0 Y3 R1 R4 Y4 R3 R0 Y4 R4 R4 Y5 R4 R3 Y3 R0 R2 R3 Y3 R2 R0 .. .. .. .. ..",  # y=4
        ".. .. .. .. .. R0 R3 Y3 R2 R1 R3 Y3 R2 R0 Y4 R3 Y4 R3 Y3 R3 Y3 R0 R1 R2 Y2 R2 R0 .. .. .. .. ..",  # y=5
        ".. .. W0 W0 W0 R0 R2 R1 R2 R1 R2 Y2 R1 R0 Y4 R3 R3 Y5 R2 R2 Y3 R0 R1 R1 Y1 R1 R0 W0 W0 W0 .. ..",  # y=6
        ".. .. W0 W6 W4 R0 R1 R2 R1 R1 R1 Y1 R1 R0 Y3 Y4 Y5 R2 Y4 Y3 Y2 R0 R0 R1 Y1 R1 R0 W3 W4 W0 .. ..",  # y=7
        ".. .. W0 W5 W4 W2 R0 R0 R0 R0 R0 R0 R0 R0 Y3 R2 Y4 Y5 Y3 R2 Y2 R0 R0 R0 R0 R0 W1 W3 W2 W0 .. ..",  # y=8
        ".. .. W0 W4 W5 W4 W3 W2 W2 W2 W2 W2 W1 R0 Y3 Y3 R2 Y4 R1 Y2 Y2 R0 W1 W2 W2 W3 W3 W3 W2 W0 .. ..",  # y=9
        ".. .. .. W0 W6 W6 W5 W5 W5 W5 W4 W4 W2 R0 Y2 R2 R1 Y3 R1 R1 Y2 R0 W1 W4 W4 W4 W3 W3 W0 .. .. ..",  # y=10
        ".. .. .. W0 W3 W4 W3 W3 W2 W3 W2 W2 W1 Y0 Y4 Y5 Y4 Y5 Y4 Y3 Y3 Y0 W1 W2 W2 W3 W2 W1 W0 .. .. ..",  # y=11
        ".. .. .. W0 W0 W3 W2 W0 W0 W0 W0 W0 W0 Y0 Y2 Y3 Y2 Y3 Y2 Y2 Y1 Y0 W0 W0 W0 W2 W1 W0 W0 .. .. ..",  # y=12
        ".. .. .. .. W0 W3 W2 W0 S1 S0 S0 S0 S0 Y0 Y4 Y0 Y5 Y0 Y4 Y0 Y3 Y0 S0 S1 W0 W2 W1 W0 .. .. .. ..",  # y=13
        ".. .. .. S1 W0 W0 W0 W0 S0 S1 S1 S1 S1 Y0 Y3 Y0 Y4 Y0 Y3 Y0 Y2 Y0 S1 S0 W0 W0 W0 W0 S1 .. .. ..",  # y=14
        ".. .. .. .. S1 S0 S0 S1 .. .. .. .. S1 S0 Y0 S0 Y0 S0 Y0 S0 Y0 S1 .. .. S1 S0 S0 S1 .. .. .. ..",  # y=15
    ]

    if len(grid) != h:
        raise ValueError(f"Expected {h} rows, got {len(grid)}")

    for y, row_str in enumerate(grid):
        cols = row_str.split()
        if len(cols) != w:
            raise ValueError(f"Row {y} has {len(cols)} cols, expected {w}")
        for x, tok in enumerate(cols):
            color = tokens[tok]
            if color is not None:
                px[x, y] = color

    validate_sprite(img, (w, h))
    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_temple_robe_roll()
    out_path = os.path.join(out_dir, "fa-temple-robe-roll.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()