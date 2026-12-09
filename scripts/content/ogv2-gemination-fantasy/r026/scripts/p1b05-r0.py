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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def hspan(draw, x1, x2, y, color):
    draw.line([(x1, y), (x2, y)], fill=color)


def draw_iron_hub(draw, ox, oy, shaded_right=False):
    # 5-shade forged iron ramp from kuro (darkest shade kuro[0] for outline & deep bore void)
    k0 = hex_to_rgba(PALETTE["kuro"][0])
    k1 = hex_to_rgba(PALETTE["kuro"][2])
    k2 = hex_to_rgba(PALETTE["kuro"][4])
    k3 = hex_to_rgba(PALETTE["kuro"][5])
    k4 = hex_to_rgba(PALETTE["kuro"][6])

    # 14x11 silhouette with flared rear rim (dy=3), pinched waist (dy=4..5), and thick flared front rim (dy=6..7)
    row_spans = [
        (4, 9),
        (2, 11),
        (1, 12),
        (0, 13),
        (1, 12),
        (1, 12),
        (0, 13),
        (0, 13),
        (1, 12),
        (2, 11),
        (4, 9),
    ]
    for dy, (x1, x2) in enumerate(row_spans):
        hspan(draw, ox + x1, ox + x2, oy + dy, k0)

    # Rear flared rim (top plane rear arch + outer flange ears)
    hspan(draw, ox + 4, ox + 7, oy + 1, k3)
    if not shaded_right:
        hspan(draw, ox + 5, ox + 6, oy + 1, k4)
    draw.point((ox + 8, oy + 1), fill=k2)
    draw.point((ox + 9, oy + 1), fill=k1)

    hspan(draw, ox + 2, ox + 3, oy + 2, k2 if shaded_right else k3)
    hspan(draw, ox + 10, ox + 11, oy + 2, k1)
    draw.point((ox + 1, oy + 3), fill=k2 if shaded_right else k3)
    draw.point((ox + 12, oy + 3), fill=k1)

    # Recessed middle barrel waist (spool trough between rear and front flared rims)
    hspan(draw, ox + 4, ox + 6, oy + 2, k2)
    hspan(draw, ox + 7, ox + 9, oy + 2, k1)
    draw.point((ox + 2, oy + 3), fill=k2)
    draw.point((ox + 11, oy + 3), fill=k1)
    draw.point((ox + 2, oy + 4), fill=k2)
    hspan(draw, ox + 10, ox + 11, oy + 4, k1)

    # Thick front flared rim: 3/4 top plane (dy=3) and top-front bevel highlight (dy=4)
    hspan(draw, ox + 3, ox + 7, oy + 3, k2 if shaded_right else k3)
    if shaded_right:
        hspan(draw, ox + 4, ox + 5, oy + 3, k3)
    hspan(draw, ox + 8, ox + 9, oy + 3, k2)
    draw.point((ox + 10, oy + 3), fill=k1)

    draw.point((ox + 3, oy + 4), fill=k3)
    if shaded_right:
        hspan(draw, ox + 4, ox + 7, oy + 4, k3)
        draw.point((ox + 5, oy + 4), fill=k4)
        hspan(draw, ox + 8, ox + 9, oy + 4, k2)
    else:
        hspan(draw, ox + 4, ox + 7, oy + 4, k4)
        draw.point((ox + 8, oy + 4), fill=k3)
        draw.point((ox + 9, oy + 4), fill=k2)

    # Front face: thick upper flared rim (dy=5)
    draw.point((ox + 2, oy + 5), fill=k3)
    draw.point((ox + 3, oy + 5), fill=k3 if shaded_right else k4)
    hspan(draw, ox + 4, ox + 5, oy + 5, k3)
    hspan(draw, ox + 6, ox + 9, oy + 5, k2)
    hspan(draw, ox + 10, ox + 11, oy + 5, k1)

    # Front face: wide flared rim flanks + large axle hole top row (dy=6, hole at dx=5..8)
    draw.point((ox + 1, oy + 6), fill=k3)
    draw.point((ox + 2, oy + 6), fill=k3 if shaded_right else k4)
    draw.point((ox + 3, oy + 6), fill=k3)
    draw.point((ox + 4, oy + 6), fill=k1)
    hspan(draw, ox + 5, ox + 8, oy + 6, k0)
    draw.point((ox + 9, oy + 6), fill=k1)
    hspan(draw, ox + 10, ox + 11, oy + 6, k2)
    draw.point((ox + 12, oy + 6), fill=k1)

    # Front face: equator + large axle hole center (dy=7, 6px wide bore dx=4..9 with inner cylinder wall)
    hspan(draw, ox + 1, ox + 2, oy + 7, k3)
    draw.point((ox + 3, oy + 7), fill=k2)
    hspan(draw, ox + 4, ox + 7, oy + 7, k0)
    hspan(draw, ox + 8, ox + 9, oy + 7, k1)
    draw.point((ox + 10, oy + 7), fill=k3)
    draw.point((ox + 11, oy + 7), fill=k2)
    draw.point((ox + 12, oy + 7), fill=k1)

    # Front face: lower-mid rim + large axle hole bottom row (dy=8, bore dx=5..8)
    hspan(draw, ox + 2, ox + 3, oy + 8, k2)
    draw.point((ox + 4, oy + 8), fill=k1)
    hspan(draw, ox + 5, ox + 6, oy + 8, k0)
    hspan(draw, ox + 7, ox + 8, oy + 8, k1)
    draw.point((ox + 9, oy + 8), fill=k3)
    draw.point((ox + 10, oy + 8), fill=k2)
    draw.point((ox + 11, oy + 8), fill=k1)

    # Front face: thick lower flared rim (dy=9, keeping dx=2,3 and dx=10,11 as k0 outline)
    draw.point((ox + 4, oy + 9), fill=k1)
    draw.point((ox + 5, oy + 9), fill=k2)
    draw.point((ox + 6, oy + 9), fill=k3)
    draw.point((ox + 7, oy + 9), fill=k2)
    hspan(draw, ox + 8, ox + 9, oy + 9, k1)


def generate_axle_hubs():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    s0 = hex_to_rgba(PALETTE["asphalt"][0])
    s1 = hex_to_rgba(PALETTE["asphalt"][1])
    k1 = hex_to_rgba(PALETTE["kuro"][2])
    k2 = hex_to_rgba(PALETTE["kuro"][4])
    k3 = hex_to_rgba(PALETTE["kuro"][5])

    # Opaque ground contact shadow under the two bottom hubs and central arch pocket
    hspan(draw, 15, 16, 12, s0)
    hspan(draw, 14, 17, 13, s0)
    draw.point((28, 13), fill=s1)

    draw.point((4, 14), fill=s1)
    draw.point((5, 14), fill=s0)
    hspan(draw, 12, 14, 14, s0)
    hspan(draw, 15, 16, 14, s1)
    hspan(draw, 17, 19, 14, s0)
    hspan(draw, 26, 27, 14, s0)
    draw.point((28, 14), fill=s1)

    draw.point((5, 15), fill=s1)
    hspan(draw, 6, 12, 15, s0)
    hspan(draw, 13, 14, 15, s1)
    draw.point((19, 15), fill=s1)
    hspan(draw, 20, 27, 15, s0)
    draw.point((28, 15), fill=s1)

    # Bottom-left and bottom-right iron wheel hubs
    draw_iron_hub(draw, 2, 4, shaded_right=False)
    draw_iron_hub(draw, 16, 4, shaded_right=True)

    # Refine touching seam between bottom hubs to a crisp 1px dark line + forged surface texture
    draw.point((15, 11), fill=k1)
    draw.point((5, 7), fill=k2)
    draw.point((26, 7), fill=k1)

    # Ambient occlusion & top-left cast shadows from top hub onto bottom two hubs
    draw.point((9, 5), fill=k1)
    draw.point((8, 6), fill=k1)
    draw.point((8, 7), fill=k2)
    draw.point((9, 8), fill=k2)
    draw.point((10, 9), fill=k1)

    draw.point((22, 5), fill=k1)
    hspan(draw, 23, 24, 5, k2)
    draw.point((23, 6), fill=k1)
    hspan(draw, 24, 25, 6, k2)
    draw.point((23, 7), fill=k1)
    draw.point((24, 7), fill=k2)
    draw.point((22, 8), fill=k1)
    draw.point((23, 8), fill=k3)
    draw.point((24, 8), fill=k2)
    draw.point((21, 9), fill=k1)
    draw.point((22, 9), fill=k2)
    draw.point((19, 10), fill=k2)
    draw.point((17, 11), fill=k2)

    # Top-center iron wheel hub nestled in the saddle between the bottom two
    draw_iron_hub(draw, 9, 0, shaded_right=False)
    draw.point((18, 5), fill=k1)
    draw.point((12, 7), fill=k2)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgb = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed_rgb.add((rgba[0], rgba[1], rgba[2]))

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = generate_axle_hubs()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-forge-axle-hubs.png"), format="PNG")


if __name__ == "__main__":
    main()