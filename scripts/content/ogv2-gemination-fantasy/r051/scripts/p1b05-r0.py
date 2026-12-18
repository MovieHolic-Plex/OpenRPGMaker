import os
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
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


PAL = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    rgba[:3]
    for shades in PAL.values()
    for rgba in shades
}


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"Out-of-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_stacked_bread_tins():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    tile = PAL["tile"]
    kawara = PAL["kawara"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the tapered bottom bread tin
    draw.line([(6, 15), (26, 15)], fill=asphalt[1])
    draw.line([(8, 15), (23, 15)], fill=kuro[0])
    draw.line([(24, 15), (25, 15)], fill=asphalt[0])
    img.putpixel((26, 14), asphalt[1])

    # 2. Bottom Tin (Tin 1): level on counter, tapered trapezoidal blue-steel front
    draw.polygon([(4, 11), (27, 11), (25, 14), (6, 14)], fill=tile[2], outline=tile[0])

    # Upper front under-rim cast shadow (y = 11)
    draw.line([(5, 11), (16, 11)], fill=tile[2])
    draw.line([(17, 11), (26, 11)], fill=tile[1])
    for x in (5, 11, 12):
        img.putpixel((x, 11), tile[1])
    img.putpixel((4, 11), tile[0])
    img.putpixel((27, 11), tile[0])

    # Mid tapered front face with top-left metallic sheen & forge patina (y = 12)
    img.putpixel((5, 12), tile[0])
    img.putpixel((6, 12), tile[4])
    draw.line([(7, 12), (10, 12)], fill=tile[5])
    draw.line([(11, 12), (15, 12)], fill=tile[4])
    img.putpixel((14, 12), kawara[2])
    draw.line([(16, 12), (20, 12)], fill=tile[3])
    draw.line([(21, 12), (24, 12)], fill=tile[2])
    img.putpixel((25, 12), tile[1])
    img.putpixel((26, 12), tile[0])

    # Lower tapered front face with diagonal reflection band & right core shadow (y = 13)
    img.putpixel((5, 13), tile[0])
    draw.line([(6, 13), (8, 13)], fill=tile[3])
    draw.line([(9, 13), (12, 13)], fill=tile[4])
    draw.line([(13, 13), (17, 13)], fill=tile[3])
    img.putpixel((16, 13), kawara[2])
    draw.line([(18, 13), (22, 13)], fill=tile[2])
    draw.line([(23, 13), (25, 13)], fill=tile[1])
    img.putpixel((26, 13), tile[0])

    # Tapered bottom edge outline (y = 14)
    draw.line([(6, 14), (25, 14)], fill=tile[0])

    # Bottom Tin rolled blue-steel rim & folded end-handle flanges (y = 10)
    img.putpixel((2, 10), tile[0])
    img.putpixel((3, 10), tile[4])
    img.putpixel((4, 10), tile[5])
    img.putpixel((5, 10), tile[6])
    draw.line([(6, 10), (13, 10)], fill=tile[5])
    draw.line([(14, 10), (20, 10)], fill=tile[4])
    draw.line([(21, 10), (25, 10)], fill=tile[3])
    draw.line([(26, 10), (28, 10)], fill=tile[2])
    img.putpixel((29, 10), tile[0])

    # 3. Middle Tin (Tin 2): shifted left (x = 1..22), tilted up-right (y = 8 -> y = 7)
    # Left overhanging mouth & black well corner peeking out beneath Tin 3
    img.putpixel((2, 3), tile[1])
    draw.line([(3, 3), (6, 3)], fill=tile[0])
    img.putpixel((1, 4), tile[1])
    img.putpixel((2, 4), tile[6])
    img.putpixel((3, 4), tile[5])
    draw.line([(4, 4), (6, 4)], fill=tile[4])
    draw.line([(1, 5), (1, 7)], fill=tile[0])
    draw.line([(2, 5), (2, 6)], fill=tile[5])
    img.putpixel((2, 7), tile[4])
    draw.rectangle([3, 5, 6, 7], fill=kuro[0])

    # Middle Tin exposed lower wall stepping out of Bottom Tin (y = 8..9)
    img.putpixel((2, 9), tile[0])
    draw.line([(3, 9), (12, 9)], fill=tile[1])
    draw.line([(13, 8), (20, 8)], fill=tile[1])
    img.putpixel((21, 8), tile[0])
    draw.line([(13, 9), (14, 9)], fill=tile[2])
    draw.line([(15, 9), (17, 9)], fill=tile[3])
    draw.line([(18, 9), (19, 9)], fill=tile[2])
    img.putpixel((20, 9), tile[1])
    img.putpixel((21, 9), tile[0])

    # Middle Tin stepped blue-steel front rim (y = 8 left, y = 7 right)
    img.putpixel((1, 8), tile[0])
    img.putpixel((2, 8), tile[6])
    draw.line([(3, 8), (8, 8)], fill=tile[5])
    draw.line([(9, 8), (12, 8)], fill=tile[4])
    draw.line([(13, 7), (17, 7)], fill=tile[5])
    draw.line([(18, 7), (20, 7)], fill=tile[4])
    img.putpixel((21, 7), tile[3])
    img.putpixel((22, 7), tile[0])

    # 4. Top Tin (Tin 3): shifted right (x = 7..30), tilted down-right (y = 5 -> y = 6)
    # Exposed crooked wall of Top Tin above Middle & Bottom Tins (y = 6..9)
    img.putpixel((7, 6), tile[0])
    draw.line([(8, 6), (22, 6)], fill=tile[1])
    img.putpixel((7, 7), tile[0])
    draw.line([(8, 7), (10, 7)], fill=tile[3])
    draw.line([(11, 7), (12, 7)], fill=tile[2])

    # Right overhanging tapered side of Top Tin resting into Bottom Tin
    draw.line([(23, 7), (28, 7)], fill=tile[1])
    img.putpixel((29, 7), tile[0])
    draw.line([(22, 8), (23, 8)], fill=tile[1])
    draw.line([(24, 8), (25, 8)], fill=tile[2])
    draw.line([(26, 8), (27, 8)], fill=tile[1])
    img.putpixel((28, 8), tile[0])
    draw.line([(22, 9), (26, 9)], fill=tile[1])
    img.putpixel((27, 9), tile[0])

    # Top Tin 3/4 open top plane: back blue-steel rim & deep black top well
    # Left/center section (x = 7..22, y = 0..4)
    img.putpixel((8, 0), tile[1])
    draw.line([(9, 0), (22, 0)], fill=tile[0])
    img.putpixel((7, 1), tile[1])
    img.putpixel((8, 1), tile[6])
    draw.line([(9, 1), (15, 1)], fill=tile[5])
    draw.line([(16, 1), (22, 1)], fill=tile[4])
    draw.line([(7, 2), (7, 4)], fill=tile[0])
    draw.line([(8, 2), (8, 4)], fill=tile[5])
    draw.rectangle([9, 2, 22, 4], fill=kuro[0])

    # Right tilted section (x = 23..30, y = 1..5)
    draw.line([(23, 1), (29, 1)], fill=tile[0])
    draw.line([(23, 2), (26, 2)], fill=tile[4])
    draw.line([(27, 2), (29, 2)], fill=tile[3])
    img.putpixel((30, 2), tile[0])
    draw.rectangle([23, 3, 28, 5], fill=kuro[0])

    # Subtle inner far-right cavity shading inside the black top well
    img.putpixel((27, 4), kawara[0])
    img.putpixel((27, 5), kawara[0])
    img.putpixel((28, 3), kawara[1])
    img.putpixel((28, 4), kuro[1])
    img.putpixel((28, 5), kuro[1])

    draw.line([(29, 3), (29, 5)], fill=tile[3])
    draw.line([(30, 3), (30, 5)], fill=tile[0])

    # Top Tin front rolled blue-steel rim (y = 5 left/center, y = 6 right)
    img.putpixel((7, 5), tile[0])
    img.putpixel((8, 5), tile[6])
    draw.line([(9, 5), (15, 5)], fill=tile[5])
    draw.line([(16, 5), (22, 5)], fill=tile[4])
    draw.line([(23, 6), (25, 6)], fill=tile[4])
    draw.line([(26, 6), (28, 6)], fill=tile[3])
    img.putpixel((29, 6), tile[2])
    img.putpixel((30, 6), tile[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-forge-stacked-bread-tins"
    sprite = draw_stacked_bread_tins()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()