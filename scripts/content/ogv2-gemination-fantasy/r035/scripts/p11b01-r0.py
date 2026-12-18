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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb():
    allowed = set()
    for ramp in PALETTE.values():
        for hex_str in ramp:
            rgba = hex_to_rgba(hex_str)
            allowed.add(rgba[:3])
    return allowed


def validate_image(img, expected_size, allowed_rgb):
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
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_pumice_rubbing_block():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pumice = [hex_to_rgba(c) for c in PALETTE["ibushi"]]
    shadow = [hex_to_rgba(c) for c in PALETTE["asphalt"]]

    # Soft opaque ground contact shadow under and to the bottom-right of the flat block
    draw.line([(3, 13), (13, 13)], fill=shadow[1])
    img.putpixel((2, 13), shadow[2])
    img.putpixel((14, 13), shadow[2])
    img.putpixel((14, 12), shadow[1])
    img.putpixel((15, 12), shadow[2])
    draw.line([(15, 10), (15, 11)], fill=shadow[1])
    img.putpixel((15, 9), shadow[2])

    # Material outline (darkest shade of ibushi ramp; flat top with no corner bumps)
    draw.line([(1, 3), (12, 3)], fill=pumice[0])
    draw.line([(0, 4), (0, 11)], fill=pumice[0])
    img.putpixel((13, 4), pumice[0])
    draw.line([(14, 5), (14, 11)], fill=pumice[0])
    draw.line([(1, 12), (13, 12)], fill=pumice[0])

    # Top plane (y=4..7, 40% of stone height) - flat pale grey rough rectangular slab
    draw.rectangle([1, 4, 12, 4], fill=pumice[6])
    draw.rectangle([1, 5, 13, 7], fill=pumice[6])

    # Top-plane right-side falloff shading
    draw.rectangle([11, 4, 12, 4], fill=pumice[5])
    draw.rectangle([12, 5, 13, 6], fill=pumice[5])
    draw.rectangle([11, 7, 12, 7], fill=pumice[5])
    img.putpixel((13, 7), pumice[4])

    # Top-left & front-top bevel edge highlights
    draw.line([(1, 4), (4, 4)], fill=pumice[7])
    img.putpixel((1, 6), pumice[7])
    draw.line([(1, 7), (5, 7)], fill=pumice[7])

    # Front vertical face (y=8..11) showing slab thickness & top-left to bottom-right shading
    draw.rectangle([1, 8, 13, 10], fill=pumice[4])
    draw.line([(1, 8), (3, 8)], fill=pumice[5])
    img.putpixel((5, 8), pumice[5])
    draw.rectangle([12, 8, 13, 9], fill=pumice[3])
    img.putpixel((10, 9), pumice[3])
    draw.rectangle([8, 10, 12, 10], fill=pumice[3])
    img.putpixel((13, 10), pumice[2])
    draw.line([(1, 11), (12, 11)], fill=pumice[3])
    img.putpixel((13, 11), pumice[2])

    # Subtle pore-rim catchlights on top plane
    for pt in [(2, 5), (4, 5), (8, 5), (7, 7)]:
        img.putpixel(pt, pumice[7])
    for pt in [(11, 5), (10, 6)]:
        img.putpixel(pt, pumice[6])

    # Many tiny staggered porous holes across top plane
    for pt in [(7, 4), (5, 5), (9, 5), (12, 5), (2, 6), (6, 6)]:
        img.putpixel(pt, pumice[3])
    for pt in [(3, 4), (10, 4), (1, 5), (11, 6), (4, 7), (9, 7)]:
        img.putpixel(pt, pumice[4])

    # Subtle pore-rim catchlights on front face
    for pt in [(3, 9), (7, 9)]:
        img.putpixel(pt, pumice[5])
    for pt in [(11, 9), (9, 10), (2, 11), (6, 11)]:
        img.putpixel(pt, pumice[4])

    # Many tiny staggered porous holes across front vertical face
    for pt in [(2, 8), (6, 8), (11, 8), (4, 9), (9, 9), (1, 10), (5, 10), (7, 10)]:
        img.putpixel(pt, pumice[2])
    for pt in [(12, 9), (10, 10), (3, 11), (8, 11), (12, 11)]:
        img.putpixel(pt, pumice[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite_id = "fa-pumice-rubbing-block"
    img = draw_pumice_rubbing_block()
    validate_image(img, (16, 16), allowed_rgb)
    img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()