import os
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_code):
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(c)[:3]
    for ramp in PALETTE.values()
    for c in ramp
}


def draw_birch_bark_cuff():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    tokens = {
        "..": None,
        "W0": hex_to_rgba(PALETTE["white"][0]),
        "W1": hex_to_rgba(PALETTE["white"][1]),
        "W2": hex_to_rgba(PALETTE["white"][2]),
        "W3": hex_to_rgba(PALETTE["white"][3]),
        "W4": hex_to_rgba(PALETTE["white"][4]),
        "W5": hex_to_rgba(PALETTE["white"][5]),
        "W6": hex_to_rgba(PALETTE["white"][6]),
        "P0": hex_to_rgba(PALETTE["pavement"][0]),
        "P1": hex_to_rgba(PALETTE["pavement"][1]),
        "P2": hex_to_rgba(PALETTE["pavement"][2]),
        "K0": hex_to_rgba(PALETTE["kuro"][0]),
        "K1": hex_to_rgba(PALETTE["kuro"][1]),
        "K2": hex_to_rgba(PALETTE["kuro"][2]),
        "B0": hex_to_rgba(PALETTE["floorwood"][0]),
        "B1": hex_to_rgba(PALETTE["floorwood"][1]),
        "B2": hex_to_rgba(PALETTE["floorwood"][2]),
        "B3": hex_to_rgba(PALETTE["floorwood"][3]),
        "B4": hex_to_rgba(PALETTE["floorwood"][4]),
        "B5": hex_to_rgba(PALETTE["floorwood"][5]),
        "C4": hex_to_rgba(PALETTE["cream"][4]),
        "C5": hex_to_rgba(PALETTE["cream"][5]),
        "S0": hex_to_rgba(PALETTE["asphalt"][0]),
        "S1": hex_to_rgba(PALETTE["asphalt"][1]),
    }

    grid = [
        ".. .. .. .. .. .. .. .. .. W0 W0 W0 W0 W0 W0 W0 W0 W0 P2 P2 P2 P2 P2 .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. W0 W0 W0 W0 W6 W6 W6 W6 W6 C5 C5 C5 C5 C5 W5 W5 W5 W5 P2 P2 P2 P2 .. .. .. .. ..",
        ".. .. .. W0 W0 W6 W6 W6 C5 B0 B0 B0 B0 B0 B0 B0 B0 B0 B0 B0 B0 B0 B0 C4 W4 W4 W4 P1 P1 .. .. ..",
        ".. .. W0 W6 W6 C5 B0 B0 B0 B1 B1 B2 B2 B2 B3 B3 B3 B3 B4 B4 B4 B4 B3 B0 B0 B0 C4 W3 W3 P1 .. ..",
        ".. W0 W6 C5 B0 B1 B1 B2 B2 B2 B1 B1 B3 B3 B3 B3 B4 B4 B4 B5 B5 B5 B4 B4 B4 B3 B3 B0 C4 W3 P1 ..",
        ".. W0 W5 W6 C5 B0 B1 B1 B2 B2 B2 B2 B3 B3 B3 B2 B2 B4 B4 B4 B4 B4 B4 B3 B3 B3 B0 C4 W3 W2 P1 ..",
        ".. W0 W4 W5 W6 W6 W6 C5 C5 B1 B1 B2 B2 B2 B3 B3 B3 B1 B1 B2 B2 B3 B2 C4 C4 W4 W3 W3 W2 W1 P1 ..",
        ".. W0 W4 K1 K2 W6 W6 W6 W6 W6 C5 C5 W0 B2 B2 B2 B2 B0 C5 C5 C5 W6 W5 C4 W4 W3 W3 K1 K0 W1 P1 ..",
        ".. W0 W4 W5 W6 W6 W6 W6 W5 W5 W5 W4 W0 B0 B0 B0 B0 B0 B4 B3 B2 W6 W5 W0 W4 W3 W3 W2 W2 W1 P1 ..",
        ".. W0 W4 W5 W5 W6 K2 K1 K1 K2 W3 W4 W0 S0 S1 S1 S0 B0 B4 B4 B3 W6 W4 W0 W4 W3 W3 W2 W2 W1 P1 ..",
        ".. W0 W4 W5 W5 W6 W6 W5 W5 W5 W4 W4 W0 .. .. .. .. B0 B3 B2 W6 W5 W0 W4 W3 K2 K1 K0 W2 W1 P1 ..",
        ".. .. W0 W4 K1 K2 W5 W5 W5 W5 W4 W4 P1 .. .. .. .. B0 B2 W6 W4 W0 W4 W4 W3 W3 W2 W2 W1 P1 .. ..",
        ".. .. S1 P1 P1 W4 W5 W5 K2 K1 K1 W4 P1 .. .. .. .. P1 W4 W1 W1 W4 K1 K2 W3 W2 W1 P1 P0 S1 .. ..",
        ".. .. .. S1 S0 P1 P1 P1 W4 W4 W4 W3 P1 .. .. .. .. P1 W4 W4 W3 W3 W3 W2 P1 P0 P0 S0 S1 .. .. ..",
        ".. .. .. .. .. S1 S0 S0 P1 P1 P1 P0 P0 .. .. .. .. P0 P0 P1 P1 P0 P0 P0 S0 S0 S1 .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. S1 S0 S0 S0 S1 .. .. .. .. S1 S0 S0 S0 S0 S0 S1 .. .. .. .. .. .. .. ..",
    ]

    if len(grid) != 16:
        raise ValueError(f"Expected 16 rows, got {len(grid)}")

    for y, row_str in enumerate(grid):
        cols = row_str.split()
        if len(cols) != 32:
            raise ValueError(f"Row {y} expected 32 cols, got {len(cols)}")
        for x, tok in enumerate(cols):
            rgba = tokens[tok]
            if rgba is not None:
                draw.point((x, y), fill=rgba)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Image size must be {expected_size}, got {img.size}")

    width, height = img.size
    pixels = img.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-white-birch-bark-cuff"
    img = draw_birch_bark_cuff()
    validate_sprite(img, (32, 16))
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()