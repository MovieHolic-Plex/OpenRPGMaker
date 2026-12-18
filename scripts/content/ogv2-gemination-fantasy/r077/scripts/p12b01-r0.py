import os
import random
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
        for hex_color in ramp:
            r, g, b, _ = hex_to_rgba(hex_color)
            allowed.add((r, g, b))
    return allowed


def validate_sprite(img, expected_size, allowed_rgb):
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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette")


def put_span(px, x0, y, colors):
    if y < 0 or y >= 32 or x0 < 0 or x0 + len(colors) > 32:
        raise ValueError(f"Span out of bounds at x0={x0}, y={y}, len={len(colors)}")
    for i, c in enumerate(colors):
        px[x0 + i, y] = c


def draw_twin_pitcher():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Cobalt clay ramp (6 shades: outline/cavity -> glaze specular)
    B0 = hex_to_rgba(PALETTE["blue"][0])
    B1 = hex_to_rgba(PALETTE["blue"][1])
    B2 = hex_to_rgba(PALETTE["blue"][2])
    B3 = hex_to_rgba(PALETTE["blue"][3])
    B4 = hex_to_rgba(PALETTE["blue"][4])
    B5 = hex_to_rgba(PALETTE["blue"][5])

    # Hemp / straw cord ramp (5 shades: outline -> knot highlight)
    S0 = hex_to_rgba(PALETTE["straw"][0])
    S1 = hex_to_rgba(PALETTE["straw"][1])
    S2 = hex_to_rgba(PALETTE["straw"][2])
    S3 = hex_to_rgba(PALETTE["straw"][4])
    S4 = hex_to_rgba(PALETTE["straw"][5])

    # Opaque ground contact shadow ramp (3 shades)
    SH0 = hex_to_rgba(PALETTE["asphalt"][0])
    SH1 = hex_to_rgba(PALETTE["asphalt"][1])
    SH2 = hex_to_rgba(PALETTE["asphalt"][2])

    # 1. Ground contact shadows under each separate pitcher (shifted bottom-right for top-left light)
    for ox in (0, 18):
        draw.rectangle([ox + 5, 27, ox + 9, 27], fill=SH1)
        px[ox + 10, 25] = SH2
        px[ox + 4, 26] = SH1
        px[ox + 9, 26] = SH0
        px[ox + 10, 26] = SH1
        px[ox + 11, 26] = SH2
        px[ox + 4, 27] = SH2
        px[ox + 5, 27] = SH0
        px[ox + 6, 27] = SH0
        px[ox + 7, 27] = SH0
        px[ox + 8, 27] = SH1
        px[ox + 9, 27] = SH1
        px[ox + 10, 27] = SH2
        px[ox + 6, 28] = SH2
        px[ox + 7, 28] = SH1
        px[ox + 8, 28] = SH1
        px[ox + 9, 28] = SH2

    # 2. Structural base fills for the two separate pitcher silhouettes and cord bridge
    draw.rectangle([4, 4, 9, 25], fill=B2)
    draw.rectangle([3, 11, 10, 22], fill=B2)
    draw.rectangle([2, 15, 11, 20], fill=B2)

    draw.rectangle([22, 4, 27, 25], fill=B2)
    draw.rectangle([21, 11, 28, 22], fill=B2)
    draw.rectangle([20, 15, 29, 20], fill=B2)

    draw.rectangle([12, 12, 19, 13], fill=S2)

    # 3. 3/4 Top-down oval mouths, outer pouring spouts, and upper handle arches (y = 3..10)
    # Left pitcher mouth & outer-left spout (x = 1..10) + handle arch (x = 10..14)
    put_span(px, 4, 3, [B0, B0, B0, B0, B0, B0])
    put_span(px, 3, 4, [B0, B3, B4, B3, B3, B2, B2, B0])
    put_span(px, 2, 5, [B0, B4, B0, B0, B0, B1, B1, B3, B0])
    put_span(px, 1, 6, [B0, B1, B0, B0, B0, B1, B1, B2, B3, B0])
    put_span(px, 1, 7, [B0, B4, B5, B4, B0, B1, B1, B3, B2, B0])
    put_span(px, 2, 8, [B0, B0, B4, B5, B4, B3, B2, B1, B0, B0, B0, B0])
    put_span(px, 4, 9, [B0, B2, B3, B2, B1, B1, B3, B4, B3, B2, B0])
    put_span(px, 4, 10, [B0, B3, B4, B3, B2, B0, B0, B0, B0, B3, B0])

    # Right pitcher mouth & outer-right spout (x = 21..30) + handle arch (x = 17..21)
    put_span(px, 22, 3, [B0, B0, B0, B0, B0, B0])
    put_span(px, 21, 4, [B0, B4, B4, B3, B3, B2, B2, B0])
    put_span(px, 21, 5, [B0, B4, B0, B0, B0, B1, B1, B3, B0])
    put_span(px, 21, 6, [B0, B5, B0, B0, B1, B1, B1, B0, B1, B0])
    put_span(px, 21, 7, [B0, B4, B4, B0, B1, B1, B3, B3, B2, B0])
    put_span(px, 18, 8, [B0, B0, B0, B0, B3, B4, B5, B3, B2, B1, B0, B0])
    put_span(px, 17, 9, [B0, B4, B4, B3, B2, B2, B2, B3, B2, B1, B0])
    put_span(px, 17, 10, [B0, B3, B0, B0, B0, B0, B3, B4, B3, B2, B0])

    # 4. Upper shoulders, inner loop handles (preserving transparent holes at x=11 and x=20), and tied straw cord (y = 11..15)
    # y = 11
    put_span(px, 3, 11, [B0, B4, B4, B4, B3, B2, B1, B0])
    put_span(px, 12, 11, [B0, B2, B0, S0, S0, B0, B3, B0])
    put_span(px, 21, 11, [B0, B4, B4, B4, B3, B2, B1, B0])

    # y = 12 (upper cord wrap + bright center knot)
    put_span(px, 3, 12, [B0, B4, B5, B4, B3, B3, B2, B0])
    put_span(px, 12, 12, [S0, S3, S2, S4, S3, S3, S2, S0])
    put_span(px, 21, 12, [B0, B4, B5, B4, B3, B3, B2, B0])

    # y = 13 (lower cord wrap + shaded knot underside; shoulder glaze specular glints)
    put_span(px, 2, 13, [B0, B4, B5, B5, B4, B3, B2, B1, B0])
    put_span(px, 12, 13, [S0, S2, S1, S3, S2, S2, S1, S0])
    put_span(px, 21, 13, [B0, B4, B5, B4, B3, B3, B2, B1, B0])

    # y = 14 (blue handles continue below cord wrap; knot tails begin)
    put_span(px, 2, 14, [B0, B4, B5, B4, B4, B3, B2, B1, B0])
    put_span(px, 12, 14, [B0, B2, S0, S2, S3, S0, B3, B0])
    put_span(px, 21, 14, [B0, B4, B4, B4, B3, B2, B2, B1, B0])

    # y = 15 (bottom of handle holes closed; plump bellies widen to 10px)
    put_span(px, 2, 15, [B0, B3, B4, B4, B3, B3, B2, B1, B1, B0])
    put_span(px, 12, 15, [B0, B3, S0, S3, S2, S0, B3, B0])
    put_span(px, 20, 15, [B0, B4, B4, B3, B3, B2, B2, B1, B1, B0])

    # 5. Lower handle attachments, dangling short cord tails, plump spherical bellies, and turned feet (y = 16..26)
    # y = 16 (handles join bellies; two short cord ends split)
    put_span(px, 2, 16, [B0, B3, B4, B3, B3, B2, B2, B1, B1, B2, B2, B0])
    put_span(px, 14, 16, [S0, S3, S0, S2, S0])
    put_span(px, 19, 16, [B3, B3, B4, B3, B3, B2, B2, B1, B1, B2, B0])

    # y = 17
    put_span(px, 2, 17, [B0, B3, B4, B3, B3, B2, B1, B1, B1, B0, B0])
    put_span(px, 14, 17, [S0, S2, S0, S1, S0])
    put_span(px, 19, 17, [B0, B0, B3, B4, B3, B2, B2, B1, B1, B2, B0])

    # y = 18 (cord tail tips end; wide gap opens between the two globular bellies)
    put_span(px, 2, 18, [B0, B3, B3, B3, B2, B2, B1, B1, B2, B0])
    px[15, 18] = S0
    px[17, 18] = S0
    put_span(px, 20, 18, [B0, B3, B3, B3, B2, B2, B1, B1, B2, B0])

    # y = 19..20 (lower round bellies with subtle ceramic bounce light on far right)
    for ox in (0, 18):
        put_span(px, ox + 2, 19, [B0, B2, B3, B3, B2, B1, B1, B1, B2, B0])
        put_span(px, ox + 2, 20, [B0, B2, B2, B2, B2, B1, B1, B1, B1, B0])
        put_span(px, ox + 3, 21, [B0, B2, B2, B2, B1, B1, B1, B0])
        put_span(px, ox + 3, 22, [B0, B2, B2, B1, B1, B1, B1, B0])
        # Pinched ankle crease above foot (y = 23)
        put_span(px, ox + 4, 23, [B0, B1, B2, B1, B1, B0])
        # Beaded ceramic foot ring catching top-left light (y = 24..26)
        put_span(px, ox + 3, 24, [B0, B3, B4, B3, B2, B2, B1, B0])
        put_span(px, ox + 4, 25, [B0, B2, B3, B2, B1, B0])
        put_span(px, ox + 5, 26, [B0, B0, B0, B0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_twin_pitcher()
    validate_sprite(sprite, (32, 32), allowed_rgb)

    out_path = os.path.join(out_dir, "fa-market-twin-pitcher.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()