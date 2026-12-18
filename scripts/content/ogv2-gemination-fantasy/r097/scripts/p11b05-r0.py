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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            r, g, b, _ = hex_to_rgba(h)
            valid.add((r, g, b))
    return valid


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_rice_scoop_lamp() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Brass ramp (yellow)
    b0 = hex_to_rgba(PALETTE["yellow"][0])  # #4a3020 dark bronze outline
    b1 = hex_to_rgba(PALETTE["yellow"][1])  # #7a5420 deep brass shadow
    b2 = hex_to_rgba(PALETTE["yellow"][2])  # #aa8024 mid warm brass
    b3 = hex_to_rgba(PALETTE["yellow"][3])  # #d4ac38 light brass
    b4 = hex_to_rgba(PALETTE["yellow"][4])  # #ecd060 bright brass highlight
    b5 = hex_to_rgba(PALETTE["yellow"][5])  # #f8eca0 specular brass / pale flame yellow

    # Oil pool ramp (floorwood + warm flame glow)
    oil_dark = hex_to_rgba(PALETTE["floorwood"][1])   # #5c3020 shaded amber oil
    oil_mid = hex_to_rgba(PALETTE["floorwood"][2])    # #804818 rich golden-brown oil
    oil_warm = hex_to_rgba(PALETTE["floorwood"][3])   # #a4662c warm amber oil
    oil_glow = hex_to_rgba(PALETTE["floorwood"][4])   # #c48a48 lit oil reflection

    # Wick colors
    wick_wet = hex_to_rgba(PALETTE["cream"][3])       # #cdbd92 oil-soaked cotton wick
    wick_dry = hex_to_rgba(PALETTE["cream"][5])       # #f2e8c4 pale cotton wick on scoop lip
    wick_char = hex_to_rgba(PALETTE["darkwood"][1])   # #22141c charred burning wick tip

    # Flame colors
    fl_out = hex_to_rgba(PALETTE["orange"][0])        # #4a2028 dark warm flame outline
    fl_red = hex_to_rgba(PALETTE["red"][3])           # #b84434 crimson flame tip
    fl_deep = hex_to_rgba(PALETTE["orange"][3])       # #d07a2c deep orange flame / oil fireglow
    fl_mid = hex_to_rgba(PALETTE["orange"][4])        # #e8a448 golden-orange flame
    fl_yel = b5                                       # #f8eca0 bright yellow inner flame
    fl_core = hex_to_rgba(PALETTE["white"][6])        # #fcfaf4 white-hot flame core

    # Contact shadow colors (opaque dark ramp shades, smooth continuous base shadow)
    sh_core = hex_to_rgba(PALETTE["ink"][0])          # #1a1226 core contact shadow
    sh_soft = hex_to_rgba(PALETTE["pavement"][0])     # #2a2640 feathered contact shadow edge

    # 1. Soft opaque contact shadow directly under the flat resting base (no feet)
    draw.line([(14, 15), (22, 15)], fill=sh_soft)
    draw.line([(16, 15), (20, 15)], fill=sh_core)
    img.putpixel((13, 14), sh_soft)
    img.putpixel((23, 14), sh_soft)

    # 2. Straight flat brass handle on the left (x=1..10, y=6..10) in 3/4 top-down view
    draw.line([(2, 6), (10, 6)], fill=b0)
    draw.line([(2, 10), (10, 10)], fill=b0)
    draw.line([(1, 7), (1, 9)], fill=b0)
    # Flat top surface of handle (2px tall, top-left lit)
    draw.line([(2, 7), (3, 7)], fill=b5)
    draw.line([(4, 7), (7, 7)], fill=b4)
    draw.line([(8, 7), (9, 7)], fill=b3)
    img.putpixel((10, 7), b2)
    draw.line([(2, 8), (3, 8)], fill=b4)
    draw.line([(4, 8), (8, 8)], fill=b3)
    img.putpixel((9, 8), b2)
    img.putpixel((10, 8), b1)
    # Front vertical edge of flat handle (1px thickness face)
    draw.line([(2, 9), (4, 9)], fill=b2)
    draw.line([(5, 9), (10, 9)], fill=b1)

    # 3. Shallow oval brass rice-scoop bowl outer outline & 3D curved front face (x=11..29, y=4..14)
    # Top back outline
    draw.line([(13, 4), (21, 4)], fill=b0)
    draw.line([(11, 5), (12, 5)], fill=b0)
    draw.line([(22, 5), (23, 5)], fill=b0)
    draw.line([(24, 6), (25, 6)], fill=b0)
    img.putpixel((25, 7), b0)

    # Pointed scoop lip right outline & sloping underside outline
    img.putpixel((29, 8), b0)
    img.putpixel((29, 9), b0)
    img.putpixel((28, 10), b0)
    draw.line([(26, 11), (27, 11)], fill=b0)
    draw.line([(25, 12), (26, 12)], fill=b0)
    draw.line([(23, 13), (24, 13)], fill=b0)
    draw.line([(14, 14), (22, 14)], fill=b0)

    # Left bowl lower curve outline joining handle
    img.putpixel((11, 11), b0)
    img.putpixel((12, 12), b0)
    img.putpixel((13, 13), b0)

    # Back & side brass rim (top plane of rim encircling the concave basin)
    draw.line([(13, 5), (16, 5)], fill=b4)
    draw.line([(17, 5), (21, 5)], fill=b3)
    img.putpixel((11, 6), b4)
    img.putpixel((12, 6), b3)
    draw.line([(21, 6), (23, 6)], fill=b3)
    img.putpixel((11, 7), b4)
    img.putpixel((11, 8), b4)
    img.putpixel((11, 9), b3)
    img.putpixel((12, 9), b4)
    img.putpixel((23, 7), b3)
    img.putpixel((24, 7), b4)

    # Shaded inner vertical wall of the scoop (top-left shaded inside, right side catching light)
    draw.line([(13, 6), (17, 6)], fill=b1)
    draw.line([(18, 6), (20, 6)], fill=b2)
    img.putpixel((12, 7), b1)
    img.putpixel((12, 8), b1)
    img.putpixel((22, 7), b2)

    # Gleaming rolled front brass rim (y=10 across center, sweeping up to pointed scoop lip at x=28)
    img.putpixel((11, 10), b2)
    img.putpixel((12, 10), b3)
    img.putpixel((13, 10), b4)
    draw.line([(14, 10), (16, 10)], fill=b5)
    draw.line([(17, 10), (19, 10)], fill=b4)
    draw.line([(20, 10), (23, 10)], fill=b3)
    img.putpixel((23, 9), b3)
    draw.line([(24, 9), (26, 9)], fill=b4)
    img.putpixel((27, 9), b3)
    img.putpixel((28, 9), b2)
    img.putpixel((28, 8), b4)

    # Front exterior curved brass wall (y=11..13) showing metallic volume, rolled-rim crease, and depth
    draw.line([(24, 10), (26, 10)], fill=b2)
    img.putpixel((27, 10), b1)

    # Row y=11 (subtle crease beneath rolled rim)
    img.putpixel((12, 11), b2)
    img.putpixel((13, 11), b3)
    img.putpixel((14, 11), b4)
    draw.line([(15, 11), (16, 11)], fill=b3)
    draw.line([(17, 11), (22, 11)], fill=b2)
    draw.line([(23, 11), (25, 11)], fill=b1)

    # Row y=12 (rounded shallow brass belly reflection)
    img.putpixel((13, 12), b2)
    img.putpixel((14, 12), b3)
    draw.line([(15, 12), (16, 12)], fill=b4)
    draw.line([(17, 12), (18, 12)], fill=b3)
    draw.line([(19, 12), (21, 12)], fill=b2)
    draw.line([(22, 12), (24, 12)], fill=b1)

    # Row y=13 (lower curved underside turning into shadow)
    img.putpixel((14, 13), b1)
    draw.line([(15, 13), (16, 13)], fill=b2)
    draw.line([(17, 13), (22, 13)], fill=b1)

    # 4. Liquid golden-amber oil pool inside the open oval basin (x=13..22, y=7..9)
    # Row y=7
    draw.line([(13, 7), (15, 7)], fill=oil_dark)
    draw.line([(16, 7), (18, 7)], fill=oil_mid)
    draw.line([(19, 7), (20, 7)], fill=oil_warm)
    img.putpixel((21, 7), oil_glow)

    # Row y=8 (includes oil surface specular glint and warm fireglow near wick)
    img.putpixel((13, 8), oil_dark)
    img.putpixel((14, 8), oil_mid)
    img.putpixel((15, 8), oil_glow)
    img.putpixel((16, 8), b3)
    draw.line([(17, 8), (18, 8)], fill=oil_mid)
    img.putpixel((19, 8), oil_warm)
    img.putpixel((20, 8), oil_glow)
    img.putpixel((21, 8), fl_deep)

    # Row y=9
    img.putpixel((13, 9), oil_dark)
    draw.line([(14, 9), (17, 9)], fill=oil_mid)
    draw.line([(18, 9), (20, 9)], fill=oil_warm)
    draw.line([(21, 9), (22, 9)], fill=oil_glow)

    # 5. Twisted cotton wick in the pointed scoop lip channel & small teardrop flame
    # Wick (y=8, x=22..27)
    draw.line([(22, 8), (23, 8)], fill=wick_wet)
    draw.line([(24, 8), (25, 8)], fill=wick_dry)
    img.putpixel((26, 8), wick_char)
    img.putpixel((27, 8), fl_deep)

    # Small flame rising from wick at right scoop lip (x=26..30, y=1..7)
    # y=1
    img.putpixel((28, 1), fl_out)
    # y=2
    img.putpixel((27, 2), fl_out)
    img.putpixel((28, 2), fl_red)
    img.putpixel((29, 2), fl_out)
    # y=3
    img.putpixel((26, 3), fl_out)
    img.putpixel((27, 3), fl_deep)
    img.putpixel((28, 3), fl_mid)
    img.putpixel((29, 3), fl_out)
    # y=4
    img.putpixel((26, 4), fl_out)
    img.putpixel((27, 4), fl_mid)
    img.putpixel((28, 4), fl_yel)
    img.putpixel((29, 4), fl_out)
    # y=5
    img.putpixel((26, 5), fl_out)
    img.putpixel((27, 5), fl_yel)
    img.putpixel((28, 5), fl_core)
    img.putpixel((29, 5), fl_mid)
    img.putpixel((30, 5), fl_out)
    # y=6
    img.putpixel((26, 6), fl_out)
    img.putpixel((27, 6), fl_mid)
    img.putpixel((28, 6), fl_core)
    img.putpixel((29, 6), fl_yel)
    img.putpixel((30, 6), fl_out)
    # y=7
    img.putpixel((26, 7), fl_out)
    img.putpixel((27, 7), fl_deep)
    img.putpixel((28, 7), fl_yel)
    img.putpixel((29, 7), fl_out)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = build_valid_rgb_set()
    sprite_id = "fa-temple-rice-scoop-lamp"
    sprite = draw_rice_scoop_lamp()
    validate_sprite(sprite, (32, 16), valid_rgbs)
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()