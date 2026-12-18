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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def color(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def put_pixels(img: Image.Image, coords: list[tuple[int, int]], rgba: tuple[int, int, int, int]) -> None:
    for x, y in coords:
        img.putpixel((x, y), rgba)


def draw_collapsed_guard_stool() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shorthand material ramps
    P0, P1 = color("pavement", 0), color("pavement", 1)
    R0, R1, R2, R3, R4, R5 = [color("red", i) for i in range(6)]
    S2, S3, S4 = color("straw", 2), color("straw", 3), color("straw", 4)
    W0, W1, W2, W3, W4, W5, W6 = [color("wood", i) for i in range(7)]
    C0, C4, C5, C6 = color("cedar", 0), color("cedar", 4), color("cedar", 5), color("cedar", 6)

    # 1. Soft opaque contact shadows under each resting component
    draw.line([(3, 13), (6, 13)], fill=P0)
    put_pixels(img, [(2, 13), (7, 13)], P1)

    put_pixels(img, [(12, 11), (13, 11)], P0)
    img.putpixel((11, 11), P1)

    img.putpixel((16, 13), P0)
    img.putpixel((15, 13), P1)

    draw.line([(20, 10), (23, 10)], fill=P0)
    img.putpixel((24, 10), P1)

    put_pixels(img, [(27, 14), (28, 14), (26, 15)], P0)
    put_pixels(img, [(30, 13), (29, 14), (27, 15)], P1)

    # 2. Fallen worn red cushion on the left (x=1..8, y=5..12) in 3/4 view
    draw.line([(2, 5), (7, 5)], fill=R0)
    draw.line([(2, 12), (7, 12)], fill=R0)
    draw.line([(1, 6), (1, 11)], fill=R0)
    draw.line([(8, 6), (8, 11)], fill=R0)

    # Cushion top plane (y=6..8) + front-top piping rim (y=9)
    draw.rectangle([2, 6, 7, 8], fill=R3)
    draw.rectangle([2, 6, 5, 7], fill=R4)
    put_pixels(img, [(2, 6), (3, 6)], R5)
    img.putpixel((2, 8), R4)

    # Central tuft button, dimple crease, and worn exposed stuffing patch
    img.putpixel((4, 7), R2)
    img.putpixel((4, 8), S3)
    img.putpixel((5, 8), R1)
    img.putpixel((6, 7), S4)
    img.putpixel((7, 7), S3)
    img.putpixel((7, 8), R2)

    # Front-top piping transition
    put_pixels(img, [(2, 9), (5, 9), (6, 9)], R3)
    put_pixels(img, [(3, 9), (4, 9)], R4)
    img.putpixel((7, 9), R2)

    # Cushion front thickness face (y=10..11) with worn seam thread
    draw.rectangle([2, 10, 7, 11], fill=R1)
    draw.line([(2, 10), (5, 10)], fill=R2)
    img.putpixel((2, 11), R2)
    img.putpixel((3, 11), S2)

    # 3. Broken three-legged wooden stool lying on its side (x=10..24, y=0..12)
    # 3a. Overhanging square oak seat slab (x=10..15, y=0..10)
    draw.line([(11, 0), (14, 0)], fill=W0)
    draw.line([(10, 1), (10, 9)], fill=W0)
    draw.line([(11, 10), (14, 10)], fill=W0)
    put_pixels(img, [(15, 1), (15, 9)], W0)

    # Seat top thickness plane (y=1..2)
    img.putpixel((11, 1), C5)
    put_pixels(img, [(12, 1), (13, 1), (11, 2)], W6)
    put_pixels(img, [(14, 1), (12, 2), (13, 2)], W5)
    img.putpixel((14, 2), W3)

    # Tilted broad planked oak seat face (x=11..14, y=3..9)
    put_pixels(img, [(11, 3), (11, 5)], W5)
    put_pixels(img, [(12, 3), (13, 3), (11, 4), (12, 5), (13, 5), (11, 6), (12, 6), (11, 8)], W4)
    put_pixels(img, [(12, 4), (13, 4), (13, 6), (11, 7), (12, 7), (12, 8), (13, 8), (11, 9)], W3)
    put_pixels(img, [(14, 3), (14, 4), (14, 5), (14, 6), (13, 7), (14, 7), (12, 9), (13, 9)], W2)
    put_pixels(img, [(14, 8), (14, 9)], W1)

    # Recessed under-seat apron / leg-mounting block (x=15..16, y=2..8)
    put_pixels(img, [(15, 2), (15, 4), (15, 5), (15, 8)], W1)
    put_pixels(img, [(15, 3), (16, 3), (15, 6), (15, 7), (16, 8)], W2)
    img.putpixel((16, 7), W3)
    put_pixels(img, [(16, 2), (16, 4), (16, 5), (16, 6)], W0)

    # 3b. Upper-back intact leg splaying up-right (x=17..24, y=0..4)
    draw.line([(17, 1), (19, 1)], fill=W0)
    draw.line([(17, 4), (19, 4)], fill=W0)
    put_pixels(img, [(17, 2), (19, 2)], W5)
    img.putpixel((18, 2), W6)
    put_pixels(img, [(17, 3), (18, 3)], W3)
    img.putpixel((19, 3), W2)

    draw.line([(20, 0), (23, 0)], fill=W0)
    put_pixels(img, [(24, 1), (24, 2)], W0)
    img.putpixel((20, 1), W6)
    put_pixels(img, [(21, 1), (22, 1)], W5)
    img.putpixel((23, 1), W4)
    put_pixels(img, [(20, 2), (21, 2)], W3)
    put_pixels(img, [(22, 2), (23, 2)], W2)
    put_pixels(img, [(20, 3), (22, 3), (23, 3)], W0)

    # 3c. Cross-rung stretcher (x=20..22, y=3..5), leaving (17..19, 5) transparent
    img.putpixel((21, 3), W5)
    put_pixels(img, [(20, 4), (22, 4), (20, 5), (22, 5)], W0)
    img.putpixel((21, 4), W4)
    img.putpixel((21, 5), W3)

    # 3d. Lower-front intact leg resting on floor (x=17..24, y=6..9)
    draw.line([(17, 6), (23, 6)], fill=W0)
    img.putpixel((21, 6), W2)
    put_pixels(img, [(24, 7), (24, 8)], W0)
    draw.line([(17, 9), (23, 9)], fill=W0)

    img.putpixel((18, 7), W6)
    put_pixels(img, [(17, 7), (19, 7), (20, 7), (21, 7)], W5)
    put_pixels(img, [(22, 7), (23, 7)], W4)
    put_pixels(img, [(17, 8), (18, 8), (20, 8)], W3)
    put_pixels(img, [(19, 8), (21, 8), (22, 8)], W2)
    img.putpixel((23, 8), W1)

    # 3e. Jagged broken third-leg stub on lower-front underside (x=14..18, y=9..12)
    put_pixels(img, [(15, 9), (16, 9), (14, 10), (14, 11), (15, 12), (16, 12)], W0)
    img.putpixel((15, 10), W5)
    img.putpixel((15, 11), W2)
    put_pixels(img, [(16, 10), (17, 11)], C6)
    img.putpixel((16, 11), C5)
    put_pixels(img, [(17, 10), (18, 11), (17, 12)], C0)

    # 4. Detached snapped-off third wooden leg beside stool (x=20..30, y=10..15)
    # Outer right half (x=25..30, y=10..13)
    draw.line([(26, 10), (29, 10)], fill=W0)
    img.putpixel((25, 11), W0)
    put_pixels(img, [(30, 11), (30, 12)], W0)
    draw.line([(26, 13), (29, 13)], fill=W0)

    img.putpixel((26, 11), W6)
    put_pixels(img, [(27, 11), (28, 11), (25, 12)], W5)
    img.putpixel((29, 11), W4)
    put_pixels(img, [(26, 12), (27, 12)], W3)
    put_pixels(img, [(28, 12), (29, 12)], W2)

    # Inner left half and matching pale splintered break (x=20..26, y=12..15)
    draw.line([(22, 12), (24, 12)], fill=W0)
    draw.line([(22, 15), (25, 15)], fill=W0)
    img.putpixel((26, 14), W0)

    img.putpixel((23, 13), W6)
    img.putpixel((24, 13), W5)
    put_pixels(img, [(25, 13), (23, 14)], W3)
    put_pixels(img, [(24, 14), (25, 14)], W2)

    put_pixels(img, [(21, 12), (20, 13), (20, 14), (21, 15)], C0)
    img.putpixel((21, 13), C6)
    put_pixels(img, [(22, 13), (21, 14)], C5)
    img.putpixel((22, 14), C4)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_collapsed_guard_stool()
    validate_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-collapsed-guard-stool.png"), "PNG")


if __name__ == "__main__":
    main()